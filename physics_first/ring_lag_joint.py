"""R428. Require the same sign AND a single reading on one pair of true offsets.

On a 0.8 µm grid, offsets with one nonzero wrapped sign are less
than half a step apart. Their shortest circular separation is the
ordinary distance. Preserve open ends until both observations have
been imposed, before taking a union over mark assignments.
"""
from fractions import Fraction as F
from functools import lru_cache
from typing import Iterator

from . import ring_lag_plan as prior
from .ring_exact_lag import eligible
from .ring_intervals import COUNTS, Span
from .ring_lag_arc import D, H, Onset, _construct, wrap
from .ring_lag_plan import ZERO, Example, Interval, Route, priority, rectangles
from .ring_signs import sign

MODES = ('value', 'reading', 'sign', 'joint', 'hidden')


def validate(a, b, nu, eta=0, choice='two', mode='joint', horizontal='hidden'):
    if mode not in MODES:
        raise ValueError('unknown offset measurement')
    prior.validate(a, b, nu, eta, choice, horizontal=horizontal)


def portion(span: Span, nu: F, direction: str) -> Interval | None:
    """Intersect an open offset span with one sign and the closed true bound.

    Only −h represents the seam. A clipped end at 0 belongs to
    neither open half. A common zero must be checked separately.
    """
    lo, hi = span
    if direction == 'zero':
        return Interval(ZERO, ZERO, True, True) if lo < 0 < hi else None
    if direction == 'negative':
        result = Interval(max(-nu, lo), min(ZERO, hi), lo < -nu, False)
    elif direction == 'positive':
        result = Interval(max(ZERO, lo), min(nu, hi), False, nu < H and nu < hi)
    else:
        raise ValueError('unknown direction')
    return result if result.lo < result.hi else None


def routes(left: Span, right: Span, nu: F) -> Iterator[Route]:
    """No lift is needed within one sign. Retain the order of the drawings."""
    for direction in ('zero', 'negative', 'positive'):
        x = portion(left, nu, direction)
        if x is None:
            continue
        y = portion(right, nu, direction)
        if y is not None:
            yield Route(x, y, False) if x.lo <= y.lo else Route(y, x, True)


@lru_cache(maxsize=4096)
def plans(pair, a: F, b: F, nu: F) -> dict[str, Route | None]:
    """Minimize over pairs joined on all recorded marks and the same true sign."""
    best = dict.fromkeys(COUNTS)
    for left, right, keys in rectangles(pair, a, b):
        for path in routes(left, right, nu):
            for key in keys:
                if best[key] is None or priority(path) < priority(best[key]):
                    best[key] = path
    return best


def onset(pair, a, b, nu, choice='two', horizontal='hidden') -> Onset | None:
    """Infimum and equality for some joint observation. None means never."""
    validate(a, b, nu, choice=choice, horizontal=horizontal)
    if not eligible(pair, D, horizontal):
        return None
    path = plans(pair, F(a), F(b), F(nu))[choice]
    return path.onset if path else None


def possible(pair, a, b, nu, eta, choice='two', mode='joint', horizontal='hidden') -> Example | None:
    """Construct a common reading and two complete records, or report separation."""
    validate(a, b, nu, eta, choice, mode, horizontal)
    if mode != 'joint':
        return prior.possible(pair, a, b, nu, eta, choice, mode, horizontal)
    if not eligible(pair, D, horizontal):
        return None
    a, b, nu, eta = map(F, (a, b, nu, eta))
    path = plans(pair, a, b, nu)[choice]
    if path is None or not path.onset.admits(eta):
        return None
    x, y = path.choose(eta)
    ell = (x+y)/2
    marks = _construct(pair, a, b, x, y, choice)
    if (marks.a.lag, marks.b.lag) != (x, y) or max(abs(x), abs(y)) > nu:
        raise ArithmeticError('inconsistent true offsets')
    if sign(x) != sign(y) or max(abs(wrap(t-ell)) for t in (x, y)) > eta:
        raise ArithmeticError('inconsistent joint observation')
    return Example(marks, ell)
