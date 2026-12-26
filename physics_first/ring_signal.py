"""R394. Oriented circulation, measured along the tangent and as a normal flux.

Use σ = +1 on the facing side and −1 on the far side. Its outward
normal measure is σ(−dz,dx). The field σ(−u_z,u_x) has flux u·dl.
"""
from dataclasses import replace
from math import pi

import numpy as np

from .ring_direction_forward import AGREE, quarter
from .ring_gain import components
from .ring_grid import CartesianRim, TrigRim, partitions, quadrature
from .ring_mixed import H
from .ring_outline_difference import step
from .ring_outline_geometry import OFFSETS, ZERO, prepare
from .ring_radius import require, within
from .ring_remainder import arc, forward as curve_forward, integrated, projected
from .ring_remainder_controls import fields, kink
from .ring_tangent import evaluate, forward, integrated as derivative
from .ring_velocity_controls import product


def turned(grid, sign):
    require(sign in (-1, 1), 'orientation')
    return type(grid)(grid.axes, sign*quarter(grid.u), grid.h)


def rotate(patch, sign):
    grids = {n: turned(g, sign) for n, g in patch.grids.items()}
    u = {k: (-sign*z, sign*x) for k, (x, z) in patch.velocity.items()}
    return replace(patch, grids=grids, velocity=u, flux=components(patch.weights, u))


def along(split, grid, n=12):
    """Derivative of the original velocity integrated against the actual tangent."""
    t, w = quadrature(split.cuts, n)
    p, dl = split.rim.path(t)
    u, grad = evaluate(grid, p)
    return np.einsum('n,nai,ni->ai', w, grad, dl), np.einsum('n,ni,ni->', w, u, dl)


def measure(base, moved, path, n=12):
    """Recover dl directly on the joined partition and verify the original normal."""
    require(base.rim.base is moved.rim.base, 'different rim')
    t, w = quadrature(partitions(base.cuts, moved.cuts), n)
    _, dl = base.rim.path(t)
    tangent = w[:, None]*dl
    require(np.array_equal(base.rim.sign*quarter(tangent), path.measure), 'orientation of arc')
    return tangent


def disks():
    for name, center, _phase, b, width, g in fields():
        if name.startswith('kink_'):
            # The corresponding unrotated velocity is −J times the column field.
            g = turned(g, -1)
        yield name, center, b, width, g
        if name == 'smooth' and width == H:
            x, z = np.meshgrid(*g.axes, indexing='ij')
            x, z = x-center[0], z-center[1]
            # Full-square average of (z,−x)(3−x²−z²).
            u = np.stack((z, -x), axis=-1)*(3-x*x-z*z-H**2/3)[..., None]
            yield 'swirl', center, b, width, type(g)(g.axes, u, H)


def analytic(name, axis, t, b):
    """Derivative in cells and the two mean second derivatives for σ = +1."""
    area = pi*b*b
    if name == 'smooth':
        return area*H*(4, 2)[axis], [area*H**2*(6, 12)[axis], 0.]
    if name == 'swirl':
        return 0., [-8*area*H**2, 0.]
    require(name in ('kink_x', 'kink_z'), 'manufactured field')
    if name[-1] != 'xz'[axis]:
        return 0., [0., 0.]
    return b*(4*(b/H)**2-2.5)/6, kink(float(t))


def controls():
    for field, center, b, width, g in disks():
        for mode, cls, n in [('angular', TrigRim, 128), ('spline', CartesianRim, 1024)]:
            for sign in (1, -1):
                curve = cls(center, sign, np.full(n, b))
                base = prepare(curve, g, ZERO, sign)
                v = turned(g, sign)
                weights = derivative(base, g)
                direct, start = along(base, g)
                normal, curl, _ = forward(base, v)
                for i, off in enumerate(OFFSETS[1:], 1):
                    end = prepare(curve, g, off, sign)
                    a, t = step(off)
                    path = arc(base, end, g)
                    q, p = integrated(path, g.u.shape), projected(path, g.u.shape)
                    tangent = replace(path, measure=measure(base, end, path))
                    native = curve_forward(tangent, g.u)
                    across = curve_forward(path, v.u)
                    _, final = along(end, g)
                    first, second = analytic(field, a, t, b)
                    expected = sign*np.array([first, *second])
                    target = float(t)*expected[0]+float(t*t/2)*sum(expected[1:])
                    change = final-start
                    delta = within(change-target, AGREE, 'disk circulation change')
                    methods = [[sum(direct[a]), sum(normal[a]), product(weights[a], v.u), sum(curl[a])]]
                    for j in range(2):
                        methods.append([sum(native[j]), sum(across[j]), product(q[j], v.u),
                                        product(p[j], v.u)])
                    for part, values, goal in zip(('slope', 'smooth', 'jump'), methods, expected, strict=True):
                        error = within(np.array(values)-goal, AGREE, 'disk orientation and response')
                        yield dict(field=field, width_mm=width, sign=sign, method=mode, position=i,
                            part=part, expected=goal, tangent=values[0], normal=values[1], node=values[2],
                            other=values[3], error=error, target=target, change=change, discrepancy=delta)
