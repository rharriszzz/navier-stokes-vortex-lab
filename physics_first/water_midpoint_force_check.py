"""R332. Static midpoint force on R325 water means with offline pressure checks."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from . import water_averages as avg, water_derivatives as slopes
from . import water_derivatives_check as offline, water_force as force
from . import water_force_check as baseline, water_midpoint as mid
from . import water_midpoint_check as comparison, water_repacking_check as replay
from .water_averages_check import DIGITS, ROOT, gap, saved_table
from .water_repacking import identical, trace
from .water_transport_check import BALANCE, SHIFT

INPUTS = {
    'r332/PLAN.md': '8f715f93a3de0cb405adecbeea1e33e26a48cc5b985d5bba67f35f8a83ef6725',
    'r331/REPLAY.md': '3e5b92f9c1e2eeead40a680570b0cf761c0218fd4ab4ce936f81a111f4197ce5',
    'r331/resources.txt': 'affe2c6b2bf26ad0cbb2080f8a046ce9d6559ab0fe66c3d06ac1e00bde749794',
}
# All six acceleration RMS readings in r329/failure.txt, in m/s².
COARSE = dict(full=18.553789573631708, added=5.61184681503268, midpoint=19.259293055676004,
              limit=5.6843346390635965, added_gap=0.08071756027450207,
              midpoint_gap=18.5563859337245)


def inputs():
    offline.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')
    for line in (ROOT/'r331/resources.txt').read_text().splitlines():
        digest, sep, name = line.partition('  ')
        if sep and len(digest) == 64 and sha256((ROOT.parents[1]/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed R331 binding {name}')


def routes(ref, r0, e0):
    """R330's two input routes with the reflection index for this grid."""
    rho, energy = ref['rho'], ref['I']
    n = len(rho)
    mirror = (-np.arange(n)) % n
    dr, de = mid.increments(rho, energy, r0)
    checks = dict(kinetic=gap(de*rho, energy, BALANCE),
                  datum=gap(mid.increments(rho, energy, r0, SHIFT)[1], de, BALANCE),
                  reference=gap(r0+dr, rho, BALANCE))
    for key, values in ref.items():
        checks['mirror_'+key] = gap(values, values[mirror], BALANCE)
    direct = dr.astype(float), de.astype(float)
    packed = rho.astype(float)-float(r0), (e0+de).astype(float)-float(e0)
    for name, pair, limits in [('direct', direct, (1.e-15, 1.e-11)),
                               ('packed', packed, (2.e-13, 2.e-11))]:
        for key, raw, binary, limit in zip(('dr', 'de'), (dr, de), pair, limits):
            checks[name+'_'+key] = gap(comparison.decimal(binary), raw, limit)
            identical(binary, binary[mirror])
    return (dr, de), direct, packed, checks


def verify_table(rows, saved):
    """Compare the entire independent calculation, including low-order bits."""
    if len(rows) != len(saved):
        raise ValueError('missing pressure phase')
    for k, (row, old) in enumerate(zip(rows, saved)):
        if row.keys() != old.keys() or row['phase'] != k:
            raise ValueError('unexpected pressure table')
        identical(list(row.values()), [float(old[key]) for key in row])


def require_pressure(rows, ideals):
    decision = offline.decision(rows)
    if not decision['passed']:
        raise ValueError(f"offline pressure failures {decision['failures']}")
    decision['reflection'] = offline.reflection(rows, ideals)
    if len(rows) == replay.N:
        with (ROOT/'r331/phases.csv').open() as stream:
            verify_table(rows, list(csv.DictReader(stream)))
        if replay.failures([r['original_change'] for r in rows]) != [62, 66]:
            raise ValueError('changed original failure')
        decision['r331_identical'] = True
    return decision


def recover(args, ref):
    eos, water, state, r0, e0, ambient, fine = args
    raw, direct, packed, checks = routes(ref, r0, e0)
    n = len(ref['rho'])
    heos = dict(rho=water.rho, er=water.er, cv=water.cv)
    evaluate = offline.evaluator(eos, checks)
    evaluate(r0, comparison.AMBIENT)
    uniform, _ = offline.alternate(trace(0., 0.), args, evaluate, checks)
    identical((uniform['pressure'], uniform['dtemp']), (0., 0.))
    rows, ideals, repeats, conversions = [], [], [], []
    for k in range(n):
        mean = ref['rho'][k], ref['I'][k]
        bias, temp, residual = avg.invert(eos, mean, e0, ref['T_recovered'][k])
        x = raw[0][k], raw[1][k]
        ideal = replay.decimal_columns(args, x, checks, False).pressure(*x)
        with localcontext() as ctx:
            ctx.prec = 72
            repeat = mid.evaluate(eos, r0, fine, *x, comparison.FINE).pressure(*x)
        replay.accumulate(checks, inversion=gap(bias, ref['bias'][k], 1.e-12),
                          energy_residual=gap(residual, 0, BALANCE),
                          repeat=gap(repeat, ideal, 1.e-12))
        ideals.append(ideal)
        repeats.append(repeat)
        row = dict(phase=k, unrounded=float(ideal))
        original = []
        for name, (dr, de) in zip(offline.ROUTES, (direct, packed), strict=True):
            try:
                tr = trace(dr[k], de[k])
                slopes.verify_original(tr, heos)
                original.append(tr.pressure)
                out, jac = offline.alternate(tr, args, evaluate, checks)
                out['raw_error'] = float(D.from_float(out['pressure'])-ideal)
                audit = comparison.path_checks(state, water, *tr.x, out['pressure'],
                                               bias, temp, jac)
                replay.accumulate(checks, **audit)
                if name == 'direct':
                    tangent = mid.evaluate(eos, r0, ambient, *tr.x, comparison.STEP)
                    converted = tangent.pressure(*tr.x)
                    replay.accumulate(checks, conversion=gap(converted, ideal, 1.e-8))
                    conversions.append(converted-ideal)
                row.update({name+'_'+key: value for key, value in out.items()})
            except ValueError as exc:
                raise ValueError(f'n={n}, phase={k}, route={name}: {exc}') from exc
        row['original_change'] = original[1]-original[0]
        row['change'] = float(D.from_float(row['packed_pressure'])-D.from_float(row['direct_pressure']))
        rows.append(row)
    decision = require_pressure(rows, ideals)
    decision.update(checks=checks, locations_including_ambient=evaluate.cache_info().currsize)
    for name in offline.ROUTES:
        decision[name+'_native_error'] = offline.peak(rows, name+'_native_error')
    pressures = {name: comparison.decimal([row[name+'_pressure'] for row in rows])
                 for name in offline.ROUTES}
    return (np.array(ideals), np.array(repeats), raw, np.array(conversions),
            pressures, decision)


def compare(ref, saved, readings, modes, previous):
    """The decimal pressure alone defines the three measured fields."""
    midpoint, repeat, (dr, de), conversion, pressures, decision = readings
    if not decision['passed']:
        raise ValueError('pressure prerequisite')
    rho = ref['rho']
    n = len(rho)
    direct, packed = pressures['direct'], pressures['packed']
    # R329's sensitivity helper calls its binary input 'production'. Here
    # that slot receives the offline check only. Label it explicitly on disk.
    extra = dict(dr=dr, de=de, production=direct, conversion=conversion,
                 backend=direct-midpoint-conversion, repacking=packed-direct)
    grid, rows = comparison.analyze(ref, saved, midpoint, repeat, extra, modes, previous)
    for row in rows:
        row['offline_direct'] = row.pop('production')
        row['offline_packed'] = packed[row['phase']]
    grid['checks']['pressure'] = decision
    precision = grid['checks']['precision']
    change = force.measure(rho, packed-midpoint, avg.LENGTH/n)
    for name in ('midpoint', 'added'):
        binary = packed if name == 'midpoint' else packed-ref['bias']
        fields = dict(pressure=binary, **force.measure(rho, binary, avg.LENGTH/n))
        signs, leading = {}, {}
        for key, floor in comparison.FLOORS.items():
            values = np.array([r[name+'_'+key] for r in rows])
            signs[key] = mid.comparison(values, fields[key], floor)
            if key != 'pressure':
                predicted = np.array([r['limit_'+key] for r in rows])
                leading[key] = mid.comparison(values, predicted, floor)
        precision['packed_'+name+'_signs'] = signs
        grid[name+'_vs_limit'] = leading
    precision['packed_implementation'] = {k: float(max(abs(change[k]))) for k in baseline.FLOORS}
    if n == 64:
        grid['checks']['r329'] = {key: gap(grid['stats'][key]['accel']['rms'], value, 1.e-12)
                                  for key, value in COARSE.items()}
    return grid, rows


def generate(path):
    inputs()
    path.mkdir()
    args, ambient = comparison.setup()
    eos, water, _, r0, e0, jac, _ = args
    data = dict(digits=[DIGITS, 72], floors=comparison.FLOORS, ambient=ambient,
                manufactured=comparison.manufactured(), loops=baseline.manufactured(),
                uniform=comparison.uniform(args), grids=[])
    modes, data['point'] = comparison.point_control(eos, water, r0, jac)
    fourier = avg.spectrum(saved_table())
    means = comparison.read_fields(ROOT/'r325/phases.csv', ('rho', 'I', 'T_recovered', 'bias'))
    saved = comparison.read_fields(ROOT/'r328/phases.csv',
                                   (*baseline.FLOORS, 'rho_x', 'rho_y', 'force_loop'))
    previous = {}
    for n, ref in means.items():
        readings = recover(args, ref)
        print(n, 'pressure passed', readings[-1]['worst_Pa'], flush=True)
        grid, rows = compare(ref, saved[n], readings, modes, previous)
        grid['checks']['fourier'] = baseline.reinvert(eos, e0, ref, fourier, saved[n])
        previous = grid['stats']
        data['grids'].append(grid)
        if n == avg.GRIDS[-1]:
            data['close'] = {key: grid['relative']['added'][key] < .01 for key in ('accel', 'curl')}
        with (path/'phases.csv').open('a', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
            if not stream.tell():
                writer.writeheader()
            writer.writerows(rows)
        (path/'controls.json').write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
        print(n, 'mechanics passed', {k: v['accel']['rms'] for k, v in previous.items()}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    target = parser.parse_args().output
    with localcontext() as context:
        context.prec = DIGITS
        generate(target)
