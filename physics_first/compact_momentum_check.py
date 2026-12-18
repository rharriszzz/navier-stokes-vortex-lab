"""Independent exact checks for R314. Evaluate the R301 reference without a time step."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations_with_replacement, product
import json
from pathlib import Path

import numpy as np

from . import flux_work
from .disk_circulation import Edges
from .transport_moments import polynomial_acceleration, polynomial_mean


ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'
INPUTS = {
    'r313/controls.json': '27856f6cd34e92927c1ed01d677ef2bb8950c10394551c537df06abd6b57f75a',
    'r314/PLAN.md': '370e1d1bfc8acb1ba0175d1e422b1aed257124a1103a0cf9a99454bb494fb235',
}


def prerequisites(root: Path) -> None:
    for name, digest in INPUTS.items():
        if sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed prerequisite {name}')


def sample(field, offset):
    """The output x face sits at doubled coordinates (1,0) relative to its cell."""
    x, y = offset
    return field[y % 2][2+y//2, 2+(x+1)//2]


def polynomial_case(stream, i):
    """R301 and true transverse acceleration at the central face on a unit grid."""
    velocity = [{(0, 0): F(0)}, {(0, 0): F(0)}]
    for a, b in stream:
        if b:
            velocity[0][a, b-1] = F(-b)
        if a:
            velocity[1][a-1, b] = F(a)
    h = F(1)
    line = np.arange(-2, 3)*h
    x, y = np.meshgrid(line-(i == 0)*h/2, line-(i == 1)*h/2)
    field = Edges(polynomial_mean(velocity[0], 0, x+h/2, y, h),
                  polynomial_mean(velocity[1], 1, x, y+h/2, h))
    state = flux_work.rates(field, F(3), h)
    if state.face_density[i][2, 2]:
        raise ValueError('stream input changed face density')
    true = polynomial_mean(polynomial_acceleration(velocity, i), i, F(0), F(0), h)
    rate = state.acceleration[i][2, 2]
    if not isinstance(rate, F) or not isinstance(true, (int, F)):
        raise TypeError('lost exact polynomial arithmetic')
    return field, true, rate


def local_pair(output, inputs):
    """Return the equivalent Q_x product, or None if this output cannot see both inputs."""
    i, x, y = output
    offsets = []
    for component, a, b in inputs:
        dx, dy = a-x, b-y
        if dx % 2 != dy % 2 or dy % 2 != (component != i):
            raise ValueError('inconsistent face lattices')
        if max(abs(dx), abs(dy)) > 4:
            return None
        offsets.append((dx, dy) if i == 0 else (dy, dx))
    return tuple(sorted(offsets))


def absolute_balances(weights: dict) -> dict:
    """Place named monomials at fixed locations and enumerate possible outputs.

    Count a repeated face only once as the site of the work multiplier. Torque
    uses doubled coordinates about the first input, which is at the origin.
    """
    total = defaultdict(F)
    for factor, triple in weights['work']:
        for output in set(map(tuple, triple)):
            inputs = list(map(tuple, triple))
            inputs.remove(output)
            pair = local_pair(output, inputs)
            if pair is not None:
                total[pair] += F(factor)
    for kind in ('force', 'torque'):
        for factor, label in weights[kind]:
            if kind == 'force':
                component, inputs = label
            else:
                component, inputs = None, label
            first, x, y = inputs[0]
            if (x, y) != (0, 0):
                raise ValueError('unexpected moment origin')
            for a, b in product(range(-4, 5), repeat=2):
                if a % 2 != b % 2:
                    continue
                i = (first+a) % 2
                if component is not None and i != component:
                    continue
                pair = local_pair((i, a, b), inputs)
                if pair is not None:
                    lever = 1 if kind == 'force' else (a if i else -b)
                    total[pair] += F(factor)*lever
    return total


def polynomial_terms(weights, pairs):
    """Evaluate the named cross terms by physical integration and actual R301 rates."""
    cases, terms = [], defaultdict(F)
    for kind in ('degree_1', 'degree_3'):
        for factor, (p, q) in weights[kind]:
            if sum(p)+sum(q)-2 != int(kind[-1]) or p == q:
                raise ValueError('unexpected stream pair')
            # Swapping the axes and components reverses the stream sign.
            # It cancels in the quadratic response.
            for i in (0, 1):
                a, b = (p, q) if i == 0 else (p[::-1], q[::-1])
                u, au, ru = polynomial_case([a], i)
                v, av, rv = polynomial_case([b], i)
                _, joint, rate = polynomial_case([a, b], i)
                exact, base = joint-au-av, rate-ru-rv
                if i == 0:
                    cases.append(dict(stream=[p, q], weight=factor, exact=str(exact),
                                      R301=str(base), required=str(exact-base)))
                    for r, s in pairs:
                        cross = sample(u, r)*sample(v, s) + sample(v, r)*sample(u, s)
                        terms[r, s] += F(factor)*cross
                elif (str(exact), str(base)) != (cases[-1]['exact'], cases[-1]['R301']):
                    raise ValueError('axis mismatch')
    return cases, terms


def projection(values, pairs):
    """Sum over all four reflections of every raw product, retaining stabilizers."""
    columns = set()
    for a, b in pairs:
        axis = int(a[0] % 2 != b[0] % 2)
        orbit = defaultdict(int)
        for signs in product((-1, 1), repeat=2):
            pair = tuple(sorted((x*signs[0], y*signs[1]) for x, y in (a, b)))
            orbit[pair] += signs[axis]
        if sum(sign*values[key] for key, sign in orbit.items()):
            raise ValueError(f'left side did not cancel on {a}, {b}')
        if any(orbit.values()):
            columns.add(min(orbit))
    return len(columns)


def mixed_work(a, b, c, d):
    """Two x sites measured from the unique y site. Swap axes for two y sites."""
    return -b**3-d**3-(b+d)/4 - 6*(c-a)*(d-b)*(a+c)/2


def hand_identity(pair):
    """Coefficient of a raw x product from the short proof, in grid spacings.

    It is a sum of a force weight, a midpoint torque weight times a lever
    and a symmetric weight on the three work sites.
    """
    (ax, ay), (bx, by) = sorted(pair, key=lambda r: r[0] % 2)
    a, b, c, d = (F(n, 2) for n in (ax, ay, bx, by))
    dx, dy = c-a, d-b
    lever = (b+d)/2
    if bx % 2 == 0:  # Three horizontal velocities, first at zero.
        work = 3*(a*(b*b+dy*dy-2*d*d) + c*(d*d+dy*dy-2*b*b))
        return -6*dx*dy*lever + work
    if ax % 2:  # The x output is the unique horizontal velocity.
        torque = 6*dx*dy
        work = mixed_work(b, a, d, c)
        return torque*lever + work
    # Horizontal velocities at zero and (a,b), vertical velocity at (c,d).
    force = -dy*(3*(dx*dx+dy*dy)/2+F(1, 4))
    torque = 3*(dx*dx-dy*dy)
    work = mixed_work(-c, -d, a-c, b-d)
    return force + torque*lever + work


def check_certificate(data):
    weights = data['weights']
    offsets = [(x, y) for x in range(-4, 5) for y in range(-4, 5) if (x-y) % 2 == 0]
    pairs = list(combinations_with_replacement(offsets, 2))
    cases, terms = polynomial_terms(weights, pairs)
    rhs = sum(F(c['weight'])*F(c['required']) for c in cases)
    if rhs != 1:
        raise ValueError('right side is not one')
    balance = absolute_balances(weights)
    columns = projection({p: terms[p]+balance[p] for p in pairs}, pairs)
    if (len(pairs), columns) != (data['products'], data['columns']):
        raise ValueError('incomplete basis')
    for pair in pairs:
        if hand_identity(pair) != terms[pair]:
            raise ValueError(f'hand identity failed at {pair}')
    return dict(products=len(pairs), columns=columns, hand_identities=len(pairs), cases=cases,
                counts={k: len(v) for k, v in weights.items()}, left=0, right=str(rhs))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prerequisites(ROOT)
    data = args.certificate.read_bytes()
    report = check_certificate(json.loads(data))
    report.update(inputs=INPUTS, certificate_sha256=sha256(data).hexdigest())
    with args.output.open('x') as out:
        print(json.dumps(report, indent=2), file=out)
    print('Verified 0 = 1. Incompatible constraints.')
