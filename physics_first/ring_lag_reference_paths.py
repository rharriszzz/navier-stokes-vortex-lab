"""Compare complete (u, z₁, …, zₙ) sets before applying any target.

Each side gets its own possible band and step magnitudes. Projecting
out those choices is necessary *before* subtracting the other side.
The remaining inequalities have at most two signed z terms. Their
right-hand sides are affine in u, with slopes of either sign.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from typing import NamedTuple

from .ring_lag_arc import Onset
from .ring_lag_edges_inverse import ZERO
from .ring_lag_report import Interval, merge
from .ring_lag_zero import _pair
from .ring_lag_zero_constraints import M, P, Z, Row, collect, drop, restrict, simplify


class Face(NamedTuple):
    i: int
    j: int
    bound: F
    rate: F
    strict: bool

    def opposite(self):
        i, j, c, d, s = self
        return Face(-i, -j, -c, -d, not s)


def _sign(i):
    return (i > 0)-(i < 0)


@lru_cache(maxsize=512)
def _raw(pairs, k, box):
    """Eliminate one common m,p, retaining distinct zeros in endpoint coordinates."""
    if not pairs:
        return ((),)

    def rename(index, rows):
        def value(i):
            return _sign(i)*index if abs(i) == Z else i
        return tuple(Row(value(i), value(j), a, s) for i, j, a, s in rows)

    choices = [tuple(rename(n, q) for q in _pair(pair, k)) for n, pair in enumerate(pairs, Z)]
    joint = (restrict((), box),)
    for pieces in choices:
        joint = simplify((collect(a, b) for a, b in product(joint, pieces)), M)
    return simplify((drop(drop(q, M), P) for q in joint), Z)


def _domain(model):
    """Physical radius and every supplied reading are common to both sides."""
    yield Face(0, 0, model.maximum, F(1), False)
    yield Face(0, 0, model.maximum, F(-1), False)
    for i, c in enumerate(model.readings, Z):
        for s in (-1, 1):
            yield Face(s*i, 0, model.rho+s*model.origin, ZERO, False)
            if c is not None:
                yield Face(s*i, 0, model.epsilon+s*c, F(s), False)


def _moved(raw, shift):
    """Substitute w=z or w=z−u. A sum of two positions can shift by 2u."""
    return tuple(tuple(Face(i, j, c, F(shift*(_sign(i)+_sign(j))), s)
                       for i, j, c, s in rows) for rows in raw)


def _normalize(rows):
    best = {}
    for i, j, c, d, s in rows:
        if i == -j:
            if not d:
                if c < 0 or c == 0 and s:
                    return None
                continue
            i = j = 0
        elif i == j:
            j, c, d = 0, c/2, d/2
        elif not i or j and abs(j) < abs(i):
            i, j = j, i
        key = i, j, d
        best[key] = min((c, not s), best.get(key, (c, not s)))
    return tuple(Face(i, j, c, d, not weak) for (i, j, d), (c, weak) in best.items())


def _interval(rows):
    """Exact u interval after eliminating all physical z, including strict ends."""
    q = _normalize(rows)
    if q is None:
        return None
    for z in sorted({abs(i) for face in q for i in face[:2]}-{0}):
        low, high, keep = [], [], []
        for i, j, c, d, s in q:
            if abs(j) == z:
                i, j = j, i
            if abs(i) == z:
                (low if i < 0 else high).append((j, c, d, s))
            else:
                keep.append(Face(i, j, c, d, s))
        keep.extend(Face(i, j, a+c, b+d, s or t)
                    for (i, a, b, s), (j, c, d, t) in product(low, high))
        q = _normalize(keep)
        if q is None:
            return None
    lo, s = max((-c/d, strict) for _, _, c, d, strict in q if d > 0)
    hi, right = min((-c/d, not strict) for _, _, c, d, strict in q if d < 0)
    if lo < hi or lo == hi and not s and right:
        return Interval(lo, hi, not s, right)
    return None


def _outside(region, others):
    """Cover the difference by the first failed face of each other component."""
    hit = _interval(region)
    if not hit:
        return
    for k, other in enumerate(others):
        if _interval(region+other):
            for face in other:
                yield from _outside((*region, face.opposite()), others[k+1:])
                region = (*region, face)
            return
    yield hit


@lru_cache(maxsize=512)
def exclusive(model):
    """All signed u with some physical history possible only in this model.

    Intersect with [−β,β] at the desired allowance. The full difference
    is computed for the short archived histories, without a target.
    """
    raw = _raw(model.pairs, model.kappa, model.box)
    domain = tuple(_domain(model))
    keep = _moved(raw, bool(model.shift))
    other = _moved(raw, not model.shift)
    return merge(interval for region in keep
                 for interval in _outside(domain+region, other))


def first(spans):
    """First β at which an exclusive history is possible."""
    if not spans:
        return None
    if any(s.lo < 0 < s.hi or s.lo == 0 and s.left or s.hi == 0 and s.right for s in spans):
        raise ArithmeticError('a difference at zero correction')
    b, strict = min((s.lo, not s.left) if s.lo >= 0 else (-s.hi, not s.right) for s in spans)
    return Onset(b, not strict)
