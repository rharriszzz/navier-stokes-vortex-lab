"""R382. Shear the reported velocities alone or the complete 9 mm measurement."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_direction_forward import AGREE, METHODS, STRESS, curve_at
from .ring_far import ORIGINS
from .ring_gain_forward import discrepancy
from .ring_gain_inputs import frozen
from .ring_gap_width import single
from .ring_grid_check import verify_manifest
from .ring_mixed import H, upper
from .ring_phase import AxisCuts
from .ring_radius import require
from .ring_shear import decide, response
from .ring_shear_controls import circles
from .ring_shear_forward import ArcIntegral
from .ring_shear_inputs import recover, saved
from .ring_sides import SIDES
from .ring_thresholds import write_csv


def verify_maps(rims, patches, parts, sample, row, slope, cost, radius, cache, tables):
    """Compare each side with its own R375 integral and the contrast with peak H."""
    key = dict(case=sample.name, width_mm=sample.width)
    scale = 100*F(float(row['factor']))/F(float(row['effect']))
    for origin, method in product(ORIGINS, METHODS):
        alt = method == 'independent'
        prefix = 'alt_' if alt else ''
        base, arcs = {}, {}
        for side in SIDES:
            previous = single('r375/direct_budgets', **key, assumed_mm=H, side=side,
                              origin=origin, setting='fine')
            net, loop = (F(float(previous[prefix+x])) for x in ('net', 'circulation'))
            area = float(previous['alt_area' if alt else 'area_mm2'])
            base[side] = net, loop, area
            curve = curve_at(rims[side], origin, method)
            arcs[side] = ArcIntegral(curve, patches[side].fine, sample.phase,
                                     sample.width, cache, alt)
        for step, k in [('zero', F(0)), ('bound', -radius), ('bound', radius),
                        ('control', -STRESS), ('control', STRESS)]:
            for model, g in [('velocity', F(0)), ('shared', k)]:
                meta = dict(**key, origin=origin, method=method, step=step, model=model, k=k, g=g)
                changes = {}
                for side in SIDES:
                    sign = rims[side].sign
                    net, loop, area = base[side]
                    dn, dc = parts[side][origin, method].changes(sign, k, g)
                    result = arcs[side].measure(k, g, area, net+dn, loop+dc)
                    discrepancy(result['metric_loop'], loop if g == k else loop+dc, AGREE)
                    delta = changes[side] = F(result['net'])-net
                    require(k == g or sign*delta*k < 0, 'changed sign of flux response')
                    tables['integrals'].append(dict(**meta, side=side, delta_net=float(delta),
                        delta_loop=float(F(result['loop'])-loop), **result))
                points = scale*(changes['facing']-changes['far'])
                predicted = (k-g)*slope
                extra = abs(k-g)*F(cost)
                error = discrepancy(points, predicted, AGREE if k == g else extra)
                require(k == g or points*k > 0, 'sign of shear response')
                tables['shifts'].append(dict(**meta, delta_facing=float(changes['facing']),
                    delta_far=float(changes['far']), points=float(points),
                    predicted=float(predicted), error=error, sensitivity=upper(extra)))


def compare(rims, scale, sample, row, cache, tables):
    key = dict(case=sample.name, width_mm=sample.width)
    meta = dict(release=row['release'], **sample.meta(), assumed_mm=H)
    for model in ('shared', 'separate'):
        require(saved('r380/summary', **key, model=model)['outcome'] == 'sufficient',
                'changed R380 decision')
    original = saved('r381/summary', **key)
    require(original['outcome'] == 'sufficient' and
            all(original[q] == row[q] for q in ('pct', 'low_pct', 'high_pct')),
            'changed R381 decision or baseline')
    patches, parts, costs, direct = recover(rims, sample, cache, tables)
    primary = {side: pieces['peak', 'fine'] for side, pieces in parts.items()}
    slope, cost = response(row, scale, primary, costs, direct, tables)
    radius = decide(row, meta, slope, cost, tables)
    verify_maps(rims, patches, parts, sample, row, slope, cost, radius, cache, tables)
    result = tables['summary'][-1]
    print(sample.name, sample.width, result['outcome'], result['sufficient_ppm'], 'ppm',
          result['next_decision'])


def run(folder: Path) -> None:
    folder.mkdir()
    verify_manifest('r382', 191)
    tables, cache = defaultdict(list), AxisCuts()
    tables['circles'] = circles()
    rims, scale, readings = frozen()
    for sample, row in readings:
        compare(rims, scale, sample, row, cache, tables)
    equalities = sum(r['open_ppm'] is not None for r in tables['summary'])
    expected = dict(circles=24, forward=40, changes=40, products=80, projections=40,
                    uncertainty=20, response=10, conditions=40+2*equalities, summary=10,
                    integrals=800, shifts=400)
    require({name: len(data) for name, data in tables.items()} == expected, 'R382 inventory')
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'), data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
