"""R390. Test the flight-direction prediction on existing readings only."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_agreement_check import index
from .ring_flight import MODELS, Observation, assess, prediction
from .ring_flight_controls import check_geometry, controls
from .ring_grid_check import verify_manifest
from .ring_outline_geometry import OFFSETS
from .ring_radius import require
from .ring_radius_check import read
from .ring_retrace import ASSIGNMENTS, COMPARISONS, EDGES
from .ring_sides import SIDES
from .ring_thresholds import write_csv


def rows(stage, name):
    return read(f'r{stage}/{name}.csv')


def vector(i, j):
    return tuple(b-a for a, b in zip(OFFSETS[i], OFFSETS[j], strict=True))


def choose(entries, i, j):
    if i == j:
        return Observation(*([F(0)]*4))
    return entries[i, j] if i < j else entries[j, i].reverse()


def sections(site, tables):
    key = site['case'], site['width_mm']
    previous = index([r for r in rows(387, 'sections') if r['quantity'] == 'net'],
                     'case width_mm side first second')
    updated = index([r for r in rows(389, 'sections') if r['quantity'] == 'net'],
                    'case width_mm side first second')
    require(len(previous) == 200 and len(updated) == 120, 'section count')
    result = {}
    for side in SIDES:
        values = result[side] = {}
        for i, j in EDGES:
            k = *key, side, str(i), str(j)
            old = previous[k]
            prior = F(float(old['paired']))
            if i:
                direct = updated[k]
                require(all(old[x] == direct[x] for x in ('delta', 'paired', 'separate')),
                        'changed section')
                new = F(float(direct['direct']))
            else:
                new = prior
            obs = values[i, j] = Observation(F(old['delta']), new, prior, F(float(old['separate'])))
            dx, dz = vector(i, j)
            predicted = prediction(dx, dz, net=True)
            require(predicted == -prediction(*vector(j, i), net=True), 'reversal')
            base = choose(values, 0, i)
            require(base.value+obs.value == choose(values, 0, j).value, 'section closure')
            tables['sections'].append(dict(**site, side=side, first=i, second=j, dx_um=dx, dz_um=dz,
                                           **assess(predicted, obs)))
    return result


def relative(i, j):
    (f, b), (g, c) = ASSIGNMENTS[i], ASSIGNMENTS[j]
    x, z = vector(f, g)
    v, w = vector(b, c)
    return x-v, z-w


def difference(i, j, maps):
    (f, b), (g, c) = ASSIGNMENTS[i], ASSIGNMENTS[j]
    a, d = choose(maps['facing'], f, g), choose(maps['far'], b, c)
    change = d.minus(a)
    x, z = relative(i, j)
    expected = prediction(x, z)
    require(expected == prediction(*vector(b, c), net=True)-prediction(*vector(f, g), net=True),
            'section subtraction')
    require(expected == prediction(*relative(0, j))-prediction(*relative(0, i))
            and expected == -prediction(*relative(j, i)), 'translation or order')
    return change, expected, x, z


def evaluate(site, data, tables):
    maps = sections(site, tables)
    key = site['case'], site['width_mm']
    scale = data['scale'][key]
    factor = F(float(scale['factor']))
    points = -F(scale['scale'])
    require(factor > 0 and points == -100*factor/F(float(scale['effect'])) > 0, 'calibration')
    readings = {i: F(data['readings'][*key, str(i)]['value']) for i in range(25)}
    for i, j in ((0, 0), *COMPARISONS):
        obs, p, x, z = difference(i, j, maps)
        require(obs.value == readings[j]-readings[i], 'changed node products')
        result = dict(**site, first=i, second=j, dx_um=x, dz_um=z, **assess(p, obs))
        if i == 0:
            earlier = data['assignments'][*key, str(j), 'paired']
            tables['assignments'].append(dict(**result, decision=earlier['decision']))
        if i == j:
            continue
        prev = data['comparisons'][*key, str(i), str(j)]
        require(float(factor*obs.value) == float(prev['delta_slowing'])
                and float(points*obs.value) == float(prev['delta_pct']), 'known-effect signs')
        met = 100*abs(obs.value)/(readings[i]+readings[j])
        require(float(met) == float(prev['percent']), 'unscaled comparison')
        tables['comparisons'].append(dict(**result, forecast_slowing=float(factor*p.value),
            forecast_points=float(points*p.value), observed_points=prev['delta_pct'],
            outcomes=prev['outcomes'], two_points=prev['two_points'], band=prev['band'],
            resolved=prev['resolved']))


def summary(tables):
    for name in ('sections', 'assignments', 'comparisons'):
        records = tables[name]
        for k in MODELS:
            for group in ('nonzero', 'zero', 'identity'):
                def category(r):
                    if r['model_sign'] != 'zero':
                        return 'nonzero'
                    return 'identity' if r['direct_sign'] == 'fixed' else 'zero'
                subset = [r for r in records if category(r) == group]
                signs = Counter(r[k+'_sign'] for r in subset)
                clear = signs['positive']+signs['negative']
                same = sum(r[k+'_sign'] == r['model_sign'] for r in subset)
                different = sum(r[k+'_residual'] in ('positive', 'negative') for r in subset)
                yield dict(table=name, model=k, prediction=group, total=len(subset),
                    clear=clear, unresolved=signs['unresolved'], fixed=signs['fixed'],
                    same=same, opposite=clear-same if group == 'nonzero' else 0,
                    clear_residual=different, max_difference=max((abs(r['residual']) for r in subset),
                                                                default=None))


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r390', 393)
    tables = defaultdict(list)
    tables['geometry'] = list(check_geometry())
    tables['circles'] = list(controls())
    data = {name: index(rows(stage, table), 'case width_mm'+suffix) for name, stage, table, suffix in
            [('scale', 387, 'scales', ''), ('readings', 388, 'readings', ' index'),
             ('assignments', 387, 'assignments', ' index model'),
             ('comparisons', 389, 'comparisons', ' first second')]}
    for case, width in data['scale']:
        evaluate(dict(case=case, width_mm=width), data, tables)
        print('Flight', case, width, flush=True)
    tables['summary'] = list(summary(tables))
    counts = dict(geometry=2, circles=192, sections=200, assignments=250, comparisons=3000, summary=27)
    require({k: len(v) for k, v in tables.items()} == counts, 'prediction inventory')
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
