"""R427. Reconstruct earlier records and certify the choices before observing ℓ."""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_arrows_query import DOCS
from .ring_exact_lag_regions import minimum
from .ring_gaps_check import circulation
from .ring_intervals_check import observe
from .ring_lag_arc import _construct
from .ring_lag_check import group_counts
from .ring_lag_plan import COUNTS, D, H, MODES, plans, possible, wrap
from .ring_lag_plan_inputs import recover
from .ring_lag_plan_regions import W, limits
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs_check import inventory
from .ring_thresholds import write_csv


def reports(file, fields, count):
    """Lengths only. The independent cycle proof supplies no expected answers."""
    with (DOCS/'r427'/file).open(newline='') as stream:
        records = csv.reader(stream, delimiter='\t')
        require(next(records) == fields.split(), file)
        points = [tuple(map(F, row)) for row in records]
    require(len(points) == len(set(points)) == count, file)
    return points


def examples():
    """Probe equality and arbitrarily small changes in the three calibration inputs."""
    e, tiny = F(1, 1000), F(1, 10**18)
    for name, a, b, v, r in (
        ('outer-exact', '-.35', '-.25', '.25', 0),
        ('outer-positive', '-.35', '-.25', '.25', e),
        ('outer-tiny', '-.35', '-.25', '.25', tiny),
        ('outer-seam', '-.35', '-.25', '.25', '.15'),
        ('outer-sign', '-.35', '-.25', W, e),
        ('outer-full', '-.35', '-.25', '.25', H),
        ('left-limit', '-.351', '-.25', '.25', 0),
        ('right-limit', '-.35', '-.249', '.25', 0),
        ('bound-limit', '-.35', '-.25', '.251', 0),
        ('outer-reflection', '.25', '.35', '.25', tiny),
        ('exact-minus', '-.3', '-.3', H, 0),
        ('exact-minus-tiny', '-.3', '-.3', H, tiny),
        ('exact-plus', '.3', '.3', H, 0),
        ('exact-plus-tiny', '.3', '.3', H, tiny),
        ('central-zero', -e, e, 0, H),
        ('central-exact', -e, e, W, 0),
        ('central-positive', -e, e, W, e),
        ('central-tiny', -tiny, tiny, tiny, tiny),
        ('central-half', -e, e, H, 0),
        ('central-wide', -W, W, W, H),
        ('central-looser', -e, e, W+tiny, 0),
        ('right', 0, W, H, H),
        ('left', -W, 0, H, H),
        ('outer-right', W, H, H, H),
        ('outer-left', -H, -W, H, H),
        ('exact-zero', 0, 0, H, H),
        ('left-half', -H, -H, H, H),
        ('right-half', H, H, H, H),
        ('whole-exact', -H, H, W, 0),
        ('whole-sign', -H, H, W, e),
        ('whole-hidden', -H, H, H, H),
        ('near-half', H-tiny, H, W, W/2-tiny),
        ('one-sided-tie', W, '.25', W, 0),
    ):
        yield name, tuple(map(F, (a, b, v, r)))
    for name, s in (('facing', F('.35')), ('far', F('-.35'))):
        t = (abs(s)-W)/2
        for label, v, r in (('exact', W, 0), ('below', W, t-tiny), ('contact', W, t),
                            ('above', W, t+tiny), ('positive', W, '.076'), ('full', W, H),
                            ('bound', 2*t, H), ('near-bound', 2*t+tiny, t+tiny),
                            ('seam', W+tiny, 0)):
            yield name+'-'+label, (s, s, v, F(r))


def controls(tables, pairs, earlier):
    """Check the earlier prospective results and each R426 fixed-reading result."""
    def mask(a, b, v, eta, key, mode):
        pos = MODES.index(mode)
        return tuple(n for n, pair in sorted(pairs.items())
                     if plans(pair, a, b, v)[key].decisions(eta)[pos])

    for i, r in enumerate(earlier['controls'], 1):
        mode, key = r['test'], r['choice']
        if mode != 'hidden' and r['lag_sign'] != 'reported':
            continue
        a, b, nu = r['a'], r['b'], r['nu']
        value = mask(a, b, nu, H, key, mode)
        require(vector(value) == r['geometries'], 'earlier prospective decision')
        tables['controls'].append(dict(source=r['source'], row=i, a=a, b=b, nu=nu, eta=H,
            choice=key, mode=mode, relation='equal', geometries=vector(value)))
    require(len(tables['controls']) == 1280, 'prior planning reports')

    for name in ('results', 'examples'):
        for i, r in enumerate(earlier[name], 1):
            a, b, x, eta = (r[k] for k in ('a', 'b', 'ell', 'eta'))
            key = r['choice']
            # Every earlier feasible offset lies within this independent bound.
            v = min(H, abs(x)+(0 if r['mode'] == 'exact' else eta))
            mode = 'reading' if r['mode'] == 'arc' else 'value'
            value = mask(a, b, v, eta, key, mode)
            old = set(map(int, r['geometries'].split()))
            require(old <= set(value), 'lost fixed reading')
            if not x or eta == H and r['mode'] != 'exact':
                require(old == set(value), 'central arc or full circle')
            tables['controls'].append(dict(source='426-'+name, row=i, a=a, b=b, nu=v, eta=eta,
                choice=key, mode=mode, relation='equal' if old == set(value) else 'subset',
                geometries=vector(value)))
    require(len(tables['controls']) == 7988, 'control inventory')


def onsets(tables, pairs):
    """Summarize all seven infima and all equality decisions on one row per choice."""
    for i, (a, b, nu) in enumerate(reports('bounds.tsv', 'a b nu', 3221), 1):
        for key in COUNTS:
            row = dict(bound=i, a=a, b=b, nu=nu, choice=key)
            exact, signed, hidden = [], [], []
            for n, pair in sorted(pairs.items()):
                item = plans(pair, a, b, nu)[key]
                rule = limits(n, a, b, nu, key)
                require(item.onset == rule.onset and bool(item.signed) == rule.sign, 'first radius')
                row[f'g{n}'] = str(item.onset) if item.onset else 'never'
                value, full, sign, unseen = item.decisions(H)
                require(full == unseen, 'full uncertainty')
                for bits, active in ((exact, value), (signed, sign), (hidden, unseen)):
                    if active:
                        bits.append(n)
            row.update(value=vector(exact), sign=vector(signed), hidden=vector(hidden))
            tables['onsets'].append(row)


def worked(tables, pairs):
    """Specified true lags, including an allowed reading outside the independent bound."""
    for name, n, key, a, b, v, ell, eta, x, y in (
        ('outer', 1425, 'all', '-.35', '-.25', '.25', 0, '.001', '.0005', '-.0005'),
        ('same-sign', 1425, 'all', '-.35', '-.25', '.25', '-.165', '.065', '-.10', '-.23'),
        ('outside', 1425, 'all', '-.35', '-.25', '.25', '-.4', '.15', '.25', '-.25'),
        ('central', 1425, 'all', '-.001', '.001', '.2', 0, '.001', '.0005', '-.0005'),
        ('half', 1425, 'all', '-.001', '.001', '.4', '-.4', 0, '-.4', '-.4'),
        ('facing', 22, 'none', '.35', '.35', '.2', '.075', '.076', '-.0005', '.1505'),
        ('far', 1893, 'none', '-.35', '-.35', '.2', '.075', '.076', '-.0005', '.1505'),
    ):
        a, b, v, ell, eta, x, y = map(F, (a, b, v, ell, eta, x, y))
        item = _construct(pairs[n], a, b, x, y, key)
        require(max(abs(wrap(t-ell)) for t in (x, y)) <= eta and
                limits(n, a, b, v, key).onset.admits(eta), 'worked reading')
        values = observe(pairs[n], (D, a, b, v), key, item)
        tables['worked'].append(dict(report=name, geometry=n, choice=key, delta=D,
                                     a=a, b=b, lag=v, ell=ell, eta=eta, **values))


def compare(tables, pairs):
    pools = {'hidden_x': set(pairs),
             'known_x': {r['geometry'] for r in tables['geometry'] if r['known_x']},
             'combined': {r['geometry'] for r in tables['geometry'] if r['signed_orders']}}
    masks, seen, shared = set(), set(), {}
    cases = reports('cases.tsv', 'a b nu eta', 33)
    samples = [('profile', i, point) for i, point in enumerate(cases, 1)]
    samples.extend((name, None, point) for name, point in examples())
    for name, number, point in samples:
        a, b, v, eta = point
        meta = dict(report=name, profile=number, a=a, b=b, nu=v, eta=eta)
        outcomes = {mode: {} for mode in MODES}
        for key in COUNTS:
            for i, mode in enumerate(MODES):
                active, links = [], []
                for n, pair in sorted(pairs.items()):
                    found = possible(pair, *point, key, mode)
                    require(bool(found) == limits(n, a, b, v, key).decisions(eta)[i],
                            'compact rule and constructed record')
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
                    require(set(active) <= set(choices[next(reversed(choices))]), 'extra counts')
                choices[key] = tuple(active)
                masks.add(tuple(active))
                tables['results'].append(dict(**meta, choice=key, mode=mode,
                    geometries=vector(active), witnesses=vector(links)))
            exact, reading, sign, hidden = (set(o[key]) for o in outcomes.values())
            require(exact <= reading <= hidden and exact <= sign <= hidden, 'lost information')
            if not eta:
                require(exact == reading, 'exact instrument')
            elif reading != hidden:
                require(key == 'none' and hidden-reading <= {22, 1893} and 2205 in reading,
                        'positive radius and replacement geometry')
        code = tuple(t for values in outcomes.values() for t in values.values())
        require((code not in seen) == bool(number), 'outcome inventory')
        seen.add(code)
        for label, pool in pools.items():
            row = dict(**meta, comparison=label)
            for mode, options in outcomes.items():
                cost = minimum(pool, options)
                row[mode] = cost if cost is not None else 'fail'
            require(row['reading'] == row['hidden' if eta else 'value'], 'overall minimum')
            tables['minimum'].append(row)
    require((len(seen), len(masks)) == (33, 11), 'profiles and selections')
    return masks


def replacements(tables, orders):
    """An omitted edge can be replaced at the same accurate endpoint on its own map."""
    def site(row):
        return row['case'], row['width_mm']

    require(len({(site(r), r['alert']) for r in orders}) == len(orders), 'reused alert')
    by_map = {site(r): r for r in orders if r['geometry'] == 2205}
    require(len(by_map) == 10, 'replacement maps')
    for r in orders:
        if r['geometry'] not in (22, 1893):
            continue
        other = by_map[site(r)]
        require(r['accurate'] == other['accurate'] and r['known_x'] and other['known_x']
                and not r['circulation_link'] and not other['circulation_link'], 'replacement')
        tables['replacements'].append(dict(case=r['case'], width_mm=r['width_mm'],
            geometry=r['geometry'], number=r['number'], alert=r['alert'], accurate=r['accurate'],
            replacement=other['number'], other_alert=other['alert']))
    require(len(tables['replacements']) == 20, 'replacement inventory')


def comparisons(tables, pairs):
    """All four minima by selection. Track the first occurrence of every distinction."""
    outcomes, seen = defaultdict(dict), {}
    for r in tables['results']:
        outcomes[r['profile']][r['mode'], r['choice']] = r['geometries']
    for key in COUNTS:
        for n in sorted(pairs):
            events = {}
            for number, data in outcomes.items():
                x, r, s, h = (str(n) in data[m, key].split() for m in MODES)
                for label, active in dict(value=x, reading_not_value=r and not x, sign_not_value=s and not x,
                        reading_not_sign=r and not s, sign_not_reading=s and not r,
                        hidden_not_sign=h and not s, hidden_not_reading=h and not r,
                        absent=not h).items():
                    events.setdefault(label, None)
                    if active and events[label] is None:
                        events[label] = number
            tables['differences'].append(dict(choice=key, geometry=n, **events))

    fields = ('problem', 'case', 'width_mm', 'measurement', 'horizontal')
    for r in tables['groups']:
        scope = tuple(r[k] for k in fields)
        seen.setdefault(scope, {})[r['geometries']] = r['status']
    require(len(seen) == 88, 'scope coverage')
    for group, status in seen.items():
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
            costs = tuple(least(m) for m in MODES)
            first.setdefault(costs, number)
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
    onsets(tables, pairs)
    worked(tables, pairs)
    replacements(tables, orders)
    masks = compare(tables, pairs)
    group_counts(tables, orders, summary, masks, baseline)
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
