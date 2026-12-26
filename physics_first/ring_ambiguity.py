"""R396. Intersections of the two closed circulation intervals under allowed reversals.

Centers and half-widths have one exact integer unit per problem. In a
comparison the alert stays fixed. A sign choice acts on the other reading.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import lcm

from .ring_radius import require
from .ring_sides import SIDES

BOTH = (1, 1)
NEGATE = (-1, -1)
ORIENTATIONS = {BOTH: 'same', NEGATE: 'both', (1, -1): 'far', (-1, 1): 'facing'}
METHODS = ('absolute_center', 'signed_center', 'absolute', 'signed')


@dataclass(frozen=True)
class Span:
    center: int
    radius: int

    def __post_init__(self):
        require(self.radius >= 0, 'negative radius')

    def limits(self, sign=1):
        require(sign in (-1, 1), 'invalid sign')
        y = sign*self.center
        return y-self.radius, y+self.radius

    def absolute(self):
        return max(0, abs(self.center)-self.radius), abs(self.center)+self.radius

    def reverse(self):
        return Span(-self.center, self.radius)


def integer_units(records):
    unit = 1
    raw = {}
    for i, r in records.items():
        vals = tuple((F(r[s]), 4*F(r[s+'_cost'])) for s in SIDES)
        unit = lcm(unit, *(x.denominator for pair in vals for x in pair))
        raw[i] = vals
    def scaled(x):
        require(unit % x.denominator == 0, 'integer scale')
        return unit//x.denominator*x.numerator
    return unit, {i: tuple(Span(scaled(x), scaled(e)) for x, e in vals) for i, vals in raw.items()}


def meet(first, second):
    lo, hi = max(first[0], second[0]), min(first[1], second[1])
    return (lo, hi) if lo <= hi else None


def coordinate(a, g):
    x = a.limits()
    result = {}
    for sign in (1, -1):
        both = meet(x, g.limits(sign))
        gap = abs(a.center-sign*g.center)-a.radius-g.radius
        require((both is None) == (gap > 0), 'different interval tests')
        if both is not None:
            result[sign] = both
    overlap = meet(a.absolute(), g.absolute())
    require(bool(result) == (overlap is not None), 'absolute comparison')
    return result


def orientations(a, g):
    require(len(a) == len(g) == 2, 'two coordinates')
    f, b = [coordinate(x, y) for x, y in zip(a, g, strict=True)]
    return {w: (f[w[0]], b[w[1]]) for w in ORIENTATIONS if w[0] in f and w[1] in b}


def allowed(problem):
    require(problem in ('pairs', 'original'), 'unknown orientation')
    return (BOTH, NEGATE) if problem == 'pairs' else (BOTH,)


def centers(a, g):
    return {s for s in ORIENTATIONS if all(x.center == y.center*factor
            for x, y, factor in zip(a, g, s, strict=True))}


def shared(a, g):
    """Count reuse of a nontrivial edge, without asserting shared numerical errors."""
    if (a['case'], a['width_mm']) != (g['case'], g['width_mm']):
        return 0
    def edges(row):
        i, j = [divmod(int(row[v]), 5) for v in ('first', 'second')]
        return [frozenset(pair) for pair in zip(i, j, strict=True)]
    return sum(len(x) == 2 and x == y for x, y in zip(edges(a), edges(g), strict=True))


def size(box):
    return min(hi-lo for lo, hi in box)


def witness(problem, a, g, contacts, unit):
    """Prefer an allowed signed overlap and then the wider common rectangle."""
    signed = [s for s in allowed(problem) if s in contacts]
    require(contacts, 'no common reading')
    s = max(signed or list(contacts), key=lambda u: size(contacts[u]))
    direct = centers(a, g)
    require(direct <= contacts.keys(), 'lost center')
    fields = dict(orientations=' '.join(ORIENTATIONS[x] for x in contacts), chosen=ORIENTATIONS[s],
                  absolute_center=int(bool(direct)), signed_center=int(bool(direct & set(allowed(problem)))),
                  signed=int(bool(signed)), width=F(size(contacts[s]), unit))
    for axis, mult, (lo, hi), x, y in zip(SIDES, s, contacts[s], a, g, strict=True):
        sample = F(lo+hi, 2)
        require(abs(sample-x.center) <= x.radius and abs(mult*sample-y.center) <= y.radius,
                'outside input intervals')
        fields.update({axis+'_low': F(lo, unit), axis+'_high': F(hi, unit), axis: sample/unit})
    return fields
