"""Oppositely oriented circles sharing all the same velocity addresses."""
from math import pi

import numpy as np

from .ring_direction_forward import AGREE
from .ring_gain_forward import discrepancy
from .ring_grid import CartesianRim, TrigRim
from .ring_mixed import H
from .ring_opposite import assignment, opposite
from .ring_opposite_forward import controls, difference, forward
from .ring_outline_forward import exact_disk, polynomial
from .ring_outline_geometry import OFFSETS, ZERO, displacement, prepare, translated_grid
from .ring_radius import require, within
from .ring_reconstruct import reconstruction
from .ring_velocity_sites import response
from .ring_velocity_weights import contrast, gather, integrated, node_keys, projected


def circles() -> list:
    """Keep one polynomial for both signs. Reversing traversal flips circulation.

    On the unit disk the two fluxes differ by π(4x−8z) at ±(x,z).
    The circulation *sum* is π(8x+4z). All even and width terms drop out.
    """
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
            values = gather(keys, grid.u)
            paths, readings, vectors, checks = {}, {}, {}, {}
            for s, curve in curves.items():
                for off in OFFSETS:
                    path = paths[s, off] = prepare(curve, grid, off, s)
                    require(path.diagnostics['tangencies'] == (4 if off == ZERO else 2),
                            'missing manufactured contact')
                    shared = prepare(curve, translated_grid(grid, off), off, s)
                    value = readings[s, off] = forward(path, grid)
                    flux, loop = exact_disk(1., width, displacement(off))
                    within([value.net-flux, value.loop-s*loop], AGREE, 'circle integrals')
                    checks[s, off] = controls(path, shared, grid, phase, value, readings[s, ZERO])
                    vectors[s, off] = gather(keys, project(path.rim, grid, path.edges))

            for off in OFFSETS:
                x, z = displacement(off)
                back = opposite(off)
                front, far = readings[1, off], readings[-1, back]
                expected = pi*(4*x-8*z)
                loop_sum = pi*(8*x+4*z)
                weights = contrast(vectors[1, off], vectors[-1, back])
                signed = response(weights, values)
                common = response(contrast(vectors[1, off], vectors[-1, off]), values)
                span = difference(paths[-1, off], paths[-1, back], grid)
                pair = [checks[1, off], checks[-1, back]]
                rows.append(dict(method=name, width_mm=width, **assignment(off), nodes=len(values),
                    expected=expected, measured=front.net-far.net, weighted=float(signed),
                    expected_loop_sum=loop_sum, measured_loop_sum=front.loop+far.loop,
                    net_error=discrepancy(front.net-far.net, expected, AGREE),
                    product_error=discrepancy(signed, expected, AGREE),
                    loop_error=discrepancy(front.loop+far.loop, loop_sum, AGREE),
                    span_error=discrepancy(span.net, expected, AGREE),
                    common_error=discrepancy(common, 0, AGREE),
                    **{k: max(p[k] for p in pair) for k in ('drift', 'relabeled', 'matched_error')}))
    return rows
