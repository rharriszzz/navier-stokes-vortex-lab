"""R428. A compact joint rule for all 28 geometry and count choices, in µm.

The exact and sign choices bracket the joint result. Only two
four-count geometries can lie between those limits. See the rank
proof and the two signed gaps in docs/physics-first/r428/REPLAY.md.
"""
from fractions import Fraction as F
from functools import lru_cache
from typing import NamedTuple

from . import ring_lag_plan_regions as prior
from .ring_lag_arc import Onset
from .ring_lag_plan import ZERO
from .ring_lag_plan_regions import W


class Limits(NamedTuple):
    reading: Onset | None
    joint: Onset | None

    def decisions(self, eta: F) -> tuple[bool, ...]:
        """Value, finite reading, exact sign, both instruments, hidden."""
        t, j = self.reading, self.joint
        return (bool(t and t.admits(0)), bool(t and t.admits(eta)),
                j is not None, bool(j and j.admits(eta)), t is not None)


@lru_cache(maxsize=8192, typed=True)
def limits(n: int, a: F, b: F, nu: F, choice='two') -> Limits:
    """A common sign is necessary. A common true value is sufficient."""
    case = prior.limits(n, a, b, nu, choice)
    if not case.sign:
        return Limits(case.onset, None)
    if case.onset.admits(0):
        return Limits(case.onset, Onset(ZERO, True))

    # Only the all-count exceptions in R427 remain. For 177
    # reflect the center interval, keeping the lag direction.
    if choice != 'all' or n not in (1425, 177) or nu <= W:
        raise ArithmeticError('unexpected sign-only case')
    p, q = (-a, -b) if n == 1425 else (b, a)
    cap = min(q, 3*W-p)
    # At a fixed shift a bound beyond this cap admits touching
    # cells of one sign. Their common endpoint remains excluded.
    radius = (cap-W)/2 if nu <= cap else ZERO
    return Limits(case.onset, Onset(radius, False))


def first(numbers, a: F, b: F, nu: F, choice='two') -> Onset | None:
    """First joint match among the selected orders. An attained tie wins."""
    values = (limits(n, a, b, nu, choice).joint for n in set(numbers))
    return min((t for t in values if t), key=lambda t: (t.radius, not t.attained), default=None)
