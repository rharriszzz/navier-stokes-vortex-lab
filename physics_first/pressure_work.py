"""R319. Instantaneous inviscid cell powers with unequal face masses.

Arrays are (y, x), positive cuts point right and up. The pressure is absolute.
Keep both energy comparisons on the same R301 mass and momentum equations.
"""
from typing import NamedTuple

import numpy as np

from .cell_energy import incoming, power, share
from .disk_circulation import Edges
from .flux_work import crossing, face_means
from .liquid_imex_2d import gradient


class State(NamedTuple):
    density: np.ndarray
    shifted: np.ndarray
    pressure: np.ndarray
    velocity: Edges
    h: float


class Balance(NamedTuple):
    mass: Edges
    density_rate: np.ndarray
    dual_error: Edges
    momentum_rate: Edges
    kinetic_flux: Edges
    advective_power: np.ndarray
    kinetic: np.ndarray
    advection: np.ndarray
    compression: np.ndarray
    original: np.ndarray
    split: np.ndarray

    def residuals(self):
        """Excess internal power per volume, positive for a gain."""
        return tuple(total-self.kinetic-self.advection-self.compression
                     for total in (self.original, self.split))


def balance(state: State) -> Balance:
    """Differentiate stored cell energy and difference both total fluxes.

    Works on binary floating arrays and on arrays of exact Fractions.
    """
    rho, s, p, velocity, h = state
    fields = (rho, s, p, *velocity)
    if rho.ndim != 2 or not rho.size or any(a.shape != rho.shape for a in fields):
        raise ValueError('inconsistent periodic grids')
    if (not np.isfinite(float(h)) or h <= 0 or np.any(rho <= 0)
            or any(not np.isfinite(np.asarray(a, float)).all() for a in fields)):
        raise ValueError('require finite fields and positive spacing and density')

    mass = Edges(*(r*u for r, u in zip(face_means(rho), velocity)))
    dr = incoming(mass, h)
    # For component i, interpolate each primal mass flux in direction i.
    dual_mass = [face_means(m) for m in mass]
    cuts = [[crossing(f[i], u, 1-j) for j, f in enumerate(dual_mass)]
            for i, u in enumerate(velocity)]
    dual_error = Edges(*(incoming([c.mass for c in row], h)-rate
                         for row, rate in zip(cuts, face_means(dr))))
    adv = Edges(*(incoming([c.momentum for c in row], h) for row in cuts))
    dm = Edges(*(a-gradient(p, 1-i, h) for i, a in enumerate(adv)))
    # Differentiate m²/(2r) before sharing. The cut flux is built separately.
    advective = power(velocity, adv, dr)
    kinetic = power(velocity, dm, dr)
    flux = Edges(*(share([row[j].kinetic for row in cuts]) for j in range(2)))
    internal = Edges(*(m*a for m, a in zip(mass, face_means(s))))
    enthalpy = Edges(*(m*a for m, a in zip(mass, face_means(s+p/rho))))
    pressure = Edges(*(u*a for u, a in zip(velocity, face_means(p))))
    return Balance(mass, dr, dual_error, dm, flux, advective, kinetic,
                   incoming(internal, h), p*incoming(velocity, h),
                   incoming(flux+enthalpy, h), incoming(flux+internal+pressure, h))
