"""R392. Translation derivative of net flow on the original closed outline.

Differentiate in grid coordinates. Divide the resulting flux derivative
by H at the end to obtain mm/s. All normals point out of the section.
"""
from math import pi

import numpy as np
from scipy.special import roots_legendre

from .ring_direction_forward import AGREE
from .ring_grid import SHIFT, CartesianRim, TrigRim, quadrature
from .ring_mixed import H
from .ring_outline_difference import slope
from .ring_outline_forward import polynomial
from .ring_outline_geometry import ZERO, prepare
from .ring_radius import require, within
from .ring_reconstruct import corrected, monomial_inverse, reconstruction
from .ring_velocity_controls import moments, product
from .ring_velocity_margins import distance
from .ring_velocity_weights import indices


def check(split, grid):
    require(grid.h == H and grid.ratio == 1. and split.rim.offset == ZERO, 'reference only')
    require(grid.u.shape == (*map(len, grid.axes), 2) and np.isfinite(grid.u).all(),
            'invalid velocity field')


def embedded(t):
    """A continuous cardinal stencil at a common knot, indexed from the left cell."""
    require(t in (0, 1), 'endpoint')
    a = np.array([float(t)])
    return np.pad(corrected(a, 1.)[0], (1-t, t)), np.pad(slope(a, a)[0], (1-t, t))


def integrated(split, grid, order=12, phase=None, bisect=False):
    """Two derivatives of velocity dotted into the normal, for each node.

    Q[a,i] = integral of (partial_a phi) n_i for one scalar node basis
    phi, with the node indices between a and i. Q is symmetric in a,i
    after summing the entire closed curve. No symmetry is imposed.
    """
    check(split, grid)
    cuts = split.cuts
    if bisect:
        cuts = np.sort(np.r_[cuts, .5*(cuts[1:]+cuts[:-1])])
    t, w = quadrature(cuts, order)
    p, dl = split.rim.path(t)
    normal = dl[:, ::-1]*[-split.rim.sign, split.rim.sign]*w[:, None]
    uv = grid.index(p)
    if phase is not None:
        moved = np.asarray(phase)+[3, -2]
        uv = p/H-moved-[a[0] for a in indices(grid, moved)]
    cell = np.floor(uv).astype(int)
    require((cell >= 1).all() and (cell+2 < grid.u.shape[:2]).all(), 'derivative stencil')
    require(np.all(cell.reshape(-1, order, 2) == cell[::order, None]), 'unsplit derivative arc')
    x, z = (uv-cell).T
    a, b = corrected(x, 1.), corrected(z, 1.)
    dx, dz = slope(x, x), slope(z, z)
    result = np.zeros((2, *grid.u.shape))
    offset = np.arange(-1, 3)
    i = cell[:, 0, None, None]+offset[:, None]
    j = cell[:, 1, None, None]+offset
    for axis, (u, v) in enumerate(((dx, b), (a, dz))):
        block = np.einsum('na,nb,nc->nabc', u, v, normal)
        np.add.at(result[axis], (i, j), block)
    return result


def projected(split, grid):
    """Project the plane divergence against n on the Cartesian spline.

    Use the exact antiderivatives of monomials on each unit window.
    This construction differentiates in the velocity component's own
    direction and uses the normal component of the displacement.
    """
    check(split, grid)
    require(isinstance(split.rim.base, CartesianRim), 'Cartesian projection')
    cuts = split.cuts
    middle, half = .5*(cuts[1:]+cuts[:-1]), .5*np.diff(cuts)
    t, w = roots_legendre(12)
    p, dl = split.rim.path((middle[:, None]+half[:, None]*t).ravel())
    centers = split.rim.path(middle)[0]
    cells, base, derivative = [], [], []
    for axis, y, mid in zip(grid.axes, p.T, centers.T, strict=True):
        c = np.searchsorted(axis, mid, side='right')-1
        require((c >= 1).all() and (c+2 < len(axis)).all(), 'spline stencil')
        local = (y.reshape(len(c), -1)-axis[c, None])/(axis[c+1]-axis[c])[:, None]
        require(local.min() >= -1e-10 and local.max() <= 1+1e-10, 'unsplit spline')
        cells.append(c)
        powers = np.polynomial.polynomial.polyvander(local, 3)
        base.append(powers)
        derivative.append(np.concatenate((np.zeros_like(powers[..., :1]),
                                          powers[..., :3]*[1., 2., 3.]), axis=2))
    r = np.arange(-1., 3.)[:, None]
    degree = np.arange(1, 5)
    inverse = np.linalg.inv(((r+.5)**degree-(r-.5)**degree)/degree)
    i, j = cells
    result = np.zeros((2, *grid.u.shape))
    for axis, normal in enumerate((-dl[:, 1], dl[:, 0])):
        weight = split.rim.sign*normal.reshape(len(i), -1)*half[:, None]*w
        for c, factors in enumerate(((derivative[0], base[1]), (base[0], derivative[1]))):
            moment = np.einsum('ati,atj,at->aij', *factors, weight)
            block = inverse.T @ moment @ inverse
            for u in range(4):
                for v in range(4):
                    np.add.at(result[axis, ..., c], (i+u-1, j+v-1), block[:, u, v])
    return result


def evaluate(grid, points):
    """Return the reconstructed velocity and its gradient in grid coordinates.

    Recover both cell polynomials before differentiating. This route
    builds its moment matrix by two-point Gaussian averaging, and never
    constructs an integrated weight.
    """
    require(grid.h == H and grid.ratio == 1., 'fixed inverse')
    i, j = [np.searchsorted(a, p, side='right')-1
            for a, p in zip(grid.axes, points.T, strict=True)]
    require((i >= 1).all() and (i+2 < len(grid.axes[0])).all() and
            (j >= 1).all() and (j+2 < len(grid.axes[1])).all(), 'forward stencil')
    cells, lookup = np.unique(np.stack((i, j), axis=1), axis=0, return_inverse=True)
    offsets = np.arange(-1, 3)
    block = grid.u[cells[:, 0, None, None]+offsets[:, None], cells[:, 1, None, None]+offsets]
    inv = monomial_inverse(1.)
    poly = np.einsum('ua,vb,nabc->nuvc', inv, inv, block)[lookup.reshape(-1)]
    x, z = [(p-a[k])/(a[k+1]-a[k]) for p, a, k in zip(points.T, grid.axes, (i, j), strict=True)]
    def apply(coeff):
        px = np.polynomial.polynomial.polyvander(x, coeff.shape[1]-1)
        pz = np.polynomial.polynomial.polyvander(z, coeff.shape[2]-1)
        return np.einsum('ni,nj,nijc->nc', px, pz, coeff)
    grad = np.stack([apply(np.polynomial.polynomial.polyder(poly, axis=d)) for d in (1, 2)], 1)
    return apply(poly), grad


def forward(split, grid, order=12):
    """Each row is a displacement direction, each column a velocity component."""
    check(split, grid)
    t, w = quadrature(split.cuts, order)
    p, dl = split.rim.path(t)
    normal = split.rim.sign*np.column_stack((-dl[:, 1], dl[:, 0]))
    u, grad = evaluate(grid, p)
    value_error = within(u-grid.interpolate(p), AGREE, 'forward velocity')
    along = np.einsum('n,nai,ni->ai', w, grad, normal)
    across = np.einsum('n,nii,na->ai', w, grad, normal)
    return along, across, value_error


def controls():
    """Disk with four tangencies. Divergence has gradient (2,−4) at the center."""
    center = np.array([-.25, .125])
    phase = (.5, .25)
    left, dl = embedded(1)
    right, dr = embedded(0)
    require(np.array_equal(left, right) and np.any(dl != dr), 'cardinal edge behavior')
    for width in (0., .1875, .46875, H):
        for scale in (1, -1):
            grid = reconstruction(1.).sample(center, 1.5, (H, *phase),
                       lambda p: scale*polynomial(p-center, 1, width))
            shifted = type(grid)(grid.axes, grid.u+SHIFT, H)
            for sign in (1, -1):
                for name, cls, size in [('angular', TrigRim, 128), ('spline', CartesianRim, 1024)]:
                    split = prepare(cls(center, sign, np.ones(size)), grid, ZERO, sign)
                    require(split.diagnostics['tangencies'] == 4, 'disk contacts')
                    native = integrated(split, grid)
                    other = projected(split, grid) if name == 'spline' else integrated(split, grid, phase=phase)
                    primary, divergence, error = forward(split, grid)
                    drift = within(forward(split, shifted)[0]-primary, AGREE, 'disk drift')
                    for a, target in enumerate((2*pi*scale, -4*pi*scale)):
                        w, v = native[a], other[a]
                        gap = within(distance(w, v), AGREE, 'disk weights')
                        values = np.array([product(w, grid.u), product(v, grid.u),
                                           sum(primary[a]), sum(divergence[a])])/H
                        defect = within(values-target, AGREE, 'analytic disk derivative')
                        yield dict(width_mm=width, scale=scale, sign=sign, path=name, axis='xz'[a],
                            expected=target, actual=values[0], independent=values[1], forward=values[2],
                            divergence=values[3], error=defect, velocity_error=error, weight_error=gap,
                            drift_error=drift, contacts=split.diagnostics['tangencies'],
                            **moments(grid, w, center, 0.))
