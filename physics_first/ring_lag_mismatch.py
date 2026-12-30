"""R433. Exact distance bands for opposite calibration steps with |x₊−x₋| ≤ κ.

All lengths are rational µm. A positive raw half step wraps to −h.
An ordinary mixed pair can impose a strict *difference* constraint.
Opposite constraints can both be active when κ is positive.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from typing import NamedTuple

from .ring_lag_edges_inverse import FULL, ZERO, Box, _line
from .ring_lag_report import Interval, contains, intersect, merge
from .ring_lag_steps import (BELOW_HALF, H, HALF, NEG, POS, UNRESOLVED,
                             Step, magnitudes, readings)


def distance(x, label='mismatch bound') -> F:
    if type(x) not in (int, F) or not 0 <= x <= H:
        raise ValueError(f'expected exact {label} in [0,0.4] µm')
    return F(x)


def given(edges=None) -> Box:
    """A known pair is an additional constraint on the history, never a replacement."""
    if edges is None:
        return Box(FULL, FULL)
    if not isinstance(edges, (tuple, list)) or len(edges) != 2:
        raise ValueError('expected two known edge distances')
    m, p = (distance(x, 'edge distance') for x in edges)
    return Box(Interval(m, m, True, True), Interval(p, p, True, True))


def _above(x, included):
    return Interval(x, H, included, True)


def _below(x):
    return Interval(ZERO, x, True, False)


def _middle(t):
    return (t.lo+t.hi)/2


class Band(NamedTuple):
    """Both intervals are tight projections. mp means m−p < κ, pm means p−m < κ."""
    minus: Interval
    plus: Interval
    kappa: F
    mp: bool = False
    pm: bool = False

    def admits(self, m, p):
        return (contains(self.minus, m) and contains(self.plus, p)
                and (not self.mp or m-p < self.kappa)
                and (not self.pm or p-m < self.kappa))

    def point(self) -> tuple[F, F]:
        """Choose m in the projection, then p on its actual vertical section."""
        m, span = _middle(self.minus), self.plus
        if self.mp:
            span = intersect(span, _above(m-self.kappa, False))
        if self.pm:
            span = intersect(span, _below(m+self.kappa))
        if span is None or not self.admits(m, _middle(span)):
            raise ArithmeticError('empty section of a projected band')
        return m, _middle(span)

    def clip(self, box: Box):
        return band(intersect(self.minus, box.minus), intersect(self.plus, box.plus),
                    self.kappa, self.mp, self.pm)

    def meet(self, other: 'Band'):
        if self.kappa != other.kappa:
            raise ValueError('use a single bound throughout the history')
        return band(intersect(self.minus, other.minus), intersect(self.plus, other.plus),
                    self.kappa, self.mp or other.mp, self.pm or other.pm)


def band(minus, plus, kappa, mp=False, pm=False) -> Band | None:
    """Project the intersection of the two axes and up to two strict diagonal cuts."""
    if minus is None or plus is None or mp and pm and not kappa:
        return None
    m, p = minus, plus
    if mp:
        m = intersect(m, _below(plus.hi+kappa))
        p = intersect(p, _above(minus.lo-kappa, False))
    if m is None or p is None:
        return None
    if pm:
        p = intersect(p, _below(minus.hi+kappa))
        m = intersect(m, _above(plus.lo-kappa, False))
    if m is None or p is None:
        return None

    def needed(x, y):
        return x.hi-y.lo > kappa or x.hi-y.lo == kappa and x.right and y.left

    return Band(m, p, kappa, mp and needed(m, p), pm and needed(p, m))


Bands = tuple[Band, ...]


def _widen(span, k):
    # This is a linear distance between magnitudes, never a circular reading error.
    return Interval(span.lo-k, span.hi+k, span.left, span.right)


@lru_cache(maxsize=4096)
def windows(step: Step):
    """Separate the forward half step. The backward offset is −y even at h."""
    positive, negative, _ = readings(step)
    ordinary = tuple(i for s in positive if (i := intersect(s, BELOW_HALF)))
    half = any(contains(x, H) for x in positive)
    return ordinary, negative, half


def _rectangles(step: Step, k):
    """Project each pair of reading components. Mixed diagonals are imposed later."""
    positive, negative, half = windows(step)
    u, v = step.forward.direction, step.backward.direction
    if v == POS:
        return

    def condition(span, direction):
        if direction == UNRESOLVED:
            return _above(span.lo, span.left)
        return _below(span.hi)

    if u != NEG:
        for x, y in product(positive, negative):
            a = intersect(x, _widen(y, k))
            if a is not None:
                b = intersect(y, _widen(x, k))
                # A resolved answer cannot use a window consisting only of zero.
                if (v != NEG or b.hi > 0) and (u != POS or a.hi > 0):
                    yield Box(condition(b, v), condition(a, u))

    # A forward step at h tests m instead of p. It need not have a partner at h.
    if half and u != POS:
        edge = HALF if u == UNRESOLVED else BELOW_HALF
        for y in negative:
            b = intersect(y, _above(H-k, True))
            if b is not None and (m := intersect(edge, condition(b, v))):
                yield Box(m, FULL)


@lru_cache(maxsize=16384)
def _single(step: Step, k: F) -> Bands:
    """Make disjoint strips before intersecting observations, including contacts."""
    u, v = step.forward.direction, step.backward.direction
    mp = u == UNRESOLVED and v == NEG
    pm = u == POS and v == UNRESOLVED
    boxes = list(_rectangles(step, k))
    if len(boxes) <= 1:
        return tuple(b for box in boxes if (b := band(*box, k, mp, pm)))
    # Different components of a reading can imply overlapping edge conditions.
    cuts = {ZERO, H} | {t for box in boxes for t in box.minus[:2]}

    def section(m):
        return merge(box.plus for box in boxes if contains(box.minus, m))

    return tuple(b for m, column in _line(cuts, section) for p in column
                 if (b := band(m, p, k, mp, pm)))


def history(steps) -> tuple[Step, ...]:
    sequence = tuple(steps)
    if any(not isinstance(s, Step) for s in sequence):
        raise ValueError('expected a sequence of paired steps')
    return sequence


def calibrate(steps, kappa, *, edges=None) -> Bands:
    """Every possible fixed edge pair, with one nonnegative bound on all mismatches."""
    k = distance(kappa)
    zones = (Band(*given(edges), k),)
    for step in history(steps):
        options = _single(step, k)
        zones = tuple(z for a, b in product(zones, options) if (z := a.meet(b)))
        if not zones:
            break
    return tuple(sorted(zones))


def bounds(zones: Bands, *, close=False) -> Bands:
    """Take the two tight edge ranges *after* fitting the whole history."""
    if not zones:
        return ()

    def axis(i):
        spans = merge(z[i] for z in zones)
        a, b = spans[0], spans[-1]
        return Interval(a.lo, b.hi, close or a.left, close or b.right)

    return (Band(axis(0), axis(1), zones[0].kappa),)


def _choose(step, m, p, k):
    pos, neg, both = magnitudes(step, m, p)
    if both:
        return (_middle(both[0]),)*2
    for left, right in product(pos, neg):
        allowed = intersect(left, _widen(right, k))
        if allowed is not None:
            x = _middle(allowed)
            y = _middle(intersect(right, Interval(x-k, x+k, True, True)))
            return x, y
    raise ValueError('these edges do not admit this calibration history at the given bound')


def realize(steps, m, p, kappa) -> tuple[tuple[F, F], ...]:
    """Construct the actual displacements and check the two answers on each pair."""
    k = distance(kappa)
    given((m, p))
    out = []
    for step in history(steps):
        x, y = _choose(step, m, p, k)
        if not (step.lo <= x <= step.hi and step.lo <= y <= step.hi and abs(x-y) <= k
                and step.forward.accepts(x, m, p) and step.backward.accepts(-y, m, p)):
            raise ArithmeticError('actual calibration displacements changed an answer')
        out.append((x, y))
    return tuple(out)
