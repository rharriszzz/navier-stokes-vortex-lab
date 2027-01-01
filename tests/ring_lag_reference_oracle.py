"""R438 independent proofs on raw endpoint inequalities.

Keep a vertex for each sign of m, p, the single u, every indicated
zero, and both step sizes at every check. No local projections, motion
lines, target tiles or band constraints are read from the solver.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, pairwise, product
from math import lcm

from tests import ring_lag_readings_oracle as prior
from tests import ring_lag_zero_oracle as graph

paths, raw = graph.old, graph.raw
H, ZERO, ALWAYS, NEVER, SQUARE = graph.H, graph.ZERO, graph.ALWAYS, graph.NEVER, graph.SQUARE
admitted, check_profile = paths.admitted, prior.check_profile
MODES = ('fixed', 'scale')
U = 3
BUDGET = ((0, ZERO, 0), (U, ZERO, 1), (-U, ZERO, 1))


def validate(h, k, r, c, e, b, mode, witness, *, origin=ZERO):
    """Read back both endpoint scales, steps, signed changes and correction window."""
    m, p, u, steps, indicated = witness
    if not (mode in MODES and 0 <= r <= H and 0 <= e <= 2*r and abs(u) <= b <= 2*r):
        raise ValueError('invalid correction or allowance')
    paths.validate([v.step for v in h], m, p, k, [(x, y) for _, x, y, *_ in steps])
    lo, hi = -2*r, 2*r
    for obs, reading, (z, x, y, plus, minus), (w, a, d) in zip(h, c, steps, indicated, strict=True):
        if not (obs.plus[0] <= a <= obs.plus[1] and obs.minus[0] <= d <= obs.minus[1]
                and (a-w, w-d) == (plus-z, z-minus) == (x, y) and abs(z-origin) <= r):
            raise ValueError('step or endpoints disagree')
        if reading is not None and (abs(reading-origin) > r or abs(z-u-reading) > e):
            raise ValueError('wrong zero indication')
        if mode == 'scale':
            if plus-a != u or minus-d != u:
                raise ValueError('lost an endpoint correction')
            lo, hi = max(lo, origin-r-w), min(hi, origin+r-w)
        else:
            if (a, d) != (plus, minus):
                raise ValueError('changed fixed positions')
            if reading is not None:
                lo, hi = max(lo, z-reading-e), min(hi, z-reading+e)
    changes = [t[0]-s[0] for s, t in pairwise(steps)]
    if not (lo <= u <= hi and changes == [t[0]-s[0] for s, t in pairwise(indicated)]):
        raise ValueError('signed motion or correction')
    return max(map(abs, changes), default=ZERO), lo, hi, max(ZERO, lo, -hi)


def _arcs(h, k, r, c, e, mode, edges, options, origin):
    """Upper bounds on sums of signed vertices. Use raw reading components."""
    def interval(i, t):
        return (-i, 0, -t[0], not t[2]), (i, 0, t[1], not t[3])

    def band(i, v, resolved):
        return (i, -v, ZERO, True) if resolved else (v, -i, ZERO, False)

    for j, t in enumerate(edges, 1):
        yield from interval(j, t)
    for s in (-1, 1):
        yield s*U, 0, 2*r, False
    if not h:
        yield from interval(4, (origin, origin, True, True))  # unused placeholder
    offset = len(h)+4
    for n, (pair, reading, ((side, fwd, back), a, d)) in enumerate(zip(h, c, options, strict=True)):
        w, x, y = n+4, offset+2*n, offset+2*n+1
        for s in (-1, 1):
            yield s*w, s*U if mode == 'scale' else 0, r+s*origin, False
            if reading is not None:
                yield s*w, 0 if mode == 'scale' else -s*U, e+s*reading, False
        yield from interval(x, a)
        yield from interval(y, d)
        yield band(1+side, x, fwd)
        yield band(1, y, back)
        yield x, -y, k, False
        yield y, -x, k, False
        yield x, w, pair.plus[1], False
        yield -x, -w, -pair.plus[0], False
        yield w, -y, pair.minus[1], False
        yield -w, y, -pair.minus[0], False


def closure(arcs):
    """Shortest paths on signed vertices. Odd lengths mark excluded contact."""
    data = tuple(arcs)
    unit = 2*lcm(*(v.denominator for i, j, v, s in data))
    n = max(abs(q) for a in data for q in a[:2])
    size = 2*n+1
    d = [[None]*size for _ in range(size)]
    for i, row in enumerate(d):
        row[i] = 0
    for i, j, v, s in data:
        w = v.numerator*(unit//v.denominator)-s
        if d[-i][j] is None or w < d[-i][j]:
            d[-i][j] = d[-j][i] = w
    for t, row in enumerate(d):
        nexts = [(j, v) for j, v in enumerate(row) if v is not None]
        for q in d:
            u = q[t]
            if u is not None:
                for j, v in nexts:
                    w = u+v+(u & v & 1)
                    if q[j] is None or w < q[j]:
                        q[j] = w
        if any(q[i] < 0 for i, q in enumerate(d)):
            return None

    @lru_cache(maxsize=None)
    def need(i, j, factor=1):
        w = d[i][-j]
        return -F(w+(w & 1), unit*factor), bool(w & 1)
    return need


class Branch(prior.Branch):
    def __init__(self, need, zeros, maximum, origin):
        start = max(ALWAYS, *prior._pairs(need, BUDGET))
        super().__init__(need, zeros, BUDGET, start, maximum)
        self.wide = abs(origin)+3*maximum/2

    def adjusted(self, b, sides=()):
        """Close under all new arcs incident on 0 for this band and β."""
        @lru_cache(maxsize=None)
        def back(i):
            best = prior._bound(self.via[i], b)
            for j, a, t in sides:
                c, s = self.need(i, j)
                best = max(best, (c-a, s or t))
            return best

        def need(i, j):
            a, s = back(i)
            c, t = back(j)
            return max(self.need(i, j), (a+c, s or t))
        return need

    def physical(self, b, sides):
        """Test both signs of w+u, using direct walks and the reflected double walk."""
        need = self.adjusted(b, sides)

        def lower(i, j):
            a, s = need(i, i)
            c, t = need(j, j)
            return max(need(i, j), ((a+c)/2, s or t))

        for w in self.zeros:
            a, s = lower(w, U)
            d, t = lower(-w, -U)
            yield a, -d, not s, not t

    def smallest(self, b):
        # Count occurrences of signed transition arcs. The graph is in w.
        # Restricting w to the physical radius here would change the result.
        d = prior.ordered._start(self.adjusted(b), self.zeros, self.wide)
        return prior.ordered._costs(d, self.zeros, self.maximum).start


class Proof(prior.Proof):
    def __init__(self, h, k, r, c, e, mode, edges, origin):
        self.maximum = 2*r
        self.count = len(h)
        self.mode = mode
        self.zeros = tuple(range(4, 4+max(1, self.count)))
        self.parts = tuple(Branch(need, self.zeros, self.maximum, origin)
                           for opts in product(*(paths.components(q.step) for q in h))
                           if (need := closure(_arcs(h, k, r, c, e, mode, edges, opts, origin))))
        self.start = min((p.start for p in self.parts), default=NEVER)
        self.arcs = tuple(prior._arcs(self.parts))

    # Many reader selections reuse the same calibration and target.
    # Cache only exact answers, leaving the printed values unchecked
    # until the caller compares them with the graph.
    @lru_cache(maxsize=512)
    def starts(self, target):
        return super().starts(target, 'readings')

    @lru_cache(maxsize=2048)
    def onset(self, box=SQUARE, mode='readings'):
        return super().onset(box, mode)

    @lru_cache(maxsize=512)
    def peak(self, b):
        return super().peak(b)

    @lru_cache(maxsize=512)
    def changes(self, b):
        return super().changes(b)

    @lru_cache(maxsize=512)
    def lower(self, b):
        return super().lower(b)

    def joint(self):
        """Pin both signs of all three coordinates. Test cycles through 0."""
        pins = tuple(range(-3, 4))
        for part in self.parts:
            yield tuple((-i, -j, -a, s) for i, j in combinations_with_replacement(pins, 2)
                        for a, s in (part.need(i, j),))

    @lru_cache(maxsize=1024)
    def offsets(self, b, box=SQUARE):
        sides = tuple(graph.sides(box))
        return graph.merged(q.section(U, b, sides) for q in self.parts if admitted(q.first(sides), b))

    @lru_cache(maxsize=1024)
    def sections(self, b, box=SQUARE, *, relative=False):
        sides = tuple(graph.sides(box))
        hit = [q for q in self.parts if admitted(q.first(sides), b)]
        if not hit:
            return None
        if not self.count:
            return ()
        if relative or self.mode == 'fixed':
            return tuple(graph.merged(q.section(i, b, sides) for q in hit) for i in self.zeros)
        return tuple(graph.merged(group) for group in
                     zip(*(q.physical(b, sides) for q in hit), strict=True))


@lru_cache(maxsize=1024)
def prepare(h, k, r, c, e, mode, edges=SQUARE, origin=ZERO):
    assert mode in MODES
    return Proof(h, k, F(r), c, F(e), mode, edges, F(origin))
