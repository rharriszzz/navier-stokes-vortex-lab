"""R326. Centered volume flux versus translation at the same water cell means.

The rows are phases k = (i+2j) mod n. State columns are mean density R and
shifted internal energy per volume J. Use a 56-digit Decimal context.
"""
import numpy as np

from .smooth_isobar import curve
from .water_averages import (LENGTH, PI, SPEEDS, Square, cosine, jet,
                             pressure_rate, sine)
from .water_isobar import AMBIENT


def centered(means: np.ndarray) -> Square:
    """Positive faces shared with the right and upper neighbors."""
    if means.ndim != 2 or means.shape[1] != 2:
        raise ValueError('expected two scalars per phase')
    right = (means+np.roll(means, -1, axis=0))/2
    top = (means+np.roll(means, -2, axis=0))/2
    return Square(means, right, top)


def shift_energy(pairs: np.ndarray, shift: int) -> np.ndarray:
    """Change the specific energy datum consistently for states or rates."""
    moved = pairs.copy()
    moved[..., 1] += shift*pairs[..., 0]
    return moved


def sensitivities(means, pr, pe):
    """Pressure derivatives at fixed J and fixed R, respectively."""
    r, energy = means.T
    return pr-pe*energy/r**2, pe/r


def budget(means, exact, numerical, pr, pe):
    """Apply one pressure differential to each rate pair before taking norms.

    exact and numerical have shape (direction, phase, scalar). The last
    two terms split transport at fixed J and at fixed R in this datum.
    """
    def project(rates):
        return pressure_rate(means.T, rates.T, pr, pe)

    error = numerical-exact
    dr, power = error.sum(axis=0).T
    a, b = sensitivities(means, pr, pe)
    return dict(reference=project(exact.sum(axis=0)),
                centered=project(numerical.sum(axis=0)),
                transport=project(error.sum(axis=0)),
                reference_x=project(exact[0]), reference_y=project(exact[1]),
                centered_x=project(numerical[0]), centered_y=project(numerical[1]),
                transport_x=project(error[0]), transport_y=project(error[1]),
                density=a*dr, energy=b*power)


def third_pressure(eos, turns, rho):
    """Project the point state's third phase derivative onto pressure.

    This is Dp applied to (r''', I'''), distinct from differentiating
    the constant physical pressure three times. The r''' terms cancel.
    """
    temp = AMBIENT+2*cosine(turns)
    _, pe, f = jet(eos, rho, temp)
    a, b, g2, g3 = curve(rho, temp, f)
    dr = -2*sine(turns)/a
    ddr = (-2*cosine(turns)-b*dr**2)/a
    return pe/rho*(3*g2*dr*ddr+g3*dr**3)


def leading(third: np.ndarray, reference: np.ndarray):
    """Leading pressure rates in Pa/s. The reference already includes h²."""
    n = len(reference)
    h = LENGTH/n
    x, y = (-h**2*w*(2*PI*m/LENGTH)**3*third/6 for m, w in enumerate(SPEEDS, 1))
    return dict(reference=reference, transport_x=x, transport_y=y,
                transport=x+y, centered=reference+x+y)
