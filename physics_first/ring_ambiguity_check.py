"""R396. Which numerical input rectangles cannot be assigned different guarantees?"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path

from .ring_ambiguity import METHODS, allowed, integer_units, orientations, shared, witness
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_order import matching, numbers
from .ring_order_inputs import PROBLEMS, inputs
from .ring_radius import require
from .ring_thresholds import write_csv


def source():
    tables = defaultdict(list)
    sites, _ = inputs(tables)
    saved = rows(395, 'readings')
    for current, old in zip(tables['readings'], saved, strict=True):
        fields = {k: str(v) if v is not None else '' for k, v in current.items()}
        require(old == fields, 'changed R395 reading')
    return sites, {p: {int(r['id']): r for r in saved if r['problem'] == p} for p in PROBLEMS}


def key(r):
    return r['case'], r['width_mm']


def groups(records):
    return tuple({i: r for i, r in records.items() if r['group'] == tag} for tag in ('alert', 'accurate'))


def compare(problem, records, tables):
    unit, boxes = integer_units(records)
    alerts, accurate = groups(records)
    edges = {}
    for i, a in alerts.items():
        for j, g in accurate.items():
            v, w = boxes[i], boxes[j]
            contact = orientations(v, w)
            if not contact:
                continue
            overlap = witness(problem, v, w, contact, unit)
            if problem == 'pairs':
                reversed_ = orientations(tuple(x.reverse() for x in v), w)
                require({tuple(-x for x in s) for s in contact} == set(reversed_), 'reversal')
                require(bool(overlap['signed']) == bool(set(reversed_) & set(allowed(problem))),
                        'reversed classification')
            elif overlap['signed']:
                require(overlap['chosen'] == 'same', 'known original reversed')
            row = dict(problem=problem, alert=i, accurate=j, same_map=int(key(a) == key(g)),
                       reused=shared(a, g), **overlap)
            edges[i, j] = row
            tables['contacts'].append(row)
    return edges


def analyze(problem, scheme, site, records, edges, tables):
    records = {i: row for i, row in records.items() if site is None or site == key(row)}
    alerts, good = groups(records)
    meta = dict(problem=problem, scheme=scheme, case=site[0] if site else 'all',
                width_mm=site[1] if site else '')
    n = sum(scheme == 'pooled' or key(a) == key(g) for a in alerts.values() for g in good.values())
    selected = {(i, j): r for (i, j), r in edges.items() if i in alerts and j in good
                and (scheme == 'pooled' or r['same_map'])}
    all_counts = {}
    for method in METHODS:
        keep = {(i, j): r for (i, j), r in selected.items() if method == 'absolute' or r[method]}
        graph = {i: [] for i in alerts}
        for i, j in keep:
            graph[i].append(j)
        count = all_counts[method] = Counter(t for link in keep for t in link)
        pairs, (left, right) = matching(graph)
        tables['summary'].append(dict(**meta, method=method, checked=n, contacts=len(keep),
            separated=n-len(keep), alerts=len(alerts), accurate=len(good), disjoint=len(pairs),
            alert_touched=sum(count[i] > 0 for i in alerts), accurate_touched=sum(count[j] > 0 for j in good),
            reused=sum(bool(r['reused']) for r in keep.values())))
        tables['certificates'].append(dict(**meta, method=method,
            matching=' '.join(f'{i}/{pairs[i]}' for i in sorted(pairs)),
            cover_alert=numbers(left), cover_accurate=numbers(right)))
    for name, signed in [('signed', 1), ('removed', 0)]:
        subset = [r for r in selected.values() if r['signed'] == signed]
        ex = max(subset, key=lambda r: r['width'], default={})
        tables['examples'].append(dict(**meta, kind=name, count=len(subset),
            area=sum(r['width'] > 0 for r in subset), alert=ex.get('alert'), accurate=ex.get('accurate'),
            width=ex.get('width')))
    if site is None:
        for i, r in records.items():
            if i in alerts or i in good:
                tables['degrees'].append(dict(problem=problem, id=i, scheme=scheme, case=r['case'],
                    width_mm=r['width_mm'], first=r['first'], second=r['second'], group=r['group'],
                    **{m: c[i] for m, c in all_counts.items()}))


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r396', 540)
    tables = defaultdict(list)
    sites, original = source()
    for problem in PROBLEMS:
        records = original[problem]
        edges = compare(problem, records, tables)
        for site in sites:
            analyze(problem, 'single', site, records, edges, tables)
        for scheme in ('by_map', 'pooled'):
            analyze(problem, scheme, None, records, edges, tables)
        for name in METHODS:
            group = [r for r in tables['summary'] if r['problem'] == problem and r['method'] == name]
            for k in ('checked', 'alerts', 'accurate', 'contacts', 'separated', 'disjoint',
                      'alert_touched', 'accurate_touched', 'reused'):
                require(sum(r[k] for r in group[:10]) == group[10][k] <= group[11][k], 'sum by map')
            print(problem, name, group[10]['contacts'], group[11]['contacts'], flush=True)
    require(len(tables['summary']) == len(tables['certificates']) == 96 and
            len(tables['degrees']) == 2814 and len(tables['examples']) == 48, 'missing evidence')
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
