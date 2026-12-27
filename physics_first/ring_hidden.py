"""R413. Compare two explanations for an isolated observation with unreported offsets.

Each explanation uses a single grid for every coordinate, including
the two sides, both drawings and the same-image reference.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

from .ring_anchors import PROBLEMS, REFERENCES, cell, interpret, reference
from .ring_arrows import signs
from .ring_clearance import Comparison
from .ring_components import Axis, Grid, choices, projected
from .ring_vertical import region_index

READOUTS = ('answer', 'maximum', 'vertical', 'full', 'projected')
PATTERNS = {'A': Axis(1, 1), 'B': Axis(1, 2), 'C': Axis(2, 1)}
GRIDS = {x+z: Grid(PATTERNS[x], PATTERNS[z]) for x, z in product(PATTERNS, repeat=2)}
EXAMPLE = F(4, 5)


def grids(d: F, x=None, z=None):
    """All patterns consistent with the specified axes, including at ties."""
    region_index(d)
    return tuple(Grid(*g) for g in product(choices(d, x), choices(d, z)))


def name(grid: Grid, d: F) -> str:
    x, z = cell(d, grid.x), cell(d, grid.z)
    return x if x in ('fine', 'unit') else x+z


def grid_pairs(d: F, xa=None, za=None, xb=None, zb=None, shared=False):
    """A shared control additionally imposes equality of the actual phases."""
    if shared:
        if any(a is not None and b is not None and a != b for a, b in ((xa, xb), (za, zb))):
            raise ValueError('a shared grid cannot have two different offsets on one axis')
        known = grids(d, xa if xa is not None else xb, za if za is not None else zb)
        return tuple((g, g) for g in known)
    return tuple(product(grids(d, xa, za), grids(d, xb, zb)))


@lru_cache(maxsize=8192)
def agreements(p: Comparison, a: Grid, b: Grid, d: F, problem: str, ref: str) -> tuple[str, ...]:
    """Return all agreeing observations, including the reference and directions."""
    if problem not in PROBLEMS or ref not in REFERENCES:
        raise ValueError('unknown problem or reference')
    if problem == 'original' and (p.i != 0 or p.k != 0):
        raise ValueError('original comparison must start at zero')
    name(a, d)
    name(b, d)
    value = reference(a.z, ref)
    if value != reference(b.z, ref):
        return ()
    v, w = a.movement(p.i, p.j), b.movement(p.k, p.l)
    if signs(v) != signs(w):
        return ()
    n, m = (max(abs(t[1]), abs(t[3])) for t in (v, w))
    first, second = (interpret(d, k, problem, ref, value).answer() for k in (n, m))
    checks = (first == second, n == m, v[1::2] == w[1::2], v == w, projected(v, d) == projected(w, d))
    return tuple(s for s, ok in zip(READOUTS, checks, strict=True) if ok)
