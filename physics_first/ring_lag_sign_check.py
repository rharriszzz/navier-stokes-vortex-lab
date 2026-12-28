"""R424. Verify the earlier controls and record the least sufficient reference counts."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_flight_check import rows
from .ring_gaps_check import circulation
from .ring_intervals_check import examples as previous_examples, observe
from .ring_intervals_regions import describe
from .ring_lag_check import group_counts
from .ring_lag_sign import ANSWERS, COUNTS, possible
from .ring_lag_sign_inputs import recover
from .ring_lag_sign_regions import RULES, TESTS, minimum, profile, representatives, selected
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs import SIGNS, agrees, sign
from .ring_signs_check import inventory
from .ring_thresholds import write_csv


def active(pairs, point, key, answer):
    """Check the construction against the short rules before using either result."""
    matches = {n: item for n, pair in sorted(pairs.items())
               if (item := possible(pair, *point, key, lag_sign=answer))}
    require(tuple(matches) == selected(sorted(pairs), profile(*point), key, answer),
            'sign and endpoint rule')
    return matches


def controls(tables, pairs, earlier):
    """Compare hidden λ to R423, then recover each applicable R421 sign experiment."""
    for name in ('results', 'examples'):
        for j, r in enumerate(earlier[name], 1):
            point = d, a, b, v = tuple(r[k] for k in ('delta', 'a', 'b', 'lag'))
            key = r['choice']
            found = active(pairs, point, key, 'hidden')
            require(vector(found) == r['geometries'], 'R423 hidden alignment')
            # The hidden case has the same deterministic choice of witnesses.
            for n, index in zip(found, r['witnesses'].split(), strict=True):
                old = earlier['witnesses'][int(index)-1]
                values = observe(pairs[n], point, key, found[n])
                require(old['geometry'] == n and all(old[k] == t for k, t in values.items()),
                        'R423 hidden construction')
            tables['controls'].append(dict(source=423, table=name, row=j, delta=d, a=a, b=b,
                lag=v, choice=key, shift_sign='hidden', lag_sign='hidden', geometries=vector(found)))

    for j, r in enumerate(rows(421, 'results'), 1):
        if r['kept'] != 'both':
            continue
        d, radius, v = (F(r[k]) for k in ('delta', 'radius', 'lag'))
        key = 'all' if r['gaps'] == '1' else 'none'
        sx, sy = r['shift_sign'], r['lag_sign']
        intervals = {'hidden': (-radius, radius), 'negative': (-radius, F(0)),
                     'zero': (F(0), F(0)), 'positive': (F(0), radius)}
        found = set()
        for direction in ANSWERS if sx == 'reported' else (sx,):
            a, b = intervals[direction]
            for n, item in active(pairs, (d, a, b, v), key, sy).items():
                s, t = item.a.shift, item.b.shift
                if direction != 'hidden':
                    # Both shifts inside an interval confined to the strict sign,
                    # or both exactly zero for the zero answer.
                    require(sign(s) == sign(t) == direction, 'center sign')
                    require(possible(pairs[n], d, min(s, t), max(s, t), v, key, lag_sign=sy),
                            'closed subinterval')
                found.add(n)
        require(vector(sorted(found)) == r['geometries'], 'R421 offset directions')
        tables['controls'].append(dict(source=421, table='results', row=j, delta=d,
            a=-radius, b=radius, lag=v, choice=key, shift_sign=sx, lag_sign=sy,
            geometries=vector(sorted(found))))

    require(len(tables['controls']) == 1920, 'control inventory')
    prior = {r['geometries'] for r in earlier['groups']}
    require([r for r in tables['groups'] if r['geometries'] in prior] == earlier['groups'],
            'R423 group certificates')
    for now, old in zip(tables['groups'], rows(421, 'groups'), strict=True):
        require({k: '' if v is None else str(v) for k, v in now.items()} == old, 'R421 groups')


def examples():
    """Repeat all earlier reports and add sign contacts and narrow decision changes."""
    yield from previous_examples()
    d, w, e = F(4, 5), F(1, 5), F(1, 1000)
    for name, v in (('below', w-e), ('at', w), ('above', w+e)):
        yield 'zero-'+name, (d, -e, e, v)
        yield 'cross-w-'+name, (d, w-e, w+e, v)
        yield 'exact-left-'+name, (d, -F(3, 10), -F(3, 10), v)
        yield 'exact-right-'+name, (d, F(3, 10), F(3, 10), v)
    yield 'narrowest', (d, -e**6, e**6, e**6)
    yield 'both-centers', (d, -w, w, w)
    yield 'short-positive', (F(7, 10), F(1, 5), F(1, 4), e)
    yield 'full-high', (F(9, 10), -F(9, 20), F(9, 20), F(9, 20))
    yield 'half-lag', (d, -e, e, d/2)
    for j, side in ((-1, "below"), (0, "at"), (1, "above")):
        yield f'negative-cut-{side}', (d, -w/4, w/4, 3*w/4+j*e)
        yield f'positive-cut-{side}', (F(9, 10), F(3, 10), F(7, 20), F(3, 10)+j*e)


def minima(tables, meta, eligible, masks):
    """Compare one fixed choice for all answers with sign-specific choices."""
    for name, numbers in eligible.items():
        record = dict(**meta, comparison=name)
        yes = profile(*(meta[k] for k in ('delta', 'a', 'b', 'lag')))
        for sy in SIGNS:
            needed = minimum(numbers, yes, sy)
            actual = next((len(which) for key, which in COUNTS.items()
                           if not numbers.intersection(masks[sy, key])), None)
            require(needed == actual, 'minimum saved counts')
            record[sy] = 'fail' if needed is None else needed
            if not meta['lag'] and sy in ('negative', 'positive'):
                record[sy] = 'impossible'
        tables['minimum'].append(record)


def compare(tables, pairs):
    for (g, key, sy), rule in sorted(RULES.items()):
        tables['rules'].append(dict(geometry=g, choice=key, lag_sign=sy,
                                    condition=describe(rule) or 'never'))
    eligible = {
        'hidden_x': set(pairs),
        'known_x': {r['geometry'] for r in tables['geometry'] if r['known_x']},
        'combined': {r['geometry'] for r in tables['geometry'] if r['signed_orders']},
    }
    samples = representatives()
    ids = {yes: i for i, yes in enumerate(samples, 1)}
    masks, joint, witnesses = set(), set(), {}
    for yes, (d, a, b, v) in samples.items():
        tables['profiles'].append(dict(profile=ids[yes], delta=d, a=a, b=b, lag=v,
                                        **{k: int(k in yes) for k in TESTS}))

    for name, point in [('profile', p) for p in samples.values()] + list(examples()):
        d, a, b, v = point
        meta = dict(report=name, profile=ids[profile(*point)], delta=d, a=a, b=b, width=b-a, lag=v)
        outcomes = {}
        for sy in SIGNS:
            previous = set(pairs)
            for key in COUNTS:
                found = active(pairs, point, key, sy)
                mask = tuple(found)
                require(set(mask) <= previous, 'saving more counts added a match')
                previous = set(mask)
                masks.add(mask)
                outcomes[sy, key] = mask
                links = []
                for n, item in found.items():
                    require(agrees(sy, item.a.lag, item.b.lag), 'alignment sign')
                    values = observe(pairs[n], point, key, item)
                    ref = (point, n, item)
                    if ref not in witnesses:
                        index = len(witnesses)+1
                        witnesses[ref] = index
                        tables['witnesses'].append(dict(id=index, geometry=n, delta=d, a=a,
                                                         b=b, lag=v, **values))
                    links.append(witnesses[ref])
                tables['results'].append(dict(**meta, choice=key, lag_sign=sy,
                    geometries=vector(mask), witnesses=vector(links)))
        for key in COUNTS:
            union = set().union(*(outcomes[sy, key] for sy in ANSWERS))
            require(union == set(outcomes['reported', key]) <= set(outcomes['hidden', key]),
                    'union of sign answers')
        minima(tables, meta, eligible, outcomes)
        joint.add(tuple(outcomes.values()))
    require((len(samples), len(masks), len(joint)) == (302, 16, 60), 'sign profiles')
    return masks


def build(inputs, earlier):
    tables = defaultdict(list)
    orders, pairs, summary, baseline = inputs
    inventory(tables, orders, pairs)
    circulation(tables, orders)
    require(tables['geometry'] == earlier['geometry'] and
            tables['circulation'] == earlier['circulation'], 'movement and signed identities')
    masks = compare(tables, pairs)
    group_counts(tables, orders, summary, masks, baseline)
    tables['examples'] = [r for r in tables['results'] if r['report'] != 'profile']
    tables['results'] = [r for r in tables['results'] if r['report'] == 'profile']
    controls(tables, pairs, earlier)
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
