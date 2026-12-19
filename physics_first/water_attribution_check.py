"""R333. Attribute the added R332 pressure force at one instant."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path

import CoolProp.CoolProp as CP
import numpy as np

from . import water_attribution as op, water_averages as avg, water_midpoint as mid
from . import water_midpoint_check as prior, water_midpoint_force_check as replay
from . import water_derivatives as slopes, water_force as force, water_force_check as base
from .water_averages_check import DIGITS, ROOT, gap
from .water_derivatives_check import relative_columns
from .water_isobar import AMBIENT, PRESSURE
from .water_repacking_check import accumulate
from .water_transport_check import BALANCE

INPUTS = {
    'r333/PLAN.md': 'b62f611c556a1880f1f5c621afeaa2f98e2fc859dfdda6fa38ec766a4778c0fb',
    'r332/REPLAY.md': '268b5bbe9f6d68dae2e61fee9aa98886ec17df30fef52c60723d8efedda5d3ef',
    'r332/resources.txt': 'f717bdc33c659aa40c67bb9c7cc9757d02dfab7ff2a932d2b4a42413b65106d5',
}
PARTS = op.Split._fields
FIELDS = (*prior.FLOORS, 'force_loop')


def inputs():
    replay.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')
    for line in (ROOT/'r332/resources.txt').read_text().splitlines():
        digest, sep, name = line.partition('  ')
        if sep and len(digest) == 64 and sha256((ROOT.parents[1]/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed R332 binding {name}')
    grids = json.loads((ROOT/'r332/controls.json').read_text())['grids']
    if (tuple(g['n'] for g in grids) != avg.GRIDS
            or not all(g['checks']['pressure']['passed'] for g in grids)
            or not grids[1]['checks']['pressure']['r331_identical']):
        raise ValueError('R332 pressure prerequisite')


class Polynomial:
    """Curved energy makes tangent and actual midpoint temperatures differ."""
    def __init__(self, c, d, ell):
        self.c, self.d, self.ell = c, d, ell

    def pressure_energy(self, r, t):
        x, y = r-998, t-AMBIENT
        p = 7*x+11*y+x*x+self.d*x*y+self.ell*x**3
        return PRESSURE+p, 2*x+4*y+self.c*x*x


def manufactured():
    result = {}
    ambient = mid.Columns(*map(D, (7, 11, 2, 4)))
    for c, d, ell in ((0, 0, 0), (0, 0, 1), (2, 2, 1), (2, 2, 2), (2, -2, 0)):
        model = Polynomial(c, d, ell)
        p = op.Curvature(*map(D, (2, d, 0, 6*ell, 0, 0, 0)))
        e = op.Curvature(*map(D, (2*c, 0, 0, 0, 0, 0, 0)))
        for a in (D('.25'), D('-.25')):
            b = 6*a
            exact = model.pressure_energy(998+a, AMBIENT+(b-2*a-c*a*a)/4)[0]-PRESSURE
            reading = op.sample(model, D(998), D(0), ambient, a, b, prior.STEP)
            expected = (c*d*a**3/16, (c*d-4*ell)*a**3/16)
            for actual in (reading.errors(exact), op.cubic(ambient, p, e, a, b)):
                for name, x, y in zip(PARTS, actual, expected, strict=True):
                    accumulate(result, **{name: gap(x, y, BALANCE)})
    return result


def path(state, water, dr, de, end, temp):
    """Independent eight-node integration to the supplied endpoint."""
    a, b = float(dr), float(de)

    def flash(z):
        return prior.liquid_derivatives(state, CP.DmassUmass_INPUTS,
                                        water.rho+z*a, water.e+z*b)

    integral = 0.
    for x, weight in zip(*prior.RULE):
        pr, pe = flash((1+x)/2)
        integral += weight*(pr*a+pe*b)/2
    flash(1.)
    return dict(integral=gap(integral, float(end), .003),
                endpoint=gap(state.p()-float(PRESSURE), float(end), .003),
                temperature=gap(state.T(), float(temp), 1.e-7))


def recover(args, a, b, full, temp, checks):
    """Check both endpoints, the midpoint differential and the full contraction."""
    eos, water, state, r0, e0, ambient, fine = args
    x = op.sample(eos, r0, e0, ambient, a, b, prior.STEP)
    with localcontext() as ctx:
        ctx.prec = 72
        repeat = op.sample(eos, r0, e0, fine, a, b, prior.FINE)
    j = x.slopes
    analytic = slopes.coefficients(x.rho, x.solved, avg.jet(eos, x.rho, x.solved)[2])
    if j.er_t >= 0 or min(j.pr_e, j.pe) <= 0:
        raise ValueError('liquid slope signs')
    accumulate(checks, **relative_columns(analytic, j))
    pr, pe = prior.liquid_derivatives(state, CP.DmassT_INPUTS, float(x.rho), float(x.solved))
    p, e = eos.pressure_energy(x.rho, x.solved)
    accumulate(checks, energy=gap(e-e0, b/2, BALANCE), residual=gap(x.residual, 0, BALANCE),
               half_pressure=gap(p-PRESSURE, x.half_pressure, BALANCE),
               energy72=gap(repeat.residual, 0, BALANCE),
               half72=gap(repeat.half_pressure, x.half_pressure, 1.e-12),
               T72=gap(repeat.solved, x.solved, BALANCE),
               H72=gap(repeat.H, x.H, 1.e-12), M72=gap(repeat.M, x.M, 1.e-12),
               series=gap(analytic.pressure(a, b), x.H, 1.e-12),
               contraction=gap(j.pr_e*a+j.pe*b, x.H, BALANCE),
               native_pr=gap(pr/float(j.pr_e), 1., 1.e-8),
               native_pe=gap(pe/float(j.pe), 1., 1.e-8),
               native_H=gap(pr*float(a)+pe*float(b), float(x.H), 1.e-5))
    for label, scale, end, t in [('half', 2, x.half_pressure, x.solved), ('full', 1, full, temp)]:
        audit = path(state, water, a/scale, b/scale, end, t)
        accumulate(checks, **{label+'_'+k: v for k, v in audit.items()})
    return x, repeat


def uniform(args):
    checks = {}
    x, _ = recover(args, D(0), D(0), D(0), AMBIENT, checks)
    checks['zero'] = max(gap(v, 0, BALANCE) for v in
                         (x.H, x.M, x.solved-AMBIENT, x.estimated-AMBIENT, x.half_pressure))
    return checks


def point_control(args, terms):
    """Use R320 only to predict the smooth limit, never to form a grid pressure."""
    eos, _, _, r0, e0, ambient, _ = args
    with (ROOT/'r320/isobar.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if [int(row['phase']) for row in rows] != list(range(129)):
        raise ValueError('unexpected R320 keys')
    checks, endpoint, profiles = {}, {}, []
    for k, row in enumerate(rows):
        r, b, t = (D(row[key]) for key in ('rho', 's', 'T'))
        a = r-r0
        x, _ = recover(args, a, b, D(0), t, checks)
        accumulate(checks, saved=gap(x.M, D(row['midpoint_Pa']), 1.e-5))
        profiles.append((r, *x.errors(D(0))))
        if k in (0, 128):
            if t != AMBIENT+(2 if k == 0 else -2):
                raise ValueError('unexpected endpoint')
            records = []
            for den in (1, 2, 4, 8):
                dr, de = a/den, b/den
                full, temp, residual = avg.invert(eos, (r0+dr, (r0+dr)*de), e0,
                                                  AMBIENT+ambient.temperature(dr, de))
                accumulate(checks, endpoint_residual=gap(residual, 0, BALANCE))
                if den == 1:
                    accumulate(checks, point_isobar=gap(full, 0, 1.e-12))
                    value = x
                else:
                    value, _ = recover(args, dr, de, full, temp, checks)
                record = dict(scale=1/den)
                for name, measured, leading, original in zip(
                        PARTS, value.errors(full), op.cubic(ambient, *terms, dr, de),
                        op.cubic(ambient, *terms, a, b), strict=True):
                    gap(leading*den**3, original, BALANCE)
                    record[name] = dict(measured=float(measured), leading=float(leading),
                                        scaled_gap=float((measured-leading)*den**3))
                records.append(record)
            endpoint[str(k)] = records
    modes, limits = {}, {}
    values = np.array(profiles)
    for i, name in enumerate(PARTS, 1):
        modes[name] = avg.spectrum(values[:, [0, i]])
        hot, cold = values[0, i], values[-1, i]
        limits[name] = dict(hot=float(hot), cold=float(cold), span=float(hot-cold),
                            lower_bound=float(op.lower_bound(hot, cold)),
                            resolved=bool(abs(hot-cold) > prior.FLOORS['pressure']))
    return modes, dict(checks=checks, shrinking=endpoint, limits=limits)


def pressures(args, ref, saved, terms):
    r0, e0, ambient = args[3:6]
    (dr, de), _, _, checks = replay.routes(ref, r0, e0)
    n = len(dr)
    for key, array in (('dr', dr), ('de', de), ('full_pressure', ref['bias'])):
        checks['saved_'+key] = gap(array, saved[key], BALANCE)
    rows, repeats = [], []
    for k, (a, b) in enumerate(zip(dr, de, strict=True)):
        full = ref['bias'][k]
        try:
            x, repeat = recover(args, a, b, full, ref['T_recovered'][k], checks)
            accumulate(checks, saved_M=gap(x.M, saved['midpoint_pressure'][k], BALANCE),
                       signed=gap(sum(x.errors(full)), saved['added_pressure'][k], BALANCE))
        except (ValueError, ArithmeticError) as exc:
            raise ValueError(f'pressure at n={n}, phase={k}: {exc}') from exc
        rows.append(dict(n=n, phase=k, rho_half=x.rho, tangent_T=x.estimated,
                         solved_T=x.solved, delta_T=x.estimated-x.solved,
                         half_pressure=x.half_pressure, H=x.H, **x.slopes._asdict(),
                         **{'cubic_'+key: v for key, v in op.cubic(ambient, *terms, a, b)._asdict().items()}))
        repeats.append(repeat.errors(full))
    h = np.array([r['H'] for r in rows])
    checks['reflection'] = gap(h, h[(-np.arange(n)) % n], BALANCE)
    errors = op.Split(saved['midpoint_pressure']-h, h-ref['bias'])
    return rows, errors, op.Split(*np.array(repeats).T), checks


def budget(first, second, total, floor):
    """Check addition on one lattice, including cancellation of opposite signs."""
    add = gap(first+second, total, BALANCE)
    info = mid.budget(first, second, total, floor)
    gap(info['square_residual'], 0., BALANCE)
    return dict(addition=add, cross=info['cross'], square_residual=info['square_residual'],
                contributions=info['full_vs_added'], temperature_vs_sum=info['full_vs_midpoint'],
                quadrature_vs_sum=mid.comparison(second, total, floor))


def mechanics(rho, errors, repeats, saved, modes, previous):
    """All pressures use identical face masses. Check the signed R332 sum directly."""
    n = len(rho)
    h = avg.LENGTH/n
    fields, checks, budgets, relative = {}, {}, {}, {}
    total = {k: saved['added_'+k] for k in FIELDS}
    for name, p, again in zip(PARTS, errors, repeats, strict=True):
        values = force.measure(rho, p, h)
        change = force.measure(rho, again-p, h)
        checks[name] = dict(balance=base.balances(rho, p, values),
                            square=base.square(rho, p, h, values),
                            precision={k: gap(change[k], 0, v) for k, v in base.FLOORS.items()})
        checks[name]['precision']['pressure'] = gap(again, p, 1.e-12)
        fields[name] = dict(pressure=p, **values)
        limit = mid.leading(modes[name], n)
        fields[name+'_limit'] = limit
        fields[name+'_gap'] = {k: values[k]-v for k, v in limit.items()}
    # Measure the sum independently of the archived jumps and of both parts.
    p = sum(errors)
    summed = force.measure(rho, p, h)
    checks['added'] = dict(balance=base.balances(rho, p, summed), square=base.square(rho, p, h, summed))
    fields['added'] = dict(pressure=p, **summed)
    checks['r332'] = {k: gap(fields['added'][k], total[k], BALANCE) for k in FIELDS}
    checks['loop_sum'] = gap(sum(fields[name]['force_loop'] for name in PARTS),
                             total['force_loop'], BALANCE)
    for k, floor in prior.FLOORS.items():
        budgets[k] = budget(*(fields[name][k] for name in PARTS), total[k], floor)
    stats = {name: prior.describe(group, previous.get(name, {})) for name, group in fields.items()}
    floors = dict(prior.FLOORS, accel=prior.FLOORS['accel_x'], force=prior.FLOORS['force_x'])
    for name in PARTS:
        relative[name] = {}
        for k, values in stats[name+'_gap'].items():
            rms = stats[name][k]['rms']
            relative[name][k] = values['rms']/rms if rms > floors[k] else None
    checks['limit_sum'] = {k: gap(sum(fields[name+'_limit'][k] for name in PARTS),
                                  saved['limit_'+k], BALANCE) for k in base.FLOORS}
    return dict(n=n, stats=stats, checks=checks, budget=budgets, relative=relative), fields


def generate(path):
    inputs()
    path.mkdir()
    args, ambient = prior.setup()
    terms = op.ambient_terms(args[0], args[3])
    data = dict(digits=[DIGITS, 72], floors=prior.FLOORS, ambient=ambient,
                manufactured=manufactured(), loops=base.manufactured(), uniform=uniform(args), grids=[])
    modes, data['point'] = point_control(args, terms)
    print('Point limits', data['point']['limits'], flush=True)
    means = prior.read_fields(ROOT/'r325/phases.csv', ('rho', 'I', 'T_recovered', 'bias'))
    saved = prior.read_fields(ROOT/'r332/phases.csv',
                              ('dr', 'de', 'full_pressure', 'midpoint_pressure',
                               *('added_'+k for k in FIELDS), *('limit_'+k for k in base.FLOORS)))
    previous = {}
    for n in avg.GRIDS:
        rows, errors, repeats, audit = pressures(args, means[n], saved[n], terms)
        print(n, 'pressure passed', {k: audit[k] for k in ('H72', 'native_H', 'signed')}, flush=True)
        grid, fields = mechanics(means[n]['rho'], errors, repeats, saved[n], modes, previous)
        grid['checks']['pressure'] = audit
        previous = grid['stats']
        data['grids'].append(grid)
        if n == avg.GRIDS[-1]:
            data['close'] = {name: {k: grid['relative'][name][k] is not None
                                     and grid['relative'][name][k] < .01 for k in ('accel', 'curl')}
                             for name in PARTS}
        for i, row in enumerate(rows):
            row.update({name+'_'+k: v[i] for name, group in fields.items()
                        for k, v in group.items() if k in FIELDS})
        with (path/'phases.csv').open('a', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
            if not stream.tell():
                writer.writeheader()
            writer.writerows(rows)
        (path/'controls.json').write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
        print(n, 'acceleration RMS', {k: previous[k]['accel']['rms'] for k in (*PARTS, 'added')},
              flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    target = parser.parse_args().output
    with localcontext() as context:
        context.prec = DIGITS
        generate(target)
