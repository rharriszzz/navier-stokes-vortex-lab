"""R412. Same-image references and the information in the largest vertical change."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_anchors import (OFFSETS, PROBLEMS, REFERENCES, REPORTS, SAMPLES,
                           cell, interpret, maximum, read, reference)
from .ring_anchors_inputs import comparison, groups, recover
from .ring_components import Axis, choices
from .ring_frontier_check import records
from .ring_movements_check import vector
from .ring_radius import require
from .ring_thresholds import write_csv
from .ring_vertical import FINE, RULES, large, region_index, route
from .ring_vertical_check import counts

ACTUAL = Axis(1, 1)
GRIDS = {name: (d, choices(d, z)[0]) for name, (d, z) in SAMPLES.items()}


def inventory(tables):
    for key, (d, axis) in GRIDS.items():
        z = SAMPLES[key][1]
        a, b = axis.negative, axis.positive
        require(key == cell(d, axis), 'sample label')
        lo, hi = axis.arc(d)
        tables['phases'].append(dict(cell=key, delta=d, phase=z, lower=lo, upper=hi,
            a=a, b=b, equal=int(a == b), span=a+b))
        for p, ref in product(PROBLEMS, REFERENCES):
            value = reference(axis, ref)
            for n in sorted({0, a, b} | ({a+b} if p == 'pairs' else set())):
                m = interpret(d, n, p, ref, value)
                require((axis, 2 if n == a+b else int(n > 0)) in m.options, 'missing actual meaning')
                tables['meanings'].append(dict(problem=p, cell=key, reference=ref, value=value,
                    steps=n, support=vector(cell(d, g) for g, _ in m.options),
                    lengths=vector(length for _, length in m.options), possible_um=vector(m.distances),
                    answer=m.answer(), certain=m.answer('certain'), possible=m.answer('possible')))


def measurements(tables, selected):
    """Evaluate each of the selected R395 records once regardless of group or order."""
    meanings = {}
    by_map = defaultdict(list)
    truths = {}
    for (p, t), row in selected.items():
        i, j = int(row['first']), int(row['second'])
        truth = maximum(i, j, ACTUAL)
        truths[p, t] = truth
        for site in ((row['case'], row['width_mm']), ('all', '')):
            by_map[p, site, row['group']].append(t)
        steps = {'steps_'+k: maximum(i, j, axis) for k, (_, axis) in GRIDS.items()}
        info = {}
        for ref in REFERENCES:
            outcomes = []
            for name, (d, axis) in GRIDS.items():
                value = read(d, axis, i, j, p, ref)
                require((axis, truth) in value.options, 'record inconsistent with saved gap')
                require(value.answer() != 'uncertain' or
                        (name in OFFSETS and p == 'pairs' and ref not in ('equal', 'span')), 'uncertainty')
                meanings[p, t, ref, name] = value
                outcomes.append(value.answer())
            info[ref] = vector(outcomes)
        tables['readings'].append(dict(problem=p, case=row['case'], width_mm=row['width_mm'],
             group=row['group'], id=t, first=i, second=j, routes=vector(route(i, j)),
             true_um=truth, **steps, **info))
    for (p, site, group), ids in by_map.items():
        for ref in REFERENCES:
            any_phase = set()
            for name in (*GRIDS, 'any'):
                uncertain = (any_phase if name == 'any' else
                             {t for t in ids if meanings[p, t, ref, name].answer() == 'uncertain'})
                any_phase.update(uncertain)
                tables['uncertainty'].append(dict(problem=p, case=site[0], width_mm=site[1],
                    group=group, reference=ref, cell=name, readings=len(ids),
                    true_full=sum(truths[p, t] == 2 for t in ids), uncertain=len(uncertain),
                    uncertain_one=sum(truths[p, t] == 1 for t in uncertain),
                    uncertain_two=sum(truths[p, t] == 2 for t in uncertain),
                    example_id=min(uncertain, default=None)))
    return meanings


def compare(tables, entries, signs, meanings):
    results = {}
    for e in entries:
        if not signs[e.geometry]:
            continue
        p = e.model.problem
        for ref in REFERENCES:
            pairs = [(meanings[p, e.alert, ref, name], meanings[p, e.accurate, ref, name]) for name in GRIDS]
            hits = {}
            for report in REPORTS:
                keys = tuple(k for k, (a, b) in zip(GRIDS, pairs, strict=True)
                             if a.answer(report) == b.answer(report))
                require(set(keys) <= set(OFFSETS), 'fine or unit control')
                results[e.number, ref, report] = keys
                hits[report] = vector(keys)
            tables['residuals'].append(dict(**records(e), products=vector(e.products),
                reference=ref, alert_answers=vector(a.answer() for a, _ in pairs),
                accurate_answers=vector(b.answer() for _, b in pairs), **hits))
            if e.number == 13285:
                v = comparison(e)
                for key, (a, b) in zip(GRIDS, pairs, strict=True):
                    d, axis = GRIDS[key]
                    n, m = maximum(v.i, v.j, axis), maximum(v.k, v.l, axis)
                    tables['narrow'].append(dict(cell=key, delta=d, phase=SAMPLES[key][1], reference=ref,
                        value=reference(axis, ref), alert_steps=n, accurate_steps=m,
                        alert_lengths=vector(a.distances), accurate_lengths=vector(b.distances),
                        alert_answer=a.answer(), accurate_answer=b.answer(),
                        midpoint=int(large(d*n, 'strict') == large(d*m, 'strict')),
                        **{r: int(key in results[e.number, ref, r]) for r in REPORTS}))
    return results


def profile(tables, entries, signs, results):
    for p, site, mode, group in groups(entries):
        eligible = [e for e in group if mode == 'position' or e.link is not None]
        same = [e for e in eligible if signs[e.geometry]]
        for ref, report in product(REFERENCES, REPORTS):
            info = dict(problem=p, case=site[0], width_mm=site[1], measurement=mode,
                        reference=ref, report=report)
            found = {}
            for key in GRIDS:
                s = {e for e in same if key in results[e.number, ref, report]}
                found[key] = s
                tables['profile'].append(dict(**info, cell=key, **counts(s),
                    maps=len({e.site for e in s}), example_order=min((e.number for e in s), default=None)))
            some = set.union(*(found[k] for k in OFFSETS))
            every = set.intersection(*(found[k] for k in OFFSETS))
            status = 'no link' if not eligible else ('match' if some else 'separated')
            tables['summary'].append(dict(**info, **counts(eligible, 'eligible_'),
                **counts(same, 'signs_'), **counts(some, 'any_'), **counts(every, 'every_'),
                **counts(found['A'], 'zero_'), status=status, cells=vector(k for k in GRIDS if found[k]),
                limit=(FINE if some else 1) if eligible else None,
                example_order=min((e.number for e in some), default=None)))


def midpoint(tables, entries, signs, previous):
    """Recalculate the R411 either-side test on maximum counts."""
    earlier = {(r['problem'], r['case'], r['width_mm'], r['measurement'], r['rule'], r['region']): r
               for r in previous['profile'] if r['keep_signs'] and r['layout'] == 'either'}
    for p, site, mode, group in groups(entries):
        same = [e for e in group if signs[e.geometry] and (mode == 'position' or e.link is not None)]
        for d, rule in product((F(1, 2), FINE, F(7, 10), F(3, 4), F(4, 5), F(1)), RULES):
            sets = {}
            for axis in choices(d):
                sets[axis] = set()
                for e in same:
                    i, j, k, l = comparison(e)
                    if large(maximum(i, j, axis)*d, rule) == large(maximum(k, l, axis)*d, rule):
                        sets[axis].add(e)
            total, every = set.union(*sets.values()), set.intersection(*sets.values())
            zero = sets[choices(d, F(0))[0]]
            stats = dict(**counts(total, 'any_'), **counts(every, 'every_'), **counts(zero, 'zero_'))
            old = earlier[p, *site, mode, rule, region_index(d)]
            require(all(v == old[k] for k, v in stats.items()), 'R411 midpoint')
            tables['midpoint'].append(dict(problem=p, case=site[0], width_mm=site[1],
                measurement=mode, delta=d, rule=rule, region=region_index(d), **stats))


def build(entries, signs, selected, previous):
    tables = defaultdict(list)
    inventory(tables)
    meanings = measurements(tables, selected)
    results = compare(tables, entries, signs, meanings)
    profile(tables, entries, signs, results)
    midpoint(tables, entries, signs, previous)
    require({k: len(v) for k, v in tables.items()} == dict(phases=5, meanings=145, readings=1407,
            uncertainty=1320, residuals=330, narrow=25, profile=3300, summary=660, midpoint=528),
            "R412 table inventory")
    return tables


def run(folder: Path):
    tables = build(*recover())
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'), data)
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
