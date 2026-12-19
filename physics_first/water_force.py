"""R328. Pressure-only acceleration on the translating R325 water means.

At center (i,j) the index k = (i+2j) mod n. Positive x and y faces have
phase coordinates k+1/2 and k+1. The northeast corner has phase k+3/2.
The caller supplies the Decimal context. All mechanical fields are in SI.
"""
from decimal import Decimal as D

import numpy as np

from .water_averages import LENGTH, PI, cosine, sine


def loop(x, y, h):
    """Counterclockwise line sum from the lower left cell center."""
    return h*(x + np.roll(y, -1) - np.roll(x, -2) - y)


def measure(rho: np.ndarray, pressure: np.ndarray, h: D) -> dict:
    """Use positive face differences, with pressure in Pa and density in kg/m³."""
    if rho.ndim != 1 or rho.shape != pressure.shape or len(rho) < 4:
        raise ValueError('expected paired phase profiles')
    if h <= 0 or min(rho) <= 0:
        raise ValueError('positive spacing and density required')
    fields = {}
    for m, axis in enumerate(('x', 'y'), 1):
        density = (rho + np.roll(rho, -m))/2
        force = (pressure - np.roll(pressure, -m))/h
        fields['rho_'+axis] = density
        fields['force_'+axis] = force
        fields['accel_'+axis] = force/density
    fields['force_loop'] = loop(fields['force_x'], fields['force_y'], h)
    fields['circulation'] = loop(fields['accel_x'], fields['accel_y'], h)
    fields['curl'] = fields['circulation']/h**2
    return fields


def phase_derivatives(modes: np.ndarray, n: int) -> np.ndarray:
    """Evaluate paired cosine series and three phase derivatives every half phase.

    Columns of modes are point density r and the leading bias coefficient b.
    The output is indexed by twice the phase index, derivative and column.
    """
    c = np.array([cosine(D(k)/(2*n)) for k in range(2*n)])
    s = np.array([sine(D(k)/(2*n)) for k in range(2*n)])
    j = np.arange(len(modes), dtype=object)
    # Differentiate the cosine series before sampling the shifted lattices.
    first = -j[:, None]*modes
    second = j[:, None]*first
    third = -j[:, None]*second
    values = []
    for k in range(2*n):
        indices = k*np.arange(len(j)) % (2*n)
        values.append((c[indices] @ modes, s[indices] @ first,
                       c[indices] @ second, s[indices] @ third))
    return np.array(values)


def leading(samples: np.ndarray) -> dict:
    """Leading face force, acceleration and circulation rate on distinct lattices."""
    n = len(samples)//2
    t = 2*PI/n
    fields = {}
    for m, axis in enumerate(('x', 'y'), 1):
        face = np.roll(samples, -m, axis=0)[::2]
        force = -m*(2*PI/LENGTH)*t**2*face[:, 1, 1]
        fields['force_'+axis] = force
        fields['accel_'+axis] = force/face[:, 0, 0]

    # Each edge approximates -integral dP/R. Differentiating the cubic
    # edge error at the loop center cancels both products in r' r'' b'.
    center = np.roll(samples, -3, axis=0)[::2]
    r, dr, _, d3r = center[:, :, 0].T
    _, db, d2b, d3b = center[:, :, 1].T
    derivative = ((db*d3r-d3b*dr)/r**2 + 3*d2b*dr**2/r**3 - 3*db*dr**3/r**4)
    fields['circulation'] = t**6*derivative/2
    fields['curl'] = fields['circulation']/(LENGTH/n)**2
    return fields
