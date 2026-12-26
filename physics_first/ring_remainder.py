"""R393. Exact Taylor remainder of a corrected tensor cubic across a cell edge.

For signed displacement t in cell coordinates, integrate 2(1-s) u'' on
each cell at y+s t. Add the change of first derivative at the crossing
times 2(1-s)/t. The two outputs must be multiplied by t²/2 for flux.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache

import numpy as np

from .ring_grid import partitions
from .ring_mixed import H
from .ring_outline_difference import common_arc, divided, slope, step
from .ring_outline_geometry import ZERO
from .ring_radius import require
from .ring_reconstruct import corrected, monomial_inverse
from .ring_tangent import integrated as derivative
from .ring_velocity_margins import distance
from .ring_velocity_weights import indices

PARTS = ('smooth', 'jump')
JUMP = F(-5, 24)


@dataclass
class Arc:
    axis: int
    t: float
    cell: np.ndarray
    y: np.ndarray
    cross: np.ndarray
    fraction: np.ndarray
    measure: np.ndarray

    @property
    def direction(self):
        return 1 if self.t > 0 else -1

    @property
    def crosses(self):
        return self.fraction < 1.

    def segments(self):
        """Mask, initial cell offset and limits of the normalized path."""
        f = self.fraction
        yield np.ones_like(f, dtype=bool), 0, np.zeros_like(f), f
        if self.crosses.any():
            yield self.crosses, self.direction, f[self.crosses], np.ones(np.count_nonzero(self.crosses))


def fraction(y, t):
    require(np.all((y >= 0.) & (y <= 1.)) and 0. < abs(t) < 1., 'invalid cell step')
    edge = 1. if t > 0 else 0.
    return np.minimum(1., (edge-y)/t)


def arc(base, moved, grid, order=12, phase=None):
    require(base.rim.offset == ZERO and grid.h == H and grid.ratio == 1., 'fixed reconstruction')
    axis, t = step(moved.rim.offset)
    p, _, measure = common_arc(base, moved, order)
    uv = grid.index(p)
    if phase is not None:
        shifted = np.asarray(phase)+[3, -2]
        uv = p/H-shifted-[a[0] for a in indices(grid, shifted)]
    cell = np.floor(uv).astype(int)
    local = uv-cell
    y = local[:, axis]
    return Arc(axis, float(t), cell, y, local[:, 1-axis], fraction(y, float(t)), measure)


def smooth(y, t, a, b):
    """Analytic integral with derivative coefficients of the four cardinal cubics."""
    first = np.array([-1., 3., -3., 1.])
    second = np.array([1., -2., 1., 0.])
    m0 = (b-a)*(2.-a-b)
    m1 = (b-a)*(b+a-2./3*(b*b+b*a+a*a))
    return m0[:, None]*second+(m0*y+m1*t)[:, None]*first


def stencil(center, offset, axis, shape):
    """Local 4 by 4 indices. The increment acts on the moving axis only."""
    ij = center.copy()
    ij[:, axis] += offset
    require((ij >= 1).all() and (ij+2 < shape[:2]).all(), 'missing remainder stencil')
    z = np.arange(-1, 3)
    return ij[:, 0, None, None]+z[:, None], ij[:, 1, None, None]+z


def integrated(path, shape):
    """Scatter both smooth terms and both one-sided limits at physical node addresses."""
    result = np.zeros((2, *shape))
    cross = corrected(path.cross, 1.)
    for mask, offset, a, b in path.segments():
        ij = stencil(path.cell[mask], offset, path.axis, shape)
        y = path.y[mask]-offset
        regular = smooth(y, path.t, a, b)
        edge = float(path.direction > 0)-offset
        e = np.full(len(y), edge)
        multiplier = (1 if offset else -1)*2*(1-path.fraction[mask])/path.t
        change = multiplier[:, None]*slope(e, e)
        for r, moving in zip(result, (regular, change), strict=True):
            x, z = (moving, cross[mask]) if not path.axis else (cross[mask], moving)
            block = np.einsum('ni,nj,nc->nijc', x, z, path.measure[mask])
            np.add.at(r, ij, block)
    return result


@cache
def inverse():
    r = np.arange(-1., 3.)[:, None]
    degree = np.arange(1, 5)
    return np.linalg.inv(((r+.5)**degree-(r-.5)**degree)/degree)


def power(t):
    return np.polynomial.polynomial.polyvander(t, 3)


def moment(y, t, left, right):
    """Two Gauss points integrate quadratic (1-s)P''(y+s t) exactly."""
    middle = (right+left)*.5
    radius = (right-left)*.5
    points = middle[:, None]+radius[:, None]*[-1/np.sqrt(3), 1/np.sqrt(3)]
    w = (1.-points)*(right-left)[:, None]
    values = y[:, None]+points*t
    return np.column_stack((np.zeros((len(y), 2)), 2*w.sum(axis=1), 6*(w*values).sum(axis=1)))


def seam(path, shape):
    """Five columns straddle one common knot. Factor out the fourth difference."""
    mask = path.crosses
    center = path.cell[mask].copy()
    center[:, path.axis] += int(path.t > 0)
    left = center[:, path.axis]-2
    other = center[:, 1-path.axis]-1
    require(np.all((left >= 0) & (left+4 < shape[path.axis])) and
            np.all((other >= 0) & (other+3 < shape[1-path.axis])), 'short jump stencil')
    i = left[:, None, None]+np.arange(5)[:, None]
    j = other[:, None, None]+np.arange(4)
    coefficient = 2*(1-path.fraction[mask])*float(JUMP)/abs(path.t)
    return (i, j) if not path.axis else (j, i), coefficient


def projected(path, shape):
    """Spline projection in monomials, with a five-node jump projection."""
    inv = inverse()
    result = np.zeros((2, *shape))
    other = power(path.cross) @ inv
    for mask, offset, left, right in path.segments():
        ij = stencil(path.cell[mask], offset, path.axis, shape)
        u = moment(path.y[mask]-offset, path.t, left, right) @ inv
        a, b = (u, other[mask]) if not path.axis else (other[mask], u)
        block = a[:, :, None, None]*b[:, None, :, None]*path.measure[mask, None, None, :]
        np.add.at(result[0], ij, block)
    if path.crosses.any():
        ij, coeff = seam(path, shape)
        jump = coeff[:, None]*[1., -4., 6., -4., 1.]
        terms = np.einsum('ni,nj,nc->nijc', jump, other[path.crosses], path.measure[path.crosses])
        np.add.at(result[1], ij, terms)
    return result


def forward(path, u):
    """First form the velocity polynomial in each cell and its fourth differences."""
    inv = monomial_inverse(1.)
    other = power(path.cross)
    values = np.zeros((2, len(other), 2))
    for mask, offset, left, right in path.segments():
        ij = stencil(path.cell[mask], offset, path.axis, u.shape)
        block = u[ij]
        if path.axis:
            block = block.transpose(0, 2, 1, 3)
        cross = np.einsum('nb,ba,niac->nic', other[mask], inv, block)
        p = np.einsum('ai,nic->nac', inv, cross)
        m = moment(path.y[mask]-offset, path.t, left, right)
        values[0, mask] += np.einsum('ni,nic->nc', m, p)
    if path.crosses.any():
        ij, coeff = seam(path, u.shape)
        delta = np.diff(u[ij], n=4, axis=1)[:, 0]
        effect = np.einsum('na,ab,nbc->nc', other[path.crosses], inv, delta)
        values[1, path.crosses] = coeff[:, None]*effect
    return np.einsum('pni,ni->pi', values, path.measure)


def divided_error(base, moved, grid, order, phase, kernels):
    """Compare with first divided differences and the analytic slope on identical cuts."""
    axis, t = step(moved.rim.offset)
    cuts = partitions(base.cuts, moved.cuts)
    common = type(base)(base.rim, cuts, base.diagnostics)
    start = derivative(common, grid, order, phase)[axis]
    mean = divided(base, moved, grid, order, phase)
    return distance(2*(mean-start)/float(t), kernels[0]+kernels[1])
