"""R435. Carry the bound Δ symbolically through the ordered observations.

A row means v[i]+v[j] ≤ bound + rate*Δ, or < for a strict row.
v[0]=0 and v[−i]=−v[i]. The coefficients of Δ are nonnegative.
In particular, an inequality with no variables left can still impose
a *strictly positive* change. None denotes an empty component.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from typing import NamedTuple

from .ring_lag_arc import Onset
from .ring_lag_edges_inverse import ZERO
from .ring_lag_zero_constraints import M, P, Z, Row, Rows, collect, extent


class Limit(NamedTuple):
    i: int
    j: int
    bound: F
    rate: F = ZERO
    strict: bool = False


Part = tuple[Limit, ...]


def lift(rows: Rows) -> Part:
    """Embed ordinary R434 inequalities without imposing any change."""
    return tuple(Limit(i, j, c, ZERO, s) for i, j, c, s in rows)


def combine(*parts) -> Part | None:
    """Normalize signed terms and remove bounds dominated for every Δ ≥ 0."""
    best = {}
    for rows in parts:
        if rows is None:
            return None
        for i, j, c, d, strict in rows:
            if i == -j:
                if c > 0 or c == 0 and not strict:
                    continue
                if not d:
                    return None
                i = j = 0
            elif i == j:
                j, c, d = 0, F(c)/2, F(d)/2
            elif not i or j and abs(i) > abs(j):
                i, j = j, i
            key = i, j, d
            old = best.get(key)
            if old is None or c < old.bound or c == old.bound and strict:
                best[key] = Limit(i, j, c, d, strict)

    # In increasing slope order, a smaller intercept always wins. At
    # equal intercepts a stricter, steeper row can still matter at Δ=0.
    kept = []
    for key in sorted(best):
        row = best[key]
        if kept and kept[-1][:2] == row[:2]:
            prev = kept[-1]
            if prev.bound < row.bound or (prev.bound == row.bound
                                          and (prev.strict or not row.strict)):
                continue
        kept.append(row)
    return tuple(kept)


@lru_cache(maxsize=8192)
def eliminate(rows: Part | None, var: int) -> Part | None:
    """Compare lower and upper bounds. Either open end excludes contact."""
    if rows is None:
        return None
    low, high, keep = [], [], []
    for row in rows:
        i, j, c, d, strict = row
        if abs(j) == var:
            i, j = j, i
        if abs(i) == var:
            (low if i < 0 else high).append((j, c, d, strict))
        else:
            keep.append(row)
    return combine(keep, (Limit(i, j, a+b, d+e, s or t)
                          for (i, a, d, s), (j, b, e, t) in product(low, high)))


def advance(rows: Part) -> Part | None:
    """Move from one zero to the next while preserving prefix feasibility.

    At fixed edges and Δ the old zero lies in an interval. That interval
    must itself exist. Only then may both of its ends move out by Δ.
    """
    wider = (q._replace(rate=q.rate+1) for q in rows if Z in (abs(q.i), abs(q.j)))
    return combine(eliminate(rows, Z), wider)


def substitute(rows: Part, delta: F) -> Rows | None:
    """Ordinary signed rows at a specified change limit."""
    return collect(Row(i, j, c+d*delta if d else c, s) for i, j, c, d, s in rows)


def live(parts, maximum: F) -> tuple[Part, ...]:
    """A component impossible at 2ρ is impossible throughout the comparison."""
    kept = []
    for rows in sorted({q for q in parts if q is not None}, key=lambda q: (len(q), q)):
        if any(key.issubset(rows) for key, _ in kept):
            continue
        if extent(substitute(rows, maximum), M) is not None:
            kept.append((frozenset(rows), rows))
    return tuple(q for _, q in kept)


@lru_cache(maxsize=16384)
def onset(rows: Part | None, maximum: F) -> Onset | None:
    """Exact first Δ and contact flag in one component after removing z."""
    limits = eliminate(eliminate(rows, M), P)
    if limits is None:
        return None
    value, strict = ZERO, False
    for i, j, c, d, s in limits:
        if i or j or d <= 0:
            raise ArithmeticError('unprojected or nonmonotone limit')
        value, strict = max((value, strict), (-F(c)/d, s))
    if value > maximum or value == maximum and strict:
        return None
    return Onset(value, not strict)
