"""Independent R436 oracle from signed shortest paths on the RAW variables.

Keep the two step magnitudes and both signs of each zero in R434's graph.
Use extra arcs through vertex 0 for the measurements. To test whether a
signed change can reach q, add two reflected reverse arcs of weight −q.
No production projections, slope list, calibration routine or target tiles.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, pairwise, product

from tests import ring_lag_sequence_oracle as ordered
from tests import ring_lag_zero_oracle as graph

paths, raw = graph.old, graph.raw
H, ZERO, ALWAYS, NEVER, SQUARE = graph.H, graph.ZERO, graph.ALWAYS, graph.NEVER, graph.SQUARE
admitted = paths.admitted
MODES = ('readings', 'sharp', 'closed', 'intervals')


def validate(pairs, k, r, readings, e, witness, *, keep=True):
    """Check both raw positions, every wrapped answer and each available reading."""
    graph.validate(pairs, k, r, witness, True)
    values = [s[0] for s in witness[3]]
    missed = [i for i, (z, c) in enumerate(zip(values, readings, strict=True), 1)
              if c is not None and abs(z-c) > e]
    if keep and missed:
        raise ValueError('lost zero readings', missed)
    return max((abs(a-b) for a, b in pairwise(values)), default=ZERO), missed


def _through(c, x, y):
    """Add weights of two paths, preserving the stricter flag (and divide by c)."""
    return ((x[0]+y[0])/c, (x[1]+y[1])/c, x[2] or y[2])


def _strongest(rows):
    # These are NEGATIVE distances, so a larger constant is stronger.
    best = {}
    for a, b, s in rows:
        best[b] = max(best.get(b, (a, s)), (a, s))
    return tuple((a, b, s) for b, (a, s) in best.items())


def _bound(rows, e):
    return max((a-b*e, s) for a, b, s in rows)


def _external(zeros, r, readings):
    yield 0, ZERO, 0
    for z, c in zip(zeros, readings):
        for i in (-1, 1):
            yield i*z, r, 0
            if c is not None:
                yield i*z, i*c, 1


def _pairs(need, extra):
    for (i, a, b), (j, c, d) in combinations_with_replacement(extra, 2):
        t, s = need(i, j)
        yield paths.limit(t-a-c, b+d, s)


class Branch:
    """One combination of the circular intervals, before imposing a target."""

    def __init__(self, need, zeros, ext, start, maximum):
        self.need, self.zeros = need, zeros
        self.start, self.maximum = start, maximum
        self.via = {}
        for i in range(-max(zeros), max(zeros)+1):
            # Negative distance i → 0 with the last arc possibly new.
            self.via[i] = _strongest((t-a, b, s) for j, a, b in ext
                                     for t, s in (need(i, j),))
        self.edges = {(i, j): need(i, j)
                      for i, j in combinations_with_replacement(graph.EDGES, 2)}

    def first(self, sides):
        value = self.start
        for i, a, strict in sides:
            for c, n, s in self.via[i]:
                value = max(value, paths.limit(c-a, n, s or strict))
        for (i, a, s), (j, b, t) in combinations_with_replacement(sides, 2):
            u, v = self.edges[min(i, j), max(i, j)]
            if u > a+b or u == a+b and (s or t or v):
                return NEVER
        return value if admitted(value, self.maximum) else NEVER

    def project(self):
        """Pin both edge coordinates and use index 3 for the reading error."""
        yield -3, 0, -self.start[0], self.start[1]
        yield 3, 0, self.maximum, False
        for (i, j), (a, s) in self.edges.items():
            yield -i, -j, -a, s
        for i in graph.EDGES:
            for a, n, s in self.via[i]:
                yield -i, -3 if n else 0, -a, s

    def section(self, i, e, sides):
        """One coordinate, after inserting the edge rectangle."""
        def low(z):
            options = [self.need(z, z, 2), _bound(self.via[z], e)]
            for j, a, strict in sides:
                v, s = self.need(z, j)
                options.append((v-a, s or strict))
            return max(options)
        a, s = low(i)
        b, t = low(-i)
        return a, -b, not s, not t

    def distance(self, i, j):
        """Negative distance i → −j, allowing new arcs on either side of vertex 0."""
        a, s = self.need(i, j)
        return _strongest([(a, ZERO, s)] +
                          [_through(F(1), x, y) for x, y in product(self.via[i], self.via[j])])

    def reverse(self, i, j):
        """Test zⱼ−zᵢ ≥ q. A shortest forbidden cycle uses one or both new arcs."""
        direct = self.distance(i, -j)
        both = [_through(F(2), x, y) for x, y in product(self.distance(i, i),
                                                          self.distance(-j, -j))]
        return _strongest((*direct, *both))

    def smallest(self, e):
        """Retain the readings in R435's graph and count exact transition arcs."""
        end = {i: _bound(row, e) for i, row in self.via.items()}

        def need(i, j):
            a, s = end[i]
            b, t = end[j]
            return max(self.need(i, j), (a+b, s or t))

        initial = ordered._start(need, self.zeros, self.maximum/2)
        return ordered._costs(initial, self.zeros, self.maximum).start


def _branches(pairs, k, r, c, edges):
    zeros = tuple(range(3, 3+max(len(pairs), 1)))
    ext = tuple(_external(zeros, r, c))
    for opts in product(*(paths.components(q.step) for q in pairs)):
        need = graph.closure(pairs, k, opts, zeros, edges)
        if need is not None:
            start = max(ALWAYS, *_pairs(need, ext))
            if admitted(start, 2*r):
                yield Branch(need, zeros, ext, start, 2*r)


def _simple(c, r):
    """Maximum over the raw boxes. Each row means q ≤ −a+b ε."""
    def ends(x, sign):
        yield -r, ZERO, False
        if x is not None:
            yield -sign*x, F(1), False

    if len(c) < 2:
        yield ALWAYS, 0, 0, ((ZERO, ZERO, False),)
    for i, (x, y) in enumerate(pairwise(c), 1):
        for s in (-1, 1):
            yield ALWAYS, i, s, tuple(_through(F(1), u, v)
                                      for u, v in product(ends(x, -s), ends(y, s)))


def _arcs(parts):
    for p in parts:
        if len(p.zeros) == 1:
            yield p.start, 0, 0, ((ZERO, ZERO, False),)
        for n, (i, j) in enumerate(pairwise(p.zeros), 1):
            yield p.start, n, 1, p.reverse(i, j)
            yield p.start, n, -1, p.reverse(j, i)


def _peak(arcs, e):
    result = []
    for start, _, _, row in arcs:
        if admitted(start, e):
            v, s = _bound(row, e)
            result.append((-v, not s))
    return max(result, default=None)


def _needed(arcs, requirement, close, maximum):
    """First ε satisfying the cycle tests for an ordered tile or absolute answer."""
    t, strict = requirement
    if requirement == NEVER:
        return NEVER
    best = NEVER
    for start, _, _, row in arcs:
        cut = max(start, *(paths.limit(a+t, b, strict or (s and not close)) for a, b, s in row))
        if admitted(cut, maximum):
            best = min(best, cut)
    return best


class Proof:
    def __init__(self, pairs, k, r, readings, edges):
        self.maximum = 2*r
        self.count = len(pairs)
        self.parts = tuple(_branches(pairs, k, r, readings, edges))
        self.start = min((p.start for p in self.parts), default=NEVER)
        self.arcs = tuple(_arcs(self.parts))
        self.raw = tuple(_simple(readings, r))
        self.ordered = ordered.prepare(pairs, k, r, edges)
        self.limits = {}

    def reduce(self, requirement, mode):
        key = requirement, mode
        if key not in self.limits:
            arcs = self.raw if mode == 'intervals' else self.arcs
            self.limits[key] = max(self.start, _needed(arcs, requirement, mode == 'closed',
                                                       self.maximum))
        return self.limits[key]

    def onset(self, box=SQUARE, mode='readings'):
        if mode == 'readings':
            sides = tuple(graph.sides(box))
            return min((p.first(sides) for p in self.parts), default=NEVER)
        return self.reduce(ordered.onset(self.ordered, box), mode)

    def starts(self, target, mode):
        if mode != 'readings':
            cuts = ordered.starts(self.ordered, target, 'ordered')
            return {bits: v for bits, d in cuts.items() if (v := self.reduce(d, mode)) != NEVER}
        out = {}
        for box, bits in paths.absolute_cells(target):
            v = self.onset(box)
            if v != NEVER:
                out[bits] = min(v, out.get(bits, NEVER))
        return out

    def sections(self, e, box=SQUARE):
        sides = tuple(graph.sides(box))
        hit = [p for p in self.parts if admitted(p.first(sides), e)]
        if not hit:
            return None
        return tuple(graph.merged(p.section(i, e, sides) for p in hit)
                     for i in range(3, self.count+3))

    def changes(self, e):
        if not admitted(self.start, e):
            return None
        out = [[] for _ in range(max(0, self.count-1))]
        for p in self.parts:
            if admitted(p.start, e):
                for seq, (i, j) in zip(out, pairwise(p.zeros), strict=True):
                    a, s = _bound(p.reverse(j, i), e)
                    b, t = _bound(p.reverse(i, j), e)
                    seq.append((a, -b, not s, not t))
        return tuple(map(graph.merged, out))

    def lower(self, e):
        return min((p.smallest(e) for p in self.parts if admitted(p.start, e)), default=NEVER)

    def peak(self, e, mode='readings'):
        if not admitted(self.start, e):
            return None
        if mode == 'intervals':
            return _peak(self.raw, e)
        value, attained = _peak(self.arcs, e)
        return value, attained or mode == 'closed'

    def projected(self):
        return tuple(tuple(p.project()) for p in self.parts)

    def bands(self, e, mode='readings'):
        if not admitted(self.start, e):
            return
        if mode == 'readings':
            for p in self.parts:
                if admitted(p.start, e):
                    yield tuple((i, 0 if j == -3 else j, c+(e if j == -3 else 0), s)
                                for i, j, c, s in p.project() if abs(i) != 3)
        else:
            d, closed = self.peak(e, mode)
            for p in self.ordered:
                if p.start[0] < d or (p.start[0] == d and closed and not p.start[1]):
                    yield tuple((i, j, c+k*d, s or k > 0 and not closed)
                                for i, j, c, k, s in p.project())


@lru_cache(maxsize=256)
def prepare(pairs, k, r, readings, edges=SQUARE):
    return Proof(pairs, k, r, readings, edges)


def _where(span, start, rows, level, slope, strict, close):
    """For which ε in this span can a change reach or exceed level + slope ε?"""
    x, y, l, r = span
    a, b = max((x, not l), start), (-y, not r)
    for v, d, s in rows:
        c, n, flag = v+level, d-slope, strict or (s and not close)
        if n > 0:
            a = max(a, (c/n, flag))
        elif n < 0:
            b = max(b, (c/(-n), flag))
        elif c > 0 or c == 0 and flag:
            return None
    if a[0] < -b[0] or a[0] == -b[0] and not (a[1] or b[1]):
        return a[0], -b[0], not a[1], not b[1]
    return None


def check_profile(proof, pieces, simple=False):
    """Prove each proposed formula on its entire span, without locating intersections.

    Check that no graph can do better and that the named arc supplies
    equality (or only its limit). The excluded-end test covers ALL arcs.
    """
    arcs = proof.raw if simple else proof.arcs
    start = ALWAYS if simple else proof.start
    domain = () if start == NEVER else ((start[0], proof.maximum, not start[1], True),)
    spans = [s for s, _, _, _ in pieces]
    assert graph.merged(spans) == domain
    for x, y in pairwise(spans):
        assert x[1] == y[0] and x[3] != y[2]
    for s, (a, b, open_end), transition, sign in pieces:
        assert s[0] < s[1] or s[0] == s[1] and s[2] and s[3]
        hit = []
        for onset, i, direction, rows in arcs:
            assert not _where(s, onset, rows, a, b, not open_end, False), (s, a, b, i, rows)
            if i == transition and direction == sign:
                region = _where(s, onset, rows, a, b, False, open_end)
                if region:
                    hit.append(region)
        assert graph.merged(hit) == (s,), (hit, s, a, b, open_end, transition, sign)
