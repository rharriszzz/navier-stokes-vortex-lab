"""R422. Compare every fixed choice of reference readings on the ten existing maps."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_coupling import read
from .ring_flight_check import rows
from .ring_gaps import CHOICES, SELECTIONS, SIGNS, cost, possible, saved
from .ring_gaps_inputs import recover
from .ring_gaps_regions import expression, profile, square
from .ring_lag_check import group_counts
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs import agrees
from .ring_signs_check import inventory
from .ring_signs_regions import SPACINGS, holds, pieces
from .ring_thresholds import write_csv


def circulation(tables, orders):
    """Attach both existing common assignments to each of the three Narrow orders."""
    def key(row):
        return row['problem'], row['case'], row['width_mm'], int(row['link'])

    links = {key(row): row for row in rows(398, 'links')}
    values = defaultdict(dict)
    for row in rows(398, 'readings'):
        pair = row['facing_family']+'/'+row['far_family']
        values[key(row)][pair] = row
    for order in orders:
        if not order['circulation_link']:
            continue
        index = (order['problem'], order['case'], order['width_mm'], order['circulation_link'])
        link = links[index]
        require(link['orientation'] == order['order'] and
                all(int(link[k]) == order[k] for k in ('alert', 'accurate')), 'signed order')
        require(list(values[index]) == order['products'].split(), 'joint assignments')
        for pair, row in values[index].items():
            tables['circulation'].append(dict(order=order['number'], geometry=order['geometry'],
                case=order['case'], width_mm=order['width_mm'], link=order['circulation_link'],
                alert=order['alert'], accurate=order['accurate'], orientation=order['order'],
                product=pair, facing_mm2_s=row['facing'], far_mm2_s=row['far']))


def observe(pair, d, r, v, modes, sx, item):
    """Record a proof, including hidden quantities separately from the saved answers."""
    x, a, b = item
    require(agrees(sx, a.shift, b.shift), 'center direction')
    records = []
    values = dict(x=x)
    for side, t, cell, (i, j) in zip('ab', (a, b), x, (pair[:2], pair[2:]), strict=True):
        require(0 <= t.facing < d and 0 <= t.far < d and (t.facing+t.lag) % d == t.far,
                'local phases')
        require(abs(t.shift) <= r and abs(t.lag) <= v and -d/2 <= t.lag < d/2, 'bounds')
        counts = read(i, j, d, cell, t)
        reverse = read(j, i, d, cell, t)
        require(saved(counts, t, *modes, reverse=True) == saved(reverse, t, *modes), 'reversal')
        records.append((saved(counts, t, *modes), saved(reverse, t, *modes)))
        for k, value in {**t._asdict(), **counts._asdict()}.items():
            values[k+'_'+side] = vector(value) if isinstance(value, tuple) else value
    require(records[0] == records[1], 'retained observations')
    return values


def active(pairs, d, r, v, modes, sx):
    return {g: item for g, pair in sorted(pairs.items())
            if (item := possible(pair, d, r, v, *modes, sx))}


def compare(tables, pairs):
    """Construct all records first. Infer short rules from the resulting truth sets."""
    samples, observed, witnesses = {}, {}, {}
    intervals = [(F(0), SPACINGS[0], F(1, 2)), *pieces(SPACINGS)]
    for lo, hi, d in intervals:
        for code, (r, v) in sorted(square(d).items()):
            primary = samples.setdefault(code, (d, r, v)) == (d, r, v)
            tables['profiles'].append(dict(lower=lo, upper=hi, delta=d, profile=code,
                                           radius=r, lag=v, representative=int(primary)))
            for modes, sx in SELECTIONS:
                selected = active(pairs, d, r, v, modes, sx)
                mask = tuple(selected)
                key = (modes, sx, code)
                require(observed.setdefault(key, mask) == mask, 'result varies within profile')
                if not primary:
                    continue
                ids = []
                for g, item in selected.items():
                    data = observe(pairs[g], d, r, v, modes, sx, item)
                    ident = (code, g, item)
                    if ident not in witnesses:
                        index = len(witnesses)+1
                        witnesses[ident] = index
                        tables['witnesses'].append(dict(id=index, profile=code, geometry=g,
                            delta=d, radius=r, lag=v, **data))
                    ids.append(witnesses[ident])
                tables['results'].append(dict(profile=code, delta=d, radius=r, lag=v,
                    facing=modes[0], far=modes[1], shift_sign=sx, geometries=vector(mask),
                    witnesses=vector(ids)))

    labels = tuple(sorted(set(samples)-{'off'}))
    rules = {}
    for (modes, sx), g in product(SELECTIONS, sorted(pairs)):
        accepted = frozenset(code for code in labels if g in observed[modes, sx, code])
        rule = expression(labels, accepted)
        require(all(holds(rule, code) == (g in observed[modes, sx, code]) for code in samples),
                'unrepresented profile')
        rules[modes, sx, g] = rule
        tables['rules'].append(dict(facing=modes[0], far=modes[1], shift_sign=sx,
                                    geometry=g, rule=rule))
    return set(observed.values()), rules


def choices(tables):
    """Every positive ρ ≤ w has the same conflicts, for every positive ν."""
    fields = ('geometries', 'hidden', 'hidden_disjoint', 'known', 'known_disjoint',
              'signed', 'signed_disjoint')
    below = {}
    for row in tables['results']:
        if row['profile'] == 'off' or 'R' in row['profile']:
            continue
        key = row['facing'], row['far'], row['shift_sign']
        stats = {k: row[k] for k in fields}
        require(below.setdefault(key, stats) == stats, 'variation below center threshold')

    for sx in SIGNS:
        subset = []
        for f, b in CHOICES:
            n, e = cost(f, b)
            subset.append(dict(facing=f, far=b, shift_sign=sx, counts=n, equalities=e,
                               answers=n+e, **below[f, b, sx]))
        for field in ('hidden', 'known', 'signed'):
            minimum = min(row['answers'] for row in subset if not row[field])
            for row in subset:
                row['minimum_'+field] = int(not row[field] and row['answers'] == minimum)
        tables['choices'].extend(subset)


def controls(tables, pairs, previous, rules):
    """Reconstruct the no-gap and four-count controls with both heights kept."""
    require(tables['geometry'] == previous['geometry'], 'order inventory')
    masks = set()
    for row in previous['results']:
        sx = row['shift_sign']
        if row['kept'] != 'both' or sx not in SIGNS or row['lag_sign'] != 'hidden':
            continue
        modes = ('both', 'both') if row['gaps'] else ('none', 'none')
        d, r, v = (row[k] for k in ('delta', 'radius', 'lag'))
        found = active(pairs, d, r, v, modes, sx)
        expected = (g for g in sorted(pairs) if holds(rules[modes, sx, g], profile(d, r, v)))
        require(row['geometries'] == vector(found) == vector(expected), 'R421 control')
        masks.add(row['geometries'])

    def selected(data):
        return [row for row in data['groups'] if row['geometries'] in masks]

    require(selected(tables) == selected(previous), 'R421 counts and certificates')


def examples(tables, orders, pairs, rules):
    """Small offsets, strict contacts, half-step bounds and the three Narrow links."""
    cases = []
    d, e = F(4, 5), F(1, 1000)
    w = 1-d
    two, full = ('lower', 'upper'), ('both', 'both')
    for mode in ('none', 'lower', 'upper', 'equal', 'both'):
        cases.append((177, d, e, e, ('both', mode), 'positive'))
        cases.append((13285, d, e, e, (mode, 'both'), 'negative'))
    for order, modes, r in product((13285, 16435, 19375), (('lower', 'none'), two, full),
                                   (w, w+e)):
        cases.append((order, d, r, e, modes, 'reported'))
    for r, v in ((0, d/2), (d/2, 0), (w, d/2), (w+e, w), (w+e, w+e), (d/2, d/2)):
        for order in (22, 2205):
            cases.append((order, d, r, v, two, 'reported'))
    for diff in (-e, 0, e):
        # δ = 3w, ρ = δ−2w, ρ+ν = δ−w and the two 2w thresholds.
        cases.append((22, F(3, 4)+diff, F(3, 10), F(3, 10), two, 'reported'))
        cases.append((22, F(31, 40), F(13, 40)+diff, F(1, 4), ('upper', 'equal'), 'negative'))
        cases.append((22, F(7, 10), F(1, 3), F(1, 15)+diff, ('none', 'equal'), 'negative'))
        cases.append((1893, F(9, 10), w+diff, F(3, 10), full, 'reported'))
        cases.append((1893, F(9, 10), F(3, 10), w+diff, full, 'reported'))
    by_order = {o['number']: o['geometry'] for o in orders}
    fields = tuple(tables['witnesses'][0])[6:]
    for order, delta, r, v, modes, sx in cases:
        g = by_order[order]
        item = possible(pairs[g], delta, r, v, *modes, sx)
        rule = rules[modes, sx, g]
        require(holds(rule, profile(delta, r, v)) == bool(item), 'example rule')
        values = observe(pairs[g], delta, r, v, modes, sx, item) if item else {}
        row = dict(geometry=g, order=order, delta=delta, radius=r, lag=v, facing=modes[0],
                   far=modes[1], shift_sign=sx, rule=rule, match=int(bool(item)))
        row.update({k: values.get(k) for k in fields})
        tables['examples'].append(row)


def build(inputs, previous):
    tables = defaultdict(list)
    orders, pairs, summary, baseline = inputs
    inventory(tables, orders, pairs)
    circulation(tables, orders)
    masks, rules = compare(tables, pairs)
    group_counts(tables, orders, summary, masks, baseline)
    choices(tables)
    controls(tables, pairs, previous, rules)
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
