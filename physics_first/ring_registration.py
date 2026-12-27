"""R404. Shift both saved positions together after coordinate reuse.

As in R402, Projection(x, z) means (x + z√3)/2 µm and h12 = 12h.
Keep shifts and recorded movements at scale 96 (denominator 192).
The extra factor of four relative to the coordinates accounts for
four tracing endpoints in a comparison. No optimizer uses decimals.
"""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from math import gcd, isqrt

from .ring_contact import Record, scaled
from .ring_movements import Assignment, section
from .ring_radius import require
from .ring_reuse import COORDINATES, contact as spacing
from .ring_separation import Projection, ZERO


def length96(name: str, value: Projection | None) -> dict:
    """Reduce the exact length and round it separately for display."""
    values = (None,)*4
    if value is not None:
        g = gcd(value.x, value.z, 192)
        n = 10**9
        root = isqrt(3*(n*value.z)**2)
        floor = n*value.x + (root if value.z >= 0 else -root-1)
        # 192 divides 3*10**9. A rational half tie is impossible.
        rounded = (floor+96)//192
        whole, frac = divmod(abs(rounded), n)
        values = (value.x//g, value.z//g, 192//g,
                  f'{"-" if rounded < 0 else ""}{whole}.{frac:09d}')
    return dict(zip((name+s for s in ('_x', '_z', '_den', '_um')), values, strict=True))


def divide(value: Projection, weight: int) -> Projection:
    """Exact division on the lattice of this study, including a zero row."""
    if not weight and value == ZERO:
        return ZERO
    require(weight > 0 and not value.x % weight and not value.z % weight,
            'length outside the registration lattice')
    return Projection(value.x//weight, value.z//weight)


def coordinates(problem: str, h12: Projection, signs: dict[str, int]) -> Assignment:
    require(set(signs) <= set(COORDINATES) and set(signs.values()) <= {-1, 1},
            'unknown endpoint sign')
    point = Assignment(tuple(scaled(h12, signs.get(k, 0)) for k in COORDINATES))
    point.check(problem, h12)
    return point


@dataclass(frozen=True)
class Recording:
    point: Assignment
    shifts96: tuple[Projection, ...]

    def check(self, problem: str, h12: Projection, g96: Projection):
        self.point.check(problem, h12)
        require(self.point.divisor == 1 and len(self.shifts96) == 25 and
                max(map(abs, self.shifts96)) <= g96, 'invalid reference shifts')

    def read96(self, record: Record) -> tuple[Projection, Projection]:
        """Move the reference once per tracing. The spacing change is invariant."""
        f, b = self.point.read(record)
        delta = self.shifts96[record.second] - self.shifts96[record.first]
        left, right = scaled(f, 4) - (-delta), scaled(b, 4) - (-delta)
        require(left-right == scaled(f-b, 4), 'reference changed spacing')
        return left, right


@dataclass(frozen=True)
class Contact:
    orientation: str
    h12: Projection
    signs: tuple[tuple[str, int], ...]
    row: tuple[tuple[int, int], ...]  # (tracing, coefficient), after cancellation
    residual96: Projection           # signed, before reference shifts

    @property
    def weight(self):
        return sum(abs(c) for t, c in self.row)

    @property
    def g96(self):
        return divide(abs(self.residual96), self.weight)

    def common96(self, a: Record, b: Record, recording: Recording):
        left, right = recording.read96(a), recording.read96(b)
        require(left == (right if self.orientation == 'same' else tuple(-v for v in right)),
                'unequal movements')
        return left

    def shifts(self) -> tuple[Projection, ...]:
        shifts = [ZERO]*25
        for t, k in self.row:
            shifts[t] = scaled(self.g96, -self.residual96.sign * (1 if k > 0 else -1))
        return tuple(shifts)

    def witness(self, problem: str) -> Recording:
        result = Recording(coordinates(problem, self.h12, dict(self.signs)), self.shifts())
        result.check(problem, self.h12, self.g96)
        return result


@lru_cache(maxsize=8192)
def contact(problem: str, a: Record, b: Record, orientation: str) -> Contact:
    """Least g for this order, with h fixed at its first spacing equality."""
    old = spacing(problem, a, b, orientation)
    s = 1 if orientation == 'same' else -1
    if problem == 'original':
        require(a.second and b.second, 'compare moved traces against the original')
    signs = dict(old.signs)
    if old.h12 != ZERO:
        # At first spacing contact every nonzero spacing term is saturated.
        # Check that each term active in either movement is indeed fixed,
        # including the two appearances of the shared center.
        for side in (0, 1):
            row = section(a, b, side, s).row
            require(all(not k or name in signs for name, k in zip(COORDINATES, row, strict=True)),
                    'free coordinate affects the common residual')
    point = coordinates(problem, old.h12, signs)
    f, v = (scaled(x-scaled(y, s), 4) for x, y in zip(point.read(a), point.read(b), strict=True))
    require(f == v, 'different movement residuals at first spacing contact')
    c = Counter()
    for t, k in ((a.first,-1), (a.second,1), (b.first,s), (b.second,-s)):
        c[t] += k
    result = Contact(orientation, old.h12, old.signs,
                     tuple(sorted((t,k) for t,k in c.items() if k)), f)
    require(sum(c.values()) == 0 and result.weight in (0, 2, 4), 'invalid shift weight')
    result.common96(a, b, result.witness(problem))
    return result
