"""Strict R440 comparisons. All lengths in mm, slopes in inverse seconds."""
from dataclasses import dataclass
from fractions import Fraction as F

A = F(44, 45)
SLOPES = F(1, 1000), F(9, 1000)
LEVELS = tuple(F(i, 100) for i in (0, 4, 8, 12, 16, 20, 21))
SATURATED = LEVELS[-1]     # > 1/sqrt(24)
BUDGET = F(201, 10**7)     # Per side, before multiplying by A.
TESTS = ('minus', 'plus')


@dataclass(frozen=True)
class Scale:
    s: F
    minimum: F
    maximum: F

    @property
    def delta(self):
        return max(self.maximum-self.s, self.s-self.minimum)

    def charge(self, h, slope, guarded=True):
        """Magnitude in percentage points. Include both sides and product errors."""
        cost = self.delta*h+self.maximum*2*BUDGET
        return slope*A*(self.s*h+(4*cost if guarded else 0))

    def target(self, room, slope, guarded=True):
        """Raw integral corresponding to strict contact."""
        total = room/(slope*A)
        if guarded:
            return (total-4*self.maximum*2*BUDGET)/(self.s+4*self.delta)
        return total/self.s


@dataclass(frozen=True)
class Sample:
    t: F
    low: F
    high: F
    active_low: F
    active_high: F

    def tangent(self, x):
        return self.high+(x-self.t)*(self.active_high if x >= self.t else self.active_low)


def envelope(nodes, x):
    """Concave H. Chords below, upper tangents on the appropriate side above."""
    if x < 0 or nodes[0].t != 0 or nodes[-1].t != SATURATED:
        raise ValueError('outside view domain')
    x = min(x, SATURATED)
    left = max((p for p in nodes if p.t <= x), key=lambda p: p.t)
    right = min((p for p in nodes if p.t >= x), key=lambda p: p.t)
    lo = left.low
    if left.t != right.t:
        lo += (x-left.t)*(right.low-left.low)/(right.t-left.t)
    hi = min(p.tangent(x) for p in nodes)
    if not 0 < lo <= hi:
        raise ValueError('inconsistent envelope')
    return lo, hi


def decision(low, high, room):
    """Only the sufficient test is being classified, never attainability."""
    if not 0 <= low <= high or room <= 0:
        raise ValueError('invalid comparison')
    return 'protected' if high < room else 'insufficient' if low >= room else 'bracket'
