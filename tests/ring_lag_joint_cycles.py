"""R428. Independent same-sign proof from absolute grid marks.

Use the R426 cycle inequalities and R427 weak orders. Keep the
assignment index until both true offsets pass the *same* sign.
The numeric infimum and the certificate by inclusion of gaps are
computed separately. No production interval or cutoff code.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations_with_replacement
from typing import NamedTuple

from tests import ring_lag_plan_cycles as prior

graph = prior.graph
H = prior.H


class Report(NamedTuple):
    previous: prior.Bound
    changes: tuple[tuple[F, bool, int], ...]
    # Every inclusion-minimal signed gap for an order with no common value.
    gaps: tuple[tuple[int, F, F], ...]
    same_sign_pairs: int
    feasible_pairs: int

    def decisions(self, eta):
        exact, reading, sign, hidden = self.previous.decisions(eta)
        joint = sum(bits for r, closed, bits in self.changes if r < eta or r == eta and closed)
        return exact, reading, sign, joint, hidden

    def pieces(self):
        cuts = {F(0), H} | {r for r, _, _ in self.changes+self.previous.changes}
        return tuple(graph.interleave(sorted(cuts)))


@cache
def solve(a, b, nu):
    """Use point and open cells. A singleton has no thickness even on the seam."""
    scale, u, v, bound = graph.scaled(a, b, nu)
    cells = prior.atoms(scale, u, v, bound)
    full = prior.solve(a, b, nu)
    # Compute distances using both directions around the circle. At
    # a tie, an attained endpoint sorts before an excluded one.
    prices = defaultdict(int)
    open_gaps = defaultdict(int)
    pairs = feasible = 0
    for x, y in combinations_with_replacement(cells, 2):
        if x.sign != y.sign:
            continue
        pairs += 1
        bits = graph.pack((x.first & y.second) | (x.second & y.first))
        if not bits:
            continue
        feasible += 1
        if x == y:
            prices[0, False] |= bits
            continue
        straight, across = y.lo-x.hi, 4*scale-y.hi+x.lo
        if straight < 0 or across < straight:
            raise ValueError('unexpected shorter arc')
        prices[min(straight, across), not (x.point and y.point)] |= bits
        if not x.point and not y.point:
            open_gaps[x.hi, y.lo] |= bits

    admitted = 0
    changes = []
    for (gap, excluded), hits in sorted(prices.items()):
        fresh = hits & ~admitted
        if fresh:
            changes.append((F(gap, 10*scale), not excluded, fresh))
            admitted |= fresh
    if admitted != full.sign or prices[0, False] != full.value:
        raise ValueError('wrong sign or exact limit')

    # For every surviving bit without a common value, delete only
    # gaps that *contain* a smaller gap. This step uses ranks alone.
    ranked = defaultdict(int)
    if full.value:
        ranked[F(0), True] = full.value
    certificates = []
    pending = admitted & ~full.value
    while pending:
        bit = pending & -pending
        pending ^= bit
        available = {gap for gap, hits in open_gaps.items() if hits & bit}
        minimal = sorted((i, j) for i, j in available if not any(
            i <= m <= n <= j and (m, n) != (i, j) for m, n in available))
        if not minimal:
            raise ValueError('point fit without an interior approach')
        for left, right in minimal:
            certificates.append((bit, F(left, 5*scale), F(right, 5*scale)))
        radius = F(min(j-i for i, j in minimal), 10*scale)
        ranked[radius, False] |= bit
    if ranked != {(r, c): m for r, c, m in changes}:
        raise ValueError('gap certificate disagrees with direct distances')
    return Report(full, tuple(changes), tuple(certificates), pairs, feasible)


@cache
def profiles():
    """Keep the first representative of each five-mode decision vector."""
    result = {}
    for point in prior.triples():
        test = solve(*point)
        for radius in test.pieces():
            result.setdefault(test.decisions(radius), (*point, radius))
    return result


def cases_text():
    return 'a\tb\tnu\teta\n'+prior.lengths(profiles().values())
