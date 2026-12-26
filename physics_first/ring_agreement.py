"""R388. Can two readings belong to the same 1% band for some positive effect?

Use unscaled far minus facing flow, in mm²/s. No calibration, true effect,
circulation difference or earlier verdict is an input. Exact rationals
preserve ties, both signs and the stored binary64 uncertainty allowances.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

from .ring_direction import down
from .ring_loop import strict_sign
from .ring_mixed import upper
from .ring_radius import require

STATES = ('incompatible', 'compatible', 'open')
PATHS = ('above', 'below', 'unresolved')


@dataclass(frozen=True)
class Reading:
    value: F
    radius: F

    def __post_init__(self):
        require(self.radius >= 0 and self.value > 4*self.radius, 'nonpositive or uncertain reading')


def interval(x: F):
    """Values of S/K that make Kx accurate to within 1% of S."""
    require(x > 0, 'positive reading required')
    return 100*x/101, 100*x/99


def intersection(x: F, y: F):
    """Keep both limits even when the intersection is empty."""
    a, b = interval(x)
    c, d = interval(y)
    return max(a, c), min(b, d)


def linear(x: F, y: F):
    return 99*y-101*x, 99*x-101*y


def describe(total: F, change: F):
    """Independently check overlap, signed inequalities and minimax error."""
    x, y = (total-change)/2, (total+change)/2
    left, right = intersection(x, y)
    forward, reverse = linear(x, y)
    m = 100*abs(change)-total
    require(m == max(forward, reverse) == (left-right)*9999/100, 'different interval limits')
    best = total/2
    pct = 100*abs(change)/total
    require(abs(100*(x/best-1)) == abs(100*(y/best-1)) == pct
            and (pct-1)*total == m, 'minimax identity')
    return left, right, m, pct


def limits(total, change, sum_cost, change_cost):
    """Include the interior minimum at Δ=0 when the interval straddles zero."""
    low, high = total-4*sum_cost, total+4*sum_cost
    small = max(F(0), abs(change)-4*change_cost)
    large = abs(change)+4*change_cost
    require(low > large, 'uncertain positivity on comparison rectangle')
    return 100*small/high, 100*large/low


def verdict(m, radius):
    return {'positive': 'incompatible', 'negative': 'compatible',
            'unresolved': 'open'}[strict_sign(m, radius)['sign']]


def compare(x: Reading, y: Reading, change: F, change_cost: F):
    require(change == y.value-x.value and change_cost >= 0, 'changed contrast or cost')
    total, sum_cost = x.value+y.value, x.radius+y.radius
    lower, upper_limit, margin, pct = describe(total, change)
    # Exact sum of all constituent binary64 costs, with no cancellation.
    radius = 100*change_cost+sum_cost
    m1, m2 = linear(x.value, y.value)
    state = verdict(margin, radius)
    signs = [verdict(m, radius) for m in (m1, m2)]
    result = ('incompatible' if 'incompatible' in signs else
              'compatible' if signs == ['compatible']*2 else 'open')
    require(state == result, 'different signed tests')
    lo, hi = limits(total, change, sum_cost, change_cost)
    expected = 'incompatible' if lo > 1 else 'compatible' if hi < 1 else 'open'
    require(state == expected, 'different strict ratio test')

    # The corners bound each signed linear form, even for a change of sign.
    gaps = []
    for a, b in product((-4, 4), repeat=2):
        t, d = total+a*sum_cost, change+b*change_cost
        l, u, g, p = describe(t, d)
        require(lo <= p <= hi and abs(g-margin) <= 4*radius, 'bad corner enclosure')
        gaps.append((l-u)*9999/100)
    require(max(gaps) == margin+4*radius, 'missing upper corner')
    # Positive common change of units. Reverse the two readings at the same time.
    k = F(13, 7)
    require(describe(k*total, -k*change) == (k*lower, k*upper_limit, k*margin, pct)
            and verdict(k*margin, k*radius) == state, 'scale or ordering changed the result')
    return dict(total=total, change=change, sum_cost=sum_cost, change_cost=change_cost,
                lower=lower, upper=upper_limit, best=total/2, percent=float(pct),
                low_percent=down(lo), high_percent=upper(hi), forward=m1, reverse=m2,
                radius=radius, strict_low=down(margin-4*radius),
                strict_high=upper(margin+4*radius), decision=state)


def examples():
    """Pairs, boundary ties and common calibration checks independent of the maps."""
    for a, b, sum_cost, cost, goal in [
            (100, 100, 0, 0, 'compatible'), (99, 101, 0, 0, 'open'),
            (101, 99, 0, 0, 'open'), (98, 102, 0, 0, 'incompatible'),
            (98, 102, 0, F(1, 2), 'open'), (100, 100, 0, F(1, 2), 'open'),
            (99, 102, F(99, 4), 0, 'open'), (99, 100, F(99, 4), 0, 'open'),
            (100, 100, 0, F(49, 100), 'compatible'),
            (100, 100, 0, F(51, 100), 'open'),
            (98, 102, 0, F(49, 100), 'incompatible'),
            (98, 102, 0, F(51, 100), 'open')]:
        for k in (F(1), F(11, 5), F(1, 128)):
            x, y = Reading(k*a, k*sum_cost/2), Reading(k*b, k*sum_cost/2)
            record = compare(x, y, k*(b-a), k*cost)
            require(record['decision'] == goal, 'manufactured interval')
            yield dict(x=x.value, y=y.value, **record)
