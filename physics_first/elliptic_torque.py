"""R305 isolated counterclockwise ellipse at one instant. All quantities in SI."""
from math import cos, pi, radians, sin, sqrt

import numpy as np

from .acoustic_initial_state import P0
from .circular_transfer import F
from .isolated_torque import moment, stream, transport_budget

MAJOR, MINOR = .024, .016
HALF_SIDE = .035
OMEGA = 2*F
C = OMEGA/(16*(MAJOR**-2 + MINOR**-2))
PEAK = 16*C/MINOR*(14/15)**7/sqrt(15)


def angular_momentum(rho: float) -> float:
    """Integral of −2ρψ per depth in kg m/s."""
    return 2*pi*rho*C*MAJOR*MINOR/9


def leading_coefficient(rho: float, weight: float, degrees: float) -> float:
    """Limit of torque per depth divided by h², in N/m²."""
    k = 896*pi*C**2/195
    return (3*rho*weight*MAJOR*MINOR*k/8 * (MAJOR**-2 - MINOR**-2)**2
            * sin(4*radians(degrees)))


def corners(h: float, degrees: float) -> np.ndarray:
    """Stream function at upper right corners. Both center coordinates include zero."""
    half = round(HALF_SIDE/h)
    if not np.isclose(half*h, HALF_SIDE, rtol=1e-14, atol=0):
        raise ValueError('spacing must divide the half side')
    axis = (np.arange(-half, half+1)+.5)*h
    x, y = axis[None, :], axis[:, None]
    c, s = cos(radians(degrees)), sin(radians(degrees))
    q = ((c*x+s*y)/MAJOR)**2 + ((c*y-s*x)/MINOR)**2
    return -C*np.maximum(1-q, 0.)**8


def measure(psi: np.ndarray, rho: float, h: float, weight: float) -> dict:
    """Use face means and the same finite-cut check as the exact R304 examples."""
    e = stream(psi, h)
    origin = (HALF_SIDE, HALF_SIDE)
    row = transport_budget(e, rho, h, weight, pressure=P0, origin=origin, shifted=(0., 0.))
    row['torque_corner_sum'] = row.pop('torque_by_corner').sum()
    row['angular_momentum'] = rho*moment(e, h, origin)
    row['stream_moment'] = -2*rho*h*h*psi.sum()
    return row
