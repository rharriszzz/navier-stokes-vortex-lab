"""R337. Offline comparison of two translation rules on identical cell means."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path

import CoolProp.CoolProp as CP
import numpy as np

from . import water_averages as avg, water_averages_check as averages
from . import water_covariance as static, water_covariance_rate as reading
from . import water_covariance_rate_check as prior
from . import water_fourth as op, water_fourth_moments as isolated
from . import water_midpoint as mid, water_midpoint_check as ref
from . import water_transport as volume, water_transport_check as baseline
from .water_averages_check import DIGITS, PRESSURE_FLOOR, RATE_FLOOR, ROOT, gap
from .water_gauss_check import budget
from .water_isobar import PRESSURE
from .water_repacking_check import accumulate
from .water_transport_check import BALANCE, SHIFT

INPUTS = {
    'r337/PLAN.md': '9334cbf3cc29a37cf8f7a3d555039b7d6ba28e31a0428c5343e79edcbdd39c69',
    'r336/REPLAY.md': '6a5bc14858ebedca9a5ae4de73d0914fc53522b9ea9520e4396d580fdf688451',
    'r336/resources.txt': '80c82eb99a9c0c6a6076250b8bd1d1457a2e3db8b4fd06110ba6dcb3dd16a87b',
    'r323/controls.json': 'c31fc247abaf1b5a5a0e047c45c1f319bb884e0897952b171b1a9d6e1ad42603',
    '../../physics_first/isobar_moments.py': 'f5fbdb03138bf0c9a73374a00f012f445dd5eca2be2657d7541a26fc0716c37d',
    '../../physics_first/isobar_moments_check.py': 'ef74fa1a39ea57702421eca189c09faec25e35f17783df859bd09f03b0dea690',
}
SCALARS = ('rho', 'J', 'total')
FLOORS = dict(rho=1.e-11, J=1.e-5, total=1.e-5)
PARTS = (*reading.Rate._fields, *prior.PARTS[1:])
TARGETS = dict(exact_adjusted=4, fourth_full=2, fourth_adjusted=4,
               added_full=4, added_adjusted=4, added_estimate=6,
               baseline_full=2, baseline_adjusted=2, centered_adjusted=2,
               **{'baseline_'+key: 2 for key in SCALARS},
               **{'added_'+key: 4 for key in SCALARS})


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def inputs():
    prior.inputs()
    for name, expected in INPUTS.items():
        if digest(ROOT/name) != expected:
            raise ValueError(f'changed input {name}')
    for line in (ROOT/'r336/resources.txt').read_text().splitlines():
        expected, sep, name = line.partition('  ')
        if sep and len(expected) == 64 and digest(ROOT.parents[1]/name) != expected:
            raise ValueError(f'changed R336 binding {name}')


def controls(n):
    """Bind previous signed profiles by (grid,phase), preserving decimal precision."""
    source = baseline.read_reference(ROOT/'r325/phases.csv')[n]
    flux = ref.read_fields(ROOT/'r326/phases.csv', (
        'rho_rate_x', 'rho_rate_y', 'I_rate_x', 'I_rate_y', 'density', 'energy', 'p_R', 'p_J',
        *(key+axis for key in ('reference', 'centered', 'transport') for axis in ('', '_x', '_y'))))[n]
    force = ref.read_fields(ROOT/'r335/phases.csv', ('rr', 'rj', 'jj', 'estimate_pressure',
                                                     'sum_pressure'))[n]
    rates = ref.read_fields(ROOT/'r336/phases.csv', (
        *reading.Third._fields, *(rule+'_'+key for rule in prior.RULES for key in PARTS)))[n]
    return source, flux, force, rates


def point_table(args, path):
    """Freeze independent smooth-limit coefficients before the first wave grid."""
    original = averages.saved_table()
    with (ROOT/'r320/isobar.csv').open() as stream:
        derivatives = np.array([(D(row['pr']), D(row['pe'])) for row in csv.DictReader(stream)])
    points, slopes, matrices, checks = [], [], [], {}
    for k, initial in enumerate(original):
        temp = avg.AMBIENT+2*avg.cosine(D(k)/256)
        pair = avg.liquid(args[0], temp, args[4])
        liquid = static.liquid_state(args[0], pair, args[4])
        ref.liquid_derivatives(args[2], CP.DmassT_INPUTS, float(pair[0]), float(liquid.temperature))
        accumulate(checks, point_pressure=gap(liquid.pressure, PRESSURE, PRESSURE_FLOOR),
                   point_energy=gap(liquid.residual, 0, BALANCE),
                   rho=gap(pair[0], initial[0], 1.e-12), J=gap(pair[1], initial[1], 1.e-6),
                   pr=gap(liquid.slopes.pr_e/derivatives[k, 0], 1, 1.e-8),
                   pe=gap(liquid.slopes.pe/derivatives[k, 1], 1, 1.e-8))
        points.append(pair)
        diff = reading.differential(pair, liquid)
        slopes.append(diff.slope)
        matrices.append(diff.matrix)
    fifth, change, errors = op.point_expansion(np.array(points), np.array(slopes), matrices)
    checks['point_chain'] = gap(errors, 0, BALANCE)
    with path.open('x', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(('phase', 'rho', 'J', 'p_R', 'p_J', 'rr', 'rj', 'jj', 'rho5', 'J5', 'change'))
        for k, point in enumerate(points):
            writer.writerow((k, *point, *slopes[k], *matrices[k], *fifth[k], change[k]))
    return checks


def predictions(path, n):
    """Reflect point derivatives with odd parity. No measured wave rates enter."""
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    if [int(row['phase']) for row in rows] != list(range(129)):
        raise ValueError('point table order')
    slopes = np.array([(D(r['p_R']), D(r['p_J'])) for r in rows])
    half = np.array([(D(r['rho5']), D(r['J5']), D(r['change'])) for r in rows])
    full = np.concatenate((half, -half[-2:0:-1]))
    fifth, change = full[:, :2], full[:, 2]
    scalar, p, exact = op.predictions(n, slopes, fifth, change)
    fields = dict(exact_adjusted=exact, added_full=sum(p), added_adjusted=sum(p),
                  added_x_full=p[0], added_y_full=p[1], fourth_adjusted=exact+sum(p))
    for i, key in enumerate(SCALARS[:2]):
        fields['added_'+key] = sum(scalar)[:, i]
        for j, axis in enumerate(('_x', '_y')):
            fields['added_'+key+axis] = scalar[j, :, i]
    return fields


def transport(u, modes):
    """Compare shared transfers, independent square differences and Fourier symbols."""
    n = len(u)
    h = avg.LENGTH/n
    cuts = op.wave(u)
    rates = np.array(cuts.rates())
    spectral = op.harmonic_rates(modes, n)
    checks = averages.audit(cuts)
    moved = op.wave(volume.shift_energy(u, SHIFT))
    checks['datum'] = gap(np.array(moved.rates()), volume.shift_energy(rates, SHIFT), BALANCE)
    y, x = np.indices((n, n))
    phase = (x+2*y) % n
    square = u[phase]
    for i, speed in enumerate(avg.SPEEDS):
        axis = 1-i
        label = 'xy'[i]
        actual = op.direct(square, speed, h, axis)
        checks['square_'+label] = gap(actual, rates[i][phase], BALANCE)
        checks['face_'+label] = gap(op.face(square, axis), cuts[i+1][phase], BALANCE)
        for j, key in enumerate(SCALARS[:2]):
            checks[key+'_'+label] = gap(rates[i, :, j], spectral[i, :, j], FLOORS[key])
    return rates, checks


def signed_rates(args, u, source, force, saved, values, directions):
    """Recheck both previous rules. Differentiate the two new directions independently."""
    n, h = len(u), avg.LENGTH/len(u)
    cache, audit, rows, slopes = {}, {}, [], []
    for k, mean in enumerate(u):
        pair = tuple(mean)
        if pair not in cache:
            cache[pair] = prior.local_states(args, mean, audit)
        states = cache[pair]
        diff = states[1]
        indices = prior.stencil(k, n)
        row, slope = prior.phase(args, states, u, values, k, force, source, audit)
        for key in reading.Third._fields:
            accumulate(audit, third=gap(row[key], saved[key][k], BALANCE))
        for name, v in directions.items():
            response = reading.rate(diff, u[indices], v[k], v[indices], h)
            if name in prior.RULES:
                for key, x in response.fields().items():
                    accumulate(audit, **{name: gap(x, saved[name+'_'+key][k], BALANCE)})
            else:
                row[name+'_full'] = response.full
                row[name+'_adjusted'] = response.adjusted
        rows.append(row)
        slopes.append(slope)
        if (k+1) % 32 == 0:
            print(n, k+1, 'phases checked', flush=True)
    fields = {key: np.array([row[key] for row in rows]) for key in rows[0]
              if key.startswith(('fourth_', 'added_'))}
    for name in prior.RULES:
        label = 'baseline' if name == 'transport' else name
        for part in prior.PARTS:
            fields[label+'_'+part] = saved[name+'_'+part]
    return fields, np.array(slopes), audit, len(cache)


def scalar_fields(fields, rates, slopes):
    """Keep the signed rates in both directions and the kinetic contribution."""
    kinetic = sum(w*w for w in avg.SPEEDS)/2
    for name, v in rates.items():
        r, j = sum(v).T
        fields[name+'_rho'] = r
        fields[name+'_J'] = j
        fields[name+'_total'] = j+kinetic*r
        for i, axis in enumerate(('_x', '_y')):
            fields[name+'_rho'+axis], fields[name+'_J'+axis] = v[i].T
    fields['added_density'] = slopes[:, 0]*fields['added_rho']
    fields['added_energy'] = slopes[:, 1]*fields['added_J']


def floor(key):
    for part in key.split('_'):
        if part in FLOORS:
            return FLOORS[part]
    return RATE_FLOOR


def statistics(fields, predicted, previous):
    """Each budget includes signs, signed addition and the mean-square cross term."""
    budgets = {}

    def combine(a, b, total):
        budgets[a+'+'+b] = dict(total=total, **budget(fields[a], fields[b], fields[total], floor(total)))

    for prefix in ('fourth_', 'added_'):
        for part in ('hessian', 'gradient'):
            key = prefix+part
            combine(key+'_x', key+'_y', key)
        combine(prefix+'hessian', prefix+'gradient', prefix+'estimate')
        combine(prefix+'full', prefix+'estimate', prefix+'adjusted')
    for name in ('exact', 'centered', 'baseline', 'fourth', 'added'):
        for part in ('rho', 'J'):
            key = name+'_'+part
            combine(key+'_x', key+'_y', key)
    for part in ('full', 'adjusted'):
        combine('added_x_'+part, 'added_y_'+part, 'added_'+part)
    combine('added_density', 'added_energy', 'added_full')
    for part in (*prior.PARTS, *SCALARS):
        combine('exact_'+part, 'baseline_'+part, 'centered_'+part)
        combine('exact_'+part, 'added_'+part, 'fourth_'+part)
    signs = {}
    for key, value in predicted.items():
        fields['leading_'+key] = value
        fields['gap_'+key] = fields[key]-value
        signs[key] = mid.comparison(fields[key], value, floor(key))
    stats = {key: averages.summary(row.astype(float), floor(key), previous.get(key))
             for key, row in fields.items()}
    relative = {key: stats['gap_'+key]['rms']/stats[key]['rms'] for key in predicted}
    ratios = {key: stats['added_'+key]['rms']/stats['exact_'+key]['rms']
              for key in ('full', 'adjusted')}
    return dict(stats=stats, budgets=budgets, prediction_signs=signs,
                relative=relative, transport_over_averaging=ratios)


def decision(grids):
    if tuple(g['n'] for g in grids) != avg.GRIDS:
        raise ValueError('three complete grids required')
    supported = {}
    for name, target in TARGETS.items():
        orders = [g['stats'][name]['order'] for g in grids[1:]]
        supported[name] = all(x is not None and abs(x-target) <= .25 for x in orders)
    close = {key: value < .01 for key, value in grids[-1]['relative'].items()}
    same = all(supported[key] for key in ('exact_adjusted', 'added_adjusted'))
    dominant = {}
    for key in ('full', 'adjusted'):
        ratios = [g['transport_over_averaging'][key] for g in grids]
        dominant[key] = ['transport' if r > 1 else 'averaging' if r < 1 else 'equal' for r in ratios]
    return dict(orders=supported, close=close, same_fourth_order=same, larger_rms=dominant)


def measure(args, n, previous, predicted):
    source, flux, force, saved = controls(n)
    modes, checks = avg.spectrum(averages.saved_table()), {}
    u, old, exact, centered, checks['reference'] = prior.rates(source, flux, modes)
    fourth, checks['transport'] = transport(u, modes)
    added = fourth-exact
    rates = dict(exact=exact, centered=centered, baseline=centered-exact,
                 fourth=fourth, added=added)
    directions = dict(**old, added_x=added[0], added_y=added[1])
    values = dict(fourth=sum(fourth), added=sum(added))
    fields, slopes, checks['liquid'], distinct = signed_rates(
        args, u, source, force, saved, values, directions)
    checks['R326'] = prior.validate_baseline(u, exact, centered, slopes, source, flux, saved)
    scalar_fields(fields, rates, slopes)
    mirror = (-np.arange(n)) % n
    checks['odd'] = max(gap(v, -v[mirror], BALANCE) for name, v in fields.items() if 'secant' not in name)
    result = statistics(fields, predicted, previous)
    rows = [dict(n=n, phase=k, **{key: value[k] for key, value in fields.items()}) for k in range(n)]
    return dict(n=n, distinct=distinct, checks=checks, **result), rows


def generate(output, stage):
    """Gate each grid on verified moments and an intact earlier profile."""
    inputs()
    archive, profile = output/'controls.json', output/'phases.csv'
    points = output/'points.csv'
    if stage == 'moments':
        output.mkdir()
        moments = isolated.verify()
        data = dict(digits=[DIGITS, 72], step=str(prior.STEP), pressure_floor=PRESSURE_FLOOR,
                    rate_floor=RATE_FLOOR, scalar_floors=FLOORS, moments=moments, grids=[])
        print('Exact moments and torque passed on all R323 water and cubic patterns')
    elif stage == 'points':
        data = json.loads(archive.read_text())
        if set(data['moments']) != {'water', 'cubic'} or data['grids']:
            raise ValueError('moment checks required first')
        (output/'points.started').touch(exist_ok=False)
        args, data['ambient'] = ref.setup()
        data['points'] = point_table(args, points)
        data['point_sha256'] = digest(points)
        print('Point series and independent coefficients checked', data['points'])
    else:
        n = int(stage)
        index = avg.GRIDS.index(n)
        data = json.loads(archive.read_text())
        if (set(data['moments']) != {'water', 'cubic'}
                or 'point_sha256' not in data or digest(points) != data['point_sha256']
                or [g['n'] for g in data['grids']] != list(avg.GRIDS[:index])
                or (index and digest(profile) != data['phases_sha256'])):
            raise ValueError('missing or altered earlier stage')
        (output/f'{n}.started').touch(exist_ok=False)
        predicted = predictions(points, n)
        args, _ = ref.setup()
        if not index:
            data.update(uniform=prior.uniform(args), mixed=prior.manufactured())
        previous = data['grids'][-1]['stats'] if index else {}
        grid, rows = measure(args, n, previous, predicted)
        data['grids'].append(grid)
        if n == avg.GRIDS[-1]:
            data['decision'] = decision(data['grids'])
        with profile.open('a' if index else 'x', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
            if not index:
                writer.writeheader()
            writer.writerows(rows)
        data['phases_sha256'] = digest(profile)
        print(n, 'adjusted RMS', {key: grid['stats'][key+'_adjusted']['rms']
                                  for key in ('exact', 'centered', 'fourth', 'added')})
        if 'decision' in data:
            print(data['decision'])
    archive.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('stage', choices=('moments', 'points', '64', '128', '256'))
    cli = parser.parse_args()
    with localcontext() as context:
        context.prec = DIGITS
        generate(cli.output, cli.stage)
