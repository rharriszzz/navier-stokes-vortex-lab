"""R426 independent calculation using absolute marks and cycle inequalities.

Units of 1/5 µm. The circle has circumference 4. Use an unfolded true
offset T in [−4,4]. Keep candidate index assignments distinct while
allowing each explanation its own offset in the reported arc.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations, combinations_with_replacement, pairwise, product
from math import gcd, lcm

from tests.ring_gaps_cycles import TARGETS, sources
from tests.test_ring_alignment_archive import LABELS
from tests.test_ring_coupling_archive import CYCLES
from tests.test_ring_hidden_archive import geometry
from tests.test_ring_intervals_archive import answer

NUMBERS = tuple(sorted(geometry()))
COUNTS = ('none', 'lower', 'two', 'all')
OPTIONS = tuple(product(COUNTS, NUMBERS))
CORNERS = ((-2, -2), (-2, 2), (2, 2))


def extrema(row):
    """Range of c + i A + j B over −2 ≤ A ≤ B ≤ 2."""
    c, i, j = row
    return min(c + i*a + j*b for a, b in CORNERS), max(c + i*a + j*b for a, b in CORNERS)


@cache
def constraints(source, jumps, target, wrap):
    """Edges on 0, −s, p and q. Strict cycle sums give c+i A+j B+k T > 0."""
    edges = {
        (0, 1): (0, -1, 0, 0, False), (1, 0): (0, 0, 1, 0, False),
        (2, 3): (4*wrap, 0, 0, 1, False), (3, 2): (-4*wrap, 0, 0, -1, False),
    }
    spans = {'A': (-1, 1), 'B': (-2, -1), 'C': (1, 2)}
    for i, letters, offsets in ((0, source, (0, 0)), (1, target, jumps)):
        for j, (letter, jump) in enumerate(zip(letters, offsets, strict=True), 2):
            lo, hi = spans[letter]
            edges[i, j] = (hi+4*jump, 0, 0, 0, False)
            edges[j, i] = (-lo-4*jump, 0, 0, 0, True)
    rows = set()
    for cycle in CYCLES:
        c, i, j, k, strict = map(sum, zip(*(edges[e] for e in cycle), strict=True))
        if not strict:
            if (c, i, j, k) not in ((0, -1, 1, 0), (0, 0, 0, 0)):
                raise ValueError('unexpected closed cycle')
            continue
        if i*j or abs(k) > 1:
            raise ValueError('unexpected strict cycle')
        lo, hi = extrema((c, i, j))
        if hi+4*abs(k) <= 0:
            return None
        if lo-4*abs(k) <= 0:
            rows.add((c, i, j, k))
    return frozenset(rows)


@cache
def local():
    sides = {(*side, t) for _, a, b in sources() for side in (a, b) for t in TARGETS}
    return {side: tuple(rows for k in (-1, 0, 1)
                        if (rows := constraints(*side, k)) is not None) for side in sorted(sides)}


@cache
def forms():
    return tuple(sorted({t for cases in local().values() for rows in cases for t in rows}))


def normalize(row):
    """Reduce a nontrivial equation with an integer normal to a canonical form."""
    scale = gcd(*row)
    if not any(row[1:]):
        return None
    if next(x for x in reversed(row) if x) < 0:
        scale = -scale
    return tuple(x//scale for x in row)


@cache
def levels():
    """Order all true-offset cuts, including walls, before moving the arc."""
    cuts = {(c, 0, 0) for c in range(-4, 5)}
    cuts.update((-k*c, -k*i, -k*j) for c, i, j, k in forms() if k)
    return sorted(cuts)


@cache
def projection():
    """For measured X, order distances from X to the levels, including 0 and 2.

    Twice every midpoint has integer coefficients. Project the midpoints
    and both walls onto the (A,B) triangle, then project B onto A.
    """
    fixed = [(c, i, j) for c, i, j, k in forms() if not k]
    cuts = levels()
    measured = {(a+d, b+e, c+f) for (a, b, c), (d, e, f) in
                combinations_with_replacement(cuts, 2)}
    measured.update((2*c+shift, 2*i, 2*j) for c, i, j in cuts for shift in (-4, 4))
    measured = sorted(t for t in measured if extrema(t)[0] <= 4 and extrema(t)[1] >= -4)
    fixed.extend((a-d, b-e, c-f) for (a, b, c), (d, e, f) in combinations(measured, 2))
    # Include levels outside the measured range, which the expanding arc can still visit.
    fixed.extend((a-d, b-e, c-f) for (a, b, c), (d, e, f) in combinations(cuts, 2))
    fixed.extend([(0, 1, -1), (2, 1, 0), (-2, 1, 0), (-2, 0, 1)])
    lines = {w for t in fixed if (w := normalize(t)) and extrema(w)[0] <= 0 <= extrema(w)[1]}
    roots = {F(-c, i) for c, i, j in lines if not j}
    upper = sorted(line for line in lines if line[2])
    for (c, i, j), (d, u, v) in combinations(upper, 2):
        if i*v == j*u:
            continue
        a = F(d*j-c*v, i*v-j*u)
        if -2 <= a <= 2 and a <= -(c+i*a)/j <= 2:
            roots.add(a)
    return sorted(roots), upper, measured


def interleave(values):
    for left, right in pairwise(values):
        yield left
        yield (left+right)/2
    yield values[-1]


def reports():
    """Represent each center report by (scale, A*scale, B*scale) in integers."""
    roots, lines, _ = projection()
    factor = lcm(*(j for c, i, j in lines))*2
    for u in interleave(roots):
        scale = u.denominator*factor
        a = u.numerator*factor
        values = {a, 2*scale}
        for c, i, j in lines:
            b = -(c*scale+i*a)//j
            if a < b < 2*scale:
                values.add(b)
        last = None
        for b in sorted(values):
            if last is not None:
                yield scale, a, (b+last)//2
            yield scale, a, b
            last = b


@cache
def candidates():
    """A bit names one joint assignment, including both target pairs and jumps."""
    paths = []
    for n, a, b in sorted(sources()):
        for x, y in product(TARGETS, repeat=2):
            if not local()[(*a, x)] or not local()[(*b, y)]:
                continue
            u, v = (LABELS[p]+LABELS[q] for p, q in (x, y))
            choices = tuple(k for k in COUNTS if answer(u, k) == answer(v, k))
            paths.append((n, choices, (*a, x), (*b, y)))
    return tuple(paths)


@cache
def filters():
    masks = defaultdict(int)
    for i, (n, choices, _, _) in enumerate(candidates()):
        for key in choices:
            masks[key, n] |= 1 << i
    return tuple(masks[k] for k in OPTIONS)


@cache
def clauses():
    """Masks of assignments in which a local cycle conjunction occurs on each side."""
    index = {test: 1 << i for i, test in enumerate(forms())}
    masks = defaultdict(lambda: [0, 0])
    for i, (_, _, first, second) in enumerate(candidates()):
        for side, name in enumerate((first, second)):
            for rows in local()[name]:
                masks[sum(index[test] for test in rows)][side] |= 1 << i
    return tuple((term, *m) for term, m in masks.items())


@cache
def masks(code):
    """All assignments feasible at this true offset, separately by explanation."""
    first = second = 0
    for terms, a, b in clauses():
        if terms & code == terms:
            first |= a
            second |= b
    return first, second


@cache
def pack(mask):
    """For each geometry and count choice, at least one assignment must survive."""
    return sum(1 << j for j, f in enumerate(filters()) if mask & f)


def unpack(bits, choice):
    start = COUNTS.index(choice)*len(NUMBERS)
    return tuple(n for j, n in enumerate(NUMBERS, start) if bits & (1 << j))


@cache
def events():
    static = []
    changing = {cut: [0, 0] for cut in levels()}
    for pos, (c, i, j, k) in enumerate(forms()):
        if k:
            changing[-c*k, -i*k, -j*k][int(k > 0)] |= 1 << pos
        else:
            static.append((c, i, j, 1 << pos))
    return static, [(*cut, *bits) for cut, bits in changing.items()]


def track(scale, a, b):
    """Truth sets on the unfolded offset axis, alternating contacts and open cells."""
    static, changing = events()
    current = sum(bit for c, i, j, bit in static if c*scale+i*a+j*b > 0)
    changes = {}
    for c, i, j, down, up in changing:
        t = c*scale+i*a+j*b
        if t >= -4*scale:
            current |= down
            if t <= 4*scale:
                u, v = changes.get(t, (0, 0))
                changes[t] = u | down, v | up
        else:
            current |= up
    cuts = sorted(changes)
    codes = []
    for t in cuts:
        down, up = changes[t]
        current &= ~down
        codes.append(current)
        current |= up
        codes.append(current)
    return cuts, tuple(codes[:-1])


@cache
def grid(codes):
    """Use the exact point separately. A positive-radius arc meets consecutive open cells.

    Accumulate joint assignments for a shared offset. For a measured
    range, accumulate each explanation first, then intersect.
    """
    exact = tuple(pack(a & b) for a, b in map(masks, codes))
    cells = list(map(masks, codes[1::2]))
    spans = []
    for i in range(len(cells)):
        row = {}
        left = right = shared = 0
        for j in range(i, len(cells)):
            p, q = cells[j]
            left |= p
            right |= q
            shared |= p & q
            row[j] = pack(shared), pack(left & right)
        spans.append(row)
    return exact, spans


@cache
def sequences():
    paths = {}
    count = 0
    for p in reports():
        cuts, codes = track(*p)
        paths.setdefault(codes, p)
        count += 1
    return paths, count


def scaled(*values):
    """Express lengths in 1/5 µm units with one exact integer denominator."""
    numbers = [F(q)*5 for q in values]
    scale = lcm(*(n.denominator for n in numbers))
    return scale, *(int(t*scale) for t in numbers)


def minimal(scale, a, b):
    """Shortest by inclusion among consecutive blocks that require two true offsets.

    A block from open cell i to open cell j, i < j, requires crossing
    the entire segment between their adjacent endpoints. Keep just
    one copy per period. Nothing about the production rules enters here.
    """
    cuts, codes = track(scale, a, b)
    _, spans = grid(codes)
    result = {k: set() for k in OPTIONS}
    for i, row in enumerate(spans):
        for j, (shared, active) in row.items():
            if i == j:
                continue
            left, right = cuts[i+1], cuts[j]
            if right-left >= 4*scale or not -4*scale <= left+right < 4*scale:
                continue
            extra = active & ~(spans[i+1][j][1] | spans[i][j-1][1])
            if extra & shared:
                raise ValueError('a minimal multi-cell block admitted a shared value')
            for pos, option in enumerate(OPTIONS):
                if extra & (1 << pos):
                    result[option].add((F(left, 5*scale), F(right, 5*scale)))
    return {k: tuple(sorted(v)) for k, v in result.items()}


def centers_text():
    points = [(F(a, 5*m), F(b, 5*m)) for m, a, b in sequences()[0].values()]
    return 'a\tb\n' + ''.join(f'{a}\t{b}\n' for a, b in points)
