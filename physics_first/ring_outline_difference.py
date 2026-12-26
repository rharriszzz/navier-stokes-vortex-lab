"""Signed change on a single velocity grid, evaluated on common split arcs."""
from fractions import Fraction as F

import numpy as np

from .ring_direction_forward import AGREE
from .ring_grid import partitions, quadrature
from .ring_mixed import H
from .ring_outline_geometry import ZERO, displacement
from .ring_radius import require, within
from .ring_reconstruct import corrected
from .ring_velocity_weights import indices


def step(offset):
    """Return the moving axis and the exact signed step in units of grid pitch."""
    displacement(offset)
    require(offset != ZERO, 'zero has no divided difference')
    axis = int(offset[0] == 0)
    return axis, F(offset[axis], 1000)/F(H)


def slope(left, right):
    """Mean derivative of each corrected cardinal cubic on a cell subinterval.

    For L = a t³ + b t² + c t + d and C = L − L″/24, use the polynomial
    form of [C(right)−C(left)]/(right−left), also valid at coincident ends.
    """
    a = np.array([-1., 3., -3., 1.])/6
    b = np.array([1., -2., 1., 0.])/2
    c = np.array([-2., -3., 6., -1.])/6
    u, v = left[:, None], right[:, None]
    return (u*u+u*v+v*v-.25)*a+(u+v)*b+c


def common_arc(original, moved, order):
    """Same path parameter and oriented normal on both copies."""
    require(original.rim.base is moved.rim.base and original.rim.offset == ZERO,
            'different reference curves')
    theta, w = quadrature(partitions(original.cuts, moved.cuts), order)
    xz, dl = original.rim.path(theta)
    p, tangent = moved.rim.path(theta)
    require(np.array_equal(dl, tangent), 'translation changed tangent')
    within(p-xz-displacement(moved.rim.offset), AGREE, 'curve translation')
    normal = dl[:, ::-1]*[-original.rim.sign, original.rim.sign]
    return xz, p, normal*w[:, None]


def divided(original, moved, grid, order=12, phase=None):
    """Integrate dC/d(cell coordinate) analytically, including a crossed grid line.

    The transverse basis is unchanged. At an edge the translated left and
    right stencils have the same value, so no jump term enters the integral.
    No new velocity evaluations or contours enter this construction.
    """
    axis, step_cells = step(moved.rim.offset)
    t = float(step_cells)
    xz, _, measure = common_arc(original, moved, order)
    uv = grid.index(xz)
    if phase is not None:
        shifted = np.asarray(phase)+[3, -2]
        labels = indices(grid, shifted)
        uv = xz/H-shifted-[v[0] for v in labels]
    cell = np.floor(uv).astype(int)
    local = uv-cell
    cross = corrected(local[:, 1-axis], 1.)
    start = local[:, axis]
    end = start+t
    stop = np.clip(end, 0., 1.)
    fraction = np.where(end == stop, 1., (stop-start)/t)
    require(np.all((fraction >= 0.) & (fraction <= 1.)), 'invalid split fraction')
    result = np.zeros_like(grid.u)

    def scatter(mask, part, left, right, offset):
        centers = cell[mask].copy()
        centers[:, axis] += offset
        require((centers >= 1).all() and (centers+2 < result.shape[:2]).all(),
                'missing divided difference stencil')
        along = slope(left[mask], right[mask])*part[mask, None]
        x, z = (along, cross[mask]) if axis == 0 else (cross[mask], along)
        block = np.einsum('ni,nj,nc->nijc', x, z, measure[mask])
        idx = np.arange(-1, 3)
        i = centers[:, 0, None, None]+idx[:, None]
        j = centers[:, 1, None, None]+idx
        np.add.at(result, (i, j), block)

    scatter(fraction > 0., fraction, start, stop, 0)
    if np.any(fraction < 1.):
        shift = 1 if t > 0 else -1
        scatter(fraction < 1., 1.-fraction, stop-shift, end-shift, shift)
    return result


def direct_change(original, moved, grid, independent=False):
    """Subtract interpolated velocities on common arcs before taking normal products."""
    a, b, dn = common_arc(original, moved, 12)
    velocity = grid.independent if independent else grid.interpolate
    return float(np.sum((velocity(b)-velocity(a))*dn))
