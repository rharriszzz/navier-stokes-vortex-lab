"""Two manufactured loop changes including a stationary, non-flat example."""
from math import pi

import numpy as np

from .ring_average import square_rule
from .ring_direction_forward import AGREE
from .ring_grid import SHIFT, CartesianRim, TrigRim
from .ring_loop import projection
from .ring_loop_forward import frame, integrate
from .ring_mixed import H
from .ring_opposite_forward import difference
from .ring_outline_difference import divided, step
from .ring_outline_forward import exact_disk, polynomial
from .ring_outline_geometry import OFFSETS, ZERO, displacement, labels, prepare, translated_grid
from .ring_radius import require, within
from .ring_reconstruct import reconstruction
from .ring_velocity_weights import gather, integrated, node_keys, projected


def samples(points, width, field):
    """Square averages. Hold the field fixed as the traversal reverses."""
    if field == 'mixed':
        return polynomial(points, 1, width)
    require(field == 'radial', 'unknown manufactured field')
    x, z = points.T
    speed = 5-x*x-z*z-width**2/3
    return SHIFT+np.column_stack((z*speed, -x*speed))


def analytic(width, off, field):
    """Exact clockwise loop and change on a unit disk after full-square correction."""
    d = displacement(off)
    x, z = d
    if field == 'mixed':
        return exact_disk(1., width, d)[1], pi*(4*x+2*z+3*x*x+6*z*z)
    require(field == 'radial', 'unknown manufactured field')
    change = -4*pi*(x*x+z*z)
    return pi*(8-2*(width**2-H**2)/3)+change, change


def circles():
    center, phase = np.array([-.25, .125]), (.5, .25)
    rows = []
    for field in ('radial', 'mixed'):
        for width in (0., .1875, .46875, H):
            grid = reconstruction(1.).sample(center, 1.5, (H, *phase),
                                             lambda p: samples(p-center, width, field))
            keys = node_keys(grid, phase)
            velocity = gather(keys, grid.u)
            p = np.stack(np.meshgrid(*grid.axes, indexing='ij'), axis=-1).reshape(-1, 2)
            direct = square_rule(p, width, 3, lambda q: samples(q-center, 0., field))
            mean_error = within(direct-grid.u.reshape(-1, 2), AGREE, 'mean over square')
            for method, kind, n, project in [('angular', TrigRim, 128, integrated),
                                             ('spline', CartesianRim, 1024, projected)]:
                for sign in (1, -1):
                    curve = kind(center, sign, np.ones(n))
                    base = prepare(curve, grid, ZERO, sign)
                    fixed = integrate(base, grid)
                    for off in OFFSETS:
                        split = prepare(curve, grid, off, sign)
                        shared = prepare(curve, translated_grid(grid, off), off, sign)
                        require(split.diagnostics['tangencies'] == (4 if off == ZERO else 2),
                                'circle contact count')
                        target, change = analytic(width, off, field)
                        direct = integrate(split, grid)
                        _, matched, checks = frame(split, shared, grid, phase, direct, fixed)
                        weights = gather(keys, project(split.rim, grid, split.edges))
                        value = float(sum(projection(weights, velocity, sign)))
                        common = difference(split, base, grid).loop
                        signed = 0.
                        if off != ZERO:
                            q = gather(keys, divided(base, split, grid))
                            signed = float(step(off)[1]*sum(projection(q, velocity, sign)))
                        error = within([direct['loop']-sign*target, value-sign*target],
                                       AGREE, 'manufactured circulation')
                        delta_error = within([common-sign*change, signed-sign*change,
                            direct['loop']-fixed['loop']-sign*change], AGREE, 'manufactured change')
                        rows.append(dict(field=field, width_mm=width, method=method, sign=sign,
                            **labels(off), tangencies=split.diagnostics['tangencies'],
                            mean_error=mean_error, expected=sign*target, direct=direct['loop'],
                            product=value, error=error, change=sign*change, common=common,
                            divided=signed, delta_error=delta_error, matched_error=matched,
                            **{k: max(c[k] for c in checks.values()) for k in ('drift', 'relabeled')}))
    return rows
