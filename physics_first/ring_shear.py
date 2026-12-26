"""R382. Horizontal shear of velocities and of the geometry at release.

The two slopes k and g are dimensionless. Products are in mm²/s, the
scaled response in percentage points per unit k. Use exact fractions
of stored binary64 inputs for products, changes and strict decisions.
"""
from fractions import Fraction as F
from itertools import product
from math import ceil
from typing import NamedTuple

from .ring_direction import budget, down
from .ring_direction_bounds import decimal
from .ring_gain import components
from .ring_grid_check import ONE, PERCENT
from .ring_map_check import saved_interval
from .ring_mixed import upper
from .ring_radius import require
from .ring_sides import SIDES
from .ring_velocity_margins import Gain, margins

STEPS = 10**10
PPM = 10**6


class Products(NamedTuple):
    """X, Z and H integrate uₓ nₓ, u_z n_z and u_z nₓ respectively."""
    x: F
    z: F
    h: F

    def changes(self, sign: int, k: F, g: F) -> tuple[F, F]:
        """Changes in outward flux and Euclidean circulation, in loop order."""
        require(sign in (-1, 1), 'invalid loop')
        return (k-g)*self.h, sign*(k*self.z-g*self.x-k*g*self.h)


def products(weights: dict, velocities: dict) -> Products:
    """Measure H directly, without using the sum of the circulations."""
    x, z = components(weights, velocities)
    h = sum(F(w[0])*F(velocities[key][1]) for key, w in weights.items())
    return Products(x, z, h)


def response(row, scale, sections, costs, direct, tables) -> tuple[F, float]:
    """Use both unsigned section costs even when a contrast is very small."""
    factor, effect = (saved_interval(row, key) for key in ('factor', 'effect'))
    require(factor.sign == 'positive' and effect.sign == 'negative'
            and PERCENT*factor/effect == scale, 'normalization')
    s = 100*F(factor.value)/F(effect.value)
    for k, e in product((factor.low, factor.high), (effect.low, effect.high)):
        require(F(scale.low) <= 100*F(k)/F(e) <= F(scale.high), 'scale corner')
    parts = {side: (sections[side].h,) for side in SIDES}
    ref = F(direct['facing'])-F(direct['far'])
    slope, error, charges = budget(parts, costs, scale, s, s*ref)
    tables['response'].append(dict(case=row['case'], width_mm=row['width_mm'],
        scale=s, low_scale=scale.low, high_scale=scale.high, forward_contrast=ref,
        slope=slope, **charges))
    return slope, error


def decision(remainder: F) -> str:
    if remainder == 0:
        return 'excluded equality'
    return 'sufficient' if remainder > 0 else 'outside sufficient bound'


def cutoff(room: F, gain: Gain) -> tuple[F, int | None]:
    """Retreat a full step if the open limit is exactly on a decimal tick."""
    require(gain.value > 0 and gain.error >= 0, 'invalid response')
    limit = room/gain.strict
    return limit, ceil(limit*STEPS)-1 if limit > 0 else None


def decide(row, meta, slope: F, error: float, tables) -> F:
    """Both deviations of both margins, at the bound, equality and the next step."""
    p = saved_interval(row, 'pct')
    require(ONE-abs(p) == saved_interval(row, 'margin'), 'changed original margin')
    sides = margins(p)
    limiting = min(sides, key=lambda side: min(sides[side].tests))
    room = min(sides[limiting].tests)
    gain = Gain(abs(slope), error)
    limit, ticks = cutoff(room, gain)
    radius = F(ticks or 0, STEPS)
    stages = [('reported', radius), ('next', radius+F(1, STEPS))]
    if limit > 0:
        stages.append(('cutoff', limit))
    results = {}
    for stage, b in stages:
        for name, m in sides.items():
            sign = (-1 if name == 'lower' else 1)*(1 if slope > 0 else -1)
            reduced = m.reduced(gain, b)
            minus, plus = reduced.tests
            require(reduced.tests == tuple(t-b*gain.strict for t in m.tests),
                    'strict cost identity')
            # g = k keeps the original input intervals exactly, for each k.
            result = dict(case=row['case'], width_mm=row['width_mm'], step=stage,
                margin=name, worst_k=sign*b, center=m.center, low=m.low, high=m.high,
                shared_minus=m.tests[0], shared_plus=m.tests[1],
                loss=gain.value*b, extra=F(error)*b, shifted=reduced.center,
                shifted_low=reduced.low, shifted_high=reduced.high,
                remaining_minus=minus, remaining_plus=plus,
                velocity_only=decision(min(minus, plus)), shared=decision(min(m.tests)))
            tables['conditions'].append(result)
            results[stage, name] = min(minus, plus)
    slack = results['reported', limiting]
    following = results['next', limiting]
    require((slack > 0) == (ticks is not None) and following <= 0, 'shear reporting step')
    if limit > 0:
        require(results['cutoff', limiting] == 0 and radius < limit <= radius+F(1, STEPS),
                'shear equality')
    tables['summary'].append(dict(**meta, pct=p.value, low_pct=p.low, high_pct=p.high,
        limiting=limiting, worst_sign=(-1 if limiting == 'lower' else 1)*(1 if slope > 0 else -1),
        strict_room=down(room), points_per_ppm=float(slope/PPM), slope_cost=error,
        open_ppm=limit*PPM if limit > 0 else None,
        sufficient_k=decimal(ticks, STEPS) if ticks else None,
        sufficient_ppm=decimal(ticks, STEPS//PPM) if ticks else None,
        deterministic=upper(gain.value*radius), added_sensitivity=upper(F(error)*radius),
        strict_remaining=down(slack), next_remaining=upper(following),
        next_decision=decision(following), shared_remaining=down(room),
        outcome='sufficient' if ticks else 'unresolved'))
    return radius
