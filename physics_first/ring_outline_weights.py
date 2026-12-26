"""Geometry and signed flux weights for one native patch, independent of width."""
from dataclasses import dataclass
from fractions import Fraction as F

import numpy as np

from .ring_direction_forward import AGREE, METHODS, NORMAL
from .ring_far import ORIGINS
from .ring_grid import partitions, separation
from .ring_grid_check import MID
from .ring_map_check import SETTINGS
from .ring_mixed import FLOOR, upper
from .ring_outline_difference import divided, step
from .ring_outline_geometry import (OFFSETS, ZERO, labels, prepare, shared_coordinates,
                                    translated_grid)
from .ring_radius import require, within
from .ring_shear_inputs import saved
from .ring_velocity_controls import moments
from .ring_velocity_margins import distance, outward
from .ring_velocity_weights import integrated, node_keys, projected

EXTRA = ('gauss_4', 'gauss_8', 'independent', 'relabeled')
TRIALS = (*SETTINGS, *EXTRA)


@dataclass
class Forms:
    """The original or shifted functional and, away from zero, its divided difference."""
    paths: dict
    shared: dict
    weights: dict
    quotient: dict
    radius: float = 0.
    quotient_radius: float = 0.


def order(name):
    return int(name[6:]) if name.startswith('gauss_') else 12


def route(name):
    return 'fine' if name in ('gauss_4', 'gauss_8', 'relabeled') else name


def norm(vector):
    return sum(abs(F(x)) for x in vector.flat)


def geometry(outline, grid, meta, tables):
    """Check all curves before using this patch in any velocity measurement."""
    result = {}
    sign = NORMAL[outline.side]
    require(outline.sign == sign, 'section direction')
    for off in OFFSETS:
        paths, shared = {}, {}
        for origin in ORIGINS:
            curves = {k: outline.curves[origin, k] for k in SETTINGS}
            curves['independent'] = outline.alternate[origin]
            area = float(outline.levels[origin]['area_mm2'])
            for name, curve in curves.items():
                key = origin, name
                paths[key] = prepare(curve, grid, off, sign)
                if name in METHODS:
                    moved = translated_grid(grid, off)
                    shared[key] = prepare(curve, moved, off, sign)
            for model, data in [('outline', paths), ('shared', shared)]:
                gap = separation(data[origin, 'fine'].edges, data[origin, 'independent'].edges)
                for (source, name), split in data.items():
                    if source != origin:
                        continue
                    if name in METHODS:
                        within(split.diagnostics['area_mm2']-area, AGREE, 'translated area')
                    reference = paths if off == ZERO else result[ZERO].paths
                    if model == 'shared':
                        within(separation(split.edges, reference[origin, name].edges), AGREE,
                               'shared grid contacts')
                    tables['support'].append(dict(**meta, **labels(off), origin=origin, model=model,
                        setting=name, sign=sign, **split.diagnostics, split_gap_rad=gap))
        result[off] = Forms(paths, shared, {}, {})
    return result


def charge(changes, drift):
    """Keep every last absolute change, the independent projection and relabeling."""
    last = {key: changes[f'{key}_{mid}'] for key, mid in MID.items()}
    extras = dict(independent=changes['independent'], relabeled=changes['relabeled'], drift=drift)
    within([*last.values(), *extras.values()], FLOOR, 'final numerical change')
    terms = dict(floor=FLOOR, **last, **extras)
    return dict(**terms, subtotal=outward(*terms.values()))


def weight_cost(meta, values, grid, area, tables):
    budgets = {}
    for origin in ORIGINS:
        primary = values[origin, 'fine']
        changes, drift = {}, []
        for name in TRIALS:
            data = values[origin, name]
            changes[name] = distance(primary, data)
            tables['refinements'].append(dict(**meta, origin=origin, setting=name,
                norm_mm=upper(norm(data)), change_mm=changes[name]))
            if name in (*METHODS, 'relabeled'):
                # Translation does not change any affine net. Its difference is zero.
                result = moments(grid, data, np.array([a.mean() for a in grid.axes]), area)
                tables['moments'].append(dict(**meta, origin=origin, setting=name,
                                              target_mm2=area, **result))
                drift.append(result['drift'])
        budgets[origin] = charge(changes, max(drift))
    shift = distance(values['peak', 'fine'], values['line', 'fine'])
    within(shift, FLOOR, 'weight origin difference')
    total = outward(shift, max(r['subtotal'] for r in budgets.values()))
    for origin, row in budgets.items():
        tables['weight_costs'].append(dict(**meta, origin=origin, **row, shift=shift, total=total))
    return total


def make_forms(forms, off, grid, phase, area, meta, tables):
    """Two independent projections, each split at its own translated grid cuts."""
    current, base = forms[off], forms[ZERO]
    errors = []
    for origin in ORIGINS:
        for name in TRIALS:
            key = origin, name
            path = origin, route(name)
            s = current.paths[path]
            relabel = phase if name == 'relabeled' else None
            if name == 'independent':
                w = projected(s.rim, grid, s.edges)
            else:
                w = integrated(s.rim, grid, s.edges, order(name), relabel)
            current.weights[key] = w
            if off != ZERO:
                # Compare derivative integration with two separate endpoint projections.
                original = base.paths[path]
                q = divided(original, s, grid, order(name), relabel)
                t = float(step(off)[1])
                separate = (w-base.weights[key])/t
                # Q and both endpoint sums must use the same quadrature nodes
                # to test the polynomial identity, even at coarse Gauss order.
                cuts = partitions(s.edges, original.edges)
                a = integrated(original.rim, grid, cuts, order(name), relabel)
                b = integrated(s.rim, grid, cuts, order(name), relabel)
                gap = distance(q, (b-a)/t)
                within(gap, AGREE, 'divided basis identity')
                native = distance(t*q, w-base.weights[key])
                within(native, AGREE, 'separate endpoint identity')
                errors.extend([gap, distance(q, separate)])
                current.quotient[key] = separate if name == 'independent' else q
                tables['identities'].append(dict(**meta, origin=origin, setting=name,
                    quotient_error_mm=gap, separate_error_mm=native,
                    separate_quotient_error_mm=errors[-1],
                    endpoint_change_mm=distance(w, base.weights[key])))
            if name in METHODS:
                same = current.shared[key]
                lattice = translated_grid(grid, off)
                local = shared_coordinates(base.paths[key], same, grid, lattice)
                calc = projected if name == 'independent' else integrated
                moved = calc(same.rim, lattice, same.edges)
                gap = distance(moved, base.weights[key])
                within(gap, AGREE, 'shared weights')
                tables['shared_weights'].append(dict(**meta, origin=origin, method=name,
                                                     coordinate_error=local, error_mm=gap))
    current.radius = weight_cost(dict(**meta, form='absolute'), current.weights, grid, area, tables)
    if off == ZERO:
        old = saved('r379/uncertainty', case=meta['case'], side=meta['side'], origin='peak')
        require(current.radius == float(old['total']), 'changed zero weight cost')
    else:
        qcost = weight_cost(dict(**meta, form='divided'), current.quotient, grid, 0., tables)
        current.quotient_radius = outward(max(qcost, outward(base.radius, current.radius)), max(errors))


def resolve(outline, sample, grid, tables):
    meta = dict(case=sample.name, side=outline.side)
    forms = geometry(outline, grid, meta, tables)
    keys = node_keys(grid, sample.phase)
    area = float(outline.levels['peak']['area_mm2'])
    for off, data in forms.items():
        fields = dict(**meta, **labels(off))
        make_forms(forms, off, grid, sample.phase, area, fields, tables)
        peak = data.weights['peak', 'fine'].reshape(-1, 2)
        q = data.quotient.get(('peak', 'fine'), np.zeros_like(peak)).reshape(-1, 2)
        for (i, j), w, v in zip(keys, peak, q, strict=True):
            tables['weights'].append(dict(**fields, i=i, j=j, wx=w[0], wz=w[1], qx=v[0], qz=v[1]))
    return forms
