"""R429. Choose reference counts before a three-way direction and a finite reading.

Each joined rectangle retains one assignment of the saved marks. Clip
both axes to the same category before comparing the two true offsets.
The unresolved category can straddle zero and use the shorter path
through the half-step wrap. All lengths are exact rational µm.
"""
from fractions import Fraction as F
from functools import lru_cache
from typing import Iterator

from . import ring_lag_joint as previous
from .ring_exact_lag import eligible
from .ring_intervals import COUNTS, Span
from .ring_lag_arc import D, H, Onset, _construct, wrap
from .ring_lag_plan import Example, Interval, Route, nearest, priority, rectangles

DIRECTIONS = ('negative', 'unresolved', 'positive')
MODES = ('value', 'reading', 'sign', 'joint', 'category', 'band', 'hidden')


def validate(a, b, nu, tau, eta=0, choice='two', mode='band', horizontal='hidden'):
    previous.validate(a, b, nu, eta, choice, horizontal=horizontal)
    if type(tau) not in (F, int) or not 0 <= tau <= H:
        raise ValueError('expected exact 0 ≤ τ ≤ 2/5')
    if mode not in MODES:
        raise ValueError('unknown offset measurement')


def category(lag: F, tau: F) -> str:
    """Classify a wrapped true offset. Both band edges belong to the middle."""
    if lag < -tau:
        return 'negative'
    if lag > tau:
        return 'positive'
    return 'unresolved'


@lru_cache(maxsize=32768)
def portion(span: Span, nu: F, tau: F, direction: str) -> Interval | None:
    """Intersect an open span with the bound, [−h,h) and one category."""
    lo, hi = span
    if direction == 'unresolved':
        m = min(nu, tau)
        lower, upper = max(lo, -m), min(hi, m)
        left, right = lo < -m, m < hi and m < H
    elif direction == 'negative':
        lower, upper = max(lo, -nu), min(hi, -tau)
        left, right = lo < -nu, False
    elif direction == 'positive':
        lower, upper = max(lo, tau), min(hi, nu)
        left, right = False, nu < hi and nu < H
    else:
        raise ValueError('unknown direction')
    if lower < upper or lower == upper and left and right:
        return Interval(lower, upper, left, right)
    return None


def routes(left: Span, right: Span, nu: F, tau: F) -> Iterator[tuple[str, Route]]:
    """Yield the shortest route in each category, preserving explanation order."""
    for direction in DIRECTIONS:
        x = portion(left, nu, tau, direction)
        if x is None:
            continue
        y = portion(right, nu, tau, direction)
        if y is None:
            continue
        if direction == 'unresolved':
            # Include both adjacent periodic copies and favor an attained tie.
            yield direction, nearest(x, y)
        else:
            yield direction, Route(x, y, False) if x.lo <= y.lo else Route(y, x, True)


@lru_cache(maxsize=65536)
def _best(left, right, nu, tau):
    path = min((p for _, p in routes(left, right, nu, tau)), key=priority, default=None)
    return (priority(path), path) if path else None


@lru_cache(maxsize=4096)
def plans(pair, a: F, b: F, nu: F, tau: F) -> dict[str, Route | None]:
    """Minimize over joined rectangles, never over independent marginal unions."""
    if tau > nu:
        return plans(pair, a, b, nu, nu)
    best = {}
    for left, right, keys in rectangles(pair, a, b):
        hit = _best(left, right, nu, tau)
        if hit is None:
            continue
        for key in keys:
            if key not in best or hit[0] < best[key][0]:
                best[key] = hit
        # A common value with all counts already attains the smallest possible
        # radius for every subset. The same two records witness every choice.
        if 'all' in best and best['all'][0] == (0, False):
            return dict.fromkeys(COUNTS, best['all'][1])
    return {key: best[key][1] if key in best else None for key in COUNTS}


def onset(pair, a, b, nu, tau, choice='two', horizontal='hidden') -> Onset | None:
    """First radius for a common category and reading, with endpoint inclusion."""
    validate(a, b, nu, tau, choice=choice, horizontal=horizontal)
    if not eligible(pair, D, horizontal):
        return None
    route = plans(pair, F(a), F(b), F(nu), F(tau))[choice]
    return route.onset if route else None


def possible(pair, a, b, nu, tau, eta, choice='two', mode='band', horizontal='hidden') -> Example | None:
    """Return a complete matching record or None. The bound is on truth alone."""
    validate(a, b, nu, tau, eta, choice, mode, horizontal)
    if mode in previous.MODES:
        return previous.possible(pair, a, b, nu, eta, choice, mode, horizontal)
    if not eligible(pair, D, horizontal):
        return None
    a, b, nu, tau, eta = map(F, (a, b, nu, tau, eta))
    radius = H if mode == 'category' else eta
    path = plans(pair, a, b, nu, tau)[choice]
    if path is None or not path.onset.admits(radius):
        return None
    x, y = path.choose(radius)
    marks = _construct(pair, a, b, x, y, choice)
    if (marks.a.lag, marks.b.lag) != (x, y) or max(abs(x), abs(y)) > nu:
        raise ArithmeticError('inconsistent true offsets')
    if category(x, tau) != category(y, tau):
        raise ArithmeticError('different direction reports')
    if mode == 'category':
        return Example(marks, None)
    ell = wrap(x + wrap(y-x)/2)
    if max(abs(wrap(t-ell)) for t in (x, y)) > eta:
        raise ArithmeticError('no common reading at the selected midpoint')
    return Example(marks, ell)
