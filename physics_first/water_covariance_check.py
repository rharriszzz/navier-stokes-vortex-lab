"""R335. Test the estimated pressure of a nonuniform cell at one instant."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path
from typing import NamedTuple

import CoolProp.CoolProp as CP
import numpy as np

from . import water_averages as avg, water_covariance as op
from . import water_force as force, water_force_check as base
from . import water_gauss_check as prior, water_midpoint as mid, water_midpoint_check as ref
from .water_attribution_check import path
from .water_averages_check import DIGITS, ROOT, gap
from .water_isobar import AMBIENT, PRESSURE
from .water_midpoint_force_check import routes
from .water_repacking_check import accumulate
from .water_transport_check import BALANCE, SHIFT

INPUTS = {
    'r335/PLAN.md': 'f1e06e44519f8253dd91695a81b93e4bc36a7e5012d3ab08e1502cc155ae229f',
    'r334/REPLAY.md': '72903b8145e907921d60f4b31d6f2033f36bcaa60818c4957ed3e7e9a6b36477',
    'r334/resources.txt': '4dd5018032a4b441f817b95f0db0109da7610ec38acd1a0b35b8100bc8e2f3bc',
}
ORDERS = dict(pressure=4, force=4, accel=4, circulation=8, curl=6)
STEPS = D('1e-5'), D(10)


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')
    for line in (ROOT/'r334/resources.txt').read_text().splitlines():
        digest, sep, name = line.partition('  ')
        if sep and len(digest) == 64 and sha256((ROOT.parents[1]/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed R334 binding {name}')


def manufactured():
    """Integrate quadratic pressure on affine means with a tensor Gauss rule."""
    h = D('.125')

    def mean(x, y):
        return 5+2*x-3*y, 7+5*x+4*y

    neighbors = (mean(-h, 0), mean(h, 0), mean(0, -h), mean(0, h))
    a = h/(2*D(3).sqrt())
    checks = {}
    for label, values in [('positive', (0, -1, 0)), ('negative', (0, 1, 0)),
                          ('all', (3, 2, 5)), ('linear', (0, 0, 0))]:
        matrix = op.Hessian(*map(D, values))

        def pressure(r, j):
            return 11*r-7*j+matrix.rr*r*r/2+matrix.rj*r*j+matrix.jj*j*j/2

        exact = sum(pressure(*mean(x, y)) for x in (-a, a) for y in (-a, a))/4
        result = op.estimate(matrix, *neighbors, h)
        checks[label] = gap(result.pressure, exact-pressure(*mean(0, 0)), BALANCE)
        # Express density in g/m³ and energy in kJ/m³. The answer stays in Pa.
        scaled = op.Hessian(matrix.rr/10**6, matrix.rj, matrix.jj*10**6)
        converted = [(r*1000, j/1000) for r, j in neighbors]
        checks[label+'_units'] = gap(op.estimate(scaled, *converted, h).pressure,
                                     result.pressure, BALANCE)
    # e = T, datum = 0, p = 2R + 3T. Hence p(R,J) = 2R + 3J/R.
    zero = op.Curvature(*([D(0)]*7))
    matrix = op.transform((D(2), D(8)), mid.Columns(*map(D, (2, 3, 0, 1))), zero, zero)
    checks['conversion'] = max(gap(x, y, BALANCE) for x, y in zip(
        matrix, (D(6), D('-.75'), D(0)), strict=True))
    return checks


def differences(eos, state, mean, datum, guess, checks):
    """Difference actual pressures on a 3 × 3 stencil in (R,J), no chain rule."""
    r, j = mean
    a, b = STEPS

    def pressure(i, k):
        rho = r+i*a
        bias, t, residual = avg.invert(eos, (rho, j+k*b), datum, guess)
        ref.liquid_derivatives(state, CP.DmassT_INPUTS, float(rho), float(t))
        accumulate(checks, stencil_energy=gap(residual, 0, BALANCE))
        return bias

    center = pressure(0, 0)
    return op.Hessian((pressure(1, 0)-2*center+pressure(-1, 0))/a**2,
                      (pressure(1, 1)-pressure(1, -1)-pressure(-1, 1)+pressure(-1, -1))/(4*a*b),
                      (pressure(0, 1)-2*center+pressure(0, -1))/b**2)


def shifted(mean):
    r, j = mean
    return r, j+SHIFT*r


class CheckedState(NamedTuple):
    liquid: op.LiquidState
    matrix: op.Hessian
    fine: op.LiquidState
    repeated: op.Hessian
    direct: op.Hessian
    shifted: op.Hessian


def verify_state(args, mean, checks):
    """Check each distinct pair of stored means, including the mixed derivative."""
    eos, water, state, r0, datum, _, _ = args
    r, j = mean
    x = op.liquid_state(eos, mean, datum)
    matrix = x.hessian(mean)
    pr, pe = ref.liquid_derivatives(state, CP.DmassT_INPUTS, float(r), float(x.temperature))
    accumulate(checks, energy=gap(x.residual, 0, BALANCE),
               native_pr=gap(pr/float(x.slopes.pr_e), 1., 1.e-8),
               native_pe=gap(pe/float(x.slopes.pe), 1., 1.e-8),
               **path(state, water, r-r0, j/r, x.pressure-PRESSURE, x.temperature))
    offset = shifted(mean)
    bias, t, residual = avg.invert(eos, offset, datum-SHIFT, x.temperature)
    change = x.hessian(offset)
    expected = (matrix.rr-2*SHIFT*matrix.rj+SHIFT**2*matrix.jj,
                matrix.rj-SHIFT*matrix.jj, matrix.jj)
    accumulate(checks, datum_temperature=gap(t, x.temperature, BALANCE),
               datum_energy=gap(residual, 0, BALANCE),
               datum_pressure=gap(bias, x.pressure-PRESSURE, BALANCE),
               datum_matrix=max(gap(v, w, BALANCE) for v, w in zip(change, expected, strict=True)))
    with localcontext() as ctx:
        ctx.prec = 72
        fine = op.liquid_state(eos, mean, datum)
        repeated = fine.hessian(mean)
        direct = differences(eos, state, mean, datum, fine.temperature, checks)
        accumulate(checks, pressure72=gap(fine.pressure, x.pressure, 1.e-12),
                   energy72=gap(fine.residual, 0, BALANCE))
        for key, value, repeat, other in zip(matrix._fields, matrix, repeated, direct, strict=True):
            accumulate(checks, **{key+'_repeat': gap(value/repeat, 1, 1.e-12),
                                  key+'_direct': gap(other/repeat, 1, 1.e-10)})
    return CheckedState(x, matrix, fine, repeated, direct, change)


def uniform(args):
    mean = args[3], D(0)
    checks = {}
    checked = verify_state(args, mean, checks)
    reading = op.estimate(checked.matrix, *([mean]*4), D('.001'))
    checks.update(pressure=gap(checked.liquid.pressure, PRESSURE, 1.e-12),
                  temperature=gap(checked.liquid.temperature, AMBIENT, BALANCE),
                  estimate=max(gap(v, 0, BALANCE) for v in reading))
    return checks


def pressures(args, source):
    """Only the geometry of the input table determines the neighbor indices."""
    (dr, de), _, _, checks = routes(source, args[3], args[4])
    means = list(zip(source['rho'], source['I'], strict=True))
    n = len(means)
    h = avg.LENGTH/n
    cache, rows, repeats = {}, [], []
    for k, center in enumerate(means):
        neighbors = [means[(k+d) % n] for d in (-1, 1, -2, 2)]
        try:
            if center not in cache:
                cache[center] = verify_state(args, center, checks)
            checked = cache[center]
            x = checked.liquid
            estimate = op.estimate(checked.matrix, *neighbors, h)
            offset = op.estimate(checked.shifted, *map(shifted, neighbors), h)
            with localcontext() as ctx:
                ctx.prec = 72
                repeat = op.estimate(checked.repeated, *neighbors, h)
                repeats.append((checked.fine.pressure-PRESSURE, repeat.pressure))
            accumulate(checks, density=gap(center[0]-args[3], dr[k], BALANCE),
                       specific=gap(center[1]/center[0], de[k], BALANCE),
                       saved_pressure=gap(x.pressure-PRESSURE, source['bias'][k], 1.e-12),
                       saved_temperature=gap(x.temperature, source['T_recovered'][k], BALANCE),
                       decomposition=gap(estimate.pressure, sum(estimate[2:]), BALANCE),
                       datum_estimate=gap(estimate.pressure, offset.pressure, BALANCE),
                       estimate72=gap(estimate.pressure, repeat.pressure, 1.e-12))
        except (ValueError, ArithmeticError) as exc:
            raise ValueError(f'pressure at n={n}, phase={k}: {exc}') from exc
        row = dict(n=n, phase=k, temp=x.temperature, residual=x.residual,
                   **checked.matrix._asdict(), **estimate._asdict(), estimate_pressure=estimate.pressure)
        row.update({'direct_'+key: v for key, v in checked.direct._asdict().items()})
        rows.append(row)
    p = np.array([row['estimate_pressure'] for row in rows])
    checks.update(distinct=len(cache), reflection=gap(p, p[(-np.arange(n)) % n], BALANCE))
    return rows, p, np.array(repeats).T, checks


def mechanics(source, saved, estimate, repeats, previous):
    """All three readings use the same face masses and the same oriented loops."""
    rho, bias = source['rho'], source['bias']
    n = len(rho)
    h = avg.LENGTH/n
    fields, checks = {}, {}
    for name, p, fine in (('full', bias, repeats[0]), ('estimate', estimate, repeats[1]),
                          ('sum', bias+estimate, repeats[0]+repeats[1])):
        values = force.measure(rho, p, h)
        fields[name] = dict(pressure=p, **values)
        delta = force.measure(rho, fine-p, h)
        precision = {k: gap(delta[k], 0, floor) for k, floor in base.FLOORS.items()}
        precision['pressure'] = gap(fine, p, 1.e-12)
        checks[name] = dict(balance=base.balances(rho, p, values),
                            square=base.square(rho, p, h, values), precision=precision)
    checks['r328'] = {k: gap(fields['full'][k], saved[k], BALANCE)
                      for k in (*base.FLOORS, 'force_loop', 'rho_x', 'rho_y')}
    a, b, total = (fields[key] for key in ('full', 'estimate', 'sum'))
    checks['force_loop_sum'] = gap(a['force_loop']+b['force_loop'], total['force_loop'], BALANCE)
    budget = {k: prior.budget(a[k], b[k], total[k], floor) for k, floor in ref.FLOORS.items()}

    # The separate point predictions are used only after all three measurements.
    fields['prediction'] = dict(pressure=-source['leading_bias'],
                                **{k: -saved['leading_'+k] for k in base.FLOORS})
    fields['gap'] = {k: b[k]-v for k, v in fields['prediction'].items()}
    stats = {name: ref.describe(group, previous.get(name, {})) for name, group in fields.items()}
    signs = {k: mid.comparison(b[k], fields['prediction'][k], floor)
             for k, floor in ref.FLOORS.items()}
    relative = {k: stats['gap'][k]['rms']/stats['estimate'][k]['rms'] for k in ORDERS}
    ratios = {k: stats['sum'][k]['rms']/stats['full'][k]['rms'] for k in ORDERS}
    return dict(n=n, checks=checks, stats=stats, budget=budget, prediction_signs=signs,
                relative=relative, ratios=ratios), fields


def decision(grids):
    if tuple(g['n'] for g in grids) != avg.GRIDS:
        raise ValueError('all three grids required')
    result = {}
    for key, target in ORDERS.items():
        ratios = [g['ratios'][key] for g in grids]
        orders = [g['stats']['sum'][key]['order'] for g in grids[1:]]
        result[key] = dict(predicted_order=target,
                           prediction_close=grids[-1]['relative'][key] < .01,
                           supported=(ratios[0] > ratios[1] > ratios[2] and
                                      all(x is not None and abs(x-target) <= .25 for x in orders)))
    return result


def generate(output):
    inputs()
    output.mkdir()
    args, ambient = ref.setup()
    data = dict(digits=[DIGITS, 72], floors=ref.FLOORS, ambient=ambient,
                steps=list(map(str, STEPS)), manufactured=manufactured(),
                loops=base.manufactured(), uniform=uniform(args), grids=[])
    means = ref.read_fields(ROOT/'r325/phases.csv', ('rho', 'I', 'T_recovered', 'bias', 'leading_bias'))
    saved = ref.read_fields(ROOT/'r328/phases.csv', (*base.FLOORS, 'force_loop', 'rho_x', 'rho_y',
                                                    *('leading_'+k for k in base.FLOORS)))
    previous = {}
    for n in avg.GRIDS:
        rows, estimate, repeats, checks = pressures(args, means[n])
        print(n, 'pressure passed', {k: checks[k] for k in ('distinct', 'rr_direct', 'rj_direct',
                                                           'jj_direct', 'estimate72')}, flush=True)
        grid, fields = mechanics(means[n], saved[n], estimate, repeats, previous)
        grid['checks']['pressure'] = checks
        data['grids'].append(grid)
        previous = grid['stats']
        for i, row in enumerate(rows):
            row.update({name+'_'+k: v[i] for name, group in fields.items()
                        for k, v in group.items() if k in ref.FLOORS or k == 'force_loop'})
        with (output/'phases.csv').open('a', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
            if not stream.tell():
                writer.writeheader()
            writer.writerows(rows)
        if n == avg.GRIDS[-1]:
            data['decision'] = decision(data['grids'])
        (output/'controls.json').write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
        print(n, 'acceleration RMS', {k: v['accel']['rms'] for k, v in previous.items()},
              'remaining fractions', grid['ratios'], flush=True)
    print(data['decision'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    target = parser.parse_args().output
    with localcontext() as context:
        context.prec = DIGITS
        generate(target)
