"""R427. The six geometry and count choices that can change with precision.

Start from the R423 hidden match. The sign rule can remove matches
at ν ≤ w. The exact instrument can remove additional four-count
matches at ν > w. For a positive radius only the two no-count
exceptions can still differ from the hidden result.
"""
from fractions import Fraction as F
from functools import lru_cache
from typing import NamedTuple

from .ring_intervals_regions import RULES, holds, profile
from .ring_lag_plan import D, H, Onset, ZERO, validate

W = 1-D


class Limits(NamedTuple):
    onset: Onset | None
    sign: bool

    def decisions(self, eta: F) -> tuple[bool, ...]:
        t = self.onset
        return bool(t and t.attained), bool(t and t.admits(eta)), self.sign, t is not None


def outer(a: F, b: F, nu: F) -> bool:
    """A negative center interval where the exact value improves on its sign."""
    if a == b:
        return -H < a < -W
    return nu-3*W <= a and b <= -nu


@lru_cache(maxsize=8192, typed=True)
def limits(n: int, a: F, b: F, nu: F, choice='two') -> Limits:
    """First radius, attainment, and whether a shared sign admits a match."""
    validate(a, b, nu, choice=choice)
    if (n, choice) not in RULES:
        raise ValueError('unknown geometry')
    a, b, nu = map(F, (a, b, nu))
    if not holds(RULES[n, choice], profile(D, a, b, nu)):
        return Limits(None, False)

    if choice == 'none' and n in (22, 1893) and nu <= W:
        lower = a if n == 22 else -b
        return Limits(Onset(max(ZERO, lower-W)/2, False), False)
    if n in (1425, 177):
        if choice == 'two' and nu <= W and -W <= a < 0 < b <= W:
            return Limits(Onset(ZERO, False), False)
        if choice == 'all':
            if nu <= W:
                return Limits(Onset(ZERO, False), False)
            lo, hi = (a, b) if n == 1425 else (-b, -a)
            if outer(lo, hi, nu):
                return Limits(Onset(ZERO, False), True)
    return Limits(Onset(ZERO, True), True)


def bound_cuts(a: F, b: F) -> tuple[F, ...]:
    """All ν cut values, independent of η. Each positive cut stays on its left."""
    validate(a, b, 0)
    cuts = {ZERO, W, H}
    for lo, hi in ((a, b), (-b, -a)):
        cuts.update(t for t in (lo-W, 3*W+lo, -hi) if 0 < t < H)
    return tuple(sorted(cuts))


def first(numbers, a: F, b: F, nu: F, choice='two') -> Onset | None:
    """One ambiguous comparison suffices. At a tie any attained endpoint wins."""
    values = (limits(n, a, b, nu, choice).onset for n in set(numbers))
    return min((t for t in values if t), default=None, key=lambda t: (t.radius, not t.attained))
