"""R386. Direct integration on native splits, including both tangent components."""
from fractions import Fraction as F
from math import fsum

import numpy as np

from .ring_direction_forward import AGREE, METHODS, NORMAL
from .ring_far import ORIGINS
from .ring_gain_forward import discrepancy
from .ring_grid import SHIFT
from .ring_grid_check import MID
from .ring_loop import TARGET, projection
from .ring_map_check import SETTINGS
from .ring_mixed import H
from .ring_opposite_forward import difference, evaluate, nodes
from .ring_outline_geometry import ZERO, labels, translated_grid
from .ring_outline_measure import PRIMARY
from .ring_outline_weights import charge, order, route
from .ring_radius import require, within
from .ring_radius_check import read
from .ring_shear_inputs import saved
from .ring_velocity_margins import outward
from .ring_velocity_weights import indices

TRIALS = (*SETTINGS, 'gauss_4', 'gauss_8', 'independent')
PARTS = ('x', 'z', 'loop')


def integrate(split, grid, n=12):
    """Evaluate the independent inverse cubic before either tangent product."""
    t, w = nodes(split.cuts, n)
    p, dl = split.rim.path(t)
    u = evaluate(grid, p)
    x, z = (u*dl).T
    return dict(x=fsum(w*x), z=fsum(w*z), loop=fsum(w*(x+z)))


def reference(side, forms, tables):
    """Check the original vorticity level argument on the ideal section only."""
    sign = NORMAL[side]
    for origin in ORIGINS:
        ref = saved('r351/budgets', gap_mm=9., side=side, paired=1, origin=origin,
                    resolution='fine', fraction=.5)
        level = float(ref['level_s'])
        require(level > 0 and float(ref['min_descent_scaled']) > 0, 'ambiguous level')
        flux, loop = (1e6*float(ref[k]) for k in ('flux', 'loop'))
        within([flux-float(TARGET), loop-float(TARGET)], AGREE, 'ideal half circulation')
        for method in METHODS:
            path = forms[ZERO].paths[origin, method]
            theta, w = nodes(path.cuts, 12)
            p, dl = path.rim.path(theta)
            x, z = (p-path.rim.center).T
            dx, dz = dl.T
            signed_area = .5*fsum(w*(x*dz-z*dx))
            closure = np.array([-sign*fsum(w*dz), sign*fsum(w*dx)])
            gradient = level*closure
            require(path.rim.sign == sign and -sign*signed_area > 0, 'traversal')
            within(-sign*signed_area-float(ref['area_mm2']), AGREE, 'ideal area')
            within(gradient, AGREE, 'integral of constant boundary value')
            tables['reference'].append(dict(side=side, origin=origin, method=method,
                signed_area_mm2=signed_area, clockwise_sign=sign, target_clockwise=sign*TARGET,
                flux=flux, loop=loop, level_s=level, normal_x_mm=closure[0],
                normal_z_mm=closure[1], gradient_x_mm_s=gradient[0], gradient_z_mm_s=gradient[1]))


def frame(split, shared, native, phase, field, baseline):
    """Move all positions together, and check labels and uniform drift in each frame."""
    off = split.rim.offset
    require(shared.rim.offset == off, 'unmatched frame')
    moved = translated_grid(native, off)
    matched = integrate(shared, moved)
    new_phase = np.asarray(phase)+[3, -2]
    ids = indices(native, new_phase)
    errors = {k: {'drift': 0., 'relabeled': 0.} for k in PARTS}
    for path, grid, shift, ref in [(split, native, ZERO, field), (shared, moved, off, matched)]:
        axes = tuple(H*(i+t)+d/1000 for i, t, d in zip(ids, new_phase, shift, strict=True))
        require(all(np.array_equal(a, b) for a, b in zip(axes, grid.axes, strict=True)),
                'integer shift changed nodes')
        for name, g in [('relabeled', type(grid)(axes, native.u, H)),
                        ('drift', type(grid)(grid.axes, native.u+SHIFT, H))]:
            check = integrate(path, g)
            for k in PARTS:
                errors[k][name] = max(errors[k][name], discrepancy(check[k], ref[k], AGREE))
    maximum = max(discrepancy(matched[k], baseline[k], AGREE) for k in PARTS)
    return matched['loop'], maximum, errors


def native(sample, side, patch, layout, tables):
    """All source, contour and quadrature checks use their own cell and knot cuts."""
    meta = dict(case=sample.name, width_mm=sample.width, side=side)
    earlier = {(int(r['dx_um']), int(r['dz_um']), r['origin'], r['setting']): float(r['loop'])
               for r in read('r383/forward.csv') if all(r[k] == str(v) for k, v in meta.items())}
    fields = {}
    for off, form in layout.forms.items():
        for origin in ORIGINS:
            for name in TRIALS:
                path = form.paths[origin, route(name)]
                grid = patch.grids[SETTINGS.get(name, SETTINGS['fine']).source]
                values = fields[off, origin, name] = integrate(path, grid, order(name))
                prior = earlier.pop((*off, origin, name))
                tables['forward'].append(dict(**meta, **labels(off), origin=origin, setting=name,
                    **values, prior=prior, error=discrepancy(values['loop'], prior, AGREE),
                    sum_error=discrepancy(F(values['x'])+F(values['z']), values['loop'], AGREE)))
    require(not earlier, 'unmatched forward checks')
    return fields


def compare(meta, off, patch, layout, phase, fields, tables):
    """Compare direct, projected, shared-frame and common-arc changes on each path."""
    sign = NORMAL[meta['side']]
    changed, root = layout.forms[off], layout.forms[ZERO]
    products, controls, gaps = {}, {}, {}
    for key, shared in changed.shared.items():
        origin, method = key
        w = layout.weights[off][key]
        x, z = projection(w, patch.velocity, sign)
        value = x+z
        fields_here = dict(origin=origin, method=method)
        prior = saved('r383/integrals', **meta, **fields_here)
        require(sign == int(prior['sign']) and value == F(prior['exact_loop']), 'prior loop')
        if off == ZERO:
            for axis, component in [('x', z), ('z', x)]:
                earlier = saved('r381/products', **{k: meta[k] for k in ('case', 'width_mm', 'side')},
                                **fields_here, axis=axis)
                require(sign*component == F(earlier['crossed']), 'crossed component')
        field = fields[off, *key]
        baseline = fields[ZERO, *key]
        split = changed.paths[key]
        matched, error, controls[key] = frame(split, shared, patch.fine, phase, field, baseline)
        common = difference(split, root.paths[key], patch.fine).loop
        original = sum(projection(layout.weights[ZERO][key], patch.velocity, sign))
        delta = value-original
        independent = F(field['loop'])-F(baseline['loop'])
        common_error = discrepancy(delta, common, AGREE)
        separate_error = discrepancy(delta, independent, AGREE)
        gaps[key] = max(common_error, separate_error)
        products[key] = dict(x=x, z=z, loop=value)
        residual = {k+'_error': discrepancy(products[key][k], field[k], AGREE) for k in PARTS}
        tables['products'].append(dict(**meta, **fields_here, clockwise_sign=sign, x=x, z=z,
            loop=value, clockwise=sign*value, direct=field['loop'], **residual, delta=delta,
            common=common, separate=independent, common_error=common_error,
            separate_error=separate_error, matched=matched, matched_error=error,
            **{k+'_'+test: v for k in PARTS for test, v in controls[key][k].items()}))
    return products[PRIMARY], controls, gaps[PRIMARY]


def forward_costs(meta, off, node, fields, products, controls, tables):
    """Build new numerical charges around the loop, and per physical component."""
    costs = {}
    for part in PARTS:
        totals = {}
        for origin in ORIGINS:
            fine = fields[off, origin, 'fine'][part]
            changes = {name: discrepancy(fine, fields[off, origin, name][part])
                       for name in [*(f'{k}_{v}' for k, v in MID.items()), 'independent']}
            checks = [controls[origin, method][part] for method in METHODS]
            changes['relabeled'] = max(c['relabeled'] for c in checks)
            totals[origin] = charge(changes, max(c['drift'] for c in checks))
        peak = fields[off, *PRIMARY][part]
        residual = discrepancy(peak, products[part], AGREE)
        shift = discrepancy(peak, fields[off, 'line', 'fine'][part])
        total = costs[part] = outward(max(r['subtotal'] for r in totals.values()),
                                      residual, shift, node)
        for origin, row in totals.items():
            tables['changes'].append(dict(**meta, part=part, origin=origin, **row,
                                          residual=residual, shift=shift, node=node, total=total))
    return costs
