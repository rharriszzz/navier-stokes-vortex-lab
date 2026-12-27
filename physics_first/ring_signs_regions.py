"""The allowance square cut by four axis thresholds and two diagonal thresholds.

The driver reduces the observed truth sets to short expressions. A separate
cycle calculation in the archive tests checks them on the entire continuum.
"""
from fractions import Fraction as F
from functools import cache
from itertools import combinations, pairwise

from .ring_coupling import FINE

LETTERS = 'RLSTUV'
SPACINGS = (FINE, F(3, 4), F(4, 5), F(5, 6), F(6, 7), F(1))


def profile(d, radius, lag):
    """Letters of all strict inequalities satisfied at this point."""
    if not FINE < d < 1 or not radius or not lag:
        return 'off'
    w = 1-d
    hits = (radius > w, lag > w, radius+lag > w, radius+lag > d-w,
            radius > 2*w, lag > 2*w)
    return ''.join(k for k, hit in zip(LETTERS, hits, strict=True) if hit) or 'base'


def pieces(points):
    """Include contact separately, with one midpoint for each open interval."""
    cuts = sorted(set(points))
    for a, b in pairwise(cuts):
        yield a, a, a
        yield a, b, (a+b)/2
    yield cuts[-1], cuts[-1], cuts[-1]


def slice_at(d: F, fixed: F):
    """With either allowance fixed, partition the other (including both ends)."""
    h, w = F(d)/2, 1-d
    cuts = (w, 2*w, w-fixed, d-w-fixed)
    return pieces((F(0), h, *(q for q in cuts if 0 < q < h)))


def square(d: F):
    """One representative per truth set at this spacing, with contact tested first."""
    h, w = d/2, 1-d
    # Project the two diagonal lines through the four vertical levels.
    cuts = (w, 2*w, h-w, d-2*w, d-3*w)
    result = {}
    for _, _, r in pieces((F(0), h, *(q for q in cuts if 0 < q < h))):
        for _, _, v in slice_at(d, r):
            result.setdefault(profile(d, r, v), (r, v))
    return result


@cache
def reduce_rule(labels: tuple[str, ...], accepted: frozenset[str]):
    """Choose the shortest exact expression on feasible positive-bound profiles."""
    if not accepted:
        return 'never'
    if accepted == set(labels):
        return 'always'
    # Keep a shortest term for each subset of the accepted profiles.
    options = {}
    for length in range(1, len(LETTERS)+1):
        for letters in combinations(LETTERS, length):
            covers = frozenset(x for x in labels if set(letters) <= set(x))
            if covers == accepted:
                return ''.join(letters)
            if covers and covers < accepted:
                options.setdefault(covers, ''.join(letters))
    # A specified shift direction with either reported lag can need
    # three alternatives. Minimize term count first and then length.
    for size in range(2, len(options)+1):
        candidates = ['|'.join(options[key] for key in keys)
                      for keys in combinations(options, size)
                      if frozenset().union(*keys) == accepted]
        if candidates:
            return min(candidates, key=lambda s: (len(s), s))
    raise ValueError('thresholds do not describe the observed truth set')


def holds(rule: str, label: str) -> bool:
    if label == 'off' or rule == 'never':
        return False
    return rule == 'always' or any(set(term) <= set(label) for term in rule.split('|'))
