"""R306 instantaneous enstrophy on the isolated R305 patch. SI units throughout."""
from math import pi
from typing import NamedTuple

import numpy as np

from . import disk_circulation as finite
from . import elliptic_torque as ellipse
from .acoustic_initial_state import P0
from .disk_circulation import Edges
from .flux_work import rates
from .isolated_torque import require_margin, stream


def continuum(nu: float) -> tuple[float, float]:
    """Return Z (m²/s²) and its viscous derivative (m²/s³) by radial integration."""
    a, b = ellipse.MAJOR, ellipse.MINOR
    x, y = a**-2, b**-2
    second = (3*x*x + 2*x*y + 3*y*y)/8
    third = (5*x**3 + 3*x*y*(x+y) + 5*y**3)/16
    factor = pi*a*b*ellipse.C**2
    return factor*(3584/195)*second, -nu*factor*(258048/143)*third


def quadrature(nu: float) -> dict:
    """Direct derivatives in the physical principal axes, integrated over the ellipse."""
    a, b = ellipse.MAJOR, ellipse.MINOR
    alpha, beta = a**-2, b**-2
    t, w = np.polynomial.legendre.leggauss(16)
    q = (1+t[:, None])/2
    phi = np.arange(32)*pi/16
    x, y = a*np.sqrt(q)*np.cos(phi), b*np.sqrt(q)*np.sin(phi)
    area = pi*a*b*w[:, None]/64
    # First four q derivatives of the stream function inside its support.
    c, r = ellipse.C, 1-q
    d1, d2, d3, d4 = 8*c*r**7, -56*c*r**6, 336*c*r**5, -1680*c*r**4
    qx, qy = 2*alpha*x, 2*beta*y
    lap = 2*(alpha+beta)
    norm = qx**2 + qy**2
    omega = lap*d1 + norm*d2
    wx = qx*((lap+4*alpha)*d2 + norm*d3)
    wy = qy*((lap+4*beta)*d2 + norm*d3)
    lap_omega = ((lap**2 + 8*(alpha**2+beta**2))*d2
                 + (2*lap*norm + 8*(alpha*qx**2+beta*qy**2))*d3 + norm**2*d4)
    return dict(z=np.sum(area*omega**2)/2, circulation=np.sum(area*omega),
                advection=np.sum(area*omega*d1*(qy*wx-qx*wy)),
                viscous=nu*np.sum(area*omega*lap_omega),
                dissipation=-nu*np.sum(area*(wx**2+wy**2)))


def interior(e: Edges) -> Edges:
    """Crop the unused positive faces only after verifying their values."""
    if np.any(e.x[:, -1]) or np.any(e.y[-1, :]):
        raise ValueError('active discarded face')
    return Edges(e.x[:, :-1], e.y[:-1, :])


def scalar_derivative(e: Edges, rho: float, dm: Edges, dr: Edges) -> float:
    """Complex step of the scalar in momentum/density coordinates, without curl()."""
    delta = 1e-20j
    u, v = ((rho*value + delta*momentum)/(rho + delta*density)
            for value, momentum, density in zip(e, dm, dr))
    # The two h factors in the area cancel the squared inverse edge length.
    loop = (u[:-1, :] + v[:, 1:]) - (u[1:, :] + v[:, :-1])
    return np.sum(loop**2).imag/(2*delta.imag)


class CurlFields(NamedTuple):
    omega: np.ndarray
    advection: np.ndarray
    viscous: np.ndarray
    velocity: Edges
    momentum_rate: Edges
    density_rate: Edges
    stress: Edges


def fields(psi: np.ndarray, rho: float, nu: float, h: float, weight: float) -> CurlFields:
    """Checked finite arrays shared by the integral and local comparisons."""
    faces = stream(psi, h)
    for field in faces:
        require_margin(field, 4)
    state = rates(faces, rho, h, pressure=np.full_like(psi, P0), weight=weight)
    e = interior(faces)
    dm, dr = interior(state.momentum), interior(state.face_density)
    adv = interior(state.acceleration)
    visc = finite.stress(e, h, nu)
    for field in (state.density, *dm, *dr, *adv, *visc):
        require_margin(field, 1)

    omega = finite.curl(e, h)
    da, dv = finite.curl(adv, h), finite.curl(visc, h)
    for field in (omega, da, dv):
        require_margin(field, 1)
    return CurlFields(omega, da, dv, e, dm, dr, visc)


def measure(psi: np.ndarray, rho: float, nu: float, h: float, weight: float) -> dict:
    """Compare changes of the unfiltered corner sum from transport and stress."""
    omega, da, dv, e, dm, dr, visc = fields(psi, rho, nu, h, weight)
    # Finite first differences include every nonzero jump. The h factors cancel.
    dissipation = -nu*sum(np.sum(np.diff(omega, axis=i)**2) for i in (0, 1))
    stress_dm = Edges(*(rho*a for a in visc))
    zero = Edges(*(np.zeros_like(a) for a in dr))
    scalar = dict(advection=scalar_derivative(e, rho, dm, dr),
                  viscous=scalar_derivative(e, rho, stress_dm, zero),
                  total=scalar_derivative(e, rho, dm + stress_dm, dr))
    return dict(z=h*h*np.sum(omega**2)/2, circulation=h*h*omega.sum(),
                circulation_advection=h*h*da.sum(), circulation_viscous=h*h*dv.sum(),
                advection=h*h*np.sum(omega*da), viscous=h*h*np.sum(omega*dv),
                dissipation=dissipation, scalar=scalar)
