"""R410. Which directions of a redraw distinguish two signed records?

On each axis the three levels −1, 0, 1 are strictly ordered after
marking whenever the increment is positive and at most 1 µm. Only
the signs of step differences are used here. Zero has its own code.
"""
from dataclasses import dataclass
from functools import cache

from .ring_clearance import Comparison, UNIT
from .ring_components import Grid, Steps

NAMES = ('fx', 'fz', 'bx', 'bz')  # facing x and z, then back (far) x and z
ALL = (1 << len(NAMES))-1
MASKS = tuple(range(ALL+1))
READOUTS = ('directions', 'tenths', 'hundredths')


def fields(mask: int):
    if type(mask) is not int or mask not in MASKS:
        raise ValueError('unknown direction selection')
    return tuple(s for i, s in enumerate(NAMES) if mask & (1 << i))


def selection(names) -> int:
    names = tuple(names)
    if len(set(names)) != len(names) or not set(names) <= set(NAMES):
        raise ValueError('choose each of fx, fz, bx, bz at most once')
    return sum(1 << NAMES.index(s) for s in names)


def label(mask: int) -> str:
    return ' '.join(fields(mask)) or 'none'


def signs(steps: Steps) -> Steps:
    x, z, u, v = steps
    return tuple((n > 0)-(n < 0) for n in (x, z, u, v))


def matching_masks(different: int) -> tuple[int, ...]:
    fields(different)
    return tuple(m for m in MASKS if m & different == 0)


@dataclass(frozen=True)
class Arrows:
    a: Steps
    b: Steps
    different: int

    @classmethod
    def compare(cls, first: Steps, second: Steps):
        a, b = signs(first), signs(second)
        different = sum(1 << i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y)
        return cls(a, b, different)

    def agrees(self, mask: int) -> bool:
        fields(mask)
        return not self.different & mask


@cache
def arrows(pair: Comparison) -> Arrows:
    return Arrows.compare(UNIT.movement(pair.i, pair.j), UNIT.movement(pair.k, pair.l))


def same_directions(grid: Grid) -> bool:
    """Check all tracing movements on one pattern, including stationary sides."""
    for i in range(25):
        for j in range(25):
            if signs(UNIT.movement(i, j)) != signs(grid.movement(i, j)):
                return False
    return True


def one_less(mask: int):
    """All selections that omit just one retained direction."""
    for name in fields(mask):
        yield name, mask ^ selection([name])


def minimal(sufficient) -> tuple[int, ...]:
    """Retain all inclusion-minimal sets, including the empty set if it works."""
    allowed = set(sufficient)
    if not allowed <= set(MASKS):
        raise ValueError('unknown selection')
    return tuple(i for i in sorted(allowed) if not any(j != i and i & j == j for j in allowed))
