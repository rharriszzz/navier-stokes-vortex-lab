"""R409. Round each final signed movement about a fixed zero, ties to even.

All distances are in micrometres. After marking the two coordinates as
in R407, each movement is a fixed projection rate times the image
increment. Only a half-integer crossing can change a displayed number.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import pairwise
from typing import NamedTuple

from .ring_clearance import Band, Comparison, rate
from .ring_components import Axis, Grid, Steps
from .ring_rounding import HALF, ZERO, Length

ONE = Length(1)
DIGITS = (1, 2)
Rates = tuple[Length, Length, Length, Length]
Codes = tuple[int, int, int, int]


def unit(digits: int) -> Length:
    if type(digits) is not int or digits not in DIGITS:
        raise ValueError('expected one or two decimal places')
    return ONE/10**digits


def rational(v: Fraction) -> Length:
    return Length(v.numerator, 0, v.denominator)


def multiply(a: Length, b: Length) -> Length:
    return Length(a.x*b.x + 3*a.z*b.z, a.x*b.z + a.z*b.x, a.den*b.den)


def divide(a: Length, b: Length) -> Length:
    if b == ZERO:
        raise ZeroDivisionError('zero rate')
    norm = b.x**2 - 3*b.z**2
    n = b.den if norm > 0 else -b.den
    return Length(n*(a.x*b.x - 3*a.z*b.z), n*(a.z*b.x - a.x*b.z), a.den*abs(norm))


def nearest_even(value: Length) -> int:
    """Integer nearest to a signed value. At an exact half prefer even."""
    n = value.floor()
    mid = Length(2*n+1, 0, 2)
    return n if value < mid or (value == mid and n % 2 == 0) else n+1


def display(value: Length, digits: int) -> int:
    """Signed integer code for the displayed movement."""
    return nearest_even(divide(value, unit(digits)))


def format_code(code: int, digits: int) -> str:
    unit(digits)
    whole, decimal = divmod(abs(code), 10**digits)
    return ('−' if code < 0 else '') + f'{whole}.{decimal:0{digits}d}'


def projections(steps: Steps) -> tuple[Length, Length]:
    x, z, u, v = steps
    return Length(x, z, 2), Length(u, v, 2)


def slopes(pair: Comparison, grid: Grid) -> Rates:
    return (*projections(grid.movement(pair.i, pair.j)),
            *projections(grid.movement(pair.k, pair.l)))


def phase_range(axis: Axis, d: Length) -> tuple[Length, Length]:
    """Phase arc for the saved zero, open below and closed above, modulo d."""
    v = (d*axis.negative-ONE, ZERO, ONE-d*axis.positive)
    lo, hi = max(v)-d/2, min(v)+d/2
    if lo >= hi:
        raise ValueError('impossible phase')
    return lo, hi


def sample_phase(axis: Axis, d: Length) -> Length:
    lo, hi = phase_range(axis, d)
    middle = (lo+hi)/2
    return middle if middle >= ZERO else middle+d


def axes(d: Length, phase: Length | None = None) -> tuple[Axis, ...]:
    """At a given increment, use a supplied phase or all possible gaps."""
    if not ZERO < d <= ONE:
        raise ValueError('expected 0 < image increment ≤ 1 µm')
    if phase is not None:
        if not ZERO <= phase < d:
            raise ValueError('expected 0 ≤ phase < increment')
        a, b, c = ((s-phase+d/2).steps(d) for s in (-ONE, ZERO, ONE))
        return (Axis(b-a, c-b),)
    n = ONE.steps(d)
    result = []
    for a, b in ((n, n), (n, n+1), (n+1, n), (n+1, n+1)):
        axis = Axis(a, b)
        if max(abs_length(d*a-ONE), abs_length(d*b-ONE), abs_length(d*(a+b)-ONE*2)) < d:
            result.append(axis)
    return tuple(result)


def abs_length(v: Length) -> Length:
    return -v if v < ZERO else v


@dataclass(frozen=True, order=True)
class Span:
    lo: Length
    hi: Length
    left: bool
    right: bool

    def __post_init__(self):
        if self.lo > self.hi or (self.lo == self.hi and not (self.left and self.right)):
            raise ValueError('empty span')

    def contains(self, d: Length) -> bool:
        return ((self.lo < d or self.lo == d and self.left) and
                (d < self.hi or d == self.hi and self.right))

    @property
    def sample(self) -> Length:
        return (self.lo+self.hi)/2


def union(intervals) -> list[Span]:
    """Union of intervals, retaining any missing point between open ends."""
    merged = []
    for s in sorted(intervals, key=lambda s: (s.lo, not s.left, s.hi)):
        if not merged or s.lo > merged[-1].hi or (
                s.lo == merged[-1].hi and not (s.left or merged[-1].right)):
            merged.append(s)
            continue
        prev = merged.pop()
        end = max(prev.hi, s.hi)
        right = (prev.hi == end and prev.right) or (s.hi == end and s.right)
        merged.append(Span(prev.lo, end, prev.left, right))
    return merged


def candidate(pair: Comparison, band: Band, digits: int) -> Span | None:
    """Intersect the open pattern span with G ≤ q and the image range.

    The caller first eliminates δ ≤ 1/24 for every order using R408.
    Exact equality with q can matter when the common code is even.
    """
    gap = rate(pair.difference(band.grid))
    if gap <= ZERO:
        raise ValueError('lost R407 separation')
    lo = max(ONE/24, rational(band.lo))
    stop = rational(band.hi)
    hi = min(stop, divide(unit(digits), gap), ONE)
    return Span(lo, hi, False, hi < stop) if lo < hi else None


def breakpoints(v: Length, span: Span, digits: int):
    """Strict interior crossings at (n + ½)q/|v|, in increasing order."""
    q = unit(digits)
    s = abs_length(v)
    if s == ZERO:
        return
    n = multiply(span.lo, s).steps(q)
    while True:
        d = divide(q*(2*n+1)/2, s)
        if d >= span.hi:
            return
        if d > span.lo:
            yield d
        n += 1


class Reading(NamedTuple):
    values: Codes
    ties: tuple[int, ...]

    @property
    def matched(self) -> bool:
        return self.values[:2] == self.values[2:]


def reported(speeds: Rates, d: Length, digits: int) -> Reading:
    codes, ties = [], []
    for i, v in enumerate(speeds):
        count = divide(multiply(v, d), unit(digits))
        code = nearest_even(count)
        if abs_length(count-Length(code)) == HALF:
            ties.append(i)
        codes.append(code)
    return Reading(tuple(codes), tuple(ties))


def pieces(speeds: Rates, span: Span, digits: int):
    """Examine each open interval and each included point separately."""
    cuts = {span.lo, span.hi}
    for v in speeds:
        cuts.update(breakpoints(v, span, digits))
    if span.left:
        yield Span(span.lo, span.lo, True, True), reported(speeds, span.lo, digits)
    for lo, hi in pairwise(sorted(cuts)):
        yield Span(lo, hi, False, False), reported(speeds, (lo+hi)/2, digits)
        if span.contains(hi):
            yield Span(hi, hi, True, True), reported(speeds, hi, digits)
