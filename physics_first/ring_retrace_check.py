"""R387. Compare all 300 distinct pairs of saved tracings per observation."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations_with_replacement
from pathlib import Path

from .ring_gain_inputs import frozen
from .ring_grid_check import verify_manifest
from .ring_loop_check import match
from .ring_opposite import MODELS
from .ring_opposite_inputs import layout, sections
from .ring_outline import normalization
from .ring_outline_check import recover
from .ring_pairs import PAIRS, evaluate
from .ring_radius import require
from .ring_radius_check import read
from .ring_retrace import COMPARISONS, ORDER, compare, outcomes
from .ring_retrace_controls import circles
from .ring_retrace_forward import compare_section
from .ring_sides import SIDES
from .ring_thresholds import write_csv


def previous(sample, row, scale, parts, old, tables):
    """Keep both sets of verdicts and compare every original margin and cost."""
    records = {}
    for index, (a, b) in enumerate(PAIRS):
        for model in MODELS:
            result = evaluate(row, scale, sample, parts, a, b, model)
            match(result.summary, next(old['summary']))
            match(result.response, next(old['response']))
            for r in result.conditions:
                match(r, next(old['conditions']))
            ref = result.summary
            circles = next(old['pairs'])
            records[model, index] = dict(**ref, loops=circles)
            require(all(ref[k] == float(circles[k]) for k in ('width_mm', 'pct'))
                    and all(str(ref[k]) == circles[k] for k in ('case', 'dx_um', 'dz_um',
                    'far_dx_um', 'far_dz_um', 'decision', 'model')), 'changed R386 reference')
            tables['assignments'].append(dict(case=sample.name, width_mm=sample.width,
                index=index, model=model, facing=index//5, far=index%5, dx_um=a[0], dz_um=a[1],
                far_dx_um=b[0], far_dz_um=b[1], slowing=-ref['estimate'], pct=ref['pct'],
                decision=ref['decision'], resolved_from_original=circles['resolved']))
    return records


def compare_map(sample, row, scale, readings, records, tables):
    factor, s = normalization(row, scale)
    site = dict(case=sample.name, width_mm=sample.width)
    tables['scales'].append(dict(**site, factor=factor.value, low_factor=factor.low,
        high_factor=factor.high, effect=row['effect'], low_effect=row['low_effect'],
        high_effect=row['high_effect'], scale=s, low_scale=scale.low, high_scale=scale.high))
    for i, j in COMPARISONS:
        states = set()
        for model in MODELS:
            result = compare(i, j, model, readings, records, factor, scale, s)
            if i == 0:
                old = records[model, j]['loops']
                require(all(str(result[k]) == old[k] for k in
                            ('resolved', 'facing_sign', 'far_sign', 'fixed')), 'changed R386 count')
            tables['comparisons'].append(dict(**site, **result))
            states.add(result['two_points'])
        require(states != {'above', 'below'}, 'conflicting separation tests')


def summarize(rows):
    """All six outcome categories, including empty cells, with nested counts."""
    for model in MODELS:
        group = [r for r in rows if r['model'] == model]
        for a, b in combinations_with_replacement(ORDER, 2):
            category = outcomes(a, b)
            subset = [r for r in group if r['outcomes'] == category]
            counts = Counter(r['resolved'] for r in subset)
            quiet = [r for r in subset if not r['resolved']]
            peak = max(quiet, key=lambda r: abs(r['delta_pct']), default={})
            extreme = abs(peak['delta_pct']) if peak else None
            yield dict(model=model, outcomes=category, total=len(subset), neither=counts[0],
                one=counts[1], both=counts[2], neither_both_moved=sum(r['fixed'] == 0 for r in quiet),
                above=sum(r['two_points'] == 'above' for r in subset),
                neither_above=sum(r['two_points'] == 'above' for r in quiet),
                neither_open=sum(r['two_points'] == 'unresolved' for r in quiet),
                neither_max_abs=extreme, case=peak.get('case'), width_mm=peak.get('width_mm'),
                first=peak.get('first'), second=peak.get('second'),
                max_strict_low=max((r['strict_low_abs'] for r in quiet), default=None),
                max_strict_high=max((r['strict_high_abs'] for r in quiet), default=None))


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r387', 328)
    tables = defaultdict(list)
    tables['circles'] = circles()
    rims, scale, samples = frozen()
    old = {k: iter(read('r385/'+k+'.csv')) for k in ('summary', 'response', 'conditions')}
    old['pairs'] = iter(read('r386/pairs.csv'))
    layouts = {}
    for sample, row in samples:
        patches, _ = recover(rims, sample, row)
        if sample.name not in layouts:
            layouts[sample.name] = {s: layout(rims[s], sample, patches[s].fine) for s in SIDES}
        grids = layouts[sample.name]
        parts = {s: sections(sample, s, patches[s], grids[s]) for s in SIDES}
        records = previous(sample, row, scale, parts, old, tables)
        readings = {s: compare_section(sample, s, grids[s], patches[s], tables) for s in SIDES}
        compare_map(sample, row, scale, readings, records, tables)
        print('Compared', sample.name, sample.width, flush=True)
    require(all(next(v, None) is None for v in old.values()), 'unmatched R385 or R386 readings')
    tables['summary'] = list(summarize(tables['comparisons']))
    expected = dict(circles=320, assignments=500, projections=1600, triangles=1600, sections=400,
                    scales=10, comparisons=6000, summary=12)
    require({k: len(v) for k, v in tables.items()} == expected, 'R387 inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
