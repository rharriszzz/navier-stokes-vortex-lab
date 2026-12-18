"""R315. Independent static checks using physical sites and polynomial integrals."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations_with_replacement, product
import json
from math import log2, perm
from pathlib import Path

import numpy as np

from . import compact_momentum_check as prior
from . import flux_work, isolated_torque, isolated_torque_check, transport_moments
from .disk_circulation import Edges, curl
from .pressure_circulation import reconstructed

INPUTS = {
    'r314/certificate.json': '695e55c00ad703aa42ef610e75fed6f26d9dc5e615022088201e0b9183596579',
    'r314/controls.json': '8bbcb3bca507107e94dadb655b90d1218ddb667326dfeb81f354b1303369ab38',
    'r315/PLAN.md': 'c6fa36fc0204eff846ec4de7bf3ee143d4e7ed91e07a25e6a2671257ac301051',
}
BASIS = ['det', 'vorticity_squared', 'ux_squared', 'normal', 'transverse']


def prerequisites(root: Path) -> None:
    prior.prerequisites(root)
    for name, digest in INPUTS.items():
        if sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed prerequisite {name}')


def scalars(stream, x, y):
    """Evaluate the scalar basis at a point via the stream Hessian."""
    def d(i, j):
        return sum(perm(a, i)*perm(b, j)*x**(a-i)*y**(b-j)
                   for a, b in stream if a >= i and b >= j)

    return (d(2, 0)*d(0, 2)-d(1, 1)**2, (d(2, 0)+d(0, 2))**2, d(1, 1)**2,
            d(0, 1)*d(2, 1)+d(1, 0)*d(1, 2), d(0, 1)*d(0, 3)+d(1, 0)*d(3, 0))


def scalar_response(p, q, i):
    """Exact centered derivative at zero for total velocity degree <= 4.

    Polarize first. The remaining polynomial has degree at most two.
    For equal streams return the pure square, not twice the square.
    """
    if sum(p)+sum(q) > 6:
        raise ValueError('nonquadratic scalar response')

    def evaluate(sign):
        x, y = (sign, 0) if i == 0 else (0, sign)
        first = scalars([p], x, y)
        if p == q:
            return first
        second = scalars([q], x, y)
        joint = scalars([p, q], x, y)
        return tuple(a-b-c for a, b, c in zip(joint, first, second))

    return [F(a-b, 2) for a, b in zip(evaluate(1), evaluate(-1))]


def verify_six(data):
    cases = json.loads((prior.ROOT/'r314/controls.json').read_text())['cases']
    rows = [scalar_response(*case['stream'], 0) for case in cases]
    total = [sum(F(c['weight'])*v for c, v in zip(cases, column)) for column in zip(*rows)]
    if (data['scalar_basis'] != BASIS or rows != list(map(list, data['six']))
            or total != [-6, -24, 0, 0, 0]):
        raise ValueError('wrong six-response relation')
    return list(map(str, total))


def unpack(data) -> dict:
    """Read nonzero Q_x terms and enforce the whole signed reflection orbit."""
    terms = {}
    for r, s, value in data['products']:
        pair = tuple(r), tuple(s)
        for x, y in pair:
            if (type(x) != int or type(y) != int or (x-y) % 2 or max(abs(x), abs(y)) > 4):
                raise ValueError('invalid staggered location')
        if r > s or pair in terms or not F(value):
            raise ValueError('invalid product')
        terms[pair] = F(value)
    for (r, s), value in terms.items():
        odd = int(r[0] % 2 != s[0] % 2)
        for signs in product((-1, 1), repeat=2):
            key = tuple(sorted((x*signs[0], y*signs[1]) for x, y in (r, s)))
            if terms.get(key) != signs[odd]*value:
                raise ValueError('broken reflection')
    return terms


def cell_offset(i, r):
    """Positive cell faces. Transform a Q_x sample into (component, row, column)."""
    x, y = r if i == 0 else r[::-1]
    j = (i+x) % 2
    return j, (y+i-j)//2, (x-i+j)//2


def block_checks(terms):
    """Direct polynomial sums on a 5 by 5 block, with outputs in a 9 by 9 block."""
    sums = {k: defaultdict(F) for k in ('force_x', 'force_y', 'torque', 'work')}
    for i, y, x in product(range(2), range(-2, 7), range(-2, 7)):
        for inputs, coefficient in terms.items():
            sites = []
            for r in inputs:
                j, dy, dx = cell_offset(i, r)
                if not (0 <= y+dy < 5 and 0 <= x+dx < 5):
                    break
                sites.append((j, y+dy, x+dx))
            else:
                pair = tuple(sorted(sites))
                sums[('force_x', 'force_y')[i]][pair] += coefficient
                sums['torque'][pair] += (x if i else -y)*coefficient
                if 0 <= x < 5 and 0 <= y < 5:
                    triple = tuple(sorted((*sites, (i, y, x))))
                    sums['work'][triple] += coefficient
    for name, group in sums.items():
        if not group or any(group.values()):
            raise ValueError(f'failed {name} identity')
    return {name: len(group) for name, group in sums.items()}


def correction(field, terms):
    """Evaluate Q for controls only. Isolated fields must have zero margins."""
    result = []
    for i in (0, 1):
        values = {}
        total = np.zeros_like(field[i])
        for pair, coefficient in terms.items():
            for r in pair:
                if r not in values:
                    j, dy, dx = cell_offset(i, r)
                    values[r] = np.roll(field[j], (-dy, -dx), axis=(0, 1))
            if total.dtype != object:
                coefficient = total.dtype.type(coefficient.numerator)/coefficient.denominator
            total += coefficient*values[pair[0]]*values[pair[1]]
        result.append(total)
    return Edges(*result)


def balance_case(field, terms, *, compact, solenoidal):
    """Total force, torque and kinetic work with mass and momentum differentiated."""
    if compact:
        for a in field:
            isolated_torque.require_margin(a, 4)
    rho, h = F(3), F(1, 2)
    base = flux_work.rates(field, rho, h)
    q = correction(field, terms)
    dm = Edges(*(m+rho*a/h for m, a in zip(base.momentum, q)))
    force = [h*h*a.sum() for a in dm]
    power = flux_work.power(field, base._replace(momentum=dm), h)
    torque = []
    if compact:
        for a in dm:
            isolated_torque.require_margin(a, 1)
        torque = [isolated_torque.moment(dm, h, origin)
                  for origin in ((0, 0), (F(7, 3), F(-5, 4)))]
    if any(force+torque) or power['net'] or (power['density'] == 0) != solenoidal:
        raise ValueError('failed compact or periodic budget')
    if (abs(base.density).max() == 0) != solenoidal:
        raise ValueError('unexpected divergence')
    return dict(force=force, power=power, torque=torque, max_Q=max(abs(a).max() for a in q))


def field_checks(terms):
    rows = {}
    for name, field in isolated_torque_check.examples().items():
        for suffix, e in [('', field), ('_reflected', isolated_torque.reflect_x(field))]:
            rows[name+suffix] = balance_case(e, terms, compact=True, solenoidal=name == 'stream')
    for ny, nx in ((3, 2), (7, 9)):
        y, x = np.indices((ny, nx))
        field = Edges((x*x+2*y+1)*F(1, 3), (3*x+y*y-x*y)*F(1, 5))
        rows[f'periodic_{ny}x{nx}'] = balance_case(field, terms, compact=False, solenoidal=False)
    return rows


def polynomial_checks(terms, phi):
    """Test true, reference and added acceleration on both face lattices."""
    streams = [(a, n-a) for n in range(1, 6) for a in range(n+1)]
    counts = [0]*5
    squares = baseline = 0
    for i in (0, 1):
        singles = {p: prior.polynomial_case([p], i) for p in streams}
        for p, q in combinations_with_replacement(streams, 2):
            degree = sum(p)+sum(q)-2
            if degree > 4:
                continue
            counts[degree] += 1
            u, true, rate = singles[p]
            v, exact_q, rate_q = singles[q]
            if p == q:
                squares += 1
            else:
                _, joint, total = prior.polynomial_case([p, q], i)
                true, rate = joint-true-exact_q, total-rate-rate_q

            def sample(field, offset):
                j, dy, dx = cell_offset(i, offset)
                return field[j][2+dy, 2+dx]

            added = sum(value*sample(u, r)*sample(v, s) for (r, s), value in terms.items())
            if p != q:
                added += sum(value*sample(v, r)*sample(u, s) for (r, s), value in terms.items())
            predicted = sum(a*b for a, b in zip(phi, scalar_response(p, q, i)))
            baseline += int(rate-true != predicted)
            if not isinstance(added, F) or rate+added-true != predicted:
                raise ValueError(f'polynomial failure for {p}, {q}, component {i}')
    if not baseline:
        raise ValueError('degenerate baseline')
    return dict(by_degree=counts, pure=squares, mixed=sum(counts)-squares,
                without_Q_mismatches=baseline)


def force_examples(terms, phi):
    """Use two explicit divergence-free polynomial fields on interior faces."""
    rows = []
    for h in (F(1), F(1, 2), F(1, 4)):
        line = np.arange(-3, 4)*h
        x, y = np.meshgrid(line-h/2, line)
        # Transverse averages of v include the x²/2 contribution h²/24.
        cases = [('curved', (1-x-h/2)*y, (x*x+(y+h/2)**2)/2+h*h/24, h*h/24, -F(1, 6)),
                 ('rotation', y, -x+x*x/2+h*h/24, F(0), -F(1, 6)-phi[4])]
        for name, u, v, exact, coefficient in cases:
            field = Edges(u, v)
            base = flux_work.rates(field, F(3), h)
            rate = base.acceleration.x[3, 3]
            actual = rate+correction(field, terms).x[3, 3]/h
            if base.face_density.x[3, 3] or actual-exact != h*h*coefficient:
                raise ValueError('incorrect force error')
            rows.append(dict(field=name, h=h, exact=exact, R301=rate, corrected=actual,
                             error=actual-exact))
    return rows


POINTS = ((0., 0.), (.17, -.29), (.72, .21), (-.45, .91))
SIZES = (96, 192, 384)


def wide_means(x, y, h, i):
    """Use complex exponentials for the extended-precision wave reference."""
    # Real part of -i exp(i theta) gives sin(theta). Include both frequencies.
    modes = []
    for (a, b), amplitude, phase in transport_moments.WAVES:
        for sign in (-1, 1):
            value = -sign*1j*np.longdouble(amplitude)*np.exp(sign*1j*(a*x+b*y+np.longdouble(phase)))/2
            modes.append(((sign*a, sign*b), (b*value, -a*value)))

    def mean(k):
        z = k*h/2
        return np.sin(z)/z if k else 1

    velocity = acceleration = 0
    for k, v in modes:
        velocity += v[i].real*mean(k[1-i])
        for l, u in modes:
            scale = mean(k[1-i]+l[1-i])
            acceleration += ((l[0]*v[0]+l[1]*v[1])*u[i]).imag*scale
    return velocity, acceleration


def wave_errors(terms, n, dtype):
    """Measure acceleration and both loops at the same fixed points."""
    h = 2*np.arccos(dtype(-1))/n
    line = np.arange(-5, 6, dtype=dtype)*h
    means = transport_moments.wave_means if dtype == np.float64 else wide_means
    divergence = 0
    rows = []
    for px, py in POINTS:
        row = []
        for location in (0, 1, 2):
            # Position the x face, y face or loop center at the selected point.
            x, y = np.meshgrid(line+px-(location != 1)*h/2, line+py-(location != 0)*h/2)
            u, ax = means(x+h/2, y, h, 0)
            v, ay = means(x, y+h/2, h, 1)
            field = Edges(u, v)
            base = flux_work.rates(field, dtype(1), h)
            divergence = max(divergence, abs(base.density[1:-1, 1:-1]).max())
            q = correction(field, terms)
            error = Edges(base.acceleration.x+q.x/h-ax, base.acceleration.y+q.y/h-ay)
            if location < 2:
                row.append(error[location][5, 5])
            else:
                finite = Edges(error.x[:, :-1], error.y[:-1, :])
                row.extend((curl(finite, h)[5, 5], reconstructed(finite, h)[4, 4]))
        rows.append(row)
    if not divergence < 64*n*np.finfo(float).eps:
        raise ValueError('wave divergence')
    return np.array(rows), float(divergence)


def wave_checks(terms):
    if np.finfo(np.longdouble).eps >= np.finfo(float).eps:
        raise ValueError('extended precision required')
    results = []
    previous = {}
    for n in SIZES:
        errors, div = wave_errors(terms, n, np.float64)
        wide, wide_div = wave_errors(terms, n, np.longdouble)
        gap = float(abs(errors-wide).max())
        if not gap < 2.e-9:
            raise ValueError('wave precision')
        row = dict(n=n, signed=errors.tolist(), precision_gap=gap, divergence=max(div, wide_div))
        for name, samples in [('acceleration', np.hypot(*errors[:, :2].T)),
                              ('curl', errors[:, 2]), ('reconstructed', errors[:, 3])]:
            norms = row[name] = dict(rms=float(np.sqrt(np.mean(samples**2))),
                                     max=float(abs(samples).max()))
            for metric in ('rms', 'max'):
                if n != SIZES[0]:
                    order = log2(previous[name, metric]/norms[metric])
                    norms[metric+'_order'] = order
                    if name == 'acceleration':
                        if n == SIZES[-1] and not abs(order-2) < .15:
                            raise ValueError(f'acceleration refinement {row}')
                    elif not order > 3.7:
                        raise ValueError(f'curl refinement {row}')
                previous[name, metric] = norms[metric]
        results.append(row)
    return results


def check(data):
    relation = verify_six(data)
    phi = list(map(F, data['phi']))
    if len(phi) != 5 or phi[0]+4*phi[1] != F(1, 6):
        raise ValueError('necessary condition failed')
    terms = unpack(data)
    return dict(weighted_gradient=relation, products=len(terms),
                block=block_checks(terms), fields=field_checks(terms),
                polynomials=polynomial_checks(terms, phi), forces=force_examples(terms, phi),
                points=POINTS, waves=wave_checks(terms))


def fraction_string(value):
    if not isinstance(value, F):
        raise TypeError(type(value))
    return str(value)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('witness', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prerequisites(prior.ROOT)
    raw = args.witness.read_bytes()
    report = check(json.loads(raw))
    report.update(inputs=INPUTS, witness_sha256=sha256(raw).hexdigest())
    with args.output.open('x') as out:
        print(json.dumps(report, indent=2, default=fraction_string, allow_nan=False), file=out)
    print('Verified exact balances and fourth-order curl of the acceleration error.')
