"""R426. Rebuild the earlier records, then certify circular calibration reports."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from pathlib import Path

from .ring_arrows_query import DOCS
from .ring_exact_lag_regions import minimum
from .ring_flight_check import rows
from .ring_gaps_check import circulation
from .ring_intervals_check import observe
from .ring_lag_arc import COUNTS, D, H, MODES, bands, onset, possible, wrap
from .ring_lag_arc_inputs import recover
from .ring_lag_arc_regions import limits, segments
from .ring_lag_check import group_counts
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs_check import inventory
from .ring_thresholds import write_csv


def reports(file, fields, count):
    """Read representative lengths only. The proofs supply no expected decisions."""
    with (DOCS/'r426'/file).open(newline='') as stream:
        records = csv.reader(stream, delimiter='\t')
        require(next(records) == fields.split(), file)
        data = [tuple(map(F, r)) for r in records]
    require(len(data) == len(set(data)) == count, 'representative inputs')
    return data


def examples():
    """Contacts, strict differences, both sides of zero and the half-step seam."""
    e, tiny = F(1, 1000), F(1, 10**18)
    for name, x, r in (
        ('left-edge', '.201', 0), ('left-edge-open', '.201', tiny),
        ('left-example', '.201', e), ('left-inside', '.2005', 0),
        ('right-edge', '.399', 0), ('right-edge-open', '.399', tiny),
        ('right-example', '.399', e), ('right-inside', '.3995', 0),
        ('half', -H, 0), ('across-wrap', -H, e), ('near-wrap', '-.399', e),
        ('midpoint', '.3', '.099'), ('past-midpoint', '.3', '.0991'),
        ('midpoint-wide', '.3', H), ('zero', 0, 0), ('cross-zero', 0, e),
        ('negative-side', '-.001', e), ('negative-cross', '-.001', e+tiny),
        ('positive-side', '.001', e), ('positive-cross', '.001', e+tiny),
        ('zero-through-w', 0, '.2'), ('one-side-through-w', '.1', '.1'),
        ('positive-half', '.2', '.2'), ('negative-half', '-.2', '.2'),
        ('one-count', '.05', '.049'), ('two-counts', '.05', '.0491'),
        ('hidden-x', '-.0005', 0), ('hidden-limit', '-.1', '.099'),
        ('hidden-return', '-.1', '.0991'), ('signed-no-count', '-.1', '.05'),
    ):
        yield name, (-e, e, F(x), F(r))
    for name, x, r in (
        ('same-sign-exact', '-.3', 0), ('same-sign', '-.3', e),
        ('same-sign-tiny', '-.3', tiny), ('same-sign-wide', '-.3', '.2'),
        ('positive-contact', '.25', '.05'), ('positive-extra', '.25', '.051'),
        ('negative-contact', '-.15', '.05'), ('negative-extra', '-.15', '.051'),
        ('fixed-wrap', -H, '.1'), ('fixed-past-wrap', -H, '.101'),
        ('hidden-control', '-.0005', 0), ('whole-fixed', 0, H),
    ):
        yield name, (F('-.3'), F('-.3'), F(x), F(r))
    for name, a, b, x, r in (
        ('one-direction', 0, '.002', 0, e), ('other-direction', '-.002', 0, 0, e),
        ('exact-zero', 0, 0, -H, H), ('shift-left', -H, -H, -H, H),
        ('shift-right', H, H, -H, H), ('whole', -H, H, '.1', H),
        ('isolated', '-.1', '.1', '.3', 0), ('isolated-open', '-.1', '.1', '.3', tiny),
        ('inside-negative', '-.35', '-.25', 0, '.25'),
        ('touch-negative', '-.35', '-.25', '.175', '.025'),
        ('past-negative', '-.35', '-.25', '.175', '.026'),
        ('singleton-minus', '-.1', '-.1', '-.1', e),
        ('singleton-plus', '.1', '.1', '-.1', e),
        ('asymmetric', '-.02', '.04', '.3', '.06'),
        ('wrap-touch', '-.25', '-.25', '.375', '.025'),
        ('wrap-cross', '-.25', '-.25', '.375', '.026'),
        ('tiny', -tiny, tiny, tiny, 2*tiny),
    ):
        yield name, tuple(map(F, (a, b, x, r)))


def controls(tables, pairs, prior):
    """Recover all earlier results and examples at this spacing, including unions."""
    def mask(a, b, x, r, key, mode):
        return {n for n, pair in pairs.items()
                if (t := onset(pair, a, b, x, key, mode)) and t.admits(r)}

    def check(source, name, i, row, key, report, expected):
        a, b = F(row['a']), F(row['b'])
        v = F(row.get('nu', row.get('lag', 0)))
        x = F(row.get('exact_lag', 0))
        direction = row.get('lag_sign', '')
        impossible = not v and direction in ('negative', 'positive')
        if report == 'exact':
            found = mask(a, b, x, F(0), key, 'arc')
        elif report in ('hidden', 'value'):
            found = mask(a, b, 0, v, key, 'union' if report == 'value' else 'arc')
        else:
            mode = 'union' if report == 'union' else 'arc'
            signs = ('negative', 'positive') if direction == 'reported' else (direction,)
            found = set()
            for sy in signs:
                if sy == 'zero':
                    found |= mask(a, b, 0, 0, key, mode)
                else:
                    require(sy in ('negative', 'positive'), 'lag sign')
                    center = v/2 if sy == 'positive' else -v/2
                    found |= mask(a, b, center, v/2, key, mode)
        result = vector(sorted(found))
        require(result == expected, f'R{source} {name} {i} {key}')
        tables['controls'].append(dict(source=source, table=name, row=i, a=a, b=b, nu=v,
            nominal=x if 'exact_lag' in row else None, choice=key, test=report,
            lag_sign=direction, impossible=int(impossible), geometries=result))

    for name in ('results', 'examples'):
        for i, row in enumerate(rows(423, name), 1):
            if F(row['delta']) == D:
                check(423, name, i, row, row['choice'], 'hidden', row['geometries'])
        for i, row in enumerate(rows(424, name), 1):
            if F(row['delta']) == D:
                report = 'hidden' if row['lag_sign'] == 'hidden' else 'sign'
                check(424, name, i, row, row['choice'], report, row['geometries'])
        for i, row in enumerate(prior[name], 1):
            if row['delta'] == D:
                check(425, name, i, row, row['choice'], row['mode'], row['geometries'])
    for i, row in enumerate(prior['planning'], 1):
        if row['delta'] == D:
            for key in COUNTS:
                check(425, 'planning', i, dict(row, lag_sign='reported'), key, row['saved'], row[key])
    require(Counter(r['source'] for r in tables['controls']) == {423: 288, 424: 2260, 425: 712},
            'earlier results at this spacing')
    checked = 0
    for row in prior['ranges']:
        if row['delta'] == D:
            pair = pairs[row['geometry']]
            require(vector(bands(pair, row['a'], row['b'], 0, row['choice'])) == row['bands'],
                    'R425 exact bands')
            checked += 1
    require(checked == 476, 'R425 band inventory')


def cross_sections(tables, pairs):
    """The earlier exact bands, and every minimal extra segment for the center report."""
    for i, (a, b) in enumerate(reports('centers.tsv', 'a b', 217), 1):
        for key in COUNTS:
            for n, pair in sorted(pairs.items()):
                extra = segments(n, a, b, key)
                tables['segments'].append(dict(center=i, a=a, b=b, choice=key, geometry=n,
                    exact=vector(bands(pair, a, b, 0, key)), count=len(extra),
                    cross=vector(f'[{v},{u}]' for v, u in extra)))
    require(sum(r['count'] for r in tables['segments']) == 1122, 'additional segments')


def onsets(tables, pairs, a, b, ell):
    for key in COUNTS:
        for n, pair in sorted(pairs.items()):
            result = limits(n, pair, a, b, ell, key)
            strict = result.strict()
            row = dict(a=a, b=b, ell=ell, choice=key, geometry=n, exact=int(result.exact))
            for mode in ('union', 'arc'):
                t = onset(pair, a, b, ell, key, mode)
                require(t == getattr(result, mode), 'first radius')
                row[mode+'_infimum'] = t.radius if t else None
                row[mode+'_attained'] = int(t.attained) if t else None
            row['arc_only'] = f'({strict[0]},{strict[1]}]' if strict else ''
            tables['onsets'].append(row)


def ranges(tables, pairs, a, b, eta):
    for key in COUNTS:
        for n, pair in sorted(pairs.items()):
            row = dict(a=a, b=b, eta=eta, choice=key, geometry=n)
            for mode in MODES:
                row[mode] = vector(bands(pair, a, b, eta, key, mode))
            tables['ranges'].append(row)


def compare(tables, pairs):
    pools = {
        'hidden_x': set(pairs),
        'known_x': {r['geometry'] for r in tables['geometry'] if r['known_x']},
        'combined': {r['geometry'] for r in tables['geometry'] if r['signed_orders']},
    }
    centers, radii, masks, shared, seen = set(), set(), set(), {}, {}
    cases = reports('cases.tsv', 'a b ell eta', 500)
    samples = [('profile', i, point) for i, point in enumerate(cases, 1)]
    samples.extend((name, None, point) for name, point in examples())
    for name, case, point in samples:
        a, b, ell, eta = point
        if (a, b, ell) not in centers:
            onsets(tables, pairs, a, b, ell)
            centers.add((a, b, ell))
        if (a, b, eta) not in radii:
            ranges(tables, pairs, a, b, eta)
            radii.add((a, b, eta))
        meta = dict(report=name, profile=case, a=a, b=b, ell=ell, eta=eta)
        outcomes = {m: {} for m in MODES}
        for key in COUNTS:
            previous = set()
            for m, mode in enumerate(MODES):
                active, links = [], []
                for n, pair in sorted(pairs.items()):
                    item = possible(pair, *point, key, mode)
                    required = limits(n, pair, a, b, ell, key).decisions(eta)[m]
                    require(bool(item) == required, 'compact segments')
                    if not item:
                        continue
                    active.append(n)
                    x, y = item.a.lag, item.b.lag
                    require(max(abs(wrap(t-ell)) for t in (x, y)) <= eta, 'circular report')
                    require(mode == 'arc' or x == y, 'common offset')
                    require(mode != 'exact' or x == ell, 'nominal offset')
                    bound = max(abs(x), abs(y))
                    values = observe(pair, (D, a, b, bound), key, item)
                    ref = n, a, b, item
                    if ref not in shared:
                        shared[ref] = len(shared)+1
                        tables['witnesses'].append(dict(id=shared[ref], geometry=n, delta=D,
                                                         a=a, b=b, lag=bound, **values))
                    links.append(shared[ref])
                require(previous <= set(active), 'lost a match with less offset information')
                previous = set(active)
                choices = outcomes[mode]
                if choices:
                    require(previous <= set(choices[next(reversed(choices))]), 'extra counts')
                mask = tuple(active)
                masks.add(mask)
                choices[key] = mask
                tables['results'].append(dict(**meta, choice=key, mode=mode,
                    geometries=vector(mask), witnesses=vector(links)))
        code = tuple(outcomes[m][k] for m in MODES for k in COUNTS)
        if case:
            require(code not in seen, 'duplicate outcome')
            seen[code] = case
        else:
            require(code in seen, 'example outside profiles')
        for label, pool in pools.items():
            row = dict(**meta, comparison=label)
            for mode, options in outcomes.items():
                cost = minimum(pool, options)
                row[mode] = cost if cost is not None else 'fail'
            tables['minimum'].append(row)
    require((len(seen), len(masks)) == (500, 40), 'profiles and selections')
    return masks


def differences(tables, pairs):
    """Give the first profile of each kind, keeping every geometry separate."""
    first = {}
    for row in tables['results']:
        current = set(map(int, row['geometries'].split()))
        key, mode = row['choice'], row['mode']
        if mode == 'exact':
            exact = current
        elif mode == 'union':
            union = current
        else:
            for n in sorted(pairs):
                label = ('exact' if n in exact else 'union_only' if n in union else
                         'arc_only' if n in current else 'absent')
                first.setdefault((key, n, label), row['profile'])
    for key in COUNTS:
        for n in sorted(pairs):
            row = dict(choice=key, geometry=n)
            for label in ('exact', 'union_only', 'arc_only', 'absent'):
                row[label] = first.get((key, n, label))
            tables['differences'].append(row)


def transitions(tables):
    """All changes in the minimum when replacing a shared offset by a measured arc."""
    fields = ('problem', 'case', 'width_mm', 'measurement', 'horizontal')
    by_scope = defaultdict(dict)
    for r in tables['groups']:
        by_scope[tuple(r[k] for k in fields)][r['geometries']] = r['status']
    profiles = defaultdict(dict)
    for r in tables['results']:
        profiles[r['profile']][r['mode'], r['choice']] = r['geometries']
    for group, status in by_scope.items():
        first = {}
        for number, outcomes in profiles.items():
            def least(mode):
                for key, counts in COUNTS.items():
                    result = status[outcomes[mode, key]]
                    if result == 'no link':
                        return result
                    if result == 'separated':
                        return len(counts)
                return 'fail'
            first.setdefault((least('union'), least('arc')), number)
        for (shared, separate), number in first.items():
            tables['transitions'].append(dict(zip(fields, group, strict=True),
                union=shared, arc=separate, first_profile=number))
    require(len(by_scope) == 88 and len(profiles) == 500, 'scope coverage')


def build(inputs, earlier):
    tables = defaultdict(list)
    orders, pairs, summary, baseline = inputs
    inventory(tables, orders, pairs)
    circulation(tables, orders)
    require(tables['geometry'] == earlier['geometry'] and
            tables['circulation'] == earlier['circulation'], 'geometry and signed assignments')
    controls(tables, pairs, earlier)
    cross_sections(tables, pairs)
    masks = compare(tables, pairs)
    group_counts(tables, orders, summary, masks, baseline)
    tables['examples'] = [r for r in tables['results'] if r['report'] != 'profile']
    tables['results'] = [r for r in tables['results'] if r['report'] == 'profile']
    differences(tables, pairs)
    transitions(tables)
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
