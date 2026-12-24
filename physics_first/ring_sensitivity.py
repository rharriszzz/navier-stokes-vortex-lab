"""Signed facing contours for the nine saved releases. SI unless indicated."""
from dataclasses import dataclass
from functools import cached_property

import numpy as np
from scipy.optimize import brentq, root

from . import axis_ring, ring_strain as rs
from .ring_contour import Orders, edge_differences, loop_variation, periodic_derivative
from .ring_radius import A, DRIFT, NORMAL, NU, polar, require, within
from .ring_sections import frame
from .ring_strain import dot
from .ring_thresholds import placement


@dataclass(frozen=True)
class Release:
    gap: float
    core: float
    gamma: float
    tilt: float

    def bounds(self):
        """Uniform in ray angle and either origin within 0.04 core widths."""
        d = self.gap/self.core
        rho = rs.RADIUS/self.core - 1.44
        require(3.5 <= d <= 4.5 and rho >= 5.37 and 0 < self.tilt < np.pi/2
                and self.gamma > 0, 'outside separation proof')
        c = 1/rho

        def ratio(b):
            return np.exp(-d*d + 2*d*b)

        def descent(low, high):
            b = high + .04
            return np.exp(-b*b-c*b)*(2*(low-.04) - c - ratio(b)*(2*(d+b)+c))

        inner = np.exp(-.34**2-.34*c)*(1-ratio(.34))
        outer = np.exp(-1.36**2+1.44*c)
        first, last = descent(.30, 1.), descent(1., 1.40)
        require(inner > .81 and outer < .21 and min(first, last) > .02,
                'insufficient level or derivative bound')
        return dict(gap_a=d, min_midplane_mm=1000*(self.gap/2-1.44*self.core),
                   inner_min=inner, outer_max=outer, descent_inner=first, descent_outer=last)


class FacingSection:
    """R338 field with explicit geometry, Gaussian width and per-ring strength."""

    def __init__(self, release: Release, paired: bool, count=512):
        self.release = release
        self.paired = paired
        self.bounds = release.bounds()
        tilt = release.tilt
        geometry = placement(release.gap, tilt)
        self.origin, normal, self.basis = frame(0, release.gap, tilt)
        within(normal - NORMAL, 1e-14, 'normal')
        within(np.cross(*self.basis) - normal, 1e-14, 'section orientation')
        self.sources, self.axes = [], []
        for side in ((-1, 1) if paired else (-1,)):
            x, tangent = rs.ring(side, count, **geometry)
            facing = x[0 if side == -1 else count//2]
            within(facing - [side*release.gap/2, 0., -rs.RADIUS*np.sin(tilt)], 1e-14, 'facing')
            self.sources.append((x, tangent*(2*np.pi*rs.RADIUS/count)))
            axis = np.array([-side*np.sin(tilt), 0., np.cos(tilt)])
            self.axes.append((side * geometry['half_spacing'] * rs.AXES[0], axis))

    def vorticity(self, points):
        """Analytic Bessel integral, including points off the plane."""
        result = np.zeros_like(points)
        for origin, axis in self.axes:
            rel = points - origin
            z = rel @ axis
            radial = rel - z[:, None]*axis
            eta = axis_ring.release(np.linalg.norm(radial, axis=1), z, self.release.core)
            result += eta[:, None] * np.cross(axis, radial)
        return result * (self.release.gamma/axis_ring.GAMMA)

    def field(self, points, velocity_only=False):
        return [rs.field(points, x, dl, velocity_only, core=self.release.core,
                         gamma=self.release.gamma) for x, dl in self.sources]

    def velocity(self, points):
        return sum(self.field(points, velocity_only=True))

    def gradient(self, points):
        a = self.release.core
        grad = np.zeros_like(points)
        for x, dl in self.sources:
            d = points[:, None, :] - x
            weights = np.exp(-dot(d, d)/a**2) * dl[:, 1]
            grad += np.einsum('ij,ijk->ik', weights, d)
        return (-2*self.release.gamma/(np.pi**1.5*a**5))*grad

    def state(self, points):
        chunks = []
        for start in range(0, len(points), 96):
            p = points[start:start+96]
            chunks.append((*map(sum, zip(*self.field(p))), self.gradient(p)))
        return tuple(np.concatenate(parts) for parts in zip(*chunks))

    @cached_property
    def peak(self):
        a = self.release.core

        def gradient(xy):
            p = self.origin + (a*xy) @ self.basis
            return self.basis @ self.gradient(p[None])[0] * (a**3/self.release.gamma)

        result = root(gradient, np.zeros(2))
        within(result.fun, 1e-11, 'peak gradient')
        require(result.success and np.linalg.norm(result.x) <= .04, 'peak not located')
        p = self.origin + (a*result.x) @ self.basis
        hessian = np.zeros((2, 2))
        for x, dl in self.sources:
            d = (p - x)/a
            planar = d @ self.basis.T
            weight = np.exp(-dot(d, d))*dl[:, 1]
            hessian += 4*(planar.T*weight)@planar - 2*sum(weight)*np.eye(2)
        require(np.max(np.linalg.eigvalsh(hessian)) < 0, 'not a maximum of w')
        require(self.vorticity(p[None])[0, 1] > 0, 'wrong lobe')
        return p


def contour(section, center, fraction, scale, orders):
    """R339 ray inversion using the current core for distances and Γ for flux."""
    a, gamma = section.release.core, section.release.gamma
    require(0 < fraction < 1 and scale > 0, 'invalid target or scale')
    require(np.linalg.norm(center - section.origin) <= .04*a, 'origin outside proof')
    if section.paired:
        require(center[0] + 1.40*a < 0, 'search reaches midpoint')
    nodes, weights, unit = polar(orders.radial, orders.angular)
    ray = unit @ section.basis
    offset = nodes @ section.basis

    def cut(level):
        def value(r):
            return section.vorticity(center + ray*r[:, None])[:, 1] / scale

        low = np.full(orders.angular, .30*a)
        high = np.full(orders.angular, 1.40*a)
        require(value(low).min() > level > value(high).max(), 'unbracketed component')
        for _ in range(49):
            mid = (low + high)/2
            inside = value(mid) > level
            low = np.where(inside, mid, low)
            high = np.where(inside, high, mid)
        radius = (low + high)/2
        sizes = np.tile(radius, orders.radial)
        return radius, center + offset*sizes[:, None], weights*sizes**2

    def residual(level):
        _, points, area = cut(level)
        return area @ section.vorticity(points)[:, 1] / gamma - fraction

    low, high = residual(.21), residual(.81)
    require(high < 0 < low, 'missing fixed-circulation level')
    level = brentq(residual, .21, .81, xtol=10.**(-orders.digits))
    radius, points, area = cut(level)
    return level*scale, radius, ray, points, area, low, high


def measurements(section, center, fraction, scale, orders=Orders(), divisors=(128,)):
    """Hold the quadrature fixed while checking independent rim offsets."""
    a, gamma = section.release.core, section.release.gamma
    level, r, ray, interior, weights, low, high = contour(section, center, fraction, scale, orders)
    rim = center + r[:, None]*ray
    step = 2*np.pi/len(r)
    dl = step*periodic_derivative(rim)
    surface = .5*step*(r @ r)
    loop_area = .5*(np.cross(rim - center, dl) @ NORMAL).sum()
    equivalent = np.sqrt(surface/np.pi)
    u, jac, omega, lap, grad = section.state(interior)
    v, edge_jac, edge, edge_lap, gradient = section.state(rim)
    within(np.r_[u[:, 1], v[:, 1]], 1e-12, 'velocity out of plane')
    within(np.vstack((omega, edge))[:, [0, 2]], 1e-10, 'tilted vorticity')
    within(np.trace(jac, axis1=1, axis2=2), 1e-10, 'nonzero divergence')
    require(omega[:, 1].min() > 0, 'lost positive core')
    descent = -dot(gradient, ray)
    minimum = descent.min()*a/scale
    require(minimum > .02, 'irregular contour')
    coarea = step*r/descent
    slope = -level*coarea.sum()
    condition = -level*slope/gamma
    require(condition > .1, 'ill-conditioned flux')
    stretch = weights @ dot(jac[:, 1], omega)
    advection = -weights @ dot(u, grad)
    diffusion = NU*(weights @ lap[:, 1])
    flow = stretch + advection
    area_rate = -(flow + diffusion)/level
    edge_rate = dot(edge_jac[:, 1], edge) - dot(v, gradient) + NU*edge_lap[:, 1]
    level_rate = (coarea @ edge_rate - area_rate)/coarea.sum()

    # R339's edge routine uses A/divisor. Preserve the physical offset a/divisor.
    for divisor in divisors:
        analytic, curl, fd_grad, fd_rate = edge_differences(section, rim, v, divisor*(A/a))
        fd_descent = -dot(fd_grad, ray)
        require(fd_descent.min()*a/scale > .02, 'irregular independent contour')
        loop_flow = dot(np.cross(v, analytic), dl).sum()
        loop_diffusion = -NU*dot(curl, dl).sum()
        alt_level, alt_area, alt_slope = loop_variation(
            rim, ray, v, edge_jac, fd_rate, fd_descent, loop_flow + loop_diffusion)

        # Recompute both paths after a uniform velocity shift in the fixed lab frame.
        shifted = -(stretch - weights @ dot(u + DRIFT, grad) + diffusion)/level
        shifted_level = (coarea @ (edge_rate - gradient @ DRIFT) - shifted)/coarea.sum()
        shifted_flow = dot(np.cross(v + DRIFT, analytic), dl).sum()
        check_level, check_area, _ = loop_variation(
            rim, ray, v + DRIFT, edge_jac, fd_rate - fd_grad @ DRIFT,
            fd_descent, shifted_flow + loop_diffusion)
        drift = max(abs(shifted - area_rate), abs(check_area - alt_area))
        level_drift = max(abs(shifted_level - level_rate), abs(check_level - alt_level))
        yield dict(fraction=fraction, level_s=level, level_rate_s2=level_rate,
                   loop_level_rate_s2=alt_level, low_residual=low, high_residual=high,
                   min_descent_scaled=minimum, condition=condition,
                   x_max_mm=1000*rim[:, 0].max(), rim_error=np.max(abs(edge[:, 1]-level))/scale,
                   slope_relative=abs(alt_slope/slope-1), edge_error_s=np.max(abs(edge_rate-fd_rate))/level,
                   flux=weights @ omega[:, 1], loop=dot(v, dl).sum(),
                   stretch=stretch, advection=advection, diffusion=diffusion,
                   flow_mm2_s=-1e6*flow/level, viscous_mm2_s=-1e6*diffusion/level,
                   loop_flow_mm2_s=-1e6*loop_flow/level, loop_viscous_mm2_s=-1e6*loop_diffusion/level,
                   loop_flow=loop_flow, loop_diffusion=loop_diffusion,
                   area_mm2=1e6*surface, loop_area_mm2=1e6*loop_area,
                   radius_mm=1000*equivalent, area_rate_mm2_s=1e6*area_rate,
                   loop_area_rate_mm2_s=1e6*alt_area, speed_mm_s=1000*area_rate/(2*np.pi*equivalent),
                   loop_speed_mm_s=1000*alt_area/(2*np.pi*equivalent),
                   drift_mm2_s=1e6*drift, level_drift_s2=level_drift)
