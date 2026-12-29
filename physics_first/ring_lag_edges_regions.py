"""R431. All reading ranges at specified edges, and the union over reports."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import pairwise

from .ring_intervals_query import geometry
from .ring_lag_edges import (COUNTS, DIRECTIONS, H, Interval, calibration, ranges,
                             reading, validate)
from .ring_lag_report import contains
from .ring_lag_report_regions import Masks, Piece, _join


@cache
def options():
    return {(key, n): 1 << i for i, (key, n) in enumerate(
        (key, n) for key in COUNTS for n in sorted(geometry()))}


@cache
def decode(bits: int) -> Masks:
    return tuple(tuple(n for n in sorted(geometry()) if bits & options()[key, n])
                 for key in COUNTS)


def _events(changes, spans, flag):
    """Toggle at a point or immediately after it. Spans for one bit are disjoint."""
    for s in spans:
        changes[s.lo, not s.left] ^= flag
        changes[s.hi, s.right] ^= flag


@lru_cache(maxsize=4096)
def _partition(a, b, nu, minus, plus, direction, eta):
    # The extra bit distinguishes a possible report with no matching orders.
    valid = 1 << len(options())
    changes = defaultdict(int, {(-H, False): 0, (H, False): 0})
    source = calibration(nu, minus, plus, direction, eta)
    _events(changes, source, valid)
    if source:
        for n, pair in geometry().items():
            views = ranges(pair, a, b, nu, minus, plus, direction, eta)
            for key, spans in views.items():
                _events(changes, spans, options()[key, n])
    active = 0
    out = []
    for first, last in pairwise(sorted(changes)):
        active ^= changes[first]
        if active and not active & valid:
            raise ArithmeticError('match outside calibration')
        span = Interval(first[0], last[0], not first[1], last[1])
        out.append(Piece(span, decode(active ^ valid) if active else None))
    if active ^ changes[H, False]:
        raise ArithmeticError('reading events did not close')
    return _join(out)


def partition(a, b, nu, minus, plus, direction, eta, numbers=None) -> tuple[Piece, ...]:
    """Partition every reading. Join neighbors only when all four order lists agree."""
    validate(a, b, nu, minus, plus, direction, eta)
    data = _partition(F(a), F(b), F(nu), F(minus), F(plus), direction, F(eta))
    if numbers is None:
        return data
    pool = set(numbers)
    return _join(Piece(s, None if m is None else tuple(tuple(n for n in mask if n in pool)
                                                       for mask in m)) for s, m in data)


def decisions(a, b, nu, minus, plus, direction, ell, eta) -> Masks | None:
    """None means impossible calibration. Otherwise return the four geometry lists."""
    ell = reading(ell)
    for piece in partition(a, b, nu, minus, plus, direction, eta):
        if contains(piece.span, ell):
            return piece.masks
    raise ArithmeticError('uncovered reading')


def union(a, b, nu, minus, plus, eta) -> Masks:
    """The advance comparison uses a union of orders, never a sum of counts."""
    validate(a, b, nu, minus, plus, 'unresolved', eta)
    a, b, nu, minus, plus, eta = map(F, (a, b, nu, minus, plus, eta))
    groups = [[] for _ in COUNTS]
    for n, pair in sorted(geometry().items()):
        views = [ranges(pair, a, b, nu, minus, plus, d, eta) for d in DIRECTIONS]
        for key, group in zip(COUNTS, groups, strict=True):
            if any(r[key] for r in views):
                group.append(n)
    return tuple(map(tuple, groups))
