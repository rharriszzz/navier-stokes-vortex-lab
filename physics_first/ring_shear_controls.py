"""Independent manufactured check of oblique supports and line integration."""
from fractions import Fraction as F

import numpy as np
from scipy.special import roots_legendre

from .ring_direction_forward import AGREE, METHODS, STRESS
from .ring_grid import SHIFT, CartesianRim, TrigRim
from .ring_mixed import H
from .ring_phase import AxisCuts
from .ring_radius import within
from .ring_reconstruct import reconstruction
from .ring_shear_forward import ArcIntegral, push

CENTER = np.array([2.117, -.386])
RADIUS = 1.24
PHASE = (.5, .25)


def cubic(points, sign, width=0.):
    """Average a cubic on a native square, using <X³> = X³ + X w²/4."""
    x, z = np.moveaxis(points-CENTER, -1, 0)
    a = 3*x+sign*(5*z+2*z*(z*z+width**2/4))
    b = 2*z-sign*(6*x+x*(x*x+width**2/4))
    return np.stack((a, b), axis=-1)+SHIFT


def parallelogram_means(grid, sign, k, g):
    """Integrate in the mapped plane using the two physical window edges."""
    native = np.stack(np.meshgrid(*grid.axes, indexing='ij'), axis=-1)
    mapped = push(native, g)
    dx, dz = mapped[1, 0]-mapped[0, 0], mapped[0, 1]-mapped[0, 0]
    t, w = roots_legendre(3)
    # Change variables back only for evaluating the manufactured field.
    geometry = np.array([[1., float(g)], [0., 1.]])
    velocity = np.array([[1., float(k)], [0., 1.]])
    means = np.zeros_like(mapped)
    for i, a in enumerate(t):
        for j, b in enumerate(t):
            p = mapped+(a*dx+b*dz)/2
            physical = cubic(p @ np.linalg.inv(geometry).T, sign) @ velocity.T
            means += w[i]*w[j]/4*physical
    return means


def circles() -> list:
    """Obtain the two integrals from the mean Jacobian, without grid weights."""
    rows, cache = [], AxisCuts()
    area = np.pi*RADIUS**2
    second = RADIUS**2/4
    for sign in (1, -1):
        jacobian = np.array([[3., sign*(5+6*second)], [-sign*(6+3*second), 2.]])
        grid = reconstruction(1.).sample(CENTER, RADIUS, (H, *PHASE),
                                         lambda p: cubic(p, sign, H))
        for method in METHODS:
            alt = method == 'independent'
            curve = (CartesianRim(CENTER, sign, np.full(1024, RADIUS)) if alt
                     else TrigRim(CENTER, sign, np.full(128, RADIUS)))
            arc = ArcIntegral(curve, grid, PHASE, H, cache, alt)
            for k in (F(0), -STRESS, STRESS):
                for model, g in [('velocity', F(0)), ('shared', k)]:
                    means = parallelogram_means(grid, sign, k, g)
                    gap = within(means-push(grid.u, k), AGREE, 'manufactured windows')
                    position = np.array([[1., float(g)], [0., 1.]])
                    velocity = np.array([[1., float(k)], [0., 1.]])
                    jac = velocity @ jacobian @ np.linalg.inv(position)
                    net = area*np.trace(jac)
                    loop = sign*area*(jac[0, 1]-jac[1, 0])
                    result = arc.measure(k, g, area, net, loop)
                    rows.append(dict(sign=sign, method=method, model=model, k=k, g=g,
                                     radius=RADIUS, mean_error=gap, **result))
    return rows
