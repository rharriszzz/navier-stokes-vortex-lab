"""R419. Signed phase differences, equality readings and exact center counts."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_baseline import fields
from .ring_baseline_check import selections
from .ring_components import Axis
from .ring_lag import (FINE, MODES, PATTERNS, SELECTIONS, horizontal_pairs, onset, parts,
                       patterns, possible, record, reference, supports)
from .ring_lag_inputs import recover
from .ring_movements_check import vector
from .ring_origin_check import REGIONS, edge
from .ring_radius import require
from .ring_thresholds import write_csv


def inventory(tables, orders, pairs):
    tables['orders'] = orders
    for g, pair in sorted(pairs.items()):
        i, j, k, l = pair
        xs = horizontal_pairs(pair)
        for z in patterns(pair):
            a, b = z[:2], z[2:]
            u = record(i, j, xs[0][0], a)
            v = record(k, l, xs[0][1], b)
            require(u.steps == v.steps, 'movement')
            for x, y in xs:
                require(record(i, j, x, a).steps == record(k, l, y, b).steps, 'horizontal')
            for kept, ref in SELECTIONS:
                agree = reference(a, ref) == reference(b, ref)
                expected = z in patterns(pair, kept, ref)
                for r, s in ((u.start, v.start), (u.end, v.end)):
                    require(expected == (agree and fields(r, kept) == fields(s, kept)),
                            'reversed readings')
                require(not expected or (kept == 'none' and ref != 'both'), 'center control')
            tables['patterns'].append(dict(geometry=g, z=z, x_pairs=vector(xs),
                start_a=vector(u.start), start_b=vector(v.start),
                end_a=vector(u.end), end_b=vector(v.end), steps=vector(u.steps),
                facing=int((a[0] == 'A') == (b[0] == 'A')),
                far=int((a[1] == 'A') == (b[1] == 'A'))))


def observe(pair, d, mode, q, kept, ref, item):
    x, z, a, b = item
    require(mode == 'separate' or a.lag == b.lag, 'different lags')
    data = dict(x=x, z=z)
    records = []
    for suffix, p, h, cells, (i, j) in zip('ab', (a, b), x, (z[:2], z[2:]),
                                          (pair[:2], pair[2:]), strict=True):
        require(p.lag == q if mode == 'fixed' else abs(p.lag) <= q, 'lag limit')
        require(p.far == (p.facing + p.lag) % d, 'phase relation')
        xp = PATTERNS[h].sample(d)
        for name, phase in zip(h + cells, (xp, p.facing, p.far), strict=True):
            require(0 <= phase < d and PATTERNS[name] == Axis.at(d, phase), 'mark assignment')
        r = record(i, j, h, cells)
        answer = reference(cells, ref)
        records.append((r.steps, fields(r.start, kept), fields(r.end, kept), answer))
        for key, value in (('x', xp), ('lag', p.lag), ('facing', p.facing), ('far', p.far),
                           ('start', vector(r.start)), ('end', vector(r.end))):
            data[key+'_'+suffix] = value
    require(records[0] == records[1], 'observed records')
    return dict(**data, steps=vector(records[0][0]), equal=vector(records[0][-1]))


def summarize(tables, orders, pairs, prior):
    masks = set()
    for (region, d), mode in product(REGIONS, MODES):
        for lo, hi, q in parts(d, mode):
            phase = len(tables['phases'])+1
            options = supports(d, mode, q)
            tables['phases'].append(dict(phase=phase, region=region, delta=d, mode=mode,
                lower=lo, upper=hi, left=edge(d, lo % d), right=edge(d, hi % d),
                singleton=int(lo == hi), sample=q, available=vector(sorted(options))))
            for kept, ref in SELECTIONS:
                row = len(tables['results'])+1
                active = []
                for g, pair in sorted(pairs.items()):
                    item = possible(pair, d, mode, q, kept, ref)
                    if item:
                        active.append(g)
                        data = observe(pair, d, mode, q, kept, ref, item)
                        tables['witnesses'].append(dict(row=row, geometry=g, **data))
                if q == 0:
                    expected = prior if FINE < d < 1 and (kept, ref) == ('none', 'none') else set()
                    found = {e['number'] for e in orders if e['geometry'] in active}
                    require(found == expected, 'shared alignment control')
                masks.add(tuple(active))
                tables['results'].append(dict(row=row, phase=phase, kept=kept, reference=ref,
                                                geometries=vector(active)))
        if mode == 'fixed':
            continue
        for (g, pair), (kept, ref) in product(sorted(pairs.items()), SELECTIONS):
            first = onset(pair, d, mode, kept, ref)
            if first is not None:
                v, closed = first
                require(bool(possible(pair, d, mode, v, kept, ref)) == closed, 'attainment')
                require(v == 0 and possible(pair, d, mode, F(1, 10**16), kept, ref), 'first lag')
            tables['onsets'].append(dict(region=region, delta=d, mode=mode, geometry=g,
                kept=kept, reference=ref, infimum=first[0] if first else None,
                attained=int(first[1]) if first else None))
    return masks


def group_counts(tables, orders, previous, masks, baseline):
    # Verify the earlier count before widening the pool from 56 to 66.
    updated = []
    for r in previous:
        chosen = [o for o in orders if o['problem'] == r['problem']
                  and (r['case'] == 'all' or (o['case'], o['width_mm']) == (r['case'], r['width_mm']))
                  and (r['measurement'] == 'position' or o['circulation_link'] is not None)
                  and (r['horizontal'] == 'hidden' or o['known_x'])]
        require(sum(o['number'] in baseline for o in chosen) == r['full_orders'], 'earlier scope')
        updated.append(dict(r, full_orders=len(chosen)))
    selections(tables, orders, updated, masks)


def examples(tables, pairs):
    d = F(4, 5)
    eps = F(1, 1000)
    for g, ref in ((1425, 'none'), (1425, 'far'), (1425, 'facing'), (2205, 'none')):
        for mode in MODES:
            points = (-d/2, -F(1, 5), -eps, 0, eps, d/2) if mode == 'fixed' else (0, eps, d/2)
            for q in points:
                item = possible(pairs[g], d, mode, q, 'none', ref)
                row = dict(geometry=g, delta=d, reference=ref, mode=mode, sample=q, match=int(bool(item)))
                for field in ('x', 'z', 'lag_a', 'facing_a', 'far_a', 'lag_b', 'facing_b', 'far_b',
                              'start_a', 'start_b', 'steps', 'equal'):
                    row[field] = None
                if item:
                    values = observe(pairs[g], d, mode, q, 'none', ref, item)
                    row.update({k: v for k, v in values.items() if k in row})
                tables['examples'].append(row)


def build(orders, pairs, summary, baseline):
    tables = defaultdict(list)
    inventory(tables, orders, pairs)
    masks = summarize(tables, orders, pairs, baseline)
    group_counts(tables, orders, summary, masks, baseline)
    examples(tables, pairs)
    require(len(tables['patterns']) == 39 and len(masks) == 11, 'patterns and subsets')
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
