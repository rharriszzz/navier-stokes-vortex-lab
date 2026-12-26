"""Direct interpolation, line integration and exact translated polynomial controls."""
import numpy as np

from .ring_average import square_rule
from .ring_direction_forward import AGREE
from .ring_grid import SHIFT, CartesianRim, TrigRim, quadrature
from .ring_mixed import H
from .ring_outline_difference import direct_change, divided, step
from .ring_outline_geometry import (OFFSETS, ZERO, displacement, labels, prepare,
                                    translated_grid, windows)
from .ring_radius import require, within
from .ring_reconstruct import reconstruction
from .ring_velocity_controls import product
from .ring_velocity_weights import indices, integrated, projected


def forward(split, grid, order=12, independent=False):
    """Integrate u·dn and u·dl directly. Neither sum uses integrated weights."""
    theta, w = quadrature(split.cuts, order)
    p, dl = split.rim.path(theta)
    normal = dl[:, ::-1]*[-split.rim.sign, split.rim.sign]
    u = grid.independent(p) if independent else grid.interpolate(p)
    return tuple(float(w @ np.sum(u*v, axis=1)) for v in (normal, dl))


def check_frame(split, native, phase, off, independent):
    """Also evaluate with shifted velocities and integer addresses on the same data."""
    grid = translated_grid(native, off)
    net, loop = forward(split, grid, independent=independent)
    shifted = type(grid)(grid.axes, grid.u+SHIFT, H)
    drift = within(np.array(forward(split, shifted, independent=independent))-[net, loop],
                   AGREE, 'uniform drift')
    moved = np.asarray(phase)+[3, -2]
    axes = tuple(H*(i+t)+d for i, t, d in zip(indices(native, moved), moved,
                                              displacement(off), strict=True))
    require(all(np.array_equal(a, b) for a, b in zip(axes, grid.axes, strict=True)),
            'changed grid after relabeling')
    other = type(grid)(axes, grid.u, H)
    repeat = forward(split, other, independent=not independent)
    relabel = within(np.array(repeat)-[net, loop], AGREE, 'integer relabeling')
    return dict(net=net, loop=loop, drift=drift, relabeled=relabel)


def polynomial(points, sign, width):
    """Exact samples of an asymmetric polynomial with drift on a centered square."""
    x, z = points.T
    quad = width**2/12
    cube = width**2/4
    a = 3*x+(x*x+quad)+x*(x*x+cube)+sign*(5*z+(z*z+quad)+2*z*(z*z+cube))
    b = 2*z-2*(z*z+quad)+z*(z*z+cube)-sign*(6*x+2*(x*x+quad)+x*(x*x+cube))
    return np.column_stack((a, b))+SHIFT


def exact_disk(radius, width, relative):
    """Mean divergence and oriented curl after applying the full correction."""
    x, z = relative
    variance = radius**2/4+(width**2-H**2)/12
    area = np.pi*radius**2
    net = area*(5+2*x-4*z+3*(x*x+z*z+2*variance))
    loop = area*(11+2*z+4*x+6*z*z+3*x*x+9*variance)
    return net, loop


def circles():
    """Grid-line contacts at the four turns, split and wrap in both orientations."""
    center = np.array([-.25, .125])
    radius, phase = 1., (.5, .25)
    rows = []
    for sign in (1, -1):
        primary = TrigRim(center, sign, np.full(128, radius))
        spline = CartesianRim(center, sign, np.full(1024, radius))
        for width in (0., .1875, .46875, H):
            grid = reconstruction(1.).sample(center, 1.5, (H, *phase),
                                             lambda p: polynomial(p-center, sign, width))
            native = np.stack(np.meshgrid(*grid.axes, indexing='ij'), axis=-1).reshape(-1, 2)
            for method, curve in [('angular', primary), ('spline', spline)]:
                independent = method == 'spline'
                start = prepare(curve, grid, ZERO, sign)
                for off in OFFSETS:
                    windows(grid, phase, width, off)
                    for shared in (False, True):
                        move = off if shared else ZERO
                        data = translated_grid(grid, move)
                        shift = displacement(move)
                        actual = square_rule(native+shift, width, 3,
                                             lambda p: polynomial(p-center-shift, sign, 0.))
                        means = within(actual-grid.u.reshape(-1, 2), AGREE, 'translated means')
                        split = prepare(curve, data, off, sign)
                        require(split.diagnostics['tangencies'] == (4 if move == off else 2),
                                'manufactured contacts')
                        frame = check_frame(split, grid, phase, move, independent)
                        desired = exact_disk(radius, width, displacement(off)-shift)
                        calc = projected if independent else integrated
                        w = calc(split.rim, data, split.edges)
                        net_error = within([frame['net']-desired[0], product(w, grid.u)-desired[0]],
                                           AGREE, 'manufactured flux')
                        loop_error = within(frame['loop']-desired[1], AGREE, 'manufactured loop')
                        change = desired[0]-exact_disk(radius, width, np.zeros(2))[0]
                        direct = signed = 0.
                        if move != off:
                            direct = direct_change(start, split, data, independent)
                            signed = float(step(off)[1])*product(divided(start, split, data), data.u)
                        delta_error = within([direct-change, signed-change], AGREE, 'disk change')
                        rows.append(dict(sign=sign, width_mm=width, method=method,
                            model='shared' if shared else 'outline', **labels(off),
                            tangencies=split.diagnostics['tangencies'], means_error=means,
                            expected_net=desired[0], expected_loop=desired[1], **frame,
                            net_error=net_error, loop_error=loop_error, change=change,
                            direct=direct, signed=signed, delta_error=delta_error))
    return rows
