"""R428. Reproduce R427 and archive joint thresholds and complete records."""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_arrows_query import DOCS
from .ring_exact_lag_regions import minimum
from .ring_gaps_check import circulation
from .ring_intervals_check import observe
from .ring_lag_arc import _construct, wrap
from .ring_lag_check import group_counts
from .ring_lag_joint import COUNTS, D, H, MODES, plans, possible, rectangles, routes
from .ring_lag_joint_inputs import recover
from .ring_lag_joint_regions import limits
from .ring_lag_plan_check import examples as previous_examples, reports as prior_reports
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs import sign
from .ring_signs_check import inventory
from .ring_thresholds import write_csv


def reports():
    """Read lengths only. Expected outcomes belong to the independent check."""
    with (DOCS/'r428/cases.tsv').open(newline='') as stream:
        data = csv.reader(stream, delimiter='\t')
        require(next(data) == ['a', 'b', 'nu', 'eta'], 'case fields')
        cases = [tuple(map(F, row)) for row in data]
    require(len(cases) == len(set(cases)) == 35 and all(len(p) == 4 for p in cases),
            'joint reports')
    return cases


def examples():
    """Retain the R427 examples, then probe both ends of the new margin."""
    yield from previous_examples()
    tiny = F(1, 10**18)
    for label, a, b, v, r in (
        ('outer', '-.35', '-.25', '.25', '.025'),
        ('reflected', '.25', '.35', '.25', '.025'),
        ('negative-first', '-.32', '-.24', '.23', '.02'),
        ('positive-first', '-.36', '-.28', '.23', '.02'),
        ('largest', '-.3', '-.3', '.30', '.05'),
    ):
        for side, offset in (('below', -tiny), ('equal', 0), ('above', tiny)):
            yield label+'-'+side, (F(a), F(b), F(v), F(r)+offset)
    for label, a, b, v, eta in (
        ('outer-both', '-.35', '-.25', '.25', '.0255'),
        ('outer-looser', '-.35', '-.25', F('.25')+tiny, '.025'),
        ('touch-minus', '-.35', '-.35', F('.25')+tiny, tiny),
        ('touch-plus', '-.25', '-.25', F('.25')+tiny, tiny),
        ('both-touches', '-.30', '-.30', F('.30')+tiny, tiny),
        ('central-full', '-.001', '.001', '.2', '.4'),
        ('central-above', '-.001', '.001', F('.2')+tiny, '.4'),
    ):
        yield label, tuple(map(F, (a, b, v, eta)))


def controls(tables, pairs, earlier):
    """Retain the earlier modes and bind each earlier outcome to its joint subset."""
    for name in ('results', 'examples'):
        for i, row in enumerate(earlier[name], 1):
            a, b, v, eta = (row[t] for t in ('a', 'b', 'nu', 'eta'))
            key, mode = row['choice'], row['mode']
            answers = {n: limits(n, a, b, v, key).decisions(eta) for n in sorted(pairs)}
            old = {n for n, tests in answers.items() if tests[MODES.index(mode)]}
            joint = {n for n, tests in answers.items() if tests[MODES.index('joint')]}
            require(row['geometries'] == vector(sorted(old)), 'lost R427 control')
            require(old <= joint if mode == 'value' else joint <= old, 'information ordering')
            relation = 'equal' if old == joint else 'superset' if old < joint else 'subset'
            tables['controls'].append(dict(source=name, row=i, a=a, b=b, nu=v, eta=eta,
                choice=key, mode=mode, earlier=row['geometries'], joint=vector(sorted(joint)),
                joint_relative_to_earlier=relation))
    require(len(tables['controls']) == 1344, 'earlier cases')


def gap_evidence(tables, i, pair, n, a, b, v, key, first):
    """Keep the undominated gaps of the actual same-sign rectangles."""
    gaps = {(path.lower.hi, path.upper.lo)
            for left, right, keys in rectangles(pair, a, b) if key in keys
            for path in routes(left, right, v)}
    require(gaps and min(y-x for x, y in gaps) == 2*first.radius, 'gap length')
    for x, y in sorted(gaps):
        if any(x <= p <= q <= y and (p, q) != (x, y) for p, q in gaps):
            continue
        require(x <= y and x*y > 0, 'wrong gap direction')
        tables['gaps'].append(dict(bound=i, geometry=n, choice=key, a=a, b=b, nu=v,
            direction=sign(x), left=x, right=y, half_gap=(y-x)/2,
            shortest=int(y-x == 2*first.radius)))


def onsets(tables, pairs, earlier):
    """Store the joint infimum and its inclusion, even when only η = 0 separates."""
    bounds = prior_reports('bounds.tsv', 'a b nu', 3221)
    source = iter(earlier['onsets'])
    for i, (a, b, v) in enumerate(bounds, 1):
        for key in COUNTS:
            row = dict(bound=i, a=a, b=b, nu=v, choice=key)
            old = next(source)
            require(all(old[k] == t for k, t in row.items()), 'R427 ordering')
            exact, sign_only = [], []
            for n, pair in sorted(pairs.items()):
                path = plans(pair, a, b, v)[key]
                first = path.onset if path else None
                rule = limits(n, a, b, v, key)
                field = f'g{n}'
                require(first == rule.joint and old[field] == (
                    str(rule.reading) if rule.reading else 'never'), 'radius and attainment')
                row[field] = str(first) if first else 'never'
                if first:
                    sign_only.append(n)
                    if first.admits(0):
                        exact.append(n)
                    else:
                        gap_evidence(tables, i, pair, n, a, b, v, key, first)
            require(old['value'] == vector(exact) and old['sign'] == vector(sign_only),
                    'exact and full limits')
            row.update(value=old['value'], sign=old['sign'], hidden=old['hidden'])
            tables['onsets'].append(row)
    require(next(source, None) is None, 'unused R427 onsets')


def worked(tables, pairs, earlier):
    """Separate the signs of the true offsets from the sign of the common reading."""
    def add(row):
        x, y = row['lag_a'], row['lag_b']
        ell, eta = row['ell'], row['eta']
        require(-H <= ell < H and max(abs(wrap(t-ell)) for t in (x, y)) <= eta,
                'worked reading')
        same = sign(x) == sign(y)
        if same:
            rule = limits(row['geometry'], row['a'], row['b'], row['lag'], row['choice'])
            require(rule.joint and rule.joint.admits(eta), 'worked joint record')
        tables['worked'].append(dict(**row, sign_a=sign(x), sign_b=sign(y),
                                     reading_sign=sign(ell), joint=int(same)))

    for row in earlier['worked']:
        add(row)
    for name, n, key, a, b, v, ell, eta, x, y in (
        ('two-exact', 1425, 'two', '-.35', '-.25', '.25', '-.1', 0, '-.1', '-.1'),
        ('negative', 1425, 'all', '-.35', '-.25', '.25', '-.175', '.0255', '-.1495', '-.2005'),
        ('positive', 1425, 'all', '-.35', '-.25', '.25', '.175', '.0255', '.2005', '.1495'),
        ('reflected', 177, 'all', '.25', '.35', '.25', '-.175', '.0255', '-.1495', '-.2005'),
        ('outside-opposite', 1425, 'all', '-.35', '-.25', '.25', '.399', '.26', '-.1495', '-.2005'),
        ('central-lower', 1425, 'lower', '-.001', '.001', '.2', '.0005', 0, '.0005', '.0005'),
        ('central-opposite', 1425, 'lower', '-.001', '.001', '.2', '-.0005', '.001', '.0005', '.0005'),
        ('seam', 1425, 'all', '-.001', '.001', '.4', '.3995', '.0005', '-.4', '-.4'),
        ('touch', 1425, 'all', '-.3', '-.3', '.301', '-.30', '.001', '-.2995', '-.3005'),
    ):
        a, b, v, ell, eta, x, y = map(F, (a, b, v, ell, eta, x, y))
        item = _construct(pairs[n], a, b, x, y, key)
        values = observe(pairs[n], (D, a, b, v), key, item)
        add(dict(report=name, geometry=n, choice=key, delta=D,
                 a=a, b=b, lag=v, ell=ell, eta=eta, **values))


def compare(tables, pairs):
    """Deduplicate complete records only after checking every field of every use."""
    pools = {'hidden_x': set(pairs),
             'known_x': {r['geometry'] for r in tables['geometry'] if r['known_x']},
             'combined': {r['geometry'] for r in tables['geometry'] if r['signed_orders']}}
    masks, seen, shared = set(), set(), {}
    samples = [('profile', i, point) for i, point in enumerate(reports(), 1)]
    samples.extend((name, None, point) for name, point in examples())
    for name, number, point in samples:
        a, b, v, eta = point
        meta = dict(report=name, profile=number, a=a, b=b, nu=v, eta=eta)
        outcomes = {mode: {} for mode in MODES}
        overlap = {}
        for key in COUNTS:
            for i, mode in enumerate(MODES):
                active, links = [], []
                for n, pair in sorted(pairs.items()):
                    found = possible(pair, *point, key, mode)
                    require(bool(found) == limits(n, a, b, v, key).decisions(eta)[i],
                            'threshold and complete record')
                    if not found:
                        continue
                    active.append(n)
                    marks, ell = found
                    values = observe(pair, (D, a, b, v), key, marks)
                    ref = n, a, b, v, found
                    if ref not in shared:
                        shared[ref] = len(shared)+1
                        tables['witnesses'].append(dict(id=shared[ref], geometry=n, delta=D,
                            a=a, b=b, lag=v, ell=ell, **values))
                    links.append(shared[ref])
                choices = outcomes[mode]
                if choices:
                    require(set(active) <= set(choices[next(reversed(choices))]), 'count nesting')
                choices[key] = tuple(active)
                masks.add(tuple(active))
                tables['results'].append(dict(**meta, choice=key, mode=mode,
                    geometries=vector(active), witnesses=vector(links)))
            exact, reading, signed, joint, hidden = (set(o[key]) for o in outcomes.values())
            require(exact <= joint <= reading & signed and reading | signed <= hidden, 'inclusions')
            require(joint == exact if eta == 0 else signed <= reading, 'separate instruments')
            require(eta < v/2 or joint == signed, 'full sign limit')
            overlap[key] = tuple(sorted(reading & signed))
        code = tuple(t for values in outcomes.values() for t in values.values())
        require((code not in seen) == bool(number), 'joint outcome inventory')
        seen.add(code)
        for label, pool in pools.items():
            row = dict(**meta, comparison=label)
            for mode, options in {**outcomes, 'intersection': overlap}.items():
                cost = minimum(pool, options)
                row[mode] = cost if cost is not None else 'fail'
            tables['minimum'].append(row)
    require((len(seen), len(masks)) == (35, 11), 'profiles and selections')
    return masks


def comparisons(tables, pairs):
    """Locate the first profile for each distinction and each scope's cost vector."""
    outcomes = defaultdict(dict)
    for row in tables['results']:
        outcomes[row['profile']][row['mode'], row['choice']] = row['geometries']
    for key in COUNTS:
        for n in sorted(pairs):
            events = {}
            for number, data in outcomes.items():
                x, r, s, j, h = (str(n) in data[m, key].split() for m in MODES)
                tests = dict(value=x, joint_not_value=j and not x, reading_not_joint=r and not j,
                             sign_not_joint=s and not j, intersection_not_joint=r and s and not j,
                             hidden_not_joint=h and not j, absent=not h)
                for label, active in tests.items():
                    events.setdefault(label, None)
                    if active and events[label] is None:
                        events[label] = number
            tables['differences'].append(dict(choice=key, geometry=n, **events))

    fields = ('problem', 'case', 'width_mm', 'measurement', 'horizontal')
    scopes = defaultdict(dict)
    for r in tables['groups']:
        scopes[tuple(r[k] for k in fields)][r['geometries']] = r['status']
    require(len(scopes) == 88, 'scope coverage')
    for group, status in scopes.items():
        first = {}
        for number, data in outcomes.items():
            def least(mode):
                for key, counts in COUNTS.items():
                    result = status[data[mode, key]]
                    if result == 'no link':
                        return result
                    if result == 'separated':
                        return len(counts)
                return 'fail'
            first.setdefault(tuple(least(m) for m in MODES), number)
        for costs, number in first.items():
            tables['transitions'].append(dict(zip(fields, group, strict=True),
                **dict(zip(MODES, costs, strict=True)), first_profile=number))


def build(inputs, earlier):
    tables = defaultdict(list)
    orders, pairs, summary, baseline = inputs
    inventory(tables, orders, pairs)
    circulation(tables, orders)
    require(tables['geometry'] == earlier['geometry'] and
            tables['circulation'] == earlier['circulation'], 'geometry and signed assignments')
    controls(tables, pairs, earlier)
    onsets(tables, pairs, earlier)
    worked(tables, pairs, earlier)
    masks = compare(tables, pairs)
    group_counts(tables, orders, summary, masks, baseline)
    require(tables['groups'] == earlier['groups'], 'matching and cover certificates')
    tables['examples'] = [r for r in tables['results'] if r['report'] != 'profile']
    tables['results'] = [r for r in tables['results'] if r['report'] == 'profile']
    comparisons(tables, pairs)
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
