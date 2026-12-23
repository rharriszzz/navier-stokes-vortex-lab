"""Audit and measure the saved single-ring snapshots. Never run the flow solver."""
import argparse
import csv
import hashlib
import json
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from .axis_ring import CORE, GAMMA, NU, RADIUS, release
from .axis_ring_measure import locate
from .ring_concentration import FRACTIONS, PRIMARY, radii
from .ring_radius import NU as RELEASE_NU, require, within
from .ring_snapshots import Rule, SampledSection, Section, spline

DATA = Path('docs/physics-first')
STEP = .0005
PHASES = tuple(product((0, 1), repeat=2))
OFFSET = (.00008, -.00006)


def verify_inputs():
    for manifest in ('r339/inputs.sha256', 'r339/resources.txt', 'r340/inputs.sha256'):
        count = 0
        for line in (DATA/manifest).read_text().splitlines():
            digest, _, name = line.partition('  ')
            if len(digest) == 64 and name:
                require(hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest,
                        f'changed input {name}')
                count += 1
        require(count >= 10, f'incomplete manifest {manifest}')


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def release_reference():
    ref = {}
    for row in rows(DATA/'r339/budgets.csv'):
        if (row['gap_mm'], row['paired'], row['origin'], row['resolution']) != (
                '8.0', '0', 'peak', 'fine'):
            continue
        f = float(row['fraction'])
        rate = -1e6*(float(row['stretch']) + float(row['advection']) +
                     float(row['diffusion'])*NU/RELEASE_NU)/float(row['level_s'])
        ref[f] = dict(area_mm2=float(row['area_mm2']), rate_mm2_s=float(row['area_rate_mm2_s']),
                      adjusted_mm2_s=rate)
    require(set(ref) == set(FRACTIONS), 'missing R339 rates')
    return ref


def check_archive():
    base = DATA/'ring-evolution'
    metadata = json.loads((base/(PRIMARY+'.json')).read_text())
    require(metadata['status'] == 'complete' and metadata['frames'] == 41
            and metadata['nu'] == NU and metadata['dt_s'] == STEP/4, 'run metadata')
    with np.load(base/(PRIMARY+'_fields.npz')) as saved:
        r, z, t = (saved[k] for k in ('r_m', 'z_m', 't_s'))
        fields = saved['fields']
        require(saved['names'].tolist() == [
            'ur_m_s', 'uz_m_s', 'omega_s_inv', 'stretch_s_inv', 'visc_s_inv2'], 'channels')
    require(fields.shape == (41, 5, 49, 57) and fields.dtype == np.float32
            and np.isfinite(fields).all(), 'invalid saved data')
    within(t-np.arange(41)*STEP, 1e-15, 'frame times')
    within(r-np.linspace(.009, .021, 49), 1e-15, 'r axis')
    within(z-np.linspace(-.006, .008, 57), 1e-15, 'z axis')
    history = np.genfromtxt(base/(PRIMARY+'.csv'), delimiter=',', names=True)
    within(history['t_s']-t, 1e-15, 'history times')
    metrics = {}
    for item in rows(DATA/'r291/sections'/(PRIMARY+'.csv')):
        j = int(item['frame'])
        values = metrics.setdefault((item['definition'], item['metric']), [])
        require(j == len(values) and float(item['time_s']) == t[j], 'section times')
        values.append(float(item['value_SI']))
    require(all(len(v) == 41 and np.isfinite(v).all() for v in metrics.values()), 'section data')
    release_w = r[:, None]*release(r[:, None], z[None, :])
    errors = dict(release_s=within(fields[0, 2]-release_w, 1e-4, 'Bessel release'),
                  stretch_s=within(fields[:, 0]/r[:, None]-fields[:, 3], 1e-5, 'stretch'),
                  total_gamma=within(history['box_gamma']/GAMMA-1, 1e-10, 'total flux'),
                  section_gamma=within(np.array(metrics['whole', 'gamma'])/GAMMA-1, 1e-10,
                                       'section normalization'),
                  native_m=within(history['half_radius']-metrics['whole', 'r50_m'], 4e-10,
                                  'native radii'))
    grid = SimpleNamespace(r=r, z=z, h=r[1]-r[0])
    centers = []
    differences = []
    for j, w in enumerate(fields[:, 2].astype(float)):
        ridge = locate(grid, w)[0]
        centers.append(ridge)
        require(np.linalg.norm(ridge-[history['ridge_r'][j], history['ridge_z'][j]]) < 5e-6,
                'ridge mismatch')
        require(min(ridge[0]-r[0], ridge[1]-z[0], r[-1]-ridge[0], z[-1]-ridge[1]) > 2*CORE,
                'sampled circle extrapolation')
        for name, radius in radii(spline(r, z, w, 3).ev, ridge).items():
            differences.append(radius-metrics['archived_field', name][j])
    errors['sampled_m'] = within(differences, 1e-12, 'R291 sampled circles')
    return r, z, fields, centers, metrics, errors


def diffusion_controls(r, z, ref):
    checks = []
    for time in (0., .01, .02):
        width = np.sqrt(CORE**2+4*NU*time)

        def analytic(x, y):
            return x*release(x, y, width)

        center = np.array([RADIUS-.000067, 0.])
        continuous = Section(analytic, center, analytic(*center))
        exact = {f: continuous.solve(f, Rule(32, 192))['area_mm2'] for f in FRACTIONS}
        for i, j in PHASES:
            x, y = r+i*.000125, z+j*.000125
            w = analytic(x[:, None], y[None, :]).astype(np.float32)
            field = SampledSection(x, y, w, center)
            for f in FRACTIONS:
                if time == 0:
                    within(exact[f]/ref[f]['area_mm2']-1, 1e-8, 'continuous release')
                measured = field.solve(f)['area_mm2']
                relative = measured/exact[f]-1
                within(relative, 1e-5, 'sampled diffusion')
                checks.append(dict(time_s=time, fraction=f, half_r=i, half_z=j,
                                   exact_mm2=exact[f], sampled_mm2=measured, relative=relative))
    return checks


def measure_frame(r, z, frame, center):
    ur, uz, w = frame[:3]
    velocity = (spline(r, z, ur), spline(r, z, uz))
    fine = SampledSection(r, z, w, center, offsets=((0., 0.), OFFSET))
    variants = dict(origin=fine.displaced(1), cubic=SampledSection(r, z, w, center, 3))
    for label, direction in (('up', np.inf), ('down', -np.inf)):
        shifted = np.nextafter(w, np.float32(direction))
        variants[label] = SampledSection(r, z, shifted, center)
    for i, j in PHASES:
        variants[f'coarse{i}{j}'] = SampledSection(r[i::2], z[j::2], w[i::2, j::2], center)
    for f in FRACTIONS:
        base = fine.solve(f)
        check = fine.independent(base, velocity, f)
        alternatives = {name: field.solve(f)['area_mm2'] for name, field in variants.items()}
        for name, rule in [('radial', Rule(radial=12)), ('angular', Rule(angular=64)),
                           ('level', Rule(tolerance=1e-7))]:
            alternatives[name] = fine.solve(f, rule)['area_mm2']
        yield dict(fraction=f, **base, **check, **alternatives)


def passed(change, error):
    return bool(0 <= error < abs(change)/4)


def budget(row, start, gaussian, power):
    """Absolute sensitivities of release-relative change, in percentage points."""
    ratio = (row['area_mm2']/start['area_mm2'])**power

    def sensitivity(key):
        return 100*abs((row[key]/start[key])**power-ratio)

    def independent(item):
        area = item['area_mm2']
        scale = 1e6/(area*item['level_s'])
        return dict(gaussian=gaussian,
                    green_area=abs(item['green_mm2']/area-1),
                    root=abs(item['flux']-GAMMA*item['fraction'])*scale,
                    green_flux=abs(item['green_flux']-item['flux'])*scale,
                    velocity=abs(item['loop']-item['flux'])*scale)

    parts = dict(floor=.0001*power,
                 precision=max(sensitivity('up'), sensitivity('down')),
                 subsampling=max(sensitivity(f'coarse{i}{j}') for i, j in PHASES))
    for key in ('cubic', 'radial', 'angular', 'level', 'origin'):
        parts[key] = sensitivity(key)
    before, now = independent(start), independent(row)
    for key in before:
        # For square roots the downward perturbation gives the larger error.
        a, b = (1-(1-d[key])**power for d in (before, now))
        parts[key] = 100*ratio*(a+b)/(1-a)
    change, error = 100*(ratio-1), sum(parts.values())
    return dict(change_pct=change, error_pp=error, resolved=passed(change, error), **parts)


def slopes(series, reference):
    areas = np.array([item['area_mm2'] for item in series])
    # Propagate the ratio envelopes with the known analytic release area.
    errors = np.array([item['area_error_pp'] for item in series])*reference['area_mm2']/100
    result = []
    for stride in (4, 2, 1):
        h = STEP*stride
        row = dict(interval_ms=h*1000)
        for name, weights in [('linear', [1]), ('quadratic', [2, -.5]),
                              ('cubic', [3, -1.5, 1/3])]:
            indices = stride*np.arange(1, 1+len(weights))
            rate = np.dot(weights, areas[indices]-areas[0])/h
            row[name] = rate
            row[name+'_error'] = (np.dot(np.abs(weights), errors[indices])/h +
                                  abs(rate*(reference['area_mm2']/areas[0]-1)))
        result.append(row)
    within(result[-1]['cubic']/reference['adjusted_mm2_s']-1, .01, 'early slope')
    return result


def write_csv(path, records):
    with path.open('x') as stream:
        writer = csv.DictWriter(stream, fieldnames=records[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def summarize(measured, metrics, controls):
    series, errors = [], []
    for f, reference in controls['reference'].items():
        group = [item for item in measured if item['fraction'] == f]
        gaussian = max(abs(test['relative']) for test in controls['diffusion']
                       if test['fraction'] == f)
        history = []
        for j, row in enumerate(group):
            item = dict(frame=j, time_s=j*STEP, fraction=f, level_s=row['level_s'],
                        area_mm2=row['area_mm2'], radius_mm=np.sqrt(row['area_mm2']/np.pi))
            for name, power in [('area', 1.), ('radius', .5)]:
                parts = budget(row, group[0], gaussian, power)
                errors.append(dict(frame=j, fraction=f, metric=name, **parts))
                for key in ('change_pct', 'error_pp', 'resolved'):
                    item[name+'_'+key] = parts[key]
            for label, source in [('ridge', 'whole'), ('marker', 'marker'),
                                  ('centroid', 'centroid'), ('sampled', 'archived_field'),
                                  ('effective', 'whole')]:
                metric = 'aeff_m2' if label == 'effective' else f'r{int(100*f)}_m'
                old = metrics[source, metric]
                item[label+'_pct'] = 100*(old[j]/old[0]-1)
            history.append(item)
        reference['slopes'] = slopes(history, reference)
        for name in ('area', 'radius'):
            last = history[-3:]
            values = [x[name+'_change_pct'] for x in last]
            reference[name+'_last_three'] = bool(
                all(x[name+'_resolved'] for x in last) and (min(values) > 0 or max(values) < 0))
        if f == .5:
            controls['conditional'] = {
                str(scale): all(passed(scale, x['area_error_pp']) for x in last)
                for scale in (.316, .114)}
        series.extend(history)
    return series, errors


def run(directory):
    verify_inputs()
    r, z, fields, centers, metrics, errors = check_archive()
    ref = release_reference()
    controls = dict(input_errors=errors, reference=ref, diffusion=diffusion_controls(r, z, ref))
    directory.mkdir(exist_ok=False)
    measured = []
    with (directory/'checks.csv').open('x') as stream:
        for j, frame in enumerate(fields):
            for record in measure_frame(r, z, frame, centers[j]):
                item = dict(frame=j, **record)
                if not measured:
                    writer = csv.DictWriter(stream, fieldnames=item, lineterminator='\n')
                    writer.writeheader()
                writer.writerow(item)
                measured.append(item)
            stream.flush()
            print(f'Checked frame {j}/40', flush=True)
    series, errors = summarize(measured, metrics, controls)
    write_csv(directory/'series.csv', series)
    write_csv(directory/'uncertainty.csv', errors)
    (directory/'controls.json').write_text(json.dumps(controls, indent=2, allow_nan=False)+'\n')
    print('Half-area sampling thresholds', controls['conditional'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
