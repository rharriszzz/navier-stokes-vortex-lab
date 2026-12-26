"""Independent forward integrations on native and sheared sampling cells.

Push the positions and data into the indicated plane. Locate each
quadrature point in the oblique lattice, then apply the original
interpolator in that cell's native coordinates. Units are mm and s.
"""
from fractions import Fraction as F

import numpy as np

from .ring_direction_forward import AGREE
from .ring_gain_forward import discrepancy, relabel
from .ring_grid import SHIFT, partitions, quadrature
from .ring_mixed import H
from .ring_radius import require, within
from .ring_velocity_weights import indices


def push(v, k):
    """Map any array of (x,z) pairs, including line elements and velocities."""
    x, z = np.moveaxis(v, -1, 0)
    return np.stack((x+float(k)*z, z), axis=-1)


def determinant(a, b):
    return a[..., 0]*b[..., 1]-a[..., 1]*b[..., 0]


def grid_geometry(grid, phase, width, g):
    """Check every cell, actual support and full-square correction footprint."""
    require(0 <= width <= H and grid.h == H and grid.ratio == 1., 'changed support')
    labels = indices(grid, phase)
    native = np.stack(np.meshgrid(*grid.axes, indexing='ij'), axis=-1)
    require(native.shape == grid.u.shape, 'grid layout')
    nodes = push(native, g)
    dx, dz = np.diff(nodes, axis=0), np.diff(nodes, axis=1)
    cell_area = determinant(dx[:, :-1], dz[:-1, :])
    area_error = within(cell_area-H**2, AGREE, 'cell area')
    basis = np.array([[1., float(g)], [0., 1.]])
    require(np.linalg.det(basis) == 1., 'area determinant')
    origin = H*(np.array(phase)+[a[0] for a in labels])
    residual = within(nodes-native @ basis.T, AGREE, 'node map')
    within(nodes[0, 0]-basis @ origin, AGREE, 'integer origin')
    corners = .5*np.array([[-1., -1.], [1., -1.], [1., 1.], [-1., 1.]])
    for w in (width, H):
        vertices = push(native[..., None, :]+w*corners, g)
        offsets = vertices-nodes[..., None, :]
        residual = max(residual, within(offsets-w*corners @ basis.T, AGREE, 'window corners'))
        area = determinant(offsets[..., 1, :]-offsets[..., 0, :],
                           offsets[..., 3, :]-offsets[..., 0, :])
        area_error = max(area_error, within(area-w*w, AGREE, 'window area'))
    return nodes, dict(grid_error=residual, area_error=area_error)


def pull(grid, nodes, points):
    """First locate the cell, then invert its two measured edges by determinants."""
    basis = np.stack((nodes[1, 0]-nodes[0, 0], nodes[0, 1]-nodes[0, 0]), axis=1)
    indices0 = np.linalg.solve(basis, (points-nodes[0, 0]).T).T
    cells = np.floor(indices0).astype(int)
    require((cells >= 1).all() and (cells+2 < grid.u.shape[:2]).all(), 'short native stencil')
    i, j = cells.T
    anchor = nodes[i, j]
    dx, dz = nodes[i+1, j]-anchor, nodes[i, j+1]-anchor
    area = determinant(dx, dz)
    r = points-anchor
    local = np.column_stack((determinant(r, dz)/area, determinant(dx, r)/area))
    require(local.min() >= -1e-10 and local.max() <= 1+1e-10, 'outside native cell')
    positions = np.column_stack((grid.axes[0][i], grid.axes[1][j]))+H*local
    return positions, cells


class ArcIntegral:
    """Keep the native addresses, knots and cell cuts on the mapped outline."""

    def __init__(self, curve, grid, phase, width, cache, independent):
        self.grid, self.phase, self.width = grid, phase, width
        self.curve, self.independent = curve, independent
        cuts = partitions(curve.knots, cache.get(curve, grid.axes))
        t, self.weights = quadrature(cuts, 12)
        self.xz, self.dl = curve.path(t)
        self.cells = np.floor(grid.index(self.xz)).astype(int)
        require(np.all(self.cells.reshape(-1, 12, 2) == self.cells[::12, None, :]),
                'unsplit native arc')
        self.u = self.interpolate(grid, self.xz)
        self.normal = curve.sign*self.dl[:, ::-1]*[-1., 1.]

    def interpolate(self, grid, points):
        return grid.independent(points) if self.independent else grid.interpolate(points)

    def measure(self, k: F, g: F, area: float, expected_net, expected_loop) -> dict:
        grid = self.grid
        nodes, checks = grid_geometry(grid, self.phase, self.width, g)
        points, tangent = push(self.xz, g), push(self.dl, g)
        where, cells = pull(grid, nodes, points)
        require(np.array_equal(cells, self.cells) and
                np.array_equal(np.floor(grid.index(where)), cells), 'lost address')
        checks['pull_error'] = within(where-self.xz, AGREE, 'native coordinates')
        # Directly construct the outward element from the transformed tangent.
        normal = self.curve.sign*tangent[:, ::-1]*[-1., 1.]
        matrix = np.array([[1., float(g)], [0., 1.]])
        cofactor = np.linalg.det(matrix)*np.linalg.inv(matrix).T
        checks['normal_error'] = within(normal-self.normal @ cofactor.T, AGREE, 'cofactor')
        radius = points-push(self.curve.center, g)
        area_density = np.sum(radius*normal, axis=1)
        require(area_density.min() > 0, 'inward normal')
        transformed_area = .5*float(self.weights @ area_density)
        checks['rim_area_error'] = discrepancy(transformed_area, area, AGREE)

        def integrate(data):
            velocity = self.interpolate(data, where)
            flux = np.sum(velocity*normal, axis=1)
            loop = np.sum(velocity*tangent, axis=1)
            return velocity, flux, float(self.weights @ flux), float(self.weights @ loop)

        moved = type(grid)(grid.axes, push(grid.u, k), grid.h)
        v, flux, net, loop = integrate(moved)
        checks['velocity_error'] = within(v-push(self.u, k), AGREE, 'data interpolation')
        native_flux = np.sum(self.u*self.normal, axis=1)
        change = float(k-g)*self.u[:, 1]*self.normal[:, 0]
        checks['element_error'] = within(flux-native_flux-change, AGREE, 'local flux')
        # If the skew is just a coordinate choice, the physical dot product
        # uses A^{-T} A^{-1}. The Euclidean dot product above need not agree.
        metric = np.linalg.inv(matrix @ matrix.T)
        corrected = np.sum((v @ metric)*tangent, axis=1)
        native = np.sum(push(self.u, k-g)*self.dl, axis=1)
        checks['metric_loop'] = float(self.weights @ corrected)
        checks['metric_error'] = within(corrected-native, AGREE, 'physical line element')
        drift = type(grid)(grid.axes, push(grid.u+SHIFT, k), grid.h)
        for key, test in [('relabeled', relabel(moved, self.phase)), ('drift', drift)]:
            _, _, a, b = integrate(test)
            checks[key] = max(discrepancy(net, a, AGREE), discrepancy(loop, b, AGREE))
        return dict(net=net, loop=loop, area=transformed_area,
                    predicted_net=float(expected_net), predicted_loop=float(expected_loop),
                    net_error=discrepancy(net, expected_net, AGREE),
                    loop_error=discrepancy(loop, expected_loop, AGREE), **checks)
