"""Integrate the linear velocity measurement. Weights have units of mm."""
from collections import defaultdict
from fractions import Fraction
from math import fsum

import numpy as np
from scipy.special import roots_legendre

from .ring_grid import partitions, quadrature
from .ring_mixed import H
from .ring_radius import require
from .ring_reconstruct import corrected


def indices(grid, phase) -> tuple:
    """Give each physical node an integer address on the same laboratory grid."""
    result = []
    require(grid.h == H and grid.ratio == 1., 'wrong pitch or inverse')
    for axis, t in zip(grid.axes, phase, strict=True):
        start = round(axis[0]/H-t)
        labels = np.arange(start, start+len(axis))
        require(np.array_equal((labels+t)*H, axis), 'off the shared grid')
        result.append(labels)
    return tuple(result)


def node_keys(grid, phase) -> list:
    i, j = indices(grid, phase)
    return [(int(a), int(b)) for a in i for b in j]


def gather(keys: list, rows: np.ndarray) -> dict:
    require(len(keys) == len(set(keys)) and rows.size == 2*len(keys), 'node count')
    return dict(zip(keys, rows.reshape(-1, 2), strict=True))


def contrast(facing: dict, far: dict) -> dict:
    """Do the subtraction at each node, even when both stencils touch it."""
    zero = (0., 0.)
    return {k: tuple(Fraction(float(a))-Fraction(float(b))
                     for a, b in zip(facing.get(k, zero), far.get(k, zero), strict=True))
            for k in sorted(facing.keys() | far.keys())}


def integrated(rim, grid, edges, order: int = 12, relabeled=None) -> np.ndarray:
    """Scatter the oriented line element to the sixteen full-square coefficients."""
    require(grid.h == H and grid.ratio == 1., 'wrong reconstruction')
    cuts = partitions(rim.knots, edges)
    theta, q = quadrature(cuts, order)
    xz, tangent = rim.path(theta)
    uv = grid.index(xz)
    if relabeled is not None:
        phase = np.asarray(relabeled) + [3, -2]
        labels = indices(grid, phase)
        uv = xz/H-phase-[v[0] for v in labels]
    cell = np.floor(uv).astype(int)
    require(np.all(cell >= 1) and np.all(cell+2 < grid.u.shape[:2]), 'short stencil')
    require(np.all(cell.reshape(-1, order, 2) == cell[::order, None, :]), 'unsplit arc')
    x, z = (corrected(t, 1.) for t in (uv-cell).T)
    elements = q[:, None]*rim.sign*tangent[:, ::-1]*[-1., 1.]
    terms = np.einsum('na,nb,nc->nabc', x, z, elements)
    # A node occurs many times. Sum signed terms before making any norm.
    contributions = defaultdict(list)
    offsets = np.arange(-1, 3)
    for (i, j), block in zip(cell, terms, strict=True):
        for a, u in enumerate(i+offsets):
            for b, v in enumerate(j+offsets):
                contributions[u, v].append(block[a, b])
    result = np.zeros_like(grid.u, dtype=float)
    for key, vectors in contributions.items():
        result[key] = [fsum(column) for column in zip(*vectors, strict=True)]
    return result


def projected(rim, grid, edges) -> np.ndarray:
    """Independent spline integration via polynomial moments on each split arc.

    A spline coordinate is cubic. A tensor cubic pulled back to an arc
    has degree at most 18, and a differentiated coordinate adds two.
    The 12-node rule integrates through degree 23 in exact arithmetic.
    """
    cuts = partitions(rim.knots, edges)
    t, w = roots_legendre(12)
    mid = (cuts[1:]+cuts[:-1])/2
    half = np.diff(cuts)/2
    p, dl = rim.path((mid[:, None]+half[:, None]*t).ravel())
    centers = rim.path(mid)[0]
    # Invert cell averages of 1, x, x², x³ by exact antiderivative formulas.
    r = np.arange(-1., 3.)
    matrix = np.column_stack((np.ones(4), r, r*r+1/12, r**3+r/4))
    inverse = np.linalg.inv(matrix)
    cells, powers = [], []
    for axis, y, y0 in zip(grid.axes, p.T, centers.T, strict=True):
        cell = np.searchsorted(axis, y0, side='right')-1
        require(np.all((cell >= 1) & (cell+2 < len(axis))), 'short moment stencil')
        local = (y.reshape(len(mid), -1)-axis[cell, None])/(axis[cell+1]-axis[cell])[:, None]
        require(local.min() >= -1.e-10 and local.max() <= 1+1.e-10, 'unsplit spline arc')
        cells.append(cell)
        powers.append(np.polynomial.polynomial.polyvander(local, 3))
    # Project the flux onto monomials first, then map moments to grid nodes.
    i, j = cells
    result = np.zeros_like(grid.u, dtype=float)
    for c, differential in enumerate((-dl[:, 1], dl[:, 0])):
        measure = rim.sign*differential.reshape(len(mid), -1)*half[:, None]*w
        moments = np.einsum('aki,akj,ak->aij', *powers, measure)
        block = inverse.T @ moments @ inverse
        for a in range(4):
            for b in range(4):
                np.add.at(result[..., c], (i+a-1, j+b-1), block[:, a, b])
    return result
