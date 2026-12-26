"""Compare the two translated line integrals on the original R375 arrays."""
from dataclasses import dataclass, field
from fractions import Fraction as F

import numpy as np

from .ring_direction_forward import AGREE, METHODS, NORMAL
from .ring_far import ORIGINS
from .ring_gain import components, product_budget
from .ring_gain_forward import discrepancy
from .ring_grid_check import MID
from .ring_map_check import SETTINGS, saved_interval
from .ring_mixed import H, upper
from .ring_outline_difference import direct_change, step
from .ring_outline_forward import check_frame, forward
from .ring_outline_geometry import OFFSETS, ZERO, labels, windows
from .ring_outline_weights import charge, norm, order, route
from .ring_radius import require
from .ring_shear_inputs import saved
from .ring_velocity_controls import product
from .ring_velocity_margins import outward
from .ring_velocity_weights import gather, node_keys

PRIMARY = ('peak', 'fine')


@dataclass
class Measurement:
    weights: dict = field(default_factory=dict)
    net: dict = field(default_factory=dict)
    direct: dict = field(default_factory=dict)
    common: dict = field(default_factory=dict)
    shared: dict = field(default_factory=dict)
    forward_cost: float = 0.
    absolute_cost: float = 0.
    paired_cost: float = 0.
    separate_cost: float = 0.


def refinements(meta, patch, data, frames, origin, off, tables):
    """Repeat the direct measurement at all source and contour settings."""
    trials = {}
    for name in (*SETTINGS, 'gauss_4', 'gauss_8', 'independent'):
        version = route(name)
        grid = patch.grids[SETTINGS.get(name, SETTINGS['fine']).source]
        split = data.paths[origin, version]
        if name in METHODS:
            frame = frames[origin, name]
            net, loop = frame['net'], frame['loop']
        else:
            net, loop = forward(split, grid, order(name))
        weighted = product(data.weights[origin, name], grid.u)
        gap = discrepancy(net, weighted, AGREE)
        trials[name] = net
        old_gap = None
        if off == ZERO:
            key = {k: meta[k] for k in ('case', 'width_mm', 'side')}
            old = saved('r375/direct_budgets', **key, origin=origin, assumed_mm=H,
                        setting='fine' if name == 'independent' else name)
            old_gap = discrepancy(net, float(old['alt_net' if name == 'independent' else 'net']),
                                  AGREE)
        tables['forward'].append(dict(**meta, origin=origin, setting=name, net=net, loop=loop,
                                      weighted=weighted, error=gap, original_error=old_gap))
    changes = {key: discrepancy(trials['fine'], trials[key])
               for key in (f'{k}_{n}' for k, n in MID.items())}
    checks = [frames[origin, method] for method in METHODS]
    changes.update(independent=discrepancy(trials['independent'], trials['fine']),
                   relabeled=max(r['relabeled'] for r in checks))
    return charge(changes, max(r['drift'] for r in checks))


def section_integrals(data, off, meta, patch, sample, measurement, reference, base, tables):
    """Independent paths and signed node products on both frames of reference."""
    keys = node_keys(patch.fine, sample.phase)
    sign = NORMAL[meta['side']]
    frames = {}
    swapped = {k: (v[1], v[0]) for k, v in patch.velocity.items()}
    for key, path in data.shared.items():
        origin, method = key
        independent = method == 'independent'
        split = data.paths[key]
        w = measurement.weights[key] = gather(keys, data.weights[key])
        x, z = components(w, patch.velocity)
        net = measurement.net[key] = x+z
        a, b = components(w, swapped)
        loop = sign*(b-a)
        old = saved('r382/products', case=sample.name, width_mm=sample.width,
                    side=meta['side'], origin=origin, method=method)
        if off == ZERO:
            require((x, z, a) == tuple(F(old[k]) for k in ('x', 'z', 'h')), 'zero components')
            discrepancy(net, float(old['net']), AGREE)
            discrepancy(loop, float(old['loop']), AGREE)
        raw = frames[key] = check_frame(split, patch.fine, sample.phase, ZERO, independent)
        shared = check_frame(path, patch.fine, sample.phase, off, independent)
        measurement.shared[key] = shared['net']
        measurement.direct[key] = raw['net']
        common = direct_change(reference.paths[key], split, patch.fine, independent)
        measurement.common[key] = common
        delta = net-base.net[key]
        separate = F(raw['net'])-F(base.direct[key])
        product_gap = discrepancy(net, raw['net'], AGREE)
        loop_gap = discrepancy(loop, raw['loop'], AGREE)
        common_gap = discrepancy(delta, common, AGREE)
        separate_gap = discrepancy(delta, separate, AGREE)
        shared_net = discrepancy(shared['net'], base.net[key], AGREE)
        shared_loop = discrepancy(shared['loop'], float(old['loop']), AGREE)
        tables['integrals'].append(dict(**meta, origin=origin, method=method, sign=sign,
            x=x, z=z, exact_loop=loop, **raw, product_error=product_gap, loop_error=loop_gap,
            delta=delta, separate=float(separate), common=common, separate_error=separate_gap,
            common_error=common_gap, shared_net=shared['net'], shared_loop=shared['loop'],
            shared_net_error=shared_net, shared_loop_error=shared_loop,
            shared_drift=shared['drift'], shared_relabel=shared['relabeled']))
    return frames


def sensitivity(meta, patch, data, original, current, base, off, budgets, tables):
    """Charge both endpoint products and the divided functional separately."""
    speed = float(np.max(np.abs(patch.fine.u)))
    node = float(patch.nodes['full_charge'])
    displacement = current.net[PRIMARY]-base.net[PRIMARY]
    residual = discrepancy(current.net[PRIMARY], current.direct[PRIMARY], AGREE)
    shift = discrepancy(current.direct[PRIMARY], current.direct['line', 'fine'])
    fwd = outward(max(x['subtotal'] for x in budgets.values()), shift, residual, node)
    for origin, row in budgets.items():
        tables['changes'].append(dict(**meta, origin=origin, **row, shift=shift, residual=residual,
                                      node=node, total=fwd))
    absorbed = upper(max(F(original.value)-F(original.low), F(original.high)-F(original.value)))
    current.forward_cost = max(fwd, absorbed)
    absolute = norm(data.weights[PRIMARY])
    whole = product_budget(absolute, data.radius, speed, patch.radius, node)
    old = saved('r380/uncertainty', **{k: meta[k] for k in ('case', 'width_mm', 'side')})
    prior = float(old['total'])
    current.absolute_cost = max(prior, current.forward_cost, whole['product_cost'])
    qnorm = F(0)
    qgap = delta_gap = paired_product = 0.
    if off == ZERO:
        require(F(original.low) <= current.net[PRIMARY] <= F(original.high), 'zero outside R375')
        require(absolute == F(old['norm']) and all(float(old[k]) == v for k, v in whole.items()),
                'R380 product costs')
    else:
        qnorm = norm(data.quotient[PRIMARY])
        t = step(off)[1]
        signed = t*sum(F(w)*F(u) for w, u in zip(data.quotient[PRIMARY].flat,
                                                   patch.fine.u.flat, strict=True))
        qgap = discrepancy(displacement, signed, AGREE)
        delta_gap = discrepancy(displacement, current.common[PRIMARY], AGREE)
        current.separate_cost = outward(base.absolute_cost, current.absolute_cost)
    divided = product_budget(qnorm, data.quotient_radius, speed, patch.radius,
                             node if off != ZERO else 0.)
    if off != ZERO:
        paired_product = upper(abs(t)*F(divided['product_cost']))
        current.paired_cost = outward(base.forward_cost, current.forward_cost,
                                       paired_product, 2*node, qgap, delta_gap)
    tables['uncertainty'].append(dict(**meta, speed=speed, velocity_error=patch.radius, node=node,
        norm=absolute, radius=data.radius, **whole, prior=prior, original_cost=absorbed,
        forward_cost=current.forward_cost, endpoint=current.absolute_cost, divided_norm=qnorm,
        divided_radius=data.quotient_radius, **{'divided_'+k: v for k, v in divided.items()},
        paired_product=paired_product, divided_error=qgap, common_error=delta_gap,
        paired_cost=current.paired_cost, separate_cost=current.separate_cost))


def measure(forms, side, sample, patch, row, tables):
    results = {}
    original = saved_interval(row, side)
    for off in OFFSETS:
        meta = dict(case=sample.name, width_mm=sample.width, side=side, **labels(off))
        data, result = forms[off], Measurement()
        results[off] = result
        tables['windows'].append(dict(**meta, **windows(patch.fine, sample.phase, sample.width, off)))
        frames = section_integrals(data, off, meta, patch, sample, result, forms[ZERO],
                                   results[ZERO], tables)
        budgets = {o: refinements(meta, patch, data, frames, o, off, tables) for o in ORIGINS}
        sensitivity(meta, patch, data, original, result, results[ZERO], off, budgets, tables)
    return results
