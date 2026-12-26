"""R384. Forward integration on each displaced outline, without node weights.

Lengths in mm, velocities in mm/s and both line integrals in mm²/s.
The true sampling width only affects the data. Always invert a full cell.
"""
from functools import lru_cache
from math import fsum
from typing import NamedTuple

import numpy as np
from scipy.special import roots_legendre

from .ring_direction_forward import AGREE
from .ring_grid import SHIFT, partitions
from .ring_mixed import H
from .ring_outline_geometry import ZERO, displacement, translated_grid
from .ring_radius import require, within
from .ring_velocity_weights import indices


class Flow(NamedTuple):
    net: float
    loop: float


def cubic(samples, t):
    """Evaluate the cubic with the four given unit-cell averages at −1,0,1,2.

    The means of a + bx + cx² + dx³ at integer r are
    a + c/12 + (b + d/4)r + cr² + dr³. Recover d and c by differencing.
    The centered first difference includes d from r³ and d/4 from averaging.
    """
    left, center, right, last = np.moveaxis(samples, 1, 0)
    d = ((last-right)-2*(right-center)+(center-left))/6
    c = ((right-center)-(center-left))/2
    b = (right-left)/2-1.25*d
    a = center-c/12
    return a+t*(b+t*(c+t*d))


def evaluate(grid, points):
    """Invert the z averages first, then the x averages at the same z."""
    require(grid.h == H and grid.ratio == 1., 'full-square inverse required')
    cells, local = [], []
    for axis, p in zip(grid.axes, points.T, strict=True):
        i = np.searchsorted(axis, p, side='right')-1
        require(np.all((i >= 1) & (i+2 < len(axis))), 'missing velocity stencil')
        cells.append(i[:, None]+np.arange(-1, 3))
        local.append((p-axis[i])/H)
    x, z = local
    block = grid.u[cells[0][:, :, None], cells[1][:, None, :]]
    columns = cubic(block.swapaxes(1, 2), z[:, None, None])
    return cubic(columns, x[:, None])


@lru_cache(None)
def rule(order):
    require(order in (4, 8, 12), 'unexpected quadrature order')
    return roots_legendre(order)


def nodes(cuts, order):
    """Map the Legendre rule from the midpoint of each individual arc."""
    t, w = rule(order)
    mid = (cuts[1:]+cuts[:-1])/2
    half = np.diff(cuts)/2
    return (mid[:, None]+half[:, None]*t).ravel(), (half[:, None]*w).ravel()


def integrate(values, tangent, sign, weights) -> Flow:
    """The clockwise facing curve has outward element (−dz,dx)."""
    require(sign in (-1, 1), 'unknown orientation')
    x, z = values.T
    dx, dz = tangent.T
    return Flow(sign*fsum(weights*(z*dx-x*dz)), fsum(weights*(x*dx+z*dz)))


def forward(split, grid, order=12) -> Flow:
    theta, weights = nodes(split.cuts, order)
    points, tangent = split.rim.path(theta)
    return integrate(evaluate(grid, points), tangent, split.rim.sign, weights)


def difference(left, right, grid) -> Flow:
    """Subtract velocities first. Use all grid cuts of both translated copies."""
    require(left.rim.base is right.rim.base, 'different curves')
    theta, weights = nodes(partitions(left.cuts, right.cuts), 12)
    a, tangent = left.rim.path(theta)
    b, check = right.rim.path(theta)
    require(np.array_equal(tangent, check), 'tangent changed')
    within(a-b-(displacement(left.rim.offset)-displacement(right.rim.offset)),
           AGREE, 'displaced points')
    return integrate(evaluate(grid, a)-evaluate(grid, b), tangent, left.rim.sign, weights)


def controls(split, shared, grid, phase, result, baseline):
    """Keep the same velocities and integer labels when moving the whole map."""
    require(split.rim.offset == shared.rim.offset, 'different matched displacement')
    off = split.rim.offset
    moved = translated_grid(grid, off)
    translated = forward(shared, moved)
    match = within(np.subtract(translated, baseline), AGREE, 'matched translation')
    worst_drift, worst_label = 0., 0.
    new_phase = np.asarray(phase)+[3, -2]
    axes = indices(grid, new_phase)
    for path, native, shift, reference in [(split, grid, ZERO, result),
                                            (shared, moved, off, translated)]:
        shifted = type(grid)(native.axes, grid.u+SHIFT, H)
        drift = within(np.subtract(forward(path, shifted), reference), AGREE, 'uniform drift')
        labels = tuple(H*(i+t)+d for i, t, d in zip(axes, new_phase, displacement(shift),
                                                    strict=True))
        require(all(np.array_equal(a, b) for a, b in zip(labels, native.axes, strict=True)),
                'integer relabeling')
        repeated = forward(path, type(grid)(labels, grid.u, H))
        label = within(np.subtract(repeated, reference), AGREE, 'relabeled integrals')
        worst_drift = max(worst_drift, drift)
        worst_label = max(worst_label, label)
    return dict(matched_net=translated.net, matched_loop=translated.loop,
                matched_error=match, drift=worst_drift, relabeled=worst_label)
