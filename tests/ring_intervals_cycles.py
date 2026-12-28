"""R423 independent proof. Start from absolute mark assignments, without the constructor.

In units of h, let x = (1−δ)/h, z = ν/h, u = a/h and v = b/h. A row
(c, m, n, l, r, strict) tests c + mx + nz + lu + rv ≥ 0 or > 0.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations, pairwise, product

from tests.ring_gaps_cycles import TARGETS, sources
from tests.test_ring_alignment_archive import LABELS
from tests.test_ring_coupling_archive import CYCLES
from tests.test_ring_hidden_archive import geometry

OPTIONS = ('none', 'lower', 'two', 'all')


@cache
def inequalities(source, jumps, target, wrap):
    """Bound differences on vertices 0, −s, p, q and enumerate all simple cycles."""
    edges = {
        (0, 1): [(0, 0, 0, -1, 0, False)],    # −s ≤ −a
        (1, 0): [(0, 0, 0, 0, 1, False)],     # s ≤ b
        (2, 3): [(2*wrap, 0, 1, 0, 0, False), (2*wrap+1, 0, 0, 0, 0, True)],
        (3, 2): [(-2*wrap, 0, 1, 0, 0, False)]
    }
    cells = {'A': ((-1, 1), (1, -1)), 'B': ((-1, 0), (-1, 1)), 'C': ((1, -1), (1, 0))}
    for i, letters, offsets in ((0, source, (0, 0)), (1, target, jumps)):
        for j, (name, k) in enumerate(zip(letters, offsets, strict=True), 2):
            (a, b), (c, d) = cells[name]
            edges[i, j] = [(c+2*k, d, 0, 0, 0, False)]
            edges[j, i] = [(-a-2*k, -b, 0, 0, 0, True)]

    rows = set()
    for cycle in CYCLES:
        for terms in product(*(edges[e] for e in cycle)):
            c, m, n, l, r, strict = map(sum, zip(*terms, strict=True))
            if l and r:
                if (c, m, n, l, r, strict) != (0, 0, 0, -1, 1, 0):
                    raise ValueError('unexpected mixed endpoint condition')
                continue  # u ≤ v is enforced in the sweep
            # Discard universal rows and reject impossible cycles on the box.
            low = c+min(0, m)-abs(l)-abs(r)
            high = c+max(0, m)+n+abs(l)+abs(r)
            if high < 0 or high == 0 and (m or strict):
                return None
            if low > 0 or low == 0 and (m or not strict):
                continue
            rows.add((c, m, n, l, r, bool(strict)))
    return frozenset(rows)


@cache
def local():
    """Keep all candidate jumps, target cells and the three possible wraps."""
    sides = {(*side, t) for _, a, b in sources() for side in (a, b) for t in TARGETS}
    return {side: tuple(rows for k in (-1, 0, 1)
                        if (rows := inequalities(*side, k)) is not None) for side in sides}


@cache
def forms():
    return tuple(sorted({row for cases in local().values() for rows in cases for row in rows}))


def project(rows):
    """Sweep both endpoints over one ordered list of levels, including u = v.

    First project all changes in the order of these levels onto (x,z).
    Then project crossings of the resulting lines onto x.
    """
    roots = set()
    lines = {(0, 0), (1, 0)}
    levels = {(-1, 0, 0), (0, 0, 0), (1, 0, 0)}

    def cross(c, m, n):
        if n:
            lines.add((F(-c, n), F(-m, n)))
        elif m:
            roots.add(F(-c, m))

    for c, m, n, l, r, _ in rows:
        if l or r:
            levels.add(tuple(F(-k, l+r) for k in (c, m, n)))
        else:
            cross(c, m, n)
    for (c, m, n), (e, f, g) in combinations(levels, 2):
        cross(c-e, m-f, n-g)
    for (c, m), (e, f) in combinations(lines, 2):
        cross(c-e, m-f, 0)
    return sorted(t for t in roots if 0 < t < 1), sorted(lines), sorted(levels)


def cuts(values, start=0):
    points = sorted({F(start), F(1), *(t for t in values if start < t < 1)})
    return sorted(points+[(a+b)/2 for a, b in pairwise(points)])


def sweep():
    """Partition the box by every cycle condition, with strict contacts retained.

    Each endpoint contributes disjoint bits. Compute its part only once per
    level, then take all ordered endpoint pairs on that same list of levels.
    """
    rows = forms()
    roots, lines, levels = project(rows)
    for x in cuts(roots)[1:-1]:
        for z in cuts(c+m*x for c, m in lines):
            grid = cuts((c+m*x+n*z for c, m, n in levels), -1)
            fixed = 0
            left, right = [0]*len(grid), [0]*len(grid)
            for i, (c, m, n, l, r, strict) in enumerate(rows):
                value = c+m*x+n*z
                bit = 1 << i
                if not l and not r:
                    if value > 0 or value == 0 and not strict:
                        fixed |= bit
                else:
                    target, threshold = (left, value) if l else (right, -value)
                    for j, t in enumerate(grid):
                        if (t < threshold if l else t > threshold) or t == threshold and not strict:
                            target[j] |= bit
            yield x, z, grid, fixed, left, right


@cache
def supports():
    """One representative of every set of true cycle inequalities."""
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
def local_regions():
    states = supports()[0]
    masks = {}
    for j, row in enumerate(forms()):
        bits = bytearray((len(states)+7)//8)
        for i, key in enumerate(states):
            if key & (1 << j):
                bits[i//8] |= 1 << (i % 8)
        masks[row] = int.from_bytes(bits, 'little')

    result = {}
    for side, cases in local().items():
        union = 0
        for case in cases:
            valid = (1 << len(states))-1
            for row in case:
                valid &= masks[row]
            union |= valid
        result[side] = union
    return result


@cache
def regions():
    """Join the two explanations, then compare the selected absolute counts."""
    masks = local_regions()
    result = defaultdict(int)
    feasible = 0
    for number, first, second in sources():
        for a, b in product(TARGETS, repeat=2):
            joint = masks[(*first, a)] & masks[(*second, b)]
            if not joint:
                continue
            feasible += 1
            result[number, 'none'] |= joint
            if LABELS[a[0]][0] == LABELS[b[0]][0]:
                result[number, 'lower'] |= joint
                if LABELS[a[1]][1] == LABELS[b[1]][1]:
                    result[number, 'two'] |= joint
                    if a == b:
                        result[number, 'all'] |= joint
    return {(n, k): result[n, k] for n, k in product(geometry(), OPTIONS)}, feasible


def flags(x, z, u, v):
    """Evaluate the 17 printed tests directly in units of h, outside the constructor."""
    if not (0 < x < 1 and z > 0):
        return frozenset()
    tests = {
        'a < 0': u < 0, 'b > 0': v > 0,
        'a < -w': u < -x, 'b > w': v > x,
        'a < w': u < x, 'b > -w': v > -x,
        'a < -2w': u < -2*x, 'b > 2w': v > 2*x,
        'a < δ-2w': u < 2-2*x, 'b > 2w-δ': v > 2*x-2,
        'a-ν < w': u-z < x, 'b+ν > -w': v+z > -x,
        'ν-a > δ-w': z-u > 2-x, 'b+ν > δ-w': v+z > 2-x,
        'ν > w': z > x, 'ν > 2w': z > 2*x, 'δ > 3w': 2 > 3*x,
    }
    return frozenset(k for k, yes in tests.items() if yes)


def label(d, a, b, lag):
    return flags(2/d-2, 2*lag/d, 2*a/d, 2*b/d)


@cache
def expected():
    """Merge cycle states only after checking each geometry in each state."""
    results = {}
    masks, _ = regions()
    for i, point in enumerate(supports()[0].values()):
        code = flags(*point)
        for key in OPTIONS:
            keep = tuple(n for n in sorted(geometry()) if masks[n, key] & (1 << i))
            if results.setdefault((code, key), keep) != keep:
                raise ValueError('an endpoint test is missing', point, key)
    return results
