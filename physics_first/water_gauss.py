"""R334. Two solved liquid states for an offline pressure increment in Pa."""
from decimal import Decimal as D, localcontext
from typing import NamedTuple

from . import water_averages as avg, water_midpoint as mid
from .isobar_curvature import Interval, Series, ZERO
from .smooth_isobar import midpoint
from .water_isobar import AMBIENT


def nodes() -> tuple[D, D]:
    """Compute in the active precision, including on the 72-digit repeat."""
    d = 1/(2*D(3).sqrt())
    return D('.5')-d, D('.5')+d


class Sample(NamedTuple):
    s: D
    rho: D
    temp: D
    bias: D
    residual: D
    slopes: mid.Columns
    differential: D


def sample(eos, rho0: D, e0: D, ambient: mid.Columns, a: D, b: D,
           s: D, step: D) -> Sample:
    """Solve the energy constraint at s, keeping the full (a,b) for P'(s)."""
    if not 0 < s < 1:
        raise ValueError('interior sample required')
    r = rho0+s*a
    guess = AMBIENT+s*ambient.temperature(a, b)
    bias, temp, residual = avg.invert(eos, (r, r*(s*b)), e0, guess)
    j = mid.columns(eos, r, temp, step)
    return Sample(s, r, temp, bias, residual, j, j.pressure(a, b))


def pressure(left: Sample, right: Sample) -> D:
    return (left.differential+right.differential)/2


def ambient_series(eos, rho0: D) -> tuple[dict, dict]:
    """Taylor coefficients in density and temperature through degree five.

    Expand the same reduced-coordinate differences as Helmholtz.pressure_energy
    before solving for the temperature series. No quadrature samples enter.
    """
    with localcontext() as ctx:
        ctx.prec = 72
        r = Series({ZERO: Interval(rho0), (1, 0): Interval(1)})
        t = Series({ZERO: Interval(AMBIENT), (0, 1): Interval(1)})
        d, tau = r*(Interval(1)/eos.rc), eos.tc/t
        h = D('1e-13')
        ad = (eos.alpha(d+h, tau)-eos.alpha(d-h, tau))*(1/(2*h))
        at = (eos.alpha(d, tau+h)-eos.alpha(d, tau-h))*(1/(2*h))
        p, e = r*eos.R*t*d*ad, at*(eos.R*eos.tc)
        return tuple({key: midpoint(v) for key, v in f.terms.items()} for f in (p, e))


def leading(p: dict, e: dict, a: D, b: D) -> tuple[D, D]:
    """Return the coefficients of ε³ in H−F and ε⁵ in G−F.

    Substitute x = a ε, y = T(ε)−T(0) in the two Taylor polynomials.
    At degree m the unknown y[m] enters energy only through c_v y[m].
    """
    y = [D(0)]*6

    def coefficient(f, m):
        # powers[j][k] is [ε^k] y^j. There is no constant temperature change.
        powers = [[D(1)]+[D(0)]*m]
        for j in range(1, m+1):
            powers.append([sum(y[i]*powers[j-1][k-i] for i in range(1, k+1))
                           for k in range(m+1)])
        return sum(c*(a**i if i else 1)*powers[j][m-i]
                   for (i, j), c in f.items() if 0 < i+j <= m)

    for m in range(1, 6):
        y[m] = ((b if m == 1 else 0)-coefficient(e, m))/e[0, 1]
    return -coefficient(p, 3)/4, -coefficient(p, 5)/36
