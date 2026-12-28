"""R424. Exact rules and least counts for the recorded lag sign.

A rule is a union of clauses. A clause requires every strict test
in it. All also require ⅔ < δ < 1 and ν > 0. Coefficients refer to
δ, w = 1−δ, a, b, ν in that order. See r424/REPLAY.md.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement

from . import ring_intervals_regions as earlier
from .ring_coupling import FINE
from .ring_intervals import COUNTS
from .ring_intervals_regions import CROSS, OUTSIDE, Rule, holds, with_tests
from .ring_signs_regions import pieces

TESTS = {
    **earlier.TESTS,
    'ν-a > w': (0, -1, -1, 0, 1),
    'b+ν > w': (0, -1, 0, 1, 1),
    'ν > a':   (0, 0, -1, 0, 1),
    'b > -ν':  (0, 0, 0, 1, 1),
}


def reflect(rule: Rule) -> Rule:
    """Replace [a,b] by [−b,−a] without changing the lag sign."""
    names = {v: k for k, v in TESTS.items()}
    reverse = {k: names[d, w, -b, -a, v] for k, (d, w, a, b, v) in TESTS.items()}
    return tuple(tuple(reverse[test] for test in clause) for clause in rule)


# The shared column is the union over reported answers, with redundant
# clauses removed. The independent cycle check also forms this union directly.
V, H = 'ν > w', 'ν > 2w'
DV = with_tests(OUTSIDE, V)
CENTRAL = OUTSIDE + with_tests(CROSS, V)
OUTER = with_tests(OUTSIDE + CROSS, V)
SIDE = CROSS + DV
NEG = (('b > w',), ('a < 0', 'ν-a > w'))
POS = DV + (('a < 0', 'b+ν > -w'), ('b > w', 'b+ν > δ-w'))
EDGE = ((H, 'ν-a > δ-w'), (H, 'b > w', 'a-ν < w'))
NEAR = ((H, 'b > w', 'ν > a'),)
FAR = ((H, 'b > 2w', 'ν > a'),)
NEVER = ()


def rules():
    """Start with hidden λ, then record each answer and their union separately."""
    out = {}
    for (n, key), rule in earlier.RULES.items():
        out[n, key, 'hidden'] = rule
        out[n, key, 'zero'] = NEVER
        out[n, key, 'reported'] = rule
        out[n, key, 'negative'] = rule
        out[n, key, 'positive'] = NEVER

    for n in (177, 1425):
        out[n, 'none', 'negative'] = reflect(NEG) if n == 177 else NEG
        for sign in ('negative', 'reported'):
            out[n, 'two', sign] = CENTRAL
            out[n, 'all', sign] = with_tests(earlier.RULES[n, 'all'], V)
    out[177, 'lower', 'negative'] = reflect(NEG)
    out[481, 'lower', 'negative'] = reflect(NEG) + (('b > 0', 'a < δ-2w'),)
    out[1425, 'lower', 'negative'] = CENTRAL

    for n in (177, 481, 1425, 1577):
        first = n in (177, 481)
        out[n, 'none', 'positive'] = reflect(POS) if first else POS
        out[n, 'lower', 'positive'] = reflect(POS) if first else SIDE
        out[n, 'two', 'positive'] = OUTER
        out[n, 'all', 'positive'] = with_tests(earlier.RULES[n, 'all'], V)

    for n in (22, 1893):
        for sign in ('negative', 'reported'):
            out[n, 'none', sign] = DV
        out[n, 'none', 'positive'] = EDGE if n == 22 else reflect(EDGE)
        out[n, 'lower', 'positive'] = NEAR if n == 22 else reflect(EDGE)
        out[n, 'two', 'positive'] = NEAR if n == 22 else reflect(NEAR)
        out[n, 'all', 'positive'] = FAR if n == 22 else reflect(FAR)
    return out


RULES = rules()


@lru_cache(maxsize=8192)
def profile(d: F, a: F, b: F, lag: F) -> frozenset[str]:
    if not FINE < d < 1 or not lag:
        return frozenset()
    return frozenset(name for name, (i, j, k, l, m) in TESTS.items()
                     if i*d+j*(1-d)+k*a+l*b+m*lag > 0)


def selected(numbers, yes, choice, lag_sign):
    """Filter only the eligible geometries for this map, measurement and horizontal case."""
    return tuple(n for n in numbers if holds(RULES[n, choice, lag_sign], yes))


def minimum(numbers, yes, lag_sign) -> int | None:
    """Least number of saved counts in the four nested choices. None means all fail."""
    return next((len(fields) for key, fields in COUNTS.items()
                 if not selected(numbers, yes, key, lag_sign)), None)


def separation(d: F, lag: F, numbers, choice, lag_sign) -> tuple[tuple[F, F], ...]:
    """Maximal closed ranges of s. The full report must fit inside a single range.

    At fixed d and ν, each active clause forbids a < L and b > R.
    Its complement requires a ≥ L or b ≤ R. Split each remaining
    interval and discard only contained intervals, never union overlaps.
    """
    h = F(d)/2
    ranges = {(-h, h)}
    if not FINE < d < 1 or not lag:
        return tuple(ranges)
    for n in numbers:
        for clause in RULES[n, choice, lag_sign]:
            # Beyond the box means that the corresponding test is automatic.
            left, right = d, -d
            for name in clause:
                i, j, k, l, m = TESTS[name]
                bound = i*d+j*(1-d)+m*lag
                if k:
                    left = min(left, bound)
                elif l:
                    right = max(right, -bound)
                elif bound <= 0:
                    break
            else:
                parts = {(a, min(b, right)) for a, b in ranges if a <= right}
                parts.update((max(a, left), b) for a, b in ranges if left <= b)
                ranges = {(a, b) for a, b in parts if not any(
                    c <= a and b <= e and (c, e) != (a, b) for c, e in parts)}
    return tuple(sorted(ranges))


def slice_at(d: F, a: F | None, b: F | None, lag: F | None):
    """Every possible transition, retaining contacts and the two domain boundaries."""
    h, w = F(d)/2, 1-d
    values = [a, b, lag]
    if values.count(None) != 1:
        raise ValueError('a slice requires exactly one free parameter')
    axis = values.index(None)
    lo, hi = ((-h, b), (a, h), (F(0), h))[axis]
    cuts = {lo, hi}
    for i, j, *terms in TESTS.values():
        slope = terms[axis]
        if slope:
            offset = i*d+j*w+sum(t*q for t, q in zip(terms, values, strict=True) if q is not None)
            edge = -offset/slope
            if lo < edge < hi:
                cuts.add(edge)
    return pieces(cuts)


def reports(d: F, lag: F):
    """Test every endpoint level at this spacing and allowance, including singletons."""
    h, w = d/2, 1-d
    levels = (w, 2*w, d-2*w, w+lag, d-w-lag, w-lag, lag)
    cuts = {F(0), h, -h, *(s*t for s in (-1, 1) for t in levels if -h < t < h)}
    return combinations_with_replacement([t for _, _, t in pieces(cuts)], 2)


def representatives():
    """Short rational examples only. An independent cycle proof certifies coverage."""
    found = {}
    for d in map(F, ('.8', '.7', '.75', '.775', '.81', '5/6', '6/7', '.9')):
        w, h = 1-d, d/2
        levels = (F(0), h, w, 2*w, d-2*w)
        cuts = {F(0), h, w, h-w, w/2, *(v for t in levels for v in
                (t, t-w, w-t, d-w-t) if 0 < v < h)}
        for _, _, lag in pieces(cuts):
            for a, b in reports(d, lag):
                found.setdefault(profile(d, a, b, lag), (d, a, b, lag))
    return found
