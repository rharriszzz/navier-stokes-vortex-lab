"""R381. Circulation mixed into a fixed outward-flux measurement at release."""
from fractions import Fraction as F
from itertools import product
from math import inf, nextafter

from .ring_direction_bounds import (DEG, PI, RAD, SIGNS, Response, allowance, alternating,
                                    costs, decimal, degree_ticks)
from .ring_gain_forward import discrepancy
from .ring_grid_check import ONE, PERCENT
from .ring_map_check import saved_interval
from .ring_mixed import upper
from .ring_radius import require
from .ring_sides import SIDES
from .ring_velocity_margins import Margin, margins, outward


def down(x: F) -> float:
    return nextafter(float(x), -inf) if x else 0.


def budget(parts, charges, scale, s: F, reference: F, prior=0.) -> tuple[F, float, dict]:
    """Scale two signed sections. Add absolute errors before applying any signs."""
    lo, hi = F(scale.low), F(scale.high)
    require(lo <= s <= hi < 0 and min(*charges.values(), prior) >= 0, 'response scale or costs')
    facing, far = (parts[side] for side in SIDES)
    contrast = sum(facing)-sum(far)
    coefficient = s*contrast
    magnitude = sum(abs(v) for pair in (facing, far) for v in pair)
    combined = outward(*(charges[side] for side in SIDES))
    changed_flux = upper(max(abs(lo), abs(hi))*F(combined))
    changed_scale = upper(max(s-lo, hi-s)*magnitude)
    gap = discrepancy(coefficient, reference, 1e-8)
    cost = max(prior, outward(changed_flux, changed_scale, gap))
    require(abs(coefficient) > 4*F(cost), 'unresolved response')
    details = dict(facing=sum(facing), far=sum(far), contrast=contrast, magnitude=magnitude,
                   facing_cost=charges['facing'], far_cost=charges['far'], flux_cost=combined,
                   scaled_flux_cost=changed_flux, scale_cost=changed_scale, identity_gap=gap,
                   prior_cost=prior, total=cost)
    return coefficient, cost, details


def coefficients(meta, row, scale, parts, turned, original, loop, tables) -> Response:
    """A = S(F−B), B = S times the signed flux of J(u), in percentage points."""
    k, e, p = (saved_interval(row, key) for key in ('factor', 'effect', 'pct'))
    require(k.sign == 'positive' and e.sign == 'negative' and PERCENT*k/e == scale,
            'changed normalization')
    s = 100*F(k.value)/F(e.value)
    for a, b in product((k.low, k.high), (e.low, e.high)):
        require(F(scale.low) <= 100*F(a)/F(b) <= F(scale.high), 'scale corner')
    normal = {side: patch.flux for side, patch in parts.items()}
    crossed = {side: patch.flux for side, patch in turned.items()}
    base = original['components']
    ab = tuple(x-y for x, y in zip(normal['facing'], normal['far'], strict=True))
    require(ab == (F(base['exact_cx']), F(base['exact_cz'])), 'changed R380 components')
    charges = {side: float(original[side]['total']) for side in SIDES}
    a, da, normal_cost = budget(normal, charges, scale, s, 100+F(p.value),
                                float(base['response_cost']))
    b, db, crossed_cost = budget(crossed, loop['costs'], scale, s,
                                 s*sum(F(v) for v in loop['circulations'].values()))
    require(a == F(base['exact_x'])+F(base['exact_z']) and a > 0 > b, 'direction response')
    for name, record in [('normal', normal_cost), ('crossed', crossed_cost)]:
        tables['charges'].append(dict(case=row['case'], width_mm=row['width_mm'],
                                      coefficient=name, **record))
    tables['response'].append(dict(**meta, scale=float(s), low_scale=scale.low,
        high_scale=scale.high, facing_net=float(sum(normal['facing'])),
        far_net=float(sum(normal['far'])), facing_cross=float(sum(crossed['facing'])),
        far_cross=float(sum(crossed['far'])), contrast=float(normal_cost['contrast']),
        loop_sum=float(crossed_cost['contrast']), normal=float(a), crossed=float(b),
        exact_normal=a, exact_crossed=b, normal_error=da, crossed_error=db,
        ratio=float(abs(b/a))))
    return Response(a, b, F(da), F(db))


def decide(row, meta, response: Response, tables) -> F:
    """Prove both strict inequalities on each margin, including the next tick."""
    p = saved_interval(row, 'pct')
    require(ONE-abs(p) == saved_interval(row, 'margin'), 'changed baseline')
    sides = margins(p)
    rooms = {key: min(m.tests) for key, m in sides.items()}
    ticks = allowance(rooms, response)
    b = F(ticks or 0, RAD)
    deg = degree_ticks(b)
    require(F(deg, DEG)*PI.high <= 180*b < F(deg+1, DEG)*PI.low, 'degree conversion')
    key = dict(case=row['case'], width_mm=row['width_mm'])
    rows = {}
    for stage, radius in [('reported', b), ('next', b+F(1, RAD))]:
        if radius > 1:
            continue
        sine, bend = alternating(radius, 1), alternating(radius, 2)
        tables['angles'].append(dict(**key, step=stage, radians=radius, sine_low=sine.low,
            sine_high=sine.high, bend_low=bend.low, bend_high=bend.high))
        for name, cost in costs(response, radius).items():
            m = sides[name]
            loss, extra = cost.loss.high, cost.extra.high
            shifted = Margin(m.center-loss, m.low-loss-extra, m.high-loss+extra)
            minus, plus = shifted.tests
            require(shifted.tests == tuple(t-cost.strict.high for t in m.tests),
                    'margins after deterministic and numerical changes')
            angle_sign = -SIGNS[name]*((response.crossed > 0)-(response.crossed < 0))
            checks = dict(**key, step=stage, margin=name, angle_sign=angle_sign, peak=cost.where,
                center=m.center, low=m.low, high=m.high, minus=m.tests[0], plus=m.tests[1],
                loss_low=cost.loss.low, loss_high=loss, extra_low=cost.extra.low, extra_high=extra,
                remaining_minus=minus, remaining_plus=plus, max_remaining=rooms[name]-cost.strict.low,
                decision=cost.decision(rooms[name]))
            rows[stage, name] = checks
            tables['conditions'].append(checks)
    limiting = min(sides, key=lambda name: min(rows['reported', name]['remaining_minus'],
                                                 rows['reported', name]['remaining_plus']))
    result = rows['reported', limiting]
    slack = min(result['remaining_minus'], result['remaining_plus'])
    require((slack > 0) == (ticks is not None), 'reported angle')
    following = [r for (stage, name), r in rows.items() if stage == 'next']
    next_row = min(following, key=lambda r: r['max_remaining']) if following else None
    outcome = 'sufficient' if ticks else 'unresolved'
    if ticks and next_row is not None:
        require(any(r['decision'] != 'sufficient' for r in following), 'missed angular step')
    tables['summary'].append(dict(**meta, pct=p.value, low_pct=p.low, high_pct=p.high,
        limiting=limiting, strict_room=down(rooms[limiting]), worst_sign=result['angle_sign'],
        sufficient_rad=decimal(ticks, RAD) if ticks else None,
        sufficient_deg=decimal(deg, DEG) if ticks else None, deterministic=upper(result['loss_high']),
        added_sensitivity=upper(result['extra_high']), strict_remaining=down(slack),
        next_rad=decimal(ticks+1, RAD) if ticks is not None and next_row else None,
        next_remaining=upper(next_row['max_remaining']) if next_row else None,
        next_decision=next_row['decision'] if next_row else None, outcome=outcome))
    return b
