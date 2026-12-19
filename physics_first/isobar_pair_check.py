"""R322. Exact coupled transfers, independent tangent, precision and storage checks."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from . import isobar_budget_check as prior
from .isobar_curvature import Interval, derivatives, enclose, properties
from .isobar_pair import Pair, Point, assemble, transfer
from .pressure_work_check import P0, ROOT, receipts
from .water_isobar import Helmholtz, decimal_state, reference
from .water_translation_check import fraction_string, seam as boundary_sum
from .water_translation import Isobar


INPUTS = {
    'r322/PLAN.md': '4cb9ca1631eeb2c2775b7abd8008a1ece32e76506b8c466fdd1e90e638f6fe2d',
    'r321/controls.json': '06efe0920b4d20c495154a10c0f5c70ca25b2a218a103128a0001ce53279df09',
    '../../physics_first/isobar_budget.py': '2e05934f764bd25ca3fa995a91b7abacf876e7f9ad5d3d5c0774fff308899c32',
    '../../physics_first/isobar_budget_check.py': '88759acdd7b6e9da7300934182153b47a0c631100ed96d562c88c6a72e2d29ef',
    '../../physics_first/pressure_work_check.py': 'fe9fd834f4ec99b9892086e8e3ead0c3187058e1c3817482cfb542d88307b5ce',
}
SHIFT = F(65536)


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')


def point(a, i):
    r = a.rho[i]
    return Point(r, r*a.s[i], a.s[i]-r*a.pr[i]/a.pe[i])


def check_face(a, b, delta):
    pair = transfer(a, b)
    m, g = pair
    if (transfer(b, a) != pair or (a == b and pair != Pair(a.rho, a.energy))
            or any(g-p.energy != p.slope*(m-p.rho) for p in (a, b))
            or transfer(a.shifted(delta), b.shifted(delta)) != Pair(m, g+delta*m)):
        raise ValueError('tangent, consistency, symmetry or datum')
    return pair


def polynomial(degree):
    states = prior.polynomial(degree)
    results = []
    for i in range(3):
        a, b = point(states, i), point(states, (i+1) % 3)
        x, y = a.rho, b.rho
        pair = check_face(a, b, F(7, 3))
        m = (x+y)/2 if degree < 3 else 2*(x*x+x*y+y*y)/(3*(x+y))
        extra = (0, x*y, 2*x*x*y*y/(x+y))[degree-1]
        if pair != Pair(m, 5+3*m+extra):
            raise ValueError('polynomial transfer')
        results.append([str(value) for value in pair])
    return results


def check_degeneracy():
    # G = (rho-2)^3 at 1 and 3. Parallel lines with different intercepts.
    try:
        transfer(Point(F(1), F(-1), F(3)), Point(F(3), F(1), F(3)))
    except ValueError as error:
        if 'parallel' not in str(error):
            raise
    else:
        raise ValueError('accepted distinct parallel lines')
    # G = rho^3. For any jump d around 2, M - 2 = d²/24.
    for k in (1, 4, 16, 64):
        d = F(1, 10**k)
        a, b = (Point(r, r**3, 3*r*r) for r in (2-d/2, 2+d/2))
        if transfer(a, b).mass-2 != d*d/24:
            raise ValueError('small jump')


def decimal(x):
    return D(x.numerator)/D(x.denominator)


def independent(a, b):
    """Intercepts of tangents from separate constant-pressure solves."""
    r, s, q = a
    R, S, Q = b
    if r == R:
        return r, r*s
    left, right = r*(s-q), R*(S-Q)
    return (right-left)/(q-Q), (q*right-Q*left)/(q-Q)


def perturbation(a, b):
    """Bound changes in the displacement numerator and slope difference."""
    er, es, rel = F('1e-8'), F('1e-6'), F('1e-8')
    q = (a.slope+b.slope)/2
    eq = rel*(abs(a.slope)+abs(b.slope))/2
    dr = b.rho-a.rho
    error = abs(dr)*eq+2*er*(abs(q)+eq)
    error += sum(er*abs(p.energy/p.rho)+es*(p.rho+er) for p in (a, b))
    numerator = q*dr-(b.energy-a.energy)
    return abs(numerator) > error and abs(b.slope-a.slope) > 2*eq


def binary(a, b):
    """Displacements in kg/m³. Round the same three quantities at each end."""
    x, g, q = map(float, a)
    y, h, t = map(float, b)
    direct = ((h-t*y)-(g-q*x))/(q-t)-(x+y)/2
    centered = ((q+t)/2*(y-x)-(h-g))/(t-q)
    jump = ((q+t)/2*float(b.rho-a.rho)-float(b.energy-a.energy))/(t-q)
    return direct, centered, jump


def water():
    """Repeat the HEOS audit and match the entire R320 table to fresh decimals."""
    with (ROOT/'r320/isobar.csv').open() as file:
        rows = list(csv.DictReader(file))
    _, flash, audit, records = reference(256)
    if len(rows) != 129 or any(list(row.values()) != list(map(str, record))
                               for row, record in zip(rows, records, strict=True)):
        raise ValueError('water table mismatch')
    data = Isobar(*(np.array([F(row[k]) for row in rows]) for k in Isobar._fields))
    tangent = [(D(r['rho']), D(r['s']), D(r['slope'])) for r in rows]
    other = [(D.from_float(float(r)), D.from_float(float(s)), D.from_float(float(q)))
             for r, s, q in zip(flash.rho, flash.s, flash.slope)]
    return data, tangent, other, audit


def pairs(data, tangent, flash):
    """All ordered pairs for identities. Report each unequal pair once, i < j."""
    n = len(data.rho)
    points = [point(data, i) for i in range(n)]
    stats = {}
    unresolved = adjacent_unresolved = 0
    choices = ('intercepts', 'centered', 'rounded_jumps', 'HEOS')
    lost = {name: [] for name in choices}
    examples = []

    def record(key, value, minimum=False):
        value = float(value)
        if key not in stats or (value < stats[key]['value'] if minimum else value > stats[key]['value']):
            stats[key] = dict(value=value, phases=[i, j])

    with localcontext() as ctx:
        ctx.prec = 60
        for i, a in enumerate(points):
            for j, b in enumerate(points):
                m, g = check_face(a, b, SHIFT)
                r, e = independent(tangent[i], tangent[j])
                dm, dg = abs(decimal(m)-r), abs(decimal(g)-e)
                dp = max(abs((decimal(g)-x*s-q*(decimal(m)-x))*decimal(data.pe[k])/x)*30/16
                         for k in (i, j) for x, s, q in [tangent[k]])
                if dm >= D('1e-9') or dg >= D('.03') or dp >= D('1e-6'):
                    raise ValueError('independent water tangent')
                record('density_gap', dm)
                record('energy_gap', dg)
                record('pressure_gap', dp)
                if i >= j:
                    continue
                if not a.rho < m < b.rho or not a.slope > b.slope:
                    raise ValueError('water order or bracket')
                mean = (a.rho+b.rho)/2
                shift = m-mean
                record('min_shift', shift, True)
                record('max_shift', shift)
                record('min_dq', a.slope-b.slope, True)
                record('min_dr', b.rho-a.rho, True)
                record('min_fraction', (m-a.rho)/(b.rho-a.rho), True)
                record('max_fraction', (m-a.rho)/(b.rho-a.rho))
                if not perturbation(a, b):
                    unresolved += 1
                    adjacent_unresolved += int(j == i+1)
                flash_m, flash_g = independent(flash[i], flash[j])
                flash_shift = flash_m-(flash[i][0]+flash[j][0])/2
                record('HEOS_energy_gap', abs(flash_g-decimal(g)))
                values = (*binary(a, b), float(flash_shift))
                for name, value in zip(choices, values):
                    record(name+'_gap', abs(value-float(shift)))
                    if value*float(shift) <= 0:
                        lost[name].append([i, j])
                if (i, j) in ((0, 1), (127, 128), (0, 64), (64, 128), (0, 128)):
                    examples.append(dict(phases=[i, j], mass=m, energy=g, mean=mean,
                                         shift=shift, shifts=dict(zip(choices, values))))
    return dict(ordered=n*n, equal=n, adjacent=n-1, distinct=n*(n-1)//2, extremes=stats,
                sign_lost=lost, unresolved=unresolved,
                adjacent_unresolved=adjacent_unresolved, examples=examples)


def audit_grid(a, speeds, h, result):
    """Deposit fluxes independently and check storage by explicit face indexing."""
    seam = {}

    def inventory(key, rate, cuts):
        block = rate[np.ix_([-1, 0], [-1, 0])].sum()
        if (rate.sum() or np.any(rate != receipts(cuts, h))
                or h*block != boundary_sum(cuts)):
            raise ValueError(f'{key} local, global or seam')
        seam[key] = block*h*h

    y = result
    inventory('mass', y.dr, y.mass)
    inventory('kinetic', y.dk, y.kinetic)
    inventory('internal', y.dh-y.dk, y.internal)
    inventory('total', y.dh, y.total)
    for i in range(2):
        inventory('momentum_'+str(i), y.dm[i], y.momentum[i])
    if np.any(y.dp) or np.any(y.dh-y.dk != (a.s-a.rho*a.pr/a.pe)*y.dr):
        raise ValueError('cell pressure or tangent')
    old_dr = receipts(y.stored, h)
    old_peak = F(0)
    n, m = a.rho.shape

    def move(k, axis, step=1):
        row, col = k
        return (row, (col+step) % m) if axis == 0 else ((row+step) % n, col)

    for k in np.ndindex(a.rho.shape):
        storage = F(0)
        for i, w in enumerate(speeds):
            b = move(k, i)
            r = (a.rho[k]+a.rho[b])/2
            dr = (y.dr[k]+y.dr[b])/2
            if y.stored[i][k] != r*w or y.dm[i][k] != w*dr:
                raise ValueError('stored momentum or acceleration')
            old_peak = max(old_peak, abs(w*((old_dr[k]+old_dr[b])/2-dr)/r))
            for p in (k, b):
                state = point(a, p)
                if y.internal[i][k]-w*state.energy != state.slope*(y.mass[i][k]-w*state.rho):
                    raise ValueError('face tangent')
            if y.total[i][k] != y.kinetic[i][k]+y.internal[i][k]+w*P0:
                raise ValueError('absolute pressure work')
            dual_rate = F(0)
            for j in range(2):
                f = (y.mass[j][k]+y.mass[j][b])/2
                if y.dual[i][j][k] != f or y.momentum[i][j][k] != f*w:
                    raise ValueError('dual cut')
                dual_rate += (y.dual[i][j][move(k, j, -1)]-f)/h
            if dual_rate != dr:
                raise ValueError('dual continuity')
            storage += w*w*(y.dr[move(k, i, -1)]+2*y.dr[k]+y.dr[b])/8
        if storage != y.dk[k]:
            raise ValueError('cell kinetic storage')
    return seam, old_peak


def grid(states, case):
    rows = ('ABC', 'CAA', 'BCB') if case == 'mixed' else None
    if rows is None:
        order = 'ABC' if case == 'negative_speed' else case
        rows = [order]*len(order)
    indices = [['ABC'.index(c) for c in word] for word in rows]
    return Isobar(*(v[indices] for v in states))


def series(states, water_case=False):
    cases, base = {}, None
    for case in (*prior.ORIENTATION, 'mixed'):
        a = grid(states, case)
        n = len(a.rho)
        h = F(1, 10*n) if water_case else F(1)
        speeds = prior.SPEEDS if water_case else (F(1), F(1, 2))
        if case == 'negative_speed':
            speeds = tuple(-w for w in speeds)
        y = assemble(a, speeds, P0, h)
        seam, old_peak = audit_grid(a, speeds, h, y)
        delta = SHIFT if water_case else F(7, 3)
        shifted = a.shifted(delta)
        z = assemble(shifted, speeds, P0, h)
        audit_grid(shifted, speeds, h, z)
        if (np.any(z.dr != y.dr) or np.any(z.dk != y.dk) or np.any(z.dh-y.dh != delta*y.dr)
                or any(np.any(x != r) for x, r in zip(z.mass, y.mass))
                or any(np.any(x-r != delta*m) for x, r, m in zip(z.internal, y.internal, y.mass))):
            raise ValueError('grid datum')
        fields = np.array([y.dr, y.dk, y.dh])
        if base is None:
            base = fields
        if ((case == 'BBB' and np.any(fields))
                or (case == 'negative_speed' and np.any(fields != -base))
                or (case == 'CBA' and np.any(fields != -base[:, :, ::-1]))
                or (case == 'BCA' and np.any(fields != np.roll(base, -1, axis=2)))
                or (case == 'ABCB' and np.any(fields+fields[:, :, [0, 3, 2, 1]]))):
            raise ValueError('orientation')
        def values(field):
            return (field if case == 'mixed' else field[0]).tolist()
        cases[case] = dict(mass=values(y.dr), kinetic=values(y.dk), internal=values(y.dh-y.dk),
                           old_dual_peak=old_peak, seam=seam)
    return cases


def curvature_checks(data, audit):
    """Check the derivative bounds at the three R321 temperatures independently."""
    result = enclose()
    checks = []
    with localcontext() as ctx:
        ctx.prec = 48
        eos = Helmholtz()
        for i, temp in zip((128, 64, 0), map(D, ('291.15', '293.15', '295.15'))):
            r, t = Interval(decimal(data.rho[i])), Interval(temp)
            f = derivatives(eos, r, t)
            values = properties(r, t, f)
            pressure = r*r*f[1, 0]
            if max(abs(pressure.lo-P0), abs(pressure.hi-P0)) >= D('1e-7'):
                raise ValueError('analytic pressure')
            # Differentiate the tabulation procedure along the isobar.
            lo, hi = (decimal_state(eos, temp+dt, D(audit['e0']))[0]
                      for dt in (D('-.001'), D('.001')))
            curvature = (hi[4]-lo[4])/(hi[0]-lo[0])
            c = values['curvature']
            gap = max(abs(v/curvature-1) for v in (c.lo, c.hi))
            if gap >= D('1e-6'):
                raise ValueError('independent curvature')
            if result['verified']:
                for key, v in values.items():
                    lower, upper = map(D, result['bounds'][key])
                    if not lower <= v.lo <= v.hi <= upper:
                        raise ValueError('outside rectangle bounds')
            checks.append(dict(phase=i, curvature=str(c.lo), relative_gap=float(gap)))
    result['points'] = checks
    return result


def run():
    inputs()
    check_degeneracy()
    exact = {}
    for k, name in enumerate(('affine', 'quadratic', 'cubic'), 1):
        exact[name] = dict(pairs=polynomial(k), cases=series(prior.polynomial(k)))
    data, tangent, flash, audit = water()
    stats = pairs(data, tangent, flash)
    selected = Isobar(*(a[[128, 64, 0]] for a in data))
    cases = series(selected, True)
    if cases['ABC']['old_dual_peak'] <= 0:
        raise ValueError('old dual control')
    return dict(exact=json.loads(json.dumps(exact, default=fraction_string)),
                water=dict(pairs=stats, checks=audit, cases=cases, continuous=curvature_checks(data, audit)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    path = parser.parse_args().output
    report = run()
    with path.open('x') as f:
        json.dump(report, f, indent=2, default=float, allow_nan=False)
        f.write('\n')
