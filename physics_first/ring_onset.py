"""Initial area and material peak thresholds. Circulation in mm²/s per ring."""
from dataclasses import dataclass
from math import isfinite

import numpy as np

from .ring_contour_check import resolved
from .ring_radius import NORMAL, NU, require, within
from .ring_strain import AXES

REFERENCE = 3600.
BAND = (3240., 3960.)


@dataclass(frozen=True)
class Zero:
    value: float
    lower: float
    upper: float

    @property
    def error(self):
        return max(self.value-self.lower, self.upper-self.value)


@dataclass(frozen=True)
class Budget:
    """Rate at Γ is flow * (Γ / reference) + viscous, in s⁻¹ or mm²/s."""
    flow: float
    viscous: float
    flow_error: float
    viscous_error: float
    reference: float = REFERENCE

    def __post_init__(self):
        require(isfinite(self.reference) and self.reference > 0, 'invalid reference')
        signs = {resolved(self.flow, self.flow_error), resolved(self.viscous, self.viscous_error)}
        require(signs == {'negative', 'positive'}, 'no resolved unique positive zero')

    def at(self, gamma: float, gamma_error: float = 0.) -> tuple[float, float]:
        require(isfinite(gamma) and 0 <= gamma_error < gamma, 'invalid strength interval')
        k = gamma/self.reference
        error = k*self.flow_error + self.viscous_error
        error += gamma_error*(abs(self.flow)+self.flow_error)/self.reference
        return k*self.flow + self.viscous, error

    def zero(self) -> Zero:
        n, d = abs(self.viscous), abs(self.flow)
        en, ed = self.viscous_error, self.flow_error
        value = self.reference*n/d
        lower = self.reference*(n-en)/(d+ed)
        upper = self.reference*(n+en)/(d-ed)
        require(0 < lower <= value <= upper and isfinite(upper), 'invalid zero bounds')
        within(self.at(value)[0]/n, 1e-12, 'zero closure')
        return Zero(value, lower, upper)


def comparison(peak: Budget, area: Budget) -> dict:
    """Distinguish zero ordering, clipped intersection and an interior sign check."""
    require(peak.flow > 0 > area.flow, 'unexpected directions')
    p, a = peak.zero(), area.zero()
    delta, error = p.value-a.value, p.error+a.error
    order = resolved(delta, error)
    low, high = BAND
    left, right = sorted((p, a), key=lambda z: z.value)
    start, end = max(left.value, low), min(right.value, high)
    # A fixed band edge has no numerical error. Check the choice of edges below.
    width_error = (left.error if left.value > low else 0.) + (right.error if right.value < high else 0.)
    result = dict(peak=p.value, peak_error=p.error, area=a.value, area_error=a.error,
                  separation=delta, separation_error=error, order=order,
                  clipped_width=end-start, clipped_error=width_error)
    signs = [order, resolved(end-start, width_error)]
    for name, zero in [('peak', p), ('area', a)]:
        for side, edge in [('low', low), ('high', high)]:
            key = f'{name}_minus_{side}'
            result[key] = zero.value-edge
            result[key+'_sign'] = resolved(result[key], zero.error)
            signs.append(result[key+'_sign'])

    result.update(intersection='unresolved', start=None, end=None, midpoint=None, midpoint_error=None,
                  peak_margin_error=None, area_margin_error=None,
                  peak_margin=None, area_margin=None, peak_rate_s=None, peak_error_s=None,
                  area_rate_mm2_s=None, area_error_mm2_s=None, midpoint_sign=None)
    if 'unresolved' in signs:
        return result
    if end < start:
        result['intersection'] = 'empty'
        return result

    # Propagate both endpoint errors through the analytic midpoint, even for shared terms.
    mid, em = (start+end)/2, width_error/2
    pr, ep = peak.at(mid, em)
    ar, ea = area.at(mid, em)
    checks = [resolved(mid-p.value, p.error+em), resolved(a.value-mid, a.error+em),
              resolved(pr, ep), resolved(ar, ea)]
    expected = 'negative' if delta > 0 else 'positive'
    require(set(checks) <= {expected, 'unresolved'}, 'contradictory midpoint signs')
    result.update(intersection='overlap', start=start, end=end, midpoint=mid, midpoint_error=em,
                  peak_margin_error=p.error+em, area_margin_error=a.error+em,
                  peak_margin=mid-p.value, area_margin=mid-a.value,
                  peak_rate_s=pr, peak_error_s=ep, area_rate_mm2_s=ar, area_error_mm2_s=ea,
                  midpoint_sign='unresolved' if 'unresolved' in checks else expected)
    return result


def derivatives(section, point, h):
    """Difference u_y along y and Bessel w along x, y and z at the same peak."""
    w = section.vorticity(point)[0, 1]
    require(w > 0 and h > 0, 'invalid peak or spacing')

    def centered(step):
        plus, minus = section.velocity(point+step*NORMAL), section.velocity(point-step*NORMAL)
        strain = (plus[0, 1]-minus[0, 1])/(2*step)
        second = section.vorticity(point+step*AXES) + section.vorticity(point-step*AXES)
        diffusion = NU*(second[:, 1]-2*w).sum()/(step**2*w)
        return np.array([strain, diffusion])

    second = centered(h)
    return second, (4*second-centered(2*h))/3


def peak_terms(section, point):
    """Return strain and fractional diffusion at a positive normal vorticity."""
    u, jac, omega, lap, _ = section.state(point)
    j, w = jac[0], omega[0]
    curl = np.array([j[2, 1]-j[1, 2], j[0, 2]-j[2, 0], j[1, 0]-j[0, 1]])
    require(w[1] > 0, 'wrong lobe')
    within(np.r_[u[0, 1], w[[0, 2]], np.trace(j), curl-w], 1e-9, 'symmetry, divergence or curl')
    within(section.vorticity(point)[0, 1]/w[1]-1, 1e-9, 'Bessel peak')
    return np.array([j[1, 1], NU*lap[0, 1]/w[1]]), float(w[1])
