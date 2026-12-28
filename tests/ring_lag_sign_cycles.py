"""R424 independent verification. Bound the two explanations by directed cycles.

Use h as unit, x = (1−δ)/h, z = ν/h, u = a/h and v = b/h. A row
(c, m, n, l, r, strict) means c + mx + nz + lu + rv ≥ 0 or > 0.
No production solver, cuts or conditions enter this calculation.
"""
from collections import defaultdict
from functools import cache
from itertools import product

from tests import ring_intervals_cycles as old
from tests.ring_gaps_cycles import TARGETS, sources
from tests.test_ring_alignment_archive import LABELS
from tests.test_ring_coupling_archive import CYCLES
from tests.test_ring_hidden_archive import geometry

SIGNS = {'hidden': None, 'negative': -1, 'zero': 0, 'positive': 1}
ANSWERS = (*SIGNS, 'reported')
COUNTS = ('none', 'lower', 'two', 'all')


@cache
def inequalities(source, jumps, target, wrap, sign):
    """Edges bound differences of 0, −s, p and q, with the upper half step excluded."""
    edges = {
        (0, 1): [(0, 0, 0, -1, 0, False)],
        (1, 0): [(0, 0, 0, 0, 1, False)],
        # q-p-2k is in [-z,z], [-z,0), {0} or (0,z], always strictly below 1.
        (2, 3): [(2*wrap, 0, int(sign in (None, 1)), 0, 0, sign == -1),
                 (2*wrap+1, 0, 0, 0, 0, True)],
        (3, 2): [(-2*wrap, 0, int(sign in (None, -1)), 0, 0, sign == 1)]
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
                    raise ValueError('mixed endpoint condition')
                continue  # u ≤ v is part of the domain
            # The x endpoints are open. z and both endpoint variables have closed domains.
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
    sides = {(*side, t) for _, a, b in sources() for side in (a, b) for t in TARGETS}
    return {(side, name): tuple(rows for k in (-1, 0, 1)
                               if (rows := inequalities(*side, k, sign)) is not None)
            for side in sides for name, sign in SIGNS.items()}


@cache
def forms():
    return tuple(sorted({row for cases in local().values() for rows in cases for row in rows}))


@cache
def plane_masks():
    """Reuse the R423 partition only after checking the full set of inequalities."""
    if forms() != old.forms() or any(not row[-1] for row in forms()):
        raise ValueError('new cycle planes require a new sweep')
    states = old.supports()[0]
    masks = {}
    for j, row in enumerate(forms()):
        bits = bytearray((len(states)+7)//8)
        for i, key in enumerate(states):
            if key & (1 << j):
                bits[i//8] |= 1 << (i % 8)
        masks[row] = int.from_bytes(bits, 'little')
    return masks


@cache
def local_regions():
    masks = plane_masks()
    full = (1 << len(old.supports()[0]))-1
    result = {}
    for key, cases in local().items():
        union = 0
        for case in cases:
            valid = full
            for row in case:
                valid &= masks[row]
            union |= valid
        result[key] = union
    return result


@cache
def regions():
    """Intersect explanations with the same answer before taking the union over answers."""
    masks = local_regions()
    result = defaultdict(int)
    feasible = defaultdict(int)
    for n, first, second in sources():
        for a, b, sign in product(TARGETS, TARGETS, SIGNS):
            match = masks[(*first, a), sign] & masks[(*second, b), sign]
            if not match:
                continue
            feasible[sign] += 1
            result[n, 'none', sign] |= match
            if LABELS[a[0]][0] == LABELS[b[0]][0]:
                result[n, 'lower', sign] |= match
                if LABELS[a[1]][1] == LABELS[b[1]][1]:
                    result[n, 'two', sign] |= match
                    if a == b:
                        result[n, 'all', sign] |= match
    for n, key in product(geometry(), COUNTS):
        result[n, key, 'reported'] = (result[n, key, 'negative'] | result[n, key, 'zero']
                                      | result[n, key, 'positive'])
    return {key: result[key] for key in product(geometry(), COUNTS, ANSWERS)}, dict(feasible)


def flags(x, z, u, v):
    previous = old.flags(x, z, u, v)
    if not 0 < x < 1 or not z:
        return frozenset()
    extra = {'ν-a > w': z-u > x, 'b+ν > w': v+z > x,
             'ν > a': z > u, 'b > -ν': v > -z}
    return previous.union(k for k, yes in extra.items() if yes)


def label(d, a, b, lag):
    return flags(2/d-2, 2*lag/d, 2*a/d, 2*b/d)


@cache
def expected():
    """Reduce the exact cycle outcomes to flags, only after checking every truth set."""
    graph = regions()[0]
    answers = {}
    for i, point in enumerate(old.supports()[0].values()):
        code = flags(*point)
        for key, sign in product(COUNTS, ANSWERS):
            matches = tuple(n for n in sorted(geometry()) if graph[n, key, sign] & (1 << i))
            if answers.setdefault((code, key, sign), matches) != matches:
                raise ValueError('missing condition', point, key, sign)
    return answers
