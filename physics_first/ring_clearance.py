"""R408. Smallest gap left by saving x and z through 1 µm per step.

The gap is the maximum absolute difference between the two signed
movement readings. Positions are saved at nearest marks first, then
projected exactly. A change of the increment rescales the readings
linearly while the integer mark pattern stays fixed.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from itertools import pairwise, product
from typing import NamedTuple

from .ring_components import Axis, Grid, Steps, WIDE
from .ring_rounding import Length, ZERO

CUTOFF = F(1, 24)
UNIT = Grid(Axis(1, 1), Axis(1, 1))
ONE = F(1)
PROBES = ('unit', 'three_quarters', 'infimum')
# The first two settings include the boundary whenever a pattern actually occurs.
FIXED = {'unit': ONE, 'three_quarters': WIDE}
ERROR = Length(1, 1)  # maximum change in a difference per µm of increment


class Comparison(NamedTuple):
    """Two pairs of tracing indices in the directions actually compared."""

    i: int
    j: int
    k: int
    l: int

    def difference(self, grid: Grid) -> Steps:
        a = grid.movement(self.i, self.j)
        b = grid.movement(self.k, self.l)
        return tuple(x-y for x, y in zip(a, b, strict=True))


@cache
def magnitude(x: int, z: int) -> Length:
    v = Length(x, z, 2)
    return -v if v < ZERO else v


def rate(steps: Steps) -> Length:
    """Absolute gap in projection per unit of increment."""
    x, z, u, v = steps
    return max(magnitude(x, z), magnitude(u, v))


@cache
def scaled(value: Length, factor: F) -> Length:
    return Length(value.x*factor.numerator, value.z*factor.numerator, value.den*factor.denominator)


def cut_is_safe(truth: Length) -> bool:
    """Compare the small-step lower bound with the achievable limiting upper bound."""
    return truth - scaled(ERROR, CUTOFF) > scaled(truth, F(2, 3))


@dataclass(frozen=True)
class Band:
    """Use the true open interval, intersected with [CUTOFF, 1] when searching."""

    grid: Grid
    lo: F
    hi: F

    def contains(self, delta: F) -> bool:
        return self.lo < delta < self.hi

    @property
    def example(self) -> F:
        return (max(self.lo, CUTOFF)+min(self.hi, ONE))/2


@cache
def bands() -> tuple[Band, ...]:
    """The integer gaps are positive and at most 24 in the search range."""
    axes = []
    for a, b in product(range(1, CUTOFF.denominator+1), repeat=2):
        axis = Axis(a, b)
        span = axis.span
        if span and span.lo < ONE and span.hi > CUTOFF:
            axes.append(axis)
    result = []
    for x, z in product(axes, repeat=2):
        grid = Grid(x, z)
        span = grid.span
        if span and span.lo < ONE and span.hi > CUTOFF:
            result.append(Band(grid, span.lo, span.hi))
    return tuple(sorted(result, key=lambda b: (b.lo, b.grid.x, b.grid.z)))


def slices(book: dict[int, Band]):
    """Separate every crossing point from each intervening open gap."""
    cuts = {CUTOFF, ONE, WIDE}
    for b in book.values():
        cuts.update(t for t in (b.lo, b.hi) if CUTOFF < t < ONE)
    for lo, hi in pairwise(sorted(cuts)):
        yield lo, lo
        yield lo, hi
    yield ONE, ONE


def rates(pairs: list[Comparison], grid: Grid) -> list[Length]:
    """Read 625 ordered movements once on the given two-axis grid."""
    moves = [[grid.movement(i, j) for j in range(25)] for i in range(25)]
    values = []
    for i, j, k, l in pairs:
        a, b, c, d = moves[i][j]
        w, x, y, z = moves[k][l]
        values.append(max(magnitude(a-w, b-x), magnitude(c-y, d-z)))
    return values


class Best(NamedTuple):
    gap: Length
    indices: tuple[int, ...]


def best(values) -> Best:
    """Return the smallest exact value and all contributing patterns."""
    it = iter(values)
    value, key = next(it)
    tied = [key]
    for v, k in it:
        if v < value:
            value, tied = v, [k]
        elif v == value:
            tied.append(k)
    return Best(value, tuple(tied))


def closest(book: dict[int, Band], coefficients: dict[int, Length], setting: str) -> Best:
    """The slope is positive, hence every band's lower limit is approached from above."""
    if setting == 'infimum':
        return best((scaled(coefficients[k], max(b.lo, CUTOFF)), k) for k, b in book.items())
    d = FIXED[setting]
    return best((scaled(coefficients[k], d), k) for k, b in book.items() if b.contains(d))
