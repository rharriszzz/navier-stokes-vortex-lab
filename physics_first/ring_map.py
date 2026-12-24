"""Outward water flux from known rims and planar release velocities, SI to mm²/s."""
import numpy as np

from .ring_contour import periodic_derivative
from .ring_exchange import TAU, FourierRim, cubic_split, root_shift
from .ring_radius import DRIFT, NORMAL, polar, require, within
from .ring_strain import dot

PLANAR = [0, 2]
FLOORS = dict(net=2e-5, outward=.001, inward=.001)


def cartesian_derivative(xz):
    """Differentiate periodic Cartesian coordinates with an eight-point stencil."""
    step = TAU/len(xz)
    return sum(c*(np.roll(xz, -i, axis=0)-np.roll(xz, i, axis=0))
               for i, c in enumerate((4/5, -1/5, 4/105, -1/280), 1))/step


def densities(offset, velocity, sign):
    """Two evaluations of u·n ds/dθ. Inputs are (x,z) offsets and (u_x,u_z)."""
    require(sign in (-1, 1) and offset.shape == velocity.shape == (len(offset), 2)
            and len(offset) >= 16 and len(offset) % 2 == 0, 'planar samples')
    r = np.linalg.norm(offset, axis=1)
    require(np.all(r > 0) and np.isfinite(velocity).all(), 'invalid rim')
    e = offset/r[:, None]
    turn = sign*e[:, ::-1]*[1., -1.]
    step = TAU/len(r)
    within(np.roll(e, -1, axis=0)-np.cos(step)*e-np.sin(step)*turn, 1e-11, 'ray order')
    slope = periodic_derivative(r[:, None])
    outward = offset-slope*turn

    dl = cartesian_derivative(offset)
    normal = sign*dl[:, ::-1]*[-1., 1.]
    require(np.all(dot(offset, normal) > 0), 'inverted line element')
    return 1e6*dot(velocity, outward), 1e6*dot(velocity, normal), dl


def integral(q):
    return TAU*q.mean()


def flux(offset, velocity, sign, fine):
    q, cartesian, dl = densities(offset, velocity, sign)
    net, alt = integral(q), integral(cartesian)
    profile = FourierRim(q)
    arcs = profile.split()
    other = cubic_split(cartesian)
    for parts, value in ((arcs, net), (other, alt)):
        within(parts.entry-parts.exit-value, 1e-8, 'one-way closure')
    result = dict(net=net, outward=arcs.entry, inward=arcs.exit,
                  alt_net=alt, alt_outward=other.entry, alt_inward=other.exit,
                  crossings=len(arcs.roots), root_shift_rad=root_shift(arcs, other),
                  drift=None, root_charge=None, circulation=integral(dot(velocity, dl)))
    if fine:
        shift = within(result['root_shift_rad'], 2e-5, 'independent crossings')
        change = profile.split(512, 1e-6)
        within(root_shift(arcs, change), 2e-5, 'root refinement')
        strips = .5*profile.d1*len(arcs.roots)*(shift+1e-12)**2
        charge = max(abs(arcs.entry-change.entry), abs(arcs.exit-change.exit))
        result['root_charge'] = within(strips+arcs.bound+change.bound+charge, .001, 'root error')
        moved = densities(offset, velocity+DRIFT[PLANAR], sign)
        result['drift'] = within([integral(moved[0])-net, integral(moved[1])-alt], 1e-8, 'drift')
    return result


def controls():
    """A displaced ellipse. Planar divergence is twice the isotropic dilation rate."""
    theta = TAU*np.arange(128)/128
    ray = np.column_stack((np.cos(theta), np.sin(theta)))
    radius = np.linalg.norm(ray/[.002, .0015], axis=1)**-1
    out = []
    for sign in (1, -1):
        offset = ray*radius[:, None]*[1, -sign]
        for dilation, spin in ((3., 0.), (-2., 0.), (0., 12.)):
            xz = offset+[.004, -.003]
            velocity = dilation*xz+spin*xz[:, ::-1]*[1., -1.]
            expected = 2*dilation*np.pi*2*1.5
            q, other, _ = densities(offset, velocity, sign)
            within([integral(q)-expected, integral(other)-expected], FLOORS['net'], 'linear field')
            out.append(dict(normal_y=sign, dilation_s=dilation, spin_s=spin, expected=expected,
                            net=integral(q), cartesian=integral(other)))
    return out


def measure(lab, section, sign, origin, fraction, orders, saved, fine):
    """Construct a known rim in lab coordinates. Verification fields stay outside flux()."""
    case = lab.release
    a = case.core
    rotation = np.eye(3) if sign == 1 else section.rotation
    center = (section.peak if origin == 'peak' else section.origin) @ rotation
    line = section.origin @ rotation
    basis = section.basis @ rotation
    within(np.cross(*basis)-sign*NORMAL, 1e-14, 'oriented frame')
    require(np.linalg.norm(center-line) <= .04*a and center[0]+1.40*a < 0, 'lost component')
    nodes, weights, unit = polar(orders.radial, orders.angular)
    ray = unit @ basis
    level = float(saved['level_s'])
    scale = float(saved['scale'])
    require(.21 <= level/scale <= .81 and float(saved['low_residual']) > 0
            > float(saved['high_residual']), 'level bracket')

    def w(points):
        return sign*lab.vorticity(points)[:, 1]

    lo, hi = (np.full(len(ray), t*a) for t in (.30, 1.40))
    require(w(center+lo[:, None]*ray).min() > level > w(center+hi[:, None]*ray).max(),
            'ray bracket')
    for _ in range(49):
        mid = (lo+hi)/2
        inside = w(center+mid[:, None]*ray) > level
        lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
    radius = (lo+hi)/2
    offset = radius[:, None]*ray
    rim = center+offset
    require(np.all(rim[:, 1] == 0) and rim[:, 0].max() < 0, 'lab separation')
    velocity = lab.velocity(rim)
    within(velocity[:, 1], 1e-12, 'out of plane')
    result = flux(offset[:, PLANAR], velocity[:, PLANAR], sign, fine)

    # Check the archived geometry and signed circulation without feeding them back.
    sizes = np.tile(radius, orders.radial)
    field = w(center+sizes[:, None]*(nodes @ basis))
    require(field.min() > 0, 'lost positive interior')
    interior = (weights*sizes**2) @ field
    area = 1e6*np.pi*np.mean(radius**2)
    tangent = periodic_derivative(rim)
    oriented = .5e6*sign*integral(np.cross(offset, tangent)[:, 1])
    within(area-float(saved['area_mm2']), 1e-9, 'known area')
    within(oriented-area, 1e-9, 'area orientation')
    rim_error = within(w(rim)/level-1, 1e-10, 'signed level')
    result.update(normal_y=sign, level_s=level, area_mm2=area, oriented_mm2=oriented,
                  x_max_mm=1000*rim[:, 0].max(), rim_relative=rim_error,
                  interior=interior, descent_scaled=None, condition=None)
    if fine:
        descent = -sign*dot(lab.gradient(rim), ray)
        require(descent.min()*a/scale > .02, 'irregular rim')
        condition = level**2*integral(radius/descent)/case.gamma
        require(condition > .1, 'insensitive circulation')
        result.update(descent_scaled=descent.min()*a/scale, condition=condition)
        loop = result['circulation']
        within([interior/case.gamma-fraction, loop/case.gamma-fraction,
                (loop-interior)/case.gamma], 1e-9, 'circulation')
    return result
