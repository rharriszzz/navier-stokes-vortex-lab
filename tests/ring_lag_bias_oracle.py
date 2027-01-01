"""Independent R437 checks from raw signed paths and absolute marks.

Eliminate the common correction *first*. It exists iff the discrepancies
fit the separate intervals and all ordered pairs differ by at most 2ε₀.
The latter are constant difference arcs in a graph of the raw positions
and step variables. No production row, position window or motion profile
is used to construct the graph.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, pairwise, permutations, product
from math import lcm

from tests import ring_lag_readings_oracle as prior
from tests import ring_lag_zero_oracle as graph

paths, raw = graph.old, graph.raw
H, ZERO, ALWAYS, NEVER, SQUARE = graph.H, graph.ZERO, graph.ALWAYS, graph.NEVER, graph.SQUARE
admitted = paths.admitted
check_profile = prior.check_profile
MODES = ('shared', 'separate')


def validate(pairs, k, r, readings, e, b, mode, witness):
    """Verify the original raw conditions, including the signed residuals."""
    m, p, u, steps, shifts = witness
    graph.validate(pairs, k, r, (m, p, None, steps), True)
    if not (0 <= e <= 2*r and 0 <= b <= 2*r and mode in MODES
            and (u is None if mode == 'separate' else u is not None and abs(u) <= b)):
        raise ValueError('wrong common correction')
    values = []
    for step, c, shift in zip(steps, readings, shifts, strict=True):
        if c is None:
            if shift is not None:
                raise ValueError('fictitious reading')
            continue
        if shift is None or abs(shift) > b or u is not None and shift != u:
            raise ValueError('wrong correction', c, shift, u)
        a = step[0]-c
        if abs(a-shift) > e:
            raise ValueError('missed zero reading', c, a, shift)
        values.append(a)
    distance = max((abs(t[0]-s[0]) for s, t in pairwise(steps)), default=ZERO)
    spread = max(values, default=ZERO)-min(values, default=ZERO)
    first = max(ZERO, max(map(abs, values), default=ZERO)-e)
    return distance, spread, first, first if spread <= 2*e else None


def _spread(need, zeros, c, e):
    """Close the raw distances under all pairwise reading-difference arcs.

    The existing graph is already closed. Only endpoints of the new
    arcs can be internal vertices of a new shortest path in this graph.
    Use integer distances with the low bit encoding a strict upper end.
    """
    seen = [(z, a) for z, a in zip(zeros, c) if a is not None]
    if len(seen) < 2:
        return need
    n = max(zeros)
    nodes = range(-n, n+1)
    # Use Python's signed indexing as in the raw graph (0, ..., n, -n, ..., -1).
    size = 2*n+1
    matrix = [[need(i, -j) for j in nodes] for i in nodes]
    scale = 2*lcm(e.denominator, *(a.denominator for _, a in seen),
                  *(w.denominator for row in matrix for w, _ in row))
    d = [[0]*size for _ in range(size)]
    for i, row in zip(nodes, matrix, strict=True):
        for j, (w, s) in zip(nodes, row, strict=True):
            d[i][j] = -w.numerator*(scale//w.denominator)-s
    for (i, a), (j, b) in permutations(seen, 2):
        w = b-a+2*e
        bound = w.numerator*(scale//w.denominator)
        d[i][j] = d[-j][-i] = min(d[i][j], bound)
    for z, _ in seen:
        for t in (z, -z):
            onward = d[t]
            for row in d:
                v = row[t]
                for j, w in enumerate(onward):
                    cost = v+w+(v & w & 1)
                    if cost < row[j]:
                        row[j] = cost
            if any(row[i] < 0 for i, row in enumerate(d)):
                return None

    def cost(i, j, factor=1):
        w = d[i][-j]
        return -F(w+(w & 1), scale*factor), bool(w & 1)
    return cost


def _external(zeros, r, c, e, *, signed=False):
    yield 0, ZERO, 0
    for z, a in zip(zeros, c):
        for sign in (-1, 1):
            yield sign*z, r, 0
            if a is not None:
                yield sign*z, sign*a+e, sign if signed else 1


def _interval(need, ext, sides, b):
    """Keep u instead. At fixed β the cycles through 0 bound u from both sides."""
    tests = [(i, a, n, False) for i, a, n in ext]+[(i, a, 0, s) for i, a, s in sides]
    lo = hi = (-b, False)
    for (i, a, n, s), (j, c, m, t) in combinations_with_replacement(tests, 2):
        v, flag = need(i, j)
        gap, strict = v-a-c, flag or s or t
        if n+m > 0:
            lo = max(lo, (gap/(n+m), strict))
        elif n+m < 0:
            hi = max(hi, (gap/(-n-m), strict))
        elif gap > 0 or gap == 0 and strict:
            return None
    if lo[0] < -hi[0] or lo[0] == -hi[0] and not (lo[1] or hi[1]):
        return lo[0], -hi[0], not lo[1], not hi[1]
    return None


@lru_cache(maxsize=512)
def _raw_graphs(pairs, k, edges):
    zeros = tuple(range(3, 3+max(1, len(pairs))))
    return zeros, tuple(need for opts in product(*(paths.components(q.step) for q in pairs))
                        if (need := graph.closure(pairs, k, opts, zeros, edges)) is not None)


class Proof(prior.Proof):
    """Reuse only the raw-path tests for a variable allowance after closure."""

    def __init__(self, pairs, k, r, c, e, mode, edges):
        self.maximum = 2*r
        self.count = len(pairs)
        self.mode = mode
        self.zeros, self.graphs = _raw_graphs(pairs, k, edges)
        ext = tuple(_external(self.zeros, r, c, e))
        self.signed = tuple(_external(self.zeros, r, c, e, signed=True))
        parts = []
        for original in self.graphs:
            need = _spread(original, self.zeros, c, e) if mode == 'shared' else original
            if need is None:
                continue
            start = max(ALWAYS, *prior._pairs(need, ext))
            if admitted(start, 2*r):
                parts.append(prior.Branch(need, self.zeros, ext, start, 2*r))
        self.parts = tuple(parts)
        self.start = min((p.start for p in parts), default=NEVER)
        self.arcs = tuple(prior._arcs(self.parts))

    def starts(self, target):
        return super().starts(target, 'readings')

    def joint(self):
        """Another projection, preserving m,p,u for every possible β.

        Pin the two signed band coordinates. Each cycle through vertex 0
        uses at most two of these pins, radius bounds or signed readings.
        The signs of u on opposite readings differ. Intersect with |u| ≤ β
        for a specific β or use 2ρ for the whole joint set.
        """
        assert self.mode == 'shared'
        ext = [(i, c, 3*n) for i, c, n in self.signed]
        ext.extend((i, ZERO, i) for i in graph.EDGES)
        for need in self.graphs:
            part = [(-3, 0, self.maximum, False), (3, 0, self.maximum, False)]
            for (i, a, x), (j, b, y) in combinations_with_replacement(ext, 2):
                t, s = need(i, j)
                part.append((-x, -y, a+b-t, s))
            yield tuple(part)

    def offsets(self, b, box=SQUARE):
        assert self.mode == 'shared'
        sides = tuple(graph.sides(box))
        return graph.merged(t for need in self.graphs if (t := _interval(need, self.signed, sides, b)))


@lru_cache(maxsize=512)
def prepare(pairs, k, r, readings, e, mode, edges=SQUARE):
    assert mode in MODES
    return Proof(pairs, k, r, readings, e, mode, edges)
