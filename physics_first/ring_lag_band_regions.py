"""R429. Compact rule on the seven geometries of the ten 9 mm maps.

A common exact value survives every band. With a positive band,
each remaining reading-only match can use two unresolved offsets
unless the half-width is at most twice its excluded first radius.
See docs/physics-first/r429/REPLAY.md for the mark-based proof.
"""
from fractions import Fraction as F
from functools import lru_cache
from typing import NamedTuple

from . import ring_lag_joint_regions as previous
from .ring_lag_band import H, Onset, validate
from .ring_lag_plan import ZERO


class Limits(NamedTuple):
    reading: Onset | None
    joint: Onset | None
    band: Onset | None

    def decisions(self, eta: F) -> tuple[bool, ...]:
        """Exact, reading, sign, sign with reading, category, category with reading, hidden."""
        r, j, t = self
        return (bool(r and r.admits(0)), bool(r and r.admits(eta)),
                j is not None, bool(j and j.admits(eta)),
                t is not None, bool(t and t.admits(eta)), r is not None)


@lru_cache(maxsize=16384, typed=True)
def limits(n: int, a: F, b: F, nu: F, tau: F, choice='two') -> Limits:
    """Infima and attainment before learning either observation, in µm."""
    validate(a, b, nu, tau, choice=choice)
    reading, joint = previous.limits(n, a, b, nu, choice)
    if not tau:
        return Limits(reading, joint, joint)
    if reading and not reading.attained and tau <= 2*reading.radius:
        # Only 22 and 1893 with no counts can have a positive reading gap.
        return Limits(reading, joint, None)
    return Limits(reading, joint, reading)


def first(numbers, a: F, b: F, nu: F, tau: F, choice='two') -> Onset | None:
    """The earliest match among the selected orders. An attained tie wins."""
    values = (limits(n, a, b, nu, tau, choice).band for n in set(numbers))
    return min((t for t in values if t), key=lambda t: (t.radius, not t.attained), default=None)


def band_cuts(a: F, b: F, nu: F) -> tuple[F, ...]:
    """Partition τ. Keep zero separate and include each positive cut on its left."""
    validate(a, b, nu, 0)
    cuts = {ZERO, H}
    for n in (22, 1893):
        t = previous.limits(n, a, b, nu, 'none').reading
        if t:
            cuts.add(2*t.radius)
    return tuple(sorted(cuts))
