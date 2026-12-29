"""R430. Archive exact conditional decisions, absolute records and scope certificates."""
import argparse
from collections import defaultdict
import csv
from fractions import Fraction as F
from pathlib import Path

from .ring_arrows_query import DOCS
from .ring_flight_check import rows
from .ring_gaps_check import circulation
from .ring_intervals_check import observe
from .ring_lag_check import group_counts
from .ring_lag_report import COUNTS, D, H, contains, offsets, possible, wrap
from .ring_lag_report_inputs import recover
from .ring_lag_report_regions import decisions, minimum, narrow, partition, union
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs_check import inventory
from .ring_thresholds import write_csv

CASES = {'A': (F('-.35'), F('-.25'), F('.25')), 'B': (F('-.001'), F('.001'), F('.2'))}
UNRESOLVED = 'unresolved'


def reports():
    """Representatives supply only settings, direction and reading."""
    with (DOCS/'r430/cases.tsv').open(newline='') as stream:
        records = csv.reader(stream, delimiter='\t')
        require(next(records) == 'a b nu tau direction ell eta'.split(), 'report columns')
        points = [(*map(F, row[:4]), row[4], *map(F, row[5:])) for row in records]
    require(len(points) == len(set(points)) == 186 and all(len(p) == 7 for p in points),
            'representative reports')
    return points


def examples():
    """The two Narrow cases, band contacts, resolved signs, wrap and fixed shifts."""
    tiny = F(1, 10**18)
    for label, data in CASES.items():
        for d, readings in (
                ('negative', ('-.275', '-.225', '-.175', '-.05', '-.025')),
                (UNRESOLVED, ('-.075', '-.05', '-.025', '-.024', 0, '.024', '.025',
                              '.0255', '.026', '.05', '.075', '.076')),
                ('positive', ('.025', '.05', '.175', '.225', '.275'))):
            for x in readings:
                name = '0' if not x else ('minus-' if x[0] == '-' else 'plus-')+'0'+x.lstrip('-')
                yield f'{label}-{d}-{name}', (*data, F('.05'), d, F(x), F('.025'))
        for tag, tau, d, ell, eta in (
                ('exact-zero', 0, UNRESOLVED, 0, 0),
                ('exact-minus', '.05', UNRESOLVED, '-.05', 0),
                ('exact-plus', '.05', UNRESOLVED, '.05', 0),
                ('exact-negative', '.05', 'negative', '-.05', 0),
                ('exact-positive', '.05', 'positive', '.05', 0),
                ('wrong-sign', '.05', 'positive', '-.005', '.06'),
                ('past-bound', '.05', 'positive', data[2]+tiny, tiny),
                ('tiny', tiny, UNRESOLVED, 0, tiny),
                ('tiny-touch', tiny, UNRESOLVED, tiny, tiny),
                ('old-zero', '.0005', UNRESOLVED, 0, '.0005'),
                ('old-minus', '.0005', UNRESOLVED, '-.0005', '.0005'),
                ('old-plus', '.0005', UNRESOLVED, '.0005', '.0005'),
                ('old-contact', '.0005', UNRESOLVED, '.001', '.0005'),
                ('sign-zero', 0, UNRESOLVED, 0, H),
                ('sign-positive', 0, 'positive', 0, '.025'),
                ('full', H, UNRESOLVED, -H, H),
                ('full-negative', H, 'negative', -H, H)):
            yield f'{label}-{tag}', (*data, F(tau), d, F(ell), F(eta))
    for label, case, tau, d, ell, eta in (
            ('outer-left', 'A', '.05', 'negative', F('-.175')-tiny, '.025'),
            ('outer-right', 'A', '.05', 'negative', F('-.175')+tiny, '.025'),
            ('outer-wider', 'A', '.05', 'negative', '-.175', '.0255'),
            ('wrap-at', 'A', '.25', UNRESOLVED, -H, '.15'),
            ('wrap-before', 'A', '.25', UNRESOLVED, H-tiny, '.15'),
            ('wrap-after', 'A', '.25', UNRESOLVED, -H+tiny, '.15'),
            ('wrap-inside', 'A', '.25', UNRESOLVED, '.399', '.26'),
            ('two-pieces', 'B', '.2', UNRESOLVED, '.35', '.25'),
            ('before-contact', 'B', '.05', UNRESOLVED, F('.026')-tiny, '.025'),
            ('after-contact', 'B', '.05', UNRESOLVED, F('.026')+tiny, '.025')):
        yield label, (*CASES[case], F(tau), d, F(ell), F(eta))
    for label, s in (('facing', F('.35')), ('far', F('-.35'))):
        for i, tau in enumerate((F('.15'), F('.1505'))):
            for j, eta in enumerate((F('.075'), F('.0755'))):
                yield f'{label}-{i}-{j}', (s, s, F('.2'), tau, UNRESOLVED, F('.075'), eta)
    for label, a, b, v, tau, d, ell, eta in (
            ('minus-half', '-.001', '.001', H, H-tiny, 'negative', -H, 0),
            ('plus-half', '-.001', '.001', H, H-tiny, 'positive', -H, 0),
            ('half-inside', '-.001', '.001', H, H, UNRESOLVED, -H, 0),
            ('positive-wrap', '-.001', '.001', H, H-tiny, 'positive', -H, tiny),
            ('fixed', '-.3', '-.3', '.3', '.1', 'positive', '.25', '.05'),
            ('fixed-zero', 0, 0, H, H, UNRESOLVED, 0, 0),
            ('zero-bound', -H, H, 0, H, UNRESOLVED, -H, H),
            ('zero-outside', -H, H, 0, 0, UNRESOLVED, tiny, 0),
            ('unrestricted', -H, H, H, H, UNRESOLVED, -H, H)):
        yield label, (*map(F, (a, b, v, tau)), d, F(ell), F(eta))


def costs(masks, pools):
    return {name: minimum(masks, pool) if masks is not None else None
            for name, pool in pools.items()}


def masks_as_fields(masks):
    return {key: vector(masks[i]) if masks is not None else None
            for i, key in enumerate(COUNTS)}


def compare(tables, pairs):
    pools = dict(hidden=set(pairs),
                 known={r['geometry'] for r in tables['geometry'] if r['known_x']},
                 signed={r['geometry'] for r in tables['geometry'] if r['signed_orders']})
    samples = [('profile', i, p) for i, p in enumerate(reports(), 1)]
    samples.extend((label, None, p) for label, p in examples())
    profiles, shared, scans, advances = {}, {}, {}, {}
    for label, number, point in samples:
        a, b, v, tau, d, ell, eta = point
        selected = decisions(*point)
        allowed = offsets(v, tau, d, ell, eta)
        require(bool(allowed) == (selected is not None), 'report calibration')
        if number:
            require(selected is not None and (d, selected) not in profiles, 'duplicate profile')
            profiles[d, selected] = number
        profile = profiles[d, selected] if selected is not None else None
        scan = scans.setdefault((a, b, v, tau, d, eta), len(scans)+1)
        meta = dict(report=label, profile=profile, scan=scan, a=a, b=b, nu=v, tau=tau,
                    direction=d, ell=ell, eta=eta, feasible=int(bool(allowed)))
        prior = (a, b, v, tau, eta)
        if prior not in advances:
            advances[prior] = union(*prior)
        advance = advances[prior]
        before = {'advance_'+k: x for k, x in costs(advance, pools).items()}
        tables['minimum'].append(dict(**meta, **costs(selected, pools), **before))
        for i, t in enumerate(allowed, 1):
            tables['offsets'].append(dict(report=label, profile=profile, part=i,
                lo=t.lo, hi=t.hi, left=int(t.left), right=int(t.right)))
        for case, setting in CASES.items():
            if setting == (a, b, v):
                answer = None if selected is None else tuple(1425 in m for m in selected)
                require(narrow(case, allowed) == answer, 'Narrow rule')
        for i, key in enumerate(COUNTS):
            active, links = [], []
            for n, pair in sorted(pairs.items()):
                item = possible(pair, *point, key)
                require(bool(item) == (selected is not None and n in selected[i]), 'mark decision')
                if not item:
                    continue
                active.append(n)
                marks, reported = item
                require(ell == reported and all(any(contains(t, x.lag) for t in allowed)
                       for x in (marks.a, marks.b)), 'actual report')
                values = observe(pair, (D, a, b, v), key, marks)
                ref = n, a, b, v, item
                if ref not in shared:
                    shared[ref] = len(shared)+1
                    tables['witnesses'].append(dict(id=shared[ref], geometry=n, delta=D,
                        a=a, b=b, lag=v, ell=ell, error_a=abs(wrap(marks.a.lag-ell)),
                        error_b=abs(wrap(marks.b.lag-ell)), **values))
                links.append(shared[ref])
            require(set(active) <= set(advance[i]), 'advance inclusion')
            if i and selected:
                require(set(active) <= set(selected[i-1]), 'count nesting')
            name = 'results' if number else 'examples'
            tables[name].append(dict(**meta, choice=key,
                geometries=vector(active) if allowed else None, witnesses=vector(links) if allowed else None))
    require(len(profiles) == 186 and len({m for _, m in profiles}) == 99, 'report inventory')
    for (a, b, v, tau, d, eta), scan in scans.items():
        for t, m in partition(a, b, v, tau, d, eta):
            profile = profiles[d, m] if m is not None else None
            tables['ranges'].append(dict(scan=scan, a=a, b=b, nu=v, tau=tau,
                direction=d, eta=eta, lo=t.lo, hi=t.hi, left=int(t.left), right=int(t.right),
                feasible=int(m is not None), profile=profile, **masks_as_fields(m), **costs(m, pools)))
    return profiles


def controls(tables, earlier, profiles):
    """Compare identical order sets before any totals, disjoint maxima or costs."""
    arc_vectors, band_vectors = set(), set()
    for name in ('results', 'examples'):
        for study, mode, records, vectors in (
                (426, 'arc', rows(426, name), arc_vectors),
                (429, 'band', earlier[name], band_vectors)):
            for i, r in enumerate(records, 1):
                if r['mode'] != mode:
                    continue
                a, b, eta = (F(r[k]) for k in ('a', 'b', 'eta'))
                key = r['choice']
                if study == 426:
                    v, tau, d, ell = H, H, UNRESOLVED, F(r['ell'])
                    masks = decisions(a, b, v, tau, d, ell, eta)
                else:
                    v, tau, d, ell = r['nu'], r['tau'], None, None
                    masks = union(a, b, v, tau, eta)
                vectors.add(masks)
                match = vector(masks[tuple(COUNTS).index(key)])
                require(match == r['geometries'], 'earlier order set')
                tables['controls'].append(dict(study=study, source=name, row=i, a=a, b=b, nu=v,
                    tau=tau, direction=d, ell=ell, eta=eta, choice=key, geometries=match))
    current = {m for _, m in profiles}
    require(len(arc_vectors) == 95 and arc_vectors < current, 'arc limit')
    require(len(band_vectors) == 24 and len(band_vectors-current) == 2, 'advance vectors')
    for (d, m), number in profiles.items():
        tables['profiles'].append(dict(profile=number, direction=d, **masks_as_fields(m),
            also_arc=int(m in arc_vectors), also_advance=int(m in band_vectors)))


def by_map(tables, profiles):
    """Use a single set of maximum matchings and covers for all reports."""
    columns = ('problem', 'case', 'width_mm', 'measurement', 'horizontal')
    groups = defaultdict(dict)
    for row in tables['groups']:
        groups[tuple(row[k] for k in columns)][row['geometries']] = row
    require(len(groups) == 88, 'scope inventory')
    for (_, masks), number in profiles.items():
        for group, data in groups.items():
            row = dict(profile=number, **dict(zip(columns, group, strict=True)))
            least = 'fail'
            for (key, counts), mask in zip(COUNTS.items(), masks, strict=True):
                r = data[vector(mask)]
                if r['status'] == 'no link':
                    least, row[key] = 'no link', None
                else:
                    row[key] = f"{r['comparisons']}/{r['disjoint']}"
                    if least == 'fail' and r['status'] == 'separated':
                        least = str(len(counts))
            tables['by_map'].append(dict(**row, least=least))


def build(inputs, earlier):
    tables = defaultdict(list)
    orders, pairs, summary, baseline = inputs
    inventory(tables, orders, pairs)
    circulation(tables, orders)
    require(tables['geometry'] == earlier['geometry'] and
            tables['circulation'] == earlier['circulation'], 'geometry and signed assignments')
    profiles = compare(tables, pairs)
    masks = {group for _, m in profiles for group in m}
    require(len(masks) == 38, 'geometry selections')
    controls(tables, earlier, profiles)
    group_counts(tables, orders, summary, masks, baseline)
    kept = {vector(m) for m in masks}
    previous = [r for r in rows(426, 'groups') if r['geometries'] in kept]
    for current, saved in zip(tables['groups'], previous, strict=True):
        require({k: '' if v is None else str(v) for k, v in current.items()} == saved,
                'R426 matching or cover')
    prior = {r['geometries'] for r in earlier['groups']}
    require([r for r in tables['groups'] if r['geometries'] in prior] == earlier['groups'],
            'R429 matching or cover')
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
