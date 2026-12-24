"""Reconstruct tensor cubics from the means over the same sixteen square windows."""
from functools import lru_cache
from itertools import product

import numpy as np

from .ring_average import WINDOWS, square_rule
from .ring_cubic import CubicGrid, weights
from .ring_grid import Grid, PLACEMENTS, SHIFT, Trace, TrigRim, quadrature
from .ring_mixed import FLOOR, H
from .ring_radius import require, within


def coefficient(ratio):
    require(0. <= ratio <= 1., 'window ratio')
    return ratio**2/24


def norms(ratio):
    c = coefficient(ratio)
    return 5/4+4*c, 7/4+4*c


def corrected(t, ratio):
    """For mean of cubic P at four integer centers, invert 1+cD² exactly."""
    second = np.column_stack((1-t, 3*t-2, 1-3*t, t))
    return weights(t)-coefficient(ratio)*second


@lru_cache(8)
def monomial_inverse(ratio):
    """Construct the independent moment matrix by two-point Gaussian integration."""
    coefficient(ratio)
    j = np.arange(-1, 3)[:, None]
    p = j+np.array([-1., 1.])*ratio/np.sqrt(12.)
    matrix = np.polynomial.polynomial.polyvander(p, 3).mean(axis=1)
    result = np.linalg.solve(matrix, np.eye(4))
    result.flags.writeable = False
    return result


class MeanGrid(CubicGrid):
    """Subclasses pin the ratio so the same rule is used in translated drift checks."""
    ratio = None

    def field_bounds(self):
        speed, derivative = Grid.field_bounds(self)
        a, b = norms(self.ratio)
        return a*a*speed, a*b*derivative

    def interpolate(self, xz):
        uv = self.index(xz)
        ij = np.floor(uv).astype(int)
        require((ij >= 1).all() and (ij+2 < self.u.shape[:2]).all(), 'incomplete mean patch')
        x, z = (uv-ij).T
        i, j = ij.T
        k = np.arange(-1, 3)
        nodes = self.u[i[:, None, None]+k[:, None], j[:, None, None]+k]
        return np.einsum('ni,nj,nijc->nc', corrected(x, self.ratio), corrected(z, self.ratio),
                         nodes)

    def independent(self, xz):
        a, b = self.axes
        i = np.searchsorted(a, xz[:, 0], side='right')-1
        j = np.searchsorted(b, xz[:, 1], side='right')-1
        require(np.all((i >= 1) & (i+2 < len(a)) & (j >= 1) & (j+2 < len(b))),
                'missing moment nodes')
        x = (xz[:, 0]-a[i])/(a[i+1]-a[i])
        z = (xz[:, 1]-b[j])/(b[j+1]-b[j])
        # Fit a bivariate polynomial separately on each occupied cell.
        cells, mapping = np.unique(np.column_stack((i, j)), axis=0, return_inverse=True)
        u, v = cells.T
        block = np.stack([np.stack([self.u[u+k, v+l] for l in (-1, 0, 1, 2)], axis=1)
                          for k in (-1, 0, 1, 2)], axis=1)
        inverse = monomial_inverse(self.ratio)
        poly = np.einsum('ia,nabc,jb->nijc', inverse, block, inverse)
        px, pz = [np.polynomial.polynomial.polyvander(t, 3) for t in (x, z)]
        return np.einsum('ni,nj,nijc->nc', px, pz, poly[mapping.reshape(-1)])


@lru_cache(8)
def reconstruction(rho):
    coefficient(rho)

    class FixedMeans(MeanGrid):
        ratio = rho

    return FixedMeans


def repeat_index(grid, phase, xz):
    axes = []
    for x, t, delta in zip(grid.axes, phase, (3, -2), strict=True):
        start = round(x[0]/grid.h-t)
        y = (np.arange(start, start+len(x))-delta+(t+delta))*grid.h
        require(np.array_equal(y, x), 'periodic index')
        axes.append(y)
    aligned = type(grid)(tuple(axes), grid.u, grid.h)
    return within(grid.interpolate(xz)-aligned.independent(xz), 1e-9, 'reindex')


def controls():
    center = np.array([2.117, -.386])
    radius = 1.24
    points = center+np.array(list(product(np.linspace(-1., 1., 11), repeat=2)))
    result = []
    for w in WINDOWS:
        rho = w/H
        kind = reconstruction(rho)
        a, b = norms(rho)
        for phase in PLACEMENTS:
            polynomial = 0.
            for i, j in product(range(4), repeat=2):
                def field(p):
                    x, z = (p-center).T
                    return np.column_stack((x**i*z**j, z**i*x**j))
                grid = kind.sample(center, radius, (H, *phase), lambda p: square_rule(p, w, 3, field))
                expected = field(points)
                polynomial = max(polynomial, within([grid.interpolate(points)-expected,
                                 grid.independent(points)-expected], 1e-9, 'bicubic exactness'))

            def velocity(p):
                x, z = (p-center).T
                return SHIFT+np.column_stack((x**3+3*x-2*z**3, z**3+2*z+x**3))

            grid = kind.sample(center, radius, (H, *phase), lambda p: square_rule(p, w, 4, velocity))
            for sign in (1, -1):
                rim = TrigRim(center, sign, np.full(64, radius))
                exact = np.pi*radius**2*np.array([5+1.5*radius**2, -sign*9*radius**2/4])
                error = 0.
                for alt in (False, True):
                    trace = Trace(rim, grid, rim.edges(grid.axes), alt)
                    theta, weights0 = quadrature(trace.cuts, 12)
                    actual = np.array([weights0 @ v for v in trace.rates(theta)])
                    error = max(error, within(actual-exact, FLOOR, 'disk integrals'))
                result.append(dict(width_mm=w, phase_x=phase[0], phase_z=phase[1], normal_y=sign,
                                   weight=a, derivative=b, velocity=polynomial, integral=error,
                                   net=exact[0], circulation=exact[1]))
    return result
