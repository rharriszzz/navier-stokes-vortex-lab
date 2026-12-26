"""Analytic checks for smooth disks, a slope jump on a diameter and grid contacts."""
from math import acos, asin, pi, sin, sqrt

import numpy as np

from .ring_direction_forward import AGREE
from .ring_grid import CartesianRim, TrigRim
from .ring_mixed import H
from .ring_outline_difference import step
from .ring_outline_forward import polynomial
from .ring_outline_geometry import OFFSETS, ZERO, prepare
from .ring_radius import require, within
from .ring_reconstruct import reconstruction
from .ring_remainder import arc, divided_error, forward, integrated, projected
from .ring_velocity_controls import moments, product
from .ring_velocity_margins import distance

RADIUS = .375


def kink(t):
    """Analytic circular integral when one column of velocity values is one.

    Active on x>0, where u=(v³−5v/4)/6 and v=x/H. For the jump alone
    integrate x times the distance past the edge over the traversed strip.
    """
    b = RADIUS
    d = H*t
    require(0 < abs(d) < min(b, H-b), 'control displacement')

    def net(h):
        c = -h/b
        a = acos(c)
        v = [2*a, 2*sin(a)]
        for k in range(2, 5):
            v.append((2*sin(a)*c**(k-1)+(k-1)*v[k-2])/k)
        return b/6*((b**3*v[4]+3*b*b*h*v[3]+3*b*h*h*v[2]+h**3*v[1])/H**3
                    -1.25*(b*v[2]+h*v[1])/H)

    first = b*(4*(b/H)**2-2.5)/6
    full = net(d)-net(0.)-t*first
    h = abs(d)
    root = sqrt(b*b-h*h)
    i1 = h*h/(b+root)
    i2 = (b*b*asin(h/b)-h*root)/2
    jump = np.sign(t)*5/12*(abs(t)*i1-i2/H)
    return 2*np.array([full-jump, jump])/(t*t)


def fields():
    """First four cases have simultaneous tangencies. The last has a known derivative jump."""
    center = np.array([-.25, .125])
    phase = (.5, .25)
    for width in (0., .1875, .46875, H):
        g = reconstruction(1.).sample(center, 1.5, (H, *phase), lambda p: polynomial(p-center, 1, width))
        yield 'smooth', center, phase, 1., width, g
    for axis in (0, 1):
        def column(p):
            return (p[:, axis] == 1.)[:, None]*np.eye(2)[axis]
        g = reconstruction(1.).sample(np.zeros(2), 1.5, (H, 0., 0.), column)
        yield 'kink_'+'xz'[axis], np.zeros(2), (0., 0.), RADIUS, None, g


def controls():
    for field, center, phase, radius, width, grid in fields():
        for name, cls, n in [('angular', TrigRim, 128), ('spline', CartesianRim, 1024)]:
            for sign in (1, -1):
                curve = cls(center, sign, np.full(n, radius))
                base = prepare(curve, grid, ZERO, sign)
                for pos, off in enumerate(OFFSETS[1:], start=1):
                    end = prepare(curve, grid, off, sign)
                    axis, t = step(off)
                    if field == 'smooth':
                        require(base.diagnostics['tangencies'] == 4 and end.diagnostics['tangencies'] == 2,
                                'disk tangent')
                        goals = [6*pi*H**2, 0.]
                    elif 'xz'[axis] == field[-1]:
                        goals = kink(float(t))
                    else:
                        goals = [0., 0.]
                    path = arc(base, end, grid)
                    q = integrated(path, grid.u.shape)
                    p = projected(path, grid.u.shape)
                    err = within(divided_error(base, end, grid, 12, None, q), AGREE, 'disk divided identity')
                    direct = forward(path, grid.u)
                    for k, part in enumerate(('smooth', 'jump')):
                        result = [product(q[k], grid.u), product(p[k], grid.u), sum(direct[k])]
                        discrepancy = within(np.array(result)-goals[k], AGREE, 'manufactured remainder')
                        gap = within(distance(q[k], p[k]), AGREE, 'disk monomials')
                        yield dict(field=field, width_mm=width, sign=sign, method=name, position=pos,
                            part=part, contacts=base.diagnostics['tangencies'],
                            crossings=int(path.crosses.sum()), expected=goals[k],
                            value=result[0], alternate=result[1], forward=result[2],
                            error=discrepancy, gap=gap, divided=err, **moments(grid, q[k], center, 0.))
