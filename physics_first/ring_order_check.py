"""R395. Enumerate order conflicts and certify maximum disjoint conflict counts."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path

from .ring_grid_check import verify_manifest
from .ring_order import TESTS, matching, numbers, relation
from .ring_order_inputs import PROBLEMS, inputs
from .ring_radius import require
from .ring_thresholds import write_csv

COUNTS = dict(readings=3250, orders=246, degrees=1407, summary=72, certificates=72, examples=24)


def graph(problem, alerts, good, tables):
    graphs = {k: {i: [] for i in alerts} for k in TESTS}
    for i, a in alerts.items():
        for j, g in good.items():
            level, _ = relation(a.motions, g.motions)
            for k in TESTS[3-level:]:
                graphs[k][i].append(j)
        row = {k: numbers(graphs[k][i]) for k in TESTS}
        require(set(graphs['guaranteed'][i]) <= set(graphs['central'][i])
                <= set(graphs['possible'][i]), 'non-nested comparisons')
        tables['orders'].append(dict(problem=problem, alert=i, **row))
    return graphs


def degrees(problem, alerts, good, graphs, tables):
    counts = defaultdict(Counter)
    for test, graph_ in graphs.items():
        for i, js in graph_.items():
            for j in js:
                counts['pooled_'+test].update((i, j))
                if alerts[i].site == good[j].site:
                    counts['by_map_'+test].update((i, j))
    for t in [*alerts.values(), *good.values()]:
        values = {s+'_'+k: counts[s+'_'+k][t.serial] for s in ('by_map', 'pooled') for k in TESTS}
        tables['degrees'].append(dict(problem=problem, id=t.serial, case=t.site[0], width_mm=t.site[1],
                                      group=t.group, first=t.i, second=t.j, **values))


def explain(meta, alerts, good, selected, tables):
    """Prefer an example with clearance on both sides. Keep exact ties distinct."""
    def gaps(i, j):
        return tuple(y.low-x.high for x, y in zip(alerts[i].motions, good[j].motions, strict=True))
    values = [(min(gaps(i, j)), i, j) for i, js in selected.items() for j in js]
    strict = sum(v > 0 for v, _, _ in values)
    fields = dict(alert=None, accurate=None, facing=None, far=None, facing_gap=None, far_gap=None)
    if values:
        _, i, j = max(values, key=lambda x: x[0])
        a, g = alerts[i], good[j]
        level, labels = relation(a.motions, g.motions)
        require(level == 3, 'unproved example')
        f, b = gaps(i, j)
        fields = dict(alert=i, accurate=j, facing=labels[0], far=labels[1], facing_gap=f, far_gap=b)
    tables['examples'].append(dict(**meta, links=len(values), both_strict=strict, **fields))


def compare(problem, alerts, good, graphs, scheme, site, tables):
    a = {i: x for i, x in alerts.items() if site is None or x.site == site}
    g = {j: x for j, x in good.items() if site is None or x.site == site}
    h, w = site or ('all', '')
    meta = dict(problem=problem, scheme=scheme, case=h, width_mm=w)
    eligible = {i: {j for j, y in g.items() if scheme == 'pooled' or y.site == x.site}
                for i, x in a.items()}
    for k in TESTS:
        selected = {i: [j for j in graphs[k][i] if j in eligible[i]] for i in a}
        if k == 'guaranteed':
            explain(meta, a, g, selected, tables)
        match, (left, right) = matching(selected)
        required = sum(bool(js) for js in selected.values())
        affected = len({j for js in selected.values() for j in js})
        links = sum(map(len, selected.values()))
        require(len(match) <= min(affected, required), 'inconsistent counts')
        tables['summary'].append(dict(**meta, test=k, alerts=len(a), accurate=len(g),
            checked=sum(map(len, eligible.values())), links=links, forced=affected,
            missed=required, disjoint=len(match)))
        pairs = ' '.join(f'{i}/{match[i]}' for i in sorted(match))
        tables['certificates'].append(dict(**meta, test=k, matching=pairs, cover_alert=numbers(left),
                                           cover_accurate=numbers(right)))


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r395', 521)
    tables = defaultdict(list)
    sites, data = inputs(tables)
    for problem in PROBLEMS:
        alerts, good = [{i: x for i, x in data[problem].items() if x.group == label}
                        for label in ('alert', 'accurate')]
        require(set(alerts).isdisjoint(good), 'overlapping groups')
        graphs = graph(problem, alerts, good, tables)
        degrees(problem, alerts, good, graphs, tables)
        for site in sites:
            compare(problem, alerts, good, graphs, 'single', site, tables)
        for scheme in ('by_map', 'pooled'):
            compare(problem, alerts, good, graphs, scheme, None, tables)
        for k in TESTS:
            rows = [r for r in tables['summary'] if r['problem'] == problem and r['test'] == k]
            for field in ['alerts', 'accurate', 'checked', 'links', 'forced', 'missed', 'disjoint']:
                require(sum(r[field] for r in rows[:-2]) == rows[-2][field] <= rows[-1][field],
                        'aggregation by map')
            print(problem, k, rows[-2]['forced'], rows[-1]['forced'], flush=True)
    require({k: len(v) for k, v in tables.items()} == COUNTS, 'order inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
