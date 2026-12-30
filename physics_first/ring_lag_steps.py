"""R432. Calibrate a stationary direction band from paired opposite steps.

All distances are exact µm. The first answer is for +x and the second
for −x. A region records the two distance intervals and, if necessary,
a strict ordering. The half step has its own rule because both offsets
there are −h. No sampling grid is used.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from typing import NamedTuple

from .ring_lag_edges import DIRECTIONS, H, Interval, category, reading, wrap
from .ring_lag_edges_inverse import FULL, ZERO
from .ring_lag_report import Ranges, SHIFTS, contains, intersect, merge

NEG, UNRESOLVED, POS = DIRECTIONS
BELOW_HALF = Interval(ZERO, H, True, False)
HALF = Interval(H, H, True, True)


def _length(x, name):
    if type(x) not in (F, int) or not 0 <= x <= H:
        raise ValueError(f'expected exact {name} in [0,0.4] µm')


@dataclass(frozen=True)
class Answer:
    direction: str
    ell: F
    eta: F

    def __post_init__(self):
        if self.direction not in DIRECTIONS:
            raise ValueError('expected negative, unresolved or positive')
        reading(self.ell)
        _length(self.eta, 'error radius')

    def accepts(self, offset: F, m: F, p: F) -> bool:
        return (category(wrap(offset), m, p) == self.direction
                and abs(wrap(offset-self.ell)) <= self.eta)


@dataclass(frozen=True)
class Step:
    lo: F
    hi: F
    forward: Answer
    backward: Answer

    def __post_init__(self):
        _length(self.lo, 'lower step endpoint')
        _length(self.hi, 'upper step endpoint')
        if self.lo > self.hi:
            raise ValueError('reversed step interval')
        if not isinstance(self.forward, Answer) or not isinstance(self.backward, Answer):
            raise ValueError('expected two step answers')


def _below(x):
    return Interval(ZERO, F(x), True, False)


def _above(x, closed=True):
    return Interval(F(x), H, closed, True)


class Region(NamedTuple):
    """A product optionally cut by m < p or p < m. Each axis is its true projection."""
    minus: Interval
    plus: Interval
    order: str = 'free'

    def admits(self, m, p):
        return (contains(self.minus, m) and contains(self.plus, p)
                and (self.order == 'free' or (m < p if self.order == 'm<p' else p < m)))

    def point(self) -> tuple[F, F]:
        """Take interior values unless a projection is a singleton."""
        m, p = ((t.lo+t.hi)/2 for t in self[:2])
        if self.order == 'm<p' and m >= p:
            p = (m+self.plus.hi)/2
        if self.order == 'p<m' and p >= m:
            m = (p+self.minus.hi)/2
        if not self.admits(m, p):
            raise ArithmeticError('empty region')
        return m, p

    def meet(self, other: 'Region') -> 'Region | None':
        if 'free' not in (self.order, other.order) and self.order != other.order:
            return None
        order = self.order if other.order == 'free' else other.order
        return region(intersect(self.minus, other.minus), intersect(self.plus, other.plus), order)


Regions = tuple[Region, ...]
SQUARE = Region(FULL, FULL)


def region(minus=FULL, plus=FULL, order='free') -> Region | None:
    """Tighten both projections, preserving every open or closed end."""
    if order not in ('free', 'm<p', 'p<m'):
        raise ValueError('unknown edge order')
    if minus is None or plus is None:
        return None
    minus, plus = intersect(minus, FULL), intersect(plus, FULL)
    if minus is None or plus is None:
        return None
    if order == 'free':
        return Region(minus, plus)
    minus_smaller = order == 'm<p'
    small, large = (minus, plus) if minus_smaller else (plus, minus)
    small, large = intersect(small, _below(large.hi)), intersect(large, _above(small.lo, False))
    if small is None or large is None:
        return None
    if small.hi < large.lo or small.hi == large.lo and not (small.right and large.left):
        order = 'free'
    return Region(small, large, order) if minus_smaller else Region(large, small, order)


def _overlap(left: Ranges, right: Ranges) -> Ranges:
    return merge(t for x, y in product(left, right) if (t := intersect(x, y)))


def readings(step: Step) -> tuple[Ranges, Ranges, Ranges]:
    """Possible magnitudes before the direction tests, for +x, −x and both."""
    bracket = Interval(F(step.lo), F(step.hi), True, True)

    def windows(answer, sign):
        c = sign*F(answer.ell)
        arc = Interval(c-answer.eta, c+answer.eta, True, True)
        return merge(t for k in SHIFTS if (t := intersect(bracket, arc.shift(k))))

    plus = windows(step.forward, 1)
    minus = windows(step.backward, -1)
    return plus, minus, _overlap(plus, minus)


def _both_unresolved(first, half, forward_only=False) -> Regions:
    """At h, the positive edge imposes no restriction at all."""
    out = []
    if first == ZERO:
        return (SQUARE,)
    if first is not None:
        m = FULL if forward_only else _above(first)
        if half:
            m = intersect(m, BELOW_HALF)
        out.append(Region(m, _above(first)))
    if half:
        out.append(Region(HALF, FULL))
    return tuple(out)


def _mixed(spans: Ranges, order: str) -> Regions:
    """The smaller edge must be strictly below x and the larger at least x.

    Assign the larger edge to the last component beginning at or below it.
    Earlier components cannot improve the strict upper limit on the smaller
    edge. The resulting strips are disjoint even when the readings have holes.
    """
    out = []
    for i, s in enumerate(spans):
        small = _below(s.hi)
        large = (Interval(s.lo, spans[i+1].lo, True, False)
                 if i+1 < len(spans) else _above(s.lo))
        m, p = (small, large) if order == 'm<p' else (large, small)
        if z := region(m, p, order):
            out.append(z)
    return tuple(out)


def _paired(step: Step, common: Ranges) -> Regions:
    u, v = step.forward.direction, step.backward.direction
    half = bool(common and common[-1].hi == H)
    spans = _overlap(common, (BELOW_HALF,))
    if u == v == NEG:
        return (Region(BELOW_HALF, FULL),) if half else ()
    if u == v == UNRESOLVED:
        return _both_unresolved(spans[0].lo if spans else None, half)
    if u == POS and v == NEG and spans:
        if z := region(_below(spans[-1].hi), _below(spans[-1].hi)):
            return (z,)
    if u == POS and v == UNRESOLVED:
        return _mixed(spans, 'p<m')
    if u == UNRESOLVED and v == NEG:
        return _mixed(spans, 'm<p')
    return ()


def _separate(step: Step, plus: Ranges, minus: Ranges) -> Regions:
    """Counterfactual control. The two signed steps may use different magnitudes."""
    u, v = step.forward.direction, step.backward.direction
    if not plus or not minus or v == POS:
        return ()
    m = _below(minus[-1].hi) if v == NEG else _above(minus[0].lo)
    half = plus[-1].hi == H
    spans = _overlap(plus, (BELOW_HALF,))
    if u == NEG:
        options = (Region(BELOW_HALF, FULL),) if half else ()
    elif u == POS:
        options = (Region(FULL, _below(spans[-1].hi)),) if spans else ()
    else:
        options = _both_unresolved(spans[0].lo if spans else None, half, True)
    return tuple(z for q in options if (z := region(intersect(m, q.minus), q.plus)))


def calibrate(steps, *, edges=None, separate=False) -> Regions:
    """All and only possible fixed bands. The empty history allows the full square."""
    if type(separate) is not bool:
        raise ValueError('expected a boolean for separate steps')
    zones = (SQUARE,)
    if edges is not None:
        if not isinstance(edges, (tuple, list)) or len(edges) != 2:
            raise ValueError('expected two known edge distances')
        for x in edges:
            _length(x, 'edge distance')
        zones = (Region(*(Interval(F(x), F(x), True, True) for x in edges)),)
    for step in steps:
        if not isinstance(step, Step):
            raise ValueError('expected a sequence of paired steps')
        pos, neg, both = readings(step)
        allowed = _separate(step, pos, neg) if separate else _paired(step, both)
        zones = tuple(z for x, y in product(zones, allowed) if (z := x.meet(y)))
    return tuple(sorted(zones))


def bounds(zones: Regions, *, close=False) -> Regions:
    """Tight separate interval bounds. Closing missing endpoints is a further relaxation."""
    if type(close) is not bool:
        raise ValueError('expected a boolean for closing endpoints')
    if not zones:
        return ()

    def axis(k):
        pieces = merge(z[k] for z in zones)
        lo, hi = pieces[0], pieces[-1]
        return Interval(lo.lo, hi.hi, close or lo.left, close or hi.right)

    return (Region(axis(0), axis(1)),)


def magnitudes(step: Step, m: F, p: F) -> tuple[Ranges, Ranges, Ranges]:
    """Actual x values at fixed edges. Check each direction on its own true step."""
    _length(m, 'negative distance')
    _length(p, 'positive distance')
    pos, neg, _ = readings(step)
    parts = []
    for sign, spans, edge, answer in ((1, pos, p, step.forward), (-1, neg, m, step.backward)):
        allowed = []
        if answer.direction == UNRESOLVED:
            allowed.append(Interval(ZERO, F(edge), True, edge < H))
        elif answer.direction == (POS if sign == 1 else NEG):
            allowed.append(Interval(F(edge), H, False, False))
        if answer.direction == category(-H, m, p):
            allowed.append(HALF)
        parts.append(_overlap(spans, tuple(allowed)))
    return *parts, _overlap(*parts)


def realize(steps, m, p, *, separate=False) -> tuple[tuple[F, F], ...]:
    """Give explicit magnitudes and read each step back, including at the seam."""
    _length(m, 'negative distance')
    _length(p, 'positive distance')
    if type(separate) is not bool:
        raise ValueError('expected a boolean for separate steps')
    out = []
    for step in steps:
        pos, neg, both = magnitudes(step, m, p)
        if not (pos and neg) or not separate and not both:
            raise ValueError('these edges do not admit this calibration history')
        x, y = ((r[0].lo+r[0].hi)/2 for r in ((pos, neg) if separate else (both, both)))
        if not (step.forward.accepts(x, m, p) and step.backward.accepts(-y, m, p)
                and step.lo <= x <= step.hi and step.lo <= y <= step.hi):
            raise ArithmeticError('constructed steps changed the answers')
        out.append((x, y))
    return tuple(out)
