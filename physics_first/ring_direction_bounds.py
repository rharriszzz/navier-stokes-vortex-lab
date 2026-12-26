"""R381. Outward bounds for a symmetric direction error in radians.

All comparisons use rational arithmetic. No library trigonometric function
or floating point subtraction of a cosine from one enters a decision.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import ceil, floor, isqrt
from typing import NamedTuple

RAD = 10**10
DEG = 10**9
PRECISION = 10**36
SIGNS = {'lower': 1, 'upper': -1}  # Distances 1+P, 1−P.


class Bounds(NamedTuple):
    low: F
    high: F

    def scale(self, c: F) -> 'Bounds':
        x, y = self.low*c, self.high*c
        return Bounds(min(x, y), max(x, y))

    def plus(self, other: 'Bounds') -> 'Bounds':
        return Bounds(self.low+other.low, self.high+other.high)


def enclose(x: F, y: F) -> Bounds:
    """Round the lower and upper sums outward to keep the evidence compact."""
    return Bounds(F(floor(min(x, y)*PRECISION), PRECISION),
                  F(ceil(max(x, y)*PRECISION), PRECISION))


def alternating(t: F, first: int) -> Bounds:
    """Consecutive partial sums of sin(t) or 1−cos(t) on [0,1]."""
    if not 0 <= t <= 1 or first not in (1, 2):
        raise ValueError('Taylor domain')
    t = F(t)
    total = term = t if first == 1 else t*t/2
    for n in range(first+2, first+22, 2):
        term *= -t*t/(n*(n-1))
        before = total
        total += term
    return enclose(before, total)


def pi_bounds() -> Bounds:
    """Machin's identity, with alternating arctangent series."""
    def atan_inverse(q):
        terms = [F((-1)**i, (2*i+1)*q**(2*i+1)) for i in range(29)]
        return enclose(sum(terms[:-1]), sum(terms))
    return atan_inverse(5).scale(16).plus(atan_inverse(239).scale(-4))


PI = pi_bounds()


def degree_ticks(radians: F) -> int:
    """Round toward zero, including uncertainty in the conversion constant."""
    if radians < 0:
        raise ValueError('negative allowance')
    return floor(F(radians)*180*DEG/PI.high)


def decimal(ticks: int, unit: int) -> str:
    whole, tail = divmod(ticks, unit)
    return f'{whole}.{tail:0{len(str(unit))-1}d}'


def root(x: F) -> Bounds:
    """Integer square root after scaling, retaining exact squares on this grid."""
    n = isqrt(floor(x*PRECISION**2))
    exact = n*n == x*PRECISION**2
    return Bounds(F(n, PRECISION), F(n if exact else n+1, PRECISION))


def maximum(a: F, b: F, sine: Bounds, bend: Bounds) -> tuple[Bounds, str]:
    """Enclose max a(1−cos t)+b sin t from zero to the given endpoint.

    b is nonnegative after taking the worse sign of the angle. For a<0
    the derivative decreases. If it changes sign, the maximum is a plus
    the length of (a,b). An uncertain derivative never rules out that peak.
    """
    if b < 0:
        raise ValueError('expected a sine magnitude')
    edge = bend.scale(a).plus(sine.scale(b))
    edge = Bounds(max(F(0), edge.low), max(F(0), edge.high))
    if a >= 0:
        return edge, 'endpoint'
    if b == 0:
        return Bounds(F(0), F(0)), 'zero'
    cosine = Bounds(1-bend.high, 1-bend.low)
    slope = sine.scale(a).plus(cosine.scale(b))
    if slope.low >= 0:
        return edge, 'endpoint'
    length = root(a*a+b*b)
    peak = Bounds(max(F(0), a+length.low), a+length.high)
    if slope.high <= 0:
        return peak, 'interior'
    return Bounds(edge.low, peak.high), 'endpoint or interior'


@dataclass(frozen=True)
class Response:
    """Central coefficients of (cos θ−1, sin θ) and their numerical radii."""
    normal: F
    crossed: F
    normal_error: F
    crossed_error: F

    def __post_init__(self):
        for name in ('normal', 'crossed', 'normal_error', 'crossed_error'):
            object.__setattr__(self, name, F(getattr(self, name)))
        if min(self.normal_error, self.crossed_error) < 0:
            raise ValueError('negative response cost')


class Cost(NamedTuple):
    loss: Bounds
    extra: Bounds
    where: str

    @property
    def strict(self) -> Bounds:
        return self.loss.plus(self.extra.scale(4))

    def decision(self, room: F) -> str:
        if self.strict.high < room:
            return 'sufficient'
        if self.strict.low == room == self.strict.high:
            return 'excluded equality'
        if self.strict.low >= room:
            return 'outside sufficient bound'
        return 'unresolved'


def costs(response: Response, radius: F) -> dict[str, Cost]:
    sine = alternating(radius, 1)
    bend = alternating(radius, 2)
    extra = bend.scale(response.normal_error).plus(sine.scale(response.crossed_error))
    result = {}
    for margin, d in SIGNS.items():
        loss, where = maximum(d*response.normal, abs(response.crossed), sine, bend)
        result[margin] = Cost(loss, extra, where)
    return result


def allowance(rooms: dict[str, F], response: Response) -> int | None:
    """Largest certified reporting tick in [0,1] rad. Zero itself must pass."""
    def passes(ticks):
        at = costs(response, F(ticks, RAD))
        return all(at[name].decision(rooms[name]) == 'sufficient' for name in SIGNS)

    if not passes(0):
        return None
    lo, hi = 0, RAD
    if passes(hi):
        return hi
    while hi-lo > 1:
        mid = (lo+hi)//2
        if passes(mid):
            lo = mid
        else:
            hi = mid
    return lo
