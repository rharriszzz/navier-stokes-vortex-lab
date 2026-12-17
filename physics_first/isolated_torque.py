"""R304 exact and R305 floating-point budgets on compact staggered velocities.

Cell (x,y) has its center at h*(x,y). Use arrays indexed by [y,x], with
u on the right face and v on the top face. The reference link calculation
uses finite slices throughout, independently of the periodic flux stencil.
"""
from fractions import Fraction as F
from typing import NamedTuple

import numpy as np

from .disk_circulation import Edges
from .flux_work import power, rates


def stream(psi: np.ndarray, h: F | float) -> Edges:
    """Backward differences of a compact stream function on upper-right corners."""
    return Edges(-np.diff(psi, axis=0, prepend=0)/h,
                 np.diff(psi, axis=1, prepend=0)/h)


def reflect_x(e: Edges) -> Edges:
    """Reflect through the central column of cell centers, including face offsets."""
    u = np.full_like(e.x, F(0))
    u[:, :-1] = -e.x[:, -2::-1]
    return Edges(u, e.y[:, ::-1])


def require_margin(a: np.ndarray, width: int) -> None:
    if any(np.any(side) for side in (a[:width], a[-width:], a[:, :width], a[:, -width:])):
        raise ValueError('insufficient zero margin for isolated torque')


def moment(dm: Edges, h: F | float, origin=(0, 0)) -> F | float:
    """Sum x times vertical load minus y times horizontal load per unit depth.

    The positive half-cell offsets of the two faces are parallel to their
    respective momentum components and drop out of the cross product.
    """
    y, x = np.ogrid[:dm.x.shape[0], :dm.x.shape[1]]
    return h**2 * (((x*h-origin[0])*dm.y).sum() - ((y*h-origin[1])*dm.x).sum())


class Cuts(NamedTuple):
    mass: np.ndarray
    momentum: np.ndarray
    kinetic: np.ndarray
    short_sum: F | float
    long_sum_once: F | float


def tally(f: np.ndarray, u: np.ndarray, axis: int, weight: F | float) -> Cuts:
    """Send each link to every crossed interface without any periodic indexing."""
    f, u = (np.moveaxis(a, axis, -1) for a in (f, u))
    long = weight*(f[..., :-2]+f[..., 1:-1])/2
    short = f[..., :-1].copy()
    short[..., :-1] -= long
    short[..., 1:] -= long
    cuts = np.zeros((3, *f.shape), dtype=f.dtype)
    sums = []
    for distance, mass in ((1, short), (2, long)):
        left, right = u[..., :-distance], u[..., distance:]
        momentum = mass*(left+right)/2
        kinetic = mass*left*right/2
        sums.append(momentum.sum())
        for offset in range(distance):
            cuts[..., offset:offset+mass.shape[-1]] += (mass, momentum, kinetic)
    return Cuts(*(np.moveaxis(a, -1, axis) for a in cuts), *sums)


def corner_prediction(e: Edges, rho: F | float, h: F | float, weight: F | float) -> dict:
    """Summed flux change using second differences of corner means."""
    u = (e.x[:-1, :-1]+e.x[1:, :-1])/2
    v = (e.y[:-1, :-1]+e.y[:-1, 1:])/2
    xx = (u[:, 1:-1]*np.diff(v, n=2, axis=1)).sum()
    yy = (v[1:-1]*np.diff(u, n=2, axis=0)).sum()
    return dict(common=rho*h**2*(u*v).sum(), xx=xx, yy=yy,
                torque=rho*h**2*weight*(xx-yy)/2)


def sparse(a: np.ndarray) -> list:
    """Nonzero [column, row, value] triples, using the original grid indices."""
    return [[int(x), int(y), a[y, x]] for y, x in zip(*np.nonzero(a))]


def transport_budget(e: Edges, rho: F | float, h: F | float, weight: F | float,
                     *, pressure, origin, shifted) -> dict:
    """Compare the conservative rates, finite cut totals and corner identity."""
    for u in e:
        require_margin(u, 4)
    state = rates(e, rho, h, pressure=np.full_like(e.x, pressure), weight=weight)
    for a in (state.density, *state.momentum, *state.face_density):
        require_margin(a, 1)

    cross = {}
    torque_map = np.full_like(e.x, F(0))
    errors = {}
    for i, u in enumerate(e):
        # Independent dual mass flux by averaging in the component direction.
        change = np.zeros((3, *u.shape), dtype=u.dtype)
        for j, v in enumerate(e):
            axis = 1-j
            f = np.full_like(v, F(0))
            if i == 0:
                f[:, :-1] = rho*(v[:, :-1]+v[:, 1:])/2
            else:
                f[:-1] = rho*(v[:-1]+v[1:])/2
            cut = tally(f, u, axis, weight)
            errors[f'mass_{i}{j}'] = abs(cut.mass-f).max()
            for k, a in enumerate((cut.mass, cut.momentum, cut.kinetic)):
                require_margin(a, 1)
                change[k] -= np.diff(a, axis=axis, prepend=0)/h
            if i != j:
                torque_map += (1 if i else -1)*h**2*cut.momentum
                cross['yx' if i else 'xy'] = dict(
                    short=h**2*cut.short_sum, long_once=h**2*cut.long_sum_once,
                    total=h**2*cut.momentum.sum())
        dr, dm = state.face_density[i], state.momentum[i]
        errors[f'continuity_{i}'] = abs(change[0]-dr).max()
        errors[f'momentum_{i}'] = abs(change[1]-dm).max()
        errors[f'work_{i}'] = abs(change[2]-(u*dm-u*u*dr/2)).max()

    return dict(mass_rate=h**2*state.density.sum(), divergence=abs(state.density).max()/rho,
                momentum_rate=[h**2*m.sum() for m in state.momentum],
                power=power(e, state, h), local_errors=errors, cuts=cross,
                torque_by_corner=torque_map,
                torque_rates=moment(state.momentum, h, origin),
                torque_shifted=moment(state.momentum, h, shifted),
                torque_cuts=cross['yx']['total']-cross['xy']['total'],
                prediction=corner_prediction(e, rho, h, weight))


def budget(e: Edges, rho: F, h: F, weight: F) -> dict:
    """R304 exact examples with a sparse list of nonzero corner contributions."""
    row = transport_budget(e, rho, h, weight, pressure=F(3), origin=(0, 0),
                           shifted=(F(7, 3), F(-5, 4)))
    row['torque_by_corner'] = sparse(row['torque_by_corner'])
    return row
