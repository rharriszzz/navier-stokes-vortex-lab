"""R400. Exact changes of facing minus far position projected along flight."""
from dataclasses import dataclass
from functools import total_ordering
from math import isqrt

from .ring_radius import require


@total_ordering
@dataclass(frozen=True)
class Projection:
    """The scalar (x + z√3)/2 µm, stored by its unique integer coefficients."""

    x: int
    z: int

    def __post_init__(self):
        require(type(self.x) is int and type(self.z) is int, 'integer micrometres required')

    def __neg__(self):
        return Projection(-self.x, -self.z)

    def __sub__(self, other):
        return Projection(self.x - other.x, self.z - other.z)

    def __abs__(self):
        return -self if self.sign < 0 else self

    def __lt__(self, other):
        if not isinstance(other, Projection):
            return NotImplemented
        return (self - other).sign < 0

    @property
    def sign(self) -> int:
        # With opposite signs only the larger magnitude matters. Squaring
        # is exact, and the two nonzero terms cannot have equal magnitude.
        x, z = self.x, self.z
        dominant = x if x*x > 3*z*z else z
        return (dominant > 0) - (dominant < 0)

    @property
    def um(self) -> str:
        """Round for display only. Integer inputs rule out half-unit ties."""
        scale = 10**9
        root = isqrt(3 * (self.z * scale)**2)
        # For a negative irrational contribution, floor(−u) = −floor(u)−1.
        floor_twice = self.x * scale + (root if self.z >= 0 else -root-1)
        rounded = (floor_twice + 1) // 2
        units, digits = divmod(abs(rounded), scale)
        return f'{"-" if rounded < 0 else ""}{units}.{digits:09d}'


ZERO = Projection(0, 0)


def position_key(problem: str, value: Projection) -> Projection:
    """Fold reader order only when no original has been designated."""
    require(problem in ('pairs', 'original'), 'unknown ordering')
    return abs(value) if problem == 'pairs' else value


def distance(problem: str, a: Projection, b: Projection, orientation: str) -> Projection:
    """Use the circulation orientation on the position measurement too."""
    require(orientation == 'same' or (orientation == 'both' and problem == 'pairs'),
            'invalid relative order')
    require(problem in ('pairs', 'original'), 'unknown ordering')
    return abs(a - (b if orientation == 'same' else -b))


def nearest(problem: str, a: Projection, b: Projection) -> tuple[str, Projection]:
    """Get the smallest position-only gap, resolving an order tie without duplication."""
    orientation = 'both' if problem == 'pairs' and a.sign * b.sign < 0 else 'same'
    gap = distance(problem, a, b, orientation)
    require(gap == abs(position_key(problem, a) - position_key(problem, b)), 'order mismatch')
    return orientation, gap


@dataclass(frozen=True)
class Link:
    """Position and circulation constraints on one opposite-group comparison."""

    alert: int
    accurate: int
    position_order: str
    position_gap: Projection
    orientation: str | None
    gap: Projection | None

    @property
    def position(self):
        return self.position_gap == ZERO

    @property
    def combined(self):
        return self.gap == ZERO


def compare(problem, alert, accurate, a, b, orientation=None) -> Link:
    """A position tie alone may use a different order from the circulation link."""
    order, best = nearest(problem, a, b)
    gap = None if orientation is None else distance(problem, a, b, orientation)
    require(gap is None or best <= gap, 'joint order gave a smaller gap')
    return Link(alert, accurate, order, best, orientation, gap)
