"""R395. Orders of two absolute circulation differences with shared edges.

A link goes from an example that should trigger a warning to an accurate
example with at least as large a change on each side. A nondecreasing
warning must make at least one mistake at the endpoints of each link.
"""
from collections import deque
from dataclasses import dataclass
from fractions import Fraction as F

from .ring_radius import require

TESTS = ('guaranteed', 'central', 'possible')


@dataclass(frozen=True)
class Magnitude:
    edge: tuple
    value: F
    low: F
    high: F

    @classmethod
    def measured(cls, site, side, first, second, change, cost):
        require(side in ('facing', 'far') and first in range(5) and second in range(5),
                'unlisted circulation edge')
        require(cost >= 0 and (cost == 0) == (first == second), 'changed uncertainty')
        value, radius = abs(F(change)), 4*F(cost)
        require(cost or not value, 'nonzero fixed side')
        edge = site, side, min(first, second), max(first, second)
        return cls(edge, value, max(F(0), value-radius), value+radius)

    @property
    def fixed(self):
        return self.edge[2] == self.edge[3]


def reason(alert, good):
    """Strongest conclusion that follows for one component of the order."""
    if alert.fixed:
        return 'zero'
    if alert.edge == good.edge:
        require(alert == good, 'inconsistent reuse of one absolute change')
        return 'shared'
    if good.low > alert.high:
        return 'strict'
    if good.value >= alert.value:
        return 'central'
    if good.high >= alert.low:
        return 'possible'
    return 'excluded'


RANK = dict(excluded=0, possible=1, central=2, zero=3, shared=3, strict=3)


def relation(a, g):
    """The weakest coordinate determines the conclusion for the pair."""
    require(len(a) == len(g) == 2, 'two sections required')
    names = tuple(reason(x, y) for x, y in zip(a, g, strict=True))
    return min(RANK[n] for n in names), names


def matching(edges):
    """Augment through unmatched links. Derive a cover from alternating paths."""
    right = {}

    def augment(i, visited):
        for j in edges[i]:
            if j in visited:
                continue
            visited.add(j)
            if j not in right or augment(right[j], visited):
                right[j] = i
                return True
        return False

    for i in edges:
        augment(i, set())
    match = {i: j for j, i in right.items()}
    require(len(match) == len(right), 'matching repeats a left vertex')
    reached = set(edges)-set(match)
    queue = deque(sorted(reached))
    seen = set()
    while queue:
        i = queue.popleft()
        for j in edges[i]:
            if match.get(i) == j or j in seen:
                continue
            seen.add(j)
            require(j in right, 'augmenting path remains')
            k = right[j]
            if k not in reached:
                reached.add(k)
                queue.append(k)
    cover = set(edges)-reached, seen
    validate(edges, match, cover)
    return match, cover


def validate(edges, match, cover):
    left, right = cover
    require(set(match) <= set(edges) and len(match) == len(set(match.values()))
            and all(j in edges[i] for i, j in match.items()), 'invalid disjoint conflicts')
    require(left <= set(edges) and right <= {j for row in edges.values() for j in row}
            and all(i in left or j in right for i in edges for j in edges[i]), 'uncovered conflict')
    require(len(match) == len(left)+len(right), 'unproved maximum')


def numbers(items):
    return ' '.join(map(str, sorted(items)))
