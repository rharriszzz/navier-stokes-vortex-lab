"""Forward checks and numerical costs for the two constant gains at release."""
from fractions import Fraction as F

import numpy as np

from .ring_far import ORIGINS
from .ring_gain import AXES, product_budget
from .ring_gap_width import single
from .ring_grid import SHIFT, Trace, quadrature
from .ring_grid_check import MID
from .ring_map_check import SETTINGS, saved_interval
from .ring_mixed import FLOOR, H, upper
from .ring_radius import require
from .ring_velocity_margins import outward
from .ring_velocity_weights import indices


def discrepancy(a, b, limit=FLOOR) -> float:
    error = upper(abs(F(a)-F(b)))
    require(error < limit, f'difference {error} reaches or exceeds {limit}')
    return error


def net(curve, grid, values, cache, order=12, independent=False) -> float:
    """Apply the forward measurement without using any node weights.

    The signed net is linear. Only grid crossings and rim knots split
    its integrand. The one-way flows in R375 also split at flow reversals.
    """
    require(grid.ratio == 1. and grid.h == H and values.shape == grid.u.shape,
            'fixed full-square correction')
    data = type(grid)(grid.axes, values, H)
    path = Trace(curve, data, cache.get(curve, grid.axes), independent)
    angles, weights = quadrature(path.cuts, order)
    return float(weights @ path.rates(angles)[0])


def relabel(grid, phase):
    moved = np.asarray(phase)+[3, -2]
    labels = indices(grid, moved)
    axes = tuple(H*(i+t) for i, t in zip(labels, moved, strict=True))
    return type(grid)(axes, grid.u, H)


def integrate_axis(outline, patch, phase, c: int, origin: str, cache) -> tuple[dict, dict]:
    """Apply one velocity component, keeping every source and contour refinement."""
    mask = np.eye(2)[c]
    g = patch.fine
    u = g.u*mask
    curve = outline.curves[origin, 'fine']
    alternate = outline.alternate[origin]
    fluxes = {}
    for name, orders in SETTINGS.items():
        grid = patch.grids[orders.source]
        fluxes[name] = net(outline.curves[origin, name], grid, grid.u*mask, cache)
    for order in (4, 8):
        fluxes[f'gauss_{order}'] = net(curve, g, u, cache, order)
    fluxes['independent'] = net(alternate, g, u, cache, independent=True)
    fluxes['relabeled'] = net(curve, relabel(g, phase), u, cache, independent=True)
    fluxes['shifted'] = net(curve, g, u+SHIFT, cache)
    fluxes['shifted_spline'] = net(alternate, g, u+SHIFT, cache, independent=True)
    fine, spline = fluxes['fine'], fluxes['independent']
    drift = max(discrepancy(fine, fluxes['shifted'], 1e-8),
                discrepancy(spline, fluxes['shifted_spline'], 1e-8))
    last = {k: discrepancy(fine, fluxes[f'{k}_{n}']) for k, n in MID.items()}
    charges = dict(floor=FLOOR, **last, independent=discrepancy(fine, spline),
                   relabeled=discrepancy(fine, fluxes['relabeled'], 1e-8), drift=drift)
    return fluxes, dict(**charges, subtotal=outward(*charges.values()))


def check_side(outline, patch, sample, row, tables, cache) -> tuple[dict, float]:
    """Retain a forward and a weight-based bound for the same two contributions."""
    meta = dict(case=sample.name, width_mm=sample.width, side=outline.side)
    node = float(patch.nodes['full_charge'])
    checks, costs = {}, []
    for c, axis in enumerate(AXES):
        budgets = {}
        for origin in ORIGINS:
            fluxes, budgets[origin] = integrate_axis(outline, patch, sample.phase, c, origin, cache)
            checks[origin, axis] = fluxes
            tables['forward'].append(dict(**meta, axis=axis, origin=origin, **fluxes))
        peak = checks['peak', axis]['fine']
        residual = discrepancy(peak, patch.flux[c], 1e-8)
        shift = discrepancy(peak, checks['line', axis]['fine'])
        total = outward(max(b['subtotal'] for b in budgets.values()), residual, shift, node)
        costs.append(total)
        for origin, budget in budgets.items():
            tables['changes'].append(dict(**meta, axis=axis, origin=origin, **budget,
                residual=residual, shift=shift, node=node, total=total))

    # R379 bounds the entire vector in l1, so one maximum component
    # velocity suffices. The two sections can have different maxima.
    norm = sum(abs(F(w)) for pair in patch.weights.values() for w in pair)
    speed = float(np.max(np.abs(patch.fine.u)))
    recorded = [single('r379/uncertainty', side=outline.side, case=sample.name, origin=o)
                for o in ORIGINS]
    radius = float(recorded[0]['total'])
    require(radius == float(recorded[1]['total']) and radius >= FLOOR, 'weight sensitivity')
    product = product_budget(norm, radius, speed, patch.radius, node)
    direct = saved_interval(row, outline.side)
    signed = sum(patch.flux)
    discrepancy(signed, direct.value, 1e-8)
    require(F(direct.low) <= signed <= F(direct.high), 'outside direct flux interval')
    original = upper(max(signed-F(direct.low), F(direct.high)-signed))
    forward = outward(*costs)
    total = max(product['product_cost'], forward, original)
    tables['uncertainty'].append(dict(**meta, norm=norm, radius=radius, speed=speed,
        velocity_error=patch.radius, node=node, **product, forward_cost=forward,
        direct_cost=original, total=total))
    return checks, total


def verify_products(checks, projected, meta, tables) -> dict:
    """Check each component against all four R379 weight projections."""
    products = {}
    for (origin, method), weighted in projected.items():
        side_flux = {}
        column = 'net' if method == 'fine' else 'alt_net'
        for side in checks:
            original = single('r375/direct_budgets', case=meta['case'], side=side,
                              width_mm=meta['width_mm'], assumed_mm=H, origin=origin, setting='fine')
            side_flux[side] = float(original[column])
            total = sum(F(checks[side][origin, axis][method]) for axis in AXES)
            discrepancy(total, side_flux[side], 1e-8)
        delta = []
        for axis, value in zip(AXES, weighted, strict=True):
            facing = checks['facing'][origin, axis][method]
            far = checks['far'][origin, axis][method]
            flux = F(facing)-F(far)
            delta.append(flux)
            error = discrepancy(flux, value, 1e-8)
            tables['products'].append(dict(case=meta['case'], width_mm=meta['width_mm'],
                origin=origin, method=method, axis=axis, facing=facing, far=far,
                forward=float(flux), weighted=float(value), error=error))
        products[origin, method] = (side_flux, delta)
    return products
