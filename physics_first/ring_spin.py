"""Instantaneous mean normal vorticity of a material section at release."""
from dataclasses import dataclass

import numpy as np

from .ring_contour import contour, edge_differences, periodic_derivative
from .ring_radius import A, DRIFT, GAMMA, NORMAL, NU, curl_bessel, require, within
from .ring_strain import dot

# Results use mm for length and s for time. Kernel calls and quadrature use SI.
MM2 = 1e6
FLOORS = dict(area=1e-7, flux=1e-5, level=1e-6, area_rate=1e-4, flux_rate=.005,
              peak=1e-6, peak_rate=.002)


@dataclass(frozen=True)
class Reading:
    """Value with an absolute numerical sensitivity, allowing shared inputs."""
    value: float
    error: float

    def __post_init__(self):
        require(np.isfinite([self.value, self.error]).all() and self.error >= 0,
                'invalid reading')

    def __neg__(self):
        return Reading(-self.value, self.error)

    def __add__(self, other):
        return Reading(self.value + other.value, self.error + other.error)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        return Reading(self.value*other.value, abs(self.value)*other.error
                       + abs(other.value)*self.error + self.error*other.error)

    def __truediv__(self, other):
        lower = other.value - other.error
        require(lower > 0, 'unresolved denominator')
        ratio = self.value/other.value
        return Reading(ratio, (self.error + abs(ratio)*other.error)/lower)


def moving_loop(velocity, jac, omega, curl, dl):
    """Move the evaluation points and oriented line elements at fluid speed."""
    step = 2*np.pi/len(dl)
    advective = np.einsum('pij,pj->pi', jac, velocity)
    euler = dot(np.cross(velocity, omega), dl).sum()
    displacement = dot(advective, dl).sum()
    element = step*dot(velocity, periodic_derivative(velocity)).sum()
    viscous = -NU*dot(curl, dl).sum()
    area_rate = (np.cross(velocity, dl) @ NORMAL).sum()
    return np.array([area_rate, euler, displacement, element, viscous])*MM2


def interior(weights, jac, omega, lap):
    """Differentiate the weighted mean including each parcel's changing area."""
    w = omega[:, 1]
    div = jac[:, 0, 0] + jac[:, 2, 2]
    stretching = dot(jac[:, 1], omega)
    diffusion = NU*lap[:, 1]
    area = weights.sum()
    flux = weights @ w
    require(area > 0 and w.min() > 0, 'lost positive component')
    mean_rate = weights @ (stretching + diffusion + (w - flux/area)*div) / flux
    return dict(area=MM2*area, flux=MM2*flux, flux_rate=MM2*(weights @ diffusion),
                stretch=MM2*(weights @ stretching), weight=MM2*(weights @ (w*div)),
                interior_area_rate=MM2*(weights @ div), interior_mean=mean_rate)


def measure(section, center, fraction, scale, orders):
    level, r, ray, points, weights, margin = contour(section, center, fraction, scale, orders)
    rim = center + r[:, None]*ray
    dl = 2*np.pi/len(r)*periodic_derivative(rim)
    u, jac, omega, lap, _ = section.state(points)
    v, jac_edge, edge, _, gradient = section.state(rim)
    within(np.r_[u[:, 1], v[:, 1]], 1e-12, 'normal velocity')
    within(np.vstack((omega, edge))[:, [0, 2]], 1e-10, 'section vorticity')
    within(np.trace(np.vstack((jac, jac_edge)), axis1=1, axis2=2), 1e-10, 'divergence')
    descent = -dot(gradient, ray)
    minimum = descent.min()*A/scale
    require(minimum > .02, 'lost radial descent')
    condition = level**2*2*np.pi*np.mean(r/descent)/GAMMA
    require(condition > .1, 'ill-conditioned flux')
    row = interior(weights, jac, omega, lap)

    # The Bessel expression supplies an independent spatial curl on the loop.
    field = section.vorticity(rim)
    curl = curl_bessel(section, rim, orders.divisor)
    loop = moving_loop(v, jac_edge, field, curl, dl)
    shifted = moving_loop(v + DRIFT, jac_edge, field, curl, dl)
    area_rate, euler, displacement, element, viscous = loop
    loop_area = .5*MM2*(np.cross(rim-center, dl) @ NORMAL).sum()
    loop_flux = MM2*dot(v, dl).sum()
    row.update(level=level, margin=margin, descent=minimum, condition=condition,
               rim_error=np.max(abs(edge[:, 1]-level))/scale,
               loop_area=loop_area, loop_flux=loop_flux, area_rate=area_rate,
               euler=euler, displacement=displacement, element=element,
               loop_viscous=viscous, loop_rate=loop[1:].sum(),
               drift_area_rate=abs(shifted[0]-area_rate),
               drift_flux_rate=abs(shifted[1:].sum()-loop[1:].sum()),
               drift_flux=MM2*abs(dot(v+DRIFT, dl).sum()-dot(v, dl).sum()))
    row['mean'] = row['flux_rate']/row['flux'] - area_rate/row['area']
    row['loop_mean'] = row['loop_rate']/loop_flux - area_rate/loop_area
    return row


def peak_budget(section, divisor):
    """Material tendency at the maximum. Zero advection in the FD call gives D_t w."""
    p = section.peak()[None]
    _, jac, omega, lap, grad = section.state(p)
    within(A*grad/omega[0, 1], 1e-9, 'peak gradient')
    analytic, _, _, fd = edge_differences(section, p, np.zeros_like(p), divisor)
    h = A/divisor
    left2, left, right, right2 = (section.velocity(p + i*h*NORMAL)[0, 1]
                                  for i in (-2, -1, 1, 2))
    fd_stretch = analytic[0, 1]*(left2-right2+8*(right-left))/(12*h)
    stretch = dot(jac[:, 1], omega)[0]
    viscous = NU*lap[0, 1]
    return dict(peak=omega[0, 1], peak_rate=stretch + viscous,
                peak_stretch=stretch, peak_viscous=viscous,
                fd_peak=analytic[0, 1], fd_peak_rate=fd[0],
                fd_peak_stretch=fd_stretch, fd_peak_viscous=fd[0]-fd_stretch)


def discrepancies(row, fraction):
    """Absolute charges. An incorrect inviscid term cannot mask a viscous error."""
    within(row['rim_error'], 1e-10, 'level residual')
    target = fraction*GAMMA*MM2
    within(np.array([row['flux'], row['loop_flux']])-target, 1e-9*GAMMA*MM2, 'target')
    within(row['loop_flux']-row['flux'], 1e-9*GAMMA*MM2, 'Stokes')
    within(row['drift_area_rate'], 1e-8, 'area drift')
    within(row['drift_flux_rate'], 1e-6, 'circulation rate drift')
    within(row['drift_flux'], FLOORS['flux'], 'circulation drift')
    within(row['loop_area']-row['area'], 1e-9, 'area')
    within([row[name]-row['mean'] for name in ('interior_mean', 'loop_mean')],
           5e-5, 'mean check')
    charges = dict(area=abs(row['area']-row['loop_area']),
                   flux=abs(row['flux']-row['loop_flux'])+abs(row['flux']-target),
                   level=row['rim_error']*GAMMA/(np.pi*A*A),
                   area_rate=abs(row['area_rate']-row['interior_area_rate']),
                   flux_rate=abs(row['stretch']+row['weight'])
                   + abs(row['euler']+row['displacement']) + abs(row['element'])
                   + abs(row['flux_rate']-row['loop_viscous']))
    if 'peak' in row:
        exact = row['peak_rate']/row['peak']
        fd = row['fd_peak_rate']/row['fd_peak']
        within(fd-exact, 1e-5, 'peak rate')
        charges.update(peak=abs(row['peak']-row['fd_peak']),
                       peak_rate=abs(row['peak_stretch']-row['fd_peak_stretch'])
                       + abs(row['peak_viscous']-row['fd_peak_viscous']))
    for key, value in charges.items():
        within(value, FLOORS[key], 'independent '+key)
    return charges
