"""R425. Independent feasibility from absolute index assignments and directed cycles.

In units of h the parameters are x = (1−δ)/h, z = |λ|/h, u = a/h and
v = b/h. Each row (c,m,n,l,r) means c + m*x + n*z + l*u + r*v > 0.
"""
from collections import defaultdict
from functools import cache
from itertools import product

from tests import ring_intervals_cycles as old
from tests import ring_lag_sign_cycles as bound
from tests.ring_gaps_cycles import TARGETS, sources
from tests.test_ring_alignment_archive import LABELS
from tests.test_ring_coupling_archive import CYCLES
from tests.test_ring_hidden_archive import geometry

DIRECTIONS = {'negative': -1, 'positive': 1}
COUNTS = ('none', 'lower', 'two', 'all')


@cache
def constraints(source, jumps, target, wrap, sign):
    """An edge bounds the difference of two of 0, −s, p, q. Use both directions of equality."""
    edges = {
        (0, 1): (0, 0, 0, -1, 0, False),
        (1, 0): (0, 0, 0, 0, 1, False),
        (2, 3): (2*wrap, 0, sign, 0, 0, False),
        (3, 2): (-2*wrap, 0, -sign, 0, 0, False),
    }
    cells = {'A': ((-1, 1), (1, -1)), 'B': ((-1, 0), (-1, 1)), 'C': ((1, -1), (1, 0))}
    for i, letters, offsets in ((0, source, (0, 0)), (1, target, jumps)):
        for j, (letter, k) in enumerate(zip(letters, offsets, strict=True), 2):
            (a, b), (c, d) = cells[letter]
            edges[i, j] = (c+2*k, d, 0, 0, 0, False)
            edges[j, i] = (-a-2*k, -b, 0, 0, 0, True)
    rows = set()
    for cycle in CYCLES:
        c, m, n, l, r, strict = map(sum, zip(*(edges[e] for e in cycle), strict=True))
        if not strict:
            if (c, m, n, l, r) not in ((0, 0, 0, -1, 1), (0, 0, 0, 0, 0)):
                raise ValueError('additional non-strict test')
            continue
        if l*r:
            raise ValueError('mixed endpoint test')
        low = c+min(0, m)+min(0, n)-abs(l)-abs(r)
        high = c+max(0, m)+max(0, n)+abs(l)+abs(r)
        if high <= 0:
            return None
        if low > 0 or low == 0 and m:
            continue
        rows.add((c, m, n, l, r))
    return frozenset(rows)


@cache
def local():
    """Include z = 1 on both sides as a check of the identified half steps."""
    sides = {(*side, t) for _, a, b in sources() for side in (a, b) for t in TARGETS}
    return {(side, label): tuple(rows for k in (-1, 0, 1)
                                if (rows := constraints(*side, k, sign)) is not None)
            for side in sides for label, sign in DIRECTIONS.items()}


@cache
def forms():
    return tuple(sorted({row for cases in local().values() for rows in cases for row in rows}))


def candidates():
    sides = local()
    for n, first, second in sources():
        for a, b, sign in product(TARGETS, TARGETS, DIRECTIONS):
            for left, right in product(sides[(*first, a), sign], sides[(*second, b), sign]):
                yield n, a, b, sign, left | right


@cache
def planes():
    """Keep the R424 tests too, for independent comparisons at the same bound."""
    return tuple(sorted(set(forms()) | {row[:-1] for row in bound.forms()}))


def sweep():
    """Slice in the order x, z, u, v. Retain all contacts and singleton reports."""
    rows = planes()
    if any(l not in (-1, 0) or r not in (0, 1) or l*r for _, _, _, l, r in rows):
        raise ValueError("unexpected endpoint slope")
    roots, lines, levels = old.project([(*row, True) for row in rows])
    for x in old.cuts(roots)[1:-1]:
        for z in old.cuts(c+m*x for c, m in lines):
            grid = old.cuts((c+m*x+n*z for c, m, n in levels), -1)
            fixed = 0
            left, right = [0]*len(grid), [0]*len(grid)
            for i, (c, m, n, l, r) in enumerate(rows):
                value = c+m*x+n*z
                bit = 1 << i
                if not l and not r:
                    if value > 0:
                        fixed |= bit
                else:
                    target, threshold = (left, value) if l else (right, -value)
                    for j, t in enumerate(grid):
                        if (t < threshold if l else t > threshold):
                            target[j] |= bit
            yield x, z, grid, fixed, left, right


@cache
def supports():
    states = {}
    strata = count = 0
    for x, z, grid, fixed, left, right in sweep():
        strata += 1
        count += len(grid)*(len(grid)+1)//2
        for i, u in enumerate(grid):
            part = fixed | left[i]
            for j in range(i, len(grid)):
                states.setdefault(part | right[j], (x, z, u, grid[j]))
    return states, strata, count


@cache
def plane_masks():
    states = supports()[0]
    masks = {}
    for j, row in enumerate(planes()):
        bits = bytearray((len(states)+7)//8)
        for i, key in enumerate(states):
            if key & (1 << j):
                bits[i//8] |= 1 << (i % 8)
        masks[row] = int.from_bytes(bits, 'little')
    return masks


def kept(a, b):
    yield 'none'
    if LABELS[a[0]][0] == LABELS[b[0]][0]:
        yield 'lower'
        if LABELS[a[1]][1] == LABELS[b[1]][1]:
            yield 'two'
            if a == b:
                yield 'all'


@cache
def regions():
    masks = plane_masks()
    full = (1 << len(supports()[0]))-1
    result = defaultdict(int)
    feasible = defaultdict(int)
    for n, a, b, sign, rows in candidates():
        valid = full
        for row in rows:
            valid &= masks[row]
        if valid:
            feasible[sign] += 1
            for key in kept(a, b):
                result[n, key, sign] |= valid
    return {k: result[k] for k in product(geometry(), COUNTS, DIRECTIONS)}, dict(feasible)


# Each answer uses four groups of seven bits, one bit per geometry and choice.
NUMBERS = (22, 177, 481, 1425, 1577, 1893, 2205)
OPTIONS = tuple(product(DIRECTIONS, COUNTS, NUMBERS))
WIDTH = len(COUNTS)*len(NUMBERS)
MASK = (1 << WIDTH)-1


def unpack(bits, key):
    start = COUNTS.index(key)*len(NUMBERS)
    return tuple(n for j, n in enumerate(NUMBERS, start) if bits & (1 << j))


@cache
def decisions():
    """Read the R424 cycle answers from the subset of planes shared with that study."""
    if tuple(sorted(geometry())) != NUMBERS:
        raise ValueError('movement inventory')
    prior = bound.regions()[0]
    indices = {k: i for i, k in enumerate(old.supports()[0])}
    previous = [planes().index(row[:-1]) for row in bound.forms()]
    known = regions()[0]
    result = {}
    for i, code in enumerate(supports()[0]):
        previous_code = sum(((code >> bit) & 1) << j for j, bit in enumerate(previous))
        pos = indices[previous_code]
        exact = sign = 0
        for j, (direction, key, n) in enumerate(OPTIONS):
            exact |= ((known[n, key, direction] >> i) & 1) << j
            sign |= ((prior[n, key, direction] >> pos) & 1) << j
        result[code] = exact, sign
    return result


def classify(d, a, b, z):
    """A bit per strict cycle test, using lengths in µm for an arbitrary point."""
    h = d/2
    return sum(1 << i for i, (c, m, n, l, r) in enumerate(planes())
               if c*h + m*(1-d) + n*z + l*a + r*b > 0)
