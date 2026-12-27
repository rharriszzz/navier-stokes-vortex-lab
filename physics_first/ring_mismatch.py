"""R418. Joint absolute and relative bounds for the two reference centers.

The two infima turn out to be independently sharp on the six geometries.
We check for a common minimizing assignment before using that property.
"""
from fractions import Fraction as F
from functools import cache
from itertools import pairwise, product
from typing import NamedTuple

from .ring_alignment import validate
from .ring_unequal import (Drawing, FINE, HALF, L, ONE, W, ZERO, Line, Path,
                           cuts, formula, midpoint, plans, undominated, windows)
from .ring_unequal import witness as absolute_witness


class Corner(NamedTuple):
    radius: F
    mismatch: F

    def admits(self, radius, mismatch):
        return self.radius < radius and self.mismatch < mismatch


class Rule(NamedTuple):
    radius: Line
    mismatch: Line
    path: Path


def check(d, radius, mismatch):
    validate(d, e=radius)
    if type(mismatch) not in (F, int) or not 0 <= mismatch <= d:
        raise ValueError('expected a difference bound 0 ≤ η ≤ δ')


@cache
def routes(case):
    """Both directions of the difference between the lifted intervals."""
    return tuple((g, undominated(row[i][0] - row[3-i][1]
                                 for row in windows(case.family, g.path)
                                 for i in (1, 2))) for g in plans(case))


def candidate(case, x):
    """Proposed closed form in units of mark spacing, audited on every piece."""
    absolute = formula(case, x)
    if absolute is None:
        return None
    if not case.gaps:
        return absolute, ZERO
    if case.need == 1:
        return absolute, absolute + absolute
    return absolute, (W + W if x < F(1, 4) else ONE - W)


@cache
def partition(case):
    # R417 already has every crossing that can change absolute feasibility.
    edges = set(cuts(case))
    terms = {ZERO, W, L, W + W, ONE - W}
    for _, lines in routes(case):
        terms.update(lines)
    for p, q in product(terms, repeat=2):
        if p.m != q.m:
            x = (q.c - p.c) / (p.m - q.m)
            if 0 < x < HALF:
                edges.add(x)
    return tuple(sorted(edges))


def regions(case):
    for lo, hi in pairwise(partition(case)):
        if lo:
            yield lo, lo, lo
        yield lo, hi, (lo + hi) / 2


def options(case, x):
    """Necessary lower bounds for each path with feasible absolute shifts."""
    for g, lines in routes(case):
        radius = g.threshold(x)
        if radius is not None:
            yield Rule(radius, max(lines, key=lambda p: p(x)), g.path)


@cache
def frontier(case, x):
    rows = list(options(case, x))
    if not rows:
        return None
    first = min(rows, key=lambda v: (v.radius(x), v.mismatch(x), v.path))
    y, z = first.radius(x), first.mismatch(x)
    if not 0 <= z <= 2*y < 1 or any(r.mismatch(x) < z for r in rows):
        raise ArithmeticError('bounds need more than one corner')
    if case.mode == 'common' and z != 2*y:
        raise ArithmeticError('shared shift construction would need another proof')
    return first


def bounds(case, d):
    validate(d)
    if FINE < d < 1:
        x = (1 - d) / d
        best = frontier(case, x)
        if best is not None:
            return Corner(d * best.radius(x), d * best.mismatch(x))
    return None


def threshold(case, d, radius):
    """Infimum of allowed mismatch in µm. None means no admissible match."""
    validate(d, e=radius)
    c = bounds(case, d)
    return c.mismatch if c is not None and radius > c.radius else None


def separate(row, d, x, y, z):
    """Choose interior phase, then facing shift, then far shift."""
    (l, u), (a, b), (p, q) = [(lo(x), hi(x)) for lo, hi in row]
    phase = midpoint(max(l, a-y, p-y), min(u, b+y, q+y))
    f0, f1 = max(-y, a-phase), min(y, b-phase)
    b0, b1 = max(-y, p-phase), min(y, q-phase)
    sf = midpoint(max(f0, b0-z), min(f1, b1+z))
    sb = midpoint(max(b0, sf-z), min(b1, sf+z))
    return Drawing((d*phase) % d, d*sf, d*sb)


def witness(case, d, radius, mismatch):
    """A full construction inside both bounds. Signed shifts never wrap."""
    check(d, radius, mismatch)
    c = bounds(case, d)
    if c is None or not c.admits(radius, mismatch):
        return None
    if case.mode == 'common':
        # Here the required mismatch is twice the absolute requirement.
        # The smaller box respects the difference bound automatically.
        return absolute_witness(case, d, min(radius, F(mismatch, 2)))
    x = (1 - d) / d
    path = frontier(case, x).path
    a, b = windows(case.family, path)
    return (path, separate(a, d, x, radius/d, mismatch/d),
            separate(b, d, x, radius/d, mismatch/d))
