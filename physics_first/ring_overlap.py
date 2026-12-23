"""Intersect two star-shaped meridional regions. Lengths in m, times in s."""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

from .ring_contour import periodic_derivative
from .ring_material import cross, inside
from .ring_radius import require, within
from .ring_snapshots import primitive, quadrature

TURN = 2*np.pi
MEASURES = ('area', 'volume', 'circulation')
PARTS = ('common', 'material_only', 'fixed_only')


def periodic(t, values):
    return CubicSpline(np.r_[t, t[0]+TURN], np.concatenate((values, values[:1])),
                       bc_type='periodic')


def directions(t):
    return np.stack([np.cos(t), np.sin(t)], axis=-1)


def angle(x):
    return np.arctan2(x[..., 1], x[..., 0])


def radial_curve(rim, center):
    d = rim-center
    t = np.unwrap(angle(d))
    steps = np.diff(np.r_[t, t[0]+TURN])
    require(steps.min() > 0 and steps.max() < .2, 'angular resolution or orientation')
    require(np.linalg.norm(np.roll(d, -1, axis=0)-d, axis=1).max() < .00025,
            'chord resolution')
    return periodic(t, np.linalg.norm(d, axis=1))


def crossings(gap):
    """All real intersections of radius splines, counting the seam just once."""
    extrema = gap.derivative().roots(extrapolate=False)
    # A constant segment has no isolated stationary point. Check its ends.
    flat = np.all(gap.c[:-1] == 0, axis=0)
    values = np.r_[gap(extrema[np.isfinite(extrema)]), gap.c[-1, flat]]
    require(values.size and np.min(abs(values)) > 1e-10, 'tangent or unresolved extremum')
    roots = gap.roots(extrapolate=False)
    require(np.isfinite(roots).all(), 'coincident segment')
    roots = roots[roots < TURN]
    if len(roots):
        require(len(roots) % 2 == 0 and np.min(np.diff(np.r_[roots, roots[0]+TURN])) > .01,
                'unresolved crossings')
        require(np.all(abs(gap(roots, 1)) > 1e-10), 'shallow crossing')
    return roots


@dataclass
class Radial:
    center: np.ndarray
    material: CubicSpline
    fixed: CubicSpline
    roots: np.ndarray

    def points(self):
        return self.center + directions(self.roots)*self.fixed(self.roots)[:, None]


def intersect(section, level, rim, *, release=False, count=512):
    center = section.center
    inside(rim, *section.field.get_knots())
    t = np.arange(count)*TURN/count
    rho = section.cut(level, directions(t).T)
    other = radial_curve(rim, center)(t)
    require(min(rho.min(), other.min()) > 0, 'missing interior')
    if release:
        within(section.value(*rim.T)-level, 1e-7, 'release level')
        within(other-rho, 1e-10, 'release gap')
        return Radial(center, periodic(t, rho), periodic(t, rho), np.empty(0))
    roots = crossings(periodic(t, other-rho))
    return Radial(center, periodic(t, other), periodic(t, rho), roots)


@lru_cache(maxsize=None)
def gauss(n):
    return np.polynomial.legendre.leggauss(n)


def panels(edges, order=8):
    """Gauss panels, with mandatory breaks at intersections."""
    knots = np.r_[np.concatenate([np.linspace(a, b, max(1, int(np.ceil((b-a)/.16))),
                                               endpoint=False)
                                  for a, b in zip(edges[:-1], edges[1:], strict=True)]), edges[-1]]
    x, w = gauss(order)
    h = .5*np.diff(knots)[:, None]
    return (knots[:-1, None]+h*(1+x)).ravel(), (h*w).ravel()


def arcs(roots):
    return np.r_[roots, roots[0]+TURN] if len(roots) else np.array([0., TURN])


def integrate(shape, field, radial=24, angular=8):
    """Rows common, M-only, F-only. Columns area, volume/radian, circulation."""
    t, dt = panels(arcs(shape.roots), angular)
    m, f = shape.material(t), shape.fixed(t)
    a, b = np.minimum(m, f), np.maximum(m, f)
    require(a.min() > 0, 'folded radial section')
    x, weights = gauss(radial)
    origin = shape.center
    ray = directions(t)
    inside(origin + b[:, None]*ray, *field.get_knots())

    def strip(lo, hi):
        width = (hi-lo)[:, None]/2
        radius = hi[:, None]+width*(x-1)
        points = origin+radius[..., None]*ray[:, None, :]
        w = field.ev(*np.moveaxis(points, -1, 0))
        jac = radius*width*weights
        return dt[:, None]*np.column_stack((jac.sum(axis=1),
                                            (jac*points[..., 0]).sum(axis=1),
                                            (jac*w).sum(axis=1)))

    disk = strip(0., a)
    fringe = strip(a, b)
    return np.array([disk.sum(axis=0), fringe[m > f].sum(axis=0),
                     fringe[m < f].sum(axis=0)])


def points_on_level(section, level, count=256):
    rays, _, _ = quadrature(1, count, .5)
    return section.center + (rays*section.cut(level, rays)).T


def fixed_volume(rim, center):
    """Shifted full-contour moment, independent of either partition."""
    r = rim[:, 0]
    dz = periodic_derivative(rim)[:, 1]*TURN/len(rim)
    return .5*((r-center[0])*(r+center[0])) @ dz


def label_intersections(curve, field, level):
    """Evaluate the implicit level on the Cartesian path in original label order."""
    def g(t):
        return field.ev(*curve(t).T)-level

    # Rotate the periodic interval to keep exact sampled roots off its ends.
    grid = np.arange(2048)*TURN/2048
    t = np.r_[grid, TURN]+grid[np.argmax(abs(g(grid)))]
    values = g(t)
    brackets = np.flatnonzero(np.diff(values >= 0))
    roots = np.array([brentq(g, t[i], t[i+1], xtol=1e-13) for i in brackets])
    require(len(roots) % 2 == 0, 'odd implicit crossing count')
    return roots


def green(section, level, rim, shifted, *, release=False):
    """Split two independent Cartesian splines and integrate their oriented arcs."""
    center, field = section.center, section.field
    limits = field.get_knots()
    material = periodic(np.arange(len(rim))*TURN/len(rim), rim)
    fixed = periodic((np.arange(len(shifted))+.5)*TURN/len(shifted), shifted)
    roots = np.empty(0) if release else label_intersections(material, field, level)
    points = material(roots)
    angles = np.mod(angle(points-center), TURN)
    if len(roots):
        # Label and angle both increase. Unwrap even if an arc spans more than pi.
        angles = angles[0]+np.r_[0., np.cumsum(np.diff(angles) % TURN)]
        require(angles[-1] < angles[0]+TURN, 'multiple windings')
        within(fixed(angles)-points, 2e-9, 'open arc endpoints')
    antiderivative = primitive(field)
    # Subtract a constant so small arc endpoint errors are not amplified.
    shift = antiderivative(center[None, :])[0]

    def line(curve, start, end):
        t, weight = panels([start, end])
        p, tangent = curve(t), curve(t, 1)
        inside(p, *limits)
        require(np.min(cross(p-center, tangent)) > 0, 'folded Cartesian curve')
        dr = p[:, 0]-center[0]
        integrands = np.stack([dr, .5*dr*(p[:, 0]+center[0]), antiderivative(p)-shift])
        return integrands @ (weight*tangent[:, 1])

    # On an arc where the material rim lies inside the level it supplies
    # the intersection boundary. The fixed rim supplies it on the other arcs.
    common, m_total, f_total = np.zeros((3, 3))
    tm, tf = arcs(roots), arcs(angles)
    for i in range(len(tm)-1):
        a = line(material, tm[i], tm[i+1])
        b = line(fixed, tf[i], tf[i+1])
        m_total += a
        f_total += b
        inner = field.ev(*material(.5*(tm[i]+tm[i+1])))-level
        common += a if release or inner > 0 else b
    return np.array([common, m_total-common, f_total-common]), points


def compare_roots(left, right):
    """Bijective pairing by nearest Euclidean distance, insensitive to the seam."""
    require(len(left) == len(right), 'different crossing counts')
    if not len(left):
        return 0.
    distances = np.linalg.norm(left[:, None, :]-right, axis=2)
    require(len(np.unique(distances.argmin(axis=1))) == len(left), 'ambiguous pairing')
    return within(distances.min(axis=1), 2e-7, 'crossing locations')


def closure(parts, green_parts, material, fixed, scale):
    """Signed errors in both domain sums, net change and all nine arc checks."""
    errors = np.stack([parts[0]+parts[1]-material, parts[0]+parts[2]-fixed,
                       (parts[2]-parts[1])-(fixed-material)])
    within(errors/scale, 1e-6, 'domain balance')
    within((parts-green_parts)/scale, 1e-6, 'arc discrepancy')
    require(np.isfinite(parts).all() and np.min(parts[:, :2]) >= 0, 'invalid partition')
    return errors
