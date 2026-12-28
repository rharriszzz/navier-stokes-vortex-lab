"""R425. Invert the reference report for the entire set of common lags."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from typing import NamedTuple

from .ring_exact_lag import COUNTS, FINE, PATTERNS, branches, eligible, join, lifted, possible, validate
from .ring_lag_sign import possible as with_sign
from .ring_lag_sign_regions import RULES, TESTS
from .ring_signs import sign


class Band(NamedTuple):
    """Open at both ends, except that a wrapped −δ/2 may be included."""
    lo: F
    hi: F
    closed: bool = False

    def contains(self, lag):
        return self.lo < lag < self.hi or self.closed and lag == self.lo

    def __str__(self):
        return ('[' if self.closed else '(') + f'{self.lo},{self.hi})'

    def sample(self, sign, bound):
        """A shared signed lag of magnitude at most bound. Neither sign includes zero."""
        if sign == 'zero':
            return F(0) if self.contains(0) else None
        if sign not in ('negative', 'positive'):
            raise ValueError('unknown sign')
        left, right = (-bound, F(0)) if sign == 'negative' else (F(0), bound)
        low, high = max(left, self.lo), min(right, self.hi)
        if low < high:
            return (low+high)/2
        return None


@lru_cache(maxsize=1024)
def windows(d: F, a: F, b: F, source: str):
    """Eliminate both phases and s. Keep every open interval for q−p minus a wrap."""
    (i, j), (k, l) = (PATTERNS[c].arc(d) for c in source)
    out = defaultdict(list)
    for (f, nf, (u, v)), (z, nz, (g, t)) in product(lifted(d), repeat=2):
        if max(u-j, g-l) >= b or min(v-i, t-k) <= a:
            continue
        low = max(k-j, g-v, g-j-b, k-v+a)
        high = min(l-i, t-u, l+b-u, t-a-i)
        if low < high:
            for wrap in (-d, F(0), d):
                if low-wrap < d/2 and high-wrap > -d/2:
                    out[nf, nz].append((f+z, (low-wrap, high-wrap)))
    return dict(out)


def merge(spans, half: F):
    """Join only strictly overlapping intervals, then clip to [−h,h)."""
    joined = []
    for lo, hi in sorted(spans):
        if joined and lo < joined[-1][1]:
            joined[-1] = joined[-1][0], max(joined[-1][1], hi)
        else:
            joined.append((lo, hi))
    return tuple(Band(max(-half, lo), min(half, hi), lo < -half)
                 for lo, hi in joined if lo < half and hi > -half)


@lru_cache(maxsize=2048)
def intervals(pair, d: F, a: F, b: F):
    """Intersect before taking the union. Agreeing just on the sign is weaker."""
    out = {key: set() for key in COUNTS}
    for keys, x, y in join(pair, lambda z: windows(d, a, b, z)):
        lo, hi = max(x[0], y[0]), min(x[1], y[1])
        if lo < hi:
            for key in keys:
                out[key].add((lo, hi))
    return {key: merge(spans, d/2) for key, spans in out.items()}


def bands(pair, d, a, b, choice='two', horizontal='hidden') -> tuple[Band, ...]:
    """All exact signed values producing a conflict on one retained geometry."""
    validate(d, a, b, 0, choice, horizontal)
    if not eligible(pair, d, horizontal):
        return ()
    return intervals(pair, F(d), F(a), F(b))[choice]


class Limits(NamedTuple):
    """Each bound admits a match strictly above its threshold. A threshold h means never."""
    sign: F
    common: F


def sign_limit(n, d, a, b, choice, direction):
    """Substitute the center interval into the R424 rule, leaving only ν unknown."""
    best = F(d)/2
    if not FINE < d < 1:
        return best
    for clause in RULES[n, choice, direction]:
        cut = F(0)
        for test in clause:
            i, j, k, l, slope = TESTS[test]
            base = i*d+j*(1-d)+k*a+l*b
            if slope == 1:
                cut = max(cut, -base)
            elif slope != 0:
                raise ArithmeticError('unexpected R424 slope')
            elif base <= 0:
                break
        else:
            best = min(best, cut)
    return best


def limits(n, pair, d, a, b, choice, direction) -> Limits:
    """When does a common value work? When does sharing only its sign work?"""
    if direction not in ('negative', 'zero', 'positive'):
        raise ValueError('unknown lag sign')
    common = F(d)/2
    for band in bands(pair, d, a, b, choice):
        if band.contains(0):
            raise ArithmeticError('zero-lag conflict')
        if direction == 'negative' and band.lo < 0:
            common = min(common, -band.hi)
        if direction == 'positive' and band.hi > 0:
            common = min(common, band.lo)
    earlier = sign_limit(n, d, a, b, choice, direction)
    if earlier > common:
        raise ArithmeticError('common lag outside sign-only answer')
    return Limits(earlier, common)


def separation(pairs, d, lag, choice='two', horizontal='hidden'):
    """Maximal closed intervals for the center report at a fixed common lag."""
    validate(d, 0, 0, lag, choice, horizontal)
    h = F(d)/2
    ranges = {(-h, h)}
    for pair in pairs:
        if not eligible(pair, d, horizontal):
            continue
        for path in branches(pair, F(d), F(lag))[choice]:
            # Avoid a match by keeping the whole report on one side.
            left, right = path.max_a, path.min_b
            parts = {(a, min(b, right)) for a, b in ranges if a <= right}
            parts.update((max(a, left), b) for a, b in ranges if left <= b)
            ranges = {(a, b) for a, b in parts if not any(
                c <= a and b <= e and (a, b) != (c, e) for c, e in parts)}
    return tuple(sorted(ranges))


MODES = ('exact', 'union', 'sign')


def minimum(numbers, masks):
    """Least count among the four saved choices. None means even all four fail."""
    return next((len(fields) for key, fields in COUNTS.items()
                 if not numbers.intersection(masks[key])), None)


def check_report(d, a, b, lag, bound, choice='two', horizontal='hidden'):
    validate(d, a, b, lag, choice, horizontal)
    if type(bound) not in (int, F) or not abs(lag) <= bound <= F(d)/2:
        raise ValueError('expected exact |λ| ≤ ν ≤ δ/2')


def match(n, pair, d, a, b, lag, bound, choice):
    """Return a witness or None for each test on one geometry, before the x filter."""
    check_report(d, a, b, lag, bound, choice)
    direction = sign(lag)
    ranges = bands(pair, d, a, b, choice)
    fixed = possible(pair, d, a, b, lag, choice)
    if bool(fixed) != any(t.contains(lag) for t in ranges):
        raise ArithmeticError('fixed lag and projected bands disagree')
    common = fixed
    if not common:
        for band in ranges:
            sample = band.sample(direction, bound)
            if sample is not None:
                common = possible(pair, d, a, b, sample, choice)
                if not common:
                    raise ArithmeticError('missing common-lag construction')
                break
    earlier = with_sign(pair, d, a, b, bound, choice, lag_sign=direction)
    previous, shared = limits(n, pair, d, a, b, choice, direction)
    if (bool(common), bool(earlier)) != (bound > shared, bound > previous):
        raise ArithmeticError('strict thresholds and constructions disagree')
    return dict(exact=fixed, union=common, sign=earlier)


def plan(pairs, d, a, b, bound):
    """Choose counts before seeing λ. Save its value or its sign in every record."""
    check_report(d, a, b, 0, bound)
    result = {'value': {}, 'sign': {}}
    for key in COUNTS:
        common, prior = set(), set()
        for n, pair in pairs.items():
            for sy in ('negative', 'positive'):
                old, shared = limits(n, pair, d, a, b, key, sy)
                if bound > old:
                    prior.add(n)
                if bound > shared:
                    common.add(n)
        result['value'][key] = tuple(sorted(common))
        result['sign'][key] = tuple(sorted(prior))
    return result
