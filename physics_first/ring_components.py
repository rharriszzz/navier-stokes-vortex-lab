"""R407. Save x and z on separate scales of the same pitch, then project.

Displacements are in µm. The three true values on each axis are −1, 0, 1.
An axis is specified by its two integer gaps in units of the increment.
The horizontal and vertical phases are shared by all drawings on a map.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from itertools import product

from .ring_rounding import Length

MINIMUM_SEARCH = F(1, 6)    # strictly below every R405 necessary bound
WIDE = F(3, 4)
SINGLE_MARK = F(3)
Steps = tuple[int, int, int, int]  # facing x,z then far x,z


def _exact(value: F) -> F:
    if type(value) not in (int, F):
        raise ValueError('expected an integer or a fraction in µm')
    return F(value)


@dataclass(frozen=True)
class Span:
    """Open interval of positive increments. None denotes no upper bound."""

    lo: F
    hi: F | None

    def contains(self, delta: F) -> bool:
        return self.lo < delta and (self.hi is None or delta < self.hi)

    def sample(self) -> F:
        return (self.lo + self.hi) / 2 if self.hi is not None else self.lo + 1

    def intersect(self, other: 'Span') -> 'Span | None':
        lo = max(self.lo, other.lo)
        hi = min((v for v in (self.hi, other.hi) if v is not None), default=None)
        return Span(lo, hi) if hi is None or lo < hi else None


def marks(delta: F, phase: F) -> tuple[int, int, int]:
    """Raw indices at −1, 0, 1. An exact half goes to the higher mark."""
    delta, phase = _exact(delta), _exact(phase)
    if not 0 <= phase < delta:
        raise ValueError('expected 0 ≤ phase < increment')
    return tuple((v - phase + delta/2) // delta for v in (-1, 0, 1))


@dataclass(frozen=True, order=True)
class Axis:
    """Numbers of steps from −1 to 0 and from 0 to 1, respectively."""

    negative: int
    positive: int

    def __post_init__(self):
        if any(type(n) is not int or n < 0 for n in (self.negative, self.positive)):
            raise ValueError('expected nonnegative integer gaps')

    @classmethod
    def at(cls, delta: F, phase: F) -> 'Axis':
        left, center, right = marks(delta, phase)
        return cls(center-left, right-center)

    @property
    def span(self) -> Span | None:
        """The residuals must differ by strictly less than one increment.

        For each of the three pairs, |distance − steps δ| < δ.
        Intersect their lower bounds and all applicable upper bounds.
        """
        a, b = self.negative, self.positive
        pairs = ((1, a), (1, b), (2, a+b))
        lo = max(F(d, n+1) for d, n in pairs)
        hi = min((F(d, n-1) for d, n in pairs if n > 1), default=None)
        return Span(lo, hi) if hi is None or lo < hi else None

    def arc(self, delta: F) -> tuple[F, F]:
        """The entire interval (lower, upper] for the saved zero, modulo δ."""
        delta = _exact(delta)
        residuals = (self.negative*delta-1, F(0), 1-self.positive*delta)
        lower, upper = max(residuals)-delta/2, min(residuals)+delta/2
        if lower >= upper:
            raise ValueError('these gaps cannot occur at this increment')
        return lower, upper

    def sample(self, delta: F) -> F:
        lower, upper = self.arc(delta)
        return ((lower+upper)/2) % delta


@dataclass(frozen=True)
class Grid:
    """Coordinates of all five positions relative to the saved original."""

    x: Axis
    z: Axis

    @property
    def span(self) -> Span | None:
        x, z = self.x.span, self.z.span
        return x.intersect(z) if x and z else None

    @property
    def positions(self) -> tuple[tuple[int, int], ...]:
        return ((0, 0), (-self.x.negative, 0), (self.x.positive, 0),
                (0, -self.z.negative), (0, self.z.positive))

    def movement(self, first: int, second: int) -> Steps:
        if not all(type(t) is int and 0 <= t < 25 for t in (first, second)):
            raise ValueError('unknown tracing')
        a, b = divmod(first, 5)
        c, d = divmod(second, 5)
        p = self.positions
        return (p[c][0]-p[a][0], p[c][1]-p[a][1],
                p[d][0]-p[b][0], p[d][1]-p[b][1])


def projected(steps: Steps, delta: F) -> tuple[Length, Length]:
    """Actual signed movements after projection. No output rounding."""
    delta = _exact(delta)
    if delta <= 0:
        raise ValueError('expected a positive increment')
    x, z, u, v = steps
    n, d = delta.numerator, 2*delta.denominator
    return Length(x*n, z*n, d), Length(u*n, v*n, d)


def allowance(delta: F) -> Length:
    """R405 h for a projected coordinate error bounded by (1 + √3)δ/4."""
    return projected((1, 1, 0, 0), delta)[0]


@cache
def axes() -> tuple[Axis, ...]:
    """For δ ≥ 1/6 no gap exceeds six steps. Keep the actual open spans."""
    result = []
    for a, b in product(range(7), repeat=2):
        axis = Axis(a, b)
        span = axis.span
        if span and (span.hi is None or span.hi > MINIMUM_SEARCH):
            result.append(axis)
    return tuple(sorted(result, key=lambda axis: (axis.span.lo, axis)))


@cache
def grids() -> tuple[Grid, ...]:
    """All joint patterns meeting the search range, including every tail."""
    possible = (Grid(x, z) for x, z in product(axes(), repeat=2))
    result = [g for g in possible if g.span is not None]
    return tuple(sorted(result, key=lambda g: (g.span.lo, g.x, g.z)))


def choices(delta: F, phase: F | None = None) -> list[Axis]:
    """At any increment choose an axis by its phase, or list every possibility.

    The floor indices a distance 1/δ apart differ by floor(1/δ) or
    ceil(1/δ). This also handles increments below the archive search.
    """
    delta = _exact(delta)
    if delta <= 0:
        raise ValueError('expected a positive increment')
    if phase is not None:
        return [Axis.at(delta, phase)]
    j = 1 // delta
    result = []
    for a, b in product((j, j+1), repeat=2):
        axis = Axis(a, b)
        span = axis.span
        if span and span.contains(delta):
            result.append(axis)
    return sorted(result, key=lambda axis: axis.arc(delta)[0])
