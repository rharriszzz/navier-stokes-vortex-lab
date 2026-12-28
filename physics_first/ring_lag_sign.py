"""R424. Test two explanations of one center interval and one alignment direction.

Each explanation may use its own shift s in [a,b] and its own lag λ.
When its sign is reported, the two λ must give the same answer. All
lengths are exact in µm. See docs/physics-first/r424/REPLAY.md.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from typing import NamedTuple

from .ring_coupling import FINE, Layout, Witness, differences
from .ring_hidden import PATTERNS
from .ring_intervals import COUNTS, Span, compatible, lifted, validate as interval
from .ring_lag import directions, horizontal_pairs, patterns
from .ring_signs import SIGNS, agrees

ANSWERS = ('negative', 'zero', 'positive')


def validate(d, a, b, lag, choice, horizontal, lag_sign):
    interval(d, a, b, lag, choice, horizontal)
    if lag_sign not in SIGNS:
        raise ValueError('unknown lag sign')


class Placement(NamedTuple):
    """One open interval of shifts admitting the lifted cells and a permitted q−p."""
    lo: F
    hi: F
    facing: Span
    far: Span
    target_facing: Span
    target_far: Span
    wrap: F
    band: Span

    def realize(self, d: F, a: F, b: F) -> Layout:
        """Use the specified shift if exact. Otherwise use interior midpoints."""
        s = (max(a, self.lo)+min(b, self.hi))/2
        if not a <= s <= b or not self.lo < s < self.hi:
            raise ValueError('interval misses this placement')

        def overlap(source, target):
            return max(source[0], target[0]-s), min(source[1], target[1]-s)

        u, v = overlap(self.facing, self.target_facing)
        g, t = overlap(self.far, self.target_far)
        low, high = self.band
        # Possible differences form an *open* interval. Its intersection
        # with a nonzero-width band has an interior point whenever feasible.
        step = (max(g-v, low)+min(t-u, high))/2
        p = (max(u, g-step)+min(v, t-step))/2
        q = p+step
        lag = step-self.wrap
        if not (u < p < v and g < q < t and -d/2 <= lag < d/2
                and (low < step < high or low == step == high)):
            raise ArithmeticError('failed to construct local phases')
        return Layout(p % d, q % d, s, lag)


@lru_cache(maxsize=2048)
def placements(d: F, lag: F, source: str, answer: str):
    """Eliminate both phases for a single answer, keeping all jumps and wraps.

    For each band with endpoints L,H we need q_min−p_max < H and
    q_max−p_min > L. These strict tests also cover the singleton {0}.
    A strict sign with zero allowance has an empty band.
    """
    if not lag and answer in ('negative', 'positive'):
        return {}
    left = -lag if answer in ('hidden', 'negative') else F(0)
    right = lag if answer in ('hidden', 'positive') else F(0)
    facing, far = (PATTERNS[c].arc(d) for c in source)
    (i, j), (k, l) = facing, far
    out = defaultdict(list)
    for (f, nf, first), (z, nz, second) in product(lifted(d), repeat=2):
        (u, v), (g, t) = first, second
        lower, upper = max(u-j, g-l), min(v-i, t-k)
        if lower >= upper or lower >= d/2 or upper <= -d/2:
            continue
        for r in (-d, F(0), d):
            low, high = r+left, r+right
            if max(k-j, g-v) >= high or min(l-i, t-u) <= low:
                continue
            lo = max(lower, g-j-high, u-l+low)
            hi = min(upper, v-k+high, t-i-low)
            if lo < hi and lo < d/2 and hi > -d/2:
                item = Placement(lo, hi, facing, far, first, second, r, (low, high))
                out[nf, nz].append((f+z, item))
    return dict(out)


class Branch(NamedTuple):
    min_b: F
    max_a: F
    first: Placement
    second: Placement

    def admits(self, a: F, b: F) -> bool:
        return b > self.min_b and a < self.max_a


@lru_cache(maxsize=4096)
def branches(pair, d: F, lag: F, lag_sign: str):
    """Join on both starting heights. Union only *after* matching the answer."""
    if lag_sign == 'reported':
        parts = [branches(pair, d, lag, answer) for answer in ANSWERS]
        return {key: tuple(item for part in parts for item in part[key]) for key in COUNTS}
    found = {key: {} for key in COUNTS}
    for z in patterns(pair):
        df, dz = differences(pair, z)
        other = placements(d, lag, z[2:], lag_sign)
        for (f, back), first in placements(d, lag, z[:2], lag_sign).items():
            second = other.get((f+df, back+dz), ())
            for (left, x), (right, y) in product(first, second):
                # Each open set must meet [a,b]. They need not meet one another.
                lo, hi = max(x.lo, y.lo), min(x.hi, y.hi)
                for key in compatible(left, right):
                    found[key].setdefault((lo, hi), Branch(lo, hi, x, y))
    result = {}
    for key, candidates in found.items():
        kept = []
        for lo, hi in sorted(candidates, key=lambda cut: (cut[0], -cut[1])):
            if not kept or hi > kept[-1].max_a:
                kept.append(candidates[lo, hi])
        result[key] = tuple(kept)
    return result


def possible(pair, d, a, b, lag, choice='two', horizontal='hidden',
             lag_sign='reported') -> Witness | None:
    """Construct a same-map match for a retained R419 drawing order, if feasible."""
    validate(d, a, b, lag, choice, horizontal, lag_sign)
    if not FINE < d < 1 or not directions(pair):
        return None
    xs = horizontal_pairs(pair)
    if not xs or (horizontal == 'known' and 'AA' not in xs):
        return None
    d, a, b, lag = map(F, (d, a, b, lag))
    for path in branches(pair, d, lag, lag_sign)[choice]:
        if path.admits(a, b):
            first, second = (t.realize(d, a, b) for t in (path.first, path.second))
            if not agrees(lag_sign, first.lag, second.lag):
                raise ArithmeticError('inconsistent calibration answers')
            return Witness('AA' if 'AA' in xs else xs[0], first, second)
    return None
