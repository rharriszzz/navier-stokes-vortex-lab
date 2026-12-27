"""R420. Verify saved records and construct the complete joint allowance comparison."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_coupling import (FINE, KEPT, ONE, SELECTIONS, TWO, differences, horizontal_pairs,
                            limits, patterns, pieces, possible, read, template)
from .ring_coupling_inputs import recover
from .ring_lag_check import group_counts
from .ring_movements_check import vector
from .ring_origin_check import REGIONS
from .ring_radius import require
from .ring_thresholds import write_csv


def inventory(tables, orders, pairs):
    for o in orders:
        key = template(pairs[o['geometry']])
        require(key in ONE + TWO, 'constructive pattern')
        row = {k: v for k, v in o.items() if k not in ('x_pairs', 'z_patterns')}
        tables['orders'].append(dict(**row, template=key, need=1 if key in ONE else 2))
    for g, pair in sorted(pairs.items()):
        key = template(pair)
        for z in patterns(pair):
            f, b = differences(pair, z)
            need = b-f
            if need == 1:
                reason = 'one'
                require(key in ONE and (f, b) in ((-1, 0), (0, 1)), 'one step')
            elif need == 2:
                require(key in TWO and (f, b) == (-1, 1), 'two steps')
                require(z[:2] in ('AA', 'BA', 'AC'), 'facing phase order')
                reason = 'two' if z[:2] == 'AA' else 'wrong order'
            else:
                require(need == 3 and key in TWO, 'deficit')
                reason = 'too large'
            tables['patterns'].append(dict(geometry=g, z=z, df=f, db=b, need=need,
                test=reason, template=int(z == key), x_pairs=vector(horizontal_pairs(pair))))


def observe(pair, d, radius, lag, kept, gaps, item):
    x, a, b = item
    saved = []
    row = dict(x=x)
    for letter, t, h, (i, j) in zip('ab', (a, b), x, (pair[:2], pair[2:]), strict=True):
        require(0 <= t.facing < d and 0 <= t.far < d and (t.facing + t.lag) % d == t.far,
                'local phases')
        require(abs(t.shift) <= radius and abs(t.lag) <= lag, 'allowances')
        r = read(i, j, d, h, t)
        require(r.saved(kept, gaps, True) == read(j, i, d, h, t).saved(kept, gaps), 'reverse')
        saved.append((r.saved(kept, gaps), r.saved(kept, gaps, True)))
        for k, v in t._asdict().items():
            row[k+'_'+letter] = v
        for k, v in r._asdict().items():
            row[k+'_'+letter] = vector(v) if isinstance(v, tuple) else v
    require(saved[0] == saved[1], 'retained counts')
    require(row['start_a'] == row['start_b'], 'stronger witness')
    return row


def summary(tables, pairs):
    masks = set()
    for (region, d), (kept, gaps) in product(REGIONS, SELECTIONS):
        meta = dict(region=region, delta=d, kept=kept, gaps=int(gaps))
        h = d/2
        for g, pair in sorted(pairs.items()):
            point = limits(pair, d, kept, gaps)
            if point is not None:
                y, z = point
                require(not possible(pair, d, y, h, kept, gaps), 'radius contact')
                require(not possible(pair, d, h, z, kept, gaps), 'lag contact')
                e = min(h-y, h-z)/10**20
                item = possible(pair, d, y+e, z+e, kept, gaps)
                require(item is not None, 'small simultaneous excess')
                observe(pair, d, y+e, z+e, kept, gaps, item)
            else:
                require(not possible(pair, d, h, h, kept, gaps), 'full square')
            tables['limits'].append(dict(**meta, geometry=g,
                radius=point.radius if point else None, lag=point.lag if point else None,
                attained=0 if point else None))
        for (r0, r1, r), (v0, v1, v) in product(pieces(d, gaps, 'radius'), pieces(d, gaps, 'lag')):
            index = len(tables['results'])+1
            active = []
            for g, pair in sorted(pairs.items()):
                item = possible(pair, d, r, v, kept, gaps)
                if item is None:
                    continue
                active.append(g)
                values = observe(pair, d, r, v, kept, gaps, item)
                tables['witnesses'].append(dict(row=index, geometry=g, **values))
            require(not active or (r and v and FINE < d < 1), 'R416 and R419 controls')
            masks.add(tuple(active))
            tables['results'].append(dict(row=index, **meta, r_min=r0, r_max=r1, radius=r,
                v_min=v0, v_max=v1, lag=v, geometries=vector(active)))
    return masks


def examples(tables, pairs):
    t = F(1, 1000)
    for d in (F(4, 5), F(9, 10)):
        w = 1-d
        for g, gaps in ((1425, True), (22, False), (2205, True)):
            points = [(0, t), (t, 0), (t, t), (d/2, d/2)]
            if g == 22:
                points.extend(((w, t), (w+t, t)))
            if g == 2205 and 2*w < d/2:
                points.extend(((2*w, 2*w+t), (2*w+t, 2*w), (2*w+t, 2*w+t)))
            for r, v in points:
                item = possible(pairs[g], d, r, v, 'both', gaps)
                row = dict(geometry=g, delta=d, kept='both', gaps=int(gaps),
                           radius=r, lag=v, match=int(bool(item)))
                values = observe(pairs[g], d, r, v, 'both', gaps, item) if item else {}
                fields = ('x', 'facing', 'far', 'shift', 'lag', 'z', 'jumps',
                          'targets', 'gaps', 'steps', 'start', 'end')
                for k in ['x', *(f+'_'+s for s in 'ab' for f in fields)]:
                    row[k] = values.get(k)
                require(values.keys() <= row.keys(), 'example fields')
                tables['examples'].append(row)


def build(orders, pairs, previous, baseline):
    tables = defaultdict(list)
    inventory(tables, orders, pairs)
    masks = summary(tables, pairs)
    group_counts(tables, orders, previous, masks, baseline)
    examples(tables, pairs)
    require(len(tables['patterns']) == 39 and len(masks) == 3, 'movement inventory')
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
