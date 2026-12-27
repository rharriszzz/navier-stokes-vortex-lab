"""R405. Exact first match with two recording allowances, in micrometres.

As in R404, use Projection at scale 96 throughout this module. Thus
(x,z) represents (x + z√3)/192 µm. All stored vertices and assignments
are exact. Division outside that lattice raises instead of rounding.
"""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

from .ring_contact import Record, scaled
from .ring_movements import Assignment, Section, section
from .ring_radius import require
from .ring_registration import divide
from .ring_separation import Projection, ZERO


HALF = Projection(-8, 12)  # half the R404 Narrow shift, (3√3 − 2)/48 µm


def add(a: Projection, b: Projection) -> Projection:
    return a - (-b)


@dataclass(frozen=True)
class Bounds:
    """h ≥ spacing, h + 2g ≥ two, h + 4g ≥ four. An unused bound is zero."""

    spacing: Projection
    two: Projection
    four: Projection

    def __post_init__(self):
        require(min(self.spacing, self.two, self.four) >= ZERO, 'negative limit')

    def at_shift(self, g: Projection) -> Projection:
        require(g >= ZERO, 'negative shift allowance')
        return max(self.spacing, self.two-scaled(g, 2), self.four-scaled(g, 4))

    def at_spacing(self, h: Projection) -> Projection | None:
        require(h >= ZERO, 'negative coordinate allowance')
        if h < self.spacing:
            return None
        return max(ZERO, divide(self.two-h, 2), divide(self.four-h, 4))


@dataclass(frozen=True)
class Witness:
    point: Assignment
    shifts96: tuple[Projection, ...]

    def check(self, problem: str, h: Projection, g: Projection):
        e = self.point.errors
        require(problem == 'pairs' or (problem == 'original' and e[0] == e[5]),
                'changed original spacing')
        require(self.point.divisor == 4 and scaled(max(map(abs, e)), 2) <= h,
                'invalid coordinate error')
        require(len(self.shifts96) == 25 and max(map(abs, self.shifts96)) <= g,
                'invalid shift')

    def read(self, r: Record) -> tuple[Projection, Projection]:
        f, b = self.point.read(r)
        delta = self.shifts96[r.second] - self.shifts96[r.first]
        return add(f, delta), add(b, delta)


def nearest(intervals: list[tuple[Projection, Projection]]) -> Projection:
    """Closest point to zero in an intersection of (center, radius) intervals."""
    lo = max(c-r for c, r in intervals)
    hi = min(add(c, r) for c, r in intervals)
    require(lo <= hi, 'empty intersection')
    return min(hi, max(lo, ZERO))


@dataclass(frozen=True)
class Order:
    problem: str
    a: Record
    b: Record
    sign: int
    facing: Section
    far: Section
    row: tuple[tuple[int, int], ...]
    shared: int  # coefficient of the center on facing when also used on far
    bounds: Bounds

    @property
    def weight(self):
        return sum(abs(c) for t, c in self.row)

    def read(self, point: Witness) -> tuple[Projection, Projection]:
        a, b = point.read(self.a), point.read(self.b)
        require(a == tuple(scaled(v, self.sign) for v in b), 'unequal movements')
        return a

    def witness(self, h: Projection, g: Projection) -> Witness:
        """Choose the smallest sufficient shift, then solve for the saved errors."""
        require(h >= self.bounds.at_shift(g), 'below a separating bound')
        radius = divide(h, 2)
        f, b = scaled(self.facing.gap, 96), scaled(self.far.gap, 96)
        wf, wb = self.facing.weight, self.far.weight
        # Both differences must have the same value r before shifts.
        intervals = [(f, scaled(radius, wf)), (b, scaled(radius, wb))]
        if self.shared:
            # The shared term moves the two differences in opposite directions.
            # The sum therefore has only the two private terms.
            intervals.append((divide(add(f, b), 2), radius))
        r = nearest(intervals)
        require(abs(r) == scaled(self.bounds.at_spacing(h), self.weight), 'wrong shift bound')
        errors = [ZERO]*10
        center = ZERO
        if self.shared:
            center = nearest([(ZERO, radius), (r-f, radius), (b-r, radius)])
            errors[0] = errors[5] = scaled(center, self.shared)
        for part, delta in ((self.facing, r-f-center), (self.far, add(r-b, center))):
            value = divide(delta, part.weight-abs(self.shared))
            for i, c in enumerate(part.row):
                if c and not (self.shared and i in (0, 5)):
                    errors[i] = value if c > 0 else -value
        if self.problem == 'original' and not self.shared:
            # At most one of the two equations uses the center.
            errors[0] = errors[5] = add(errors[0], errors[5])

        shifts = [ZERO]*25
        amount = divide(-r, self.weight)
        for t, c in self.row:
            shifts[t] = amount if c > 0 else -amount
        result = Witness(Assignment(tuple(errors), 4), tuple(shifts))
        result.check(self.problem, h, g)
        self.read(result)
        return result


@lru_cache(maxsize=4096)
def order(problem: str, a: Record, b: Record, orientation: str) -> Order:
    """Collect repetitions before bounding either movement or the reference."""
    require(problem in ('pairs', 'original'), 'unknown reference')
    require(orientation == 'same' or (problem == 'pairs' and orientation == 'both'),
            'invalid order')
    if problem == 'original':
        require(a.first == b.first == 0 and a.second and b.second, 'expected two moved ends')
    s = 1 if orientation == 'same' else -1
    c = Counter()
    for t, k in ((a.first, -1), (a.second, 1), (b.first, s), (b.second, -s)):
        c[t] += k
    row = tuple(sorted((t, k) for t, k in c.items() if k))
    weight = sum(abs(k) for t, k in row)
    require(sum(c.values()) == 0 and weight in (0, 2, 4), 'unexpected reference geometry')
    left, right = (section(a, b, side, s) for side in (0, 1))
    shared = 0
    if problem == 'original' and left.row[0] and right.row[5]:
        shared = left.row[0]
        require(shared == -right.row[5] and abs(shared) == 1 and
                left.weight == right.weight == weight == 2, 'unexpected shared center')

    f, b_gap = scaled(left.gap, 96), scaled(right.gap, 96)
    # Opposite signs of any shared term reinforce in the spacing contrast.
    spacing = divide(scaled(abs(f-b_gap), 2), left.weight+right.weight)
    limits = {2: ZERO, 4: ZERO}
    for part, gap in ((left, f), (right, b_gap)):
        if part.weight:
            n, rem = divmod(2*weight, part.weight)
            require(not rem and n in limits, 'unexpected ratio of supports')
            limits[n] = max(limits[n], divide(scaled(abs(gap), 2), part.weight))
        else:
            require(gap == ZERO, 'zero support with nonzero difference')
    if shared:
        limits[4] = max(limits[4], abs(add(f, b_gap)))
    return Order(problem, a, b, s, left, right, row, shared,
                 Bounds(spacing, limits[2], limits[4]))
