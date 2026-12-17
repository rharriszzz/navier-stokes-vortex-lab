"""Static Cartesian interior operator for R297, in SI units.

Rows increase with y. On an m by n vertex lattice, Edges holds rightward
(m, n-1) and upward (m-1, n) components. Cell arrays have shape (m-1, n-1).
Finite-array transposes close the algebra without a periodic seam. Only
interior stencils are used for physical measurements. There is no wall.
"""
from typing import NamedTuple

import numpy as np


class Edges(NamedTuple):
    x: np.ndarray
    y: np.ndarray

    def __add__(self, other):
        return Edges(self.x + other.x, self.y + other.y)

    def dot(self, other):
        return np.sum(self.x*other.x) + np.sum(self.y*other.y)


def _pad(a, axis):
    return np.pad(a, ((1, 1), (0, 0)) if axis == 0 else ((0, 0), (1, 1)))


def _mean(a, axis):
    if axis == 0:
        return (a[:-1] + a[1:])/2
    return (a[:, :-1] + a[:, 1:])/2


def _scatter(a, axis):
    """Transpose of adjacent-pair averaging, including the two outer halves."""
    return _mean(_pad(a, axis), axis)


def gradient(p, h):
    return Edges(np.diff(p, axis=1)/h, np.diff(p, axis=0)/h)


def divergence(e, h):
    return (np.diff(_pad(e.x, 1), axis=1) + np.diff(_pad(e.y, 0), axis=0))/h


def curl(e, h):
    """Counterclockwise circulation per area."""
    return (np.diff(e.y, axis=1) - np.diff(e.x, axis=0))/h


def kinetic(e):
    """Specific kinetic energy on vertices, split equally between endpoints."""
    return (_scatter(e.x**2, 1) + _scatter(e.y**2, 0))/2


def rotational(e, q):
    """Apply the skew map A.T (q V, -q U) for a given cell vorticity q."""
    return Edges(_scatter(q*_mean(e.y, 1), 0), -_scatter(q*_mean(e.x, 0), 1))


def stress(e, h, nu):
    """Constant-viscosity acceleration nu*(4/3 grad div - curl.T curl)."""
    bulk = gradient(divergence(e, h), h)
    q = curl(e, h)
    return Edges(nu*(4/3*bulk.x - np.diff(_pad(q, 0), axis=0)/h),
                 nu*(4/3*bulk.y + np.diff(_pad(q, 1), axis=1)/h))


def forces(e, potential, h, nu):
    """Return pressure, advection and viscous accelerations at fixed density."""
    return (gradient(-potential, h),
            gradient(-kinetic(e), h) + rotational(e, curl(e, h)),
            stress(e, h, nu))


def transverse(e):
    """Other component at each edge for radial diagnostics only, interior only."""
    return Edges(_scatter(_mean(e.y, 1), 0), _scatter(_mean(e.x, 0), 1))
