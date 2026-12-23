"""Measure signed azimuthal circulation on archived (r,z) sections. SI throughout."""
from dataclasses import dataclass
from functools import lru_cache
from math import comb

import numpy as np
from scipy.interpolate import BSpline, NdBSpline, RectBivariateSpline
from scipy.optimize import brentq

from .axis_ring import CORE, GAMMA
from .ring_contour import periodic_derivative
from .ring_radius import require, within

LOW, HIGH = .16, .82  # fractions of peak, used only to bracket the level


def spline(r, z, values, degree=5):
    require(degree in (3, 5) and np.isfinite(values).all(), 'invalid spline data')
    return RectBivariateSpline(r, z, values, kx=degree, ky=degree)


def primitive(field):
    """Integrate the tensor spline exactly in r, using its coefficient array."""
    x, y = field.get_knots()
    k, l = field.degrees
    c = field.get_coeffs().reshape(len(x)-k-1, len(y)-l-1)
    p = BSpline(x, c, k).antiderivative()
    return NdBSpline((p.t, y), p.c[:len(p.t)-p.k-1], (p.k, l), extrapolate=False)


def bernstein_cells(field):
    """Bernstein coefficients on knot-aligned subcells no wider than 0.125 mm."""
    k, l = field.degrees
    require(k == l and k in (3, 5), 'unsupported degree')
    edges = []
    for knots in field.get_knots():
        breaks = np.unique(knots)
        counts = np.ceil(np.diff(breaks)/.000125 - 1e-10).astype(int)
        edges.append(np.r_[np.concatenate([np.linspace(a, b, n, endpoint=False)
                          for a, b, n in zip(breaks[:-1], breaks[1:], counts, strict=True)]),
                          breaks[-1]])
    t = np.linspace(0, 1, k+1)
    transform = np.linalg.inv(np.stack([comb(k, i)*t**i*(1-t)**(k-i)
                                        for i in range(k+1)], axis=1))
    axes = [np.r_[(x[:-1, None] + np.diff(x)[:, None]*t[:-1]).ravel(), x[-1]]
            for x in edges]
    samples = field(*axes)
    blocks = np.lib.stride_tricks.sliding_window_view(samples, (k+1, k+1))[::k, ::k]
    return *edges, transform @ blocks @ transform.T


def radial_term(c, edges, origin):
    """Coefficients of (x-origin) ∂x w in the original degree along the first axis."""
    k = c.shape[-2]-1
    d = np.diff(c, axis=-2)/np.diff(edges)[:, None, None, None]
    x = (edges-origin)[:, None, None, None]
    result = np.zeros_like(c)
    result[..., :-1, :] += x[:-1]*np.arange(k, 0, -1)[:, None]*d
    result[..., 1:, :] += x[1:]*np.arange(1, k+1)[:, None]*d
    return result


def certify(field, center, scale, offsets):
    """Sufficient tests for one maximum and one intersection per ray at every level."""
    require(scale > 0, 'nonpositive peak')
    x, y, coeff = bernstein_cells(field)
    coeff /= scale
    boundary = max(coeff[0].max(), coeff[-1].max(), coeff[:, 0].max(), coeff[:, -1].max())
    require(boundary < LOW-1e-6, 'component may touch patch edge')

    # A rectangle of complete cells around the ridge must be strictly concave.
    def central(edges, origin):
        return (edges[1:] > origin-.00035) & (edges[:-1] < origin+.00035)

    inner = central(x, center[0])[:, None] & central(y, center[1])[None, :]
    core = coeff[inner]
    require(core.size and core.min() > HIGH+1e-6, 'no common high interior')
    k = core.shape[-1]-1
    # Use normalized cell coordinates. Multiplying by positive cell widths
    # preserves definiteness, so the widths cancel from the determinant test.
    xx = (k*(k-1)*np.diff(core, n=2, axis=1)).max(axis=(1, 2))
    yy = (k*(k-1)*np.diff(core, n=2, axis=2)).max(axis=(1, 2))
    xy = (k*k*abs(np.diff(np.diff(core, axis=1), axis=2))).max(axis=(1, 2))
    require((xx < 0).all() and np.min(xx*yy-xy**2) > 1e-10, 'ambiguous peak')

    active = ~inner & (coeff.max(axis=(2, 3)) >= LOW-1e-6)
    require(active.any(), 'empty contour band')
    margin = np.inf
    for offset in offsets:
        r, z = center + offset
        require(abs(offset).max() < .00035 and x[0] < r < x[-1] and y[0] < z < y[-1],
                'origin outside central region')
        p = radial_term(coeff, x, r) + radial_term(coeff.transpose(1, 0, 3, 2), y, z).transpose(1, 0, 3, 2)
        margin = min(margin, -p[active].max())
    require(margin > 1e-6, 'nonmonotone component or another peak')
    return dict(boundary_ratio=boundary, central_ratio=core.min(), radial_margin=margin)


@lru_cache(maxsize=None)
def quadrature(order, count, phase=0.):
    angle = (np.arange(count)+phase)*(2*np.pi/count)
    nodes, weights = np.polynomial.legendre.leggauss(order)
    return np.stack([np.cos(angle), np.sin(angle)]), (nodes+1)/2, weights*(nodes+1)/4


@dataclass(frozen=True)
class Rule:
    radial: int = 24
    angular: int = 128
    tolerance: float = 1e-12


class Section:
    """Star-shaped component of a positive peak. The level is free to change."""

    def __init__(self, value, center, scale):
        self.value = value
        self.center = center
        self.scale = scale

    def cut(self, level, rays):
        low = np.zeros(rays.shape[1])
        high = np.full_like(low, .0045)
        require(np.max(self.value(*(self.center[:, None]+high*rays))) < level
                < self.value(*self.center), 'level outside ray bracket')
        for _ in range(40):
            mid = (low+high)/2
            inside = self.value(*(self.center[:, None]+mid*rays)) > level
            low, high = np.where(inside, mid, low), np.where(inside, high, mid)
        return (low+high)/2

    def solve(self, fraction, rule=Rule()):
        rays, nodes, weights = quadrature(rule.radial, rule.angular)

        def integrate(relative):
            radius = self.cut(relative*self.scale, rays)
            points = self.center[:, None, None] + rays[:, :, None]*radius[:, None]*nodes
            flux = 2*np.pi*np.mean(radius**2 * (self.value(*points) @ weights))
            return np.pi*np.mean(radius**2), flux

        def residual(relative):
            return integrate(relative)[1]/GAMMA-fraction

        require(residual(LOW) > 0 > residual(HIGH), 'unbracketed circulation')
        root = brentq(residual, LOW, HIGH, xtol=rule.tolerance)
        area, flux = integrate(root)
        within(flux/GAMMA-fraction, max(1e-9, 5*rule.tolerance), 'flux root')
        return dict(area_mm2=1e6*area, level_s=root*self.scale, flux=flux)


class SampledSection(Section):
    def __init__(self, r, z, w, center, degree=5, offsets=((0., 0.),)):
        self.field = spline(r, z, w, degree)
        self.offsets = tuple(np.asarray(offset) for offset in offsets)
        self.ridge = np.asarray(center)
        for offset in self.offsets:
            for axis, origin in zip((r, z), self.ridge+offset, strict=True):
                require(axis[0] < origin-.0045 < origin+.0045 < axis[-1], 'would extrapolate')
        super().__init__(self.field.ev, self.ridge, float(w.max()))
        self.bounds = certify(self.field, self.center, self.scale, self.offsets)

    def displaced(self, index):
        return Section(self.value, self.ridge+self.offsets[index], self.scale)

    def independent(self, row, velocity, fraction):
        """Green integrals on a shifted angular mesh, plus clockwise Stokes."""
        level = row['level_s']
        rays, _, _ = quadrature(1, 256, .5)
        radius = self.cut(level, rays)
        rim = (self.center[:, None] + rays*radius).T
        r, z = rim.T
        dr, dz = periodic_derivative(rim).T * (2*np.pi/len(rim))
        rim_error = within((self.value(r, z)-level)/self.scale, 1e-9, 'rim residual')
        descent = -(rays[0]*self.value(r, z, dx=1) + rays[1]*self.value(r, z, dy=1))
        minimum = np.min(CORE*descent/self.scale)
        require(minimum > .05, 'shallow rim')
        condition = 2*np.pi*level**2*np.mean(radius/descent)/GAMMA
        require(condition > .1, 'ill-conditioned level')
        area = np.sum((r-self.center[0])*dz)*1e6
        flux = primitive(self.field)(rim) @ dz
        ur, uz = velocity
        loop = -(ur.ev(r, z) @ dr + uz.ev(r, z) @ dz)
        within(area/row['area_mm2']-1, 1e-6, 'Green area')
        within((flux-row['flux'])/GAMMA, 1e-6, 'Green flux')
        within(flux/GAMMA-fraction, 1e-6, 'independent target')
        within((loop-row['flux'])/GAMMA, 5e-5, 'clockwise velocity circulation')
        return dict(**self.bounds, rim_error=rim_error, descent=minimum,
                    condition=condition, green_mm2=area, green_flux=flux, loop=loop)
