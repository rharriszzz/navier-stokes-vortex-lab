"""R434 cross-check from raw steps, signed shortest paths and absolute marks.

There is one vertex for each sign of every variable. External constraints
on m, p and the zero radius enter through vertex 0. We never project an
observation or build calibration regions. A cut is (value, strict), with
False for an included lower limit.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import chain, combinations_with_replacement, product
from math import lcm

from tests import ring_lag_mismatch_oracle as old

H, ZERO, ALWAYS, NEVER, SQUARE = old.H, old.ZERO, old.ALWAYS, old.NEVER, old.SQUARE
raw = old.raw
EDGES = (-2, -1, 1, 2)


def validate(pairs, k, rho, witness, separate):
    m, p, z, assignments = witness
    if not (0 <= rho <= H and ((z is None) == separate)
            and (separate or abs(z) <= rho)):
        raise ValueError('wrong zero')
    steps = []
    for obs, (pos, x, y, plus, minus) in zip(pairs, assignments, strict=True):
        if (not (obs.plus[0] <= plus <= obs.plus[1] and obs.minus[0] <= minus <= obs.minus[1])
                or abs(pos) > rho or not separate and z != pos or (plus-pos, pos-minus) != (x, y)):
            raise ValueError('raw positions disagree', obs, witness)
        steps.append((x, y))
    old.validate([s.step for s in pairs], m, p, k, steps)


def closure(pairs, k, options, zeros, edges):
    """D[i,j] bounds v[j]−v[i]. Encode strictness as one subtracted unit.

    All ordinary lengths are even integers in the chosen scale. An odd
    path length marks *at least* one strict inequality. The empty walk is
    weak. A strict cycle of length zero is therefore rejected.
    """
    scale = 2*lcm(k.denominator, H.denominator,
                  *(x.denominator for s in pairs for x in (*s.plus, *s.minus)),
                  *(x.denominator for t in chain(edges, *(a[1:] for a in options)) for x in t[:2]))
    n = max(zeros)+2*len(options)
    size = 2*n+1
    d = [[None]*size for _ in range(size)]
    for i in range(size):
        d[i][i] = 0

    def bound(i, j, c=ZERO, strict=False):
        # v[i]−v[j] ≤ c also means v[−j]−v[−i] ≤ c.
        w = c.numerator*(scale//c.denominator)-strict
        if d[j][i] is None or w < d[j][i]:
            d[j][i] = d[-i][-j] = w

    def interval(i, t):
        a, b, l, r = t
        bound(0, i, -a, not l)
        bound(i, 0, b, not r)

    def relation(edge, amount, resolved):
        if resolved:
            bound(edge, amount, strict=True)
        else:
            bound(amount, edge)

    interval(1, edges[0])
    interval(2, edges[1])
    for z in zeros:
        interval(z, (-H, H, True, True))
    for i, (pair, ((side, fwd, back), a, b)) in enumerate(zip(pairs, options, strict=True)):
        z = zeros[i] if len(zeros) > 1 else zeros[0]
        x = max(zeros)+2*i+1
        y = x+1
        interval(x, a)
        interval(y, b)
        relation(1+side, x, fwd)
        relation(1, y, back)
        bound(x, y, k)
        bound(y, x, k)
        bound(x, -z, pair.plus[1])
        bound(-z, x, -pair.plus[0])
        bound(z, y, pair.minus[1])
        bound(y, z, -pair.minus[0])

    for t, row in enumerate(d):
        onward = [(j, w) for j, w in enumerate(row) if w is not None]
        for u in d:
            v = u[t]
            if v is not None:
                for j, w in onward:
                    c = v+w+(v & w & 1)
                    if u[j] is None or c < u[j]:
                        u[j] = c
        if any(d[i][i] < 0 for i in range(size)):
            return None

    # Terms below are lower requirements, hence the minus sign.
    def requirement(i, j, factor=1):
        c = d[i][-j]
        return -F(c+(c & 1), scale*factor), bool(c & 1)

    return requirement


def sides(box):
    """Extra upper bounds on signed variables in the target rectangle."""
    for i, (a, b, left, right) in enumerate(box, 1):
        yield -i, -a, not left
        yield i, b, not right


class Branch:
    def __init__(self, need, zeros):
        q = (*zeros, *(-z for z in zeros))
        self.cost = {(i, j): need(i, j) for i, j in combinations_with_replacement(EDGES, 2)}
        self.one = {i: max(need(i, z) for z in q) for i in EDGES}
        self.start = max(ALWAYS, *(need(i, j, 2) for i, j in combinations_with_replacement(q, 2)))
        # Upper support for the *opposite* sign, stored negated.
        self.fixed = {i: need(i, i, 2) for i in EDGES}
        self.zero = {z: (need(z, z, 2), {i: need(i, z) for i in EDGES}) for z in (-3, 3)}

    def onset(self, bounds):
        """All simple cycles using any new edges through 0 use at most two."""
        best = self.start
        for i, b, s in bounds:
            t, strict = self.one[i]
            best = max(best, (t-b, s or strict))
        for (i, a, s), (j, b, r) in combinations_with_replacement(bounds, 2):
            t, strict = self.cost[min(i, j), max(i, j)]
            if a+b < t or a+b == t and (strict or s or r):
                return NEVER
        return old.normalize(best)

    def span(self, bounds):
        """Exact z projection. Each side uses a shortest path between opposite signs."""
        def end(z):
            const, linear = self.zero[z]
            return max([const]+[(linear[i][0]-b, s or linear[i][1]) for i, b, s in bounds])

        a, s = end(3)
        b, t = end(-3)
        return a, -b, not s, not t

    def marginal(self, i, b, s, close):
        """At feasible ρ the infimum of v[i] is max(fixed, one−ρ)."""
        const, strict = self.fixed[i]
        if b < const or b == const and (s or (strict and not close)):
            return NEVER
        linear, strict = self.one[i]
        return old.normalize(max(self.start, (linear-b, s or (strict and not close))))


@lru_cache(maxsize=512)
def prepare(pairs, k, separate=False, edges=SQUARE):
    zeros = tuple(range(3, 3+max(1, len(pairs)))) if separate else (3,)
    parts = []
    for options in product(*(old.components(s.step) for s in pairs)):
        need = closure(pairs, k, options, zeros, edges)
        if need is not None:
            parts.append(Branch(need, zeros))
    return tuple(parts)


def onset(parts, box=SQUARE, mode='shared'):
    bounds = tuple(sides(box))
    if mode in ('tight', 'closed'):
        return max(min((p.marginal(*test, mode == 'closed') for p in parts), default=NEVER)
                   for test in bounds)
    return min((p.onset(bounds) for p in parts), default=NEVER)


def merged(spans):
    result = []
    for a, b, l, r in sorted(spans, key=lambda s: (s[0], not s[2])):
        if not result or a > result[-1][1] or a == result[-1][1] and not (l or result[-1][3]):
            result.append((a, b, l, r))
        else:
            x, y, s, t = result[-1]
            if b > y or b == y and r:
                result[-1] = x, b, s, r
    return tuple(result)


def ranges(parts, box=SQUARE):
    bounds = tuple(sides(box))
    return merged(p.span(bounds) for p in parts if p.onset(bounds) != NEVER)


def starts(parts, target, mode):
    """First occurrence of each distinct answer on the raw absolute mark cells."""
    first = {}
    for box, answer in old.absolute_cells(target):
        start = onset(parts, box, mode)
        if start != NEVER:
            first[answer] = min(first.get(answer, NEVER), start)
    return first


def _lower(i, j, cut):
    return -i, -j, -cut[0], cut[1]


def projected(parts, separate):
    """Pin ±m, ±p and either ±z or the one common radius in the path graph.

    A cycle through zero with two inserted bounds is enough. Repeating
    the same bound also tests a cycle involving only one new arc.
    """
    for part in parts:
        rows = [_lower(i, j, t) for (i, j), t in part.cost.items()]
        if separate:
            rows.extend(((3, 0, H, False), _lower(3, 0, part.start)))
            rows.extend(_lower(i, 3, t) for i, t in part.one.items())
        else:
            for z, (constant, section) in part.zero.items():
                rows.append(_lower(z, 0, constant))
                rows.extend(_lower(i, z, t) for i, t in section.items())
        yield tuple(rows)


def edge_sets(parts, mode, rho):
    """Independent m,p inequalities for one radius, including both controls."""
    available = [p for p in parts if old.admitted(p.start, rho)]

    def moved(t):
        return t[0]-rho, t[1]

    if mode in ('tight', 'closed'):
        if available:
            def bound(i):
                c, s = min(max(p.fixed[i], moved(p.one[i])) for p in available)
                return c, s and mode == 'tight'

            yield tuple(_lower(i, 0, bound(i)) for i in EDGES)
    else:
        for p in available:
            yield (*(_lower(i, j, t) for (i, j), t in p.cost.items()),
                   *(_lower(i, 0, moved(t)) for i, t in p.one.items()))


def _matrix(region):
    """Close a conjunction on at most three variables, with strictness in the low bit."""
    d = [[None]*7 for _ in range(7)]
    for i in range(7):
        d[i][i] = 0
    for i, j, w in region:
        if d[-i][j] is None or w < d[-i][j]:
            d[-i][j] = d[-j][i] = w
    for i, row in enumerate(d):
        for a in d:
            u = a[i]
            if u is not None:
                for j, v in enumerate(row):
                    if v is not None:
                        b = u+v+(u & v & 1)
                        if a[j] is None or b < a[j]:
                            a[j] = b
    return None if any(d[i][i] < 0 for i in range(7)) else d


def _implied(d, i, j, w):
    """A direct path or the two individual axis bounds can prove containment."""
    if d[-i][j] is not None and d[-i][j] <= w:
        return True
    a, b = d[-i][i], d[-j][j]
    if a is None or b is None:
        return False
    return a+b+(a & b & 1) <= w+w+(w & 1)


def _uncovered(region, alternatives):
    """Decide region minus a union, splitting by the first failed inequality."""
    d = _matrix(region)
    if d is None:
        return False
    cuts = []
    for other in alternatives:
        remaining = tuple(row for row in other if not _implied(d, *row))
        if not remaining:
            return False
        if _matrix(region+remaining) is not None:
            cuts.append(remaining)
    if not cuts:
        return True
    cuts.sort(key=len)
    for i, j, w in cuts[0]:
        if _uncovered((*region, (-i, -j, -w-1)), cuts[1:]):
            return True
        # Require this row in every subsequent child. This avoids enumerating
        # the same excluded point on every subset of faces it violates.
        region = (*region, (i, j, w))
    return False


def equal(left, right):
    """Exact inclusion in both directions. All open faces are kept."""
    left, right = tuple(left), tuple(right)
    unit = 2*lcm(*(c.denominator for s in left+right for _, _, c, _ in s))

    def scaled(regions):
        return tuple(dict.fromkeys(tuple((i, j, c.numerator*(unit//c.denominator)-s)
                                         for i, j, c, s in rows) for rows in regions))

    a, b = scaled(left), scaled(right)
    return not (any(_uncovered(region, b) for region in a)
                or any(_uncovered(region, a) for region in b))
