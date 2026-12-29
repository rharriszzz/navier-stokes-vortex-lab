"""R430. One observed direction and one circular reading, in exact µm.

For each compatible pair of marks, clip both offset intervals to the
reported category and independent bound. Expand each by the reading
error on the circle. Only then intersect the two reading sets and take
the union across assignments. The endpoints can be open or closed.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

from .ring_exact_lag import eligible
from .ring_intervals import COUNTS
from .ring_lag_arc import D, H, SHIFTS, _construct, wrap
from .ring_lag_band import DIRECTIONS, category, portion, validate as previous
from .ring_lag_plan import Example, Interval, rectangles

DOMAIN = Interval(-H, H, True, False)
Ranges = tuple[Interval, ...]


def validate(a, b, nu, tau, direction, eta, choice='two', horizontal='hidden'):
    previous(a, b, nu, tau, eta, choice, horizontal=horizontal)
    if direction not in DIRECTIONS:
        raise ValueError('expected negative, unresolved or positive')


def reading(ell):
    if type(ell) not in (F, int) or not -H <= ell < H:
        raise ValueError('expected an exact reading in [−0.4,0.4) µm, use −0.4 at either half step')
    return F(ell)


def contains(span: Interval, value: F) -> bool:
    return ((span.lo < value or span.left and span.lo == value) and
            (value < span.hi or span.right and value == span.hi))


def intersect(x: Interval, y: Interval) -> Interval | None:
    lo, hi = max(x.lo, y.lo), min(x.hi, y.hi)
    if lo > hi:
        return None
    left = (x.lo < lo or x.left) and (y.lo < lo or y.left)
    right = (hi < x.hi or x.right) and (hi < y.hi or y.right)
    if lo < hi or left and right:
        return Interval(lo, hi, left, right)
    return None


def merge(spans) -> Ranges:
    """A single included contact joins neighbors. Two open ends leave a hole."""
    out = []
    for x in sorted(spans, key=lambda t: (t.lo, not t.left)):
        if not out or out[-1].hi < x.lo or (
                out[-1].hi == x.lo and not (out[-1].right or x.left)):
            out.append(x)
            continue
        y = out[-1]
        if y.hi < x.hi or y.hi == x.hi and x.right:
            out[-1] = Interval(y.lo, x.hi, y.left, x.right)
    return tuple(out)


@lru_cache(maxsize=32768)
def expand(span: Interval, eta: F) -> Ranges:
    """Readings under a closed circular error bound on a nonempty interval.

    Distance must be attained by a point of the source interval. At an
    excluded end the exact limiting reading need not work.
    """
    if eta == H:
        return (DOMAIN,)
    wide = Interval(span.lo-eta, span.hi+eta, span.left, span.right)
    return merge(i for step in SHIFTS if (i := intersect(wide.shift(step), DOMAIN)))


def calibration(nu, tau, direction, eta) -> Ranges:
    """Possible readings before imposing any drawing requirements."""
    validate(0, 0, nu, tau, direction, eta)
    source = portion((-D, D), F(nu), F(tau), direction)
    return expand(source, F(eta)) if source else ()


def offsets(nu, tau, direction, ell, eta) -> Ranges:
    """All possible true offsets for an observed report, possibly two pieces."""
    validate(0, 0, nu, tau, direction, eta)
    ell = reading(ell)
    source = portion((-D, D), F(nu), F(tau), direction)
    if not source:
        return ()
    arc = expand(Interval(ell, ell, True, True), F(eta))
    return tuple(i for r in arc if (i := intersect(source, r)))


@lru_cache(maxsize=4096)
def clipped(pair, a: F, b: F, nu: F, tau: F, direction: str):
    """Keep the two explanations joined until the reading has been imposed."""
    if direction == 'unresolved' and nu != tau:
        m = min(nu, tau)
        return clipped(pair, a, b, m, m, direction)
    if direction != 'unresolved' and nu <= tau:
        return ()
    out = {}
    for left, right, keys in rectangles(pair, a, b):
        x = portion(left, nu, tau, direction)
        if x:
            y = portion(right, nu, tau, direction)
            if y:
                out.setdefault((x, y), set()).update(keys)
    return tuple((x, y, tuple(k for k in COUNTS if k in keys))
                 for (x, y), keys in out.items())


@lru_cache(maxsize=65536)
def common(x: Interval, y: Interval, eta: F) -> Ranges:
    """Both explanations can produce any reading in this intersection."""
    return tuple(t for p, q in product(expand(x, eta), expand(y, eta))
                 if (t := intersect(p, q)))


@lru_cache(maxsize=4096)
def ranges(pair, a: F, b: F, nu: F, tau: F, direction: str, eta: F):
    result = {key: set() for key in COUNTS}
    for x, y, keys in clipped(pair, a, b, nu, tau, direction):
        hit = common(x, y, eta)
        if hit:
            for key in keys:
                result[key].update(hit)
    return {k: merge(v) for k, v in result.items()}


def bands(pair, a, b, nu, tau, direction, eta, choice='two', horizontal='hidden') -> Ranges:
    """Exact reading ranges permitting this order with the specified saved counts."""
    validate(a, b, nu, tau, direction, eta, choice, horizontal)
    if not eligible(pair, D, horizontal):
        return ()
    return ranges(pair, F(a), F(b), F(nu), F(tau), direction, F(eta))[choice]


def _lags(pair, a, b, allowed, ell, choice):
    """Search in true-offset space, preferring the reading, then a common offset."""
    separate = shared = None
    for left, right, keys in rectangles(pair, a, b):
        if choice not in keys:
            continue
        x, y = Interval(*left, False, False), Interval(*right, False, False)
        if contains(x, ell) and contains(y, ell) and any(contains(t, ell) for t in allowed):
            return ell, ell
        if shared:
            continue
        for u, v in product(allowed, repeat=2):
            p, q = intersect(x, u), intersect(y, v)
            if p and q:
                same = intersect(p, q)
                if same:
                    shared = ((same.lo+same.hi)/2,)*2
                    break
                if not separate:
                    separate = (p.lo+p.hi)/2, (q.lo+q.hi)/2
    return shared or separate


def possible(pair, a, b, nu, tau, direction, ell, eta, choice='two', horizontal='hidden') -> Example | None:
    """Recover complete marks for this exact report. Use offsets() to test calibration alone."""
    validate(a, b, nu, tau, direction, eta, choice, horizontal)
    allowed = offsets(nu, tau, direction, ell, eta)
    if not allowed or not eligible(pair, D, horizontal):
        return None
    a, b, ell = F(a), F(b), F(ell)
    selected = _lags(pair, a, b, allowed, ell, choice)
    if not selected:
        return None
    marks = _construct(pair, a, b, *selected, choice)
    if (marks.a.lag, marks.b.lag) != selected:
        raise ArithmeticError('wrong true offsets')
    for x in selected:
        if abs(x) > nu or category(x, tau) != direction or abs(wrap(x-ell)) > eta:
            raise ArithmeticError('constructed record contradicts the report')
    return Example(marks, ell)
