"""R411. A midpoint test for saved vertical changes on the two sides.

The complete flag behavior is determined by the stored lengths from
down to center, center to up, and down to up. A stationary component
never triggers the test. The direction signs are those checked in R410.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache

from .ring_clearance import Comparison
from .ring_components import Axis, choices

THRESHOLD = F(3, 2)
FINE = F(2, 3)
TIE = F(3, 4)
RULES = ('strict', 'inclusive')
LAYOUTS = ('either', 'separate')
STATES = ('000', '001', '011', '101')
TRUE = '001'
LEVELS = (0, 0, 0, -1, 1)
# a single column index into zero followed by the three flag digits
ROUTES = {(0,): 0, (-1,): 0, (1,): 0, (-1, 0): 1, (0, 1): 2, (-1, 1): 3}


def large(distance: F, rule: str) -> bool:
    if rule not in RULES:
        raise ValueError('choose strict or inclusive')
    return distance > THRESHOLD or rule == 'inclusive' and distance == THRESHOLD


def state(axis: Axis, d: F, rule: str) -> str:
    """Decisions for lower, upper and complete spans of the z levels."""
    if not 0 < d <= 1 or not axis.span or not axis.span.contains(d):
        raise ValueError('mark pattern outside the image range')
    a, b = axis.negative, axis.positive
    return ''.join(str(int(large(d*n, rule))) for n in (a, b, a+b))


@cache
def route(i: int, j: int) -> tuple[int, int]:
    """Facing and far route IDs, independent of the direction of a move."""
    if any(type(n) is not int or n not in range(25) for n in (i, j)):
        raise ValueError('unknown drawing')
    return tuple(ROUTES[tuple(sorted({LEVELS[p], LEVELS[q]}))]
                 for p, q in zip(divmod(i, 5), divmod(j, 5), strict=True))


def flags(path: tuple[int, int], code: str, layout: str) -> str:
    if code not in STATES or layout not in LAYOUTS:
        raise ValueError('unknown flags or layout')
    values = '0'+code
    pair = ''.join(values[i] for i in path)
    return pair if layout == 'separate' else max(pair)


@cache
def compatible(p: Comparison, layout: str) -> tuple[str, ...]:
    a, b = route(p.i, p.j), route(p.k, p.l)
    return tuple(s for s in STATES if flags(a, s, layout) == flags(b, s, layout))


@dataclass(frozen=True)
class Region:
    """An increment interval with explicit decisions at both endpoints."""
    lo: F
    hi: F
    left: bool
    right: bool

    def contains(self, d: F) -> bool:
        return (self.lo < d or self.left and self.lo == d) and (d < self.hi or self.right and self.hi == d)

    @property
    def sample(self) -> F:
        return (self.lo+self.hi)/2


REGIONS = (Region(F(0), FINE, False, True), Region(FINE, TIE, False, False),
           Region(TIE, TIE, True, True), Region(TIE, F(1), False, False),
           Region(F(1), F(1), True, True))


def region_index(d: F) -> int:
    if not 0 < d <= 1:
        raise ValueError('expected 0 < image increment ≤ 1 µm')
    return next(i for i, r in enumerate(REGIONS, 1) if r.contains(d))


def outcomes(d: F, rule: str, z: F | None = None) -> tuple[str, ...]:
    """All possible vertical flag rules, or just the one selected by z."""
    region_index(d)
    return tuple(sorted({state(axis, d, rule) for axis in choices(d, z)}))


def initial_limit(enabled: list[bool]) -> tuple[F, bool]:
    """Upper end of the first safe interval. (0, False) denotes no such interval."""
    if len(enabled) != len(REGIONS):
        raise ValueError('missing region')
    for interval, ambiguous in zip(REGIONS, enabled, strict=True):
        if ambiguous:
            return interval.lo, interval.lo > 0 and not interval.left
    return F(1), True
