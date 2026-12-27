"""R402. First matching changes when each outline coordinate is recorded once.

Projection(x, z) represents (x + z√3)/2 µm. The suffix is a multiplier
on the physical length. h12 is twelve times h, or twenty-four times the
coordinate allowance h/2. Reported changes use the latter scale.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import gcd, isqrt

from .ring_coexist import maximal
from .ring_contact import Record, scaled
from .ring_radius import require
from .ring_separation import Projection, ZERO


COORDINATES = tuple(f'{side}{i}' for side in 'uv' for i in range(5))


def length(name: str, value: Projection | None, multiplier: int = 12) -> dict:
    """Save a reduced exact length and round to nine decimal places for display."""
    require(multiplier in (12, 24), 'unexpected length scale')
    fields = (None,)*4
    if value is not None:
        denominator = 2*multiplier
        g = gcd(value.x, value.z, denominator)
        scale = 10**9
        root = isqrt(3*(value.z*scale)**2)
        floor = value.x*scale + (root if value.z >= 0 else -root-1)
        # After scaling, a rational value has denominator 1 or 3. No half ties.
        n = (floor+multiplier)//denominator
        units, digits = divmod(abs(n), scale)
        fields = (value.x//g, value.z//g, denominator//g,
                  f'{"-" if n < 0 else ""}{units}.{digits:09d}')
    return dict(zip((name+s for s in ('_x', '_z', '_den', '_um')), fields, strict=True))


def spacing_errors(problem: str, signs: dict[str, int]) -> tuple[int, ...]:
    """Map the ten endpoint choices to all 25 R401 errors in units of h/2."""
    require(problem in ('pairs', 'original'), 'unknown problem')
    require(all(k in COORDINATES and type(s) is int and s in (-1, 0, 1)
                for k, s in signs.items()), 'invalid coordinate choice')
    values = [signs.get(k, 0) for k in COORDINATES]
    errors = tuple(u-v for u in values[:5] for v in values[5:])
    require(problem == 'pairs' or errors[0] == 0, 'changed the original spacing')
    require(all(abs(e) <= 2 for e in errors), 'outside R401')
    return errors


def reported24(record: Record, h12: Projection, errors: tuple[int, ...]) -> Projection:
    """Evaluate one change using the induced errors on its two tracings."""
    require(h12 >= ZERO, 'negative bound')
    return scaled(record.change, 24) - scaled(h12, errors[record.first]-errors[record.second])


@dataclass(frozen=True)
class Contact:
    orientation: str
    difference: Projection
    weight: int
    h12: Projection
    signs: tuple[tuple[str, int], ...]

    def common24(self, a: Record, b: Record, errors: tuple[int, ...]) -> Projection:
        left, right = (reported24(r, self.h12, errors) for r in (a, b))
        require(left == (right if self.orientation == 'same' else -right),
                'unequal changes after substitution')
        return left


def contact(problem: str, a: Record, b: Record, orientation: str) -> Contact:
    """Sharp bound for a fixed order. Keep repeated coordinates in the same variable."""
    require(problem in ('pairs', 'original'), 'unknown problem')
    require(orientation == 'same' or (problem == 'pairs' and orientation == 'both'),
            'invalid relative order')
    s = 1 if orientation == 'same' else -1
    difference = a.change - scaled(b.change, s)
    coefficients = Counter()
    for t, factor in ((a.first, -1), (a.second, 1), (b.first, s), (b.second, -s)):
        f, b_index = divmod(t, 5)
        coefficients[f'u{f}'] += factor
        coefficients[f'v{b_index}'] -= factor
    if problem == 'original':
        require(a.first == b.first == 0, 'original must be first')
        # The original spacing is exact. Its two coordinates may move together.
        coefficients['u0'] += coefficients.pop('v0', 0)

    weight = sum(map(abs, coefficients.values()))
    require(sum(coefficients.values()) == 0 and weight in (0, 2, 4, 6, 8),
            'invalid coordinate coefficients')
    require(weight or difference == ZERO, 'inconsistent coordinates')
    # The difference can move by W h/2. At first positive equality every
    # contributing coordinate has to take its required endpoint.
    h12 = scaled(abs(difference), 24//weight) if weight else ZERO
    signs = {k: -difference.sign * (1 if c > 0 else -1)
             for k, c in coefficients.items() if c and difference.sign}
    if problem == 'original' and 'u0' in signs:
        signs['v0'] = signs['u0']
    hit = Contact(orientation, difference, weight, h12, tuple(sorted(signs.items())))
    hit.common24(a, b, spacing_errors(problem, signs))
    return hit


def simultaneous(choices: dict):
    """All maximal compatible sets of ordered first contacts in one product."""
    require(len({c.h12 for c in choices.values()}) <= 1, 'mixed bounds')
    graph = {k: set() for k in choices}
    required = {k: dict(c.signs) for k, c in choices.items()}
    for i, j in combinations(choices, 2):
        if all(required[j].get(k, s) == s for k, s in required[i].items()):
            graph[i].add(j)
            graph[j].add(i)
    for group in maximal(graph):
        signs = {}
        for k in sorted(group):
            for name, s in choices[k].signs:
                require(signs.setdefault(name, s) == s, 'conflicting coordinates')
        yield group, signs
