"""R426. Closed circular uncertainty in a vertical grid offset, at 0.8 µm spacing.

For each compatible pair of mark assignments, retain the *product*
of feasible open lag intervals. A shared true lag uses its diagonal.
A calibration arc can meet the two intervals at different points.
All lengths are exact µm. See docs/physics-first/r426/REPLAY.md.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from typing import NamedTuple

from .ring_coupling import Witness, differences
from .ring_exact_lag import eligible, join, placements, validate as fixed
from .ring_exact_lag_regions import Band, merge, windows
from .ring_intervals import COUNTS, Span, compatible
from .ring_lag import horizontal_pairs, patterns

D = F(4, 5)
H = D/2
MODES = ('exact', 'union', 'arc')
SHIFTS = (-D, F(0), D)


def validate(a, b, ell, eta, choice='two', mode='arc', horizontal='hidden'):
    fixed(D, a, b, ell, choice, horizontal)
    if type(eta) not in (F, int) or not 0 <= eta <= H:
        raise ValueError('expected exact 0 ≤ η ≤ 2/5')
    if mode not in MODES:
        raise ValueError('unknown offset comparison')


def wrap(value: F) -> F:
    """Both raw half steps represent −0.4 µm."""
    return (value+H) % D-H


class Onset(NamedTuple):
    """First radius in the sense of an infimum. None in place of an Onset means never."""
    radius: F
    attained: bool

    def admits(self, eta: F) -> bool:
        return eta > self.radius or self.attained and eta == self.radius

    def __str__(self):
        return ('≥' if self.attained else '>') + str(self.radius)


class OffsetPair(NamedTuple):
    """Both open intervals must meet [ℓ−η,ℓ+η]. Compare their inner endpoints."""
    lower: F     # larger of the two lower endpoints
    upper: F     # smaller of the two upper endpoints
    first: Span
    second: Span

    @property
    def shared(self) -> bool:
        return self.lower < self.upper

    def score(self, ell: F) -> F:
        """A match requires η strictly above this value, even for a closed arc."""
        return max(self.lower-ell, ell-self.upper)

    def lags(self, ell: F, eta: F) -> tuple[F, F]:
        def sample(span):
            if span[0] < ell < span[1]:
                return wrap(ell)
            lo, hi = max(span[0], ell-eta), min(span[1], ell+eta)
            if not lo < hi:
                raise ArithmeticError('empty intersection with arc')
            return wrap((lo+hi)/2)
        if self.shared:
            lag = sample((self.lower, self.upper))
            return lag, lag
        return sample(self.first), sample(self.second)


@lru_cache(maxsize=4096)
def lifts(span: Span) -> tuple[Span, ...]:
    """All periodic copies needed on the unfolded arc, which lies inside [−δ,δ]."""
    lo, hi = span
    return tuple((lo+s, hi+s) for s in SHIFTS if lo+s < D and hi+s > -D)


@lru_cache(maxsize=2048)
def paths(pair, a: F, b: F):
    """Join *before* forgetting targets and jumps. Discard only dominated conditions."""
    choices = {key: {} for key in COUNTS}
    for keys, x, y in join(pair, lambda z: windows(D, a, b, z)):
        for p, q in product(lifts(x), lifts(y)):
            u, v = max(p[0], q[0]), min(p[1], q[1])
            if u-v >= D:
                continue
            for key in keys:
                at = choices[key]
                if u not in at or v > at[u].upper:
                    at[u] = OffsetPair(u, v, p, q)

    result = {}
    for key, candidates in choices.items():
        kept = []
        for t in sorted(candidates.values()):
            # An earlier path has a smaller lower endpoint. If its upper
            # endpoint is at least as large, it works whenever t does.
            if not kept or t.upper > kept[-1].upper:
                kept.append(t)
        result[key] = tuple(kept)
    return result


@lru_cache(maxsize=8192)
def routes(pair, a: F, b: F, ell: F):
    """Choose the lowest required radius, with and without a common lag."""
    result = {}
    for key, candidates in paths(pair, a, b).items():
        def score(t):
            return t.score(ell)

        common = min((t for t in candidates if t.shared), key=score, default=None)
        best = min(candidates, key=score, default=None)
        if best and score(best) < 0 and not best.shared:
            raise ArithmeticError('separate lags at zero radius')
        result[key] = dict(exact=common if common and score(common) < 0 else None,
                           union=common, arc=best)
    return result


def onset(pair, a, b, ell, choice='two', mode='arc', horizontal='hidden') -> Onset | None:
    """At what radius can this order match? Equality can work only at zero."""
    validate(a, b, ell, 0, choice, mode, horizontal)
    if not eligible(pair, D, horizontal):
        return None
    path = routes(pair, F(a), F(b), F(ell))[choice][mode]
    if path is None:
        return None
    score = path.score(ell)
    if score >= H:
        raise ArithmeticError('open interval missed by full circle')
    return Onset(max(F(0), score), score < 0)


def bands(pair, a, b, eta, choice='two', mode='arc', horizontal='hidden') -> tuple[Band, ...]:
    """All measured offsets at a given radius, preserving isolated separating points."""
    validate(a, b, 0, eta, choice, mode, horizontal)
    if not eligible(pair, D, horizontal):
        return ()
    radius = F(0) if mode == 'exact' else F(eta)
    spans = []
    for t in paths(pair, F(a), F(b))[choice]:
        if mode == 'arc' or t.shared:
            lo, hi = t.lower-radius, t.upper+radius
            if lo < hi:
                spans.append((lo, hi))
    return merge(spans, H)


def _construct(pair, a, b, x, y, choice):
    """Recover the marks afresh at the selected lags. Each explanation has its own s."""
    cells = horizontal_pairs(pair)
    for z in patterns(pair):
        df, dz = differences(pair, z)
        other = placements(D, y, z[2:])
        for (i, j), left in placements(D, x, z[:2]).items():
            right = other.get((i+df, j+dz), ())
            for (u, p), (v, q) in product(left, right):
                if choice not in compatible(u, v):
                    continue
                if not all(b > t.shifts[0] and a < t.shifts[1] for t in (p, q)):
                    continue
                return Witness('AA' if 'AA' in cells else cells[0],
                               p.realize(D, a, b), q.realize(D, a, b))
    raise ArithmeticError('projected lags lack a compatible construction')


def possible(pair, a, b, ell, eta, choice='two', mode='arc', horizontal='hidden') -> Witness | None:
    """Prefer the exact center, then a common value in the arc, then two different values."""
    validate(a, b, ell, eta, choice, mode, horizontal)
    if not eligible(pair, D, horizontal):
        return None
    a, b, ell, eta = map(F, (a, b, ell, eta))
    options = routes(pair, a, b, ell)[choice]
    route = options[mode]
    if not route or eta <= route.score(ell):
        return None
    common = options['union']
    if common and eta > common.score(ell):
        route = common
    x, y = route.lags(ell, eta)
    item = _construct(pair, a, b, x, y, choice)
    if (item.a.lag, item.b.lag) != (x, y) or max(abs(wrap(t-ell)) for t in (x, y)) > eta:
        raise ArithmeticError('wrong circular offset')
    if mode != 'arc' and x != y or mode == 'exact' and x != ell:
        raise ArithmeticError('wrong offset agreement')
    return item
