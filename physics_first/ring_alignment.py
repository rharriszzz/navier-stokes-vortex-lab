"""R414. Circular uncertainty of a reported, constant grid offset.

An image cell contains its upper tie and excludes its lower tie.
A reported uncertainty includes both ends. Fractions are in µm.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from itertools import pairwise

from .ring_hidden import PATTERNS
from .ring_vertical import FINE

FAMILIES = ('AB', 'AC')
STATES = {'none': (), 'AB': ('AB',), 'AC': ('AC',), 'both': FAMILIES}
HORIZONTAL = ('hidden', 'known')


def validate(d: F, q: F = F(0), e: F = F(0)):
    if not all(type(t) in (F, int) for t in (d, q, e)):
        raise ValueError('use exact fractions or integers')
    if not 0 < d <= 1 or not 0 <= q < d or not 0 <= e <= F(d)/2:
        raise ValueError('expected 0 < δ ≤ 1, 0 ≤ q < δ and 0 ≤ ε ≤ δ/2')


def circular(d: F, q: F, z: F) -> F:
    validate(d, q)
    diff = (q-z) % d
    return min(diff, d-diff)


@dataclass(frozen=True)
class Onset:
    """An infimum for the uncertainty and whether equality works."""
    bound: F
    included: bool

    def admits(self, e: F) -> bool:
        return e > self.bound or (self.included and e == self.bound)


def earliest(values) -> Onset | None:
    """Any one of the onset conditions suffices."""
    return min(values, key=lambda v: (v.bound, not v.included), default=None)


def together(*values: Onset) -> Onset:
    """All the onset conditions must hold."""
    return max(values, key=lambda v: (v.bound, not v.included))


@cache
def lifts(d: F, label: str) -> tuple[tuple[F, F], ...]:
    if not FINE < d < 1 or label not in PATTERNS:
        raise ValueError('cells A, B and C are used only for ⅔ < δ < 1')
    lo, hi = PATTERNS[label].arc(d)
    return tuple((lo+s, hi+s) for s in (-d, F(0), d))


def distance(d: F, q: F, label: str) -> Onset:
    """Distance to (lo,hi] on a circle. The nearer boundary can be excluded."""
    validate(d, q)
    candidates = []
    for lo, hi in lifts(d, label):
        radius = max(F(0), lo-q, q-hi)
        candidates.append(Onset(radius, q+radius > lo))
    return earliest(candidates)


def witness(d: F, q: F, e: F, label: str) -> F | None:
    """An admissible phase or None, by intersecting the actual lifted intervals."""
    validate(d, q, e)
    for lo, hi in lifts(d, label):
        left, right = max(lo, q-e), min(hi, q+e)
        if left <= right and right > lo:
            return ((left+right)/2) % d
    return None


def thresholds(d: F, q: F) -> dict[str, Onset]:
    """First uncertainty admitting each pair of previously ambiguous z cells."""
    validate(d, q)
    if not FINE < d < 1:
        return {}
    edges = {s: distance(d, q, s) for s in PATTERNS}
    return {pair: together(*(edges[k] for k in pair)) for pair in FAMILIES}


def state(d: F, q: F, e: F) -> str:
    validate(d, q, e)
    active = tuple(k for k, v in thresholds(d, q).items() if v.admits(e))
    return next(label for label, members in STATES.items() if members == active)


def onset(d: F, q: F, families=FAMILIES) -> Onset | None:
    by_pair = thresholds(d, q)
    families = tuple(families)
    if set(families)-set(FAMILIES):
        raise ValueError('unknown vertical cell pair')
    return earliest(v for k, v in by_pair.items() if k in families)


def reports(d: F, e: F):
    """All q, with fixed ε. Each returned q arc is (lo,hi] modulo δ."""
    validate(d, e=e)
    cuts = {F(0), d}
    if FINE < d < 1:
        for label in PATTERNS:
            lo, hi = PATTERNS[label].arc(d)
            cuts.update(((lo-e)%d, (hi+e)%d))
    for lo, hi in pairwise(sorted(cuts)):
        yield lo, hi, state(d, hi%d, e)


def radii(d: F, q: F):
    """All ε with q fixed. Separate every endpoint from adjacent open intervals."""
    edges = {F(0), F(d)/2, *(t.bound for t in thresholds(d, q).values())}
    left = F(0)
    for right in sorted(edges):
        if left < right:
            yield left, right, False, state(d, q, (left+right)/2)
        yield right, right, True, state(d, q, right)
        left = right
