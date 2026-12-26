"""R389. Known circulation and net changes on both traversals of a unit disk."""
from fractions import Fraction as F
from math import pi

import numpy as np

from .ring_direction_forward import AGREE
from .ring_grid import CartesianRim, TrigRim
from .ring_loop_controls import samples
from .ring_mixed import H, upper
from .ring_outline_geometry import OFFSETS, prepare
from .ring_radius import require, within
from .ring_reconstruct import reconstruction
from .ring_retrace_controls import exact
from .ring_retrace_forward import projection
from .ring_secant import MOVED, divided, steps
from .ring_velocity_margins import distance
from .ring_velocity_weights import gather, integrated, node_keys, projected


def circles():
    center = np.array([-.25, .125])
    phase = (.5, .25)
    require(abs(exact(OFFSETS[1], OFFSETS[4], 'mixed', 1)[1]-.006003*pi) < 1e-15,
            'mixed opposite traversal')
    for field in ('mixed', 'radial'):
        for width in (0., .1875, .46875, .5):
            grid = reconstruction(1.).sample(center, 1.5, (H, *phase),
                                             lambda p: samples(p-center, width, field))
            keys = node_keys(grid, phase)
            u = gather(keys, grid.u)
            for method, curve, n, project in [('angular', TrigRim, 128, integrated),
                                              ('spline', CartesianRim, 1024, projected)]:
                for sign in (1, -1):
                    rim = curve(center, sign, np.ones(n))
                    paths = {i: prepare(rim, grid, off, sign) for i, off in enumerate(OFFSETS) if i}
                    weights = {i: project(p.rim, grid, p.edges) for i, p in paths.items()}
                    for i, j in MOVED:
                        a, b = OFFSETS[i], OFFSETS[j]
                        _, t = steps(a, b)
                        w = divided(paths[i], paths[j], grid)
                        rev = divided(paths[j], paths[i], grid)
                        reverse = distance(w, -rev)
                        separate = distance(w, (weights[j]-weights[i])/float(t))
                        within([reverse, separate], AGREE, 'control secant')
                        values = projection(gather(keys, w), u, sign)
                        results = {}
                        for k, goal in zip(('net', 'loop'), exact(a, b, field, sign), strict=True):
                            actual = t*values[k]
                            err = upper(abs(actual-F(goal)))
                            within(err, AGREE, 'circle secant product')
                            results.update({k: goal, k+'_value': actual, k+'_error': err})
                        yield dict(field=field, method=method, sign=sign, width_mm=width, first=i,
                                   second=j, reverse=reverse, separate=separate, **results)
