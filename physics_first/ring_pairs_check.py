"""R385. All 25 ordered pairs of recorded positions on the ten 9 mm maps."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path

from .ring_gain_inputs import frozen
from .ring_grid_check import verify_manifest
from .ring_opposite import MODELS, equal_reference
from .ring_opposite_inputs import layout, sections
from .ring_outline_check import recover
from .ring_outline_geometry import OFFSETS
from .ring_pairs import PAIRS, assignment, cancellation, compare_previous, evaluate
from .ring_pairs_controls import circles
from .ring_pairs_forward import check_pairs
from .ring_radius import require
from .ring_sides import SIDES
from .ring_thresholds import write_csv


def decisions(sample, row, scale, parts, tables, groups):
    """Recover both old tables before interpreting a single shifted trace."""
    for d in OFFSETS:
        equal_reference(row, scale, sample, parts, d)
    results = {model: {(a, b): evaluate(row, scale, sample, parts, a, b, model)
                       for a, b in PAIRS} for model in MODELS}
    for a, b in PAIRS:
        verdicts = set()
        for model, pairs in results.items():
            result = pairs[a, b]
            compare_previous(result, a, b)
            explanation = cancellation(pairs, a, b)
            groups[a, b, model].append((result.summary, explanation))
            tables['conditions'].extend(result.conditions)
            tables['summary'].append(result.summary)
            tables['response'].append(result.response)
            tables['cancellation'].append(explanation)
            verdicts.add(result.summary['decision'])
        require(verdicts != {'pass', 'fail'}, 'contradictory decisions')
    for model, pairs in results.items():
        counts = Counter(p.summary['decision'] for p in pairs.values())
        print(sample.name, sample.width, model, dict(counts), flush=True)


def aggregate(groups):
    """One row per assignment and model, counting each observation once."""
    rows = []
    for (a, b, model), items in groups.items():
        require(len({(r['case'], r['width_mm']) for r, _ in items}) == len(items) == 10,
                'missing or repeated observation')
        states = Counter(r['decision'] for r, _ in items)
        pct = [r['pct'] for r, _ in items]
        clearance = [r['decision_clearance'] for r, _ in items if r['decision'] != 'unresolved']
        rows.append(dict(**assignment(a, b), model=model, passes=states['pass'],
            misses=states['fail'], unresolved=states['unresolved'], min_pct=min(pct), max_pct=max(pct),
            min_clearance=min(clearance, default=None),
            hides_single_miss=sum(c['hides_single_miss'] for _, c in items),
            single_unresolved=sum(c['single_unresolved'] for _, c in items),
            hides_large_change=sum(c['hides_large_change'] for _, c in items)))
    return rows


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r385', 276)
    tables, groups = defaultdict(list), defaultdict(list)
    tables['circles'] = circles()
    rims, scale, readings = frozen()
    layouts = {}
    for sample, row in readings:
        patches, original = recover(rims, sample, row)
        if sample.name not in layouts:
            layouts[sample.name] = {s: layout(rims[s], sample, patches[s].fine) for s in SIDES}
        grids = layouts[sample.name]
        parts = {s: sections(sample, s, patches[s], grids[s]) for s in SIDES}
        check_pairs(sample, patches, grids, parts, original, tables)
        decisions(sample, row, scale, parts, tables, groups)
    tables['pairs'] = aggregate(groups)
    expected = dict(circles=200, forward=6000, translations=200, projections=1000, divided=250,
                    conditions=1000, response=500, summary=500, cancellation=500, pairs=50)
    require({k: len(v) for k, v in tables.items()} == expected, 'R385 inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
