"""Independent R421 feasibility proof on the full normalized parameter box.

No production solver, branch, or bound is used here. Construct assignments
from absolute drawing coordinates and test cycles on four vertices. Sweep
all affine cycle boundaries, including their lower-dimensional faces.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations, pairwise, product

from tests.test_ring_baseline_archive import keep
from tests.test_ring_coupling_archive import CHOICES, CYCLES
from tests.test_ring_lag_archive import candidate, inventory

VALUES = (None, -1, 0, 1)
SIGNS = tuple(product(VALUES, repeat=2))
ANSWERS = {'hidden': (None,), 'negative': (-1,), 'zero': (0,),
           'positive': (1,), 'reported': (-1, 0, 1)}


@cache
def assignments():
    """All possible jumps at the two references, including impossible local signs."""
    cases = defaultdict(list)
    for number, z in inventory():
        a, b = candidate(number, z)
        for jumps in product((-1, 0, 1), repeat=4):
            for kept, save in CHOICES:
                def same(k):
                    counts = tuple(t+j for t, j in zip(a[k]+b[k], jumps, strict=True))
                    return keep(counts[:2], kept) == keep(counts[2:], kept)
                if same(1) != same(2):
                    raise ValueError('inconsistent reversal')
                if same(1):
                    for t in product('ABC' if save else '-', repeat=2):
                        cases[number, kept, save].append(((z[:2], jumps[:2], t),
                                                          (z[2:], jumps[2:], t)))
    return cases


def constant(c, m, r, v, strict):
    """Truth over 0 < x < 1, 0 ≤ y,z ≤ 1. All allowance coefficients are nonnegative."""
    lo = c+min(m, 0)
    hi = c+max(m, 0)+r+v
    if hi < 0 or hi == 0 and (strict or m):
        return False
    if lo > 0 or lo == 0 and (not strict or m):
        return True
    return None


@cache
def inequalities(source, jumps, target, wrap, shift_sign, lag_sign):
    """An edge i → j bounds variable j minus variable i by c + mx + ry + vz.

    Units are h = δ/2. Variables are 0, −s, p, q. Parameters are
    x = (1−δ)/h, y = ρ/h, z = ν/h. The final flag excludes equality.
    """
    edges = {}
    for sign in (1, -1):
        # The edge from -s to zero bounds +s, the other bounds -s.
        edge = (1, 0) if sign == 1 else (0, 1)
        bound = int(shift_sign in (None, sign))
        edges[edge] = [(0, 0, bound, 0, shift_sign == -sign)]
        # Lag is q-p-2*wrap. Zero is a distinct, closed answer.
        edge = (2, 3) if sign == 1 else (3, 2)
        bound = int(lag_sign in (None, sign))
        edges[edge] = [(2*wrap*sign, 0, 0, bound, lag_sign == -sign)]
        if sign == 1:
            # Exclude the positive half step even for an unreported lag.
            edges[edge].append((2*wrap+1, 0, 0, 0, True))

    cells = {'A': ((-1, 1), (1, -1)), 'B': ((-1, 0), (-1, 1)),
             'C': ((1, -1), (1, 0)), '-': ((-1, 0), (1, 0))}
    for i, letters, nums in ((0, source, (0, 0)), (1, target, jumps)):
        for j, (letter, n) in enumerate(zip(letters, nums, strict=True), 2):
            (a, b), (c, d) = cells[letter]
            edges[i, j] = [(c+2*n, d, 0, 0, False)]
            edges[j, i] = [(-a-2*n, -b, 0, 0, True)]

    tests = set()
    for cycle in CYCLES:
        for rows in product(*(edges[t] for t in cycle)):
            c, m, r, v, strict = map(sum, zip(*rows, strict=True))
            fixed = constant(c, m, r, v, strict)
            if fixed is False:
                return None
            if fixed is None:
                tests.add((c, m, r, v, bool(strict)))
    return frozenset(tests)


@cache
def forms():
    """Collect every nonconstant cycle condition, before comparing either drawing."""
    local = {a for options in assignments().values() for pair in options for a in pair}
    rows = set()
    for branch, k, (s, l) in product(local, (-1, 0, 1), SIGNS):
        tests = inequalities(*branch, k, s, l)
        if tests is not None:
            rows.update(tests)
    return tuple(sorted(rows))


def cuts(values):
    levels = sorted({F(0), F(1), *(v for v in values if 0 < v < 1)})
    return sorted(levels+[(a+b)/2 for a, b in pairwise(levels)])


def samples(rows):
    """Project planes to y lines and then to x points. Include contacts at every level."""
    xroots = set()
    lines = {(0, 0), (1, 0)}
    planes = {(0, 0, 0), (1, 0, 0)}

    def cross(c, m, r):
        if r:
            lines.add((F(-c, r), F(-m, r)))
        elif m:
            xroots.add(F(-c, m))

    for c, m, r, v, _ in rows:
        if v:
            planes.add((F(-c, v), F(-m, v), F(-r, v)))
        else:
            cross(c, m, r)
    for (c, m, r), (d, n, s) in combinations(planes, 2):
        cross(c-d, m-n, r-s)
    for (c, m), (d, n) in combinations(lines, 2):
        cross(c-d, m-n, 0)
    for x in cuts(xroots)[1:-1]:
        for y in cuts(c+m*x for c, m in lines):
            for z in cuts(c+m*x+r*y for c, m, r in planes):
                yield x, y, z


def satisfied(row, point):
    c, m, r, v, strict = row
    x, y, z = point
    total = c+m*x+r*y+v*z
    return total > 0 if strict else total >= 0


@cache
def supports():
    """Equivalent truth sets are merged only after exact evaluation of every inequality."""
    states = {}
    for point in samples(forms()):
        satisfied_rows = frozenset(row for row in forms() if satisfied(row, point))
        states.setdefault(satisfied_rows, point)
    masks = {row: sum(1 << i for i, rows in enumerate(states) if row in rows) for row in forms()}
    return tuple(states.values()), masks


@cache
def local_region(branch, shift_sign, lag_sign):
    points, masks = supports()
    result = 0
    for wrap in (-1, 0, 1):
        rows = inequalities(*branch, wrap, shift_sign, lag_sign)
        if rows is not None:
            valid = (1 << len(points))-1
            for row in rows:
                valid &= masks[row]
            result |= valid
    return result


@cache
def region(number, kept, gaps, sx, sy):
    """Union over common answers, with independently bounded values inside each answer."""
    result = 0
    for s, l in product(ANSWERS[sx], ANSWERS[sy]):
        for a, b in assignments()[number, kept, gaps]:
            result |= local_region(a, s, l) & local_region(b, s, l)
    return result
