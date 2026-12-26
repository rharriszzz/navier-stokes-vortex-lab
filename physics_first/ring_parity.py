"""R391. Reverse a finite outline shift on the five saved positions.

An Observation stores the center and three absolute numerical radii.
Only identical quantities with opposite coefficients cancel. All other
charges add by absolute value, including costs on the two opposing moves.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

from .ring_direction import down
from .ring_flight import MODELS, ROOT, Observation
from .ring_loop import strict_sign
from .ring_mixed import upper
from .ring_outline_geometry import OFFSETS
from .ring_radius import require
from .ring_retrace import ASSIGNMENTS

ZERO = Observation(F(0), F(0), F(0), F(0))
UNIT = F(1, 1000)
AXES = ('x', 'z')
POSITIONS = ((1, 2), (3, 4))


def combine(*terms):
    """Exact linear combination and absolute sum on each uncertainty model."""
    require(terms, 'missing terms')
    value = sum(F(k)*v.value for k, v in terms)
    costs = [sum(abs(F(k))*getattr(v, n) for k, v in terms) for n in MODELS]
    return Observation(value, *costs)


def project(a: Observation, b: Observation):
    """(a + √3 b)/2, keeping coefficient and data error and their product."""
    lo, hi = ROOT
    center, error = (lo+hi)/2, (hi-lo)/2
    value = (a.value+center*b.value)/2
    charges = []
    for x, y in zip(a.costs, b.costs, strict=True):
        e = (x+hi*y+error*abs(b.value))/2
        for i, j, k in product((-1, 1), (-1, 1), ROOT):
            corner = (a.value+i*x+k*(b.value+j*y))/2
            require(abs(corner-value) <= e, 'radical corner')
        charges.append(e)
    return Observation(value, *charges)


def rotate(x, z):
    """Common lab basis. The radial unit of the far section is minus perpendicular."""
    return project(x, z), project(z.reverse(), x)


def direction(obs, model='direct'):
    require(model in MODELS, 'unknown uncertainty')
    e = getattr(obs, model)
    return strict_sign(obs.value, e, not e)['sign']


def stronger(odd, even, model):
    """Use |odd|−|even| and the sum of both costs, without taking ratios."""
    e = getattr(odd, model)+getattr(even, model)
    result = strict_sign(abs(odd.value)-abs(even.value), e, not e)['sign']
    return {'fixed': 'fixed', 'positive': 'reversing', 'negative': 'unchanged',
            'unresolved': 'unresolved'}[result]


@dataclass(frozen=True)
class Axis:
    odd: Observation
    even: Observation

    @property
    def speed(self):
        return combine((-1/UNIT, self.odd))

    def response(self, component):
        require(component in (-1, 0, 1), 'unlisted shift')
        return combine((component, self.odd), (abs(component), self.even))


def split(minus, plus, across):
    require(plus.value-minus.value == across.value, 'different signed difference')
    axis = Axis(combine((F(1, 2), across)), combine((F(1, 2), minus), (F(1, 2), plus)))
    require(axis.response(-1).value == minus.value and axis.response(1).value == plus.value,
            'failed two-way reconstruction')
    return axis


def responses(front, back):
    """Map the two signed section responses to relative and mean displacements."""
    require(len(front) == len(back) == 2, 'two axes')
    f, b = [tuple(r.speed for r in pair) for pair in (front, back)]
    relative = tuple(combine((F(1, 2), u), (F(1, 2), v)) for u, v in zip(f, b, strict=True))
    mean = tuple(u.minus(v) for u, v in zip(f, b, strict=True))
    return dict(facing=f, far=b, relative=relative, mean=mean)


def step(i, j):
    require(i in range(5) and j in range(5), 'unknown position')
    return tuple(y-x for x, y in zip(OFFSETS[i], OFFSETS[j], strict=True))


def flags(i, j):
    """Change of axis indicators. On opposite shifts the even term cancels exactly."""
    return tuple(abs(y)-abs(x) for x, y in zip(OFFSETS[i], OFFSETS[j], strict=True))


def decompose(i, j, axes, vectors):
    require(i in range(25) and j in range(25), 'unknown assignment')
    (f, b), (g, c) = ASSIGNMENTS[i], ASSIGNMENTS[j]
    u, v = step(f, g), step(b, c)
    rel = tuple(x-y for x, y in zip(u, v, strict=True))
    mean = tuple(F(x+y, 2) for x, y in zip(u, v, strict=True))

    def contribution(k, parts):
        return combine(*((x*UNIT, w) for x, w in zip(parts, vectors[k], strict=True)))

    r, m = contribution('relative', rel), contribution('mean', mean)
    odd = contribution('facing', u).minus(contribution('far', v))
    require(r.value+m.value == odd.value, 'mean and relative')
    combined = combine((1, r), (1, m))
    require(all(e <= h for e, h in zip(odd.costs, combined.costs, strict=True)),
            'lost cost on separately bounded components')

    def even(side, mask):
        return combine(*((x, w.even) for x, w in zip(mask, axes[side], strict=True)))

    same = even('far', flags(b, c)).minus(even('facing', flags(f, g)))
    return rel, mean, dict(relative=r, mean=m, odd=odd, even=same,
                           total=combine((1, combined), (1, same)))


def report(obs, model):
    cost = getattr(obs, model)
    return dict(center=obs.value, cost=cost, low=down(obs.value-4*cost),
                high=upper(obs.value+4*cost), sign=direction(obs, model))
