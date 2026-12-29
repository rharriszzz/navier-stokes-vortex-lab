"""R431. Exact audits, edge conditions, constructions and disjoint certificates."""
import argparse
from collections import defaultdict
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_arrows_query import DOCS
from .ring_gaps_check import circulation
from .ring_intervals_check import observe
from .ring_lag_check import group_counts
from .ring_lag_edges import COUNTS, D, DIRECTIONS, H, offsets, possible, wrap
from .ring_lag_edges_inputs import recover
from .ring_lag_edges_inverse import edge_partition, rules
from .ring_lag_edges_regions import decisions, decode, partition, union
from .ring_lag_report import contains
from .ring_lag_report_check import CASES, by_map, costs, masks_as_fields
from .ring_lag_report_regions import narrow
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs_check import inventory
from .ring_thresholds import write_csv


def reports():
    """Only the settings of representative reports, without matching decisions."""
    with (DOCS/'r431/cases.tsv').open(newline='') as stream:
        rows = csv.reader(stream, delimiter='\t')
        require(next(rows) == 'a b nu minus plus direction ell eta'.split(), 'report columns')
        points = [(*map(F, row[:5]), row[5], *map(F, row[6:])) for row in rows]
    require(len(points) == len(set(points)) == 189 and all(len(p) == 8 for p in points),
            'representative settings')
    return points


def examples():
    """Hold the report fixed when moving one edge. Include strict and isolated contacts."""
    tiny = F(1, 10**18)
    middle = 'unresolved'
    for case, data in CASES.items():
        for j, (minus, plus) in enumerate(((0, 0), (0, '.05'), ('.05', 0), (tiny, 2*tiny),
                                           ('.05', '.02'), ('.02', '.05'), ('.05', '.05'))):
            for i, ell in enumerate(('-.025', 0, '.025', '.026')):
                yield f'{case}-center-{j}-{i}', (*data, F(minus), F(plus), middle, F(ell), F('.025'))
        for name, m, p, d, ell, eta in (
                ('zero', 0, H, middle, 0, 0), ('positive-zero', H, 0, 'positive', 0, 0),
                ('both-bounds', data[2], data[2], middle, 0, H),
                ('at-negative', '.05', '.02', middle, '-.05', 0),
                ('at-positive', '.05', '.02', middle, '.02', 0),
                ('below-negative', F('.05')-tiny, '.02', 'negative', '-.05', 0),
                ('above-positive', '.05', F('.02')-tiny, 'positive', '.02', 0),
                ('equal-negative', '.05', '.02', 'negative', '-.05', 0),
                ('equal-positive', '.05', '.02', 'positive', '.02', 0),
                ('past-bound', '.05', '.02', 'positive', data[2]+tiny, tiny),
                ('opposite', '.04', '.02', 'positive', '-.005', '.03')):
            yield f'{case}-{name}', (*data, F(m), F(p), d, F(ell), F(eta))
    for j, minus in enumerate((0, '.05', F('.15')-tiny, '.15', '.2', F('.2005')-tiny, '.2005', H)):
        for i, plus in enumerate((0, H)):
            yield f'A-negative-{j}-{i}', (*CASES['A'], F(minus), F(plus), 'negative',
                                         F('-.175'), F('.0255'))
    for case, ell, eta, left, right in (
            ('A', -H, '.15', '.25', '.25'), ('B', '.35', '.25', '.2', '.1'),
            ('B', '-.35', '.25', '.1', '.2'), ('B', '.35', '.251', '.199', '.099')):
        for i, (du, dv) in enumerate(product((-tiny, 0, tiny), repeat=2)):
            yield f'{case}-wrap-{ell}-{eta}-{i}', (
                *CASES[case], F(left)+du, F(right)+dv, middle, F(ell), F(eta))
    for label, case, m, p, ell, eta in (
            ('A-one-count', 'A', '.05', '.02', '-.175', '.025'),
            ('A-strict', 'A', '.149', '.02', '-.175', '.0255'),
            ('A-two-counts', 'A', '.15', '.02', '-.175', '.0255'),
            ('A-impossible', 'A', '.2005', '.02', '-.175', '.0255'),
            ('B-one-count', 'B', '.199', '.10', '.35', '.25'),
            ('B-four-counts', 'B', '.20', '.10', '.35', '.25'),
            ('B-no-counts', 'B', '.20', '.099', '.35', '.25'),
            ('B-impossible', 'B', '.199', '.099', '.35', '.25'),
            ('B-open', 'B', '.20', '.10', '.35', '.251')):
        d = 'negative' if case == 'A' else middle
        yield label, (*CASES[case], F(m), F(p), d, F(ell), F(eta))
    for i, shift in enumerate((F('.35'), F('-.35'))):
        for j, (m, p) in enumerate(product((0, tiny, F('.0005')), (F('.15'), F('.15')+tiny))):
            yield f'fixed-{i}-{j}', (shift, shift, F('.2'), F(m), p, middle, F('.075'), F('.0755'))
    for label, a, b, v, m, p, d, ell, eta in (
            ('half-negative', '-.001', '.001', H, H-tiny, 0, 'negative', -H, 0),
            ('half-middle', '-.001', '.001', H, H, 0, middle, -H, 0),
            ('half-positive', '-.001', '.001', H, 0, H-tiny, 'positive', -H, 0),
            ('positive-wrap', '-.001', '.001', H, 0, H-tiny, 'positive', -H, tiny),
            ('zero-bound', -H, H, 0, '.25', 0, middle, -H, H),
            ('zero-miss', -H, H, 0, 0, H, middle, tiny, 0),
            ('full-error', -H, H, H, 0, H, middle, -H, H),
            ('advance', -H, -H, '.3', '.15', '.3', middle, 0, 0)):
        yield label, (*map(F, (a, b, v, m, p)), d, F(ell), F(eta))


def span(t, prefix=''):
    return {prefix+k: v for k, v in zip(('lo', 'hi', 'left', 'right'),
                                       (t.lo, t.hi, int(t.left), int(t.right)), strict=True)}


def constructions(tables, point, pairs, selected, allowed, shared, label, meta):
    """Verify saved fields, reversals, offset bounds and each use of the witness."""
    a, b, v, m, p, d, ell, eta = point
    for i, key in enumerate(COUNTS):
        active, refs = [], []
        for n, pair in sorted(pairs.items()):
            item = possible(pair, *point, key)
            require(bool(item) == (selected is not None and n in selected[i]), 'construction')
            if not item:
                continue
            active.append(n)
            marks, reported = item
            require(ell == reported and all(any(contains(t, x.lag) for t in allowed)
                    for x in (marks.a, marks.b)), 'observed report')
            values = observe(pair, (D, a, b, v), key, marks)
            ref = n, a, b, v, item
            if ref not in shared:
                shared[ref] = len(shared)+1
                tables['witnesses'].append(dict(id=shared[ref], geometry=n, delta=D,
                    a=a, b=b, lag=v, ell=ell, error_a=abs(wrap(marks.a.lag-ell)),
                    error_b=abs(wrap(marks.b.lag-ell)), **values))
            refs.append(shared[ref])
        name = 'results' if label == 'profile' else 'examples'
        tables[name].append(dict(**meta, choice=key, geometries=vector(active) if allowed else None,
                                 witnesses=vector(refs) if allowed else None))


def compare(tables, pairs, pools, symmetric):
    """Evaluate in both directions. Keep actual observations separate from advance unions."""
    samples = [('profile', i, p) for i, p in enumerate(reports(), 1)]
    samples.extend((label, None, p) for label, p in examples())
    profiles, shared, scans, maps, settings = {}, {}, {}, {}, {}
    for label, number, point in samples:
        a, b, v, m, p, d, ell, eta = point
        selected = decisions(*point)
        allowed = offsets(v, m, p, d, ell, eta)
        require(bool(allowed) == (selected is not None), 'calibration')
        require(rules(a, b, v, d, ell, eta).at(m, p) == selected, 'inverse edges')
        if number:
            require(selected is not None and (d, selected) not in profiles, 'duplicate profile')
            profiles[d, selected] = number
            tables['profiles'].append(dict(profile=number, direction=d, **masks_as_fields(selected),
                symmetric_profile=symmetric.get((d, selected))))
        profile = profiles[d, selected] if selected is not None else None
        scan = scans.setdefault((a, b, v, m, p, d, eta), len(scans)+1)
        grid = maps.setdefault((a, b, v, d, ell, eta), len(maps)+1)
        setup = a, b, v, m, p, eta
        if setup not in settings:
            settings[setup] = len(settings)+1, union(*setup)
        index, advance = settings[setup]
        meta = dict(report=label, profile=profile, scan=scan, grid=grid, setup=index,
                    a=a, b=b, nu=v, minus=m, plus=p, direction=d, ell=ell, eta=eta,
                    feasible=int(bool(allowed)))
        if selected is not None:
            for i, group in enumerate(selected):
                require(set(group) <= set(advance[i]), 'advance inclusion')
                require(not i or set(group) <= set(selected[i-1]), 'count nesting')
        before = {'advance_'+k: x for k, x in costs(advance, pools).items()}
        tables['minimum'].append(dict(**meta, **costs(selected, pools), **before))
        for i, t in enumerate(allowed, 1):
            tables['offsets'].append(dict(report=label, profile=profile, part=i, **span(t)))
        for case, data in CASES.items():
            if (a, b, v) == data:
                expected = tuple(1425 in g for g in selected) if selected is not None else None
                require(narrow(case, allowed) == expected, 'Narrow short test')
        constructions(tables, point, pairs, selected, allowed, shared, label, meta)
    require(len(profiles) == 189 and len({m for _, m in profiles}) == 102
            and symmetric.keys() < profiles.keys(), 'edge inventory')
    return profiles, scans, maps, settings


def scans_and_maps(tables, profiles, scans, maps, pools):
    """Keep exact interval flags in both projections and list the minimal requirements."""
    def fields(d, selected):
        row = profiles[d, selected] if selected is not None else None
        return dict(feasible=int(selected is not None), profile=row, **masks_as_fields(selected),
                    **costs(selected, pools))

    for (a, b, v, m, p, d, eta), scan in scans.items():
        for s, mask in partition(a, b, v, m, p, d, eta):
            tables['ranges'].append(dict(scan=scan, a=a, b=b, nu=v, minus=m, plus=p,
                                         direction=d, eta=eta, **span(s), **fields(d, mask)))
    for point, grid in maps.items():
        a, b, v, d, ell, eta = point
        rule = rules(*point)
        terms = dict(rule.terms)
        for box in sorted(set(rule.calibration) | terms.keys()):
            tables['conditions'].append(dict(grid=grid, **span(box.minus, 'minus_'),
                **span(box.plus, 'plus_'), calibration=int(box in rule.calibration),
                **masks_as_fields(decode(terms.get(box, 0)))))
        for box, mask in edge_partition(*point):
            x, y = ((t.lo+t.hi)/2 for t in box)
            require(decisions(a, b, v, x, y, d, ell, eta) == mask, 'edge tile')
            tables['edges'].append(dict(grid=grid, a=a, b=b, nu=v, direction=d, ell=ell,
                eta=eta, **span(box.minus, 'minus_'), **span(box.plus, 'plus_'), **fields(d, mask)))


def controls(tables, earlier):
    """Restore every earlier observed result and all equal-edge advance comparisons."""
    by_report = {}
    for i, r in enumerate(earlier['minimum'], 1):
        a, b, v, t, d, ell, eta = (r[k] for k in ('a', 'b', 'nu', 'tau', 'direction', 'ell', 'eta'))
        selected = decisions(a, b, v, t, t, d, ell, eta)
        advance = union(a, b, v, t, t, eta)
        require(int(selected is not None) == r['feasible'], 'symmetric calibration')
        by_report[r['report'], r['profile']] = selected
        require(selected == rules(a, b, v, d, ell, eta).at(t, t), 'symmetric edge contact')
        tables['controls'].append(dict(source='minimum', row=i, tau=t, feasible=r['feasible'],
            **masks_as_fields(selected), **{'union_'+k: v for k, v in masks_as_fields(advance).items()}))
    for name in ('results', 'examples'):
        for row in earlier[name]:
            mask = by_report[row['report'], row['profile']]
            require(masks_as_fields(mask)[row['choice']] == row['geometries'], 'symmetric orders')
    scans = defaultdict(list)
    for r in earlier['ranges']:
        scans[r['scan']].append(r)
    for group in scans.values():
        r = group[0]
        pieces = partition(r['a'], r['b'], r['nu'], r['tau'], r['tau'], r['direction'], r['eta'])
        for (s, masks), row in zip(pieces, group, strict=True):
            require(int(masks is not None) == row['feasible'] and all(
                row[k] == value for k, value in {**span(s), **masks_as_fields(masks)}.items()),
                'symmetric reading ranges')
    for row in earlier['controls']:
        a, b, v, t, eta = (row[k] for k in ('a', 'b', 'nu', 'tau', 'eta'))
        if row['study'] == 429:
            mask = union(a, b, v, t, t, eta)
        else:
            mask = decisions(a, b, v, t, t, row['direction'], row['ell'], eta)
        require(masks_as_fields(mask)[row['choice']] == row['geometries'], 'earlier control')


def maxima(tables, orders, settings):
    """For each saved choice find one report preserving all tagged accurate vertices."""
    def covered(group):
        return {(o['case'], o['width_mm'], o['accurate'], measurement, horizontal)
                for o in orders if o['geometry'] in group
                for measurement in ('position', 'combined')
                if measurement == 'position' or o['circulation_link']
                for horizontal in ('hidden', 'known') if horizontal == 'hidden' or o['known_x']}

    def size(group):
        return sum(o['geometry'] in group for o in orders)

    for (a, b, v, m, p, eta), (index, advance) in settings.items():
        seen = {}
        for d in DIRECTIONS:
            for s, masks in partition(a, b, v, m, p, d, eta):
                if masks is not None:
                    seen.setdefault(masks, (d, (s.lo+s.hi)/2))
        # Simultaneous attainment for all four choices is stronger than
        # the per-choice result. It can fail even with exact readings.
        targets = tuple(map(covered, advance))
        joint = any(tuple(map(covered, masks)) == targets for masks in seen)
        for j, key in enumerate(COUNTS):
            target = advance[j]
            reports = {masks[j]: obs for masks, obs in seen.items()}
            require(set().union(*reports) == set(target), 'advance order union')
            vertices = targets[j]
            keep = max((x for x in reports if covered(x) == vertices), key=size)
            d, ell = reports[keep]
            require(decisions(a, b, v, m, p, d, ell, eta)[j] == keep, 'maximum report')
            tables['maxima'].append(dict(setup=index, a=a, b=b, nu=v, minus=m, plus=p,
                eta=eta, choice=key, union=vector(target), direction=d, ell=ell, kept=vector(keep),
                tagged_vertices=len(vertices), total=size(target), largest_single=max(map(size, reports)),
                kept_total=size(keep), full_list=int(target in reports), full_vector=int(advance in seen),
                joint_disjoint=int(joint)))


def build(inputs, earlier):
    tables = defaultdict(list)
    orders, pairs, summary, baseline = inputs
    inventory(tables, orders, pairs)
    circulation(tables, orders)
    require(tables['geometry'] == earlier['geometry'] and
            tables['circulation'] == earlier['circulation'], 'geometry and signed assignments')
    pools = dict(hidden=set(pairs),
                 known={r['geometry'] for r in tables['geometry'] if r['known_x']},
                 signed={r['geometry'] for r in tables['geometry'] if r['signed_orders']})
    symmetric = {(r['direction'], tuple(tuple(map(int, r[k].split())) for k in COUNTS)): r['profile']
                 for r in earlier['profiles']}
    profiles, scans, maps, settings = compare(tables, pairs, pools, symmetric)
    scans_and_maps(tables, profiles, scans, maps, pools)
    controls(tables, earlier)
    maxima(tables, orders, settings)
    # Certify any union or subset without claiming every subset is attainable.
    masks = {tuple(n for n, take in zip(sorted(pairs), flags, strict=True) if take)
             for flags in product((False, True), repeat=len(pairs))}
    group_counts(tables, orders, summary, masks, baseline)
    kept = {vector(group) for _, m in profiles for group in m}
    require(len(kept) == 38 and len(masks) == 128, 'geometry selections')
    require([r for r in tables['groups'] if r['geometries'] in kept] == earlier['groups'],
            'R430 matching or cover')
    by_map(tables, profiles)
    return tables


def run(folder: Path):
    tables = build(*recover())
    folder.mkdir()
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)
        print(name, len(records))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
