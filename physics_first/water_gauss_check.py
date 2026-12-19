"""R334. Compare one and two pressure samples with full inversion at one instant."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path

import CoolProp.CoolProp as CP
import numpy as np

from . import water_attribution as one, water_attribution_check as prior
from . import water_averages as avg, water_derivatives as slopes, water_gauss as op
from . import water_force as force, water_force_check as base
from . import water_midpoint as mid, water_midpoint_check as reference
from .water_averages_check import DIGITS, ROOT, gap
from .water_derivatives_check import relative_columns
from .water_isobar import AMBIENT, PRESSURE
from .water_midpoint_force_check import routes
from .water_repacking_check import accumulate
from .water_transport_check import BALANCE

INPUTS = {
    'r334/PLAN.md': 'f6131cad49b2695c303d53812f92b72d0be956884db5754c4f6465c93a78824a',
    'r333/REPLAY.md': '42c7523dd5c1c908dbabe37e1ddd582a0fdbe602d57e9dba9fc07b5386d122d5',
    'r333/resources.txt': '3471f084e5e0cffbce9bd56777b08d0d7448c764c138c0f0f2b2f7056417364b',
}
SUMS = (('full', 'one', 'H'), ('full', 'two', 'G'),
        ('H', 'change', 'G'), ('one', 'change', 'two'))
LABELS = ('low', 'high')


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')
    for line in (ROOT/'r333/resources.txt').read_text().splitlines():
        digest, sep, name = line.partition('  ')
        if sep and len(digest) == 64 and sha256((ROOT.parents[1]/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed R333 binding {name}')
    with (ROOT/'r331/phases.csv').open() as stream:
        failures = [(int(r['phase']), D(r['original_change'])) for r in csv.DictReader(stream)
                    if abs(D(r['original_change'])) >= D('1e-5')]
    if failures != [(k, D('-1.2390082702040672e-05')) for k in (62, 66)]:
        raise ValueError('changed production failure')


class Polynomial:
    """With b = 6a, x = sa, the energy constraint gives y = x − x²/2."""
    def __init__(self, degree):
        self.degree = degree

    def pressure_energy(self, r, t):
        x, y = r-998, t-AMBIENT
        return PRESSURE+7*x+11*y+x**self.degree, 2*x+4*y+2*x*x


def manufactured():
    audit = {}
    for power in range(5):
        moment = sum(s**power for s in op.nodes())/2
        expected = D(1)/(power+1)-(D(1)/180 if power == 4 else 0)
        audit[f'moment_{power}'] = gap(moment, expected, BALANCE)
        for sign in (-1, 1):
            a = D(sign)/4
            eos = Polynomial(power+1)
            j = mid.columns(eos, D(998), AMBIENT, reference.STEP)
            pair = [op.sample(eos, D(998), D(0), j, a, 6*a, s, reference.STEP) for s in op.nodes()]
            for x in pair:
                u = x.s*a
                accumulate(audit, temp=gap(x.temp-AMBIENT, u-u*u/2, BALANCE))
            full = eos.pressure_energy(998+a, AMBIENT+a-a*a/2)[0]-PRESSURE
            missed = -a**5/36 if power == 4 else D(0)
            audit[f'error_{power}_{sign}'] = gap(op.pressure(*pair)-full, missed, BALANCE)
    return audit


def check_node(args, a, b, x, repeat):
    eos, water, state, _, e0, _, _ = args
    j = x.slopes
    if j.er_t >= 0 or min(j.pr_e, j.pe) <= 0:
        raise ValueError('liquid slope signs')
    analytic = slopes.coefficients(x.rho, x.temp, avg.jet(eos, x.rho, x.temp)[2])
    pr, pe = reference.liquid_derivatives(state, CP.DmassT_INPUTS, float(x.rho), float(x.temp))
    p, e = eos.pressure_energy(x.rho, x.temp)
    return dict(**relative_columns(analytic, j),
                energy=gap(e-e0, x.s*b, BALANCE), residual=gap(x.residual, 0, BALANCE),
                bias=gap(p-PRESSURE, x.bias, BALANCE), energy72=gap(repeat.residual, 0, BALANCE),
                bias72=gap(repeat.bias, x.bias, 1.e-12), temp72=gap(repeat.temp, x.temp, BALANCE),
                slope72=gap(repeat.differential, x.differential, 1.e-12),
                series=gap(analytic.pressure(a, b), x.differential, 1.e-12),
                contraction=gap(j.pr_e*a+j.pe*b, x.differential, BALANCE),
                native_pr=gap(pr/float(j.pr_e), 1., 1.e-8), native_pe=gap(pe/float(j.pe), 1., 1.e-8),
                native=gap(pr*float(a)+pe*float(b), float(x.differential), 1.e-5),
                **prior.path(state, water, a*x.s, b*x.s, x.bias, x.temp))


def recover(args, a, b, full, temp, checks):
    eos, water, state, r0, e0, ambient, fine = args
    pair = [op.sample(eos, r0, e0, ambient, a, b, s, reference.STEP) for s in op.nodes()]
    with localcontext() as ctx:
        ctx.prec = 72
        repeated = [op.sample(eos, r0, e0, fine, a, b, s, reference.FINE) for s in op.nodes()]
        again = op.pressure(*repeated)
    for name, x, repeat in zip(LABELS, pair, repeated, strict=True):
        try:
            accumulate(checks.setdefault(name, {}), **check_node(args, a, b, x, repeat))
        except (ValueError, ArithmeticError) as exc:
            raise ValueError(f'{name} node s={x.s}, differential={x.differential}: {exc}') from exc
    accumulate(checks.setdefault('full', {}), **prior.path(state, water, a, b, full, temp))
    value = op.pressure(*pair)
    accumulate(checks, G72=gap(again, value, 1.e-12))
    return value, again, pair


def uniform(args):
    checks = {}
    g, _, pair = recover(args, D(0), D(0), D(0), AMBIENT, checks)
    checks['zero'] = max(gap(v, 0, BALANCE) for x in pair
                         for v in (x.temp-AMBIENT, x.bias, x.differential, g))
    return checks


def shrinking(args, terms, a, b, g, checks):
    """Compare both Taylor predictions with shorter excursions at fixed direction."""
    eos, _, _, r0, e0, ambient, _ = args
    cubic, fifth = op.leading(*terms, a, b)
    independent = one.cubic(ambient, *one.ambient_terms(eos, r0), a, b)
    accumulate(checks, cubic=gap(cubic, independent.quadrature, 1.e-12))
    records = []
    for den in (1, 2, 4, 8):
        dr, de = a/den, b/den
        full, t, residual = avg.invert(eos, (r0+dr, (r0+dr)*de), e0,
                                       AMBIENT+ambient.temperature(dr, de))
        accumulate(checks, endpoint_residual=gap(residual, 0, BALANCE))
        if den == 1:
            accumulate(checks, isobar=gap(full, 0, 1.e-12))
            value = g
        else:
            value, _, _ = recover(args, dr, de, full, t, checks)
        h = one.sample(eos, r0, e0, ambient, dr, de, reference.STEP).H
        c, f = op.leading(*terms, dr, de)
        gap(c*den**3, cubic, BALANCE)
        gap(f*den**5, fifth, BALANCE)
        records.append(dict(scale=1/den, one=float(h-full), two=float(value-full),
                            scaled_one=float((h-full)*den**3), scaled_two=float((value-full)*den**5)))
    return dict(cubic=float(cubic), fifth=float(fifth), readings=records)


def point_control(args):
    """R320 point states give a separate prediction, independent of all cell means."""
    eos, _, _, r0, e0, _, _ = args
    with (ROOT/'r320/isobar.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if [int(r['phase']) for r in rows] != list(range(129)):
        raise ValueError('unexpected point phases')
    checks, extrema, profiles = {}, {}, []
    terms = op.ambient_series(eos, r0)
    for k, row in enumerate(rows):
        r, b, t = (D(row[key]) for key in ('rho', 's', 'T'))
        p, e = eos.pressure_energy(r, t)
        accumulate(checks, pressure=gap(p-PRESSURE, 0, 1.e-12), energy=gap(e-e0, b, BALANCE))
        try:
            g, _, _ = recover(args, r-r0, b, D(0), t, checks)
        except (ValueError, ArithmeticError) as exc:
            raise ValueError(f'R320 phase {k}: {exc}') from exc
        profiles.append((r, g))
        if k in (0, 128):
            if t != AMBIENT+(2 if k == 0 else -2):
                raise ValueError('point endpoint')
            extrema[str(k)] = shrinking(args, terms, r-r0, b, g, checks)
    hot, cold = profiles[0][1], profiles[-1][1]
    limit = dict(hot=float(hot), cold=float(cold), span=float(hot-cold),
                 lower_bound=float(one.lower_bound(hot, cold)),
                 resolved=bool(abs(hot-cold) > reference.FLOORS['pressure']))
    return avg.spectrum(np.array(profiles)), dict(checks=checks, limits=limit, shrinking=extrema,
                                                   pressure=[str(g) for _, g in profiles])


def pressures(args, ref, saved, old):
    eos, _, _, r0, e0, _, fine = args
    (dr, de), _, _, checks = routes(ref, r0, e0)
    n = len(dr)
    for key, array in (('dr', dr), ('de', de), ('full_pressure', ref['bias'])):
        checks['saved_'+key] = gap(array, saved[key], BALANCE)
    rows, repeats = [], []
    for k, (a, b) in enumerate(zip(dr, de, strict=True)):
        try:
            g, repeat, pair = recover(args, a, b, ref['bias'][k], ref['T_recovered'][k], checks)
            with localcontext() as ctx:
                ctx.prec = 72
                h72 = one.sample(eos, r0, e0, fine, a, b, reference.FINE).H
            accumulate(checks, H72=gap(h72, old['H'][k], 1.e-12))
        except (ValueError, ArithmeticError) as exc:
            raise ValueError(f'pressure at n={n}, phase={k}: {exc}') from exc
        row = dict(n=n, phase=k, G=g)
        for name, x in zip(LABELS, pair, strict=True):
            row.update({name+'_'+key: v for key, v in x._asdict().items() if key != 'slopes'})
            row.update({name+'_'+key: v for key, v in x.slopes._asdict().items()})
        rows.append(row)
        repeats.append((h72, repeat))
    values = np.array([r.pop('G') for r in rows])
    checks['reflection'] = gap(values, values[(-np.arange(n)) % n], BALANCE)
    return rows, values, np.array(repeats).T, checks


def budget(first, second, total, floor):
    """Check the signed sum on one lattice and the cross term in its mean square."""
    addition = gap(first+second, total, BALANCE)
    result = mid.budget(first, second, total, floor)
    gap(result['square_residual'], 0., BALANCE)
    return dict(addition=addition, cross=result['cross'], square_residual=result['square_residual'],
                contributions=result['full_vs_added'], first_vs_sum=result['full_vs_midpoint'],
                second_vs_sum=mid.comparison(second, total, floor))


def groups(f, h, g):
    return dict(full=f, H=h, G=g, one=h-f, two=g-f, change=g-h)


def mechanics(ref, saved, old, g, repeats, modes, previous):
    rho, full = ref['rho'], ref['bias']
    n = len(rho)
    dx = avg.LENGTH/n
    fields, checks, budgets = {}, {}, {}
    repeat = groups(full, *repeats)
    for name, p in groups(full, old['H'], g).items():
        values = force.measure(rho, p, dx)
        change = force.measure(rho, repeat[name]-p, dx)
        checks[name] = dict(balance=base.balances(rho, p, values),
                            square=base.square(rho, p, dx, values),
                            precision={k: gap(change[k], 0, v) for k, v in base.FLOORS.items()})
        checks[name]['precision']['pressure'] = gap(repeat[name], p, 1.e-12)
        fields[name] = dict(pressure=p, **values)
    checks['r328'] = {k: gap(fields['full'][k], saved[k], BALANCE) for k in saved}
    checks['r333'] = {k: gap(fields['one'][k], old['quadrature_'+k], BALANCE)
                      for k in prior.FIELDS}
    for a, b, total in SUMS:
        label = a+'+'+b
        checks[label+'_loop'] = gap(fields[a]['force_loop']+fields[b]['force_loop'],
                                    fields[total]['force_loop'], BALANCE)
        budgets[label] = {k: budget(fields[a][k], fields[b][k], fields[total][k], floor)
                          for k, floor in reference.FLOORS.items()}
    fields['limit'] = mid.leading(modes, n)
    fields['gap'] = {k: fields['two'][k]-v for k, v in fields['limit'].items()}
    stats = {name: reference.describe(group, previous.get(name, {})) for name, group in fields.items()}
    relative = {}
    for k in ('accel', 'curl'):
        rms = stats['two'][k]['rms']
        floor = base.FLOORS['accel_x' if k == 'accel' else k]
        relative[k] = stats['gap'][k]['rms']/rms if rms > floor else None
    comparison = {}
    for key in ('one', 'two'):
        added, average = (stats[name]['accel']['rms'] for name in (key, 'full'))
        comparison[key] = dict(ratio=added/average, below=added < average)
    return dict(n=n, stats=stats, checks=checks, budget=budgets, relative=relative,
                comparison=comparison), fields


def generate(path):
    inputs()
    path.mkdir()
    args, ambient = reference.setup()
    data = dict(digits=[DIGITS, 72], floors=reference.FLOORS, ambient=ambient,
                manufactured=manufactured(), loops=base.manufactured(), uniform=uniform(args), grids=[])
    modes, data['point'] = point_control(args)
    print('Point limits', data['point']['limits'], flush=True)
    (path/'controls.json').write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
    means = reference.read_fields(ROOT/'r325/phases.csv', ('rho', 'I', 'T_recovered', 'bias'))
    baseline = reference.read_fields(ROOT/'r328/phases.csv', (*base.FLOORS, 'force_loop', 'rho_x', 'rho_y'))
    raw = reference.read_fields(ROOT/'r332/phases.csv', ('dr', 'de', 'full_pressure'))
    old = reference.read_fields(ROOT/'r333/phases.csv', ('H', *('quadrature_'+k for k in prior.FIELDS)))
    previous = {}
    for n in avg.GRIDS:
        rows, g, repeats, audit = pressures(args, means[n], raw[n], old[n])
        print(n, 'pressure passed', {k: audit[k] for k in ('G72', 'H72', 'reflection')}, flush=True)
        grid, fields = mechanics(means[n], baseline[n], old[n], g, repeats, modes, previous)
        grid['checks']['pressure'] = audit
        previous = grid['stats']
        data['grids'].append(grid)
        if n == avg.GRIDS[-1]:
            data['close'] = {k: v is not None and v < .01 for k, v in grid['relative'].items()}
        for i, row in enumerate(rows):
            row.update({name+'_'+k: v[i] for name, group in fields.items()
                        for k, v in group.items() if k in prior.FIELDS})
        with (path/'phases.csv').open('a', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
            if not stream.tell():
                writer.writeheader()
            writer.writerows(rows)
        (path/'controls.json').write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
        print(n, 'acceleration RMS', {k: v['accel']['rms'] for k, v in previous.items()},
              grid['comparison'], flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    target = parser.parse_args().output
    with localcontext() as context:
        context.prec = DIGITS
        generate(target)
