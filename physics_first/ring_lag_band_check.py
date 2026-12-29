"""R429. Reconstruct R428 and archive the three-category comparisons."""
import argparse
from collections import defaultdict
import csv
from fractions import Fraction as F
from pathlib import Path

from .ring_arrows_query import DOCS
from .ring_exact_lag_regions import minimum
from .ring_gaps_check import circulation
from .ring_intervals_check import observe
from .ring_lag_arc import _construct, wrap
from .ring_lag_band import COUNTS, D, H, MODES, category, plans, possible, rectangles
from .ring_lag_band_inputs import recover
from .ring_lag_band_regions import limits
from .ring_lag_check import group_counts
from .ring_lag_plan_check import reports as prior_reports
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs_check import inventory
from .ring_thresholds import write_csv


def reports():
    """Inputs contain representative lengths only. Compute the answers from marks."""
    with (DOCS/'r429/cases.tsv').open(newline='') as stream:
        records = csv.reader(stream, delimiter='\t')
        require(next(records) == ['a', 'b', 'nu', 'tau', 'eta'], 'calibration columns')
        points = [tuple(map(F, row)) for row in records]
    require(len(points) == len(set(points)) == 61 and all(len(p) == 5 for p in points),
            'representative reports')
    return points


def examples():
    """Both Narrow examples and the two reflected exceptions without counts."""
    tiny = F(1, 10**18)
    for label, a, b, v in (('outer', '-.35', '-.25', '.25'), ('cross', '-.001', '.001', '.2')):
        for case, tau, eta in (
            ('sign', 0, '.025'), ('sign-above', 0, '.0255'), ('sign-full', 0, H),
            ('exact', v, 0), ('tiny', tiny, tiny), ('tiny-band', tiny, '.025'),
            ('tiny-error', '.001', tiny), ('both-edges', '.0005', '.0005'),
            ('same-sign', '.1', '.0255'), ('split', '.15', '.0255'),
            ('whole', v, H), ('looser', H, H),
        ):
            yield label+'-'+case, tuple(map(F, (a, b, v, tau, eta)))
    for label, s in (('facing', F('.35')), ('far', F('-.35'))):
        for i, width in enumerate((F('.15')-tiny, F('.15'), F('.15')+tiny)):
            for j, radius in enumerate((F('.075')-tiny, F('.075'), F('.075')+tiny)):
                yield f'{label}-{i}-{j}', (s, s, F('.2'), width, radius)
    for label, a, b, v, tau, eta in (
        ('wrap', '-.35', '-.25', '.25', '.25', '.15'),
        ('half-negative', '-.001', '.001', H, H-tiny, 0),
        ('half-unresolved', '-.001', '.001', H, H, 0),
        ('fixed-limit', '-.3', '-.3', '.3', 0, '.05'),
        ('fixed-touch', '-.3', '-.3', '.301', 0, tiny),
        ('outer-reflection', '.25', '.35', '.25', tiny, tiny),
        ('no-offset', -H, H, 0, H, H),
        ('whole-range', -H, H, H, H, H),
    ):
        yield label, tuple(map(F, (a, b, v, tau, eta)))


def controls(tables, pairs, earlier):
    """Check both limits for each R428 result, including its earlier modes."""
    for name in ('results', 'examples'):
        for i, r in enumerate(earlier[name], 1):
            a, b, v, eta = (r[k] for k in ('a', 'b', 'nu', 'eta'))
            key, mode = r['choice'], r['mode']
            prior, signed, reading = [], [], []
            for n, pair in sorted(pairs.items()):
                rule = limits(n, a, b, v, 0, key)
                if rule.decisions(eta)[MODES.index(mode)]:
                    prior.append(n)
                for tau, target, ref in ((0, signed, rule.joint), (v, reading, rule.reading)):
                    path = plans(pair, a, b, v, tau)[key]
                    require((path.onset if path else None) == ref, 'band limit')
                    if path and path.onset.admits(eta):
                        target.append(n)
            require(r['geometries'] == vector(prior), 'R428 control')
            require(set(signed) <= set(reading), 'exact sign and unrestricted direction')
            tables['controls'].append(dict(source=name, row=i, a=a, b=b, nu=v, eta=eta,
                choice=key, mode=mode, earlier=vector(prior), zero_band=vector(signed),
                full_band=vector(reading)))
    require(len(tables['controls']) == 2160, 'earlier report inventory')


def approach(pair, a, b, v, key, gap):
    """Maximize the verified open range for the pair −ε and gap+ε.

    Both limits must belong to the closure of one joined rectangle.
    Never use its open ends as actual offsets.
    """
    margins = []
    for left, right, choices in rectangles(pair, a, b):
        if key not in choices:
            continue
        for low, high, side in ((left, right, 'a'), (right, left, 'b')):
            if low[1] == 0 and high[0] == gap:
                margins.append((min(-low[0], high[1]-gap, v-gap), side))
    width, side = max(margins)
    require(width > 0, 'missing open approach')
    return width, side


def onsets(tables, pairs, earlier):
    """Summarize all τ,η for each earlier triple. The τ = 0 columns retain R428."""
    source = iter(earlier['onsets'])
    for i, (a, b, v) in enumerate(prior_reports('bounds.tsv', 'a b nu', 3221), 1):
        for key in COUNTS:
            row = dict(bound=i, a=a, b=b, nu=v, choice=key)
            old = next(source)
            require(all(old[k] == t for k, t in row.items()), 'bound identity')
            for n, pair in sorted(pairs.items()):
                first = limits(n, a, b, v, 0, key)
                signed = str(first.joint) if first.joint else 'never'
                require(old[f'g{n}'] == signed, 'zero-band control')
                row[f'sign{n}'] = signed
                route = plans(pair, a, b, v, v)[key]
                initial = route.onset if route else None
                require(initial == first.reading, 'full-band control')
                row[f'g{n}'] = str(initial) if initial else 'never'
                if initial is None or initial.attained:
                    continue
                gap = 2*initial.radius
                width, side = approach(pair, a, b, v, key, gap)
                tables['approaches'].append(dict(bound=i, geometry=n, choice=key,
                    a=a, b=b, nu=v, gap=gap, radius=gap/2, epsilon_limit=width,
                    negative_side=side, sign_onset=signed))
            tables['onsets'].append(row)
    require(next(source, None) is None, 'unused earlier reports')


def worked(tables, pairs):
    """Keep actual offsets distinct from the decision about all possible offsets."""
    for label, n, key, a, b, v, x, y, ell, eta, bands in (
        ('outer', 1425, 'all', '-.35', '-.25', '.25', '.0005', '-.0005', 0, '.0005',
         (0, '.00049', '.0005', '.001', '.25')),
        ('cross', 1425, 'all', '-.001', '.001', '.20', '.0005', '-.0005', 0, '.0005',
         (0, '.00049', '.0005', '.001', '.2')),
        ('two-exact', 1425, 'two', '-.35', '-.25', '.25', '-.10', '-.10', '-.10', 0,
         (0, '.10', '.25')),
        ('lower-exact', 1425, 'lower', '-.001', '.001', '.2', '.0005', '.0005', '.0005', 0,
         (0, '.0005', '.2')),
        ('negative', 1425, 'all', '-.35', '-.25', '.25', '-.1495', '-.2005', '-.175', '.0255',
         (0, '.1494', '.1495', '.15', '.2005')),
        ('positive', 1425, 'all', '-.35', '-.25', '.25', '.2005', '.1495', '.175', '.0255',
         (0, '.1495', '.2005')),
        ('outside', 1425, 'all', '-.35', '-.25', '.25', '-.1495', '-.2005', '.399', '.26',
         ('.01', '.20')),
        ('wrap', 1425, 'all', '-.35', '-.25', '.25', '.25', '-.25', '-.4', '.15',
         ('.2499', '.25', '.4')),
        ('half', 1425, 'all', '-.001', '.001', '.4', '-.4', '-.4', '-.4', 0,
         (0, '.399', '.4')),
        ('facing', 22, 'none', '.35', '.35', '.2', '-.0005', '.1505', '.075', '.0755',
         (0, '.15', '.1501', '.1505', '.2')),
        ('far', 1893, 'none', '-.35', '-.35', '.2', '-.0005', '.1505', '.075', '.0755',
         (0, '.15', '.1501', '.1505', '.2')),
    ):
        a, b, v, x, y, ell, eta = map(F, (a, b, v, x, y, ell, eta))
        item = _construct(pairs[n], a, b, x, y, key)
        fields = observe(pairs[n], (D, a, b, v), key, item)
        errors = [abs(wrap(lag-ell)) for lag in (x, y)]
        require(-H <= ell < H and max(errors) <= eta, 'worked reading')
        for tau in map(F, bands):
            u, z = category(x, tau), category(y, tau)
            found = possible(pairs[n], a, b, v, tau, eta, key)
            require(u != z or found, 'missing worked match')
            tables['worked'].append(dict(report=label, geometry=n, choice=key, delta=D,
                a=a, b=b, lag=v, tau=tau, eta=eta, ell=ell, category_a=u, category_b=z,
                error_a=errors[0], error_b=errors[1], same_category=int(u == z),
                any_match=int(bool(found)), **fields))


def compare(tables, pairs):
    """Archive a full mark construction for every reported match before deduplication."""
    pools = {'hidden_x': set(pairs),
             'known_x': {r['geometry'] for r in tables['geometry'] if r['known_x']},
             'combined': {r['geometry'] for r in tables['geometry'] if r['signed_orders']}}
    samples = [('profile', i, p) for i, p in enumerate(reports(), 1)]
    samples.extend((label, None, p) for label, p in examples())
    masks, seen, shared = set(), set(), {}
    for label, number, point in samples:
        a, b, v, tau, eta = point
        meta = dict(report=label, profile=number, a=a, b=b, nu=v, tau=tau, eta=eta)
        outcomes = {mode: {} for mode in MODES}
        intersection = {}
        for key in COUNTS:
            for i, mode in enumerate(MODES):
                active, links = [], []
                for n, pair in sorted(pairs.items()):
                    item = possible(pair, *point, key, mode)
                    require(bool(item) == limits(n, a, b, v, tau, key).decisions(eta)[i],
                            'record and rule')
                    if not item:
                        continue
                    active.append(n)
                    marks, ell = item
                    values = observe(pair, (D, a, b, v), key, marks)
                    ref = n, a, b, v, item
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
                name = 'results' if number else 'examples'
                tables[name].append(dict(**meta, choice=key, mode=mode,
                    geometries=vector(active), witnesses=vector(links)))
            x, r, s, j, c, t, h = (set(o[key]) for o in outcomes.values())
            require(x <= j <= t <= r & c and j <= s <= c <= h and r <= h, 'inclusions')
            require(eta != 0 or t == x, 'exact limit')
            require(eta != H or t == c, 'full error limit')
            require(t == j if tau == 0 else t == r & c, 'category intersection')
            require(tau < v or t == r, 'fully unresolved')
            intersection[key] = tuple(sorted(r & c))
        signature = tuple(t for choices in outcomes.values() for t in choices.values())
        require((signature not in seen) == bool(number), 'new decision vector')
        seen.add(signature)
        for scope, pool in pools.items():
            row = dict(**meta, comparison=scope)
            for mode, options in {**outcomes, 'intersection': intersection}.items():
                cost = minimum(pool, options)
                row[mode] = cost if cost is not None else 'fail'
            tables['minimum'].append(row)
    require((len(seen), len(masks)) == (61, 11), 'profiles and selections')
    return masks


def comparisons(tables, pairs):
    """Retain the first profile for every distinction and selection minimum."""
    outcomes = defaultdict(dict)
    for r in tables['results']:
        outcomes[r['profile']][r['mode'], r['choice']] = r['geometries']
    for key in COUNTS:
        for n in sorted(pairs):
            events = {}
            for i, data in outcomes.items():
                x, r, s, j, c, t, h = (str(n) in data[m, key].split() for m in MODES)
                tests = dict(value=x, band_not_value=t and not x, band_not_joint=t and not j,
                             reading_not_band=r and not t, category_not_band=c and not t,
                             intersection_not_band=r and c and not t, hidden_not_band=h and not t,
                             absent=not h)
                for label, active in tests.items():
                    events.setdefault(label, None)
                    if active and events[label] is None:
                        events[label] = i
            tables['differences'].append(dict(choice=key, geometry=n, **events))

    fields = ('problem', 'case', 'width_mm', 'measurement', 'horizontal')
    scopes = defaultdict(dict)
    for r in tables['groups']:
        scopes[tuple(r[k] for k in fields)][r['geometries']] = r['status']
    require(len(scopes) == 88, 'scope coverage')
    for group, status in scopes.items():
        first = {}
        for i, data in outcomes.items():
            def least(mode):
                for key, counts in COUNTS.items():
                    result = status[data[mode, key]]
                    if result == 'no link':
                        return result
                    if result == 'separated':
                        return len(counts)
                return 'fail'
            first.setdefault(tuple(least(m) for m in MODES), i)
        for costs, i in first.items():
            tables['transitions'].append(dict(zip(fields, group, strict=True),
                **dict(zip(MODES, costs, strict=True)), first_profile=i))


def build(inputs, earlier):
    tables = defaultdict(list)
    orders, pairs, summary, baseline = inputs
    inventory(tables, orders, pairs)
    circulation(tables, orders)
    require(tables['geometry'] == earlier['geometry'] and
            tables['circulation'] == earlier['circulation'], 'geometry and signed assignments')
    controls(tables, pairs, earlier)
    onsets(tables, pairs, earlier)
    worked(tables, pairs)
    masks = compare(tables, pairs)
    group_counts(tables, orders, summary, masks, baseline)
    require(tables['groups'] == earlier['groups'], 'matchings and covers')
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
