"""Initial fixed-circulation radii in the symmetry plane. SI unless labeled."""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.optimize import brentq, root

from . import ring_strain as rs
from .axis_ring import GAMMA, release
from .ring_sections import CANDIDATE, frame
from .ring_thresholds import placement

A = rs.CORE
NU = rs.NU
FRACTIONS = (.25, .5, .75)
GAPS = (.008, .009)
NORMAL = rs.AXES[1]
DRIFT = np.array([.25, 0., -.125])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def within(value, limit, label):
    error = float(np.max(np.abs(value)))
    require(error < limit, f'{label}: {error} exceeds {limit}')
    return error


@dataclass(frozen=True)
class Resolution:
    source: int = 512
    radial: int = 16
    angular: int = 96
    divisor: int = 128


class Section:
    """The isolated and paired fields differ only by the right ring."""

    def __init__(self, gap, paired, count=512):
        self.gap = gap
        self.paired = paired
        tilt = CANDIDATE['tilt']
        self.origin, normal, self.basis = frame(0, gap, tilt)
        within(normal - NORMAL, 1e-14, 'normal')
        self.sources = []
        self.axes = []
        geometry = placement(gap, tilt)
        for side in ((-1, 1) if paired else (-1,)):
            x, tangents = rs.ring(side, count, **geometry)
            self.sources.append((x, tangents * (2*np.pi*rs.RADIUS/count)))
            axis = np.array([-side*np.sin(tilt), 0., np.cos(tilt)])
            self.axes.append((side * geometry['half_spacing'] * rs.AXES[0], axis))

    def vorticity(self, points):
        """Independent angular integral, valid off the symmetry plane too."""
        result = np.zeros_like(points)
        for origin, axis in self.axes:
            rel = points - origin
            z = rel @ axis
            radial = rel - z[:, None]*axis
            eta = release(np.linalg.norm(radial, axis=1), z)
            result += eta[:, None] * np.cross(axis, radial)
        return result

    def velocity(self, points):
        return sum(rs.field(points, x, dl, velocity_only=True, gamma=GAMMA)
                   for x, dl in self.sources)

    def gradient(self, points):
        """Differentiate the Gaussian line source for w = omega_y."""
        grad = np.zeros_like(points)
        for x, dl in self.sources:
            d = points[:, None, :] - x
            weights = np.exp(-rs.dot(d, d)/A**2) * dl[:, 1]
            grad += np.einsum('ij,ijk->ik', weights, d)
        return (-2 * GAMMA / (np.pi**1.5 * A**5)) * grad

    def state(self, points):
        """Batch source-target arrays independently of section quadrature."""
        out = []
        for start in range(0, len(points), 96):
            p = points[start:start+96]
            fields = [rs.field(p, x, dl, gamma=GAMMA) for x, dl in self.sources]
            out.append((*map(sum, zip(*fields)), self.gradient(p)))
        return tuple(np.concatenate(chunks) for chunks in zip(*out))

    def peak(self):
        def gradient(xy):
            p = self.origin + (A * xy) @ self.basis
            return self.basis @ self.gradient(p[None])[0] * (A**3 / GAMMA)

        result = root(gradient, np.zeros(2))
        within(result.fun, 1e-11, 'peak gradient')
        require(result.success and np.linalg.norm(result.x) < .5, 'peak not located')
        p = self.origin + (A * result.x) @ self.basis
        # Exact Hessian of the Gaussian line sum restricted to this section.
        hessian = np.zeros((2, 2))
        for x, dl in self.sources:
            d = (p - x)/A
            planar = d @ self.basis.T
            weight = np.exp(-rs.dot(d, d))*dl[:, 1]
            hessian += 4*(planar.T*weight)@planar - 2*sum(weight)*np.eye(2)
        require(np.max(np.linalg.eigvalsh(hessian)) < 0, 'not a maximum of w')
        require(self.vorticity(p[None])[0, 1] > 0, 'wrong lobe')
        return p


@lru_cache(maxsize=None)
def polar(radial, angular):
    x, weight = np.polynomial.legendre.leggauss(radial)
    phi = np.arange(angular)*(2*np.pi/angular)
    unit = np.column_stack((np.cos(phi), np.sin(phi)))
    nodes = ((x+1)[:, None, None]*unit/2).reshape(-1, 2)
    weights = np.repeat(weight*(x+1)*np.pi/(2*angular), angular)
    return nodes, weights, unit


def crossing(section, center, fraction, res):
    """Invert the signed Bessel flux on the positive lobe only."""
    require(0 < fraction < 1, 'invalid fraction')
    nodes, weights, unit = polar(res.radial, res.angular)
    offset = nodes @ section.basis
    limit = -center[0] if section.paired else section.gap/2

    def residual(r):
        w = section.vorticity(center + r*offset)[:, 1]
        return r**2 * (weights @ w) / GAMMA - fraction

    if residual(limit) <= 0:
        return None
    r = brentq(residual, 0., limit, xtol=1e-16)
    w = section.vorticity(center + r*(unit @ section.basis))[:, 1]
    require(np.min(w) > 0, 'wrong signed lobe')
    if 2*np.pi*r*r*w.mean()/GAMMA <= .1:
        return None
    return r


def curl_bessel(section, points, divisor):
    """Three-dimensional fourth-order difference, including the normal direction."""
    h = A/divisor
    curl = np.zeros_like(points)
    for e in rs.AXES:
        def val(j):
            return section.vorticity(points + (j*h)*e)
        derivative = (val(-2) - val(2) + 8*(val(1) - val(-1)))/(12*h)
        curl += np.cross(e, derivative)
    return curl


def budget(section, center, fraction, res=Resolution()):
    """Area and moving-loop determinations. All flux rates in m²/s²."""
    radius = crossing(section, center, fraction, res)
    if radius is None:
        return None
    r = radius
    nodes, weights, unit = polar(res.radial, res.angular)
    points = center + r*(nodes @ section.basis)
    area = weights*r**2
    er = unit @ section.basis
    rim = center + r*er
    arc = 2*np.pi*r/res.angular
    dl = np.cross(NORMAL, er)*arc
    c = section.velocity(center[None])[0]
    u, jac, omega, lap, grad = section.state(points)
    v, derivative, edge, _, _ = section.state(rim)
    within(np.r_[u[:, 1], v[:, 1], c[1]], 1e-12, 'normal velocity')
    within(omega[:, [0, 2]], 1e-10, 'vorticity tangent to disk')
    within(np.trace(jac, axis1=1, axis2=2), 1e-10, 'divergence')
    flux = area @ omega[:, 1]
    loop = rs.dot(v, dl).sum()
    slope = arc*edge[:, 1].sum()
    line_slope = loop/r + rs.dot(np.einsum('pij,pj->pi', derivative, er), dl).sum()
    require(r * min(slope, line_slope)/GAMMA > .1, 'ill-conditioned slope')
    stretch = area @ rs.dot(jac[:, 1], omega)
    advection = -area @ rs.dot(u, grad)
    motion = area @ (grad @ c)
    transport = stretch + advection + motion
    diffusion = NU * (area @ lap[:, 1])
    # Pressure gradient and kinetic gradient integrate to zero around a closed rim.
    analytic = section.vorticity(rim)
    convective = rs.dot(np.cross(v - c, analytic), dl).sum()
    viscous = -NU*rs.dot(curl_bessel(section, rim, res.divisor), dl).sum()
    rate = -(transport + diffusion)/slope
    independent = -(convective + viscous)/line_slope
    shifted = stretch - area @ rs.dot(u + DRIFT, grad) + area @ (grad @ (c + DRIFT))
    shifted_loop = rs.dot(np.cross((v + DRIFT) - (c + DRIFT), analytic), dl).sum()
    drift = 1000*max(abs(shifted - transport)/slope, abs(shifted_loop - convective)/line_slope)
    return dict(radius_m=r, fraction=fraction, flux=flux, loop=loop, slope=slope,
                line_slope=line_slope, stretch=stretch, advection=advection, motion=motion,
                transport=transport, diffusion=diffusion, loop_transport=convective,
                loop_diffusion=viscous, speed_mm_s=1000*rate, fractional_s=rate/r,
                rim_mm_s=1000*independent, drift_mm_s=drift)
