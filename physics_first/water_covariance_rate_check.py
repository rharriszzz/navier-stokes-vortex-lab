"""R336. Compare instantaneous pressure rates at identical water cell means."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path

import CoolProp.CoolProp as CP
import numpy as np

from . import water_averages as avg, water_averages_check as averages
from . import water_covariance as static, water_covariance_check as prior
from . import water_covariance_rate as op
from . import water_midpoint as mid, water_midpoint_check as ref
from . import water_transport as volume, water_transport_check as baseline
from .water_averages_check import DIGITS, PRESSURE_FLOOR, RATE_FLOOR, ROOT, gap
from .water_gauss_check import budget
from .water_isobar import PRESSURE
from .water_repacking_check import accumulate
from .water_transport_check import BALANCE, SHIFT

INPUTS = {
    'r336/PLAN.md': '6c7f2895adbe7a41156963df7d1376b5f5fa36bbe7cd457d7b0bcef44e30868f',
    'r335/REPLAY.md': 'eb3a103144baefed7f0f9ff7d7af2a5b52caf7e9dae40dc43941f83f324c27e3',
    'r335/resources.txt': '6b4ebcad86921fe1b3fb255e93fccf3e0e5b11f2efdaa23111b892a753faf0fb',
    'r325/phases.csv': 'f4280fa6cbc6846a1c82bfe2d8320994b20d039b63b1a716365eea2c5e75bc75',
    'r326/phases.csv': '5fa8e166c69b97ced486681fcd8f34393283dae57582d729c65c39099678bc2b',
    'r320/isobar.csv': 'bd324c94dbae6f3470dbbf886429745b4b11f78e351d73d4e782999f3aa6e000',
}
STEP = D('1e-10')
RULES = ('exact', 'centered', 'transport')
PARTS = ('full', 'hessian', 'gradient', 'estimate', 'adjusted')
TARGETS = dict(exact_adjusted=4, transport_estimate=4, centered_adjusted=2, transport_adjusted=2)


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')
    for line in (ROOT/'r335/resources.txt').read_text().splitlines():
        digest, sep, name = line.partition('  ')
        if sep and len(digest) == 64 and sha256((ROOT.parents[1]/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed R335 binding {name}')


def manufactured():
    """Differentiate a square integral directly for p = R²J + c R J²."""
    h = D('.125')
    a = h/(2*D(3).sqrt())

    def value(x, y):
        return 3+2*x-y, 5+4*x+3*y

    def change(x, y):
        return 1-3*x+2*y, -2+x+5*y

    offsets = ((-h, 0), (h, 0), (0, -h), (0, h))
    neighbors = [value(*z) for z in offsets]
    rates = [change(*z) for z in offsets]
    checks = {}
    for c in (-1, 0, 2):
        def slope(r, j):
            return 2*r*j+c*j*j, r*r+2*c*r*j

        r, j = value(D(0), D(0))
        matrix = static.Hessian(2*j, 2*r+2*c*j, 2*c*r)
        diff = op.Differential(slope(r, j), matrix, op.Third(*map(D, (0, 2, 2*c, 0))))
        center = change(D(0), D(0))
        result = op.rate(diff, neighbors, center, rates, h)
        # Two Gauss nodes per axis integrate the cubic and its rate exactly.
        varying = fixed = D(0)
        for x in (-a, a):
            for y in (-a, a):
                pr, pj = slope(*value(x, y))
                dr, dj = change(x, y)
                varying += (pr*dr+pj*dj)/4
                fixed += (pr*center[0]+pj*center[1])/4
        checks[str(c)] = max(gap(result.adjusted, varying, BALANCE),
                             gap(result.hessian, fixed-result.full, BALANCE),
                             gap(result.gradient, varying-fixed, BALANCE))
    return checks


def predictions(n, source, saved):
    """Differentiate the independent point table, with no mean-state derivatives."""
    half = averages.saved_table()
    with (ROOT/'r320/isobar.csv').open() as stream:
        slopes = np.array([(D(row['pr']), D(row['pe'])) for row in csv.DictReader(stream)])
    a = np.column_stack(volume.sensitivities(half, *slopes.T))
    modes = avg.spectrum(np.column_stack((half, a)))
    cosine = [avg.cosine(D(k)/n) for k in range(n)]
    sine = [avg.sine(D(k)/n) for k in range(n)]
    h, kappa = avg.LENGTH/n, 2*avg.PI/avg.LENGTH
    omega = kappa*(avg.SPEEDS[0]+2*avg.SPEEDS[1])
    factor = -5*omega*(h*kappa)**2/24
    values = []
    for k in range(n):
        # aθ·qθθ and a·qθθθ are sufficient by the constant pressure identity.
        da = sum(-m*sine[m*k % n]*row[2:] for m, row in enumerate(modes))
        d2 = sum(-m*m*cosine[m*k % n]*row[:2] for m, row in enumerate(modes))
        d3 = sum(m**3*sine[m*k % n]*row[:2] for m, row in enumerate(modes))
        mixed = sum(da*d2)
        projected = sum(a[min(k, n-k)*(256//n)]*d3)
        values.append((factor*(-projected-3*mixed), 2*factor*mixed, projected))
    hessian, gradient, third = np.array(values).T
    leading = volume.leading(third, source['leading_rate'])
    checks = {key: gap(row, saved['leading_'+key], RATE_FLOOR) for key, row in leading.items()}
    checks['opposite'] = gap(hessian+gradient, -source['leading_rate'], RATE_FLOOR)
    result = {}
    for key in ('exact', 'centered'):
        result[key+'_hessian'] = hessian
        result[key+'_gradient'] = gradient
        result[key+'_estimate'] = -source['leading_rate']
    for key in ('transport', 'centered'):
        result[key+'_adjusted'] = saved['leading_transport']
    return result, checks, modes[:, :2]


def stencil(k, n):
    return [(k+i) % n for i in (-1, 1, -2, 2)]


def square_checks(u, flux):
    """Test the phase stencil against the actual periodic square on both axes."""
    n = len(u)
    j, i = np.indices((n, n))
    phase = (i+2*j) % n
    indices = np.array(stencil(phase, n))
    cells = u[phase]
    errors = {}
    for axis, w in enumerate(avg.SPEEDS):
        left = np.roll(phase, 1, axis=1-axis)
        right = np.roll(phase, -1, axis=1-axis)
        if not np.array_equal(indices[2*axis:2*axis+2], [left, right]):
            raise ValueError('periodic neighbor map')
        outgoing = w*(cells+u[right])/2
        incoming = np.roll(outgoing, 1, axis=1-axis)
        direct = (incoming-outgoing)*n/avg.LENGTH
        errors['xy'[axis]] = gap(direct, flux[axis][phase], BALANCE)
    return errors


def rates(source, saved, modes):
    """Check stored inputs and reconstruct both centered transfers across the seams."""
    u = np.column_stack((source['rho'], source['I']))
    exact = np.column_stack((source['rho_rate'], source['I_rate']))
    half = np.array([exact/2, exact/2])
    square = volume.centered(u)
    flux = np.array(square.rates())
    checks = dict(faces=baseline.audit_faces(square),
                  harmonic=baseline.harmonic_checks(u, half, modes))
    for i, suffix in enumerate(('_x', '_y')):
        old = np.column_stack((saved['rho_rate'+suffix], saved['I_rate'+suffix]))
        checks['rates'+suffix] = gap(flux[i], old, BALANCE)
    _, checks['symmetry'] = baseline.reflection(u, source['T_recovered'], source['bias'], half, flux)
    checks['square'] = square_checks(u, flux)
    # Each scalar and its rate is recovered from the identical total-energy split.
    kinetic = sum(w*w for w in avg.SPEEDS)/2
    centered = sum(flux)
    for key, pairs in [('mean', u), ('exact', exact), ('centered', centered)]:
        rho, energy = pairs.T
        total = energy+kinetic*rho
        checks['kinetic_'+key] = gap(total-kinetic*rho, energy, BALANCE)
        if key != 'mean':
            checks['inventory_'+key] = max(gap(sum(col), 0, BALANCE)
                                           for col in (rho, energy, total, *(w*rho for w in avg.SPEEDS)))
    return u, dict(exact=exact, centered=centered, transport=centered-exact), half, flux, checks


def secant(args, mean, neighbors, rate, neighbor_rates, matrix, h, checks):
    """Difference complete static readings. No third derivatives or analytic rate calls."""
    eos, _, flash, _, datum, _, _ = args

    def reading(step):
        center = mean+step*rate
        edges = neighbors+step*neighbor_rates
        liquid = static.liquid_state(eos, center, datum)
        ref.liquid_derivatives(flash, CP.DmassT_INPUTS, float(center[0]), float(liquid.temperature))
        accumulate(checks, secant_energy=gap(liquid.residual, 0, BALANCE))
        moved = liquid.hessian(center)
        estimate = static.estimate(moved, *edges, h).pressure
        # Freeze the four neighbors, then freeze the center instead.
        return np.array([liquid.pressure, static.estimate(moved, *neighbors, h).pressure,
                         static.estimate(matrix, *edges, h).pressure, estimate,
                         liquid.pressure+estimate])

    return dict(zip(PARTS, (reading(STEP)-reading(-STEP))/(2*STEP), strict=True))


def uniform(args):
    mean = np.array([args[3], D(0)])
    zero = np.array([D(0), D(0)])
    h = D('.01')
    liquid = static.liquid_state(args[0], mean, args[4])
    d = op.differential(mean, liquid)
    result = op.rate(d, [mean]*4, zero, [zero]*4, h)
    return dict(pressure=gap(liquid.pressure, PRESSURE, PRESSURE_FLOOR),
                rate=max(gap(x, 0, BALANCE) for x in result.fields().values()),
                estimate=gap(static.estimate(d.matrix, *([mean]*4), h).pressure, 0, BALANCE))


def local_states(args, mean, checks):
    """Re-invert the mean at both precisions, with no saved temperature guess."""
    eos, _, _, _, datum, _, _ = args
    liquid = static.liquid_state(eos, mean, datum)
    d = op.differential(mean, liquid)
    shifted = op.differential(prior.shifted(mean), liquid)
    with localcontext() as ctx:
        ctx.prec = 72
        fine = static.liquid_state(eos, mean, datum)
        repeat = op.differential(mean, fine)
        accumulate(checks, pressure72=gap(liquid.pressure, fine.pressure, PRESSURE_FLOOR),
                   energy=gap(liquid.residual, 0, BALANCE), energy72=gap(fine.residual, 0, BALANCE))
        for field in ('matrix', 'third'):
            for name, a, b in zip(getattr(d, field)._fields, getattr(d, field),
                                  getattr(repeat, field), strict=True):
                error = gap(a/b, 1, 1.e-12) if b else gap(a, 0, BALANCE)
                accumulate(checks, **{name+'_repeat': error})
    return liquid, d, shifted, repeat


def phase(args, states, u, v, k, old, source, checks):
    n = len(u)
    h = avg.LENGTH/n
    indices = stencil(k, n)
    mean, neighbors = u[k], u[indices]
    liquid, d, shifted, repeat = states
    pressure = liquid.pressure-PRESSURE
    estimate = static.estimate(d.matrix, *neighbors, h).pressure
    accumulate(checks, pressure=gap(pressure, source['bias'][k], PRESSURE_FLOOR),
               temperature=gap(liquid.temperature, source['T_recovered'][k], BALANCE),
               estimate=gap(estimate, old['estimate_pressure'][k], PRESSURE_FLOOR),
               adjusted=gap(pressure+estimate, old['sum_pressure'][k], PRESSURE_FLOOR),
               matrix=max(gap(x, old[key][k], BALANCE)
                          for key, x in d.matrix._asdict().items()))
    row = dict(n=n, phase=k, **d.third._asdict())
    direct = {}
    for name, field in v.items():
        center, edges = field[k], field[indices]
        result = op.rate(d, neighbors, center, edges, h)
        back = op.rate(d, neighbors, -center, -edges, h)
        moved = op.rate(shifted, volume.shift_energy(neighbors, SHIFT), prior.shifted(center),
                        volume.shift_energy(edges, SHIFT), h)
        with localcontext() as ctx:
            ctx.prec = 72
            fine = op.rate(repeat, neighbors, center, edges, h)
            if name == 'transport':
                direct[name] = {part: direct['centered'][part]-direct['exact'][part]
                                for part in PARTS}
            else:
                direct[name] = secant(args, mean, neighbors, center, edges, repeat.matrix, h, checks)
        accumulate(checks, **averages.check_flash(args[2], mean, center, args[4], pressure,
                   liquid.temperature, liquid.slopes.pr_e, liquid.slopes.pe, result.full))
        for key, value in result.fields().items():
            row[name+'_'+key] = value
            accumulate(checks, reversal=gap(value, -getattr(back, key), BALANCE),
                       datum=gap(value, getattr(moved, key), BALANCE),
                       rate72=gap(value, getattr(fine, key), RATE_FLOOR))
        for key, value in direct[name].items():
            row[name+'_secant_'+key] = value
            err = gap(value, getattr(result, key), RATE_FLOOR)
            accumulate(checks, **{name+'_secant_'+key: err})
    return row, d.slope


def validate_baseline(u, half, flux, slopes, source, saved, fields):
    """Use the R326 pressure budget in its original specific-energy coordinates."""
    a, b = np.array(slopes).T
    pr = a+b*u[:, 1]/u[:, 0]
    pe = b*u[:, 0]
    full = volume.budget(u, half, flux, pr, pe)
    checks = {key: gap(value, saved[key], RATE_FLOOR) for key, value in full.items()}
    checks.update(p_R=gap(a, saved['p_R'], BALANCE), p_J=gap(b, saved['p_J'], BALANCE))
    checks.update(baseline.audit_budget(volume.centered(u), half, (pr, pe), full, source['rate']))
    for key, original in zip(RULES, ('reference', 'centered', 'transport'), strict=True):
        checks[key+'_full'] = gap(fields[key+'_full'], full[original], BALANCE)
    return checks


def statistics(fields, predicted, previous):
    """Retain signed additions, the cross terms and the unresolved phases."""
    budgets = {}
    for rule in RULES:
        values = {part: fields[rule+'_'+part] for part in PARTS}
        budgets[rule+'_estimate'] = budget(values['hessian'], values['gradient'],
                                           values['estimate'], RATE_FLOOR)
        budgets[rule+'_adjusted'] = budget(values['full'], values['estimate'],
                                           values['adjusted'], RATE_FLOOR)
        for part in ('gradient', 'hessian'):
            key = rule+'_'+part
            budgets[key] = budget(fields[key+'_x'], fields[key+'_y'], fields[key], RATE_FLOOR)
    for part in (*op.Rate._fields, *PARTS[1:]):
        budgets['centered_from_'+part] = budget(fields['exact_'+part], fields['transport_'+part],
                                               fields['centered_'+part], RATE_FLOOR)
    signs = {}
    for key, value in predicted.items():
        signs[key] = mid.comparison(fields[key], value, RATE_FLOOR)
        fields['leading_'+key] = value
        fields['gap_'+key] = fields[key]-value
    stats = {key: averages.summary(x.astype(float), RATE_FLOOR, previous.get(key))
             for key, x in fields.items()}
    relative = {key: stats['gap_'+key]['rms']/stats[key]['rms'] for key in predicted}
    ratios = {key: stats[key+'_adjusted']['rms']/stats[key+'_full']['rms'] for key in RULES}
    return dict(stats=stats, ratios=ratios, relative=relative, budgets=budgets, prediction_signs=signs)


def decision(grids):
    if tuple(item['n'] for item in grids) != avg.GRIDS:
        raise ValueError('three ordered grids required')
    supported = {}
    for key, order in TARGETS.items():
        orders = [item['stats'][key]['order'] for item in grids[1:]]
        supported[key] = all(x is not None and abs(x-order) <= .25 for x in orders)
    ratios = [item['ratios']['exact'] for item in grids]
    close = {key: value < .01 for key, value in grids[-1]['relative'].items()}
    survives = all(supported[k] and close[k] for k in ('centered_adjusted', 'transport_adjusted'))
    return dict(orders=supported, close=close, transport_survives=survives,
                averaging_canceled=supported['exact_adjusted'] and ratios[0] > ratios[1] > ratios[2])


def measure(args, n, previous):
    source = baseline.read_reference(ROOT/'r325/phases.csv')[n]
    saved = ref.read_fields(ROOT/'r326/phases.csv', (
        'rho_rate_x', 'rho_rate_y', 'I_rate_x', 'I_rate_y', 'density', 'energy', 'p_R', 'p_J',
        *(name+axis for name in ('reference', 'centered', 'transport') for axis in ('', '_x', '_y')),
        'leading_reference', 'leading_centered', 'leading_transport',
        'leading_transport_x', 'leading_transport_y'))[n]
    old = ref.read_fields(ROOT/'r335/phases.csv', ('rr', 'rj', 'jj', 'estimate_pressure', 'sum_pressure'))[n]
    predicted, spectral, modes = predictions(n, source, saved)
    u, v, half, flux, checks = rates(source, saved, modes)
    checks['leading'] = spectral
    audit, cache, rows, slopes = {}, {}, [], []
    for k, mean in enumerate(u):
        try:
            pair = tuple(mean)
            if pair not in cache:
                cache[pair] = local_states(args, mean, audit)
            row, slope = phase(args, cache[pair], u, v, k, old, source, audit)
        except (ValueError, ArithmeticError) as exc:
            raise ValueError(f'n={n}, phase={k}, {exc}') from exc
        rows.append(row)
        slopes.append(slope)
        if (k+1) % 32 == 0:
            print(n, k+1, 'phases checked', flush=True)
    checks['liquid'] = audit
    fields = {key: np.array([row[key] for row in rows]) for key in rows[0]
              if key.startswith(RULES) and '_secant_' not in key}
    checks['baseline'] = validate_baseline(u, half, flux, slopes, source, saved, fields)
    mirror = (-np.arange(n)) % n
    checks['odd'] = max(gap(x, -x[mirror], BALANCE) for x in fields.values())
    result = statistics(fields, predicted, previous)
    for k, row in enumerate(rows):
        row.update({name: value[k] for name, value in fields.items()})
    return dict(n=n, distinct=len(cache), checks=checks, **result), rows


def generate(output, n):
    """One command per grid. Refuse repeated, missing or altered earlier stages."""
    inputs()
    index = avg.GRIDS.index(n)
    archive, profile = output/'controls.json', output/'phases.csv'
    if index == 0:
        output.mkdir()
        data = dict(digits=[DIGITS, 72], step=str(STEP), rate_floor=RATE_FLOOR,
                    pressure_floor=PRESSURE_FLOOR, grids=[])
    else:
        data = json.loads(archive.read_text())
        if ([item['n'] for item in data['grids']] != list(avg.GRIDS[:index])
                or data['phases_sha256'] != sha256(profile.read_bytes()).hexdigest()):
            raise ValueError('missing or altered earlier grid')
    (output/f'{n}.started').touch(exist_ok=False)
    args, ambient = ref.setup()
    if not index:
        data.update(ambient=ambient, uniform=uniform(args), mixed=manufactured(),
                    averages=averages.manufactured(), centered=baseline.manufactured())
    previous = data['grids'][-1]['stats'] if index else {}
    grid, rows = measure(args, n, previous)
    data['grids'].append(grid)
    if n == avg.GRIDS[-1]:
        data['decision'] = decision(data['grids'])
    with profile.open('a', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        if not index:
            writer.writeheader()
        writer.writerows(rows)
    data['phases_sha256'] = sha256(profile.read_bytes()).hexdigest()
    archive.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
    print(n, 'adjusted RMS', {k: grid['stats'][k+'_adjusted']['rms'] for k in RULES})
    if 'decision' in data:
        print(data['decision'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('n', type=int, choices=avg.GRIDS)
    cli = parser.parse_args()
    with localcontext() as context:
        context.prec = DIGITS
        generate(cli.output, cli.n)
