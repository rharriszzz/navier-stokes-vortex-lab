"""R423. Invert the mark readings for a closed interval of common center shifts.

Each explanation has its own s in the same [a,b]. For a pair of source
and reference cells, eliminate both phases first. Retain the open set
of allowable shifts, including its position relative to both endpoints.
All quantities are exact lengths in µm.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import product
from typing import NamedTuple

from .ring_coupling import FINE, Layout, Reading, Witness, check, differences
from .ring_hidden import PATTERNS
from .ring_lag import directions, horizontal_pairs, patterns

COUNTS = {'none': (), 'lower': (0,), 'two': (0, 3), 'all': (0, 1, 2, 3)}
Span = tuple[F, F]


def validate(d, a, b, lag, choice, horizontal):
    check(d, lag=lag, horizontal=horizontal)
    if (type(a) not in (F, int) or type(b) not in (F, int)
            or not -F(d)/2 <= a <= b <= F(d)/2):
        raise ValueError('expected exact endpoints −δ/2 ≤ a ≤ b ≤ δ/2')
    if choice not in COUNTS:
        raise ValueError('unknown reference counts')


def saved(reading: Reading, choice: str, reverse=False):
    """The record at the given calibration. Neither s nor its sign is reported."""
    steps, start, _ = reading.saved('both', False, reverse)
    return steps, start, tuple(reading.gaps[i] for i in COUNTS[choice])


class Placement(NamedTuple):
    """Open feasible shifts for one explanation, and data to reconstruct its phases."""
    lo: F
    hi: F
    facing: Span
    far: Span
    lifted_facing: Span
    lifted_far: Span
    wrap: F

    def realize(self, d: F, a: F, b: F, lag: F) -> Layout:
        # The intersection with [a,b] may be a single point, including ±h.
        s = (max(a, self.lo)+min(b, self.hi))/2
        if not a <= s <= b or not self.lo < s < self.hi:
            raise ValueError('shift interval misses this placement')

        def overlap(source, lifted):
            return max(source[0], lifted[0]-s), min(source[1], lifted[1]-s)

        u, v = overlap(self.facing, self.lifted_facing)
        g, k = overlap(self.far, self.lifted_far)
        step = (max(g-v, self.wrap-lag)+min(k-u, self.wrap+lag))/2
        p = (max(u, g-step)+min(v, k-step))/2
        q = p+step
        if not (u < p < v and g < q < k and -lag <= step-self.wrap <= lag
                and step-self.wrap < d/2):
            raise ArithmeticError('phase construction')
        return Layout(p % d, q % d, s, step-self.wrap)


@lru_cache(maxsize=128)
def lifted(d: F):
    """Every nonempty target cell lifted by an integer jump, before restricting s."""
    out = []
    for letter, n in product(PATTERNS, (-1, 0, 1)):
        u, v = PATTERNS[letter].arc(d)
        if u+n*d < d and v+n*d > -d:
            out.append((letter, n, (u+n*d, v+n*d)))
    return tuple(out)


@lru_cache(maxsize=2048)
def placements(d: F, lag: F, source: str):
    """Eliminate p and q using the open interval of achievable q − p.

    Source phases lie in (i,j] and (k,l]. Their target phases p+s and
    q+s lie in (u,v] and (g,t] after lifting. For each wrap r, intersect
    q−p with [r−ν,r+ν], respecting the excluded upper half step.
    """
    (i, j), (k, l) = (PATTERNS[c].arc(d) for c in source)
    out = defaultdict(list)
    for (f, nf, (u, v)), (z, nz, (g, t)) in product(lifted(d), repeat=2):
        # Both source/target intersections must have positive length.
        lower, upper = max(u-j, g-l), min(v-i, t-k)
        if lower >= upper or lower >= d/2 or upper <= -d/2:
            continue
        for r in (-d, F(0), d):
            if max(k-j, g-v) >= r+lag or min(l-i, t-u) <= r-lag:
                continue
            lo = max(lower, g-j-r-lag, u-l+r-lag)
            hi = min(upper, v-k+r+lag, t-i-r+lag)
            if lo < hi and lo < d/2 and hi > -d/2:
                item = Placement(lo, hi, (i, j), (k, l), (u, v), (g, t), r)
                out[nf, nz].append((f+z, item))
    return dict(out)


@cache
def compatible(left: str, right: str):
    """Compare only the selected counts, even when the full reference cells differ."""
    def counts(cells):
        return tuple(g for k in cells for g in (PATTERNS[k].negative, PATTERNS[k].positive))
    u, v = counts(left), counts(right)
    return tuple(key for key, fields in COUNTS.items() if all(u[j] == v[j] for j in fields))


class Branch(NamedTuple):
    """The two endpoint tests are independent. A common value of s is unnecessary."""
    min_b: F
    max_a: F
    first: Placement
    second: Placement

    def admits(self, a: F, b: F) -> bool:
        return b > self.min_b and a < self.max_a


@lru_cache(maxsize=2048)
def branches(pair, d: F, lag: F):
    """Join on the corrected starting counts and keep nonredundant endpoint tests."""
    found = {k: {} for k in COUNTS}
    for z in patterns(pair):
        df, dz = differences(pair, z)
        other = placements(d, lag, z[2:])
        for (f, back), first in placements(d, lag, z[:2]).items():
            second = other.get((f+df, back+dz), ())
            for (left, x), (right, y) in product(first, second):
                lo, hi = max(x.lo, y.lo), min(x.hi, y.hi)
                # Even lo >= hi can work, if [a,b] reaches both open intervals.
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


def possible(pair, d, a, b, lag, choice='two', horizontal='hidden') -> Witness | None:
    """Return one conflict, if possible, for an R419 order and calibration report."""
    validate(d, a, b, lag, choice, horizontal)
    if not FINE < d < 1 or not directions(pair):
        return None
    xs = horizontal_pairs(pair)
    if not xs or (horizontal == 'known' and 'AA' not in xs):
        return None
    d, a, b, lag = map(F, (d, a, b, lag))
    for path in branches(pair, d, lag)[choice]:
        if path.admits(a, b):
            x = 'AA' if 'AA' in xs else xs[0]
            return Witness(x, path.first.realize(d, a, b, lag),
                           path.second.realize(d, a, b, lag))
    return None
