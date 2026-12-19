"""R336. Instantaneous derivative of the R335 five-cell pressure reading.

Means are (density, shifted internal energy per volume) in SI. Rates use
the same energy datum. All arithmetic uses the caller's Decimal context.
"""
from decimal import Decimal as D
from typing import NamedTuple

from .water_covariance import Hessian, LiquidState, Mean

R_AXIS = (D(1), D(0))
J_AXIS = (D(0), D(1))


def pair(h: Hessian, a: Mean, b: Mean) -> D:
    """Symmetric bilinear contraction in two coordinates."""
    return h.rr*a[0]*b[0] + h.rj*(a[0]*b[1]+a[1]*b[0]) + h.jj*a[1]*b[1]


class Third(NamedTuple):
    rrr: D
    rrj: D
    rjj: D
    jjj: D

    def along(self, direction: Mean) -> Hessian:
        """Directional derivative of the Hessian."""
        r, j = direction
        return Hessian(self.rrr*r+self.rrj*j, self.rrj*r+self.rjj*j, self.rjj*r+self.jjj*j)


class Differential(NamedTuple):
    slope: Mean
    matrix: Hessian
    third: Third


def differential(mean: Mean, state: LiquidState) -> Differential:
    """Transform derivatives of p and specific e from (R,T) to (R,J).

    Differentiate p(R,T) = P(R,J(R,T)) three times. Subtract the term
    P_J J''' and the three products of curvature of J with the Hessian
    of P before pulling the remaining trilinear form back to (R,J).
    """
    h = state.hessian(mean)
    r, j = mean
    s, p, e = state.slopes, state.p, state.e
    jr, jt = j/r+r*s.er_t, r*s.cv
    pj = s.pt/jt
    # Second and third derivatives here still use R,T as input coordinates.
    j2 = Hessian(2*s.er_t+r*e.rr, s.cv+r*e.rt, r*e.tt)
    j3 = Third(3*e.rr+r*e.rrr, 2*e.rt+r*e.rrt, e.tt+r*e.rtt, r*e.ttt)
    rest = Third(*(a-pj*b for a, b in zip(p[3:], j3, strict=True)))

    def pull(a, b, c):
        x, y, z = ((u, (v-jr*u)/jt) for u, v in (a, b, c))
        return (pair(rest.along(x), y, z)
                - pair(j2, x, y)*pair(h, J_AXIS, c)
                - pair(j2, y, z)*pair(h, J_AXIS, a)
                - pair(j2, z, x)*pair(h, J_AXIS, b))

    a, b = R_AXIS, J_AXIS
    return Differential((s.pr_t-pj*jr, pj), h,
                        Third(pull(a, a, a), pull(a, a, b), pull(a, b, b), pull(b, b, b)))


class Rate(NamedTuple):
    """Pressure rates in Pa/s. The suffix is the spatial gradient direction."""
    full: D
    hessian_x: D
    hessian_y: D
    gradient_x: D
    gradient_y: D

    @property
    def hessian(self):
        return self.hessian_x+self.hessian_y

    @property
    def gradient(self):
        return self.gradient_x+self.gradient_y

    @property
    def estimate(self):
        return self.hessian+self.gradient

    @property
    def adjusted(self):
        return self.full+self.estimate

    def fields(self):
        return dict(**self._asdict(), hessian=self.hessian, gradient=self.gradient,
                    estimate=self.estimate, adjusted=self.adjusted)


def rate(d: Differential, neighbors, center_rate: Mean, neighbor_rates, h: D) -> Rate:
    """Apply one rule to the center and its west, east, south and north neighbors.

    The center rate and neighbor rates describe changes to both stored means.
    No physical reference pressure or wave information enters this derivative.
    """
    if h <= 0 or len(neighbors) != 4 or len(neighbor_rates) != 4:
        raise ValueError('positive spacing and four paired neighbors required')
    change = d.third.along(center_rate)

    def difference(values, i):
        left, right = values[i:i+2]
        return tuple((b-a)/(2*h) for a, b in zip(left, right, strict=True))

    def axis(i):
        g = difference(neighbors, i)
        b = difference(neighbor_rates, i)
        return h*h*pair(change, g, g)/24, h*h*pair(d.matrix, g, b)/12

    lx, mx = axis(0)
    ly, my = axis(2)
    return Rate(d.slope[0]*center_rate[0]+d.slope[1]*center_rate[1], lx, ly, mx, my)
