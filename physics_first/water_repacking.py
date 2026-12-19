"""R330. Trace R293 pressure arithmetic and split a signed change in Pa.

Every float in a trace is a solver binary64. Convert the float itself, without
string formatting, before forming products in the caller's Decimal context.
"""
from decimal import Decimal as D
from typing import NamedTuple

import CoolProp.CoolProp as CP
import numpy as np

from .liquid_imex import Liquid, T0
from .water_midpoint import Columns
from .water_midpoint_check import liquid_derivatives


class Trace(NamedTuple):
    dr: float
    de: float
    rho_mid: float
    temp_mid: float
    pr_t: float
    pt: float
    er_t: float
    cv: float
    native_pr_e: float
    native_pe: float
    dtemp: float
    pressure: float

    @property
    def x(self):
        return D.from_float(self.dr), D.from_float(self.de)

    @property
    def columns(self):
        return Columns(*map(D.from_float, (self.pr_t, self.pt, self.er_t, self.cv)))

    @property
    def native(self):
        return self.native_pr_e*self.dr + self.native_pe*self.de

    @property
    def rounding(self):
        return D.from_float(self.pressure)-self.columns.pressure(*self.x)


def identical(a, b):
    """The order, reflection and scalar checks require bitwise equality."""
    x, y = (np.asarray(v, dtype=np.float64) for v in (a, b))
    if x.shape != y.shape or not np.isfinite(x).all() or x.tobytes() != y.tobytes():
        raise ValueError('nonfinite or different binary64 readings')


def trace(dr, de):
    """Rebuild one contraction with scalar operations on a fresh liquid."""
    dr, de = float(dr), float(de)
    water = Liquid()
    r = water.rho+dr/2
    t = T0+(de-water.er*dr)/(2*water.cv)
    s = water.state
    pr, pe = liquid_derivatives(s, CP.DmassT_INPUTS, r, t)
    er = s.first_partial_deriv(CP.iUmass, CP.iDmass, CP.iT)
    cv = s.cvmass()
    pr_t = s.first_partial_deriv(CP.iP, CP.iDmass, CP.iT)
    pt = s.first_partial_deriv(CP.iP, CP.iT, CP.iDmass)
    if min(pr_t, pt, pr, pe) <= 0:
        raise ValueError('expected positive liquid pressure derivatives')
    dt = (de-er*dr)/cv
    p = pr_t*dr+pt*dt
    result = Trace(dr, de, r, t, pr_t, pt, er, cv, pr, pe, dt, p)
    # A fresh one-element production call has no preceding phase or other route.
    single = Liquid().thermo(np.array([dr]), np.array([de]))
    identical((p, dt), (single[0][0], single[1][0]))
    return result


def batches(water, direct, packed):
    """Use R329 call order, then reverse both route and phase on another state."""
    first = [water.thermo(*pair) for pair in (direct, packed)]
    fresh = Liquid()
    for (dr, de), results in zip((packed, direct), reversed(first)):
        reverse = fresh.thermo(dr[::-1], de[::-1])
        for value, other in zip(results, reverse):
            identical(value, other[::-1])
            identical(value, value[(-np.arange(len(value))) % len(value)])
    return first


class Reading(NamedTuple):
    binary: Trace
    tangent: Columns       # C, decimal at the decimal tangent
    located: Columns       # G, decimal at the actual binary location

    def levels(self):
        x = self.binary.x
        c = self.tangent.pressure(*x)
        g = self.located.pressure(*x)
        h = self.binary.columns.pressure(*x)
        return dict(decimal=c, location=g-c, evaluation=h-g,
                    arithmetic=self.binary.rounding)


def budget(direct, packed):
    """First change the inputs under the direct decimal differential."""
    a, b = direct.binary.x
    r, e = packed.binary.x
    c = direct.tangent
    before, after = direct.levels(), packed.levels()
    return dict(density=c.pr_e*(r-a), energy=c.pe*(e-b),
                smooth=packed.tangent.pressure(r, e)-c.pressure(r, e),
                **{k: after[k]-before[k] for k in ('location', 'evaluation', 'arithmetic')})


def substitutions(direct, packed):
    """Second budget, replacing each of the four measured derivative values."""
    old, new = direct.columns, packed.columns
    a, b = direct.x
    r, e = packed.x
    parts = dict(density=old.pr_e*(r-a), energy=old.pe*(e-b))
    for name, value in new._asdict().items():
        changed = old._replace(**{name: value})
        parts[name] = changed.pressure(r, e)-old.pressure(r, e)
        old = changed
    parts['arithmetic'] = packed.rounding-direct.rounding
    return parts
