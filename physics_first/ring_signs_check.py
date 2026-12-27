"""R421. Construct matching observations and tabulate the exact sign comparisons."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_coupling import SELECTIONS, horizontal_pairs, patterns, read
from .ring_lag_check import group_counts
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs import REPORTS, agrees, possible
from .ring_signs_inputs import recover
from .ring_signs_regions import SPACINGS, holds, pieces, profile, reduce_rule, square
from .ring_thresholds import write_csv


def inventory(tables, orders, pairs):
    for g, pair in sorted(pairs.items()):
        selected = [o for o in orders if o['geometry'] == g]
        linked = [o for o in selected if o['circulation_link']]
        known = int('AA' in horizontal_pairs(pair))
        require(all(o['known_x'] == known for o in selected), 'horizontal choices')
        tables['geometry'].append(dict(geometry=g, drawings=vector(pair), known_x=known,
            patterns=len(patterns(pair)), orders=len(selected),
            order_ids=vector(o['number'] for o in selected),
            signed_orders=vector(o['number'] for o in linked),
            links=vector(o['circulation_link'] for o in linked)))


def observe(pair, d, r, v, kept, gaps, sx, sy, item):
    x, a, b = item
    require(agrees(sx, a.shift, b.shift) and agrees(sy, a.lag, b.lag), 'reported signs')
    saved = []
    values = dict(x=x)
    for letter, t, cell, (i, j) in zip('ab', (a, b), x, (pair[:2], pair[2:]), strict=True):
        require(0 <= t.facing < d and 0 <= t.far < d and (t.facing+t.lag) % d == t.far,
                'phases')
        require(abs(t.shift) <= r and abs(t.lag) <= v and -d/2 <= t.lag < d/2, 'allowances')
        counts = read(i, j, d, cell, t)
        reverse = read(j, i, d, cell, t)
        require(counts.saved(kept, gaps, True) == reverse.saved(kept, gaps), 'reversed steps')
        saved.append((counts.saved(kept, gaps), reverse.saved(kept, gaps)))
        for k, value in {**t._asdict(), **counts._asdict()}.items():
            values[k+'_'+letter] = vector(value) if isinstance(value, tuple) else value
    require(saved[0] == saved[1], 'reported marks')
    return values


def active(pairs, d, r, v, kept, gaps, sx, sy):
    return {g: item for g, pair in sorted(pairs.items())
            if (item := possible(pair, d, r, v, kept, gaps, 'hidden', sx, sy))}


def compare(tables, pairs):
    """Test each profile at all the spacing transitions and between them."""
    samples = {}
    observed = {}
    masks = set()
    intervals = [(F(0), SPACINGS[0], F(1, 2)), *pieces(SPACINGS)]
    for lo, hi, d in intervals:
        for label, (r, v) in sorted(square(d).items()):
            ref = samples.setdefault(label, (d, r, v))
            primary = ref == (d, r, v)
            tables['profiles'].append(dict(lower=lo, upper=hi, delta=d, profile=label,
                radius=r, lag=v, representative=int(primary)))
            for (kept, gaps), (sx, sy) in product(SELECTIONS, REPORTS):
                selected = active(pairs, d, r, v, kept, gaps, sx, sy)
                mask = tuple(selected)
                key = (kept, gaps, sx, sy, label)
                require(observed.setdefault(key, mask) == mask, 'profile changed at a spacing cut')
                if not primary:
                    continue
                masks.add(mask)
                index = len(tables['results'])+1
                tables['results'].append(dict(row=index, profile=label, delta=d, radius=r, lag=v,
                    kept=kept, gaps=int(gaps), shift_sign=sx, lag_sign=sy, geometries=vector(mask)))
                for g, item in selected.items():
                    values = observe(pairs[g], d, r, v, kept, gaps, sx, sy, item)
                    tables['witnesses'].append(dict(row=index, geometry=g, **values))

    labels = tuple(sorted(set(samples)-{'off'}))
    require(len(labels) == 17, 'allowance profiles')
    rules = {}
    for (kept, gaps), (sx, sy), g in product(SELECTIONS, REPORTS, sorted(pairs)):
        key = (kept, gaps, sx, sy)
        accepted = frozenset(q for q in labels if g in observed[(*key, q)])
        rule = reduce_rule(labels, accepted)
        require(all(holds(rule, q) == (g in observed[(*key, q)]) for q in samples), 'rule')
        rules[(*key, g)] = rule
        tables['rules'].append(dict(kept=kept, gaps=int(gaps), shift_sign=sx, lag_sign=sy,
                                    geometry=g, rule=rule))
    return masks, rules


def check_previous(tables, pairs, previous, rules):
    """With neither answer reported, recover every old result, including equality."""
    for row in previous['results']:
        d, r, v = (row[k] for k in ('delta', 'radius', 'lag'))
        k, g = row['kept'], bool(row['gaps'])
        found = active(pairs, d, r, v, k, g, 'hidden', 'hidden')
        expect = [n for n in sorted(pairs)
                  if holds(rules[k, g, 'hidden', 'hidden', n], profile(d, r, v))]
        require(vector(found) == vector(expect) == row['geometries'], 'R420 positions')
    prior = {row['geometries'] for row in previous['results']}
    same = [row for row in tables['groups'] if row['geometries'] in prior]
    require(same == previous['groups'], 'R420 counts, disjoint sets and covers')


def examples(tables, orders, pairs, rules):
    """Include the signed Narrow link, the two start choices and diagonal contacts."""
    narrow = 13285
    ids = {n: min(o['number'] for o in orders if o['geometry'] == n) for n in pairs}
    ids[1425] = narrow
    middle, low, high = F(4, 5), F(7, 10), F(9, 10)
    e, w = F(1, 1000), 1-middle
    cases = []
    for x, y in (('hidden', 'hidden'), ('reported', 'hidden'),
                 ('hidden', 'reported'), ('reported', 'reported')):
        for r, v in ((e, e), (w, w+e), (w+e, w), (w+e, w+e)):
            cases.append((1425, middle, r, v, 'both', True, x, y))
    for x, y in product(('negative', 'positive', 'zero'), repeat=2):
        cases.append((1425, middle, w+e, w+e, 'both', True, x, y))
    cases.append((1425, middle, e, e, 'both', False, 'reported', 'reported'))
    for k, v in product(('difference', 'both'), (w/2, w/2+e)):
        cases.append((481, middle, w/2, v, k, True, 'reported', 'reported'))
    for r, v in ((w, w+e), (w+e, w), (w+e, w+e), (high/2, high/2)):
        for g in (22, 1893, 2205):
            cases.append((g, high, r, v, 'both', True, 'reported', 'reported'))
    for t in (-e, F(0), e):
        cases.append((177, low, F(1, 5), F(1, 5)+t, 'difference', False, 'negative', 'positive'))
        cases.append((22, high, F(2, 5), F(2, 5)+t, 'both', False, 'negative', 'positive'))
    fields = tuple(tables['witnesses'][0])[2:]
    for n, d, r, v, kept, gaps, sx, sy in cases:
        item = possible(pairs[n], d, r, v, kept, gaps, 'hidden', sx, sy)
        rule = rules[kept, gaps, sx, sy, n]
        require(holds(rule, profile(d, r, v)) == bool(item), 'example rule')
        values = observe(pairs[n], d, r, v, kept, gaps, sx, sy, item) if item else {}
        row = dict(geometry=n, order=ids[n], delta=d, radius=r, lag=v, kept=kept,
                   gaps=int(gaps), shift_sign=sx, lag_sign=sy, rule=rule, match=int(bool(item)))
        row.update({k: values.get(k) for k in fields})
        tables['examples'].append(row)


def build(inputs, previous):
    tables = defaultdict(list)
    orders, pairs, summary, baseline = inputs
    inventory(tables, orders, pairs)
    masks, rules = compare(tables, pairs)
    group_counts(tables, orders, summary, masks, baseline)
    check_previous(tables, pairs, previous, rules)
    examples(tables, orders, pairs, rules)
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
