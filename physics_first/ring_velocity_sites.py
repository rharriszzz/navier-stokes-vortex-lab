"""One signed functional per placement. All components refer to laboratory x and z."""
from fractions import Fraction as F

import numpy as np

from .ring_far import ORIGINS
from .ring_grid import SHIFT
from .ring_map_check import saved_interval
from .ring_mixed import FLOOR, H, upper
from .ring_radius import require, within
from .ring_sides import SIDES
from .ring_velocity_controls import product, resolve, trace
from .ring_velocity_margins import decide, gain, outward
from .ring_velocity_weights import contrast, gather, node_keys


def common_values(parts: dict) -> dict:
    """A shared sensor can only have one reading in a given observation."""
    nodes = {}
    for side in SIDES:
        for key, v in parts[side].items():
            if key in nodes:
                require(np.array_equal(nodes[key], v), 'different readings at a shared node')
            nodes[key] = v
    return nodes


def response(weights: dict, values: dict) -> F:
    require(weights.keys() == values.keys(), 'inconsistent grid addresses')
    return sum(w*F(v) for k in weights
               for w, v in zip(weights[k], values[k], strict=True))


def coordinates(case, key) -> dict:
    i, j = key
    x, z = case.phase
    return dict(case=case.name, i=i, j=j, x_mm=(i+x)*H, z_mm=(j+z)*H)


def save_weights(case, keys, sides, tables):
    def split(origin, setting):
        return [gather(keys[s], sides[s].weights[origin][setting]) for s in SIDES]

    front, back = split('peak', 'fine')
    weights = contrast(front, back)
    line = contrast(*split('line', 'fine'))
    spline = contrast(*split('peak', 'independent'))
    other = contrast(*split('line', 'independent'))
    signs = {}
    for key, w in weights.items():
        # Give unused components zero error in the extremal field.
        signs[key] = tuple((v > 0)-(v < 0) for v in w)
        a, b = front.get(key, (0., 0.)), back.get(key, (0., 0.))
        tables['weights'].append(dict(**coordinates(case, key),
            facing=key in front, far=key in back, facing_x=a[0], facing_z=a[1],
            far_x=b[0], far_z=b[1], wx=float(w[0]), wz=float(w[1]),
            line_x=float(line[key][0]), line_z=float(line[key][1]),
            spline_x=float(spline[key][0]), spline_z=float(spline[key][1]),
            line_spline_x=float(other[key][0]), line_spline_z=float(other[key][1]),
            sign_x=signs[key][0], sign_z=signs[key][1]))
    return weights, signs


def extremal(study, case, keys, grids, signs, norm, tables) -> None:
    """Apply the same global unit field using the forward measurement on each rim."""
    for origin in ORIGINS:
        for alt in (False, True):
            for direction in (1, -1):
                flux = {}
                for side in SIDES:
                    o, g = study.rims[side], grids[side]
                    rim = o.alternate[origin] if alt else o.curves[origin, 'fine']
                    raw = np.array([signs[k] for k in keys[side]], dtype=float)
                    field = direction*raw.reshape(g.u.shape)
                    flux[side] = trace(rim, g, field, alt)
                achieved = flux['facing']-flux['far']
                target = direction*float(norm)
                error = within(achieved-target, 2*FLOOR, 'extremal response')
                tables['extrema'].append(dict(case=case.name, origin=origin,
                    method='spline' if alt else 'angular', direction=direction, **flux,
                    achieved=achieved, target=target, error=error))


def check_flux(study, row, side, grid, solution, tables) -> None:
    charged = saved_interval(row, side)
    for origin in ORIGINS:
        prior = study.budgets[side, row['case'], row['width_mm'], origin]
        for method, key in [('fine', 'net'), ('independent', 'alt_net')]:
            weights = solution.weights[origin][method]
            flux = product(weights, grid.u)
            difference = within(flux-prior[key], FLOOR, 'weighted reading')
            require(charged.low <= flux <= charged.high, 'outside the charged flux')
            drift = within(product(weights, grid.u+SHIFT)-flux, 1.e-8, 'shifted readings')
            tables['products'].append(dict(case=row['case'], width_mm=row['width_mm'],
                side=side, origin=origin, method=method, flux=flux, original=prior[key],
                difference=difference, drift=drift, low=charged.low, high=charged.high))


def observation(study, row, case, keys, sides, weights, g, tables) -> None:
    parts = {}
    for side in SIDES:
        grid = study.grids[side, case.name, row['width_mm']]
        require(node_keys(grid, case.phase) == keys[side], 'nodes changed with width')
        parts[side] = gather(keys[side], grid.u)
        check_flux(study, row, side, grid, sides[side], tables)
    values = common_values(parts)
    for key in sorted(values):
        x, z = values[key]
        tables['velocities'].append(dict(**coordinates(case, key), width_mm=row['width_mm'],
                                         ux_mm_s=x, uz_mm_s=z))
    signed = response(weights, values)
    difference = abs(signed-(F(row['facing'])-F(row['far'])))
    within(float(difference), 1.e-8, 'signed contrast')
    estimate = F(row['factor'])*signed
    pct = 100*(estimate-F(row['effect']))/F(row['effect'])
    for name, value in [('estimate', estimate), ('pct', pct)]:
        old = saved_interval(row, name)
        require(F(old.low) <= value <= F(old.high), 'contrast outside interval')
    tables['contrast'].append(dict(case=case.name, width_mm=row['width_mm'], nodes=len(values),
        facing=row['facing'], far=row['far'], weighted=float(signed), difference=upper(difference),
        weighted_estimate=float(estimate), original_estimate=row['estimate'],
        weighted_pct=float(pct), original_pct=row['pct'], low=row['low_pct'], high=row['high_pct']))
    decide(row, g, tables)


def placement(study, case, tables) -> None:
    grids = {s: study.grids[s, case.name, 0.] for s in SIDES}
    keys = {s: node_keys(grid, case.phase) for s, grid in grids.items()}
    sides = {s: resolve(study.rims[s], case, grids[s], tables) for s in SIDES}
    weights, signs = save_weights(case, keys, sides, tables)
    components = list(zip(*weights.values(), strict=True))
    x, z = [sum(map(abs, v)) for v in components]
    norm = x+z
    require(response(weights, signs) == norm, 'extremal sign pattern')
    dx, dz = map(sum, components)
    drift = upper(abs(dx)+abs(dz))
    within(drift, 1.e-8, 'constant vector response')
    cost = outward(*(sides[s].error for s in SIDES))
    g, record = gain(norm, cost, study.scale)
    tables['gains'].append(dict(case=case.name, phase_x=case.phase[0], phase_z=case.phase[1],
        nodes=len(weights), shared=len(set(keys['facing']) & set(keys['far'])),
        nonzero=sum(bool(a or b) for a, b in weights.values()),
        sum_x_mm=float(dx), sum_z_mm=float(dz), uniform_mm=drift,
        norm_x_mm=float(x), norm_z_mm=float(z), **record))
    extremal(study, case, keys, grids, signs, norm, tables)
    for row in study.observations:
        if row['case'] == case.name:
            observation(study, row, case, keys, sides, weights, g, tables)
