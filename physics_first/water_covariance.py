"""R335. Estimate mean pressure minus pressure at the mean state of a square.

Use Decimal in the caller's context. Each input is (kg/m³, J/m³), with
internal energy relative to the supplied specific energy datum in J/kg.
No wave geometry, pressure reference or point data enter the estimate.
"""
from decimal import Decimal as D
from typing import NamedTuple

from .liquid_helmholtz_check import root
from .water_attribution import Curvature, partials
from .water_averages import jet
from .water_derivatives import coefficients
from .water_midpoint import Columns

Mean = tuple[D, D]


class Hessian(NamedTuple):
    """Pressure Hessian in density and shifted internal energy per volume."""
    rr: D
    rj: D
    jj: D

    def terms(self, a: D, b: D) -> tuple[D, D, D]:
        return self.rr*a*a, 2*self.rj*a*b, self.jj*b*b


def transform(mean: Mean, slopes: Columns, p: Curvature, e: Curvature) -> Hessian:
    """Pull back D²p − p_J D²J from (R,T) to (R,J), with J = R(e−datum)."""
    r, j = mean
    if min(r, slopes.cv, slopes.pr_t) <= 0:
        raise ValueError('positive density, heat capacity and stiffness required')
    jt = r*slopes.cv
    tr = -(j/r+r*slopes.er_t)/jt  # T_R at fixed J
    pj = slopes.pt/jt
    rr = p.rr-pj*(2*slopes.er_t+r*e.rr)
    rt = p.rt-pj*(slopes.cv+r*e.rt)
    tt = p.tt-pj*r*e.tt
    return Hessian(rr+2*tr*rt+tr*tr*tt, (rt+tr*tt)/jt, tt/(jt*jt))


class LiquidState(NamedTuple):
    pressure: D
    temperature: D
    residual: D
    slopes: Columns
    p: Curvature
    e: Curvature

    def hessian(self, mean: Mean) -> Hessian:
        return transform(mean, self.slopes, self.p, self.e)


def liquid_state(eos, mean: Mean, datum: D) -> LiquidState:
    """Invert the mean energy, then differentiate the liquid Helmholtz series."""
    r, j = mean
    if not D('997.7') < r < D('998.7'):
        raise ValueError('outside the near-ambient liquid density range')
    target = datum+j/r
    t = root(lambda x: eos.pressure_energy(r, x)[1]-target, D(293), D('.0001'))
    pressure, energy = eos.pressure_energy(r, t)
    residual = abs(energy-target)
    if not D('291.14') < t < D('295.16') or residual >= D('1e-18'):
        raise ValueError('outside the liquid temperature or inversion limits')
    _, _, f = jet(eos, r, t)
    return LiquidState(pressure, t, residual, coefficients(r, t, f), *partials(r, t, f))


class Estimate(NamedTuple):
    """Signed contributions in Pa, grouped by coordinate and by Hessian entry."""
    x: D
    y: D
    density: D
    mixed: D
    energy: D

    @property
    def pressure(self) -> D:
        return self.x+self.y


def estimate(hessian: Hessian, west: Mean, east: Mean, south: Mean, north: Mean,
             h: D) -> Estimate:
    """Contract centered mean gradients with the local Hessian at the central mean."""
    if h <= 0:
        raise ValueError('positive cell spacing required')

    def directional(left, right):
        dr = (right[0]-left[0])/(2*h)
        dj = (right[1]-left[1])/(2*h)
        return tuple(h*h*v/24 for v in hessian.terms(dr, dj))

    x, y = directional(west, east), directional(south, north)
    return Estimate(sum(x), sum(y), *(a+b for a, b in zip(x, y, strict=True)))
