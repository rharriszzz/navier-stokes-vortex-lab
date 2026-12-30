"""R434. Eliminate a coordinate in inequalities with at most two signed terms.

A row (i, j, c, strict) means v[i]+v[j] ≤ c, or < c when strict.
v[0]=0 and v[−i]=−v[i]. Keep the strongest row in each direction.
All arithmetic is rational. None denotes the empty set of solutions,
whereas an empty tuple imposes no constraints.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from typing import NamedTuple

from .ring_lag_report import Interval

M, P, Z, X, Y, R = range(1, 7)


class Row(NamedTuple):
    i: int
    j: int
    bound: F
    strict: bool = False


Rows = tuple[Row, ...]


def axis(i: int, span: Interval) -> Rows:
    return Row(-i, 0, -span.lo, not span.left), Row(i, 0, span.hi, not span.right)


def fixed(i: int, value: F) -> Rows:
    return Row(-i, 0, -value), Row(i, 0, value)


def collect(*parts) -> Rows | None:
    """Cancel opposites, halve doubled terms, and reject false constants."""
    best = {}
    for rows in parts:
        if rows is None:
            return None
        for i, j, c, strict in rows:
            if i == -j:
                if c < 0 or c == 0 and strict:
                    return None
                continue
            if i == j:
                j, c = 0, F(c)/2
            if not i or j and abs(i) > abs(j):
                i, j = j, i
            prev = best.get((i, j))
            if prev is None or c < prev.bound or c == prev.bound and strict:
                best[i, j] = Row(i, j, c, strict)
    return tuple(sorted(best.values()))


@lru_cache(maxsize=16384)
def drop(rows: Rows | None, var: int) -> Rows | None:
    """Compare every lower bound with every upper, retaining strict contact."""
    if rows is None:
        return None
    keep, lo, hi = [], [], []
    for row in rows:
        i, j, c, strict = row
        if abs(j) == var:
            i, j = j, i
        if abs(i) == var:
            (lo if i < 0 else hi).append((j, c, strict))
        else:
            keep.append(row)
    if not (lo and hi):
        return tuple(keep)
    return collect(keep, (Row(a, b, x+y, s or t)
                          for (a, x, s), (b, y, t) in product(lo, hi)))


@lru_cache(maxsize=16384)
def extent(rows: Rows | None, var: int) -> Interval | None:
    """Tight projection on a bounded coordinate, with both inclusion flags."""
    if rows is None:
        return None
    others = {abs(i) for r in rows for i in r[:2]} - {0, var}
    for other in sorted(others):
        rows = drop(rows, other)
        if rows is None:
            return None
    low, high = rows
    if (low.i, high.i) != (-var, var) or low.j or high.j:
        raise ArithmeticError('missing coordinate bounds')
    a, b = -low.bound, high.bound
    if a < b or a == b and not (low.strict or high.strict):
        return Interval(a, b, not low.strict, not high.strict)
    return None


def sample(span: Interval) -> F:
    return (span.lo+span.hi)/2


def section(rows: Rows, var: int, value: F) -> Rows | None:
    """Substitute an exact value before projecting any other coordinates."""
    def apply(row):
        i, j, c, strict = row
        if abs(j) == var:
            i, j = j, i
        if abs(i) != var:
            return row
        return Row(j, 0, c-value if i > 0 else c+value, strict)
    return collect(map(apply, rows))


def restrict(rows: Rows, box) -> Rows | None:
    return collect(rows, axis(M, box.minus), axis(P, box.plus))


def point(rows: Rows) -> tuple[F, F]:
    """Choose m first, then p in its actual section. Independent midpoints can fail."""
    m = sample(extent(rows, M))
    p = sample(extent(section(rows, M, m), P))
    return m, p


def simplify(parts, coordinate: int) -> tuple[Rows, ...]:
    """Discard infeasible components, duplicates and literal inclusions.

    A union is allowed to overlap. Later decisions are made once per
    *target tile*, never by adding contributions from these components.
    """
    kept = []
    for rows in sorted({r for r in parts if r is not None}, key=lambda r: (len(r), r)):
        if extent(rows, coordinate) is None or any(s.issubset(rows) for s, _ in kept):
            continue
        kept.append((frozenset(rows), rows))
    return tuple(r for _, r in kept)
