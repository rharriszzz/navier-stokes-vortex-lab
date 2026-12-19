"""R331. Offline midpoint pressure with four analytic water derivatives.

Only the four coefficients change. The inputs and tangent location belong
to the archived solver trace. All quantities use SI units per kg.
"""
from decimal import Decimal as D
from math import isfinite

from .isobar_curvature import Interval, derivatives
from .water_midpoint import Columns
from .water_repacking import Trace, identical


def coefficients(r, t, f):
    """Differentiate p = rho² f_rho and e = f - T f_T for specific f."""
    return Columns(2*r*f[1, 0]+r*r*f[2, 0], r*r*f[1, 1],
                   f[1, 0]-t*f[1, 1], -t*f[0, 2])


def rounded(value):
    """Do not choose a side when the interval spans a rounding boundary."""
    a, b = float(value.lo), float(value.hi)
    identical(a, b)
    return a


def analytic(eos, rho, temp):
    """Return decimal coefficients and their unambiguous binary64 values."""
    if not (D('997.7') <= rho <= D('998.7') and D('291.15') <= temp <= D('295.15')):
        raise ValueError('outside the near-ambient water rectangle')
    r, t = Interval(rho), Interval(temp)
    bounds = coefficients(r, t, derivatives(eos, r, t))
    if min(bounds.pr_t.lo, bounds.pt.lo, bounds.cv.lo) <= 0 or bounds.er_t.hi >= 0:
        raise ValueError('unexpected liquid derivative signs')
    center = Columns(*((v.lo+v.hi)/2 for v in bounds))
    return center, tuple(map(rounded, bounds))


def contract(dr, de, values):
    """Preserve the separate binary64 operations of Liquid.thermo."""
    pr, pt, er, cv = values
    dt = (de-er*dr)/cv
    return dt, pr*dr+pt*dt


def verify_original(trace: Trace, heos):
    """Require the saved location, temperature and pressure, including last bits."""
    r = heos['rho']+.5*trace.dr
    t = 293.15+(trace.de-heos['er']*trace.dr)/(2*heos['cv'])
    dt, p = contract(trace.dr, trace.de, (trace.pr_t, trace.pt, trace.er_t, trace.cv))
    identical((r, t, dt, p), (trace.rho_mid, trace.temp_mid, trace.dtemp, trace.pressure))


def reading(trace: Trace, tangent, located, series, binary):
    """Signed error budget against the ideal tangent on this exact input."""
    dt, p = contract(trace.dr, trace.de, binary)
    x = trace.x
    converted = Columns(*map(D.from_float, binary))
    ideal, actual, analytic_p, rounded_p = (c.pressure(*x)
                                            for c in (tangent, located, series, converted))
    parts = dict(location=actual-ideal, series=analytic_p-actual,
                 coefficients=rounded_p-analytic_p, arithmetic=D.from_float(p)-rounded_p)
    error = D.from_float(p)-ideal
    if not isfinite(dt) or not isfinite(p) or abs(sum(parts.values())-error) >= D('1e-18'):
        raise ValueError('invalid pressure or signed budget')
    if abs(ideal) > D('1e-7') and D.from_float(p)*ideal <= 0:
        raise ValueError('resolved pressure sign')
    result = dict(dtemp=dt, pressure=p, decimal=float(ideal), error=float(error),
                  **{name: float(v) for name, v in parts.items()})
    for name, value, original, exact in zip(Columns._fields, binary, trace.columns, series):
        result[name] = value
        result[name+'_error'] = float(D.from_float(value)-exact)
        result[name+'_original_error'] = float(original-exact)
    return result
