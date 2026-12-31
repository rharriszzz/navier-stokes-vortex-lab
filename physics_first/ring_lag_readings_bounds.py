"""Exact upper limits on a signed difference, as functions of ε (µm).

Within one feasible component an upper limit is a minimum of lines.
Take a maximum over components, transitions and signs. Keep the two
different contact rules at ties. See r436/REPLAY.md for the proof.
"""
from fractions import Fraction as F
from itertools import combinations, pairwise, product
from typing import NamedTuple

from .ring_lag_arc import Onset
from .ring_lag_edges_inverse import ZERO
from .ring_lag_report import Interval, merge
from .ring_lag_zero_constraints import R, Z, Rows, drop, extent

W = Z+1  # the second zero, after the step variables have been eliminated


class Line(NamedTuple):
    base: F
    rate: int = 0
    strict: bool = False

    def at(self, error):
        return self.base + self.rate*error


class Peak(NamedTuple):
    value: F
    attained: bool
    transition: int  # one-based index of the first check, 0 for fewer than two
    sign: int        # +1 for z[i+1]−z[i], −1 for its opposite, 0 if absent


class Piece(NamedTuple):
    span: Interval
    line: Line
    transition: int
    sign: int


class Limit(NamedTuple):
    """One orientation and one feasible alternative. All its lines are required."""
    transition: int
    sign: int
    start: Onset
    lines: tuple[Line, ...]

    def active(self, error):
        # A strict inequality at a tied upper end forbids contact.
        return min(self.lines, key=lambda l: (l.at(error), not l.strict, l.rate))

    def first(self, required: Onset, maximum: F, close=False) -> Onset | None:
        """First ε where this upper end permits the R435 lower requirement."""
        need = self.start.radius, not self.start.attained
        for a, b, strict in self.lines:
            # At equality BOTH the lower requirement and this end must include it.
            open_end = not required.attained or strict and not close
            diff = required.radius-a
            if b:
                need = max(need, (diff/b, open_end))
            elif diff > 0 or diff == 0 and open_end:
                return None
        if need > (maximum, False):
            return None
        return Onset(need[0], not need[1])


def _ends(rows, signed):
    """Upper bounds for one signed position, with ε in coordinate R."""
    for i, j, c, strict in rows:
        if i == signed:
            if j not in (0, -R):
                raise ArithmeticError('unexpected zero constraint')
            yield Line(c, int(j == -R), strict)


def _sum(left, right):
    return (Line(a+c, b+d, s or t) for (a, b, s), (c, d, t) in product(left, right))


def _lines(values):
    """Keep the tighter line at each slope, dropping global redundancies."""
    best = {}
    for a, b, s in values:
        best[b] = min(best.get(b, (a, not s)), (a, not s))
    out = []
    for b, (a, weak) in sorted(best.items()):
        if out and (out[-1].base, not out[-1].strict) <= (a, weak):
            continue
        out.append(Line(a, b, not weak))
    return tuple(out)


def projected(rows: Rows, index: int) -> tuple[Limit, Limit]:
    """Project one nonempty (zᵢ,zᵢ₊₁,ε) component onto either signed difference.

    Consider the corner combining the two individual extreme positions.
    Sum constraints still hold there in the closure. Only the explicit
    difference cap can cut it off. Keep its strictness and the two
    individual flags. No such argument is valid across components.
    """
    span = extent(rows, R)
    start = Onset(span.lo, span.left)
    first, second = drop(rows, W), drop(rows, Z)

    def side(sign):
        i, j = -sign*Z, sign*W
        caps = [Line(c, 0, s) for u, v, c, s in rows if (u, v) == (i, j)]
        caps.extend(_sum(_ends(first, i), _ends(second, j)))
        return Limit(index, sign, start, _lines(caps))

    return side(-1), side(1)


def intervals(readings, rho):
    """Limits from the closed reading intervals alone. Missing means the full radius."""
    def ends(c, sign):
        return (Line(rho),) if c is None else (Line(rho), Line(sign*c, 1))

    always = Onset(ZERO, True)
    if len(readings) < 2:
        return (Limit(0, 0, always, (Line(ZERO),)),)
    return tuple(Limit(i, s, always, _lines(_sum(ends(a, -s), ends(b, s))))
                 for i, (a, b) in enumerate(pairwise(readings), 1) for s in (-1, 1))


def _winner(limits, error):
    # At the maximum any tied component with a closed end suffices.
    options = ((d.active(error), d.transition, d.sign) for d in limits if d.start.admits(error))
    return max(options, key=lambda a: (a[0].at(error), not a[0].strict), default=None)


def peak(limits, error: F) -> Peak | None:
    best = _winner(limits, error)
    if best is None:
        return None
    line, i, sign = best
    return Peak(line.at(error), not line.strict, i, sign)


def first(limits, required: Onset | None, maximum: F, *, close=False) -> Onset | None:
    if not required:
        return None
    options = (d.first(required, maximum, close) for d in limits)
    return min((q for q in options if q), key=lambda a: (a.radius, not a.attained), default=None)


def profile(limits, maximum: F) -> tuple[Piece, ...]:
    """All events and open intervals. Omit precisely the infeasible initial part."""
    cuts = {ZERO, maximum, *(q.start.radius for q in limits)}
    lines = {(a, b) for q in limits for a, b, _ in q.lines}
    for (a, b), (c, d) in combinations(lines, 2):
        if b != d and 0 < (value := (a-c)/(d-b)) < maximum:
            cuts.add(value)
    cells = [Interval(q, q, True, True) for q in cuts]
    cells.extend(Interval(a, b, False, False) for a, b in pairwise(sorted(cuts)))
    out = []
    for cell in sorted(cells):
        best = _winner(limits, (cell.lo+cell.hi)/2)
        if best is None:
            continue
        if out and out[-1][1:] == best:
            cell, = merge((out.pop().span, cell))
        out.append(Piece(cell, *best))
    return tuple(out)
