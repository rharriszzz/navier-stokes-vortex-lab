"""R423. Construct matching records for the same reported interval, then check the rules."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_coupling import read
from .ring_flight_check import rows
from .ring_gaps_check import circulation
from .ring_intervals import COUNTS, possible, saved
from .ring_intervals_inputs import recover
from .ring_intervals_regions import RULES, TESTS, describe, holds, profile, representatives
from .ring_lag_check import group_counts
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs import sign
from .ring_signs_check import inventory
from .ring_thresholds import write_csv

PRIOR = {('none', 'none'): 'none', ('lower', 'none'): 'lower',
         ('lower', 'upper'): 'two', ('both', 'both'): 'all'}


def observe(pair, point, choice, item):
    """Compare saved marks in both directions. Keep all hidden quantities for checking."""
    d, a, b, v = point
    x, first, second = item
    values = dict(x=x)
    records = []
    for tag, cell, layout, (i, j) in zip('ab', x, (first, second), (pair[:2], pair[2:]), strict=True):
        p, q, s, lag = layout
        require(0 <= p < d and 0 <= q < d and (q-p+d/2) % d-d/2 == lag, 'phases')
        require(a <= s <= b and abs(lag) <= v, 'reported interval and lag bound')
        r = read(i, j, d, cell, layout)
        back = read(j, i, d, cell, layout)
        require(saved(r, choice, True) == saved(back, choice), 'reversal')
        records.append((saved(r, choice), saved(back, choice)))
        for k, t in {**layout._asdict(), **r._asdict()}.items():
            values[k+'_'+tag] = vector(t) if isinstance(t, tuple) else t
    require(records[0] == records[1], 'retained observations')
    return values


def active(pairs, point, choice):
    selected = {g: item for g, pair in sorted(pairs.items())
                if (item := possible(pair, *point, choice))}
    yes = profile(*point)
    require(list(selected) == [g for g in sorted(pairs) if holds(RULES[g, choice], yes)],
            'endpoint rule')
    return selected


def controls(tables, pairs, earlier):
    """Recover symmetric reports and the union over intervals confined to each sign."""
    for i, row in enumerate(rows(420, 'results'), 1):
        if row['kept'] != 'both':
            continue
        d, r, v = (F(row[k]) for k in ('delta', 'radius', 'lag'))
        key = 'all' if int(row['gaps']) else 'none'
        found = vector(active(pairs, (d, -r, r, v), key))
        require(found == row['geometries'], 'R420 symmetric')
        tables['controls'].append(dict(source=420, row=i, delta=d, radius=r, lag=v, choice=key,
                                       shift_sign='hidden', geometries=found))

    for i, row in enumerate(earlier['results'], 1):
        key = PRIOR.get((row['facing'], row['far']))
        if key is None:
            continue
        d, r, v = (row[k] for k in ('delta', 'radius', 'lag'))
        sx = row['shift_sign']
        found = set()
        for direction, a, b in (('negative', -r, 0), ('zero', 0, 0), ('positive', 0, r)):
            if sx not in (direction, 'reported'):
                continue
            # Realize a closed interval confined to this answer. For a nonzero
            # direction, the midpoint construction must avoid the zero endpoint.
            for g, item in active(pairs, (d, F(a), F(b), v), key).items():
                s, t = item.a.shift, item.b.shift
                require(sign(s) == sign(t) == direction, 'unreported zero used for strict sign')
                require(possible(pairs[g], d, min(s, t), max(s, t), v, key), 'closed subinterval')
                found.add(g)
        require(vector(sorted(found)) == row['geometries'], 'R422 direction')
        tables['controls'].append(dict(source=422, row=i, delta=d, radius=r, lag=v, choice=key,
                                       shift_sign=sx, geometries=vector(sorted(found))))

    masks = {r['geometries'] for r in tables['controls']}
    require(len(tables['controls']) == 604 and len(masks) == 8, 'control inventory')
    require(tables['groups'] == [r for r in earlier['groups'] if r['geometries'] in masks],
            'R422 group certificates')
    previous = rows(420, 'groups')
    keys = {r['geometries'] for r in previous}
    current = [r for r in tables['groups'] if r['geometries'] in keys]
    for now, old in zip(current, previous, strict=True):
        require({k: '' if t is None else str(t) for k, t in now.items()} == old, 'R420 groups')


def examples():
    """Equal widths, sign and gap contacts, exact shifts, half steps and spacing changes."""
    d, e, w, h = F(4, 5), F(1, 1000), F(1, 5), F(2, 5)
    for name, a, b in (
        ('cross-zero', -e, e), ('touch-left', -2*e, 0), ('touch-right', 0, 2*e),
        ('negative', -3*e, -e), ('positive', e, 3*e), ('exact-zero', 0, 0),
        ('left-limit', -w, 0), ('right-limit', 0, w),
        ('cross-left', -w-e, -w+e), ('cross-right', w-e, w+e),
        ('touch-w', w, w+2*e), ('above-w', w+e, w+3*e),
        ('exact-left', -w, -w), ('exact-right', w, w),
        ('exact-above', -F(3, 10), -F(3, 10)), ('exact-below', F(3, 10), F(3, 10)),
        ('negative-half', -h, -h), ('positive-half', h, h),
        ('near-negative-half', -h, -h+e), ('near-positive-half', h-e, h)):
        yield name, (d, F(a), F(b), e)

    for lag in (F(0), e, w, w+e, h):
        yield f'symmetric-{lag}', (d, -h, h, lag)
        yield f'one-side-{lag}', (d, F(0), w+e, lag)
    for offset in (-e, F(0), e):
        yield f'spacing-{offset}', (F(3, 4)+offset, F(0), F(3, 10), F(3, 10))
        yield f'first-end-{offset}', (F(31, 40), F(13, 40)+offset, F(7, 20), e)
        yield f'lag-contact-{offset}', (F(9, 10), F(3, 10), F(2, 5), w+offset)
        yield f'sum-contact-{offset}', (F(7, 10), -F(1, 3), -F(1, 3), F(1, 15)+offset)
    for spacing in (F(1, 2), F(2, 3), F(1)):
        yield f'movements-{spacing}', (spacing, -spacing/2, spacing/2, spacing/2)


def compare(tables, pairs):
    for (g, key), rule in sorted(RULES.items()):
        tables['rules'].append(dict(geometry=g, choice=key, condition=describe(rule)))
    samples = representatives()
    ids = {yes: i for i, yes in enumerate(samples, 1)}
    masks, joint, witnesses = set(), set(), {}
    for yes, point in samples.items():
        d, a, b, v = point
        tables['profiles'].append(dict(profile=ids[yes], delta=d, a=a, b=b, lag=v,
                                       **{k: int(k in yes) for k in TESTS}))

    cases = [('profile', p) for p in samples.values()] + list(examples())
    for name, point in cases:
        d, a, b, v = point
        code = ids[profile(*point)]
        outcomes = []
        for choice in COUNTS:
            found = active(pairs, point, choice)
            mask = tuple(found)
            masks.add(mask)
            if outcomes:
                require(set(mask).issubset(outcomes[-1]), 'saving more gaps added a match')
            outcomes.append(mask)
            links = []
            for g, item in found.items():
                values = observe(pairs[g], point, choice, item)
                ref = (point, g, item)
                if ref not in witnesses:
                    index = len(witnesses)+1
                    witnesses[ref] = index
                    tables['witnesses'].append(dict(id=index, geometry=g, delta=d, a=a, b=b,
                                                     lag=v, **values))
                links.append(witnesses[ref])
            tables['results'].append(dict(report=name, profile=code, delta=d, a=a, b=b,
                width=b-a, lag=v, choice=choice, geometries=vector(mask), witnesses=vector(links)))
        joint.add(tuple(outcomes))
    require((len(samples), len(masks), len(joint)) == (210, 8, 31), 'endpoint profiles')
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
