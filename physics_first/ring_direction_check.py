"""R381. Compare one direction error across the ten recorded 9 mm observations."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_direction import coefficients, decide
from .ring_direction_bounds import alternating
from .ring_direction_forward import (AGREE, STRESS, circles, coordinate_check, curve_at,
                                     rotated_reading, section)
from .ring_far import ORIGINS
from .ring_gain import AXES, components
from .ring_gain_inputs import addresses, frozen, maps
from .ring_gap_width import single
from .ring_grid_check import verify_manifest
from .ring_mixed import H, upper
from .ring_phase import AxisCuts
from .ring_radius import require
from .ring_radius_check import read
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_velocity_sites import common_values
from .ring_velocity_weights import contrast

PREFIX = {('peak', 'fine'): 'w', ('line', 'fine'): 'line_',
          ('peak', 'independent'): 'spline_', ('line', 'independent'): 'line_spline_'}


def earlier(name: str, **keys) -> list:
    return [r for r in read('r380/'+name+'.csv') if all(r[k] == str(v) for k, v in keys.items())]


def check_addresses(sample, weights, turned, tables):
    """Subtract at a common address before either product. Check every projection."""
    saved = addresses([r for r in read('r379/weights.csv') if r['case'] == sample.name], sample)
    u = common_values({s: p.velocity for s, p in turned.items()})
    for (origin, method), prefix in PREFIX.items():
        pair = [weights[s][origin, method] for s in SIDES]
        w = contrast(*pair)
        require(w.keys() == saved.keys() and all(float(v[c]) == float(saved[k][prefix+axis])
                for k, v in w.items() for c, axis in enumerate(AXES)), 'changed projection')
        x, z = components(w, u)
        a, b = (components(v, turned[s].velocity) for s, v in zip(SIDES, pair, strict=True))
        require((x, z) == (a[0]-b[0], a[1]-b[1]), 'crossed subtraction')
        tables['projections'].append(dict(case=sample.name, width_mm=sample.width,
            origin=origin, method=method, nodes=len(w), shared=len(pair[0].keys() & pair[1].keys()),
            minus_wx_uz=x, wz_ux=z, crossed=float(x+z)))


def verify_rotations(rims, parts, row, response, radius, cache, tables):
    """Compare net and circulation per rim and the change in the two-rim estimate."""
    meta = dict(case=row['case'], width_mm=row['width_mm'])
    s = 100*F(float(row['factor']))/F(float(row['effect']))
    phase = float(row['phase_x']), float(row['phase_z'])
    for origin, method in PREFIX:
        alt = method == 'independent'
        prefix = 'alt_' if alt else ''
        original, curves = {}, {}
        for side in SIDES:
            curve = curves[side] = curve_at(rims[side], origin, method)
            ref = single('r375/direct_budgets', **meta, assumed_mm=H, origin=origin,
                         side=side, setting='fine')
            base = original[side] = tuple(float(ref[prefix+c]) for c in ('net', 'circulation'))
            frame = coordinate_check(curve, parts[side].fine, cache, alt, *base)
            tables['coordinates'].append(dict(**meta, side=side, origin=origin,
                method=method, net=base[0], loop=base[1], **frame))

        for label, angle in [('zero', F(0)), ('bound', -radius), ('bound', radius),
                             ('control', -STRESS), ('control', STRESS)]:
            spec = dict(**meta, origin=origin, method=method, test=label, angle=angle)
            change = {}
            for side in SIDES:
                check = rotated_reading(curves[side], parts[side].fine, phase, angle,
                                        cache, alt, *original[side])
                delta = change[side] = F(check['net'])-F(original[side][0])
                require(not angle or delta*angle*rims[side].sign > 0, 'section change sign')
                tables['rotations'].append(dict(**spec, side=side, **check))
            points = s*(change['facing']-change['far'])
            sign = (angle > 0)-(angle < 0)
            sine, bend = alternating(abs(angle), 1), alternating(abs(angle), 2)
            theory = sine.scale(sign*response.crossed).plus(bend.scale(-response.normal))
            extra = response.normal_error*bend.high+response.crossed_error*sine.high
            error = upper(max(abs(points-limit) for limit in theory))
            require((not angle and error < AGREE) or
                    (angle and F(error) <= extra and points*angle < 0), 'rotated contrast')
            tables['shifts'].append(dict(**spec, delta_facing=float(change['facing']),
                delta_far=float(change['far']), points=float(points),
                predicted=float((theory.low+theory.high)/2), error=error, sensitivity=upper(extra)))


def compare(rims, scale, sample, row, cache, tables):
    meta = dict(release=row['release'], **sample.meta(), assumed_mm=H)
    key = dict(case=sample.name, width_mm=sample.width)
    nodes = dict(nodes=[])
    parts, projected = maps(rims, sample, nodes)
    require([{k: str(v) for k, v in r.items()} for r in nodes['nodes']] ==
            earlier('nodes', **key), 'node recovery')
    base, = earlier('components', **key)
    require(projected['peak', 'fine'] == (F(base['exact_cx']), F(base['exact_cz'])),
            'R380 projection')
    original = dict(components=base)
    turned, weights, costs, loops = {}, {}, {}, {}
    for side, patch in parts.items():
        previous = {(r['origin'], r['axis']): r for r in earlier('forward', **key, side=side)}
        require(len(previous) == len(ORIGINS)*len(AXES), 'R380 forward inventory')
        original[side], = earlier('uncertainty', **key, side=side)
        turned[side], costs[side], weights[side] = section(
            rims[side], sample, patch, row, previous, cache, tables)
        loops[side] = float(single('r375/direct_charged', **key, side=side,
                                   assumed_mm=H)['circulation'])
    check_addresses(sample, weights, turned, tables)
    response = coefficients(meta, row, scale, parts, turned, original,
                            dict(costs=costs, circulations=loops), tables)
    radius = decide(row, meta, response, tables)
    verify_rotations(rims, parts, row, response, radius, cache, tables)
    result = tables['summary'][-1]
    print(sample.name, sample.width, result['outcome'], result['sufficient_rad'], 'rad',
          result['sufficient_deg'], 'degrees', result['next_decision'])


def run(folder: Path) -> None:
    folder.mkdir()
    verify_manifest('r381', 161)
    rims, scale, readings = frozen()
    cache, tables = AxisCuts(), defaultdict(list)
    tables['circles'] = circles()
    for sample, row in readings:
        compare(rims, scale, sample, row, cache, tables)
    expected = dict(circles=12, forward=80, changes=80, uncertainty=20, refinements=480,
                    products=160, projections=40, charges=20, response=10, angles=20,
                    conditions=40, summary=10, coordinates=80, rotations=400, shifts=200)
    require({k: len(r) for k, r in tables.items()} == expected, 'R381 inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
