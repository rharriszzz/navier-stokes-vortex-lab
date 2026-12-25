"""R380. Signed responses to constant velocity gains on the laboratory axes.

Velocity is in mm/s, flux in mm²/s. Gains are dimensionless. Multiply by
one million only for display. All decision arithmetic uses exact fractions
of the archived binary64 values, including any upward-rounded charges.
"""
from fractions import Fraction as F
from itertools import product
from math import inf, nextafter

from .ring_grid_check import ONE, PERCENT
from .ring_map_check import saved_interval
from .ring_mixed import upper
from .ring_radius import require
from .ring_velocity_margins import Gain, TICKS, allowance, margins, outward

AXES = ('x', 'z')
SIGNS = (-1, 1)
CORNERS = {'shared': tuple((d, d) for d in SIGNS), 'separate': tuple(product(SIGNS, repeat=2))}


def components(weights: dict, velocities: dict) -> tuple[F, F]:
    """Sum signed products by axis, preserving the global grid addresses."""
    require(weights and weights.keys() == velocities.keys(), 'inconsistent node addresses')
    return tuple(sum(F(w[c])*F(velocities[k][c]) for k, w in weights.items()) for c in range(2))


def product_budget(norm, radius, speed, velocity_error, full_charge) -> dict:
    """Joint l1 change in two fluxes on one outline. No component cancellation."""
    require(min(norm, radius, speed, velocity_error, full_charge) >= 0, 'negative product input')
    weight = upper(F(radius)*F(speed))
    velocity = upper(max(F(norm)*F(velocity_error), 2*F(full_charge)))
    cross = upper(F(radius)*F(velocity_error))
    return dict(weight_cost=weight, velocity_cost=velocity, cross_cost=cross,
                product_cost=outward(weight, velocity, cross))


def scaled_budget(coefficients: tuple, scale, s: F, flux_cost, pct) -> tuple[float, dict]:
    """Bound the change in both responses under the same error accounting."""
    x, z = coefficients
    low, high = F(scale.low), F(scale.high)
    require(low <= s <= high < 0 and flux_cost >= 0, 'scale or flux budget')
    flux = upper(max(abs(low), abs(high))*F(flux_cost))
    normalization = upper(max(s-low, high-s)*(abs(x)+abs(z))/abs(s))
    mismatch = upper(abs(x+z-(100+F(pct.value))))
    previous = upper(max(F(pct.value)-F(pct.low), F(pct.high)-F(pct.value)))
    error = max(previous, outward(flux, normalization, mismatch))
    return error, dict(flux_cost=flux_cost, scaled_flux_cost=flux, scale_cost=normalization,
                       identity_gap=mismatch, prior_cost=previous, response_cost=error)


def coefficients(row: dict, scale, cx: F, cz: F, flux_cost) -> tuple[tuple, float, dict]:
    """Keep the nominal K fixed and the *signed* 9 mm effect E in the denominator."""
    k, e, p = (saved_interval(row, key) for key in ('factor', 'effect', 'pct'))
    require(k.sign == 'positive' and e.sign == 'negative' and PERCENT*k/e == scale,
            'changed normalization')
    s = 100*F(k.value)/F(e.value)
    gap = upper(abs(cx+cz-(F(float(row['facing']))-F(float(row['far'])))))
    require(gap < 1e-8, 'contrast does not reproduce the measurement')
    estimate = F(k.value)*(cx+cz)
    weighted = 100*(estimate-F(e.value))/F(e.value)
    for name, value in [('estimate', estimate), ('pct', weighted)]:
        prior = saved_interval(row, name)
        require(F(prior.low) <= value <= F(prior.high), 'outside original '+name)
    x, z = s*cx, s*cz
    require(x+z == weighted+100, 'shared scale identity')
    error, costs = scaled_budget((x, z), scale, s, flux_cost, p)
    require(costs['identity_gap'] < 1e-8, 'shared response disagrees with P+100')
    require(min(abs(x), abs(z), abs(x+z)) > 4*F(error), 'unresolved response sign')
    record = dict(cx=float(cx), cz=float(cz), contrast=float(cx+cz), contrast_gap=gap,
                  estimate=float(estimate), pct=p.value, weighted_pct=float(weighted),
                  scale=scale.value, low_scale=scale.low, high_scale=scale.high,
                  x_points=float(x), z_points=float(z), shared=float(abs(x+z)),
                  separate=float(abs(x)+abs(z)), ratio=float((abs(x)+abs(z))/abs(x+z)),
                  exact_cx=cx, exact_cz=cz, exact_x=x, exact_z=z, **costs)
    return (x, z), error, record


def extremes(model: str, xy: tuple) -> tuple[F, dict]:
    """Signed changes at all corners for unit fractional gain."""
    x, z = xy
    gain = abs(x+z) if model == 'shared' else abs(x)+abs(z)
    values = {(a, b): a*x+b*z for a, b in CORNERS[model]}
    require((min(values.values()), max(values.values())) == (-gain, gain), 'gain extrema')
    return gain, values


def ppm(ticks: int) -> str:
    """Exact 0.01 ppm steps, including trailing zeros."""
    units, hundredths = divmod(ticks, 100)
    require(ticks >= 0 and TICKS == 100_000_000, 'reporting grid')
    return f'{units}.{hundredths:02d}'


def decide(row: dict, meta: dict, model: str, g: Gain, tables: dict) -> F:
    """Retain both deviations of both signed margins. Never accept equality."""
    p = saved_interval(row, 'pct')
    require(ONE-abs(p) == saved_interval(row, 'margin'), 'changed margin')
    sides = margins(p)
    limit, ticks = allowance(sides, g)
    b = F(ticks or 0, TICKS)
    loss, extra = g.value*b, F(g.error)*b
    checks = []
    for name, m in sides.items():
        after = m.reduced(g, b)
        minus, plus = after.tests
        require(after.tests == tuple(t-g.strict*b for t in m.tests), 'strict margin identity')
        checks.extend(after.tests)
        tables['conditions'].append(dict(**meta, model=model, margin=name,
            center=m.center, low=m.low, high=m.high, minus=m.tests[0], plus=m.tests[1],
            strict_cost=g.strict, ticks=ticks, remaining=after.center,
            remaining_low=after.low, remaining_high=after.high, remaining_minus=minus,
            remaining_plus=plus, passed=min(minus, plus) > 0))
    limiting = min(sides, key=lambda k: min(sides[k].tests))
    room = min(sides[limiting].tests)
    require(room == limit*g.strict and min(checks) == room-loss-4*extra, 'cutoff identity')
    require((min(checks) > 0) == (ticks is not None) and
            room-g.strict*(b+F(1, TICKS)) <= 0, 'reporting step')
    tables['summary'].append(dict(**meta, model=model, pct=p.value, low_pct=p.low,
        high_pct=p.high, limiting=limiting, strict_room=nextafter(float(room), -inf),
        gain=float(g.value), gain_cost=g.error, open_ppm=limit*1_000_000,
        sufficient_ppm=ppm(ticks) if ticks else None, deterministic=upper(loss),
        added_sensitivity=upper(extra), strict_remaining=nextafter(float(min(checks)), -inf),
        outcome='sufficient' if ticks else 'unresolved'))
    return b
