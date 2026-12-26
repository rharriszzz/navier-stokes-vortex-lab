"""R401. First equality of two reported changes in spacing along flight.

Use R400 Projection for exact arithmetic. Quantities with suffix 4 are
FOUR times their physical value, so their two integer coefficients
express the physical value in eighths of a micrometre.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import isqrt

from .ring_coexist import maximal
from .ring_radius import require
from .ring_separation import Projection, ZERO


def scaled(p: Projection, n: int) -> Projection:
    return Projection(p.x*n, p.z*n)


def micrometres(value4: Projection) -> str:
    """Round (x + z√3)/8 to nine places for display only."""
    scale = 10**9
    root = isqrt(3*(value4.z*scale)**2)
    floor = value4.x*scale + (root if value4.z >= 0 else -root-1)
    # A nonzero irrational part precludes halfway ties. 8 divides scale.
    n = (floor+4)//8
    units, digits = divmod(abs(n), scale)
    return f'{"-" if n < 0 else ""}{units}.{digits:09d}'


@dataclass(frozen=True)
class Record:
    """One change, from tracing first to tracing second on a single map."""

    first: int
    second: int
    change: Projection

    def __post_init__(self):
        require(all(type(t) is int and 0 <= t < 25 for t in (self.first, self.second)),
                'unknown tracing')
        require(self.first != self.second or self.change == ZERO, 'nonzero self change')

    def reported4(self, h4: Projection, signs: dict[int, int]) -> Projection:
        """Substitute endpoint errors directly, leaving unused errors at zero."""
        a, b = signs.get(self.first, 0), signs.get(self.second, 0)
        require(h4 >= ZERO and a in (-1, 0, 1) and b in (-1, 0, 1), 'invalid spacing error')
        return scaled(self.change, 4) - scaled(h4, a-b)


@dataclass(frozen=True)
class Contact:
    orientation: str
    difference: Projection
    weight: int
    h4: Projection
    signs: tuple[tuple[int, int], ...]

    def common4(self, a: Record, b: Record, signs: dict[int, int]) -> Projection:
        """Check the two original changes under a single error assignment."""
        u, v = a.reported4(self.h4, signs), b.reported4(self.h4, signs)
        require(u == (v if self.orientation == 'same' else -v), 'unequal reported changes')
        return u


def contact(problem: str, a: Record, b: Record, orientation: str) -> Contact:
    """Sharp bound for one order, including any cancellation of shared errors."""
    require(problem in ('pairs', 'original'), 'unknown problem')
    require(orientation == 'same' or (problem == 'pairs' and orientation == 'both'),
            'invalid relative order')
    s = 1 if orientation == 'same' else -1
    difference = a.change - scaled(b.change, s)
    coefficients = Counter()
    for t, factor in ((a.first, -1), (a.second, 1), (b.first, s), (b.second, -s)):
        coefficients[t] += factor
    if problem == 'original':
        require(a.first == b.first == 0, 'original must be first')
        coefficients.pop(0)
    weight = sum(map(abs, coefficients.values()))
    require(weight in (0, 1, 2, 4) and (weight or difference == ZERO), 'inconsistent tracing data')
    # The difference can change by at most weight*h. At the first
    # positive contact every nonzero coefficient must contribute fully.
    h4 = scaled(abs(difference), 4//weight) if weight else ZERO
    signs = tuple((t, -difference.sign * (1 if c > 0 else -1))
                  for t, c in sorted(coefficients.items()) if c and difference.sign)
    result = Contact(orientation, difference, weight, h4, signs)
    result.common4(a, b, dict(signs))
    return result


def earliest(options: list[Contact]) -> list[Contact]:
    """Keep all orders attaining the smallest bound. An empty list means no contact."""
    first = min((c.h4 for c in options), default=None)
    return [c for c in options if c.h4 == first]


def simultaneous(contacts: dict):
    """Yield maximal compatible sets of oriented ties and their shared errors.

    Keys distinguish orders of a link. Count the underlying link only
    once when forming a matching. Use this only at the first bound,
    where each equality fixes the signs of all contributing errors.
    """
    require(len({c.h4 for c in contacts.values()}) <= 1, 'different contact bounds')
    graph = {k: set() for k in contacts}
    required = {k: dict(c.signs) for k, c in contacts.items()}
    for i, j in combinations(contacts, 2):
        if all(required[j].get(t, s) == s for t, s in required[i].items()):
            graph[i].add(j)
            graph[j].add(i)
    for group in maximal(graph):
        signs = {}
        for k in sorted(group):
            for t, s in contacts[k].signs:
                require(signs.setdefault(t, s) == s, 'conflicting endpoint choices')
        yield group, signs
