"""R327. Two centered energy fluxes on the same translating cell averages.

Use SI units and Decimal arrays. Phase k represents (i + 2j) mod n.
Every rate error is numerical minus exact at one instant.
"""
import numpy as np

from .water_averages import LENGTH, PI, SPEEDS, Square


def specific(means: np.ndarray) -> Square:
    """Transport the mean of the adjacent specific energies with the mass.

    Like R325, store positive face values before multiplication by speed.
    The scalar columns are density and shifted energy per volume.
    """
    if means.ndim != 2 or means.shape[1] != 2 or np.any(means[:, 0] <= 0):
        raise ValueError('expected (R, J) columns with R positive')
    rho, energy = means.T
    s = energy/rho

    def face(step):
        mass = (rho+np.roll(rho, -step))/2
        return np.column_stack((mass, mass*(s+np.roll(s, -step))/2))

    return Square(means, face(1), face(2))


def errors(means, exact, numerical, a, b):
    """Return directional rate errors, with shape (2,n) for each field.

    a and b differentiate pressure with respect to R and J at the mean.
    The W/kg field follows the quotient J/R, independent of the datum.
    """
    dr, power = (numerical-exact).transpose(2, 0, 1)
    r, energy = means.T
    return dict(mass=dr, power=power, per_kg=(power-energy/r*dr)/r,
                density_term=a*dr, energy_term=b*power, pressure=a*dr+b*power)


def leading(n, third, product_slope, a, b):
    """Directional predictions from point values, scaled by the spacing.

    third has columns r''' and I''' in phase. product_slope is (r' s')'.
    The change is specific minus volume. Use point sensitivities here only.
    """
    h = LENGTH/n
    scale = np.array([h**2*w*(2*PI*m/LENGTH)**3 for m, w in enumerate(SPEEDS, 1)])
    mass, power = (-scale[:, None]*row/6 for row in third.T)
    change = scale[:, None]*product_slope/4
    pressure = a*mass+b*power
    return dict(volume_power=power, specific_power=power+change, change_power=change,
                volume_pressure=pressure, specific_pressure=pressure+b*change,
                change_pressure=b*change)


def cancellation(density, volume, specific):
    """Decompose the mean square change in added pressure rate in (Pa/s)².

    Differences of squares use products before summation. The two large
    terms can have opposite signs. Keep decimal precision through the sum.
    """
    delta = specific-volume

    def mean(x):
        return sum(x)/len(x)

    return dict(energy=mean((specific+volume)*delta),
                cross=2*mean(density*delta),
                total=mean((density+specific)**2-(density+volume)**2))
