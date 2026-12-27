"""Exact partition of the two allowances for partial reference observations."""
from fractions import Fraction as F
from functools import cache
from itertools import combinations

from .ring_coupling import FINE
from .ring_signs_regions import pieces

LETTERS = 'RLUVTPQ'


def profile(d, radius, lag):
    if not FINE < d < 1 or not radius or not lag:
        return 'off'
    w = 1-d
    hits = (radius > w, lag > w, radius > 2*w, lag > 2*w,
            radius+lag > d-w, radius > d-2*w, d > 3*w)
    return ''.join(k for k, hit in zip(LETTERS, hits, strict=True) if hit) or 'base'


def slice_at(d: F, fixed: F, axis: str):
    """Partition the free axis, retaining contacts at all in-range cuts."""
    h, w = F(d)/2, 1-d
    cuts = {w, 2*w, d-w-fixed}
    if axis == 'radius':
        cuts.add(d-2*w)
    elif axis != 'lag':
        raise ValueError('expected radius or lag')
    return pieces((F(0), h, *(q for q in cuts if 0 < q < h)))


def square(d: F):
    """One point per profile. Split ρ where the diagonal crosses a ν level."""
    h, w = d/2, 1-d
    cuts = (w, 2*w, d-2*w, d-3*w, h-w)
    result = {}
    for _, _, r in pieces((F(0), h, *(q for q in cuts if 0 < q < h))):
        for _, _, v in slice_at(d, r, 'lag'):
            result.setdefault(profile(d, r, v), (r, v))
    return result


@cache
def expression(labels: tuple[str, ...], accepted: frozenset[str]) -> str:
    """Shortest union of joint tests on the given positive-allowance profiles.

    Infer the expression from the constructive results. Independent cycle
    tests check every returned rule, including all excluded boundaries.
    """
    if not accepted:
        return 'never'
    if accepted == set(labels):
        return 'always'
    terms = {}
    for size in range(1, len(LETTERS)+1):
        for keys in combinations(LETTERS, size):
            subset = frozenset(p for p in labels if set(keys) <= set(p))
            if subset == accepted:
                return ''.join(keys)
            if subset and subset < accepted:
                terms.setdefault(subset, ''.join(keys))
    def score(parts):
        return len(parts), sum(map(len, parts)), parts

    # For each union keep the expression with fewest clauses, then letters.
    best = {frozenset(): ()}
    for subset, term in terms.items():
        for covered, previous in list(best.items()):
            new = covered | subset
            candidate = previous + (term,)
            if new not in best or score(candidate) < score(best[new]):
                best[new] = candidate
    if accepted not in best:
        raise ValueError('missing threshold in reference comparison')
    return '|'.join(best[accepted])
