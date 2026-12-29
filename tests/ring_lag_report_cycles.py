"""R430. Independent report decisions from absolute grid indices and cycles.

Coordinates use the R426 scale in units of 1/5 µm. A bit in a cell names
the same joint assignment in both explanations. No production intervals,
constructed witnesses or stored answers enter these calculations.
"""
from collections import Counter
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import pairwise
from math import lcm

from tests import ring_lag_band_cycles as band

prior = band.prior
graph = prior.graph
H = prior.H
D = 2*H
DIRECTIONS = ('negative', 'unresolved', 'positive')


def parameters():
    """One representative per effective bound and category cut order."""
    for a, b, nu in prior.triples():
        # The middle category depends only on min(ν,τ).
        yield a, b, nu, nu, 'unresolved'
        # The other two categories are empty unless τ < ν.
        cuts = sorted(set(prior.bounds(a, b)[::2]) | {nu})
        for tau in graph.interleave(cuts):
            if tau < nu:
                yield a, b, nu, tau, 'negative'
                yield a, b, nu, tau, 'positive'


@lru_cache(maxsize=256)
def cells(a, b, nu, tau, direction):
    """Keep each contact and open cell, rejecting +h before classifying."""
    scale, u, v, bound, width = graph.scaled(a, b, nu, tau)
    atoms = prior.atoms(scale, u, v, bound)
    selected = []
    for cell in band.split(atoms, width):
        midpoint = cell.lo+cell.hi
        sign = (midpoint > 2*width) - (midpoint < -2*width)
        if DIRECTIONS[sign+1] == direction:
            selected.append(cell)
    return 5*scale, tuple(selected)


def answer(a, b, nu, tau, direction, ell, eta):
    """Evaluate a closed reading arc directly. None denotes impossible calibration."""
    unit, atoms = cells(a, b, nu, tau, direction)
    lo, hi, period = (ell-eta)*unit, (ell+eta)*unit, int(D*unit)
    copies = ((lo-period, hi-period), (lo, hi), (lo+period, hi+period))
    first = second = 0
    feasible = False
    for x in atoms:
        if x.point:
            seen = any(l <= x.lo <= r for l, r in copies)
        else:
            seen = any(l < x.hi and x.lo < r for l, r in copies)
        if seen:
            feasible = True
            first |= x.first
            second |= x.second
    return graph.pack(first & second) if feasible else None


def blocks(atoms):
    """All nonempty circular runs of cells. Visit the entire list only once."""
    size = len(atoms)
    for start in range(size):
        first = second = 0
        for length in range(1, size+int(start == 0)):
            end = (start+length-1) % size
            first |= atoms[end].first
            second |= atoms[end].second
            yield start, end, graph.pack(first & second)


def arc(unit, atoms, start, end):
    """A concrete closed arc from a point of the first cell to one of the last."""
    left, right = atoms[start], atoms[end]
    lo = F(left.lo+left.hi, 2*unit)
    hi = F(right.lo+right.hi, 2*unit) + (D if end < start else 0)
    return ((lo+hi)/2+H) % D-H, (hi-lo)/2


@cache
def profiles():
    """First report of each direction and complete vector of 28 match decisions."""
    samples, counts = {}, Counter()
    for p in parameters():
        unit, atoms = cells(*p)
        size = len(atoms)
        if not size:
            raise ValueError('empty category', p)
        counts['categories'] += 1
        counts['cells'] += size
        counts['contacts'] += sum(x.point for x in atoms)
        counts['blocks'] += size*(size-1)+1
        counts['split'] += (size-1)*(size-2)//2
        for start, end, mask in blocks(atoms):
            key = p[-1], mask
            if key not in samples:
                point = (*p, *arc(unit, atoms, start, end))
                if answer(*point) != mask:
                    raise ValueError('arc representative', point)
                samples[key] = point
    return samples, counts


def cases_text():
    lines = ['a\tb\tnu\ttau\tdirection\tell\teta']
    for point in profiles()[0].values():
        lines.append('\t'.join(map(str, point)))
    return '\n'.join(lines)+'\n'


def radii(p):
    """All changes of reading endpoint order at this numeric representative."""
    unit, atoms = cells(*p)
    cuts = {t for x in atoms for t in (x.lo, x.hi)}
    period = 4*unit//5
    # Twice the radius, in integer units. Include each passage through the seam.
    events = {0, period}
    for x in cuts:
        events.add(period-2*abs(x))
        events.update((x-y) % period for y in cuts)
    return tuple(graph.interleave(sorted(F(x, 2*unit) for x in events)))


def sweep(p, eta):
    """Compute every point and gap on the reading circle by testing atom distances.

    Use signed distances to each open cell on three lifts. The doubled
    scale makes all contact and midpoint comparisons integer comparisons.
    """
    unit, atoms = cells(*p)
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
            start, left = lo, point
            if pieces and pieces[-1][-1] == bits:
                start, _, left, _, _ = pieces.pop()
            pieces.append((start, hi, left, point, bits))
    return tuple((F(lo, scale), F(hi, scale), l, r, m) for lo, hi, l, r, m in pieces)
