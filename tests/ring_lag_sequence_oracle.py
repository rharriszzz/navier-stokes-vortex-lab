"""Independent R435 tests. Raw displacements, signed paths and absolute marks.

Use the R434 graph with one zero vertex per observation. Count how many
transition arcs a walk uses. Every such arc costs Δ. A stored integer is
the NEGATIVE of the constant part of a length in even units, plus one
for strictness. Higher is stronger, with the low bit counted just once.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, pairwise, product
from math import lcm

from tests import ring_lag_zero_oracle as graph

paths, raw = graph.old, graph.raw
H, ZERO, ALWAYS, NEVER, SQUARE = graph.H, graph.ZERO, graph.ALWAYS, graph.NEVER, graph.SQUARE
SIGNS = graph.EDGES
CORNERS = tuple(combinations_with_replacement(SIGNS, 2))


def validate(pairs, k, rho, delta, m, p, assignments):
    """Read the actual raw positions, order, mismatch, directions and readings."""
    if not 0 <= delta <= 2*rho:
        raise ValueError('bad transition limit')
    graph.validate(pairs, k, rho, (m, p, None, assignments), True)
    if any(abs(a[0]-b[0]) > delta for a, b in pairwise(assignments)):
        raise ValueError('disconnected sequence')


def _add(a, b):
    return a+b-(a & b & 1)


def _start(need, zeros, radius):
    """Close the graph with all radius constraints, still without transitions."""
    size = 2*max(zeros)+1
    vertices = range(-max(zeros), max(zeros)+1)
    data = {(i, j): need(i, -j) for i, j in product(vertices, repeat=2)}
    scale = 2*lcm(radius.denominator, *(v.denominator for v, s in data.values()))
    d = [[0]*size for _ in range(size)]
    for (i, j), (v, strict) in data.items():
        d[i][j] = v.numerator*(scale//v.denominator)+strict

    # Added arcs ±z → 0 and 0 → ±z have weight ρ. A simple path
    # through 0 needs at most one on each side. Test the new cycles first.
    r = int(radius*scale)
    ends = (*zeros, *(-i for i in zeros))
    back = [max(row[0], max(row[z] for z in ends)-r) for row in d]
    if any(back[z] > r for z in ends):
        return None
    for i, row in enumerate(d):
        for j in range(size):
            row[j] = max(row[j], _add(back[i], back[-j]))
    return scale, d


def _costs(initial, zeros, maximum):
    """Min-plus walks with exactly k transitions. Stop at the simple path bound."""
    scale, base = initial
    arcs = [(s*i, s*j) for a, b in pairwise(zeros) for i, j in ((a, b), (b, a))
            for s in (1, -1)]
    layers = [base]
    start = ALWAYS
    if arcs:
        for k in range(1, 2*len(zeros)+1):
            layer = []
            for row in layers[-1]:
                options = [(row[i], base[j]) for i, j in arcs]
                layer.append([max(_add(w, tail[j]) for w, tail in options)
                              for j in range(len(row))])
            layers.append(layer)
            worst = max(row[i] for i, row in enumerate(layer))
            start = max(start, (F(worst-(worst & 1), k*scale), bool(worst & 1)))
            if not paths.admitted(start, maximum):
                return None
    return Branch(zeros, scale, layers, start, maximum)


class Branch:
    """One choice of circular components. Keep every raw variable in the base graph."""

    def __init__(self, zeros, scale, layers, start, maximum):
        self.start = start
        self.maximum = maximum
        self.zeros = zeros
        self.scale = scale
        self.layers = layers
        self.edges = {(i, j): tuple(self.terms(i, j)) for i, j in CORNERS}

    def terms(self, i, j):
        """An added pair of bounds must have sum ≥ v−kΔ, strictly if flagged."""
        high = None
        for k, layer in enumerate(self.layers):
            cost = layer[i][-j]
            if high is None or cost > high:
                yield k, F(cost-(cost & 1), self.scale), bool(cost & 1)
                high = cost

    def first(self, bounds):
        levels = [self.start]
        for (i, a, s), (j, b, t) in combinations_with_replacement(bounds, 2):
            total = a+b
            for k, v, strict in self.edges[min(i, j), max(i, j)]:
                levels.append(paths.limit(v-total, k, strict or s or t))
        answer = max(levels)
        return answer if paths.admitted(answer, self.maximum) else NEVER

    def marginal(self, i, b, s, close):
        # Infimum of v(i) is −D(i,−i)/2. Weaken only this end,
        # never the new test or the original condition for existence.
        answer = max([self.start]+[paths.limit(v-2*b, k, s or (strict and not close))
                                   for k, v, strict in self.edges[i, i]])
        return answer if paths.admitted(answer, self.maximum) else NEVER

    def lower(self, i, delta, bounds=()):
        """Infimum for a signed coordinate, optionally after adding a tile."""
        values = [((v-k*delta)/2, s) for k, v, s in self.terms(i, i)]
        for j, b, t in bounds:
            values.extend((v-k*delta-b, s or t) for k, v, s in self.terms(i, j))
        return max(values)

    def span(self, i, delta, bounds):
        a, s = self.lower(i, delta, bounds)
        b, t = self.lower(-i, delta, bounds)
        return a, -b, not s, not t

    def project(self):
        """Exact restrictions on m,p,Δ by inserting both signs of each edge."""
        yield 0, 0, -self.start[0], F(1), self.start[1]
        for (i, j), terms in self.edges.items():
            for k, value, strict in terms:
                yield -i, -j, -value, F(k), strict


@lru_cache(maxsize=256)
def prepare(pairs, k, rho, edges=SQUARE):
    # A dummy, unconnected zero keeps the old graph defined for no observations.
    zeros = tuple(range(3, 3+max(1, len(pairs))))
    out = []
    for opts in product(*(paths.components(s.step) for s in pairs)):
        need = graph.closure(pairs, k, opts, zeros, edges)
        if need is None:
            continue
        first = _start(need, zeros, rho)
        if first is not None and (branch := _costs(first, zeros, 2*rho)) is not None:
            out.append(branch)
    return tuple(out)


def onset(parts, box=SQUARE, mode='ordered'):
    bounds = tuple(graph.sides(box))
    if mode in ('tight', 'closed'):
        return max(min((p.marginal(*test, mode == 'closed') for p in parts), default=NEVER)
                   for test in bounds)
    return min((p.first(bounds) for p in parts), default=NEVER)


def sections(parts, count, delta, box=SQUARE):
    bounds = tuple(graph.sides(box))
    hit = [q for q in parts if paths.admitted(q.first(bounds), delta)]
    if not hit:
        return None
    return tuple(graph.merged(q.span(3+i, delta, bounds) for q in hit) for i in range(count))


def edge_sets(parts, mode, delta):
    active = [p for p in parts if paths.admitted(p.start, delta)]
    if mode == 'ordered':
        for p in active:
            yield tuple((i, j, c+k*delta, s) for i, j, c, k, s in p.project())
    elif active:
        def end(i):
            v, s = min(p.lower(i, delta) for p in active)
            return -i, 0, -v, s and mode == 'tight'
        yield tuple(map(end, SIGNS))


def starts(parts, t, mode):
    """First occurrence of each whole answer on the independent mark cells."""
    first = {}
    for b, bits in paths.absolute_cells(t):
        value = onset(parts, b, mode)
        if value != NEVER:
            first[bits] = min(value, first.get(bits, NEVER))
    return first


def probes(maximum, cuts):
    """All contacts and one point per intervening open interval."""
    levels = sorted({ZERO, maximum, *cuts})
    return sorted(levels+[(a+b)/2 for a, b in pairwise(levels)])


def events(cut):
    return (cut.radius, not cut.attained) if cut else NEVER
