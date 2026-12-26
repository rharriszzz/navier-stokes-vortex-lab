"""R389. Direct secants of a tensor cubic on translated copies of one rim.

The two copies can cross different grid lines. Distances use the sum of
absolute coordinate changes in cells. Signs stay in the coefficients.
"""
from fractions import Fraction as F
from itertools import combinations

import numpy as np

from .ring_direction_forward import AGREE
from .ring_grid import partitions, quadrature
from .ring_mixed import H
from .ring_outline_difference import slope
from .ring_outline_geometry import OFFSETS, displacement
from .ring_radius import require, within
from .ring_reconstruct import corrected
from .ring_velocity_weights import indices

MOVED = tuple(combinations(range(1, len(OFFSETS)), 2))


def steps(first, second):
    """Signed components and positive length, in cells."""
    require(first in OFFSETS and second in OFFSETS and first != second, 'distinct positions')
    h = tuple(F(b-a, 1000)/F(H) for a, b in zip(first, second, strict=True))
    length = sum(map(abs, h))
    require(0 < length < 1, 'more than one cell boundary')
    return h, length


def parts(start, h):
    """Yield indices, cell shifts and mean derivatives on each traversed stencil."""
    require(0 < abs(h) < 1 and np.all((0 <= start) & (start < 1)), 'invalid start or step')
    end = start+h
    edge = np.clip(end, 0., 1.)
    fraction = np.where(end == edge, 1., (edge-start)/h)
    require(np.all((fraction >= 0.) & (fraction <= 1.)), 'invalid stencil fraction')
    mask = fraction > 0.
    if mask.any():
        yield mask, 0, fraction[mask, None]*slope(start[mask], edge[mask])
    mask = fraction < 1.
    if mask.any():
        shift = 1 if h > 0 else -1
        yield mask, shift, (1.-fraction[mask, None])*slope(edge[mask]-shift, end[mask]-shift)


def coefficients(uv, measure, shape, h):
    """Integrate the product difference divided by the total step.

    For basis vectors A,B,
    Δ(AB) = ΔA (B1+B0)/2 + (A1+A0) ΔB/2.
    Each term scatters to the actual addresses of its factors. Do not
    average the local vectors before accounting for a cell crossing.
    """
    length = sum(map(abs, h))
    require(0 < length < 1 and uv.shape == measure.shape == (len(uv), 2)
            and len(uv) and len(shape) == 3 and shape[2] == 2, 'invalid secant geometry')
    result = np.zeros(shape)
    cell = np.floor(uv).astype(int)
    local = uv-cell
    end = local+np.array(h, dtype=float)
    idx = np.arange(-1, 3)
    for axis in (0, 1):
        if not h[axis]:
            continue
        other = 1-axis
        transverse = [local[:, other]]
        if h[other]:
            transverse.append(end[:, other])
        multiplier = float(h[axis]/length)/len(transverse)
        for mask, shift, derivative in parts(local[:, axis], float(h[axis])):
            for basis_point in transverse:
                start = basis_point[mask]
                side = np.floor(start).astype(int)
                transverse_basis = corrected(start-side, 1.)
                centers = cell[mask].copy()
                centers[:, axis] += shift
                centers[:, other] += side
                require((centers >= 1).all() and (centers+2 < shape[:2]).all(), 'short secant stencil')
                x, z = (derivative, transverse_basis) if axis == 0 else (transverse_basis, derivative)
                block = np.einsum('ni,nj,nc->nijc', x, z, multiplier*measure[mask])
                i = centers[:, 0, None, None]+idx[:, None]
                j = centers[:, 1, None, None]+idx
                np.add.at(result, (i, j), block)
    return result


def divided(first, second, grid, order=12, phase=None):
    """Use normals and integration parameters common to both endpoint copies."""
    a, b = first.rim, second.rim
    require(a.base is b.base and grid.h == H and grid.ratio == 1., 'changed rim or grid')
    h, _ = steps(a.offset, b.offset)
    parameter, q = quadrature(partitions(first.cuts, second.cuts), order)
    x, tangent = a.path(parameter)
    y, end_tangent = b.path(parameter)
    require(np.array_equal(tangent, end_tangent), 'translated orientation')
    within(y-x-displacement(b.offset)+displacement(a.offset), AGREE, 'translation')
    measure = q[:, None]*a.sign*tangent[:, ::-1]*[-1., 1.]
    uv = grid.index(x)
    if phase is not None:
        shifted = np.asarray(phase)+[3, -2]
        labels = indices(grid, shifted)
        uv = x/H-shifted-[v[0] for v in labels]
    within(grid.index(y)-uv-np.array(h, dtype=float), AGREE, 'cell translation')
    return coefficients(uv, measure, grid.u.shape, h)
