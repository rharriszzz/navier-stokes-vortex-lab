"""Independent R381 checks on the fixed grid and the two oriented sections.

Lengths are in mm, velocities in mm/s, line integrals in mm²/s.
"""
from dataclasses import replace
from fractions import Fraction as F
from math import cos, sin

import numpy as np

from .ring_calibration import Interval
from .ring_far import ORIGINS
from .ring_gain import AXES, components
from .ring_gain_forward import check_side, discrepancy, relabel
from .ring_gap_width import single
from .ring_grid import SHIFT, CartesianRim, Trace, TrigRim, quadrature
from .ring_map_check import SETTINGS, saved_interval
from .ring_mixed import FLOOR, H
from .ring_phase import AxisCuts
from .ring_radius import require
from .ring_reconstruct import reconstruction
from .ring_velocity_weights import gather, integrated, node_keys, projected

NORMAL = {'facing': 1, 'far': -1}
METHODS = ('fine', 'independent')
STRESS = F(1, 16)
AGREE = 1e-8


def quarter(values):
    """J takes +x to +z. The final dimension holds the vector components."""
    return values[..., ::-1]*[-1., 1.]


def rotate(values, theta):
    c, s = cos(theta), sin(theta)
    return values @ np.array([[c, s], [-s, c]])


def crossed_patch(patch):
    """The original forward component checks can also measure J(u)."""
    grids = {n: type(g)(g.axes, quarter(g.u), g.h) for n, g in patch.grids.items()}
    v = {k: (-uz, ux) for k, (ux, uz) in patch.velocity.items()}
    return replace(patch, grids=grids, velocity=v, flux=components(patch.weights, v))


def signed_loop(row, sign: int) -> Interval:
    loop = saved_interval(row, 'circulation')
    require(sign in (-1, 1) and loop.sign == 'positive', 'unresolved loop')
    return loop if sign == 1 else Interval(-loop.value, -loop.high, -loop.low)


def curve_at(outline, origin, method):
    return (outline.alternate[origin] if method == 'independent'
            else outline.curves[origin, 'fine'])


def orientation(curve, sign: int, area: float) -> tuple:
    """Check the lab loop direction, and outward normal at quadrature points."""
    t, w = quadrature(curve.knots, 12)
    position, tangent = curve.path(t)
    r = position-curve.center
    det = r[:, 0]*tangent[:, 1]-r[:, 1]*tangent[:, 0]
    signed_area = float(.5*(w @ det))
    outward = float(np.min(-sign*det))
    require(curve.sign == sign and outward > 0, 'loop orientation or normal')
    discrepancy(-sign*signed_area, area, AGREE)
    return signed_area, outward


def integrals(curve, grid, cache, independent: bool) -> tuple[float, float]:
    """Interpolate the vector field first. No product weights enter this route."""
    require(grid.h == H and grid.ratio == 1., 'changed forward grid')
    path = Trace(curve, grid, cache.get(curve, grid.axes), independent)
    t, w = quadrature(path.cuts, 12)
    flux, loop = path.rates(t)
    return float(w @ flux), float(w @ loop)


def verify_refinements(sample, outline, checks, previous, tables):
    """Compare *both* sums of forward components with all R375 settings."""
    meta = dict(case=sample.name, width_mm=sample.width, side=outline.side)
    for origin in ORIGINS:
        for setting in (*SETTINGS, 'gauss_4', 'gauss_8', 'independent'):
            alt = setting == 'independent'
            old = single('r375/direct_budgets', **meta, assumed_mm=H, origin=origin,
                         setting='fine' if alt else setting)
            prefix = 'alt_' if alt else ''
            direct = float(old[prefix+'net'])
            circulation = float(old[prefix+'circulation'])
            normal = sum(F(float(previous[origin, a][setting])) for a in AXES)
            crossed = sum(F(checks[origin, a][setting]) for a in AXES)
            # R375 also split at zeros of normal flow for its one-way integrals.
            limit = FLOOR if setting == 'gauss_4' else AGREE
            tables['refinements'].append(dict(**meta, origin=origin, setting=setting,
                sign=outline.sign, direct=direct, circulation=circulation,
                normal=float(normal), crossed=float(crossed),
                net_error=discrepancy(normal, direct, limit),
                loop_error=discrepancy(crossed, outline.sign*circulation, limit)))


def section(outline, sample, patch, row, previous, cache, tables):
    """Use the measured signed loop as the direct reference for the turned field."""
    side = outline.side
    sign = NORMAL[side]
    require(outline.sign == sign, 'changed section normal')
    meta = dict(case=sample.name, width_mm=sample.width, side=side)
    charged = single('r375/direct_charged', **meta, assumed_mm=H)
    require(saved_interval(charged, 'net') == saved_interval(row, side), 'charged net')
    target = signed_loop(charged, sign)
    turned = crossed_patch(patch)
    # This reuses all R380 refinements and two independent uncertainty routes.
    # J only permutes and changes signs, preserving the velocity infinity norm.
    checks, cost = check_side(outline, turned, sample, target.columns(side), tables, cache)
    verify_refinements(sample, outline, checks, previous, tables)
    require(sign*sum(turned.flux) > 4*F(cost), 'unresolved crossed sign')
    g = patch.fine
    keys = node_keys(g, sample.phase)
    weights = {}
    for origin in ORIGINS:
        old = single('r375/direct_budgets', **meta, assumed_mm=H, origin=origin, setting='fine')
        for method in METHODS:
            alt = method == 'independent'
            curve = curve_at(outline, origin, method)
            area = float(old['alt_area' if alt else 'area_mm2'])
            signed, outward = orientation(curve, sign, area)
            integrate = projected if alt else integrated
            w = gather(keys, integrate(curve, g, cache.get(curve, g.axes)))
            weights[origin, method] = w
            normal = components(w, patch.velocity)
            crossed = components(w, turned.velocity)
            if (origin, method) == ('peak', 'fine'):
                require(normal == patch.flux and crossed == turned.flux, 'changed fine weights')
            prefix = 'alt_' if alt else ''
            direct, loop = (float(old[prefix+k]) for k in ('net', 'circulation'))
            net_gap = discrepancy(sum(normal), direct, AGREE)
            loop_gap = discrepancy(sum(crossed), sign*loop, AGREE)
            require(loop > 0 and sign*sum(crossed) > 4*F(cost), 'crossed orientation')
            for c, axis in enumerate(AXES):
                value = checks[origin, axis][method]
                base = float(previous[origin, axis][method])
                tables['products'].append(dict(**meta, origin=origin, method=method, axis=axis,
                    sign=sign, signed_area=signed, min_outward=outward, net=direct, loop=loop,
                    normal=normal[c], crossed=crossed[c], forward_normal=base, forward_cross=value,
                    normal_error=discrepancy(normal[c], base, AGREE),
                    crossed_error=discrepancy(crossed[c], value, AGREE),
                    net_gap=net_gap, loop_gap=loop_gap))
    return turned, cost, weights


class RotatedRim:
    """A rigid +90° rotation of positions, tangents and the grid crossing problem."""
    def __init__(self, curve):
        self.curve = curve
        self.center = quarter(curve.center)
        self.sign, self.knots = curve.sign, curve.knots

    def path(self, t):
        p, tangent = self.curve.path(t)
        return quarter(p), quarter(tangent)

    def edges(self, axes):
        return self.curve.edges((axes[1], -axes[0][::-1]))


def coordinate_check(curve, g, cache, alt, net, loop) -> dict:
    """Rotate the whole sampled measurement, including array addresses."""
    axes = -g.axes[1][::-1], g.axes[0]
    v = quarter(np.rot90(g.u, axes=(0, 1)))
    rotated = type(g)(axes, v, g.h)
    a, b = integrals(RotatedRim(curve), rotated, cache, alt)
    return dict(rotated_net=a, rotated_loop=b, net_error=discrepancy(a, net, AGREE),
                loop_error=discrepancy(b, loop, AGREE))


def rotated_reading(curve, g, phase, theta, cache, independent, net, loop) -> dict:
    """Only vectors move. Compare both forward integrals to the original R375 ones."""
    c, s = cos(theta), sin(theta)
    changed = type(g)(g.axes, rotate(g.u, theta), g.h)
    q, gamma = integrals(curve, changed, cache, independent)
    predicted = c*net+curve.sign*s*loop
    expected_loop = c*loop-curve.sign*s*net
    moved = relabel(changed, phase)
    drift = type(g)(g.axes, rotate(g.u+SHIFT, theta), g.h)
    errors = {}
    for field, name in ((moved, 'relabeled'), (drift, 'drift')):
        a, b = integrals(curve, field, cache, independent)
        errors[name] = max(discrepancy(a, q, AGREE), discrepancy(b, gamma, AGREE))
    return dict(net=q, loop=gamma, predicted_net=predicted, predicted_loop=expected_loop,
                net_error=discrepancy(q, predicted, AGREE),
                loop_error=discrepancy(gamma, expected_loop, AGREE), **errors)


def circles() -> list:
    """Dilation αr and tangent −σβJr give net 2α area and loop 2β area."""
    center = np.array([2.117, -.386])
    radius, alpha, beta = 1.24, 1.75, 6.
    area = np.pi*radius**2
    phase = (.5, .25)
    rows, cache = [], AxisCuts()
    for sign in (1, -1):
        def affine(xz):
            r = xz-center
            return alpha*r+sign*beta*r[:, ::-1]*[1., -1.]+SHIFT

        # For an affine field every uniform square mean equals its center value.
        grid = reconstruction(1.).sample(center, radius, (H, *phase), affine)
        for method in METHODS:
            alt = method == 'independent'
            curve = (CartesianRim(center, sign, np.full(512, radius)) if alt else
                     TrigRim(center, sign, np.full(128, radius)))
            orientation(curve, sign, area)
            for angle in (0, -STRESS, STRESS):
                result = rotated_reading(curve, grid, phase, angle, cache, alt,
                                         2*alpha*area, 2*beta*area)
                rows.append(dict(sign=sign, method=method, angle=angle, radius=radius,
                                 radial=alpha, tangent=beta, **result))
    return rows
