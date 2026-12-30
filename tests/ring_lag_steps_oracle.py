"""R432. Direct tests on true coordinates. No production intervals or decisions.

Work first on the finite weak orders of six magnitude endpoints. For
specific histories, use their own exact cuts. Read the target on the
R426 absolute mark cycles with the R427 center and true-bound cells.
"""
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import combinations_with_replacement, pairwise, product

from tests import ring_lag_plan_cycles as absolute

H = F(2, 5)
D = 2*H
DIRECTIONS = ('negative', 'unresolved', 'positive')
PAIRS = tuple(product(DIRECTIONS, repeat=2))
graph = absolute.graph


def distance(x, y):
    return min(abs(x-y), D-abs(x-y))


def direction(x, m, p):
    if x == H:
        x = -H
    return DIRECTIONS[(x > p)-(x < -m)+1]


def probes(cuts):
    """Every weak order of two variables against a sorted list of constants."""
    levels = sorted(set(cuts))
    values = levels+[(l+r)/2 for l, r in pairwise(levels)]
    yield from product(values, repeat=2)
    for l, r in pairwise(levels):
        a, b = (3*l+r)/4, (l+3*r)/4
        yield a, b
        yield b, a


def cuts_of(step):
    cuts = {F(0), H, F(step.lo), F(step.hi)}
    for sign, obs in ((1, step.forward), (-1, step.backward)):
        for end in (obs.ell-obs.eta, obs.ell+obs.eta):
            for shift in (-D, 0, D):
                point = sign*end+shift
                if 0 <= point <= H:
                    cuts.add(point)
    return cuts


def pieces(cuts):
    for lo, hi in pairwise(sorted(cuts)):
        yield lo, lo
        yield lo, hi
    yield H, H


def x_sets(step, edges=None):
    """Check each true step against both raw answers at contacts and in open gaps."""
    cuts = cuts_of(step)
    if edges is not None:
        cuts.update(edges)
    rows = [], [], []
    for lo, hi in pieces(cuts):
        x = (lo+hi)/2
        if not step.lo <= x <= step.hi:
            continue
        ok = []
        for t, obs in ((x, step.forward), (-x, step.backward)):
            ok.append(distance(t, obs.ell) <= obs.eta
                      and (edges is None or direction(t, *edges) == obs.direction))
        for found, hit in zip(rows, (*ok, all(ok)), strict=True):
            if not hit:
                continue
            start, left = lo, lo == hi
            if found and found[-1][1] == lo and (left or found[-1][3]):
                start, _, left, _ = found.pop()
            found.append((start, hi, left, lo == hi))
    return tuple(tuple(r) for r in rows)


def spans_on_axis(n):
    """Empty, one closed interval, or the complement of one open gap in [0,n]."""
    yield (), -F(n, 2), F(0)
    for x, y in combinations_with_replacement(range(n+1), 2):
        mid, radius = F(x+y, 2), F(y-x, 2)
        yield (x, y), mid, radius
        if x < y:
            yield (x, y), mid-n, n-radius


def rank_cases(*, grid=None):
    """Use every interior cut for weak orders, or the entire specified grid."""
    for n in (range(1, 8) if grid is None else (grid,)):
        nodes = range(n+1)
        interior = set(nodes[1:-1]) if grid is None else set()
        choices = list(spans_on_axis(n))
        for lo, hi in combinations_with_replacement(nodes, 2):
            for (x, c, r), (y, d, t) in product(choices, repeat=2):
                if not interior.issubset((lo, hi, *x, *y)):
                    continue
                # Physical coordinates are ticks/scale. Endpoints are 8 ticks apart.
                # Map either raw reading at +h to -h.
                yield n, (lo*8, hi*8, int(8*c) if c != n else -8*n, int(8*r),
                          int(-8*d), int(8*t))


def lattice(n):
    """Two ordered values in a gap need one probe before, between and after."""
    vals = range(0, 8*n+1, 4)
    return tuple(product(vals, repeat=2))+tuple(
        pair for t in range(0, 8*n, 8) for pair in ((t+2, t+6), (t+6, t+2)))


@cache
def directions(n):
    """One bit per exact x or representative in a gap, including x = h."""
    h = 8*n
    out = []
    for m, p in lattice(n):
        rows = [[0]*3 for _ in range(2)]
        for x in range(h+1):
            for row, t in zip(rows, (x if x < h else -h, -x), strict=True):
                row[1+(t > p)-(t < -m)] |= 1 << x
        out.append(tuple((i, j, u, v) for i, u in enumerate(rows[0]) if u
                         for j, v in enumerate(rows[1]) if v))
    return tuple(out)


def raw(n, fields):
    """Compare every possible magnitude by integer circular distance and direction."""
    a, b, c, r, d, t = fields
    pos = neg = 0
    for x in range(a, b+1):
        if min(abs(x-c), 16*n-abs(x-c)) <= r:
            pos |= 1 << x
        if min(abs(-x-d), 16*n-abs(-x-d)) <= t:
            neg |= 1 << x
    paired, separate = [0]*9, [0]*9
    for i, probes_at_edge in enumerate(directions(n)):
        for j, k, u, v in probes_at_edge:
            if u & pos and v & neg:
                separate[3*j+k] |= 1 << i
                if u & v & pos & neg:
                    paired[3*j+k] |= 1 << i
    return (pos, neg, pos & neg), tuple(paired), tuple(separate)


@lru_cache(maxsize=4096)
def target_cells(a, b, nu, ell, eta):
    """Cut the *absolute* assignments at the observed arc before testing either edge."""
    scale, u, v, bound = graph.scaled(a, b, nu)
    unit = 5*scale
    stops = sorted({t+j for t in (ell-eta, ell+eta) for j in (-D, 0, D)} | {F(0)})
    accepted = []
    for atom in absolute.atoms(scale, u, v, bound):
        lo, hi = F(atom.lo, unit), F(atom.hi, unit)
        tests = [(lo, hi)]
        if not atom.point:
            inner = [t for t in stops if lo < t < hi]
            tests = list(pairwise([lo, *inner, hi]))+[(t, t) for t in inner]
        for x, y in tests:
            if distance((x+y)/2, ell) <= eta:
                accepted.append((x, y, atom.first, atom.second))
    return tuple(accepted)


def target_cuts(target):
    t = target
    return {F(0), H} | {abs(x) for cell in target_cells(t.a, t.b, t.nu, t.ell, t.eta)
                         for x in cell[:2]}


def truth(target, minus, plus):
    """Visit true coordinates on each explanation, preserving joint assignment bits."""
    t = target
    first = second = 0
    possible = False
    for lo, hi, left, right in target_cells(t.a, t.b, t.nu, t.ell, t.eta):
        if lo == hi:
            hit = direction(lo, minus, plus) == t.direction
        elif t.direction == 'negative':
            hit = lo < -minus
        elif t.direction == 'positive':
            hit = hi > plus
        else:
            hit = lo < plus and hi > -minus
        if hit:
            possible = True
            first |= left
            second |= right
    return graph.pack(first & second) if possible else None


def inside(span, x):
    a, b, l, r = span
    return (a < x or l and a == x) and (x < b or r and b == x)


def accepts(zone, m, p):
    u, v, op = zone
    order = {'free': True, 'm<p': m < p, 'p<m': p < m}
    return inside(u, m) and inside(v, p) and order[op]


def decode(bits):
    return None if bits is None else tuple(graph.unpack(bits, key) for key in ('none', 'lower', 'two', 'all'))


class Grid:
    """Refine one history lattice by a target's own absolute mark and reading cuts."""

    def __init__(self, n, target):
        nodes = [i*H/n for i in range(n+1)]
        self.cuts = set(nodes) | target_cuts(target)
        self.points = tuple(probes(self.cuts))
        self.axes = {}
        self.relations = {'free': (1 << len(self.points))-1, 'm<p': 0, 'p<m': 0}
        self.target = {}
        self.lifts = [0]*len(lattice(n))

        def position(m, p):
            # Use all three relative orders inside a common gap.
            def rank(x):
                i = x*n/H
                return 2*int(i)+int(i.denominator != 1)

            return rank(m), rank(p), (m > p)-(m < p)

        index = {position(F(m, 20*n), F(p, 20*n)): i for i, (m, p) in enumerate(lattice(n))}
        if len(index) != len(self.lifts):
            raise ValueError('repeated order')
        for i, (m, p) in enumerate(self.points):
            bit = 1 << i
            if m != p:
                self.relations['m<p' if m < p else 'p<m'] |= bit
            self.lifts[index[position(m, p)]] |= bit
            answer = truth(target, m, p)
            self.target[answer] = self.target.get(answer, 0) | bit
        if not all(self.lifts):
            raise ValueError('lost edge order')

    def lift(self, bits):
        return sum(x for i, x in enumerate(self.lifts) if bits & (1 << i))

    def bitmap(self, z):
        found = self.relations[z[2]]
        for i, span in enumerate(z[:2]):
            if span[0] not in self.cuts or span[1] not in self.cuts:
                raise ValueError('cut not in the absolute arrangement', z)
            if (i, span) not in self.axes:
                self.axes[i, span] = sum(1 << j for j, point in enumerate(self.points)
                                         if inside(span, point[i]))
            found &= self.axes[i, span]
        if not found:
            raise ValueError('empty region in grid', z)
        return found
