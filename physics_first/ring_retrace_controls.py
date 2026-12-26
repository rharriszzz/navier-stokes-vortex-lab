"""Independent analytic checks for changing both the direction and the offset."""
from math import pi

import numpy as np

from .ring_direction_forward import AGREE
from .ring_grid import CartesianRim, TrigRim
from .ring_loop_controls import samples
from .ring_mixed import H
from .ring_opposite_forward import difference, forward
from .ring_outline_geometry import OFFSETS, displacement, prepare
from .ring_radius import require, within
from .ring_reconstruct import reconstruction
from .ring_retrace import EDGES
from .ring_retrace_forward import projection
from .ring_velocity_weights import contrast, gather, integrated, node_keys, projected


def exact(first, second, field, sign):
    """Net flow is invariant to traversal, circulation changes sign."""
    require(field in ('radial', 'mixed') and sign in (-1, 1), 'control')
    a, b = displacement(first)
    x, z = displacement(second)
    dx, dz = x-a, z-b
    xx, zz = (x+a)*dx, (z+b)*dz
    if field == 'radial':
        return 0., -4*sign*pi*(xx+zz)
    return pi*(2*dx-4*dz+3*(xx+zz)), sign*pi*(4*dx+2*dz+3*xx+6*zz)


def circles():
    rows = []
    center, phase = np.array([-.25, .125]), (.5, .25)
    for field in ('mixed', 'radial'):
        for width in (0., .1875, .46875, .5):
            grid = reconstruction(1.).sample(center, 1.5, (H, *phase),
                                             lambda p: samples(p-center, width, field))
            keys = node_keys(grid, phase)
            u = gather(keys, grid.u)
            for method, kind, n, project in [('angular', TrigRim, 128, integrated),
                                             ('spline', CartesianRim, 1024, projected)]:
                for sign in (1, -1):
                    curve = kind(center, sign, np.ones(n))
                    paths = [prepare(curve, grid, off, sign) for off in OFFSETS]
                    weights = [gather(keys, project(p.rim, grid, p.edges)) for p in paths]
                    direct = [forward(p, grid) for p in paths]
                    for i, j in EDGES:
                        target = exact(OFFSETS[i], OFFSETS[j], field, sign)
                        projected_change = projection(contrast(weights[j], weights[i]), u, sign)
                        common = difference(paths[j], paths[i], grid)
                        reverse = difference(paths[i], paths[j], grid)
                        results = {}
                        for k, expect in zip(('net', 'loop'), target, strict=True):
                            separate = getattr(direct[j], k)-getattr(direct[i], k)
                            checks = [float(projected_change[k]), separate, getattr(common, k),
                                      -getattr(reverse, k)]
                            error = within(np.asarray(checks)-expect, AGREE, 'circle changes')
                            results[k] = expect
                            results[k+'_error'] = error
                        rows.append(dict(field=field, method=method, sign=sign, width_mm=width,
                                         first=i, second=j, **results))
    return rows
