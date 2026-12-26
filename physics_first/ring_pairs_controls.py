"""R385. Nonlinear translated-circle checks with all 81 grid addresses shared."""
from math import pi

import numpy as np

from .ring_direction_forward import AGREE
from .ring_gain_forward import discrepancy
from .ring_grid import CartesianRim, TrigRim
from .ring_mixed import H
from .ring_opposite_forward import controls, difference, forward
from .ring_outline_forward import exact_disk, polynomial
from .ring_outline_geometry import OFFSETS, ZERO, displacement, prepare, translated_grid
from .ring_pairs import PAIRS, assignment, corner
from .ring_radius import require, within
from .ring_reconstruct import reconstruction
from .ring_velocity_sites import response
from .ring_velocity_weights import contrast, gather, integrated, node_keys, projected


def analytic(a, b):
    """Flux difference and circulation sum on unit disks of opposite orientation.

    The common width and disk variance cancel. Do not drop the quadratic terms.
    """
    x, z = displacement(a)
    u, v = displacement(b)
    dx, dz = x-u, z-v
    xx, zz = dx*(x+u), dz*(z+v)
    return pi*(2*dx-4*dz+3*(xx+zz)), pi*(4*dx+2*dz+3*xx+6*zz)


def circles():
    center = np.array([-.25, .125])
    phase = (.5, .25)
    rows = []
    for name, kind, size, project in [('angular', TrigRim, 128, integrated),
                                       ('spline', CartesianRim, 1024, projected)]:
        curves = {s: kind(center, s, np.ones(size)) for s in (1, -1)}
        for width in (0., .1875, .46875, H):
            grid = reconstruction(1.).sample(center, 1.5, (H, *phase),
                                             lambda p: polynomial(p-center, 1, width))
            keys = node_keys(grid, phase)
            velocity = gather(keys, grid.u)
            require(len(velocity) == 81, 'manufactured support')
            field, vectors, checks, changes = {}, {}, {}, {}
            for sign, curve in curves.items():
                base = prepare(curve, grid, ZERO, sign)
                for d in OFFSETS:
                    path = prepare(curve, grid, d, sign)
                    require(path.diagnostics['tangencies'] == (4 if d == ZERO else 2),
                            'circle tangencies')
                    shared = prepare(curve, translated_grid(grid, d), d, sign)
                    value = field[sign, d] = forward(path, grid)
                    flux, loop = exact_disk(1., width, displacement(d))
                    within([value.net-flux, value.loop-sign*loop], AGREE, 'manufactured section')
                    changes[sign, d] = difference(path, base, grid)
                    checks[sign, d] = controls(path, shared, grid, phase, value, field[sign, ZERO])
                    vectors[sign, d] = gather(keys, project(path.rim, grid, path.edges))
            nets = {(a, b): response(contrast(vectors[1, a], vectors[-1, b]), velocity)
                    for a, b in PAIRS}
            for a, b in PAIRS:
                expected, loop = analytic(a, b)
                front, far = field[1, a], field[-1, b]
                direct = front.net-far.net
                circulation = front.loop+far.loop
                common = changes[1, a].net-changes[-1, b].net
                require(corner(nets, a, b) == 0, 'manufactured mixed difference')
                diagnostics = [checks[1, a], checks[-1, b]]
                rows.append(dict(method=name, width_mm=width, **assignment(a, b), nodes=len(velocity),
                    expected=expected, direct=direct, weighted=float(nets[a, b]), common=common,
                    expected_loop_sum=loop, loop_sum=circulation,
                    net_error=discrepancy(direct, expected, AGREE),
                    product_error=discrepancy(nets[a, b], expected, AGREE),
                    loop_error=discrepancy(circulation, loop, AGREE),
                    common_error=discrepancy(common, expected, AGREE),
                    **{k: max(t[k] for t in diagnostics) for k in ('drift', 'relabeled', 'matched_error')}))
    return rows
