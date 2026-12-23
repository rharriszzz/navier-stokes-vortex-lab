"""Uniform-area principal semiaxes at release. Kernels in SI, moments in mm and s."""
from dataclasses import dataclass

import numpy as np

from .ring_contour import contour, edge_differences, periodic_derivative
from .ring_radius import A, DRIFT, GAMMA, NORMAL, NU, require, within
from .ring_spin import Reading
from .ring_strain import dot

TERMS = ('area', 'x', 'y', 'xx', 'xy', 'yy')
PARTS = ('initial', 'water', 'relative')
FLOORS = np.broadcast_to(np.array([1e-7, 1e-4, 1e-4])[:, None], (3, 6))
POWERS = np.array([2, 3, 3, 4, 4, 4])


def monomials(points):
    x, y = points.T
    return np.column_stack((np.ones_like(x), x, y, x*x, x*y, y*y))


def interior(points, weights, velocity, divergence):
    """Raw moments and their material derivatives from the moving interior."""
    x, y = points.T
    u, v = velocity.T
    change = np.column_stack((np.zeros_like(x), u, v, 2*x*u, x*v+y*u, 2*y*v))
    phi = monomials(points)
    return weights @ phi, weights @ change + (weights*divergence) @ phi


def boundary(points, normal_ds, water, relative):
    """Integrated normal weights include the quadrature step, positive outward."""
    phi = monomials(points)
    return np.array([(dot(points, normal_ds) @ phi)/POWERS, water @ phi, relative @ phi])


def translation(moments, drift):
    a, x, y = moments[:3]
    u, v = drift
    return np.array([0., a*u, a*v, 2*x*u, x*v+y*u, 2*y*v])


def displaced(section, center, ray, level, scale):
    """Move only the rim for a perturbation of the archived level."""
    require(.21 < level/scale < .81, 'level outside component proof')
    lo, hi = np.full(len(ray), .30*A), np.full(len(ray), 1.40*A)
    for _ in range(49):
        mid = (lo+hi)/2
        inside = section.vorticity(center + mid[:, None]*ray)[:, 1] > level
        lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
    return (lo+hi)/2


@dataclass
class Measurement:
    raw: np.ndarray
    independent: np.ndarray
    drift: np.ndarray
    rim: np.ndarray
    level_rate: np.ndarray
    checks: dict


def measure(section, center, fraction, scale, orders, saved, fine=False,
            level_error=0., rate_error=0., profiles=None):
    """R344 coarea on the rim versus volume transport and a polar shape derivative."""
    level, rho, ray, points, weights, margin = contour(section, center, fraction, scale, orders)
    within(level-saved['level_s'], 1e-9, 'level')
    step = 2*np.pi/len(ray)
    require(margin > 0, 'missing component')
    # X points radially outward, Y forward. Maintain +y physical normal in 3D.
    basis = section.basis * np.array([[1.], [-1.]])

    def project(v):
        return 1000*(v @ basis.T)

    def rim(r, target):
        p = center + r[:, None]*ray
        u, jac, omega, lap, grad = section.state(p)
        within(u[:, 1], 1e-12, 'off-plane velocity')
        within(omega[:, [0, 2]], 1e-10, 'tilted vorticity')
        within((omega[:, 1]-target)/scale, 1e-10, 'level residual')
        descent = -dot(ray, grad)
        require(descent.min()*A/scale > .02, 'lost gradient')
        arc = 1e6*step*r/descent
        require(target**2*arc.sum()/(1e6*GAMMA) > .1, 'flux slope')
        normal_ds = step*np.cross(periodic_derivative(p), NORMAL)
        require(np.all(dot(normal_ds, ray) > 0), 'reversed normal')
        q = project(p-section.origin)
        relative = arc*(dot(jac[:, 1], omega) + NU*lap[:, 1] - saved['level_rate_s2'])
        water = -arc*dot(u, grad)
        raw = boundary(q, project(normal_ds), water, relative)
        # Absolute sensitivity to level rate, before changing the origin.
        coefficient = arc @ abs(monomials(q))
        return raw, coefficient, p, u, q, grad, arc, water, relative

    raw, coefficient, p, u, q, grad, arc, water, relative = rim(rho, level)
    within(raw[0, 0]-saved['area_mm2'], 1e-9, 'R339 area')
    velocity, jac, omega, _, _ = section.state(points)
    require(omega[:, 1].min() > 0, 'lost positive lobe')
    divergence = jac[:, 0, 0]+jac[:, 2, 2]
    initial, material = interior(project(points-section.origin), 1e6*weights,
                                 project(velocity), divergence)
    _, _, grad_fd, lab = edge_differences(section, p, u, orders.divisor)
    slope = -dot(ray, grad_fd)
    require(slope.min()*A/scale > .02, 'lost independent descent')
    # At fixed ray angle, the polar primitive varies only at its upper limit.
    radial_weight = 1e6*step*rho*(lab-saved['loop_level_rate_s2'])/slope
    fixed = radial_weight @ monomials(q)
    independent = np.array([initial, material, fixed-material])
    drift, shift, sensitivity = (np.zeros_like(raw) for _ in range(3))
    checks = dict(level=level, water_residual=0., fixed_residual=0., water_speed=0.,
                  relative_speed=0., flux=0., loop=0.)
    if fine:
        checks['flux'] = weights @ omega[:, 1]/GAMMA - fraction
        checks['loop'] = step*dot(u, periodic_derivative(p)).sum()/GAMMA - fraction
        within([checks['flux'], checks['loop']], 1e-9, 'signed flux')
        checks['fixed_residual'] = raw[1:, 0].sum()-saved['area_rate_mm2_s']
        within(checks['fixed_residual'], 1e-4, 'R339 rate')
        if profiles is not None:
            length = arc*np.linalg.norm(grad, axis=1)/1000
            within(1000*p[:, [0, 2]]-profiles[:, :2], 1e-9, 'R344 positions')
            for i, (name, weight) in enumerate((('water', water), ('relative', relative))):
                checks[name+'_speed'] = within(weight/length-profiles[:, i+2], 1e-5, name)
        correction = translation(initial, project(DRIFT))
        drift[1] = abs((-arc*dot(u+DRIFT, grad)) @ monomials(q)-raw[1]-correction)
        shifted = 1e6*step*rho*(lab-grad_fd @ DRIFT-saved['loop_level_rate_s2'])/slope
        drift[2] = abs(shifted @ monomials(q)-fixed-correction) + drift[1]
        for delta in (-level_error, level_error):
            if delta:
                radius = displaced(section, center, ray, level+delta, scale)
                changed, bound, *_ = rim(radius, level+delta)
                shift = np.maximum(shift, abs(changed-raw))
                coefficient = np.maximum(coefficient, bound)
        sensitivity[2] = rate_error*coefficient
    return Measurement(raw, independent, drift, shift, sensitivity, checks)


def centered(initial, rate):
    """Differentiate the normalized raw moments and the centroid outer product."""
    area = initial[0]
    x, y, xx, xy, yy = (m/area for m in initial[1:])
    dx, dy, dxx, dxy, dyy = ((v-m*rate[0])/area
                             for v, m in zip(rate[1:], (x, y, xx, xy, yy), strict=True))
    return dict(area=area, area_rate=rate[0], cx=x, cy=y, dcx=dx, dcy=dy,
                cxx=xx-x*x, cxy=xy-x*y, cyy=yy-y*y,
                dxx=dxx-dx*x-x*dx, dxy=dxy-dx*y-x*dy, dyy=dyy-dy*y-y*dy)


def tensor(moments, prefix):
    xx, xy, yy = [moments[prefix+k] for k in ('xx', 'xy', 'yy')]
    matrix = np.array([[xx.value, xy.value], [xy.value, yy.value]])
    error = np.linalg.norm([xx.error, xy.error, xy.error, yy.error])
    return matrix, error


def principal(cov, rate, eps, eta, circle=False):
    """Eigenvalue derivatives with a direction guard. Only known disks use circle."""
    require(eps >= 0 and eta >= 0 and np.isfinite([cov, rate]).all(), 'bad tensor')
    for matrix in (cov, rate):
        within(matrix-matrix.T, 1e-12, 'asymmetric tensor')
    values, axes = np.linalg.eigh(cov)
    gap = values[1]-values[0]
    require(values[0] > eps, 'unresolved variance')
    out = dict(gap=Reading(gap, 2*eps))
    if circle:
        require(gap <= 2*eps, 'inconsistent circular control')
        values[:] = values.mean()
        changes = np.linalg.eigvalsh(rate)
        projection = 0.
    elif gap > 8*eps:
        sine = eps/(gap-eps)
        angle = np.arctan2(*axes[::-1, 1])
        out['angle'] = Reading((angle+np.pi/2) % np.pi-np.pi/2, np.arcsin(sine))
        changes = np.diag(axes.T @ rate @ axes)
        projection = np.ptp(np.linalg.eigvalsh(rate))*sine
    else:
        # Without directions, every Rayleigh quotient lies in this same interval.
        limits = np.linalg.eigvalsh(rate)
        changes = [limits.mean()]*2
        projection = np.ptp(limits)/2
    for name, val, change in zip(('minor', 'major'), values, changes, strict=True):
        width = Reading(2*np.sqrt(val), 2*eps/(np.sqrt(val)+np.sqrt(val-eps)))
        derivative = Reading(change, eta+projection)
        out[name] = width
        out[name+'_speed'] = derivative*Reading(2., 0.)/width
        out[name+'_fraction'] = derivative/Reading(2*val, 2*eps)
    return out


def widths(raw, errors, fixed, circle=False):
    """Return signed moments, semiaxes, rates and log-product/area comparison."""
    initial, water, relative = [[Reading(x, e) for x, e in zip(row, err, strict=True)]
                                for row, err in zip(raw, errors, strict=True)]
    rate = [x+y for x, y in zip(water, relative, strict=True)] if fixed else water
    m = centered(initial, rate)
    cov, eps = tensor(m, 'c')
    derivative, eta = tensor(m, 'd')
    axes = principal(cov, derivative, eps, eta, circle)
    a, b, d, da, db, dd = [m[k] for k in ('cxx', 'cxy', 'cyy', 'dxx', 'dxy', 'dyy')]
    product = (da*d+a*dd-db*b-b*db)/(a*d-b*b)*Reading(.5, 0.)
    area = m['area_rate']/m['area']
    if circle or 'angle' in axes:
        within(axes['minor_fraction'].value+axes['major_fraction'].value-product.value,
               1e-9, 'log product')
    return dict(**m, **axes, product=product, area_fraction=area, excess=product-area)
