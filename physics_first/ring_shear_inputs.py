"""Rebuild H = ∮ u_z nₓ with the R375 readings and R379–R381 costs."""
from dataclasses import replace
from fractions import Fraction as F
from functools import lru_cache

import numpy as np

from .ring_direction_forward import AGREE, METHODS, NORMAL, curve_at, orientation
from .ring_far import ORIGINS
from .ring_gain import AXES, product_budget
from .ring_gain_forward import discrepancy, integrate_axis
from .ring_gain_inputs import maps
from .ring_gap_width import single
from .ring_mixed import FLOOR, H
from .ring_radius import require
from .ring_radius_check import read
from .ring_shear import products
from .ring_sides import SIDES
from .ring_velocity_margins import outward
from .ring_velocity_sites import common_values
from .ring_velocity_weights import contrast, gather, integrated, node_keys, projected


@lru_cache(None)
def _table(name: str) -> list:
    return read(name+'.csv')


def saved(name: str, **keys) -> dict:
    row, = [r for r in _table(name) if all(r[k] == str(v) for k, v in keys.items())]
    return row


def forward_h(outline, sample, patch, cache, tables):
    """Integrate (u_z,0) directly at every original resolution."""
    meta = dict(case=sample.name, width_mm=sample.width, side=outline.side)
    grids = {n: type(g)(g.axes, g.u[..., ::-1], g.h) for n, g in patch.grids.items()}
    swapped = replace(patch, grids=grids)
    totals, checks = {}, {}
    for origin in ORIGINS:
        values, terms = integrate_axis(outline, swapped, sample.phase, 0, origin, cache)
        prev = saved('r381/forward', **meta, origin=origin, axis='x')
        gap = max(discrepancy(v, -float(prev[k]), AGREE) for k, v in values.items())
        tables['forward'].append(dict(**meta, origin=origin, **values, max_reversal_error=gap))
        tables['changes'].append(dict(**meta, origin=origin, **terms))
        totals[origin] = terms['subtotal']
        checks[origin] = values
    return checks, max(totals.values())


def cost(meta, patch, h: F, checks, subtotal, tables) -> float:
    """Retain the full joint weight and velocity cost for the single crossed term."""
    old = saved('r381/uncertainty', **meta)
    norm = sum(abs(F(w)) for pair in patch.weights.values() for w in pair)
    speed = float(np.max(np.abs(patch.fine.u)))
    node = float(patch.nodes['full_charge'])
    radius = float(old['radius'])
    for origin in ORIGINS:
        row = single('r379/uncertainty', case=meta['case'], side=meta['side'], origin=origin)
        require(float(row['total']) == radius >= FLOOR, 'weight radius')
    joint = product_budget(norm, radius, speed, patch.radius, node)
    require(F(old['norm']) == norm and all(float(old[k]) == v for k, v in joint.items()),
            'changed whole product cost')
    peak = checks['peak']['fine']
    residual = discrepancy(h, peak, AGREE)
    shift = discrepancy(peak, checks['line']['fine'])
    forward = outward(subtotal, residual, shift, node)
    prior = float(old['total'])
    require(prior == max(float(old[k]) for k in ('product_cost', 'forward_cost', 'direct_cost')),
            'changed earlier cost')
    total = max(forward, prior)
    require(-NORMAL[meta['side']]*h > 4*F(total), 'unresolved shear sign')
    tables['uncertainty'].append(dict(**meta, norm=norm, radius=radius, speed=speed,
        velocity_error=patch.radius, node=node, **joint, subtotal=subtotal, residual=residual,
        shift=shift, forward_cost=forward, prior=prior, total=total))
    return total


def section(outline, sample, patch, cache, tables):
    """Rebuild both orientations of the normal from their own curves."""
    meta = dict(case=sample.name, width_mm=sample.width, side=outline.side)
    sign = NORMAL[outline.side]
    require(outline.sign == sign, 'changed normal')
    checks, subtotal = forward_h(outline, sample, patch, cache, tables)
    grid = patch.fine
    labels = node_keys(grid, sample.phase)
    weights, parts = {}, {}
    for origin in ORIGINS:
        for method in METHODS:
            key = origin, method
            fields = dict(**meta, origin=origin, method=method)
            curve = curve_at(outline, *key)
            x, z = (saved('r381/products', **fields, axis=a) for a in AXES)
            area = -sign*float(x['signed_area'])
            orientation(curve, sign, area)
            project = projected if method == 'independent' else integrated
            data = project(curve, grid, cache.get(curve, grid.axes))
            w = weights[key] = gather(labels, data)
            values = parts[key] = products(w, patch.velocity)
            require(values == (F(x['normal']), F(z['normal']), -F(x['crossed'])),
                    'R381 signed product')
            net, loop = float(x['net']), float(x['loop'])
            gap = discrepancy(values.x+values.z, net, AGREE)
            loop_gap = discrepancy(sign*(F(z['crossed'])-values.h), loop, AGREE)
            forward = checks[origin][method]
            tables['products'].append(dict(**fields, sign=sign, area=area, net=net, loop=loop,
                x=values.x, z=values.z, h=values.h, forward=forward,
                h_error=discrepancy(values.h, forward, AGREE), net_error=gap, loop_error=loop_gap))
    primary = parts['peak', 'fine']
    require(primary == products(patch.weights, patch.velocity), 'changed peak products')
    total = cost(meta, patch, primary.h, checks, subtotal, tables)
    return parts, weights, total, checks['peak']['fine']


def recover(rims, sample, cache, tables):
    """Subtract node by node and verify all four independent contrasts."""
    key = dict(case=sample.name, width_mm=sample.width)
    nodes = dict(nodes=[])
    patches, original = maps(rims, sample, nodes)
    parts, weights, costs, forward = {}, {}, {}, {}
    for node in nodes['nodes']:
        side = node['side']
        require({k: str(v) for k, v in node.items()} == saved('r380/nodes', **key, side=side),
                'changed node evidence')
        parts[side], weights[side], costs[side], forward[side] = section(
            rims[side], sample, patches[side], cache, tables)
    shared = common_values({side: p.velocity for side, p in patches.items()})
    for pair, normal in original.items():
        fields = dict(**key, origin=pair[0], method=pair[1])
        previous = saved('r381/projections', **fields)
        w = contrast(*(weights[s][pair] for s in SIDES))
        value = products(w, shared)
        a, b = (parts[s][pair] for s in SIDES)
        require(value == tuple(x-y for x, y in zip(a, b, strict=True)), 'address subtraction')
        require(value[:2] == normal and value.h == -F(previous['minus_wx_uz']),
                'changed signed projection')
        tables['projections'].append(dict(**fields, nodes=len(w), facing=a.h, far=b.h,
                                          contrast=value.h, x=value.x, z=value.z))
    return patches, parts, costs, forward
