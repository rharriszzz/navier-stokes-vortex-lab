"""R294 and R302 inviscid transport at one instant of uniform density.

Each momentum volume is centered on a positive cell face. Fields are indexed
by (y, x). No EOS evaluation, pressure solve or time integration is needed.
"""
from fractions import Fraction
from typing import NamedTuple

import numpy as np

from .disk_circulation import Edges
from .liquid_imex_2d import divergence, next_cell, prev_cell

TWO_INTERVAL = Fraction(-1, 6)


class Rates(NamedTuple):
    density: np.ndarray
    face_density: Edges
    momentum: Edges
    acceleration: Edges


def face_means(a: np.ndarray) -> Edges:
    """Average to positive x and y faces, preserving rational test data."""
    return Edges(*((a + next_cell(a, axis))/2 for axis in (1, 0)))


class Crossing(NamedTuple):
    mass: np.ndarray
    momentum: np.ndarray
    kinetic: np.ndarray


def crossing(f: np.ndarray, u: np.ndarray, axis: int, weight=0) -> Crossing:
    """Fluxes through cut k from short links and both long links crossing it."""
    right = next_cell(u, axis)
    if not weight:
        return Crossing(f, f*((u+right)/2), f*u*right/2)
    if f.dtype != object:
        weight = float(weight)
    long = weight*(f+next_cell(f, axis))/2
    incoming = prev_cell(long, axis)
    short = f-incoming-long
    left, far = prev_cell(u, axis), next_cell(right, axis)
    return Crossing(short+incoming+long,
                    (short*(u+right) + incoming*(left+right) + long*(u+far))/2,
                    (short*u*right + incoming*left*right + long*u*far)/2)


def fluxes(e: Edges, rho: float, *, weight=0):
    """Return primal mass and, per momentum component, dual mass and momentum."""
    mass = Edges(*(rho*u for u in e))
    dual = []
    for i, u in enumerate(e):
        axis = 1-i
        cuts = [crossing((m + next_cell(m, axis))/2, u, j, weight)
                for m, j in zip(mass, (1, 0))]
        dual.append((Edges(*(c.mass for c in cuts)), Edges(*(c.momentum for c in cuts))))
    return mass, dual


def rates(e: Edges, rho: float, h: float, pressure=None, *, weight=0) -> Rates:
    """Differentiate m_i = r_i e_i using the interpolated primal mass rate."""
    mass, dual = fluxes(e, rho, weight=weight)
    dr = -divergence(*mass, h, h)
    face_dr = face_means(dr)
    dm = Edges(*(-divergence(*flux, h, h) for _, flux in dual))
    if pressure is not None:
        dm = Edges(*(m - (next_cell(pressure, 1-i)-pressure)/h for i, m in enumerate(dm)))
    acc = Edges(*((m-u*r)/rho for m, u, r in zip(dm, e, face_dr)))
    return Rates(dr, face_dr, dm, acc)


def power(e: Edges, result: Rates, h: float):
    """Integrated kinetic power in density and momentum coordinates."""
    density = -h*h*sum(np.sum(u*u*r) for u, r in zip(e, result.face_density))/2
    momentum = h*h*e.dot(result.momentum)
    return dict(momentum=momentum, density=density, net=momentum+density)


def leading_error(n: int, mode, amplitude: float) -> tuple[Edges, np.ndarray]:
    """Leading signed shear errors at the two face phases and the corner phase."""
    k = 2*np.pi*np.hypot(*mode)
    a, b = np.array(mode)*(2*np.pi/k)
    scale = -k*(k/n)**2*a*b*(b*b-a*a)
    j, i = np.indices((n, n))
    phase = 2*np.pi/n*((mode[0]*i+mode[1]*j) % n)

    def terms(x):
        f = np.sin(x) + amplitude*np.sin(2*x)
        d = np.cos(x) + 2*amplitude*np.cos(2*x)
        dd = -np.sin(x) - 4*amplitude*np.sin(2*x)
        d3 = -np.cos(x) - 8*amplitude*np.cos(2*x)
        d4 = np.sin(x) + 16*amplitude*np.sin(2*x)
        return (2*d*dd+f*d3)/6, (2*dd*dd+3*d*d3+f*d4)/6

    acc = Edges(*(scale*t*terms(phase+np.pi*m/n)[0] for t, m in zip((-b, a), mode)))
    return acc, k*scale*terms(phase+np.pi*sum(mode)/n)[1]
