"""Exact shared reference assignments at a map's first spacing bound.

Enumerate every subset of the first orders. For positive joint bounds
in these data, the shift equations have common terms with identical
coefficients and otherwise disjoint terms. Check the structure before
using it. Supply an attaining point and a supporting sum of equations.
"""
from dataclasses import dataclass
from itertools import combinations

from .ring_contact import scaled
from .ring_radius import require
from .ring_registration import Contact, Recording, coordinates, divide
from .ring_separation import Projection, ZERO


@dataclass(frozen=True)
class Solution:
    g96: Projection
    shifts96: tuple[Projection, ...]
    weights: tuple[int, ...]  # one signed multiplier per order


def _fill(shifts, row, target, radius):
    """Realize a sum of unit terms, saturating each only as necessary."""
    for t, k in sorted(row.items()):
        require(abs(k) == 1 and t not in shifts, 'expected separate unit terms')
        term = min(max(-radius, target), radius)
        shifts[t] = scaled(term, k)
        target = target-term
    require(target == ZERO, 'unattainable shift sum')


def solve(orders: tuple[Contact, ...]) -> Solution:
    """Minimize g. Exact coverage follows from the interval intersection."""
    n = len(orders)
    if all(c.residual96 == ZERO for c in orders):
        return Solution(ZERO, (ZERO,)*25, (0,)*n)
    rows = [dict(c.row) for c in orders]
    residuals = [c.residual96 for c in orders]
    g, index = max((c.g96, i) for i, c in enumerate(orders))
    weights = [int(i == index) for i in range(n)]
    if n == 1:
        return Solution(g, orders[0].shifts(), tuple(weights))

    common = {t:k for t,k in rows[0].items() if all(row.get(t) == k for row in rows)}
    private = [{t:k for t,k in row.items() if t not in common} for row in rows]
    # Subtract any two equations. Shared terms disappear. Each remaining
    # term is private to a single equation. A different geometry needs a
    # new proof, even if this lower bound happens to be numerically close.
    require(sum(map(len, private)) == len(set().union(*private)), 'overlapping private shifts')
    require(all(abs(k) == 1 for row in rows for k in row.values()), 'nonunit shared system')
    for i, j in combinations(range(n), 2):
        limit = divide(abs(residuals[i]-residuals[j]), len(private[i])+len(private[j]))
        if limit > g:
            g = limit
            weights = [int(k == i)-int(k == j) for k in range(n)]

    reach = scaled(g, len(common))
    lo, hi = -reach, reach
    for r, row in zip(residuals, private, strict=True):
        slack = scaled(g, len(row))
        lo, hi = max(lo, -r-slack), min(hi, slack-r)
    require(lo <= hi, 'shared interval empty')
    choice = min(hi, max(lo, ZERO))
    shifts = {}
    _fill(shifts, common, choice, g)
    for r, row in zip(residuals, private, strict=True):
        _fill(shifts, row, -r-choice, g)
    return Solution(g, tuple(shifts.get(t, ZERO) for t in range(25)), tuple(weights))


def check(orders, solution):
    """Verify a lower bound using only the coefficients and a weighted sum."""
    shifts, g = solution.shifts96, solution.g96
    require(len(shifts) == 25 and max(map(abs, shifts)) <= g, 'shift outside box')
    column = [0]*25
    value = ZERO
    for c, w in zip(orders, solution.weights, strict=True):
        total = c.residual96
        value = value-scaled(total, -w)
        for t, a in c.row:
            column[t] += w*a
            total = total-scaled(shifts[t], -a)
        require(total == ZERO, 'unclosed shift equation')
    support = sum(map(abs, column))
    require((support or g == ZERO) and abs(value) == scaled(g, support),
            'missing lower bound')


def conflicts(orders):
    """Every appearance of a contributing coordinate fixes its endpoint."""
    signs = {}
    opposed = set()
    for c in orders:
        for name, sign in c.signs:
            if signs.setdefault(name, sign) != sign:
                opposed.add(name)
    return signs, opposed


def witness(problem, orders, signs):
    require(orders and len({c.h12 for c in orders}) == 1, 'expected one spacing bound')
    required, opposed = conflicts(orders)
    require(not opposed and required == signs, 'inconsistent endpoint assignment')
    point = coordinates(problem, orders[0].h12, signs)
    solution = solve(orders)
    check(orders, solution)
    recording = Recording(point, solution.shifts96)
    recording.check(problem, orders[0].h12, solution.g96)
    return solution, recording
