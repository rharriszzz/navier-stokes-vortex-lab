"""Separate the flow and viscous area changes in the 41 saved ring sections."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from .axis_ring import CORE, GAMMA, NU, RADIUS
from .ring_balance import (
    RATE_FLOOR, Patch, boundary, heat, integral_budget, interior, slope_budget,
)
from .ring_concentration import FRACTIONS
from .ring_radius import require, within
from .ring_snapshots import Rule, Section
from .ring_snapshots_check import (
    DATA, OFFSET, PHASES, STEP, check_archive, passed, release_reference, rows,
    verify_inputs, write_csv,
)

COMPONENTS = ('flow', 'viscous')


def inputs():
    verify_inputs()
    for name in ('r341/inputs.sha256', 'r340/resources.txt'):
        count = 0
        for line in (DATA/name).read_text().splitlines():
            digest, _, path = line.partition('  ')
            if len(digest) == 64 and path:
                require(hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest,
                        f'changed input {path}')
                count += 1
        require(count >= 11, 'incomplete manifest')
    ref = release_reference()
    for row in rows(DATA/'r339/comparison.csv'):
        if row['case'] == 'isolated' and float(row['gap_mm']) == 8:
            ref[float(row['fraction'])]['error'] = float(row['error_area_rate_mm2_s'])
    errors = {(int(x['frame']), float(x['fraction'])): float(x['error_pp'])
              for x in rows(DATA/'r340/uncertainty.csv') if x['metric'] == 'area'}
    saved = {}
    for row in rows(DATA/'r340/series.csv'):
        j, f = int(row['frame']), float(row['fraction'])
        entry = {k: float(row[k]) for k in ('area_mm2', 'level_s', 'area_error_pp', 'area_change_pct')}
        require(entry['area_error_pp'] == errors[j, f] and float(row['time_s']) == j*STEP,
                'mismatched R340 uncertainty or time')
        saved[j, f] = entry
    require(set(saved) == {(j, f) for j in range(41) for f in FRACTIONS}, 'incomplete R340')
    return saved, ref


def diffusion(r, z, ref):
    """Differentiate exact heat-family areas independently of the analytic tendency."""
    center = np.array([RADIUS-.000067, 0.])
    rule = Rule(32, 192)
    checks = []
    for time in (0., .01, .02):
        square = CORE**2+4*NU*time

        def analytic(s):
            def w(x, y):
                return heat(x, y, s)[0]
            return Section(w, center, w(*center))

        direct = analytic(square)
        sampled = {}
        for i, j in PHASES:
            x, y = r+i*.000125, z+j*.000125
            w, visc = heat(x[:, None], y[None, :], square)
            zero = np.zeros_like(w)
            frame = np.stack([zero, zero, w, zero, visc]).astype(np.float32)
            sampled[i, j] = Patch.sampled(x, y, frame, center)

        for f in FRACTIONS:
            level = direct.solve(f, rule)['level_s']
            exact = interior(direct, level, lambda x, y: np.zeros_like(x),
                             lambda x, y: heat(x, y, square)[1], rule)['viscous']
            require(exact > 0, 'negative heat rate')
            if time == 0:
                within(exact-ref[f]['adjusted_mm2_s'], 1e-5, 'R339 heat reference')
            slopes = []
            for step in (.002*CORE**2, .001*CORE**2):
                areas = [analytic(square+k*step).solve(f, rule)['area_mm2']
                         for k in (-2, -1, 1, 2)]
                slopes.append(4*NU*(np.array([1., -8., 8., -1.]) @ areas)/(12*step))
            within(np.diff(slopes), 1e-5, 'heat spacing')
            within(np.array(slopes)-exact, 1e-5, 'analytic heat rate')
            for (i, j), patch in sampled.items():
                level = patch.section.solve(f)['level_s']
                disk = interior(patch.section, level, patch.stretch, patch.viscous)
                rim = boundary(patch.section, level, patch.velocity)
                within(disk['viscous']-exact, .001, 'sampled diffusion')
                within(rim['rim_viscous']-exact, .01, 'sampled rim gradient')
                checks.append(dict(time_s=time, fraction=f, half_r=i, half_z=j, exact=exact,
                                   coarse=slopes[0], fine=slopes[1], interior=disk['viscous'],
                                   rim=rim['rim_viscous'], cylindrical=rim['cylindrical']))
    return checks


def audit():
    saved, ref = inputs()
    r, z, fields, centers, _, errors = check_archive()
    controls = dict(input_errors=errors, reference=ref, heat=diffusion(r, z, ref))
    for f, info in ref.items():
        info['heat_error'] = max(abs(test[name]-test['exact']) for test in controls['heat']
                                 if test['fraction'] == f for name in ('interior', 'rim'))
    return saved, controls, r, z, fields, centers


def alternatives(fine, variants, primary, f):
    """Resolve each variant at fixed flux. Also check the observed flux mismatch."""
    results = {k: patch.alternative(f) for k, patch in variants.items()}
    results['origin'] = fine.alternative(f, offset=1)
    for key, rule in [('angular', Rule(angular=64)), ('radial', Rule(radial=12)),
                      ('level', Rule(tolerance=1e-7))]:
        results[key] = fine.alternative(f, rule)
    offset = sum(abs(primary[k]-primary['flux']) for k in ('loop', 'green_flux'))/GAMMA
    offset += abs(primary['flux']/GAMMA-f)
    for key, sign in (('plus', 1), ('minus', -1)):
        results[key] = fine.alternative(f+sign*offset)
    return results


def measure_frame(j, r, z, frame, center, saved, reference):
    fine = Patch.sampled(r, z, frame, center, offsets=((0., 0.), OFFSET))
    variants = dict(cubic=Patch.sampled(r, z, frame, center, 3))
    for key, direction in (('up', np.inf), ('down', -np.inf)):
        variants[key] = Patch.sampled(r, z, np.nextafter(frame, np.float32(direction)), center)
    for i, k in PHASES:
        variants[f'coarse{i}{k}'] = Patch.sampled(
            r[i::2], z[k::2], frame[:, i::2, k::2], center)
    for f in FRACTIONS:
        old = saved[j, f]
        info = reference[f]
        primary = fine.reconstruct(f, old['level_s'], old['area_mm2'])
        if j == 0:
            info['flow_bias'] = within(primary['flow'], .001, 'release flow')
            info['viscous_bias'] = within(primary['viscous']-info['adjusted_mm2_s'],
                                           .001, 'viscosity-adjusted release')
        changes = alternatives(fine, variants, primary, f)
        for key in COMPONENTS:
            def sensitivity(*names):
                return max(abs(changes[name][key]-primary[key]) for name in names)

            errors = dict(floor=RATE_FLOOR, release=info[key+'_bias'],
                          rim=abs(primary['rim_'+key]-primary[key]),
                          control=abs(primary['drift']) if key == 'flow' else info['heat_error'],
                          flux=sensitivity('plus', 'minus'), precision=sensitivity('up', 'down'),
                          subsampling=sensitivity(*(f'coarse{i}{k}' for i, k in PHASES)))
            for name in ('cubic', 'angular', 'radial', 'level', 'origin'):
                errors[name] = sensitivity(name)
            primary[key+'_error'] = sum(errors.values())
            primary.update({key+'_'+name: value for name, value in errors.items()})
        yield dict(frame=j, time_s=STEP*j, fraction=f, **primary)


def summarize(history, saved, info):
    """Make rate and integral budgets for one circulation fraction."""
    f = history[0]['fraction']
    old = [saved[j, f] for j in range(len(history))]
    areas = np.array([x['area_mm2'] for x in old])
    scale = 100/areas[0]
    relative = 1e-6 + abs(info['area_mm2']/areas[0]-1)
    info['release_relative_error'] = relative
    observed_errors = np.array([x['area_error_pp'] for x in old])*(1+relative)/scale
    rates = {key: np.array([x[key] for x in history]) for key in COMPONENTS}
    errors = {key: np.array([x[key+'_error'] for x in history]) for key in COMPONENTS}
    result = []
    for j, current in enumerate(history):
        time = j*STEP
        row = dict(frame=j, time_s=time, fraction=f)
        signs = {}

        def record(name, value, error):
            require(np.isfinite(value) and np.isfinite(error) and error >= 0, 'invalid budget')
            row[name], row[name+'_error'] = value, error
            signs[name] = int(np.sign(value)) if passed(value, error) else 0

        def combine(name, a, b, sign=1):
            record(name, row[a]+sign*row[b], row[a+'_error']+row[b+'_error'])

        def percent(name, value, error):
            record(name, scale*value, scale*(error+abs(value)*relative)/(1-relative))

        for key in COMPONENTS:
            record(key+'_rate', current[key], current[key+'_error'])
            budget = integral_budget(rates[key][:j+1], errors[key][:j+1], STEP)
            area = budget.pop('area')
            row[key+'_mm2'] = area
            row.update({key+'_'+k+'_mm2': v for k, v in budget.items()})
            percent(key, area, sum(budget.values()))
        combine('rate', 'flow_rate', 'viscous_rate')
        slope = slope_budget(areas, observed_errors, j, STEP, relative)
        value = slope.pop('slope')
        row.update({'slope_'+k: v for k, v in slope.items()})
        record('slope', value, sum(slope.values()))
        combine('slope_residual', 'slope', 'rate', -1)
        record('initial_rate', info['adjusted_mm2_s'], info['error'])
        combine('viscous_rate_delta', 'viscous_rate', 'initial_rate', -1)
        combine('rate_delta', 'rate', 'initial_rate', -1)
        record('observed', old[j]['area_change_pct'], old[j]['area_error_pp'])
        percent('constant', time*info['adjusted_mm2_s'], time*info['error'])
        combine('total', 'flow', 'viscous')
        combine('viscous_delta', 'viscous', 'constant', -1)
        combine('observed_delta', 'observed', 'constant', -1)
        combine('total_delta', 'total', 'constant', -1)
        combine('residual', 'observed', 'total', -1)
        for key in ('residual', 'slope_residual'):
            require(abs(row[key]) <= row[key+'_error'], f'{key} beyond sensitivity at {f}, {j}')
        result.append((row, signs))
    info['last_three'] = {}
    for name in signs:
        tail = [s[name] for _, s in result[-3:]]
        info['last_three'][name] = ('positive' if tail == [1]*3 else
                                    'negative' if tail == [-1]*3 else 'unresolved')
    return [row for row, _ in result]


def run(directory):
    directory.mkdir(exist_ok=False)
    saved, controls, r, z, fields, centers = audit()
    reference = controls['reference']
    history = []
    with (directory/'rates.csv').open('x') as stream:
        for j, frame in enumerate(fields):
            for row in measure_frame(j, r, z, frame, centers[j], saved, reference):
                if not history:
                    writer = csv.DictWriter(stream, fieldnames=row, lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)
                history.append(row)
            stream.flush()
            print(f'Checked frame {j}/40', flush=True)
    series = []
    for f in FRACTIONS:
        group = [row for row in history if row['fraction'] == f]
        series.extend(summarize(group, saved, reference[f]))
        print(f, reference[f]['last_three'])
    write_csv(directory/'balance.csv', series)
    (directory/'controls.json').write_text(json.dumps(controls, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
