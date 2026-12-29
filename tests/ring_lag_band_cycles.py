"""R429. Independent proof from the directed cycles for absolute grid marks.

Keep the bit of a joint assignment until BOTH offset cells pass
the category test. No production intervals, cutoff rules or tables
enter this calculation. Use units of 1/5 µm, as in R426 and R427.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations_with_replacement
from typing import NamedTuple

from tests import ring_lag_joint_cycles as signed

prior = signed.prior
graph = prior.graph
H = prior.H


def reports():
    """All weak orders of the cuts, ν and τ, including their relative order."""
    for a, b in prior.centers():
        values = prior.bounds(a, b)
        for nu in values:
            cuts = set(values[::2]) | {nu}
            for tau in graph.interleave(sorted(cuts)):
                yield a, b, nu, tau


def split(cells, tau):
    """Insert ±τ as individual contacts, copying the constant strict-test bits."""
    cuts = sorted({-tau, tau})
    for x in cells:
        lo = x.lo
        for cut in cuts:
            if lo < cut < x.hi:
                yield prior.Atom(lo, cut, x.first, x.second)
                yield prior.Atom(cut, cut, x.first, x.second)
                lo = cut
        yield prior.Atom(lo, x.hi, x.first, x.second)


def assignment(x, y):
    """Try both orders without interchanging either explanation's two sides."""
    return (x.first & y.second) | (x.second & y.first)


class Report(NamedTuple):
    old: signed.Report
    changes: tuple[tuple[F, bool, int], ...]
    category: int
    pairs: int
    same: int
    feasible: int
    seam: int
    ties: int

    def decisions(self, eta):
        value, reading, sign, joint, hidden = self.old.decisions(eta)
        band = sum(bits for r, closed, bits in self.changes if r < eta or r == eta and closed)
        return value, reading, sign, joint, self.category, band, hidden

    def pieces(self):
        cuts = {F(0), H}
        for rows in (self.changes, self.old.changes, self.old.previous.changes):
            cuts.update(r for r, _, _ in rows)
        return tuple(graph.interleave(sorted(cuts)))


@cache
def solve(a, b, nu, tau):
    """Evaluate every closed point and every open interval, keeping both arcs."""
    scale, u, v, bound, width = graph.scaled(a, b, nu, tau)
    cells = list(split(prior.atoms(scale, u, v, bound), width))
    prices = defaultdict(int)
    same = feasible = seam = ties = 0
    categories = defaultdict(list)
    for x in cells:
        # The doubled midpoint of an open piece is strictly interior.
        k = (x.lo+x.hi > 2*width) - (x.lo+x.hi < -2*width)
        categories[k].append(x)
    for k, group in categories.items():
        for x, y in combinations_with_replacement(group, 2):
            same += 1
            bits = graph.pack(assignment(x, y))
            if not bits:
                continue
            feasible += 1
            if x == y:
                prices[0, False] |= bits
                continue
            open_end = not (x.point and y.point)
            straight, across = y.lo-x.hi, 4*scale-y.hi+x.lo
            prices[straight, open_end] |= bits
            prices[across, open_end] |= bits
            if across < straight:
                if k:
                    raise ValueError('shorter route outside unresolved band')
                seam += 1
            ties += across == straight

    used = 0
    changes = []
    for (gap, excluded), available in sorted(prices.items()):
        fresh = available & ~used
        if fresh:
            changes.append((F(gap, 10*scale), not excluded, fresh))
            used |= fresh
    return Report(signed.solve(a, b, nu), tuple(changes), used,
                  len(cells)*(len(cells)+1)//2, same, feasible, seam, ties)


def approaches(a, b, nu):
    """Rank witnesses independent of any particular band width.

    For every nonexact but possible reading-only match find an
    assignment on the open cells just below zero and just above
    the mandatory gap. Check the endpoint ranks, including when
    there is no gap. Return the assignment index for verification.
    """
    scale, u, v, bound = graph.scaled(a, b, nu)
    old = prior.solve(a, b, nu)
    if not bound:
        return
    cells = prior.atoms(scale, u, v, bound)
    left, = [x for x in cells if not x.point and x.hi == 0]
    right = {x.lo: x for x in cells if not x.point and x.lo >= 0}
    gaps = {bits: (p, q) for p, q, bits in old.bridges}
    for j, (key, n) in enumerate(graph.OPTIONS):
        bit = 1 << j
        if not (old.hidden & ~old.value & bit):
            continue
        p, q = gaps.get(bit, (F(0), F(0)))
        if q:
            expected = {22: a, 1893: -b}[n] - F(1, 5)
            if p or q != expected or not 0 < q < nu <= F(1, 5) or key != 'none' or old.sign & bit:
                raise ValueError('unexpected positive gap')
        other = right[5*scale*q]
        hits = assignment(left, other) & graph.filters()[j]
        if not hits:
            raise ValueError('no approach from the indicated cells', a, b, nu, key, n)
        # The first bit is a full joint assignment in graph.candidates().
        pos = (hits & -hits).bit_length()-1
        order = 'first' if left.first & other.second & (1 << pos) else 'second'
        yield key, n, q, F(left.lo, 5*scale), F(other.hi, 5*scale), pos+1, order


@cache
def profiles():
    """First length-only representative for each complete decision vector."""
    cases = {}
    for point in reports():
        truth = solve(*point)
        for radius in truth.pieces():
            cases.setdefault(truth.decisions(radius), (*point, radius))
    return cases


def cases_text():
    return 'a\tb\tnu\ttau\teta\n'+prior.lengths(profiles().values())
