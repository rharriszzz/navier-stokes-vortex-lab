"""R383. Translate a known curve in the x,z plane without changing the field.

Offsets in the archive are integer micrometres. Geometry uses millimetres.
"""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from .ring_direction_forward import AGREE
from .ring_grid import TAU, CartesianRim, TrigRim, partitions, quadrature
from .ring_mixed import H
from .ring_radius import require, within
from .ring_velocity_weights import indices

ZERO = (0, 0)
OFFSETS = (ZERO, (-1, 0), (1, 0), (0, -1), (0, 1))


def displacement(offset):
    require(offset in OFFSETS, 'unlisted displacement')
    return np.asarray(offset, dtype=float)/1000


def labels(offset):
    return dict(dx_um=offset[0], dz_um=offset[1])


@dataclass(frozen=True)
class Copy:
    base: object
    offset: tuple

    @property
    def sign(self):
        return self.base.sign

    @property
    def center(self):
        return self.base.center+displacement(self.offset)

    @property
    def knots(self):
        return self.base.knots

    def path(self, theta):
        points, dl = self.base.path(theta)
        return points+displacement(self.offset), dl


@dataclass(frozen=True)
class Split:
    rim: Copy
    edges: np.ndarray
    diagnostics: dict

    @property
    def cuts(self):
        return partitions(self.rim.knots, self.edges)


@lru_cache(maxsize=128)
def extrema(curve, axis):
    """Two extrema from convexity or all roots of the spline derivative."""
    if isinstance(curve, TrigRim):
        a, b, va, vb = curve.turns[axis]
        candidates = [(va, a % TAU), (vb, b % TAU)]
    else:
        require(isinstance(curve, CartesianRim), 'unknown outline')
        coord = curve.xz[axis]
        turns = coord.derivative().roots(extrapolate=False)
        require(np.isfinite(turns).all(), 'flat Cartesian arc')
        roots = partitions(turns % TAU)[1:-1]
        if np.any(np.minimum(turns, TAU-turns) <= 2e-13):
            roots = np.r_[0., roots]
        require(len(roots) == 2, 'Cartesian turn count')
        candidates = list(zip(coord(roots), roots, strict=True))
    return sorted(candidates)


def contacts(curve, axes, delta):
    """Split at every crossing and isolated contact, including the periodic seam."""
    cuts, touches, clearance, residual = [], 0, [], 0.
    for axis, physical in enumerate(axes):
        lines = physical-delta[axis]
        turns = extrema(curve, axis)
        (lo, _), (hi, _) = turns
        # The tensor rule needs indices cell−1 through cell+2 everywhere.
        clearance += [lo-lines[1], lines[-2]-hi]
        require(min(clearance) > 1e-11, 'insufficient native stencil support')
        tangent = np.zeros(len(lines), dtype=bool)
        for value, angle in turns:
            near = np.flatnonzero(np.abs(lines-value) <= 2e-13)
            if len(near):
                i, = near
                # Do not replace two very close crossings by a single touch.
                require(lines[i] == value, 'ambiguous near-tangency')
                tangent[i] = True
                point, slope = curve.path([angle])
                within(slope[0, axis], 1e-10, 'tangency slope')
                residual = max(residual, abs(point[0, axis]-lines[i]))
                touches += 1
                cuts.append(angle)
        crossed = lines[(lines > lo) & (lines < hi) & ~tangent]
        selected = [np.empty(0), np.empty(0)]
        selected[axis] = crossed
        roots = curve.edges(selected)
        require(len(roots) == 2*len(crossed), 'missing grid intersection')
        if len(roots):
            hits = np.sort(curve.path(roots)[0][:, axis])
            gap = within(hits-np.repeat(crossed, 2), 1e-11, 'intersection location')
            residual = max(residual, gap)
            cuts.extend(roots)
    return np.sort(cuts), dict(edges=len(cuts), tangencies=touches,
                               clearance_mm=min(clearance), edge_error_mm=residual)


def prepare(curve, grid, offset, sign):
    """Validate support, cells and the signed normal before any flux integration."""
    require(sign in (-1, 1) and curve.sign == sign, 'changed orientation')
    require(grid.h == H and grid.ratio == 1. and
            grid.u.shape == (*map(len, grid.axes), 2) and np.isfinite(grid.u).all() and
            all(len(a) >= 4 and np.max(abs(np.diff(a)-H)) < 1e-12 for a in grid.axes),
            'invalid native grid')
    rim = Copy(curve, offset)
    edges, info = contacts(curve, grid.axes, displacement(offset))
    split = Split(rim, edges, info)
    cuts = split.cuts
    mid = rim.path((cuts[1:]+cuts[:-1])/2)[0]
    cells = np.floor(grid.index(mid)).astype(int)
    require((cells >= 1).all() and (cells+2 < grid.u.shape[:2]).all(), 'short native stencil')
    theta, w = quadrature(cuts, 12)
    xz, dl = rim.path(theta)
    local = grid.index(xz)-np.repeat(cells, 12, axis=0)
    require(local.min() >= -1.e-10 and local.max() <= 1+1.e-10, 'unsplit native arc')
    dot = np.sum((xz-rim.center)*dl[:, ::-1]*[-sign, sign], axis=1)
    require(np.min(dot) > 0, 'normal is not outward')
    info.update(arcs=len(mid), outward=np.min(dot), area_mm2=float(.5*(w @ dot)))
    return split


def translated_grid(grid, offset):
    axes = tuple(a+d for a, d in zip(grid.axes, displacement(offset), strict=True))
    return type(grid)(axes, grid.u, grid.h)


def shared_coordinates(original, translated, native, moved):
    """Check the translated cell labels and coordinates at identical path parameters."""
    theta, _ = quadrature(original.cuts, 12)
    p, v = original.rim.path(theta)
    q, w = translated.rim.path(theta)
    require(np.array_equal(v, w), 'changed line element')
    a, b = native.index(p), moved.index(q)
    require(np.array_equal(np.floor(a), np.floor(b)), 'changed shared stencil')
    return within(a-b, AGREE, 'relative grid coordinates')


def windows(grid, phase, width, offset):
    """Translate the native lattice and both actual and assumed window footprints."""
    require(0 <= width <= H, 'sampling width')
    ix = indices(grid, phase)
    shared = translated_grid(grid, offset)
    require(shared.u is grid.u, 'resampled translated grid')
    base = np.stack(np.meshgrid(*grid.axes, indexing='ij'), axis=-1)
    moved = np.stack(np.meshgrid(*shared.axes, indexing='ij'), axis=-1)
    d = displacement(offset)
    check = within(moved-base-d, AGREE, 'node translation')
    for a, p, index, k, shift in zip(shared.axes, phase, ix, (3, -2), d, strict=True):
        check = max(check, within(a-H*((index-k)+(p+k))-shift, AGREE, 'label translation'))
    square = .5*np.array([[-1., -1.], [1., -1.], [1., 1.], [-1., 1.]])
    area_error = 0.
    for span in (width, H):
        vertices = base[..., None, :]+span*square+d
        check = max(check, within(vertices-moved[..., None, :]-span*square, AGREE, 'windows'))
        sides = vertices[..., (1, 3), :]-vertices[..., :1, :]
        area_error = max(area_error, within(np.linalg.det(sides)-span**2, AGREE, 'window area'))
    return dict(position_error_mm=check, area_error_mm2=area_error)
