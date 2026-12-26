"""R397. Reuse the same numerical discrepancy wherever a section term appears."""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache

from .ring_outline_geometry import OFFSETS
from .ring_radius import require
from .ring_retrace import EDGES

NAMES = ('x', 'z', 'r1', 'r2', 'r3', 'r4', *('e'+str(i)+str(j) for i, j in EDGES))


def subtract(a, b, sign):
    require(sign in (-1, 1), 'invalid orientation')
    return tuple(x-sign*y for x, y in zip(a, b, strict=True))


@cache
def motion(i, j):
    """Two slopes per micrometre, four position terms, ten unordered residuals."""
    require(i in range(5) and j in range(5), 'invalid position')
    offsets = subtract(OFFSETS[j], OFFSETS[i], 1)
    positions = tuple((k == j)-(k == i) for k in range(1, 5))
    residuals = tuple(((i, j) == edge)-((j, i) == edge) for edge in EDGES)
    return offsets + positions + residuals


def dot(a, b):
    return sum((v*w for v, w in zip(a, b, strict=True) if v), F(0))


def budget(a, radii):
    return dot(map(abs, a), radii)


def sign(x):
    return (x > 0)-(x < 0)


@dataclass(frozen=True)
class Comparison:
    difference: F
    separate: F
    cost: F
    saved: tuple
    multiplier: F | None
    reading: F | None

    @property
    def gap(self):
        return abs(self.difference)-4*self.cost

    @property
    def possible(self):
        return self.gap <= 0


def compare(a, b, direction, centers, costs):
    """Closed box in term space. Give a constructive witness or a strict gap."""
    require(len(a) == len(NAMES) and all(q >= 0 for q in costs), 'term bank')
    c = subtract(a, b, direction)
    d = dot(c, centers)
    separate = budget(a, costs) + budget(b, costs)
    joint = budget(c, costs)
    gains = [(abs(x)+abs(y)-abs(v))*q for x, y, v, q in zip(a, b, c, costs, strict=True)]
    saved = (sum(gains[:2]), sum(gains[2:6]), sum(gains[6:]))
    require(min(gains) >= 0 and separate-joint == sum(saved), 'lost charge')
    factor = abs(d)/joint if joint else None if d else F(0)
    reading = None
    if abs(d) <= 4*joint:
        scale = -d/joint if joint else F(0)
        adjustments = tuple(scale*sign(v)*q for v, q in zip(c, costs, strict=True))
        require(all(abs(e) <= 4*q for e, q in zip(adjustments, costs, strict=True)), 'outside box')
        values = tuple(x+e for x, e in zip(centers, adjustments, strict=True))
        reading = dot(a, values)
        require(reading == direction*dot(b, values), 'inconsistent reading')
        for w in (a, b):
            require(abs(dot(w, values)-dot(w, centers)) <= 4*budget(w, costs), 'outside input')
    else:
        nearest = tuple(x-4*sign(d)*sign(v)*q for v, x, q in zip(c, centers, costs, strict=True))
        distance = sign(d)*(dot(a, nearest)-direction*dot(b, nearest))
        require(distance == abs(d)-4*joint and distance > 0, 'separation')
    return Comparison(d, separate, joint, saved, factor, reading)
