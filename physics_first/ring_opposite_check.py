"""R384. Opposite 1 µm displacements on the ten original 9 mm measurements."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_direction_forward import AGREE, METHODS
from .ring_far import ORIGINS
from .ring_gain_forward import discrepancy
from .ring_gain_inputs import frozen
from .ring_grid_check import verify_manifest
from .ring_map_check import SETTINGS
from .ring_opposite import (MODELS, assignment, compare, divided_change, equal_reference,
                            evaluate_assignment, opposite)
from .ring_opposite_controls import circles
from .ring_opposite_forward import controls, difference, forward
from .ring_opposite_inputs import layout, sections
from .ring_outline_check import recover
from .ring_outline_geometry import OFFSETS, ZERO
from .ring_outline_measure import PRIMARY
from .ring_outline_weights import order, route
from .ring_radius import require
from .ring_radius_check import read
from .ring_shear_inputs import saved
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_velocity_sites import common_values, response
from .ring_velocity_weights import contrast


def forward_pairs(sample, patches, layouts, tables):
    """Use the actual split for each side, width, displacement and refinement."""
    meta = dict(case=sample.name, width_mm=sample.width)
    old = {(r['side'], int(r['dx_um']), int(r['dz_um']), r['origin'], r['setting']): r
           for r in read('r383/forward.csv') if r['case'] == sample.name and
           float(r['width_mm']) == sample.width}
    measurements, checks = {}, {}
    for d in OFFSETS:
        for origin in ORIGINS:
            for name in (*SETTINGS, 'gauss_4', 'gauss_8', 'independent'):
                key = origin, name
                pair, previous, errors = [], [], {}
                for side, off in zip(SIDES, (d, opposite(d)), strict=True):
                    grid = patches[side].grids[SETTINGS.get(name, SETTINGS['fine']).source]
                    form = layouts[side].forms[off]
                    split = form.paths[origin, route(name)]
                    value = forward(split, grid, order(name))
                    prior = old.pop((side, *off, *key))
                    previous.append(F(float(prior['net'])))
                    pair.append(F(value.net))
                    errors[side+'_error'] = discrepancy(value.net, previous[-1], AGREE)
                    errors[side+'_loop_error'] = discrepancy(value.loop, float(prior['loop']), AGREE)
                    if name in METHODS:
                        measurements[side, off, key] = value
                        checks[side, off, key] = controls(split, form.shared[key], grid, sample.phase,
                                                          value, measurements[side, ZERO, key])
                total = pair[0]-pair[1]
                gap = discrepancy(total, previous[0]-previous[1], AGREE)
                tables['forward'].append(dict(**meta, **assignment(d), origin=origin, setting=name,
                    facing=float(pair[0]), far=float(pair[1]), contrast=float(total),
                    **errors, contrast_error=gap))
    require(not old, 'incomplete forward comparison')
    return measurements, checks


def projections(sample, patches, original, layouts, parts, direct, checks, tables):
    """Subtract before the dot product in all four projections, not just at peak."""
    meta = dict(case=sample.name, width_mm=sample.width)
    values = common_values({s: patch.velocity for s, patch in patches.items()})
    for key, initial in original.items():
        baseline = contrast(*(parts[s][ZERO].weights[key] for s in SIDES))
        require(response(baseline, values) == sum(initial), 'original projection')
        for d in OFFSETS:
            back = opposite(d)
            a, b = parts['facing'][d], parts['far'][back]
            weights = contrast(a.weights[key], b.weights[key])
            signed = response(weights, values)
            delta = signed-sum(initial)
            require(signed == a.net[key]-b.net[key], 'signed weight subtraction')
            net = F(direct['facing', d, key].net)-F(direct['far', back, key].net)
            common = F(a.common[key])-F(b.common[key])
            base = F(direct['facing', ZERO, key].net)-F(direct['far', ZERO, key].net)
            ca, cb = checks['facing', d, key], checks['far', back, key]
            # The matched control translates the entire lattice by one vector,
            # even though the test pair moves over that lattice in opposite ways.
            same = checks['far', d, key]
            shared = F(ca['matched_net'])-F(same['matched_net'])
            fields = dict(**meta, **assignment(d), origin=key[0], method=key[1])
            records = dict(net=signed, delta=delta, forward=float(net), direct_delta=float(net-base),
                           common_delta=float(common), net_error=discrepancy(net, signed, AGREE),
                           delta_error=discrepancy(net-base, delta, AGREE),
                           common_error=discrepancy(common, delta, AGREE),
                           matched_net=float(shared), matched_gap=discrepancy(shared, sum(initial), AGREE))
            tables['projections'].append(dict(**fields, nodes=len(values), **records,
                **{k: max(ca[k], cb[k], same[k]) for k in ('matched_error', 'drift', 'relabeled')}))
            if key == PRIMARY:
                result = divided_change(d, layouts['facing'].divided[d], layouts['far'].divided[back],
                                        weights, baseline, values)
                require(result['delta'] == delta, 'signed change at common addresses')
                tables['divided'].append(dict(**meta, **assignment(d), nodes=len(values), **result))


def cancellation(sample, patches, layouts, parts, tables):
    """Check both sign assignments without subtracting near-equal whole flows."""
    meta = dict(case=sample.name, width_mm=sample.width)
    for origin in ORIGINS:
        for method in METHODS:
            key = origin, method
            for axis, pos in [('x', (1, 0)), ('z', (0, 1))]:
                neg = opposite(pos)
                spans, loop_errors = {}, []
                for side in SIDES:
                    forms = layouts[side].forms
                    a, b = (forms[d].paths[key] for d in (pos, neg))
                    span = difference(a, b, patches[side].fine)
                    spans[side] = F(span.net)
                    loops = [F(saved('r383/integrals', **meta, side=side, origin=origin,
                                     method=method, dx_um=x, dz_um=z)['exact_loop'])
                             for x, z in (pos, neg)]
                    loop_errors.append(discrepancy(span.loop, loops[0]-loops[1], AGREE))
                f, b = (parts[s] for s in SIDES)
                zero = f[ZERO].net[key]-b[ZERO].net[key]
                equal = [f[d].net[key]-b[d].net[key]-zero for d in (pos, neg)]
                other = [f[d].net[key]-b[opposite(d)].net[key]-zero for d in (pos, neg)]
                require(sum(equal) == sum(other), 'lost even change')
                front, far = (spans[s] for s in SIDES)
                tables['cancellation'].append(dict(**meta, origin=origin, method=method, axis=axis,
                    equal_plus=equal[0], equal_minus=equal[1], opposite_plus=other[0],
                    opposite_minus=other[1], facing_span=float(front), far_span=float(far),
                    even_sum=sum(equal), loop_error=max(loop_errors),
                    facing_error=discrepancy(equal[0]-other[1], front, AGREE),
                    far_error=discrepancy(other[0]-equal[0], far, AGREE),
                    opposite_error=discrepancy(other[0]-other[1], front+far, AGREE),
                    equal_error=discrepancy(equal[0]-equal[1], front-far, AGREE)))


def run(folder: Path) -> None:
    folder.mkdir()
    verify_manifest('r384', 252)
    tables = defaultdict(list)
    tables['circles'] = circles()
    rims, scale, readings = frozen()
    layouts = {}
    for sample, row in readings:
        patches, original = recover(rims, sample, row)
        if sample.name not in layouts:
            layouts[sample.name] = {s: layout(rims[s], sample, patches[s].fine) for s in SIDES}
        grids = layouts[sample.name]
        parts = {s: sections(sample, s, patches[s], grids[s]) for s in SIDES}
        old = {d: equal_reference(row, scale, sample, parts, d) for d in OFFSETS}
        direct, checks = forward_pairs(sample, patches, grids, tables)
        projections(sample, patches, original, grids, parts, direct, checks, tables)
        cancellation(sample, patches, grids, parts, tables)
        for d in OFFSETS:
            outcomes = []
            for model in MODELS:
                result = evaluate_assignment(row, scale, sample, parts, d, model)
                for name, records in result.items():
                    tables[name].extend(records)
                comparison = compare(sample, d, model, old[d], result)
                tables['comparison'].append(comparison)
                outcomes.append(comparison['opposite_decision'])
            require(set(outcomes) != {'pass', 'fail'}, 'contradictory uncertainty decisions')
            print(sample.name, sample.width, d, *outcomes, flush=True)
    expected = dict(circles=40, forward=1200, projections=200, divided=50, cancellation=80,
                    conditions=200, response=100, summary=100, comparison=100)
    require({name: len(rows) for name, rows in tables.items()} == expected, 'R384 inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
