"""Independent checks on the signed flux functional and its numerical sensitivity."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import fsum

import numpy as np

from .ring_average import square_rule
from .ring_far import ORIGINS
from .ring_grid import (SHIFT, CartesianRim, Trace, TrigRim, quadrature, separation)
from .ring_grid_check import MID
from .ring_map_check import SETTINGS
from .ring_mixed import FLOOR, H, upper
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_reconstruct import reconstruction
from .ring_velocity_margins import distance, outward
from .ring_velocity_weights import integrated, projected


def product(weights, values) -> float:
    require(weights.shape == values.shape, 'inconsistent velocity grid')
    return fsum((weights*values).flat)


def moments(grid, weights, center, area) -> dict:
    """Test constants and all four entries of a velocity gradient."""
    xz = np.stack(np.meshgrid(*grid.axes, indexing='ij'), axis=-1)-center
    response = [sum(map(F, w.flat)) for w in np.moveaxis(weights, -1, 0)]
    drift = upper(sum(map(abs, response)))
    within(drift, 1.e-8, 'constant velocity')
    affine = weights.reshape(-1, 2).T @ xz.reshape(-1, 2)
    defect = within(affine-area*np.eye(2), 1.e-8, 'affine flux')
    return dict(unit_x=float(response[0]), unit_z=float(response[1]), drift=drift,
                affine=defect)


def disks(cases) -> list:
    """Displaced circles of both orientations, affine and cubic flux from true means."""
    center = np.array([2.117, -.386])
    radius = 1.24
    area = np.pi*radius**2
    expected = area*(5+1.5*radius**2)

    def velocity(points):
        x, z = (points-center).T
        return SHIFT+np.column_stack((x**3+3*x-2*z**3, z**3+2*z+x**3))

    rows = []
    for case in cases:
        grid = reconstruction(1.).sample(center, radius, (H, *case.phase),
                                         lambda p: square_rule(p, H, 4, velocity))
        for orientation in (1, -1):
            rim = TrigRim(center, orientation, np.full(128, radius))
            other = CartesianRim(center, orientation, np.full(512, radius))
            primary = integrated(rim, grid, rim.edges(grid.axes))
            independent = projected(other, grid, other.edges(grid.axes))
            gap = within(distance(primary, independent), FLOOR, 'disk coefficients')
            for method, w in [('angular', primary), ('spline', independent)]:
                flux = product(w, grid.u)
                error = within(flux-expected, FLOOR, 'disk flux')
                rows.append(dict(case=case.name, orientation=orientation, method=method,
                                 expected=expected, flux=flux, error=error, distance=gap,
                                 **moments(grid, w, center, area)))
    return rows


@dataclass
class Side:
    weights: dict
    error: float


def resolve(outline, case, grid, tables) -> Side:
    """Measure changes to complete coefficient vectors, including the origin shift."""
    cache = AxisCuts()
    rows, charges = {}, {}
    for origin in ORIGINS:
        meta = dict(**outline.meta(), case=case.name, origin=origin)
        values = rows[origin] = {}
        for name in SETTINGS:
            curve = outline.curves[origin, name]
            edges = cache.get(curve, grid.axes)
            values[name] = integrated(curve, grid, edges)
        rim, other = outline.curves[origin, 'fine'], outline.alternate[origin]
        edges = cache.get(rim, grid.axes)
        alternate = cache.get(other, grid.axes)
        edge_shift = separation(edges, alternate)
        for order in (4, 8):
            values[f'gauss_{order}'] = integrated(rim, grid, edges, order)
        values['independent'] = projected(other, grid, alternate)
        values['relabeled'] = integrated(rim, grid, edges, relabeled=case.phase)
        fine = values['fine']
        changes = {}
        for name, w in values.items():
            delta = changes[name] = distance(fine, w)
            tables['refinements'].append(dict(**meta, setting=name,
                norm_mm=upper(sum(abs(F(x)) for x in w.flat)), change_mm=delta))
        area = float(outline.levels[origin]['area_mm2'])
        drift = []
        for name in ('fine', 'independent', 'relabeled'):
            props = moments(grid, values[name], rim.center, area)
            tables['moments'].append(dict(**meta, method=name, edges=len(edges),
                edge_shift=edge_shift, area_mm2=area, **props))
            drift.append(props['drift'])
        last = {key: changes[f'{key}_{mid}'] for key, mid in MID.items()}
        extra = dict(independent=changes['independent'], relabeled=changes['relabeled'],
                     drift=max(drift))
        within([*last.values(), *extra.values()], FLOOR, 'final weight change')
        costs = dict(floor=FLOOR, **last, **extra)
        charges[origin] = dict(**costs, subtotal=outward(*costs.values()))
    shift = distance(rows['peak']['fine'], rows['line']['fine'])
    within(shift, FLOOR, 'origin change of weight vector')
    cost = outward(shift, max(r['subtotal'] for r in charges.values()))
    for origin, budget in charges.items():
        tables['uncertainty'].append(dict(**outline.meta(), case=case.name, origin=origin,
                                           **budget, shift=shift, total=cost))
    return Side(rows, cost)


def trace(rim, grid, values, independent: bool) -> float:
    """Run the forward interpolation on the prescribed field, without using the weights."""
    data = type(grid)(grid.axes, values, H)
    path = Trace(rim, data, rim.edges(data.axes), independent)
    theta, q = quadrature(path.cuts, 12)
    return float(q @ path.rates(theta)[0])
