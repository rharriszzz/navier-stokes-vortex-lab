"""Fixed-circulation superlevel sets in the facing symmetry plane, SI internally."""
from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq

from .ring_radius import A, DRIFT, GAMMA, NORMAL, NU, Resolution, polar, require, within
from .ring_strain import AXES, dot


@dataclass(frozen=True)
class Orders(Resolution):
    angular: int = 128
    digits: int = 14


def contour(section, center, fraction, scale, orders):
    """Invert signed flux using the angularly integrated (Bessel) release field."""
    require(0 < fraction < 1 and scale > 0, 'invalid target or scale')
    require(np.linalg.norm(center - section.origin) <= .04*A, 'origin outside proof')
    if section.paired:
        require(center[0] + 1.40*A < 0, 'search reaches midpoint')
    nodes, weights, unit = polar(orders.radial, orders.angular)
    ray = unit @ section.basis
    offset = nodes @ section.basis

    def cut(level):
        def value(r):
            return section.vorticity(center + ray*r[:, None])[:, 1] / scale

        low = np.full(orders.angular, .30*A)
        high = np.full(orders.angular, 1.40*A)
        require(value(low).min() > level > value(high).max(), 'unbracketed component')
        for _ in range(49):
            mid = (low + high)/2
            inside = value(mid) > level
            low = np.where(inside, mid, low)
            high = np.where(inside, high, mid)
        radius = (low + high)/2
        sizes = np.tile(radius, orders.radial)
        points = center + offset * sizes[:, None]
        return radius, points, weights * sizes**2

    def residual(level):
        _, points, area = cut(level)
        return area @ section.vorticity(points)[:, 1] / GAMMA - fraction

    low, high = residual(.21), residual(.81)
    require(high < 0 < low, 'missing fixed-circulation level')
    level = brentq(residual, .21, .81, xtol=10.**(-orders.digits))
    radius, points, area = cut(level)
    return level*scale, radius, ray, points, area, min(low, -high)


def periodic_derivative(values):
    """Derivative in radians for a smooth closed curve sampled without a seam copy."""
    n = len(values)
    modes = np.fft.fftfreq(n, 1/n)
    return np.fft.ifft(1j*modes[:, None]*np.fft.fft(values, axis=0), axis=0).real


def edge_differences(section, points, velocity, divisor):
    """Independent four-point first and five-point second Cartesian derivatives."""
    h = A/divisor
    omega = section.vorticity(points)
    curl = np.zeros_like(points)
    grad = np.zeros_like(points)
    lap = np.zeros(len(points))
    for i, axis in enumerate(AXES):
        m2, m1, p1, p2 = (section.vorticity(points + j*h*axis) for j in (-2, -1, 1, 2))
        first = (m2 - p2 + 8*(p1 - m1))/(12*h)
        grad[:, i] = first[:, 1]
        lap += (-m2[:, 1] + 16*m1[:, 1] - 30*omega[:, 1] + 16*p1[:, 1] - p2[:, 1])/(12*h*h)
        curl += np.cross(axis, first)
    m2, m1, p1, p2 = (section.velocity(points + j*h*NORMAL)[:, 1] for j in (-2, -1, 1, 2))
    strain = (m2 - p2 + 8*(p1 - m1))/(12*h)
    rate = strain*omega[:, 1] - dot(velocity, grad) + NU*lap
    return omega, curl, grad, rate


def loop_variation(rim, ray, velocity, jac, edge_rate, descent, fixed_rate):
    """Solve the changing level from the derivative of ∮u·dl, then vary area."""
    step = 2*np.pi/len(ray)
    tangent = periodic_derivative(rim)

    def vary(speed):
        displacement = speed[:, None]*ray
        du = np.einsum('pij,pj->pi', jac, displacement)
        flux = dot(du, tangent) + dot(velocity, periodic_derivative(displacement))
        area = np.cross(displacement, tangent) @ NORMAL
        return step*flux.sum(), step*area.sum()

    fixed_level, _ = vary(edge_rate/descent)
    slope, _ = vary(-1/descent)
    require(slope < 0, 'loop insensitive to level')
    change = -(fixed_rate + fixed_level)/slope
    _, area_rate = vary((edge_rate - change)/descent)
    return change, area_rate, slope


def measure(section, center, fraction, scale, orders=Orders()):
    """Compute the integral budget and a separate differential loop budget."""
    level, r, ray, interior, weights, margin = contour(section, center, fraction, scale, orders)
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
    minimum = descent.min()*A/scale
    require(minimum > .02, 'irregular contour')
    coarea = step*r/descent
    slope = -level*coarea.sum()
    condition = -level*slope/GAMMA
    require(condition > .1, 'ill-conditioned flux')
    stretch = weights @ dot(jac[:, 1], omega)
    advection = -weights @ dot(u, grad)
    diffusion = NU*(weights @ lap[:, 1])
    flow = stretch + advection
    area_rate = -(flow + diffusion)/level
    edge_rate = dot(edge_jac[:, 1], edge) - dot(v, gradient) + NU*edge_lap[:, 1]
    level_rate = (coarea @ edge_rate - area_rate)/coarea.sum()

    analytic, curl, fd_grad, fd_rate = edge_differences(section, rim, v, orders.divisor)
    fd_descent = -dot(fd_grad, ray)
    require(fd_descent.min()*A/scale > .02, 'irregular independent contour')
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
    return dict(fraction=fraction, level_s=level, level_rate_s2=level_rate,
                loop_level_rate_s2=alt_level, bracket_margin=margin,
                min_descent_scaled=minimum, condition=condition,
                x_max_mm=1000*rim[:, 0].max(), rim_error=np.max(abs(edge[:, 1]-level))/scale,
                slope_relative=abs(alt_slope/slope-1), edge_error_s=np.max(abs(edge_rate-fd_rate))/level,
                flux=weights @ omega[:, 1], loop=dot(v, dl).sum(),
                stretch=stretch, advection=advection, diffusion=diffusion,
                loop_flow=loop_flow, loop_diffusion=loop_diffusion,
                area_mm2=1e6*surface, loop_area_mm2=1e6*loop_area,
                radius_mm=1000*equivalent, area_rate_mm2_s=1e6*area_rate,
                loop_area_rate_mm2_s=1e6*alt_area, speed_mm_s=1000*area_rate/(2*np.pi*equivalent),
                loop_speed_mm_s=1000*alt_area/(2*np.pi*equivalent),
                drift_mm2_s=1e6*drift, level_drift_s2=level_drift)
