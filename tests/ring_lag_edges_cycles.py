"""R431. Independent calculation from absolute mark indices and directed cycles.

Retain the R426 joint assignments, the R427 shift arrangement and the
R430 circular runs. Work in exact integer multiples of 1/(5*scale) µm.
No production intervals, rank files or saved answers enter the decisions.
"""
from collections import Counter
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import pairwise, product
from math import lcm

from tests import ring_lag_report_cycles as previous

graph, prior = previous.graph, previous.prior
H, D = previous.H, previous.D
DIRECTIONS = previous.DIRECTIONS


def parameters():
    """Effective cuts for each category. The other resolved edge is immaterial."""
    for a, b in prior.centers():
        levels = prior.bounds(a, b)
        for m, p in product(levels, repeat=2):
            yield a, b, max(m, p), m, p, 'unresolved'
        for v in levels:
            for t in graph.interleave(sorted(set(levels[::2]) | {v})):
                if t < v:
                    yield a, b, v, t, H, 'negative'
                    yield a, b, v, H, t, 'positive'


def split(atoms, cuts):
    """Subdivide open cells only. Keep both sides' bits on each new contact."""
    for x in atoms:
        lo = x.lo
        for cut in cuts:
            if lo < cut < x.hi:
                yield x._replace(lo=lo, hi=cut)
                yield x._replace(lo=cut, hi=cut)
                lo = cut
        yield x._replace(lo=lo)


@lru_cache(maxsize=512)
def cells(a, b, nu, minus, plus, direction):
    scale, u, v, bound, m, p = graph.scaled(a, b, nu, minus, plus)
    selected = []
    for x in split(prior.atoms(scale, u, v, bound), (-m, p)):
        sign = (x.lo+x.hi > 2*p) - (x.lo+x.hi < -2*m)
        if DIRECTIONS[sign+1] == direction:
            selected.append(x)
    return 5*scale, tuple(selected)


def answer(a, b, nu, minus, plus, direction, ell, eta):
    unit, atoms = cells(a, b, nu, minus, plus, direction)
    first = second = 0
    hit = False
    for x in atoms:
        for shift in (-D, 0, D):
            center = (ell+shift)*unit
            radius = eta*unit
            gap = max(x.lo-center, center-x.hi)
            if gap < radius or x.point and gap == radius:
                hit = True
                first |= x.first
                second |= x.second
                break
    return graph.pack(first & second) if hit else None


@cache
def profiles():
    """Cover all attainable 28-bit profiles per direction, preferring unequal edges."""
    points, counts = {}, Counter()
    for setting in parameters():
        unit, atoms = cells(*setting)
        n = len(atoms)
        if not n:
            raise ValueError('empty category', setting)
        counts[setting[-1]] += 1
        counts['cells'] += n
        counts['contacts'] += sum(x.point for x in atoms)
        counts['pairs'] += n*n
        counts['blocks'] += n*(n-1)+1
        counts['split'] += (n-1)*(n-2)//2
        for i, j, bits in previous.blocks(atoms):
            key = setting[-1], bits
            if key not in points or points[key][3] == points[key][4] and setting[3] != setting[4]:
                point = *setting, *previous.arc(unit, atoms, i, j)
                if answer(*point) != bits:
                    raise ValueError('rank representative', point)
                points[key] = point
    return points, counts


def cases_text():
    data = ['a\tb\tnu\tminus\tplus\tdirection\tell\teta']
    data.extend('\t'.join(map(str, point)) for point in profiles()[0].values())
    return '\n'.join(data)+'\n'


def radii(setting):
    """Visit all contacts of reading endpoints and seam crossings, plus every gap."""
    unit, atoms = cells(*setting)
    cuts = {t for x in atoms for t in x[:2]}
    period = 4*unit//5
    events = {0, period}
    for x in cuts:
        events.add(period-2*abs(x))
        events.update((x-y) % period for y in cuts)
    return graph.interleave(sorted(F(x, 2*unit) for x in events))


def sweep(setting, eta):
    """Test every reading contact and gap by distance to each absolute mark cell."""
    unit, atoms = cells(*setting)
    scale = lcm(unit, F(eta).denominator)
    factor = scale//unit
    period = 4*scale//5
    half = period//2
    radius = int(eta*scale)
    cuts = {-half, half}
    tests = []
    for x in atoms:
        u, v = x.lo*factor, x.hi*factor
        cuts.add((u-radius+half) % period-half)
        cuts.add((v+radius+half) % period-half)
        # An open cell requires strictly positive overlap with its interior.
        tests.append((2*u, 2*v, 2*radius-int(not x.point), x.first, x.second))

    def value(t):
        active = False
        first = second = 0
        for u, v, limit, a, b in tests:
            gap = min(max(u-t, t-v), t+2*period-v, u+2*period-t)
            if gap <= limit:
                active = True
                first |= a
                second |= b
        return graph.pack(first & second) if active else None

    pieces = []
    for x, y in pairwise(sorted(cuts)):
        for lo, hi, point in ((x, x, True), (x, y, False)):
            bits = value(lo+hi)
            left = point
            if pieces and pieces[-1][-1] == bits:
                lo, _, left, _, _ = pieces.pop()
            pieces.append((lo, hi, left, point, bits))
    return tuple((F(lo, scale), F(hi, scale), l, r, m) for lo, hi, l, r, m in pieces)


def arc_orders(a, b, nu):
    """All weak orders of a closed arc's two ends relative to the absolute cells.

    Use quarter points for distinct ends inside one open cell. They may
    occur in either order. The equality case has two possible lengths.
    """
    scale, u, v, bound = graph.scaled(a, b, nu)
    unit = 20*scale
    half = 8*scale
    atoms = [x._replace(lo=4*x.lo, hi=4*x.hi) for x in prior.atoms(scale, u, v, bound)]
    cuts = sorted({-half, half} | {k for x in atoms for k in x[:2]})
    ends = [t for x, y in pairwise(cuts) for t in (x, (x+y)//2)]

    def arcs():
        yield -half, half   # the complete circle
        for x, y in product(ends, repeat=2):
            yield x, y
        for x, y in pairwise(cuts):
            l, r = (3*x+y)//4, (x+3*y)//4
            yield l, r
            yield r, l

    for start, end in arcs():
        hi = end if start <= end else end+2*half
        ell = F((start+hi+2*half) % (4*half)-2*half, 2*unit)
        eta = F(hi-start, 2*unit)
        pieces = []
        for x in split(atoms, sorted({start, end})):
            mid = x.lo+x.hi
            if any(2*start <= mid+k <= 2*hi for k in (-4*half, 0, 4*half)):
                pieces.append(x)
        yield unit, ell, eta, tuple(pieces)


# An extra bit distinguishes possible calibration from an empty matching list.
VALID = 1 << len(graph.OPTIONS)


def _front(neg, pos, zero, has_zero):
    """All prefix pairs at which a new match enters the unresolved category.

    Rank 2k means the contact at k. Rank 2k+1 means immediately above k.
    Only add a bit if neither of the two predecessor pairs already has it.
    """
    def prefixes(side):
        x, y = zero
        yield 0, x, y
        for cell in side:
            x |= cell.first
            y |= cell.second
            rank = 2*min(abs(cell.lo), abs(cell.hi))+int(not cell.point)
            yield rank, x, y

    result = {}
    columns = list(prefixes(pos))
    previous_row = [0]*len(columns)
    for m, first, second in prefixes(neg):
        left = 0
        for j, (p, x, y) in enumerate(columns):
            bits = VALID | graph.pack((first | x) & (second | y)) if m or p or has_zero else 0
            fresh = bits & ~(left | previous_row[j])
            if fresh:
                result[m, p] = fresh
            previous_row[j] = left = bits
    return result


def _tail(side):
    """Move a strict resolved edge toward zero, visiting the farthest cells first."""
    first = second = seen = 0
    result = Counter()
    for x in reversed(side):
        first |= x.first
        second |= x.second
        bits = VALID | graph.pack(first & second)
        fresh = bits & ~seen
        if fresh:
            result[max(abs(x.lo), abs(x.hi))] |= fresh
        seen = bits
    return dict(result)


def inverse(pieces):
    """Order each sign by distance, with contacts separate from open cells."""
    neg = [x for x in reversed(pieces) if x.sign < 0]
    pos = [x for x in pieces if x.sign > 0]
    center = [x for x in pieces if x.sign == 0]
    zero = center[0][2:] if center else (0, 0)
    return (_tail(neg), _front(neg, pos, zero, bool(center)), _tail(pos))
