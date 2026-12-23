"""Track three material loops using only the sampled velocities of one isolated ring."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from .axis_ring import GAMMA, NU
from .ring_balance import integral_budget
from .ring_balance_check import inputs
from .ring_concentration import FRACTIONS, PRIMARY
from .ring_material import check_integrals, geometry, measure, ratio, track
from .ring_radius import require, within
from .ring_snapshots import SampledSection, quadrature, spline
from .ring_snapshots_check import DATA, PHASES, STEP, check_archive, passed, rows, write_csv

CHECKS = dict(area='green_area', volume='green_volume', circulation='loop',
              flow='disk_flow', viscous='disk_viscous')
RATES = dict(flow='area', viscous='circulation')


def load():
    fixed, reference = inputs()
    for manifest in ('r341/resources.txt', 'r342/inputs.sha256'):
        files = []
        for line in (DATA/manifest).read_text().splitlines():
            digest, _, path = line.partition('  ')
            if len(digest) == 64 and path:
                require(hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest,
                        f'changed input {path}')
                files.append(path)
        require(len(files) >= 10, 'incomplete manifest')
    r, z, frames, centers, _, checks = check_archive()
    history = np.genfromtxt(DATA/'ring-evolution'/(PRIMARY+'.csv'), delimiter=',', names=True)
    markers = np.array([[history[f'm{i}_{k}'] for k in ('r', 'z')] for i in range(6)])
    release = SampledSection(r, z, frames[0, 2], centers[0])
    rates = {float(row['fraction']): row for row in rows(DATA/'r341/rates.csv')
             if row['frame'] == '0'}
    seeds = {'primary': [], 'plus': [], 'minus': []}
    rays = quadrature(1, 256)[0]
    for f in FRACTIONS:
        row = rates[f]
        level = fixed[0, f]['level_s']
        require(float(row['level_s']) == level, 'level mismatch')
        mismatch = abs(float(row['flux'])/GAMMA-f) + sum(
            abs(float(row[name])-float(row['flux']))/GAMMA for name in ('green_flux', 'loop'))
        reference[f].update(seed_shift=mismatch, release_flow=1e-6*float(row['rim_flow']),
                            release_viscous=-1e-6*level*float(row['rim_viscous']))
        for key, sign in (('primary', 0), ('plus', 1), ('minus', -1)):
            target = release.solve(f+sign*mismatch)['level_s'] if sign else level
            seeds[key].append(centers[0]+(rays*release.cut(target, rays)).T)
    controls = dict(input_checks=checks, reference=reference, geometry={},
                    gamma=GAMMA, nu=NU, samples=len(frames))
    return fixed, controls, {k: np.array(v) for k, v in seeds.items()}, (
        r, z, frames, markers.transpose(2, 0, 1))


def verify_release(row, fixed, reference):
    f = row['fraction']
    within(row['area']*1e6/fixed[0, f]['area_mm2']-1, 1e-9, 'seed area')
    within(row['circulation']/GAMMA-f, 1e-9, 'seed flux')
    within(row['flow']-reference[f]['release_flow'], 1e-8, 'initial flow')
    within(row['viscous']-reference[f]['release_viscous'], 1e-6, 'initial viscous rate')


def sample(case, seeds, source, controls, fixed, directory, *, degree=5, phase=(0, 0),
           spatial_stride=1, rounding=None, seed='primary', count=256, radial=24, **options):
    r, z, frames, markers = source
    i, k = phase
    r, z = r[i::spatial_stride], z[k::spatial_stride]
    frames = frames[:, :, i::spatial_stride, k::spatial_stride]
    if rounding is not None:
        frames = np.nextafter(frames, np.float32(rounding))
    start = np.vstack((markers[0], seeds[seed][:, ::256//count].reshape(-1, 2)))
    limits = controls['geometry'][case] = {}

    def validate(points):
        loops = points[6:].reshape(len(FRACTIONS), count, 2)
        for name, value in geometry(loops, points[1]).items():
            bound = min if name in ('gap', 'min_angle') else max
            limits[name] = bound(limits.get(name, value), value)

    path = track(r, z, frames[:, :2], start, STEP, degree=degree, validate=validate, **options)
    result = {}
    positions = []
    for j, points in enumerate(path):
        positions.append(points)
        distances = np.linalg.norm(points[:6]-markers[j], axis=-1)
        limits['marker_m'] = max(limits.get('marker_m', 0.), distances.max())
        if case == 'primary':
            within(distances, .5e-6, 'marker displacement')
        fields = [spline(r, z, channel, degree) for channel in frames[j]]
        for f, rim in zip(FRACTIONS, points[6:].reshape(-1, count, 2), strict=True):
            row = dict(frame=j, time_s=j*STEP, fraction=f,
                       **measure(rim, points[1], fields, radial), marker=distances.max())
            require(np.isfinite(list(row.values())).all(), 'nonfinite measurement')
            limits['tail'] = max(limits.get('tail', 0.), row['tail'])
            result[j, f] = row
            if case == 'primary':
                check_integrals(row, result[0, f])
                if j == 0:
                    verify_release(row, fixed, controls['reference'])
    if case == 'primary':
        np.savez_compressed(directory/'paths.npz', time_s=np.arange(len(frames))*STEP,
                            fractions=np.array(FRACTIONS), markers_m=np.array(positions)[:, :6],
                            loops_m=np.array(positions)[:, 6:].reshape(len(frames), 3, count, 2),
                            marker_errors_m=np.array(positions)[:, :6]-markers)
        write_csv(directory/'integrals.csv', list(result.values()))
    print('Checked', case, flush=True)
    return result


def sensitivities(primary, variants, reference):
    errors = {}
    for (j, f), row in primary.items():
        start = primary[0, f]
        record = dict(frame=j, fraction=f)
        factors = dict(area=1., volume=row['max_r'], circulation=row['w_max'],
                       flow=row['max_stretch'], viscous=row['max_q'])
        shifts = dict(area=abs(start['area']-1e-6*reference[f]['area_mm2']),
                      circulation=abs(start['circulation']-f*GAMMA))
        for key, check in CHECKS.items():
            floor = dict(flow=1e-10, viscous=1e-8).get(key, 1e-6*start[key])
            parts = dict(floor=floor, comparison=abs(row[key]-row[check]),
                         marker=row['marker']*row['perimeter']*factors[key],
                         release=shifts.get(key, 0.) if not j else 0.)
            for name, group in variants.items():
                parts[name] = max(abs(data[j, f][key]-row[key]) for data in group)
            record[key+'_error'] = sum(parts.values())
            record.update({key+'_'+k: v for k, v in parts.items()})
        errors[j, f] = record
    return errors


def summarize(f, history, errors, fixed):
    """Changes in percent. Integrals and rate sensitivity terms retain SI units."""
    series, signs = [], {}
    start = history[0, f]
    base_error = errors[0, f]
    for j in range(41):
        current = history[j, f]
        row = dict(frame=j, time_s=j*STEP, fraction=f)

        def record(key, value, error):
            require(np.isfinite([value, error]).all() and error >= 0, 'invalid sensitivity')
            row[key], row[key+'_error'] = value, error
            signs.setdefault(key, []).append(int(np.sign(value)) if passed(value, error) else 0)

        def difference(name, a, b):
            record(name, row[a]-row[b], row[a+'_error']+row[b+'_error'])

        ratios = {}
        for key in ('area', 'circulation', 'volume'):
            value, error = ratio(current[key], errors[j, f][key+'_error'],
                                 start[key], base_error[key+'_error'])
            record(key, 100*(value-1), 100*error)
            ratios[key] = (value, error)
        value, error = ratio(*ratios['circulation'], *ratios['area'])
        record('mean', 100*(value-1), 100*error)
        record('fixed', fixed[j, f]['area_change_pct'], fixed[j, f]['area_error_pp'])
        difference('area_gap', 'area', 'fixed')
        for rate, key in RATES.items():
            values = np.array([history[i, f][rate] for i in range(j+1)])
            uncertainty = np.array([errors[i, f][rate+'_error'] for i in range(j+1)])
            terms = integral_budget(values, uncertainty, STEP)
            signed = terms.pop('area')
            row[rate+'_integral'] = signed
            row.update({rate+'_'+name: delta for name, delta in terms.items()})
            value, error = ratio(signed, sum(terms.values()), start[key], base_error[key+'_error'])
            record(rate, 100*value, 100*error)
            difference(key+'_residual', key, rate)
        for name in ('volume', 'area_residual', 'circulation_residual'):
            require(abs(row[name]) <= row[name+'_error'], f'{name} outside sensitivity at {f}, {j}')
        series.append(row)
    decisions = {k: 'positive' if v[-3:] == [1]*3 else 'negative' if v[-3:] == [-1]*3
                 else 'unresolved' for k, v in signs.items()}
    return series, decisions


def run(directory):
    directory.mkdir(exist_ok=False)
    fixed, controls, seeds, source = load()

    def evaluate(name, **options):
        return sample(name, seeds, source, controls, fixed, directory, **options)

    primary = evaluate('primary')
    variants = dict(cubic=[evaluate('cubic', degree=3)], linear=[evaluate('linear', linear=True)],
                    cadence=[evaluate('cadence', stride=2)], steps=[evaluate('steps', steps=2)],
                    labels=[evaluate('labels', count=128)], radial=[evaluate('radial', radial=12)],
                    precision=[evaluate('up', rounding=np.inf), evaluate('down', rounding=-np.inf)],
                    seed=[evaluate(k, seed=k) for k in ('plus', 'minus')],
                    subsampling=[evaluate(f'coarse{i}{k}', spatial_stride=2, phase=(i, k))
                                 for i, k in PHASES])
    errors = sensitivities(primary, variants, controls['reference'])
    write_csv(directory/'uncertainty.csv', list(errors.values()))
    series = []
    for f in FRACTIONS:
        group, decisions = summarize(f, primary, errors, fixed)
        controls['reference'][f]['last_three'] = decisions
        print(f, decisions, flush=True)
        series.extend(group)
    write_csv(directory/'series.csv', series)
    (directory/'controls.json').write_text(json.dumps(controls, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
