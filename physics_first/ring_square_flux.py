"""R439. Measured margins, smooth changes invisible to the grid, and strict tests."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import ceil, floor, fsum

import numpy as np
from scipy.special import roots_legendre

from .ring_calibration import Interval
from .ring_grid_check import ONE, PERCENT
from .ring_map_check import saved_interval
from .ring_radius import require, within
from .ring_square_interval import Box, Fourier, HALF_WIDTH, INV_K, PI
from .ring_velocity_margins import margins

STEP = 10**12     # Outward rounding of geometric bounds in mm units.
REPORT = 10**9    # Decimal steps per inverse second, for strict decisions.
FLOOR = F(2, 10**5)
WIDTH = F(1, 2)
PHASE = F(17082, 32768), F(32254, 32768)
HEIGHT, ARC = F(19, 100), F(4, 25)  # Normal and tangential scales, mm.
EPSILON = F(1, 32)                 # Smoothing radius in each scaled coordinate.
IMPROVED = F(44, 45)


def up(value, scale=STEP):
    return F(ceil(F(value)*scale), scale)


def down(value, scale=STEP):
    return F(floor(F(value)*scale), scale)


def reference(row, endpoint, conditions):
    """Reproduce the original directed binary64 operations before exact tests."""
    require(row['release'] == 'gap_high' and row['case'] == 'lower'
            and all(F(row[k]) == WIDTH for k in ('width_mm', 'assumed_mm', 'h_mm'))
            and tuple(F(row[k]) for k in ('phase_x', 'phase_z')) == PHASE
            and row['decision'] == 'pass', 'wrong reference row')
    f, b, k, e = [saved_interval(row, field) for field in ('facing', 'far', 'factor', 'effect')]
    require(k == saved_interval(endpoint, 'factor') and e == saved_interval(endpoint, 'effect')
            and k.low > 0 > e.high, 'reference intervals')
    estimate = k*(f-b)
    residual = estimate-e
    pct = PERCENT*residual/e
    scale = PERCENT*k/e
    require(scale == saved_interval(endpoint, 'scale') and scale.high < 0, 'reference scale')
    fields = dict(facing=f, far=b, factor=k, effect=e, estimate=estimate,
                  residual=residual, pct=pct, margin=ONE-abs(pct))
    for key, value in fields.items():
        require(value == saved_interval(row, key), 'changed '+key)
    limits = margins(pct)
    for side, margin in limits.items():
        item, = (r for r in conditions if r['side'] == side)
        require(tuple(map(F, (item[k] for k in ('center', 'low', 'high', 'minus', 'plus'))))
                == (margin.center, margin.low, margin.high, *margin.tests), 'margin identity')
    require(len(conditions) == 2 and min(limits['lower'].tests) < min(limits['upper'].tests)
            and min(limits['lower'].tests) > 0, 'strict room')
    return dict(**fields, scale=scale), limits


def local_certificate(curve, cell):
    """Slope bound and clearance for one signed-distance potential on the facing rim."""
    c = Fourier(curve, curve.center)
    require(c.sign == 1, 'local change belongs on the facing outline')
    b = c.bound
    p, r, m = b['p'], b['r'], b['lower']
    curvature = up(p[2]/m**2)
    curvature_s = up(p[3]/m**3+3*p[2]**2/m**4)
    tangent_x = up(r[1]/m)
    # q and f are convolved with even compact mollifiers in their own variables.
    a, s = HEIGHT*(1+EPSILON), ARC*(1+EPSILON)
    D = 1-a*curvature
    require(D > 0 and s < 3*m, 'normal coordinates may overlap')
    point = c.path(PI)[0]
    dx, dz = (up(max(abs(v-y) for v in x.ends())) for x, y in zip(point, cell, strict=True))
    x_radius = up(dx+tangent_x*s+curvature*s**2/2+a)
    z_radius = up(dz+s+a*(tangent_x+curvature*s))
    clearance = HALF_WIDTH-max(x_radius, z_radius)
    require(clearance > 0, 'local change reaches an edge')
    # For unit speed amplitude, bound every entry of the planar Hessian
    # in the moving orthonormal normal/tangent frame.
    f = HEIGHT*F(17, 72)
    nn = F(72, 25)/HEIGHT
    nt = (1/D+curvature*f/D**2)*2/ARC
    tt = curvature/D+4*f/(D**2*ARC**2)+a*curvature_s*f*2/(D**3*ARC)
    slope = up(max(nn, tt)+nt)
    return dict(x_mm=cell[0], z_mm=cell[1], dx=dx, dz=dz, curvature=curvature,
                curvature_s=curvature_s, tangent_x=tangent_x, half_normal=a, half_arc=s,
                x_radius=x_radius, z_radius=z_radius, clearance=clearance, min_metric=D,
                max_f=f, nn=up(nn), nt=up(nt), tt=up(tt), slope=slope, per_slope=ARC/slope)


def wave_certificate(peaks, axes):
    """Two disjoint smooth tapers. Bound the gradient's global Lipschitz constant."""
    require(len(peaks) == len(axes) == 2, 'expected two patches')
    max_sq = F(0)
    for origin, patch in zip(peaks, axes, strict=True):
        # Furthest corner of any measured square relative to this peak.
        rho2 = sum((max(abs(F(float(t))-F(float(y))) for t in xs)+HALF_WIDTH)**2
                   for xs, y in zip(patch, origin, strict=True))
        max_sq = max(max_sq, rho2)
    sep2 = sum((F(float(x))-F(float(y)))**2 for x, y in zip(*peaks, strict=True))
    require(max_sq < 5**2 and sep2 > 24**2, 'taper overlaps measurements or other taper')
    # C¹ quadratic transition from 5.25 to 11.75 mm, mollified over ±0.25 mm.
    first = F(2)/F(13, 2)
    second = max(first/5, F(4)/F(13, 2)**2)
    inv = INV_K.ends()[1]
    speed = up(Box.point(2).sqrt().ends()[1]*inv)
    height = up(2*inv**2)
    slope = up(1+2*first*speed+second*height)
    return dict(patch_radius2=up(max_sq), separation2=down(sep2), gradient=up(first),
                hessian=up(second), speed=speed, height=height, slope=slope)


@dataclass(frozen=True)
class Coefficient:
    """Positive magnitude in mm² per unit Lipschitz allowance in s⁻¹."""
    center: F
    error: F
    low: F
    high: F

    def __post_init__(self):
        require(0 < self.low <= self.center <= self.high
                and self.error >= max(self.high-self.center, self.center-self.low),
                'coefficient bounds')

    def multiple(self, a):
        require(a > 0, 'positive multiplier required')
        return Coefficient(*(a*x for x in (self.center, self.error, self.low, self.high)))

    def __add__(self, other):
        return Coefficient(self.center+other.center, self.error+other.error,
                           self.low+other.low, self.high+other.high)


def thresholds(kind: str, c: Coefficient, scale: Interval, sides: dict):
    """Uncertainty on S and on geometry is separate from deterministic bias.

    On the sufficient side, use the larger of all possible changes. For
    a constructed ambiguity use a lower bound on the achieved magnitude.
    """
    require(scale.high < 0, 'wrong sign of scale')
    upper = kind in ('rms', 'mean')
    require(upper or kind in ('arc', 'wave'), 'unknown response')
    s, smin, smax = -F(scale.value), -F(scale.high), -F(scale.low)
    gain = s*c.center
    cost = smax*c.error+max(smax-s, s-smin)*c.center
    rate = gain+4*cost if upper else gain-4*cost
    bound = smax*c.high if upper else smin*c.low
    require((rate >= bound if upper else rate <= bound) and rate > 0, 'unresolved response')
    require(set(sides) == {'lower', 'upper'}, 'missing signed limit')
    for side, m in sides.items():
        room = min(m.tests)
        limit = room/rate
        require(limit > 0, 'no room')
        # Round strictly away from contact. For a witness even the conservative
        # change should exceed the room at the printed slope.
        ticks = ceil(limit*REPORT)-1 if upper else floor(limit*REPORT)+1
        slope = F(ticks, REPORT)
        remain = room-rate*slope
        step = F(1, REPORT)
        require((slope < limit <= slope+step if upper else slope-step <= limit < slope)
                and (remain > 0 if upper else remain < 0), 'bad rounding')
        yield dict(kind=kind, side=side, sign_J=1 if side == 'lower' else -1,
                   center=m.center, low=m.low, high=m.high, minus=m.tests[0], plus=m.tests[1],
                   room=room, coefficient=c.center, sensitivity=c.error,
                   coeff_low=c.low, coeff_high=c.high, gain=gain, gain_cost=cost,
                   central_contact=room/gain, with_scale_endpoints=room/bound,
                   strict_rate=rate, contact=limit, slope_s=f'{ticks//REPORT}.{ticks%REPORT:09d}',
                   change=gain*slope, cost=cost*slope,
                   remaining_minus=m.tests[0]-rate*slope,
                   remaining_plus=m.tests[1]-rate*slope)


def _mollified_q(t, order):
    """Independent numerical check only. q's exact integral survives convolution."""
    x, w = roots_legendre(order)
    kernel = w*np.exp(-1/(1-x**2))
    t = np.abs(t[:, None]-float(EPSILON)*x)
    values = np.where(t <= .5, 1-2*t*t, 2*np.maximum(1-t, 0)**2)
    return values @ kernel/kernel.sum()


def arc_check(curve, order):
    """Trace on the actual curve with independent arclength quadrature, θ near π."""
    x, w = roots_legendre(order)
    half = .13  # At speed ≥ 1.5 mm/rad, this covers the entire local arc.
    require(1.5*half > float(ARC*(1+EPSILON)), 'short arc')
    edges = np.linspace(-half, half, 129)
    a = np.diff(edges)[:, None]/2
    angles = (edges[:-1, None]+a*(1+x)).ravel()
    weights = (a*w).ravel()
    # Integrate distance from π to every node separately.
    s = []
    for batch in np.array_split(angles, 16):
        ts = batch[:, None]*(1+x)/2
        dp = curve.path(np.pi+ts.ravel())[1]
        s.extend((np.linalg.norm(dp, axis=1).reshape(ts.shape) @ w)*batch/2)
    rate = _mollified_q(np.array(s)/float(ARC), order)
    tangent = curve.path(np.pi+angles)[1]
    ds = np.linalg.norm(tangent, axis=1)
    normal = tangent[:, ::-1]*[-1., 1.]/ds[:, None]
    velocity = rate[:, None]*normal
    amount = fsum(weights*ds*np.sum(velocity*normal, axis=1))
    circulation = fsum(weights*np.sum(velocity*tangent, axis=1))
    within(amount-float(ARC), 1e-8, 'local arc flux')
    within(circulation, 1e-12, 'local circulation')
    return dict(order=order, arc_mm=amount, circulation=circulation)
