"""Numerical controls for R392. Work per grid coordinate before dividing by H."""
from dataclasses import dataclass
from fractions import Fraction as F

import numpy as np

from .ring_direction_forward import AGREE, METHODS
from .ring_far import ORIGINS
from .ring_flight import Observation
from .ring_gain import AXES, components, product_budget
from .ring_gain_forward import discrepancy, relabel
from .ring_grid import SHIFT
from .ring_map_check import SETTINGS
from .ring_mixed import FLOOR, H, upper
from .ring_opposite_inputs import layout
from .ring_outline_geometry import ZERO
from .ring_outline_measure import PRIMARY
from .ring_outline_weights import TRIALS, charge, norm, order, route, weight_cost
from .ring_radius import require, within
from .ring_shear_inputs import saved
from .ring_tangent import forward, integrated, projected
from .ring_velocity_margins import distance, outward
from .ring_velocity_weights import gather, node_keys


@dataclass
class Derivatives:
    paths: dict
    values: dict
    radii: tuple
    keys: list


def resolve(outline, sample, grid, tables):
    """Regenerate the original cuts and compare full node vectors, before velocity products."""
    meta = dict(case=sample.name, side=outline.side)
    original = layout(outline, sample, grid)
    paths = original.forms[ZERO].paths
    values, errors = {}, [[], []]
    for origin in ORIGINS:
        for name in TRIALS:
            split = paths[origin, route(name)]
            phase = sample.phase if name == 'relabeled' else None
            q = integrated(split, grid, order(name), phase)
            # For one scalar node basis, plane divergence against n
            # is the transpose of the gradient against n.
            divergence = q.transpose(3, 1, 2, 0)
            w = projected(split, grid) if name == 'independent' else q
            finer = integrated(split, grid, order(name), phase, True)
            values[origin, name] = w
            for a, axis in enumerate(AXES):
                adjoint = distance(q[a], divergence[a])
                separate = distance(w[a], q[a])
                halved = distance(finer[a], q[a])
                if name != 'gauss_4':
                    within([adjoint, separate, halved], AGREE, 'derivative projections')
                errors[a].append((adjoint, separate, halved))
                tables['identities'].append(dict(**meta, axis=axis, origin=origin, setting=name,
                    adjoint=adjoint, separate=separate, halved=halved,
                    arcs=split.diagnostics['arcs'], edges=split.diagnostics['edges'],
                    tangencies=split.diagnostics['tangencies'],
                    clearance=split.diagnostics['clearance_mm']))
    keys = node_keys(grid, sample.phase)
    old = saved('r383/weight_costs', **meta, dx_um=0, dz_um=0, origin='peak', form='absolute')
    prior = float(old['total'])
    require(prior >= FLOOR, 'original weight floor')
    radii = []
    for a, axis in enumerate(AXES):
        group = dict(**meta, axis=axis)
        refined = weight_cost(group, {k: v[a] for k, v in values.items()}, grid, 0., tables)
        adjoint, separate, halved = map(max, zip(*errors[a], strict=True))
        radius = outward(max(prior, refined), adjoint, separate, halved)
        tables['radii'].append(dict(**group, prior=prior, refined=refined, adjoint=adjoint,
            separate=separate, halved=halved, radius=radius, norm=norm(values[PRIMARY][a])))
        radii.append(radius)
        by_path = {key: gather(keys, values[key][a]) for key in
                   (PRIMARY, ('line', 'fine'), ('peak', 'independent'), ('line', 'independent'))}
        for i, j in keys:
            row = dict(**group, i=i, j=j)
            for tag, vector in zip(('w', 'line_', 'spline_', 'line_spline_'), by_path.values(),
                                   strict=True):
                row[tag+'x'], row[tag+'z'] = vector[i, j]
            tables['weights'].append(row)
    return Derivatives(paths, values, tuple(radii), keys)


def evaluate(meta, sample, patch, form, tables):
    """Reconstruct the field first and integrate both derivative formulas.

    Keep x and z velocity components separate, even in the error estimate.
    """
    rows, drift = {}, {}
    for origin in ORIGINS:
        for name in TRIALS:
            path = form.paths[origin, route(name)]
            grid = patch.grids[SETTINGS[name].source] if name in SETTINGS else patch.fine
            if name == 'relabeled':
                grid = relabel(grid, sample.phase)
            q, d, velocity = forward(path, grid, order(name))
            require(node_keys(grid, sample.phase) == form.keys, 'changed grid')
            if name in METHODS:
                moved = type(grid)(grid.axes, grid.u+SHIFT, H)
                q0, d0, _ = forward(path, moved)
                drift[origin, name] = np.maximum(abs(q-q0), abs(d-d0))
                within(drift[origin, name], AGREE, 'constant velocity')
            weights = form.values[origin, name]
            u = gather(form.keys, grid.u)
            for a, axis in enumerate(AXES):
                products = components(gather(form.keys, weights[a]), u)
                for c, component in enumerate(AXES):
                    center = products[c]
                    error = discrepancy(center, q[a, c], AGREE)
                    gap = upper(abs(F(q[a, c])-F(d[a, c])))
                    if name != 'gauss_4':
                        within(gap, AGREE, 'plane divergence integral')
                    row = dict(**meta, axis=axis, component=component, origin=origin, setting=name,
                        product=center, normal=q[a, c], divergence=d[a, c], residual=error,
                        gap=gap, velocity_check=velocity,
                        drift=drift[origin, name][a, c] if name in METHODS else None)
                    tables['forward'].append(row)
                    rows[origin, name, a, c] = row
    return rows


def charges(meta, rows, a, c, node, tables):
    """Upper sum of the forward terms and independent identity discrepancies."""
    budgets, gaps, residuals = {}, [], []
    for origin in ORIGINS:
        current = {n: rows[origin, n, a, c] for n in TRIALS}
        base = F(current['fine']['normal'])
        changes = {n: upper(abs(base-F(w['normal']))) for n, w in current.items()}
        within(changes['relabeled'], AGREE, 'flux derivative under relabeling')
        drift = upper(max(current[n]['drift'] for n in METHODS))
        budgets[origin] = charge(changes, drift)
        gaps.extend(r['gap'] for r in current.values())
        residuals.extend(r['residual'] for r in current.values())
    shift = discrepancy(rows['peak', 'fine', a, c]['normal'], rows['line', 'fine', a, c]['normal'])
    cost = outward(node, shift, max(r['subtotal'] for r in budgets.values()))
    for origin, budget in budgets.items():
        tables['changes'].append(dict(**meta, component=AXES[c], origin=origin, **budget,
                                     shift=shift, node=node, cost=cost,
                                     gap=max(gaps), residual=max(residuals)))
    return cost, max(gaps), max(residuals)


def measure(site, side, sample, patch, form, tables):
    meta = dict(**site, side=side)
    rows = evaluate(meta, sample, patch, form, tables)
    node = float(patch.nodes['full_charge'])
    speed = float(np.max(np.abs(patch.fine.u)))
    result = []
    for a, axis in enumerate(AXES):
        group = dict(**meta, axis=axis)
        terms = [charges(group, rows, a, c, node, tables) for c in range(2)]
        forward_cost, gap, residual = [outward(*parts) for parts in zip(*terms, strict=True)]
        radius = form.radii[a]
        size = norm(form.values[PRIMARY][a])
        product = product_budget(size, radius, speed, patch.radius, node)
        total = outward(max(forward_cost, product['product_cost']), gap, residual)
        x, z = components(gather(form.keys, form.values[PRIMARY][a]), patch.velocity)
        require((x, z) == tuple(rows[*PRIMARY, a, c]['product'] for c in range(2)),
                'different reference derivative')
        value, cost = -(x+z)/F(H), F(total)/F(H)
        tables['uncertainty'].append(dict(**group, norm=size, radius=radius, speed=speed,
            velocity_error=patch.radius, node=node, **product, forward_cost=forward_cost,
            gap=gap, residual=residual, total=total, x=x, z=z, response=value, cost=cost))
        result.append(Observation(value, cost, cost, cost))
    return tuple(result)
