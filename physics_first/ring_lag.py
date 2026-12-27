"""R419. The two local vertical zeros may meet the same fixed grid at different phases."""
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import product
from typing import NamedTuple

from .ring_alignment import HORIZONTAL, validate
from .ring_arrows import signs
from .ring_baseline import check_amount, fields, parts, placements, shifts
from .ring_components import Grid
from .ring_hidden import PATTERNS
from .ring_origin import FINE, MODES

STARTS = ('none', 'difference', 'both')
REFERENCES = ('none', 'facing', 'far', 'both')
SELECTIONS = tuple(product(STARTS, REFERENCES))
AXES = tuple(a+b for a, b in product(PATTERNS, repeat=2))


class Drawing(NamedTuple):
    steps: tuple[int, ...]
    start: tuple[int, int]
    end: tuple[int, int]


class Phases(NamedTuple):
    facing: F
    far: F
    lag: F


@cache
def record(i, j, x, z):
    """One horizontal phase and two local vertical phases, with exact local center marks."""
    def position(q):
        return tuple(v for t, a in zip(divmod(q, 5), z, strict=True)
                     for v in Grid(PATTERNS[x], PATTERNS[a]).positions[t])
    p, q = position(i), position(j)
    return Drawing(tuple(b-a for a, b in zip(p, q, strict=True)), p[1::2], q[1::2])


@cache
def directions(pair):
    i, j, k, l = pair
    return signs(record(i, j, 'A', 'AA').steps) == signs(record(k, l, 'A', 'AA').steps)


@cache
def horizontal_pairs(pair):
    i, j, k, l = pair
    return tuple(a+b for a, b in product(PATTERNS, repeat=2)
                 if record(i, j, a, 'AA').steps[::2] == record(k, l, b, 'AA').steps[::2])


def reference(z, keep):
    f, b = tuple(int(c == 'A') for c in z)
    return {'none': (), 'facing': (f,), 'far': (b,), 'both': (f, b)}[keep]


@cache
def patterns(pair, kept='none', ref='none'):
    """Cells in order facing a, far a, facing b, far b."""
    if (kept, ref) not in SELECTIONS:
        raise ValueError('unknown observation')
    i, j, k, l = pair

    def signature(a, b, z):
        r = record(a, b, 'A', z)
        return r.steps[1::2], fields(r.start, kept), reference(z, ref)

    return tuple(a+b for a, b in product(AXES, repeat=2)
                 if signature(i, j, a) == signature(k, l, b))


@lru_cache(maxsize=1024)
def local(d, lag):
    """Translate the far cell by minus the signed lag and intersect with the facing cell.

    Only the phases are needed from the R416 half-open interval construction.
    Neither side's zero mark is translated in its own local coordinate system.
    """
    return {p.cell+p.target: Phases(p.phase, (p.phase+lag) % d, lag)
            for p in placements(d, lag)}


@lru_cache(maxsize=512)
def supports(d, mode, amount):
    """All possible cell quadruples, with a representative phase choice for each."""
    check_amount(d, mode, amount)
    if not FINE < d < 1:
        return {}
    blocks = [local(d, s) for s in shifts(d, mode, amount)]
    if mode == 'separate':
        blocks = [{k: p for block in blocks for k, p in block.items()}]
    return {a+b: (p, q) for block in blocks
            for (a, p), (b, q) in product(block.items(), repeat=2)}


def possible(pair, d, mode, amount, kept='none', ref='none', horizontal='hidden'):
    """Return the first compatible reading or None. Known x can use phase zero."""
    if horizontal not in HORIZONTAL or (kept, ref) not in SELECTIONS:
        raise ValueError('unknown measurement selection')
    options = supports(d, mode, amount)
    if not options or not directions(pair):
        return None
    xs = horizontal_pairs(pair)
    if not xs or (horizontal == 'known' and 'AA' not in xs):
        return None
    for z in patterns(pair, kept, ref):
        if z in options:
            return xs[0], z, *options[z]
    return None


def onset(pair, d, mode, kept='none', ref='none', horizontal='hidden'):
    """Infimum of the circular allowance on lag and whether it is attained."""
    validate(d)
    if mode not in MODES[1:]:
        raise ValueError('expected a common or separate lag bound')
    for a, b, q in parts(d, mode):
        if possible(pair, d, mode, q, kept, ref, horizontal):
            return a, a == b
    return None
