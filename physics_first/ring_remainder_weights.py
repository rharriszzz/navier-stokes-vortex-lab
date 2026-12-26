"""R393. Compare the two integrated terms and the independent endpoint identity."""
from dataclasses import dataclass
from fractions import Fraction as F

import numpy as np

from .ring_direction_forward import AGREE
from .ring_far import ORIGINS
from .ring_mixed import FLOOR, upper
from .ring_opposite_inputs import layout
from .ring_outline_difference import step
from .ring_outline_geometry import OFFSETS, ZERO, labels
from .ring_outline_measure import PRIMARY
from .ring_outline_weights import TRIALS, norm, order, route, weight_cost
from .ring_radius import require, within
from .ring_radius_check import read
from .ring_remainder import PARTS, arc, divided_error, integrated, projected
from .ring_shear_inputs import saved
from .ring_tangent import integrated as derivative
from .ring_tangent import projected as spline_derivative
from .ring_velocity_margins import distance, outward
from .ring_velocity_weights import gather, node_keys
from .ring_velocity_weights import integrated as endpoint
from .ring_velocity_weights import projected as spline_endpoint


@dataclass
class Remainder:
    paths: dict
    values: dict
    radii: tuple
    agreement: float
    keys: list
    scale: F


def native(base, sample, grid):
    """Original weights and derivatives on their own native cuts."""
    result = {}
    for o in ORIGINS:
        for n in TRIALS:
            s = base.paths[o, route(n)]
            phase = sample.phase if n == 'relabeled' else None
            if n == 'independent':
                w = spline_endpoint(s.rim, grid, s.edges)
                q = spline_derivative(s, grid)
            else:
                w = endpoint(s.rim, grid, s.edges, order(n), phase)
                q = derivative(s, grid, order(n), phase)
            result[o, n] = w, q
    return result


def build(meta, sample, grid, lattice, start, pos, keys, tables):
    off = OFFSETS[pos]
    axis, t = step(off)
    scale = t*t/2
    fields = dict(**meta, position=pos)
    z, d = lattice.forms[ZERO], lattice.forms[off]
    paths, values, errors, independent = {}, {}, [], []
    for o in ORIGINS:
        for n in TRIALS:
            a, b = (p.paths[o, route(n)] for p in (z, d))
            phase = sample.phase if n == 'relabeled' else None
            p = paths[o, n] = arc(a, b, grid, order(n), phase)
            w = integrated(p, grid.u.shape)
            v = projected(p, grid.u.shape)
            gaps = [distance(c, h) for c, h in zip(w, v, strict=True)]
            within(gaps, AGREE, 'separate curvature terms')
            independent.append(gaps)
            use = values[o, n] = v if n == 'independent' else w
            same = divided_error(a, b, grid, order(n), phase, use)
            within(same, AGREE, 'divided curvature identity')
            first, slope = start[o, n]
            final = (spline_endpoint(b.rim, grid, b.edges) if n == 'independent' else
                     endpoint(b.rim, grid, b.edges, order(n), phase))
            total = use[0]+use[1]
            change = final-first-float(t)*slope[axis]
            residual = distance(float(scale)*total, change)
            within(residual, AGREE, 'endpoint remainder identity')
            amplified = max(upper(F(residual)/scale), distance(total, change/float(scale)))
            errors.append((same, amplified))
            tables['identities'].append(dict(**fields, origin=o, setting=n, crossings=int(p.crosses.sum()),
                points=len(p.fraction), smooth=gaps[0], jump=gaps[1], divided=same,
                native=residual, amplified=amplified))
    common, amplified = map(max, zip(*errors, strict=True))
    agreement = outward(common, amplified)
    prior = [float(saved('r383/weight_costs', **meta, **labels(k), form='absolute',
                         origin='peak')['total']) for k in (ZERO, off)]
    prior.append(float(saved('r392/radii', **meta, axis='xz'[axis])['radius']))
    require(min(prior) >= FLOOR, 'original radius')
    floor = outward(*prior)
    radii = []
    for j, part in enumerate(PARTS):
        group = dict(**fields, part=part)
        refined = weight_cost(group, {k: u[j] for k, u in values.items()}, grid, 0., tables)
        methods = max(pair[j] for pair in independent)
        radius = outward(max(refined, floor), methods)
        radii.append(radius)
        tables['radii'].append(dict(**group, start=prior[0], end=prior[1], slope=prior[2],
            floor_sum=floor, refined=refined, methods=methods, radius=radius,
            norm=norm(values[PRIMARY][j]), divided=common, amplified=amplified, agreement=agreement))
        records = [gather(keys, values[o, n][j]) for o, n in
                   [PRIMARY, ('line', 'fine'), ('peak', 'independent'), ('line', 'independent')]]
        for i, k in keys:
            row = dict(**group, i=i, j=k)
            for prefix, matrix in zip(('w', 'line_', 'spline_', 'line_spline_'), records, strict=True):
                row[prefix+'x'], row[prefix+'z'] = matrix[i, k]
            tables['weights'].append(row)
    return Remainder(paths, values, tuple(radii), agreement, keys, scale)


def resolve(outline, sample, grid, tables):
    meta = dict(case=sample.name, side=outline.side)
    lattice = layout(outline, sample, grid)
    keys = node_keys(grid, sample.phase)
    start = native(lattice.forms[ZERO], sample, grid)
    u, v = start[PRIMARY]
    base = gather(keys, u)
    require(all(tuple(base[i]) == lattice.weights[ZERO][PRIMARY][i] for i in keys), 'original endpoints')
    rows = [r for r in read('r392/weights.csv') if all(r[k] == val for k, val in meta.items())]
    for k, axis in enumerate('xz'):
        saved_weights = {(int(r['i']), int(r['j'])): (float(r['wx']), float(r['wz']))
                         for r in rows if r['axis'] == axis}
        current = gather(keys, v[k])
        require(current.keys() == saved_weights.keys() and
                all(tuple(current[i]) == saved_weights[i] for i in keys), 'derivative weights')
    return {pos: build(meta, sample, grid, lattice, start, pos, keys, tables) for pos in range(1, 5)}
