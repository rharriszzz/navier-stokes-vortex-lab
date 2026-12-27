"""R405. Resolve every first-match tie on both axes of the allowance plane."""
from dataclasses import dataclass, replace
from itertools import combinations, pairwise, product

from .ring_contact import scaled
from .ring_frontier import Bounds, add
from .ring_radius import require
from .ring_registration import divide
from .ring_separation import Projection, ZERO


@dataclass(frozen=True)
class Piece:
    """A point, an open interval with two one-sided limits, or a constant tail."""

    lo: Projection
    hi: Projection | None
    left: Projection
    right: Projection
    winners: frozenset[Bounds]

    @property
    def kind(self) -> str:
        if self.hi is None:
            return 'tail'
        return 'point' if self.lo == self.hi else 'open'

    @property
    def slope4(self) -> int | None:
        if self.kind == 'point':
            return None
        if self.kind == 'tail':
            return 0
        dx, dy = self.hi-self.lo, self.right-self.left
        for slope in (0, -1, -2, -8, -16):
            if scaled(dx, slope) == scaled(dy, 4):
                return slope
        raise ValueError('unexpected slope')


def intersections(pool: set[Bounds], given: str) -> set[Projection]:
    """All intersections of h + n g = d for n in {0,2,4}, also g = 0."""
    intercepts = {0: {b.spacing for b in pool}, 2: {b.two for b in pool},
                  4: {b.four for b in pool}}
    events = {ZERO}
    if given == 'h':
        events.update(*intercepts.values())
    for m, n in combinations(intercepts, 2):
        for d, e in product(intercepts[m], intercepts[n]):
            if e >= d:
                g = divide(e-d, n-m)
                events.add(g if given == 'g' else d-scaled(g, m))
    return events


def first(pool: set[Bounds], given: str, x: Projection) -> Piece:
    """Minimum over eligible orders, preserving the full set of minimizers."""
    require(given in ('h', 'g'), 'unknown independent variable')
    evaluate = Bounds.at_spacing if given == 'h' else Bounds.at_shift
    costs = {b: y for b in pool if (y := evaluate(b, x)) is not None}
    require(costs, 'outside finite domain')
    y = min(costs.values())
    return Piece(x, x, y, y, frozenset(b for b in costs if costs[b] == y))


def interval(pool: set[Bounds], given: str, lo: Projection, hi: Projection) -> Piece:
    """Adjacent events. A new order can enter at hi below the left limit."""
    mid = first(pool, given, divide(add(lo, hi), 2))
    evaluate = Bounds.at_spacing if given == 'h' else Bounds.at_shift
    (left, right), = {(evaluate(b, lo), evaluate(b, hi)) for b in mid.winners}
    require(left is not None and right is not None and
            left-right == scaled(left-mid.left, 2), 'missed a crossing')
    part = Piece(lo, hi, left, right, mid.winners)
    allowed = (0, -1, -2) if given == 'h' else (0, -8, -16)
    require(part.slope4 in allowed, 'wrong linear piece')
    return part


def sweep(bounds: set[Bounds], given: str) -> list[Piece]:
    """From first spacing to first zero shift, or over all nonnegative g.

    An order with larger spacing than the least zero-shift h cannot win
    on either range. For g, keep changes of ties even on the final flat.
    """
    require(given in ('h', 'g'), 'unknown independent variable')
    if not bounds:
        return []
    start = min(b.spacing for b in bounds)
    stop = min(b.at_shift(ZERO) for b in bounds)
    pool = {b for b in bounds if b.spacing <= stop}
    if given == 'g':
        stop = max(b.at_spacing(start) for b in pool if b.spacing == start)
        start = ZERO
    cuts = sorted({start, stop} | {v for v in intersections(pool, given) if start < v < stop})
    result = [first(pool, given, start)]
    for lo, hi in pairwise(cuts):
        piece = interval(pool, given, lo, hi)
        point = result[-1]
        end = first(pool, given, hi)
        require(point.left == piece.left and point.winners >= piece.winners,
                'missing right-hand winner')
        require(end.left <= piece.right and (end.left < piece.right or end.winners >= piece.winners),
                'missing left-hand winner')
        require(given == 'h' or end.left == piece.right, 'inverse discontinuity')
        if (len(result) > 1 and result[-2].winners == point.winners == piece.winners and
                result[-2].slope4 == piece.slope4 and result[-2].right == piece.left):
            result[-2:] = [replace(piece, lo=result[-2].lo, left=result[-2].left)]
        else:
            result.append(piece)
        result.append(end)
    if given == 'g':
        last = result[-1]
        require(last.winners == {b for b in pool if b.spacing == last.left},
                'incomplete final tie')
        result.append(replace(last, hi=None))
    return result
