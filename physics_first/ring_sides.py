"""Opposite signed sections of the left ring at release. SI unless labeled."""
from dataclasses import dataclass
from itertools import product

import numpy as np

from .ring_contour import Orders, periodic_derivative
from .ring_contour_check import FLOORS, resolved
from .ring_radius import A, DRIFT, GAMMA, GAPS, NORMAL, require, within
from .ring_sections import frame
from .ring_sensitivity import FacingSection, Release, contour
from .ring_strain import RADIUS, dot

TOTAL = 'area_rate_mm2_s'
SIDES = ('facing', 'far')
COMPONENTS = (TOTAL, 'flow_mm2_s', 'viscous_mm2_s')


def release(gap):
    require(gap in GAPS, 'unarchived gap')
    return Release(gap, A, GAMMA, np.pi/6)


def far_bounds(gap):
    """Bound the signed field on rays from either admissible far-side origin."""
    case = release(gap)
    c, s = np.cos(case.tilt), np.sin(case.tilt)
    span = gap + 2*RADIUS*c
    d = np.hypot(span, 2*RADIUS*s)/A
    rho = RADIUS/A - 1.44
    # Two signed cylindrical radii in the plane, measured in the −ŷ lobes.
    right_min = (gap*c + RADIUS*(3*c*c-s*s))/A - 1.44
    require(right_min > RADIUS/A + 1.44 and rho > 0, 'far lobe ordering')
    k = 1/rho

    def ratio(b):
        return np.exp(-d*d+2*d*b)

    def descent(low, high):
        b = high+.04
        return np.exp(-b*b-k*b)*(2*(low-.04)-k-ratio(b)*(2*(d+b)+k))

    inner = np.exp(-.34**2-.34*k)
    outer = np.exp(-1.36**2+1.44*k)*(1+ratio(1.44))
    first, last = descent(.30, 1.), descent(1., 1.40)
    clearance = gap/2+2*RADIUS*c-1.44*A
    require(clearance > 0 and inner > .81 and outer < .21 and min(first, last) > .02,
            'far component not certified')
    return dict(distance_a=d, left_min_a=rho, right_min_a=right_min,
                min_midplane_mm=1000*clearance, partner_ratio_max=ratio(1.44),
                inner_min=inner, outer_max=outer, descent_inner=first, descent_outer=last)


class OrientedSection(FacingSection):
    """Use the same +y integrator in a proper rotation of the whole release."""

    def __init__(self, gap, paired, side, count=512):
        require(side in SIDES, 'unknown side')
        case = release(gap)
        super().__init__(case, paired, count)
        far = side == 'far'
        self.normal_lab = -NORMAL if far else NORMAL
        self.rotation = np.eye(3)
        if far:
            self.bounds = far_bounds(gap)
            # Half turn around (2, 0, -1), parallel to the drift check.
            self.rotation = np.array([[3., 0., -4.], [0., -5., 0.], [-4., 0., -3.]])/5
        q = self.rotation
        within(q.T @ q - np.eye(3), 1e-14, 'orthogonality')
        within(np.linalg.det(q)-1, 1e-14, 'improper rotation')
        within(q @ DRIFT - DRIFT, 1e-14, 'changed drift')
        point, tangent, basis = frame(180 if far else 0, gap, case.tilt)
        within(tangent-self.normal_lab, 1e-14, 'wrong lab normal')
        within(np.cross(*basis)-tangent, 1e-14, 'lab orientation')
        # Remove sin(pi) roundoff at the exact symmetry plane.
        point[1] = 0.
        basis[:, 1] = 0.
        require(point[0]+1.44*A < 0, 'midplane in lab search disk')
        self.origin = point @ q.T
        self.basis = basis @ q.T
        within(np.cross(*self.basis)-NORMAL, 1e-14, 'loop orientation')
        self.sources = [(x @ q.T, dl @ q.T) for x, dl in self.sources]
        self.axes = [(p @ q.T, axis @ q.T) for p, axis in self.axes]


def laboratory_check(section, lab, origin, scale, row):
    """Rebuild the fine rim in lab coordinates and integrate normal strain there."""
    center = section.peak if origin == 'peak' else section.origin
    q = section.rotation
    normal = section.normal_lab
    level, radii, rays, points, weights, _, _ = contour(
        section, center, row['fraction'], scale, Orders())
    rim = (center + radii[:, None]*rays) @ q
    require(rim[:, 0].max() < 0, 'lab separation')
    dl = 2*np.pi/len(rim)*periodic_derivative(rim)
    area = .5e6*(np.cross(rim-center @ q, dl) @ normal).sum()
    signed = lab.vorticity(rim) @ normal
    flux = dot(lab.velocity(rim), dl).sum()
    within(signed/level-1, 1e-10, 'lab signed level')
    within(area-row['area_mm2'], 1e-9, 'lab oriented area')
    within(flux/GAMMA-row['fraction'], 1e-9, 'lab circulation')
    # This path uses neither the vorticity gradient nor the transport split.
    fields = lab.state(points @ q)
    strain = -1e6*(weights @ fields[1][:, 1, 1])
    within(strain-row['flow_mm2_s'], FLOORS[TOTAL], 'lab normal strain')
    return dict(lab_x_max_mm=1000*rim[:, 0].max(), lab_area_mm2=area, lab_flux=flux,
                lab_strain_mm2_s=strain, lab_rim_relative=max(abs(signed/level-1)))


@dataclass(frozen=True)
class Rate:
    value: float
    error: float

    def __post_init__(self):
        require(np.isfinite([self.value, self.error]).all() and self.error >= 0,
                'invalid rate')

    @property
    def sign(self):
        return resolved(self.value, self.error)

    def __sub__(self, other):
        return Rate(self.value-other.value, self.error+other.error)

    def columns(self, key):
        return {key: self.value, 'error_'+key: self.error, 'sign_'+key: self.sign}


def percentage(bias, effect):
    """Return signed percent, absolute uncertainty and worst magnitude, or no ratio."""
    if effect.sign == 'unresolved':
        return None
    nominal = 100*bias.value/effect.value
    corners = [100*(bias.value+i*bias.error)/(effect.value+j*effect.error)
               for i, j in product((-1, 1), repeat=2)]
    return Rate(nominal, max(abs(x-nominal) for x in corners)), max(map(abs, corners))


def comparison(facing, far, single, opposite):
    """Compare a within-ring contrast with the true matched partner effect."""
    effect = facing-single
    contrast = facing-far
    far_effect = far-opposite
    isolation = single-opposite
    bias = contrast-effect
    direct = single-far
    within([bias.value-direct.value, bias.value-(isolation-far_effect).value],
           1e-10, 'bias identity')
    rates = dict(facing=facing, far=far, isolated_facing=single, isolated_far=opposite,
                 effect=effect, contrast=contrast, far_effect=far_effect,
                 isolation_delta=isolation, bias=bias, direct=direct)
    result = {k: v for label, rate in rates.items() for k, v in rate.columns(label).items()}
    relative = percentage(bias, effect)
    result.update(relative_pct=None, error_relative_pct=None, sign_relative_pct='unresolved',
                  worst_abs_pct=None, approximate='unresolved')
    if relative:
        ratio, worst = relative
        result.update(ratio.columns('relative_pct'), worst_abs_pct=worst)
        if contrast.sign != 'unresolved':
            if effect.sign != contrast.sign or abs(ratio.value)-ratio.error >= 25:
                result['approximate'] = 'no'
            elif worst < 25:
                result['approximate'] = 'yes'
    return result
