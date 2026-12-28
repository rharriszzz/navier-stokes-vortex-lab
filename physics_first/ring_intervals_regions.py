"""R423. Short strict conditions for the four records, checked independently by cycles.

In addition to these tests every match requires ⅔ < δ < 1 and ν > 0.
Each clause is a conjunction. Any one clause suffices. The coefficients
give the positive side of the printed test, in order δ, w, a, b, ν.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement

from .ring_coupling import FINE
from .ring_signs_regions import pieces

TESTS = {
    'a < 0':       (0,  0, -1, 0, 0),
    'b > 0':       (0,  0,  0, 1, 0),
    'a < -w':      (0, -1, -1, 0, 0),
    'b > w':       (0, -1,  0, 1, 0),
    'a < w':       (0,  1, -1, 0, 0),
    'b > -w':      (0,  1,  0, 1, 0),
    'a < -2w':     (0, -2, -1, 0, 0),
    'b > 2w':      (0, -2,  0, 1, 0),
    'a < δ-2w':    (1, -2, -1, 0, 0),
    'b > 2w-δ':    (1, -2,  0, 1, 0),
    'a-ν < w':     (0,  1, -1, 0, 1),
    'b+ν > -w':    (0,  1,  0, 1, 1),
    'ν-a > δ-w':  (-1,  1, -1, 0, 1),
    'b+ν > δ-w':  (-1,  1,  0, 1, 1),
    'ν > w':       (0, -1,  0, 0, 1),
    'ν > 2w':      (0, -2,  0, 0, 1),
    'δ > 3w':      (1, -3,  0, 0, 0),
}
Rule = tuple[tuple[str, ...], ...]


def reflect(rule: Rule) -> Rule:
    """Replace [a,b] by [−b,−a]."""
    names = {coefficients: label for label, coefficients in TESTS.items()}
    reverse = {key: names[d, w, -b, -a, v] for key, (d, w, a, b, v) in TESTS.items()}
    return tuple(tuple(reverse[k] for k in clause) for clause in rule)


def with_tests(rule: Rule, *tests: str) -> Rule:
    return tuple((*clause, *tests) for clause in rule)


OUTSIDE = (('a < -w',), ('b > w',))
CROSS = (('a < 0', 'b > 0'),)
REACH = (('a < -w',), ('b > 0',))
OUTER = (('a < -2w',), ('b > w', 'a < δ-2w'))
FULL = OUTER + CROSS + (('a < -w', 'b > -w'),)
WIDE = with_tests((('a < -2w',), ('b > 2w',)), 'ν > 2w')
FREE = with_tests(OUTSIDE, 'ν > w') + (('b > w', 'a-ν < w'), ('a < -w', 'ν-a > δ-w'))

# Columns are no counts, lower facing, lower facing and upper far, all four.
GROUPS = (
    ((177, 481), REACH, REACH, OUTSIDE+CROSS, FULL),
    ((1425, 1577), reflect(REACH), OUTSIDE+CROSS, OUTSIDE+CROSS, reflect(FULL)),
    ((22,), FREE, with_tests(OUTER, 'ν > w'), with_tests(OUTER, 'ν > w', 'δ > 3w'), WIDE),
    ((1893,), reflect(FREE), with_tests(OUTSIDE, 'ν > w'),
     with_tests(reflect(OUTER), 'ν > w', 'δ > 3w'), WIDE),
    ((2205,), OUTSIDE, OUTSIDE, OUTSIDE, WIDE),
)
RULES = {(n, key): rule for group, *rules in GROUPS for n in group
         for key, rule in zip(('none', 'lower', 'two', 'all'), rules, strict=True)}


def describe(rule: Rule) -> str:
    return ' or '.join(' and '.join(clause) for clause in rule)


def holds(rule: Rule, yes: frozenset[str]) -> bool:
    return any(yes.issuperset(clause) for clause in rule)


@lru_cache(maxsize=8192)
def profile(d: F, a: F, b: F, lag: F) -> frozenset[str]:
    """The strict tests that hold at the reported values. Empty outside the active range."""
    if not FINE < d < 1 or not lag:
        return frozenset()
    w = 1-d
    return frozenset(name for name, (i, j, k, l, m) in TESTS.items()
                     if i*d+j*w+k*a+l*b+m*lag > 0)


def separation(d: F, choice: str, measurement: str) -> tuple[tuple[F, F], ...]:
    """Across all ten maps with positive ν, [a,b] must fit in one listed interval.

    These closed intervals may overlap. Combining two of them would allow
    a pair of shifts which no single constituent interval contains.
    """
    h, w = F(d)/2, 1-d
    if not FINE < d < 1:
        return ((-h, h),)
    zero = F(0)
    left, right = (-w, zero), (zero, w)
    combined = measurement == 'combined'
    if choice == 'none':
        return (right,) if combined else ((zero, zero),)
    if choice == 'lower' and not combined:
        return (left,)
    if choice != 'all':
        return left, right
    t = d-2*w
    if combined:
        outer = ((-h, -t),) if t <= h else ()
        return (*outer, left, right, (w, min(2*w, h)))
    k = max(w, t)
    if k <= h:
        return (-h, -k), left, right, (k, h)
    return left, right


def slice_at(d: F, a: F | None, b: F | None, lag: F | None):
    """Every possible transition of a single unknown, including both ends as points."""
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
            intercept = i*d+j*w+sum(t*q for t, q in zip(terms, values, strict=True)
                                    if q is not None)
            edge = -intercept/slope
            if lo < edge < hi:
                cuts.add(edge)
    return pieces(cuts)


def reports(d: F, lag: F):
    """Candidate intervals at every endpoint cut, including exact values."""
    h, w = d/2, 1-d
    levels = (w, 2*w, d-2*w, w+lag, d-w-lag)
    cuts = {F(0), h, -h, *(s*t for s in (-1, 1) for t in levels if -h < t < h)}
    return combinations_with_replacement([t for _, _, t in pieces(cuts)], 2)


def representatives():
    """Find small rational examples. The independent proof checks coverage.

    At fixed δ the moving positive endpoint cuts w+ν and δ−w−ν
    meet at h−w. Include their crossings with all fixed levels.
    This list of spacings is only for choosing examples.
    """
    found = {}
    for d in map(F, ('.8', '.7', '.75', '.775', '.81', '5/6', '6/7', '.9')):
        w, h = 1-d, d/2
        levels = (F(0), h, w, 2*w, d-2*w)
        cuts = {F(0), h, w, h-w, *(v for t in levels for v in (t-w, d-w-t) if 0 < v < h)}
        if 2*w < h:
            cuts.add(2*w)
        for _, _, lag in pieces(cuts):
            for a, b in reports(d, lag):
                found.setdefault(profile(d, a, b, lag), (d, a, b, lag))
    return found
