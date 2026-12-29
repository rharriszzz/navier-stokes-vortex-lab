"""R431. One direction and one reading with separately known band edges.

Lengths are exact µm. Each explanation has its own true offset, which
must satisfy both observations. Intersect with the indicated category
before projecting onto readings. Preserve the half-open wrap throughout.
"""
from fractions import Fraction as F
from functools import lru_cache

from .ring_exact_lag import eligible
from .ring_intervals import COUNTS
from .ring_lag_arc import D, H, _construct, wrap
from .ring_lag_band import DIRECTIONS
from .ring_lag_plan import Example, Interval, rectangles, validate as bounded
from .ring_lag_report import Ranges, _lags, common, expand, intersect, merge, reading


def validate(a, b, nu, minus, plus, direction, eta, choice='two', horizontal='hidden'):
    bounded(a, b, nu, eta, choice, horizontal=horizontal)
    if any(type(t) not in (F, int) or not 0 <= t <= H for t in (minus, plus)):
        raise ValueError('expected exact negative and positive edge distances in [0,0.4] µm')
    if direction not in DIRECTIONS:
        raise ValueError('expected negative, unresolved or positive')


def category(lag: F, minus: F, plus: F) -> str:
    """The two band edges belong to unresolved. Classify the wrapped true value."""
    if lag < -minus:
        return 'negative'
    if lag > plus:
        return 'positive'
    return 'unresolved'


def _source(nu: F, minus: F, plus: F, direction: str) -> Interval | None:
    """The possible true offsets before reading ℓ. +h never represents a true offset."""
    if direction == 'negative':
        return Interval(-nu, -minus, True, False) if minus < nu else None
    if direction == 'positive':
        return Interval(plus, nu, False, nu < H) if plus < nu else None
    lo, hi = -min(minus, nu), min(plus, nu)
    return Interval(lo, hi, True, hi < H)


def calibration(nu, minus, plus, direction, eta) -> Ranges:
    """Readings consistent with the direction and error bound, independent of drawings."""
    validate(0, 0, nu, minus, plus, direction, eta)
    source = _source(F(nu), F(minus), F(plus), direction)
    return expand(source, F(eta)) if source else ()


def offsets(nu, minus, plus, direction, ell, eta) -> Ranges:
    """Permitted true offsets for a report, including either piece at the wrap."""
    validate(0, 0, nu, minus, plus, direction, eta)
    ell = reading(ell)
    source = _source(F(nu), F(minus), F(plus), direction)
    if not source:
        return ()
    arc = expand(Interval(ell, ell, True, True), F(eta))
    return tuple(t for piece in arc if (t := intersect(piece, source)))


@lru_cache(maxsize=8192)
def _clip(pair, a, b, source):
    if source is None:
        return ()
    matches = {}
    for left, right, keys in rectangles(pair, a, b):
        x = intersect(Interval(*left, False, False), source)
        if x:
            y = intersect(Interval(*right, False, False), source)
            if y:
                matches.setdefault((x, y), set()).update(keys)
    return tuple((x, y, tuple(k for k in COUNTS if k in keys))
                 for (x, y), keys in matches.items())


def clipped(pair, a, b, nu, minus, plus, direction):
    """Clip both axes of each joined assignment to the same category."""
    return _clip(pair, a, b, _source(nu, minus, plus, direction))


@lru_cache(maxsize=8192)
def ranges(pair, a, b, nu, minus, plus, direction, eta):
    """Project only after joining the two explanations on their saved marks."""
    accepted = {key: set() for key in COUNTS}
    for x, y, keys in clipped(pair, a, b, nu, minus, plus, direction):
        shared = common(x, y, eta)
        if shared:
            for key in keys:
                accepted[key].update(shared)
    return {k: merge(spans) for k, spans in accepted.items()}


def bands(pair, a, b, nu, minus, plus, direction, eta, choice='two', horizontal='hidden') -> Ranges:
    """All readings admitting a match for these drawings and counts."""
    validate(a, b, nu, minus, plus, direction, eta, choice, horizontal)
    if not eligible(pair, D, horizontal):
        return ()
    return ranges(pair, F(a), F(b), F(nu), F(minus), F(plus), direction, F(eta))[choice]


def possible(pair, a, b, nu, minus, plus, direction, ell, eta, choice='two',
             horizontal='hidden') -> Example | None:
    """Construct the actual phases and shifts from permitted true offsets."""
    validate(a, b, nu, minus, plus, direction, eta, choice, horizontal)
    allowed = offsets(nu, minus, plus, direction, ell, eta)
    if not allowed or not eligible(pair, D, horizontal):
        return None
    a, b, ell = F(a), F(b), F(ell)
    selected = _lags(pair, a, b, allowed, ell, choice)
    if selected is None:
        return None
    marks = _construct(pair, a, b, *selected, choice)
    if (marks.a.lag, marks.b.lag) != selected:
        raise ArithmeticError('constructed offsets changed')
    for x in selected:
        if abs(x) > nu or category(x, minus, plus) != direction or abs(wrap(x-ell)) > eta:
            raise ArithmeticError('constructed record contradicts the calibration')
    return Example(marks, ell)
