"""R425. Can two explanations share one exact far minus facing offset?

All lengths are rational µm. The signed lag λ lies in [−δ/2,δ/2).
Each explanation has its own common shift s in the same closed report.
See docs/physics-first/r425/REPLAY.md for both interval eliminations.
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


def validate(d, a, b, lag, choice, horizontal):
    interval(d, a, b, 0, choice, horizontal)
    if type(lag) not in (F, int) or not -F(d)/2 <= lag < F(d)/2:
        raise ValueError('expected exact −δ/2 ≤ λ < δ/2. Use −δ/2 at a half step')


class Placement(NamedTuple):
    """The facing phase p and its shifted value p+s each have one half-open cell."""
    source: Span
    target: Span
    difference: F

    @property
    def shifts(self) -> Span:
        return self.target[0]-self.source[1], self.target[1]-self.source[0]

    def realize(self, d: F, a: F, b: F) -> Layout:
        """Choose an allowed shift, including a singleton, and recover both phases."""
        lo, hi = self.shifts
        s = (max(a, lo)+min(b, hi))/2
        left = max(self.source[0], self.target[0]-s)
        right = min(self.source[1], self.target[1]-s)
        if not a <= s <= b or not left < right:
            raise ValueError('placement misses the shift report')
        p = (left+right)/2
        q = p+self.difference
        return Layout(p % d, q % d, s, (self.difference+d/2) % d-d/2)


@lru_cache(maxsize=2048)
def placements(d: F, lag: F, source: str):
    """At fixed λ, translate the far cells by −(λ + wrap) before intersecting."""
    (i, j), (k, l) = (PATTERNS[c].arc(d) for c in source)
    out = defaultdict(list)
    for step in (lag-d, lag, lag+d):
        left, right = max(i, k-step), min(j, l-step)
        if left >= right:
            continue
        for (f, nf, (u, v)), (z, nz, (g, t)) in product(lifted(d), repeat=2):
            low, high = max(u, g-step), min(v, t-step)
            if low < high and low-right < d/2 and high-left > -d/2:
                item = Placement((left, right), (low, high), step)
                out[nf, nz].append((f+z, item))
    return dict(out)


def join(pair, options):
    """Join on the two saved starts, then apply each choice of gap counts."""
    for z in patterns(pair):
        df, dz = differences(pair, z)
        other = options(z[2:])
        for (f, back), first in options(z[:2]).items():
            second = other.get((f+df, back+dz), ())
            for (left, x), (right, y) in product(first, second):
                yield compatible(left, right), x, y


class Branch(NamedTuple):
    min_b: F
    max_a: F
    first: Placement
    second: Placement

    def admits(self, a, b):
        return b > self.min_b and a < self.max_a


@lru_cache(maxsize=2048)
def branches(pair, d: F, lag: F):
    """One shift per explanation. The two open intervals need not overlap."""
    found = {k: {} for k in COUNTS}
    for keys, first, second in join(pair, lambda z: placements(d, lag, z)):
        (i, j), (k, l) = first.shifts, second.shifts
        lo, hi = max(i, k), min(j, l)
        for key in keys:
            found[key].setdefault((lo, hi), Branch(lo, hi, first, second))
    result = {}
    for key, candidates in found.items():
        kept = []
        for lo, hi in sorted(candidates, key=lambda cut: (cut[0], -cut[1])):
            if not kept or hi > kept[-1].max_a:
                kept.append(candidates[lo, hi])
        result[key] = tuple(kept)
    return result


def eligible(pair, d, horizontal):
    """The same R419 movement screen. The known horizontal case can use phase zero."""
    if not FINE < d < 1 or not directions(pair):
        return False
    cells = horizontal_pairs(pair)
    return bool(cells) and (horizontal == 'hidden' or 'AA' in cells)


def possible(pair, d, a, b, lag, choice='two', horizontal='hidden') -> Witness | None:
    """Construct a witness at one exact λ for a retained order, if possible."""
    validate(d, a, b, lag, choice, horizontal)
    if not eligible(pair, d, horizontal):
        return None
    d, a, b, lag = map(F, (d, a, b, lag))
    for path in branches(pair, d, lag)[choice]:
        if path.admits(a, b):
            x, y = (side.realize(d, a, b) for side in (path.first, path.second))
            if x.lag != lag or y.lag != lag:
                raise ArithmeticError('wrong common offset')
            cells = horizontal_pairs(pair)
            return Witness('AA' if 'AA' in cells else cells[0], x, y)
    return None
