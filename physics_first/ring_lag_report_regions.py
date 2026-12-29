"""R430. Partition readings by the complete sets of orders still possible."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise
from typing import NamedTuple

from .ring_intervals_query import geometry
from .ring_lag_report import (COUNTS, H, Interval, calibration, contains,
                              intersect, ranges, reading, validate)

# Four tuples of geometry numbers, in the order none, lower, two, all.
Masks = tuple[tuple[int, ...], ...]


class Piece(NamedTuple):
    span: Interval
    masks: Masks | None   # None means the calibration itself is impossible.


def _join(pieces):
    """Join adjacent atoms only if every selected order set is unchanged."""
    out = []
    for span, masks in pieces:
        if out and out[-1].masks == masks:
            old = out.pop().span
            span = Interval(old.lo, span.hi, old.left, span.right)
        out.append(Piece(span, masks))
    return tuple(out)


@lru_cache(maxsize=2048)
def _partition(a, b, nu, tau, direction, eta):
    valid = calibration(nu, tau, direction, eta)
    views = {n: ranges(pair, a, b, nu, tau, direction, eta)
             for n, pair in sorted(geometry().items())} if valid else {}
    cuts = {-H, H}
    for span in valid:
        cuts.update((span.lo, span.hi))
    for choices in views.values():
        for spans in choices.values():
            for span in spans:
                cuts.update((span.lo, span.hi))

    def at(ell):
        if not any(contains(s, ell) for s in valid):
            return None
        return tuple(tuple(n for n, v in views.items() if any(contains(s, ell) for s in v[key]))
                     for key in COUNTS)

    atoms = []
    for lo, hi in pairwise(sorted(cuts)):
        atoms.append(Piece(Interval(lo, lo, True, True), at(lo)))
        atoms.append(Piece(Interval(lo, hi, False, False), at((lo+hi)/2)))
    return _join(atoms)


def partition(a, b, nu, tau, direction, eta, numbers=None) -> tuple[Piece, ...]:
    """All ℓ in [−h,h), including impossible reports and isolated contacts."""
    validate(a, b, nu, tau, direction, eta)
    parts = _partition(F(a), F(b), F(nu), F(tau), direction, F(eta))
    if numbers is None:
        return parts
    pool = set(numbers)
    return _join(Piece(s, None if m is None else tuple(tuple(n for n in hit if n in pool)
                                                       for hit in m)) for s, m in parts)


def decisions(a, b, nu, tau, direction, ell, eta) -> Masks | None:
    """Distinguish an impossible report from four empty match lists."""
    ell = reading(ell)
    for span, masks in partition(a, b, nu, tau, direction, eta):
        if contains(span, ell):
            return masks
    raise ArithmeticError('uncovered reading')


def union(a, b, nu, tau, eta) -> Masks:
    """An order may match on any report. Union before counting or matching."""
    validate(a, b, nu, tau, 'unresolved', eta)
    a, b, nu, tau, eta = map(F, (a, b, nu, tau, eta))
    result = [[] for _ in COUNTS]
    for n, pair in sorted(geometry().items()):
        m = min(nu, tau)
        possible = [ranges(pair, a, b, m, m, 'unresolved', eta)]
        if nu > tau:
            possible.extend(ranges(pair, a, b, nu, tau, d, eta) for d in ('negative', 'positive'))
        for i, key in enumerate(COUNTS):
            if any(p[key] for p in possible):
                result[i].append(n)
    return tuple(map(tuple, result))


def minimum(masks: Masks, numbers) -> str:
    """Audit the nested choices for a nonempty selection of eligible orders."""
    pool = set(numbers)
    return next((str(len(fields)) for fields, group in zip(COUNTS.values(), masks, strict=True)
                 if pool.isdisjoint(group)), 'fail')


def narrow(case, allowed):
    """Short tests for the three signed orders. Each letter is a hit by either piece of T."""
    def hit(lo, hi, left=False, right=False):
        window = Interval(F(lo), F(hi), left, right)
        return any(intersect(x, window) for x in allowed)

    if not allowed:
        return None
    if case == 'A':
        n, p = hit('-.25', 0, True), hit(0, '.25', right=True)
        l, r = hit('-.25', '-.2', True), hit('.2', '.25', right=True)
        z = hit('-.15', '.15')
        four = n and p or z and (l or r)
        two = r or n and (p or z)
        lower = l or two
        none = lower or hit('-.2', 0) or hit('.05', '.25', right=True)
    elif case == 'B':
        n, p = hit('-.2', 0, True), hit(0, '.2', right=True)
        z = hit('-.001', '.001')
        four = hit('-.2', 0) and hit(0, '.2')
        two = n and hit(0, '.2')
        lower = p and (n or z)
        none = p or z and hit('-.2', '-.199', True)
    else:
        raise ValueError('expected Narrow example A or B')
    return none, lower, two, four
