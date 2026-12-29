"""R431. Invert a fixed reading and direction for the two known band edges.

For unresolved, each surviving interval of true offsets admits an upper
rectangle in (τ₋, τ₊). For a resolved direction only one edge matters,
with a strict upper limit. Intersect the requirements of a joined pair
of mark assignments before taking the union across assignments.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise, product
from typing import NamedTuple

from .ring_intervals_query import geometry
from .ring_lag_edges import H, Interval, offsets, reading, rectangles, validate
from .ring_lag_edges_regions import decode, options
from .ring_lag_report import contains, intersect
from .ring_lag_report_regions import Masks

ZERO = F(0)
FULL = Interval(ZERO, H, True, True)


class Box(NamedTuple):
    minus: Interval
    plus: Interval

    def admits(self, minus, plus):
        return contains(self.minus, minus) and contains(self.plus, plus)


class Tile(NamedTuple):
    box: Box
    masks: Masks | None


@lru_cache(maxsize=32768)
def _hit(t: Interval, direction: str) -> Box | None:
    """One nonempty fragment after imposing the true bound and reading."""
    if direction == 'negative':
        return Box(Interval(ZERO, -t.lo, True, False), FULL) if t.lo < 0 else None
    if direction == 'positive':
        return Box(FULL, Interval(ZERO, t.hi, True, False)) if t.hi > 0 else None
    if contains(t, ZERO):
        return Box(FULL, FULL)
    if t.hi <= 0:
        return Box(Interval(-t.hi, H, t.right, True), FULL)
    return Box(FULL, Interval(t.lo, H, t.left, True))


@lru_cache(maxsize=32768)
def _meet(x: Box, y: Box) -> Box:
    # Both boxes have the same direction. They contain (h,h) or (0,0).
    return Box(intersect(x.minus, y.minus), intersect(x.plus, y.plus))


@lru_cache(maxsize=8192)
def _maximal(boxes):
    """For one direction the rectangles share a corner. Remove contained ones."""
    return tuple(sorted(x for x in boxes if not any(x != y and _meet(x, y) == x for y in boxes)))


@lru_cache(maxsize=65536)
def _requirements(span, allowed, direction):
    axis = Interval(*span, False, False)
    return _maximal(frozenset(box for t in allowed if (cut := intersect(axis, t))
                              if (box := _hit(cut, direction))))


class Rules(NamedTuple):
    """Unions of exact rectangles. Each bit labels a geometry and count choice."""
    calibration: tuple[Box, ...]
    terms: tuple[tuple[Box, int], ...]

    def for_choice(self, number, choice) -> tuple[Box, ...]:
        bit = options()[choice, number]
        return tuple(box for box, flags in self.terms if flags & bit)

    def at(self, minus, plus) -> Masks | None:
        if any(type(t) not in (F, int) or not 0 <= t <= H for t in (minus, plus)):
            raise ValueError('expected edge distances in [0,0.4] µm')
        if not any(t.admits(minus, plus) for t in self.calibration):
            return None
        result = 0
        for t, flags in self.terms:
            if t.admits(minus, plus):
                result |= flags
        return decode(result)


@lru_cache(maxsize=1024)
def _rules(a, b, nu, direction, ell, eta):
    # Leave the category free here. It is enforced by the edge conditions.
    allowed = offsets(nu, H, H, 'unresolved', ell, eta)
    valid = _maximal(frozenset(box for t in allowed if (box := _hit(t, direction))))
    if not valid:
        return Rules((), ())
    per_bit = defaultdict(set)
    for n, pair in geometry().items():
        for left, right, keys in rectangles(pair, a, b):
            x = _requirements(left, allowed, direction)
            if not x:
                continue
            y = _requirements(right, allowed, direction)
            for u, v in product(x, y):
                together = _meet(u, v)
                for k in keys:
                    per_bit[options()[k, n]].add(together)
    terms = defaultdict(int)
    for bit, boxes in per_bit.items():
        for box in _maximal(frozenset(boxes)):
            terms[box] |= bit
    return Rules(valid, tuple(sorted(terms.items())))


def rules(a, b, nu, direction, ell, eta) -> Rules:
    """Exact edge conditions for calibration and the 28 geometry and count choices."""
    validate(a, b, nu, 0, 0, direction, eta)
    return _rules(F(a), F(b), F(nu), direction, reading(ell), F(eta))


def _line(cuts, at):
    """Contacts, open gaps and the final closed endpoint, merging equal values."""
    pieces = []

    def add(span, value):
        if pieces and pieces[-1][1] == value:
            old = pieces.pop()[0]
            span = Interval(old.lo, span.hi, old.left, span.right)
        pieces.append((span, value))

    for x, y in pairwise(sorted(cuts)):
        add(Interval(x, x, True, True), at(x))
        add(Interval(x, y, False, False), at((x+y)/2))
    add(Interval(H, H, True, True), at(H))
    return tuple(pieces)


@lru_cache(maxsize=2048)
def _tiles(rule, keep):
    valid, terms = rule
    selected = [(box, bits & keep) for box, bits in terms if bits & keep]
    xs, ys = {ZERO, H}, {ZERO, H}
    for u, v in (*valid, *(box for box, _ in selected)):
        xs.update((u.lo, u.hi))
        ys.update((v.lo, v.hi))

    def column(m):
        possible = [b.plus for b in valid if contains(b.minus, m)]
        active = [(b.plus, bits) for b, bits in selected if contains(b.minus, m)]

        def at(p):
            if not any(contains(s, p) for s in possible):
                return None
            result = 0
            for span, bits in active:
                if contains(span, p):
                    result |= bits
            return decode(result)

        return _line(ys, at)

    return tuple(Tile(Box(x, y), masks) for x, col in _line(xs, column) for y, masks in col)


def edge_partition(a, b, nu, direction, ell, eta, numbers=None) -> tuple[Tile, ...]:
    """Disjoint tiles covering the closed square of admissible edge distances."""
    pool = set(geometry() if numbers is None else numbers)
    keep = sum(bit for (_, n), bit in options().items() if n in pool)
    return _tiles(rules(a, b, nu, direction, ell, eta), keep)
