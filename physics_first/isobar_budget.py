"""R321. Necessary periodic energy balance for a translating isobar.

One row repeated in y. Use exact fractions for polynomial data and the
printed water states. All cells have the same volume. No time step or
energy flux model enters the constraint.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import sqrt


@dataclass(frozen=True)
class Constraint:
    mass: tuple[F, ...]      # density rates, kg/m³/s
    demand: tuple[F, ...]    # required internal power densities, W/m³
    weights: tuple[F, ...]   # rho / (dp/de at fixed rho)

    @property
    def defect(self) -> F:
        """Sum over one row, before multiplying by the common cell volume."""
        return sum(self.demand)

    @property
    def signed_peak(self) -> F:
        """Uniform pressure rate minimizing the peak magnitude, in Pa/s."""
        return -self.defect / sum(self.weights)

    @property
    def least_squares(self) -> tuple[F, ...]:
        """Pressure rates of minimum RMS if only the global constraint holds."""
        factor = -self.defect / sum(w*w for w in self.weights)
        return tuple(factor*w for w in self.weights)

    @property
    def rms(self) -> float:
        return sqrt(sum(p*p for p in self.least_squares) / len(self.mass))

    def internal_rates(self, pressure_rates) -> tuple[F, ...]:
        """Invert the local pressure differential for a proposed set of rates."""
        return tuple(d+w*p for d, w, p in
                     zip(self.demand, self.weights, pressure_rates, strict=True))


def constraint(rho, slope, pe, speed: F, h: F) -> Constraint:
    """Centered mass transport at fixed velocity. Slope is d(rho s)/d rho on p."""
    n = len(rho)
    if n < 3 or len(slope) != n or len(pe) != n or h <= 0 or min(rho) <= 0 or min(pe) <= 0:
        raise ValueError('require matching positive states, spacing and pressure response')
    dr = tuple(speed*(rho[i-1]-rho[(i+1) % n])/(2*h) for i in range(n))
    return Constraint(dr, tuple(q*v for q, v in zip(slope, dr)),
                      tuple(r/b for r, b in zip(rho, pe)))


def sensitivity(rho, slope, pe, speed: F, h: F, density_error: F, relative: F):
    """Worst-case lower bounds under independent errors in rho, slope and pe.

    The row is still repeated. Every density rate can move by at most
    |speed| density_error / h. Bound the product error including its cross term.
    """
    c = constraint(rho, slope, pe, speed, h)
    if not 0 <= relative < 1 or not 0 <= density_error < min(rho):
        raise ValueError('invalid perturbation size')
    dr_error = abs(speed)*density_error/h
    uncertainty = sum(abs(q)*(relative*abs(dr)+(1+relative)*dr_error)
                      for q, dr in zip(slope, c.mass))
    remaining = max(F(0), abs(c.defect)-uncertainty)
    upper = [(r+density_error)/(b*(1-relative)) for r, b in zip(rho, pe)]
    return dict(defect_error=uncertainty, peak_lower=remaining/sum(upper),
                rms_lower=sqrt(remaining**2/(len(upper)*sum(w*w for w in upper))))
