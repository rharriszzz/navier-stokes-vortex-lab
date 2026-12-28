"""R427. Choose counts before measuring a bounded offset, at 0.8 µm spacing.

For each joint mark assignment restrict BOTH true lags to [−ν,ν].
A common reading exists iff some two allowed lags are at circular
distance at most 2η. Keep clipped endpoint flags until after the
minimum, including across the wrap. All lengths are rational µm.
"""
from fractions import Fraction as F
from functools import lru_cache
from typing import NamedTuple

from .ring_coupling import Witness
from .ring_exact_lag import eligible, join
from .ring_exact_lag_regions import windows
from .ring_intervals import COUNTS, Span, validate as bound
from .ring_lag_arc import D, H, Onset, _construct, wrap

MODES = ('value', 'reading', 'sign', 'hidden')
ZERO = F(0)


def validate(a, b, nu, eta=0, choice='two', mode='reading', horizontal='hidden'):
    bound(D, a, b, nu, choice, horizontal)
    if type(eta) not in (F, int) or not 0 <= eta <= H:
        raise ValueError('expected exact 0 ≤ η ≤ 2/5')
    if mode not in MODES:
        raise ValueError('unknown offset measurement')


class Interval(NamedTuple):
    """A true-lag interval after clipping to a closed bound."""
    lo: F
    hi: F
    left: bool
    right: bool

    def shift(self, delta: F):
        return Interval(self.lo+delta, self.hi+delta, self.left, self.right)


def clip(span: Span, nu: F) -> Interval | None:
    """An endpoint exactly on an original open end remains excluded."""
    lo, hi = span
    if lo >= nu or hi <= -nu:
        return None
    return Interval(max(-nu, lo), min(nu, hi), lo < -nu, hi > nu)


class Route(NamedTuple):
    """An ordered pair of intervals in one lift, retaining explanation order."""
    lower: Interval
    upper: Interval
    reverse: bool

    @property
    def onset(self) -> Onset:
        gap = self.upper.lo-self.lower.hi
        closed = gap < 0 or self.lower.right and self.upper.left
        return Onset(max(ZERO, gap)/2, closed)

    def choose(self, eta: F) -> tuple[F, F]:
        """Pick an interior pair, or the exact touching endpoints when needed."""
        if not self.onset.admits(eta):
            raise ValueError('radius is too small')
        x, y = self.lower, self.upper
        if y.lo < x.hi:
            lag = wrap((y.lo+min(x.hi, y.hi))/2)
            return lag, lag
        slack = 2*eta-(y.lo-x.hi)
        p = wrap(x.hi-min((x.hi-x.lo)/2, slack/4))
        q = wrap(y.lo+min((y.hi-y.lo)/2, slack/4))
        return (q, p) if self.reverse else (p, q)


def nearest(x: Interval, y: Interval) -> Route:
    """Lift the second interval by −δ, 0 or δ. Prefer inclusion at a tie."""
    def path(other):
        if x.lo <= other.lo:
            return Route(x, other, False)
        return Route(other, x, True)

    return min((path(y), path(y.shift(-D)), path(y.shift(D))), key=priority)


def priority(route: Route):
    radius, attained = route.onset
    return radius, not attained


def same_sign(x: Interval, y: Interval) -> tuple[F, F] | None:
    """Sample the same open half on both sides. A feasible seam point extends inward."""
    for lo, hi in ((-H, ZERO), (ZERO, H)):
        if max(x.lo, lo) < min(x.hi, hi) and max(y.lo, lo) < min(y.hi, hi):
            return tuple((max(t.lo, lo)+min(t.hi, hi))/2 for t in (x, y))
    return None


class Plan(NamedTuple):
    route: Route | None
    signed: tuple[F, F] | None

    @property
    def onset(self) -> Onset | None:
        return self.route.onset if self.route else None

    def decisions(self, eta: F) -> tuple[bool, ...]:
        """Match with exact value, finite reading, exact sign or no reading."""
        t = self.onset
        return (bool(t and t.admits(0)), bool(t and t.admits(eta)),
                self.signed is not None, t is not None)

    def lags(self, eta: F, mode: str) -> tuple[F, F] | None:
        if mode == 'sign':
            return self.signed
        radius = {'value': ZERO, 'reading': eta, 'hidden': H}[mode]
        if self.route and self.route.onset.admits(radius):
            return self.route.choose(radius)
        return None


@lru_cache(maxsize=2048)
def rectangles(pair, a: F, b: F):
    """Join on starts, movements and saved counts BEFORE forgetting marks."""
    choices = {}
    for keys, x, y in join(pair, lambda z: windows(D, a, b, z)):
        choices.setdefault((x, y), set()).update(keys)
    return tuple((x, y, tuple(k for k in COUNTS if k in keys))
                 for (x, y), keys in sorted(choices.items()))


@lru_cache(maxsize=4096)
def plans(pair, a: F, b: F, nu: F):
    """Keep an attaining assignment in preference to an excluded infimum."""
    best, signed = {}, {}
    for left, right, keys in rectangles(pair, a, b):
        x, y = clip(left, nu), clip(right, nu)
        if not x or not y:
            continue
        route = nearest(x, y)
        agree = same_sign(x, y)
        for key in keys:
            if key not in best or priority(route) < priority(best[key]):
                best[key] = route
            if agree:
                signed.setdefault(key, agree)
    return {k: Plan(best.get(k), signed.get(k)) for k in COUNTS}


def onset(pair, a, b, nu, choice='two', horizontal='hidden') -> Onset | None:
    """First radius allowing some shared reading. None means no match at any radius."""
    validate(a, b, nu, choice=choice, horizontal=horizontal)
    if not eligible(pair, D, horizontal):
        return None
    return plans(pair, F(a), F(b), F(nu))[choice].onset


class Example(NamedTuple):
    marks: Witness
    ell: F | None


def possible(pair, a, b, nu, eta, choice='two', mode='reading', horizontal='hidden') -> Example | None:
    """Give the actual phases, shifts and, for a numerical instrument, a common reading."""
    validate(a, b, nu, eta, choice, mode, horizontal)
    if not eligible(pair, D, horizontal):
        return None
    a, b, nu, eta = map(F, (a, b, nu, eta))
    selected = plans(pair, a, b, nu)[choice].lags(eta, mode)
    if not selected:
        return None
    x, y = selected
    marks = _construct(pair, a, b, x, y, choice)
    if (marks.a.lag, marks.b.lag) != selected or max(abs(x), abs(y)) > nu:
        raise ArithmeticError('wrong true offset')
    if mode == 'sign' and x*y <= 0 or mode == 'value' and x != y:
        raise ArithmeticError('wrong offset agreement')
    ell = None
    if mode in ('reading', 'value'):
        ell = wrap(x+wrap(y-x)/2)
        if max(abs(wrap(t-ell)) for t in selected) > eta:
            raise ArithmeticError('wrong measured offset')
    return Example(marks, ell)
