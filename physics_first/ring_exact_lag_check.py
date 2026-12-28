"""R425. Reconstruct records and compare the exact reading, its union and the sign."""
import argparse
from collections import defaultdict
import csv
from fractions import Fraction as F
from pathlib import Path

from .ring_arrows_query import DOCS
from .ring_exact_lag import COUNTS
from .ring_exact_lag_inputs import recover
from .ring_exact_lag_regions import MODES, bands, limits, match, minimum, plan, sign_limit
from .ring_gaps_check import circulation
from .ring_intervals_check import observe
from .ring_lag_check import group_counts
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs import sign
from .ring_signs_check import inventory
from .ring_thresholds import write_csv

DIRECTIONS = ('negative', 'positive')


def controls(tables, pairs, earlier):
    """Recover the R424 results and retain a comparison with the common-value subset."""
    for name in ('results', 'examples'):
        for j, r in enumerate(earlier[name], 1):
            d, a, b, bound = (r[k] for k in ('delta', 'a', 'b', 'lag'))
            key, answer = r['choice'], r['lag_sign']
            directions = DIRECTIONS if answer in ('hidden', 'reported') else (answer,)
            fixed, previous = [], []
            for n in sorted(pairs):
                old = sign_limit(n, d, a, b, key, answer)
                if bound > old:
                    previous.append(n)
                cuts = [limits(n, pairs[n], d, a, b, key, sy) for sy in directions]
                if answer == 'reported':
                    require(min(t.sign for t in cuts) == old, 'union of sign thresholds')
                if any(bound > t.common for t in cuts):
                    fixed.append(n)
            require(vector(previous) == r['geometries'] and set(fixed) <= set(previous),
                    'R424 results and inclusion')
            tables['controls'].append(dict(table=name, row=j, delta=d, a=a, b=b, nu=bound,
                choice=key, lag_sign=answer, previous=vector(previous), common=vector(fixed)))
    require(len(tables['controls']) == 7400, 'R424 reports')


def profiles():
    """The independent sweep supplies only (δ,a,b,λ,ν), with no desired results."""
    with (DOCS/'r425/cases.tsv').open(newline='') as stream:
        fields = csv.reader(stream, delimiter='\t')
        require(next(fields) == ['delta', 'a', 'b', 'lambda', 'nu'], 'profile fields')
        for i, row in enumerate(fields, 1):
            yield 'profile', i, tuple(map(F, row))


def examples():
    """Give the contact as well as a point on each side of important cutoffs."""
    d, w, e = F(4, 5), F(1, 5), F(1, 1000)
    for label, value in (
        ('half', -d/2), ('near-left', -d/2+e/2), ('below-minus-w', -w-e/2),
        ('minus-w', -w), ('near-minus-w', -w+e/2), ('hidden-cut', -w+e),
        ('middle', -w/2), ('small-cut', -e), ('small-negative', -e/2),
        ('zero', F(0)), ('small-positive', e), ('plus-w', w), ('above-w', w+e/2),
        ('lower-contact', w+e), ('past-lower', w+2*e), ('hole', 3*w/2),
        ('before-upper', d/2-2*e), ('upper-contact', d/2-e), ('near-right', d/2-e/2),
    ):
        yield label, (d, -e, e, value, abs(value))
    yield 'small-positive-wide', (d, -e, e, e, d/2)
    yield 'small-negative-wide', (d, -e, e, -e/2, d/2)
    yield 'zero-wide', (d, -d/2, d/2, F(0), d/2)
    yield 'touch', (d, -w/2, w/2, 3*w/2, 3*w/2)
    yield 'zero-shift', (d, F(0), F(0), -d/2, d/2)
    yield 'tiny', (d, -e**6, e**6, w+e**6/2, d/2)
    yield 'thin', (d, -e**6, e**6, -e**6/2, e**6)
    for side, s in (('left', -3*w/2), ('right', 3*w/2)):
        for key, lag in (('inside', -e/2), ('outside', -w/2), ('positive', e/2)):
            yield f'{side}-{key}', (d, s, s, lag, d/2)
        yield f'{side}-narrow', (d, s, s, -e/2, e)
        shift = -1 if s < 0 else 1
        for spacing in (d, d+e*10):
            u = shift*spacing/2
            yield f'{side}-half-{int(100*spacing)}', (spacing, u, u, w, spacing/2)
    yield 'negative-strict', (F(7, 10), -e, e, -F(31, 100), F(31, 100))
    yield 'asymmetric', (F(7, 10), -w/4, w, -F(31, 100), F(31, 100))
    yield 'low-spacing', (F(2, 3), -e, e, -e, F(1, 3))
    yield 'unit-spacing', (F(1), -e, e, -e, F(1, 2))
    yield 'whole', (F(9, 10), -F(9, 20), F(9, 20), -e, F(9, 20))


def ranges(tables, pairs, d, a, b):
    """Each geometry contributes at most once, even when several bands work."""
    for n, pair in sorted(pairs.items()):
        for key in COUNTS:
            spans = bands(pair, d, a, b, key)
            row = dict(delta=d, a=a, b=b, geometry=n, choice=key, bands=vector(spans))
            for sy in DIRECTIONS:
                old, common = limits(n, pair, d, a, b, key, sy)
                row[sy+'_sign'] = old
                row[sy+'_union'] = common
            tables['ranges'].append(row)


def proposals():
    """Cover every possible prospective result, then check the sharp interval endpoints."""
    with (DOCS/'r425/plans.tsv').open(newline='') as stream:
        fields = csv.reader(stream, delimiter='\t')
        require(next(fields) == ['delta', 'a', 'b', 'nu'], 'plan fields')
        for i, row in enumerate(fields, 1):
            yield 'profile', i, tuple(map(F, row))
    d, w, e = F(4, 5), F(1, 5), F(1, 1000)
    for name, a, b, v in (
        ('crossing', -e, e, e), ('crossing-wide', -e, e, w+e),
        ('exact-left', -F('.3'), -F('.3'), d/2),
        ('exact-right', F('.3'), F('.3'), d/2),
        ('whole-interval', -F('.35'), -F('.25'), F('.25')),
        ('reflected', F('.25'), F('.35'), F('.25')),
        ('wider-left', -F('.35')-e, -F('.25'), F('.25')),
        ('wider-right', -F('.35'), -F('.25')+e, F('.25')),
        ('larger-bound', -F('.35'), -F('.25'), F('.25')+e),
    ):
        yield name, None, (d, a, b, v)
    yield 'last-spacing', None, (F(5, 6), F(-1, 3), F(-1, 3), F(5, 12))


def planning(tables, pairs, eligible, masks):
    unique = set()
    for name, case, (d, a, b, v) in proposals():
        choices = plan(pairs, d, a, b, v)
        if case:
            unique.add(tuple(t for options in choices.values() for t in options.values()))
        for mode, options in choices.items():
            require(set(options.values()) <= masks, 'prospective certificate')
            row = dict(report=name, profile=case, delta=d, a=a, b=b, nu=v, saved=mode)
            row.update({key: vector(active) for key, active in options.items()})
            for group, numbers in eligible.items():
                count = minimum(numbers, options)
                row[group] = count if count is not None else 'fail'
            tables['planning'].append(row)
    require(len(unique) == 23, 'prospective outcomes')


def compare(tables, pairs):
    eligible = {
        'hidden_x': set(pairs),
        'known_x': {r['geometry'] for r in tables['geometry'] if r['known_x']},
        'combined': {r['geometry'] for r in tables['geometry'] if r['signed_orders']},
    }
    seen, reports, masks, shared = set(), set(), set(), {}
    extra = [(name, None, point) for name, point in examples()]
    for name, case, point in [*profiles(), *extra]:
        d, a, b, lag, bound = point
        direction = sign(lag)
        if (d, a, b) not in reports:
            reports.add((d, a, b))
            ranges(tables, pairs, d, a, b)
        meta = dict(report=name, profile=case, delta=d, a=a, b=b, exact_lag=lag,
                    nu=bound, lag_sign=direction)
        outcomes = {k: {} for k in MODES}
        previous = dict.fromkeys(MODES, set(pairs))
        for key in COUNTS:
            selected = {n: match(n, pair, *point, key) for n, pair in sorted(pairs.items())}
            for mode in MODES:
                links = []
                mask = tuple(n for n in selected if selected[n][mode])
                for n in mask:
                    item = selected[n][mode]
                    x, y = item.a.lag, item.b.lag
                    require(sign(x) == sign(y) == direction and abs(x) <= bound and abs(y) <= bound,
                            'lag report')
                    require(mode == 'sign' or x == y, 'common lag')
                    require(mode != 'exact' or x == lag, 'measured value')
                    v = max(abs(x), abs(y))
                    values = observe(pairs[n], (d, a, b, v), key, item)
                    ref = d, a, b, n, item
                    if ref not in shared:
                        shared[ref] = len(shared)+1
                        tables['witnesses'].append(dict(id=shared[ref], geometry=n, delta=d,
                                                         a=a, b=b, lag=v, **values))
                    links.append(shared[ref])
                masks.add(mask)
                require(set(mask) <= previous[mode], 'extra counts added matches')
                previous[mode] = set(mask)
                outcomes[mode][key] = mask
                tables['results'].append(dict(**meta, choice=key, mode=mode,
                    geometries=vector(mask), witnesses=vector(links)))
            require(previous['exact'] <= previous['union'] <= previous['sign'], 'nested records')
        if case:
            code = (direction, *(outcomes[k][t] for k in MODES for t in COUNTS))
            require(code not in seen, 'duplicate outcome')
            seen.add(code)
        for label, numbers in eligible.items():
            row = dict(**meta, comparison=label)
            for mode, choices in outcomes.items():
                count = minimum(numbers, choices)
                row[mode] = count if count is not None else 'fail'
            tables['minimum'].append(row)
    require((len(seen), len(masks)) == (1016, 43), 'complete distinct outcomes and geometry sets')
    planning(tables, pairs, eligible, masks)
    return masks


def differences(tables, pairs):
    """First profile demonstrating each possible strict inclusion or agreement."""
    examples = {}
    for row in tables['results']:
        sy, key, m = row['lag_sign'], row['choice'], row['mode']
        mask = set(map(int, row['geometries'].split()))
        if m == 'exact':
            exact = mask
        elif m == 'union':
            union = mask
        else:
            for n in sorted(pairs):
                label = ('exact' if n in exact else 'union_only' if n in union
                         else 'sign_only' if n in mask else 'absent')
                examples.setdefault((sy, key, n, label), row['profile'])
    for sy in DIRECTIONS:
        for key in COUNTS:
            for n in sorted(pairs):
                row = dict(lag_sign=sy, choice=key, geometry=n)
                for label in ('exact', 'union_only', 'sign_only', 'absent'):
                    row[label] = examples.get((sy, key, n, label))
                tables['differences'].append(row)


def build(inputs, earlier):
    tables = defaultdict(list)
    orders, pairs, summary, baseline = inputs
    inventory(tables, orders, pairs)
    circulation(tables, orders)
    require(tables['geometry'] == earlier['geometry'] and
            tables['circulation'] == earlier['circulation'], 'movement and signed identities')
    controls(tables, pairs, earlier)
    masks = compare(tables, pairs)
    group_counts(tables, orders, summary, masks, baseline)
    tables['examples'] = [r for r in tables['results'] if r['report'] != 'profile']
    tables['results'] = [r for r in tables['results'] if r['report'] == 'profile']
    differences(tables, pairs)
    return tables


def run(folder: Path):
    tables = build(*recover())
    folder.mkdir()
    for name, items in tables.items():
        write_csv(folder/(name+'.csv'), items)
        print(name, len(items))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
