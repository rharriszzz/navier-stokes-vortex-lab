"""R386. Compare tangential changes and the R385 slowing verdicts on the same maps."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_direction_forward import NORMAL
from .ring_gain_inputs import frozen
from .ring_grid_check import verify_manifest
from .ring_loop import Loop, RESOLVED, divided_check, intervals, tangent, uncertainty
from .ring_loop_controls import circles
from .ring_loop_forward import compare, forward_costs, native, reference
from .ring_map_check import saved_interval
from .ring_mixed import H, upper
from .ring_opposite import MODELS
from .ring_opposite_inputs import layout, sections
from .ring_outline_check import recover
from .ring_outline_geometry import OFFSETS, ZERO, labels
from .ring_outline_measure import PRIMARY
from .ring_pairs import PAIRS, assignment, evaluate
from .ring_radius import require
from .ring_radius_check import read
from .ring_shear_inputs import saved
from .ring_sides import SIDES
from .ring_thresholds import write_csv


def loops(sample, side, patch, vectors, tables):
    keys = dict(case=sample.name, width_mm=sample.width, side=side)
    sign = NORMAL[side]
    fields = native(sample, side, patch, vectors, tables)
    prior = saved('r381/uncertainty', **keys)
    direct = saved_interval(saved('r375/direct_charged', **keys, assumed_mm=H), 'circulation')
    node = float(patch.nodes['full_charge'])
    answers, base = {}, None
    for off in OFFSETS:
        meta = dict(**keys, **labels(off))
        w = vectors.weights[off][PRIMARY]
        products, controls, gap = compare(meta, off, patch, vectors, sample.phase, fields, tables)
        costs = forward_costs(meta, off, node, fields, products, controls, tables)
        value = products['loop']
        if off == ZERO:
            require(F(direct.low) <= value <= F(direct.high), 'baseline outside R375')
            direct_cost = upper(max(value-F(direct.low), F(direct.high)-value))
        delta = divided_check(w, vectors.weights[ZERO][PRIMARY], vectors.divided[off],
                              patch.velocity, sign, off)
        tables['divided'].append(dict(**meta, **delta))
        raw = saved('r383/uncertainty', **meta)
        costs = uncertainty(meta, off, patch, tangent(w, sign), delta, raw, prior, direct_cost,
                            costs, base, gap, tables)
        current = Loop(value, *costs)
        if off == ZERO:
            base = current
        require(value-base.value == delta['delta'], 'divided change')
        answers[off] = intervals(meta, off, sign, current, base, tables)
    return answers


def match(record, saved_row):
    """Archives write exact fractions, repr of binary64 and empty fields for None."""
    require({k: '' if v is None else str(v) for k, v in record.items()} == saved_row,
            'lost R385 decision, interval, identity or cost')


def pairs(sample, row, scale, parts, answers, prior, tables):
    """One record per assignment and budget. Preserve the two open equal shifts."""
    for a, b in PAIRS:
        for model in MODELS:
            original = evaluate(row, scale, sample, parts, a, b, model)
            match(original.summary, next(prior['summary']))
            match(original.response, next(prior['response']))
            for test in original.conditions:
                match(test, next(prior['conditions']))
            record = original.summary
            f, g = answers['facing'][a][model], answers['far'][b][model]
            states = f['sign'], g['sign']
            count = sum(s in RESOLVED for s in states)
            tables['pairs'].append(dict(**sample.meta(), **assignment(a, b), model=model,
                pct=record['pct'], decision=record['decision'], facing_change=float(f['center']),
                far_change=float(g['center']), facing_sign=states[0], far_sign=states[1],
                resolved=count, fixed=states.count('fixed'), unresolved=states.count('unresolved')))


def summarize(rows):
    for model in MODELS:
        for outcome in ('pass', 'fail', 'unresolved'):
            subset = [r for r in rows if (r['model'], r['decision']) == (model, outcome)]
            counts = Counter(r['resolved'] for r in subset)
            fixed = sum(r['fixed'] == 2 for r in subset)
            yield dict(model=model, decision=outcome, total=len(subset), both_fixed=fixed,
                       neither=counts[0], moved_neither=counts[0]-fixed, one=counts[1],
                       both=counts[2], either=counts[1]+counts[2])


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r386', 302)
    tables = defaultdict(list)
    tables['circles'] = circles()
    rims, scale, readings = frozen()
    layouts = {}
    prior = {k: iter(read('r385/'+k+'.csv')) for k in ('summary', 'response', 'conditions')}
    for sample, row in readings:
        patches, _ = recover(rims, sample, row)
        if sample.name not in layouts:
            grids = {s: layout(rims[s], sample, patches[s].fine) for s in SIDES}
            if not layouts:
                for s in SIDES:
                    reference(s, grids[s].forms, tables)
            layouts[sample.name] = grids
        grids = layouts[sample.name]
        parts = {s: sections(sample, s, patches[s], grids[s]) for s in SIDES}
        answers = {s: loops(sample, s, patches[s], grids[s], tables) for s in SIDES}
        pairs(sample, row, scale, parts, answers, prior, tables)
        print('Checked', sample.name, sample.width, flush=True)
    require(all(next(v, None) is None for v in prior.values()), 'unmatched R385 rows')
    tables['summary'] = list(summarize(tables['pairs']))
    for r in tables['summary']:
        print(r)
    expected = dict(circles=160, reference=8, forward=2400, products=400, changes=600,
                    divided=100, uncertainty=100, loops=100, conditions=300, pairs=500, summary=6)
    require({k: len(v) for k, v in tables.items()} == expected, 'R386 inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
