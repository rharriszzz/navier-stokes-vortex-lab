"""R333. Resolve the two errors of one midpoint pressure reading in SI.

Use Decimal arithmetic in the caller's context. Neither the input state
nor any production equation is updated here.
"""
from decimal import Decimal as D
from typing import NamedTuple

from . import water_averages as avg, water_midpoint as mid
from .water_isobar import AMBIENT


class Split(NamedTuple):
    temperature: D
    quadrature: D


class Reading(NamedTuple):
    rho: D
    estimated: D
    solved: D
    half_pressure: D
    residual: D
    slopes: mid.Columns
    H: D
    M: D

    def errors(self, full: D) -> Split:
        return Split(self.M-self.H, self.H-full)


def sample(eos, rho0: D, e0: D, ambient: mid.Columns, dr: D, de: D, step: D) -> Reading:
    """Invert at half increments, then contract each Jacobian with full increments."""
    tangent = mid.evaluate(eos, rho0, ambient, dr, de, step)
    r = tangent.rho
    bias, t, residual = avg.invert(eos, (r, r*de/2), e0, tangent.temp)
    slopes = mid.columns(eos, r, t, step)
    return Reading(r, tangent.temp, t, bias, residual, slopes,
                   slopes.pressure(dr, de), tangent.pressure(dr, de))


class Curvature(NamedTuple):
    """Second and third partials in (density, temperature) order."""
    rr: D
    rt: D
    tt: D
    rrr: D
    rrt: D
    rtt: D
    ttt: D

    def third(self, a, u):
        return self.rrr*a**3+3*self.rrt*a*a*u+3*self.rtt*a*u*u+self.ttt*u**3


def partials(r: D, t: D, f: dict) -> tuple[Curvature, Curvature]:
    """Differentiate p = r² f_r and e = f − T f_T at ambient water."""
    p = Curvature(2*f[1, 0]+4*r*f[2, 0]+r*r*f[3, 0],
                  2*r*f[1, 1]+r*r*f[2, 1], r*r*f[1, 2],
                  6*f[2, 0]+6*r*f[3, 0]+r*r*f[4, 0],
                  2*f[1, 1]+4*r*f[2, 1]+r*r*f[3, 1],
                  2*r*f[1, 2]+r*r*f[2, 2], r*r*f[1, 3])
    e = Curvature(f[2, 0]-t*f[2, 1], -t*f[1, 2], -f[0, 2]-t*f[0, 3],
                  f[3, 0]-t*f[3, 1], -t*f[2, 2],
                  -f[1, 2]-t*f[1, 3], -2*f[0, 3]-t*f[0, 4])
    return p, e


def cubic(ambient: mid.Columns, p: Curvature, e: Curvature, a: D, b: D) -> Split:
    """Leading terms under common scaling of both increments a, b."""
    u = ambient.temperature(a, b)
    v = -(e.rr*a*a+2*e.rt*a*u+e.tt*u*u)/ambient.cv
    # g_T at fixed density includes the change of the energy constraint.
    gt = p.rt*a+p.tt*u-ambient.pe*(e.rt*a+e.tt*u)
    third = p.third(a, u)-ambient.pe*e.third(a, u)+3*v*gt
    return Split(-v*gt/8, -third/24)


def ambient_terms(eos, r: D):
    return partials(r, AMBIENT, avg.jet(eos, r, AMBIENT)[2])


def lower_bound(hot: D, cold: D) -> D:
    """RMS slope bounds mean absolute slope over the round trip."""
    return 2*D(5).sqrt()*abs(hot-cold)/(D('998.7')*avg.LENGTH)
