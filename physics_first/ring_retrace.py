"""R387. Compare two tracings on one velocity map, in either order.

Positions 0..4 are fixed, left, right, down and up. Assignment 5f+b
uses facing position f and far position b. Differences mean second
minus first. A positive slowing estimate is −K times the net contrast.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product

from .ring_direction import down
from .ring_direction_forward import AGREE
from .ring_gain_forward import discrepancy
from .ring_loop import RESOLVED, strict_sign
from .ring_mixed import upper
from .ring_opposite import MODELS
from .ring_outline import propagate
from .ring_outline_geometry import OFFSETS
from .ring_radius import require
from .ring_velocity_margins import outward

POSITIONS = tuple(range(len(OFFSETS)))
ASSIGNMENTS = tuple(product(POSITIONS, repeat=2))
EDGES = tuple(combinations(POSITIONS, 2))
COMPARISONS = tuple(combinations(range(len(ASSIGNMENTS)), 2))
ORDER = ('pass', 'fail', 'unresolved')


def outcomes(a: str, b: str) -> str:
    require(a in ORDER and b in ORDER, 'unknown decision')
    return '_'.join(sorted((a, b), key=ORDER.index))


@dataclass(frozen=True)
class Difference:
    value: F
    common: F
    paired: float
    separate: float

    def cost(self, model):
        require(model in MODELS, 'unknown model')
        return getattr(self, model)

    def direction(self, model, identity=False):
        return strict_sign(self.value, self.cost(model), identity)['sign']

    def reverse(self):
        return Difference(-self.value, -self.common, self.paired, self.separate)


IDENTITY = Difference(F(0), F(0), 0., 0.)


def select(edges: dict, a: int, b: int):
    require(a in POSITIONS and b in POSITIONS, 'unknown position')
    if a == b:
        return IDENTITY
    return edges[a, b] if a < b else edges[b, a].reverse()


def charges(old, new, divided, direct, common, reverse, closure):
    """Retain the full comparison through zero, or both separate endpoint costs."""
    require(min(*old, *new, divided, direct, common, reverse, closure) >= 0
            and old[1] > 0 and new[1] > 0 and max(old[0], new[0]) > 0, 'invalid section costs')
    extra = outward(divided, direct, common, reverse, closure)
    return outward(old[0], new[0], extra), outward(old[1], new[1], extra), extra


def scaled(factor, scale, s: F, front: Difference, back: Difference, model: str):
    """Carry the reference, both side costs and common-arc discrepancies outward."""
    costs = front.cost(model), back.cost(model)
    changes = front.value, back.value
    direct = front.common-back.common
    points, radius, terms = propagate(scale, s, changes, costs, direct)
    signed, error, _ = propagate(factor, F(factor.value), changes, costs, direct)
    contrast = front.value-back.value
    require(points == s*contrast and signed == F(factor.value)*contrast, 'wrong scale')
    # The extreme changes of the contrast occur at opposite section endpoints.
    for x, y in product((-1, 1), repeat=2):
        sample = contrast+x*F(costs[0])-y*F(costs[1])
        for k in (F(factor.low), F(factor.high)):
            require(abs(k*sample-signed) <= error, 'slowing corner')
            for t in (F(scale.low), F(scale.high)):
                require(abs(t*sample-points) <= radius, 'percent corner')
    return points, radius, -signed, error, terms


def separation(points: F, radius: F) -> dict:
    """Test both signs of the distance from the two-point limit."""
    require(radius >= 0, 'negative radius')
    m = abs(points)-2
    tests = strict_sign(m, radius)
    result = {'positive': 'above', 'negative': 'below', 'unresolved': 'unresolved'}[tests['sign']]
    return dict(two_points=result, strict_low_abs=max(0., down(abs(points)-4*radius)),
                strict_high_abs=upper(abs(points)+4*radius))


def compare(i, j, model, maps, records, factor, scale, s):
    require(0 <= i < j < len(ASSIGNMENTS), 'unordered assignment')
    (a, b), (c, d) = ASSIGNMENTS[i], ASSIGNMENTS[j]
    first, second = records[model, i], records[model, j]
    category = outcomes(first['decision'], second['decision'])
    rows = {}
    for k, u, v in [('facing', a, c), ('far', b, d)]:
        rows[k] = {f: select(maps[k][f], u, v) for f in ('net', 'loop')}
    f, g = rows['facing']['net'], rows['far']['net']
    points, radius, value, error, terms = scaled(factor, scale, s, f, g, model)
    for k, actual in [('pct', points), ('estimate', -value)]:
        gap = F(float(second[k]))-F(float(first[k]))
        discrepancy(actual, gap, AGREE)
    change = separation(points, radius)
    require(change['two_points'] != 'above' or category != 'pass_pass', 'incompatible estimates')
    signs = [rows[side]['loop'].direction(model, u == v) for side, u, v in
             [('facing', a, c), ('far', b, d)]]
    count = sum(v in RESOLVED for v in signs)
    require(signs.count('fixed') <= 1, 'identical pair')
    return dict(first=i, second=j, model=model, decision_first=first['decision'],
                decision_second=second['decision'], outcomes=category, facing_sign=signs[0],
                far_sign=signs[1], fixed=signs.count('fixed'), resolved=count,
                delta_slowing=float(value), slowing_cost=float(error), delta_pct=float(points),
                pct_cost=float(radius), **change, section_cost=terms['section_cost'],
                scale_cost=terms['scale_cost'], common_residual=terms['residual'])
