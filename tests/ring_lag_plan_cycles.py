"""R427. Independent proof using absolute mark cycles on the two true-lag axes.

No production rules enter this calculation. Use the R426 directed
cycles, keep each *joint* assignment as a bit, and pair all contacts
and open cells inside the independent bound. Scale by w = 1/5 µm.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations, combinations_with_replacement, pairwise
from typing import NamedTuple

from tests import ring_lag_arc_cycles as graph

OPTIONS = graph.OPTIONS
H = F(2, 5)


@cache
def levels():
    """Every affine cut in the true-lag range [−2,2]. Include its reflection."""
    return tuple(t for t in graph.levels() if graph.extrema(t)[0] <= 2 and graph.extrema(t)[1] >= -2)


@cache
def lines():
    """The order of the lag levels and all tests independent of lag."""
    data = {t[:3] for t in graph.forms() if not t[3]}
    for (c, i, j), (d, k, l) in combinations(levels(), 2):
        data.add((c-d, i-k, j-l))
    return sorted({t for row in data if (t := graph.normalize(row))
                   and graph.extrema(t)[0] <= 0 <= graph.extrema(t)[1]})


@cache
def roots():
    """Project the B lines and all their intersections onto A, including a = b."""
    out = {F(-c, i) for c, i, j in lines() if not j}
    for (c, i, j), (d, k, l) in combinations((p for p in lines() if p[2]), 2):
        if i*l != j*k:
            a = F(d*j-c*l, i*l-j*k)
            if -2 <= a <= 2 and a <= -(c+i*a)/j <= 2:
                out.add(a)
    return sorted(out)


@cache
def centers():
    out = []
    for a in graph.interleave(roots()):
        cuts = {-(c+i*a)/j for c, i, j in lines() if j and a <= -(c+i*a)/j <= 2}
        for b in graph.interleave(sorted(cuts | {a, F(2)})):
            out.append((a/5, b/5))
    return tuple(out)


def bounds(a, b):
    """Every change in the clipped cells occurs at the absolute value of a cut."""
    values = {abs(F(c, 5)+i*a+j*b) for c, i, j in levels()}
    return tuple(graph.interleave(sorted(t for t in values if t <= H)))


def triples():
    for a, b in centers():
        for nu in bounds(a, b):
            yield a, b, nu


class Atom(NamedTuple):
    lo: int
    hi: int
    first: int
    second: int

    @property
    def point(self):
        return self.lo == self.hi

    @property
    def sign(self):
        return (self.lo >= 0) - (self.hi <= 0)


def atoms(scale, a, b, v):
    """Evaluate every cycle directly, using doubled coordinates for midpoints."""
    half = 2*scale
    cuts = {c*scale+i*a+j*b for c, i, j in levels()}
    xs = sorted({t for t in cuts if -v < t < v} | {-v, v})
    tests = [(2*(c*scale+i*a+j*b), k, 1 << pos)
             for pos, (c, i, j, k) in enumerate(graph.forms())]

    def cell(lo, hi):
        code = sum(bit for u, k, bit in tests if u+k*(lo+hi) > 0)
        return Atom(lo, hi, *graph.masks(code))

    values = [cell(-v, -v)]
    for lo, hi in pairwise(xs):
        values.extend((cell(lo, hi), cell(hi, hi)))
    if v == half:
        if values[-1][2:] != values[0][2:]:
            raise ValueError('half-step assignments')
        values.pop()   # +h is recorded as −h.
    return values


class Bound(NamedTuple):
    value: int
    sign: int
    hidden: int
    # Increasing radii, each with the bits newly admitted there or just above.
    changes: tuple[tuple[F, bool, int], ...]
    pairs: int
    seam: int
    bridges: tuple[tuple[F, F, int], ...]

    def decisions(self, eta):
        finite = sum(bits for r, closed, bits in self.changes if r < eta or closed and r == eta)
        return self.value, finite, self.sign, self.hidden

    def pieces(self):
        cuts = {F(0), H} | {r for r, _, _ in self.changes}
        return tuple(graph.interleave(sorted(cuts)))


@cache
def solve(a, b, nu):
    """Compare all true-lag cells, retaining the seam and endpoints independently.

    The second check uses only weak order, not which of two unequal
    lengths is smaller at this particular representative.
    """
    scale, u, v, w = graph.scaled(a, b, nu)
    cells = atoms(scale, u, v, w)
    # (gap, open) sorts attained before excluded at the same gap.
    costs = defaultdict(int)
    bridges = defaultdict(int)
    value = sign = hidden = seam = count = 0
    for x, y in combinations_with_replacement(cells, 2):
        count += 1
        bits = graph.pack((x.first & y.second) | (y.first & x.second))
        if not bits:
            continue
        hidden |= bits
        if x.sign == y.sign:
            sign |= bits
        if x == y:
            value |= bits
            costs[0, False] |= bits
            continue
        open_end = not (x.point and y.point)
        straight = y.lo-x.hi
        across = 4*scale-y.hi+x.lo
        costs[straight, open_end] |= bits
        costs[across, open_end] |= bits
        if across < straight:
            seam += 1
        if not x.point and not y.point:
            bridges[x.hi, y.lo] |= bits

    admitted = 0
    shifts = []
    for (gap, excluded), available in sorted(costs.items()):
        fresh = available & ~admitted
        if fresh:
            shifts.append((F(gap, 10*scale), not excluded, fresh))
            admitted |= fresh
    if admitted != hidden or value & ~sign or sign & ~hidden:
        raise ValueError('inconsistent selection')

    # If exact fails, adjacent open cells give infimum zero, excluded.
    # Otherwise prove a common subinterval of EVERY required gap and
    # realize that entire subinterval as one gap. Its ranks suffice.
    adjacent = 0
    for (left, right), bits in bridges.items():
        if left == right:
            adjacent |= bits
    positive = hidden & ~(value | adjacent)
    rank_costs = defaultdict(int)
    certificates = []
    if value:
        rank_costs[F(0), True] = value
    if adjacent & ~value:
        rank_costs[F(0), False] = adjacent & ~value
    while positive:
        bit = positive & -positive
        positive ^= bit
        gaps = [g for g, hits in bridges.items() if hits & bit]
        if not gaps or w > scale:
            raise ValueError('cannot omit shorter path through seam')
        p, q = max(i for i, j in gaps), min(j for i, j in gaps)
        if p >= q or (p, q) not in gaps:
            raise ValueError('incomparable gaps')
        certificates.append((F(p, 5*scale), F(q, 5*scale), bit))
        rank_costs[F(q-p, 10*scale), False] |= bit
    if rank_costs != {(r, c): m for r, c, m in shifts}:
        raise ValueError('rank proof disagrees with circular distances')
    return Bound(value, sign, hidden, tuple(shifts), count, seam, tuple(certificates))


@cache
def profiles():
    """A shared reading is chosen per comparison. Keep all 28 decisions per mode."""
    result = {}
    for p in triples():
        truth = solve(*p)
        for eta in truth.pieces():
            result.setdefault(truth.decisions(eta), (*p, eta))
    return result


def lengths(points):
    return ''.join('\t'.join(map(str, p))+'\n' for p in points)


def cases_text():
    return 'a\tb\tnu\teta\n'+lengths(profiles().values())


def bounds_text():
    return 'a\tb\tnu\n'+lengths(triples())
