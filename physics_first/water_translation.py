"""R320. Initial pressure rates of a translating isobar. No time update.

Fields use SI units and [y, x] indexing. A pressure rate is positive for
rising pressure. The three energy rules share the staggered kinetic flux.
"""
from fractions import Fraction
from typing import NamedTuple

import numpy as np

from .cell_energy import incoming
from .disk_circulation import Edges
from .flux_work import face_means
from .pressure_work import Balance, State, balance


class Isobar(NamedTuple):
    rho: np.ndarray
    s: np.ndarray       # specific energy minus a constant datum
    pr: np.ndarray      # dp/d(rho) at fixed specific energy
    pe: np.ndarray      # dp/de at fixed density
    slope: np.ndarray   # d(rho s)/d(rho) at fixed pressure

    def shifted(self, delta):
        return self._replace(s=self.s+delta, slope=self.slope+delta)


class Rates(NamedTuple):
    original: np.ndarray   # m B(s+p/rho)
    specific: np.ndarray   # m B(s) + w p
    volume: np.ndarray     # w B(rho s) + w p


class Terms(NamedTuple):
    curvature: np.ndarray
    interpolation: np.ndarray
    pressure: np.ndarray

    def rates(self):
        specific = self.curvature+self.interpolation
        return Rates(specific+self.pressure, specific, self.curvature)


class Result(NamedTuple):
    flow: State
    budget: Balance
    total: Rates
    dp: Rates


def evaluate(a: Isobar, p, speeds, h) -> Result:
    """Apply the EOS differential to the conservative rates of each rule."""
    if (a.rho.ndim != 2 or len(speeds) != 2 or p <= 0 or np.any(a.pe <= 0)
            or any(v.shape != a.rho.shape or not np.isfinite(v.astype(float)).all()
                   for v in a)):
        raise ValueError('invalid isobar')
    # Arithmetic means on object arrays of Python ints would use float division.
    if a.rho.dtype == object:
        p = Fraction(p)
    velocity = Edges(*(np.full_like(a.rho, w) for w in speeds))
    flow = State(a.rho, a.s, np.full_like(a.rho, p), velocity, h)
    b = balance(flow)
    cuts = Edges(*(c+w*i+w*p for c, w, i in zip(
        b.kinetic_flux, velocity, face_means(a.rho*a.s))))
    total = Rates(b.original, b.split, incoming(cuts, h))
    dr = b.density_rate
    dp = Rates(*(a.pr*dr + a.pe*((rate-b.kinetic-a.s*dr)/a.rho) for rate in total))
    return Result(flow, b, total, dp)


def departures(a: Isobar, p, speeds, h) -> Terms:
    """Independent neighbor formula without kinetic energy or flux sums.

    Each neighbor's departure from the central tangent is
    I_neighbor - I - slope * delta_rho. Keep the face differences separate
    so that the much smaller pressure contribution is directly measurable.
    """
    rho, s, _, pe, slope = a
    curve, interp, work = (np.zeros_like(rho) for _ in range(3))
    for ax, w in zip((1, 0), speeds):
        for sign in (-1, 1):
            indices = (np.arange(rho.shape[ax])+sign) % rho.shape[ax]
            r = rho.take(indices, axis=ax)
            dr, ds = r-rho, s.take(indices, axis=ax)-s
            curve -= sign*w*(r*ds-(slope-s)*dr)/2
            interp += sign*w*dr*ds/4
            work -= sign*w*p*dr*dr/(4*r*rho)
    return Terms(*(v*pe/(rho*h) for v in (curve, interp, work)))
