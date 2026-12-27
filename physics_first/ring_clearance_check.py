"""R408. Exact movement margins on all ten fixed maps, with both references."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_clearance import (CUTOFF, FIXED, ONE, PROBES, UNIT, Best, bands, best, closest,
                             cut_is_safe, rate, rates, scaled, slices)
from .ring_clearance_inputs import comparison, groups, recover
from .ring_components_check import phases
from .ring_frontier_check import ends, records
from .ring_movements_check import vector
from .ring_radius import require
from .ring_rounding import ZERO
from .ring_rounding_check import length
from .ring_thresholds import write_csv


def patterns(tables):
    book = dict(enumerate(bands(), 1))
    require(len(book) == 300, 'changed grid inventory')
    for k, b in book.items():
        g = b.grid
        d = b.example
        require(CUTOFF <= d <= ONE and b.contains(d), 'invalid example')
        tables['bands'].append(dict(band=k, x_minus=g.x.negative, x_plus=g.x.positive,
            z_minus=g.z.negative, z_plus=g.z.positive, lo=b.lo, hi=b.hi, delta=d, **phases(g, d)))
    return book


def geometry(entries, book, tables):
    """One column per geometry. The rates are shared across maps."""
    shapes = {}
    for e in entries:
        pair = comparison(e)
        require(shapes.setdefault(e.geometry, (pair, e.model)) == (pair, e.model), 'changed order')
    require(list(shapes) == list(range(1, 3291)), 'geometry inventory')
    pairs = [p for p, m in shapes.values()]
    columns = {k: rates(pairs, b.grid) for k, b in book.items()}
    results = {}
    for key, (p, m) in shapes.items():
        truth = rate(p.difference(UNIT))
        require(cut_is_safe(truth), 'uncertified small-increment tail')
        row = dict(geometry=key, problem=m.problem, order='same' if m.sign == 1 else 'both', **ends(m))
        coefficients = {k: col[key-1] for k, col in columns.items()}
        require(min(coefficients.values()) > ZERO, 'R407 separation lost')
        cost = {s: closest(book, coefficients, s) for s in PROBES}
        require(cost['unit'].gap == truth and cost['infimum'].gap <= scaled(truth, F(2, 3)),
                'uniform grid control')
        require(all(book[k].lo > CUTOFF for k in cost['infimum'].indices), 'cutoff is active')
        for setting, (value, wins) in cost.items():
            row.update(length(setting, value))
            row[setting+'_bands'] = vector(wins)
        tables['geometry'].append(row)
        results[key] = cost
    return results, columns


def profile(meta, by_shape, book, columns, cost, tables):
    """Give exact local minima on all open intervals and at every crossing."""
    keys = sorted(by_shape)
    # Minimum over shapes at fixed grid. It is independent of the increment.
    band_best = {k: best((col[t-1], t) for t in keys) for k, col in columns.items()}
    least = best((scaled(band_best[k].gap, max(b.lo, CUTOFF)), k) for k, b in book.items())
    require(least == cost['infimum'], 'order and pattern minimizations disagree')
    for lo, hi in slices(book):
        d = (lo+hi)/2
        v, ks = best((band_best[k].gap, k) for k, b in book.items() if b.contains(d))
        delta_gap = scaled(v, d)
        require(delta_gap > least.gap, 'unexpected attained infimum')
        for setting, step in FIXED.items():
            if lo == hi == step:
                require(cost[setting] == Best(delta_gap, ks), 'fixed-increment mismatch')
        winners = {t for k in ks for t in band_best[k].indices}
        count = sum(len(by_shape[t]) for t in winners)
        example = min(by_shape[t][0].number for t in band_best[ks[0]].indices)
        tables['profile'].append(dict(**meta, kind='point' if lo == hi else 'open', lo=lo, hi=hi,
            rate_x=v.x, rate_z=v.z, rate_den=v.den, rate_value=v.decimal,
            delta=d, **length('gap', delta_gap),
            orders=count, bands=vector(ks), example_order=example, example_band=ks[0]))


def summarize(entries, book, costs, columns, tables):
    flags = defaultdict(set)
    for p, site, mode, group in groups(entries):
        pool = [e for e in group if mode == 'position' or e.link is not None]
        meta = dict(problem=p, case=site[0], width_mm=site[1], measurement=mode)
        by_shape = defaultdict(list)
        for e in pool:
            by_shape[e.geometry].append(e)
        result = {}
        for setting in PROBES:
            low = min((costs[t][setting].gap for t in by_shape), default=None)
            wins = [e for e in pool if costs[e.geometry][setting].gap == low]
            ks = sorted({k for e in wins for k in costs[e.geometry][setting].indices})
            delta = [FIXED.get(setting, book[k].lo) for k in ks]
            if wins:
                result[setting] = Best(low, tuple(ks))
            tables['summary'].append(dict(**meta, setting=setting, orders=len(group), eligible=len(pool),
                **length('gap', low), **length('half', low/2 if low else None),
                attained=('no' if setting == 'infimum' else 'yes') if wins else 'no link',
                maps=len({e.site for e in wins}), comparisons=len({(e.alert, e.accurate) for e in wins}),
                tied_orders=len(wins), increments=vector(sorted(set(delta))), bands=vector(ks)))
            for e in wins:
                flags[e.number, setting].add(('all_' if site[0] == 'all' else 'map_')+mode)
        if pool:
            profile(meta, by_shape, book, columns, result, tables)
    return flags


def witness(e, k, b, setting, expected):
    p = comparison(e)
    a = b.grid.movement(p.i, p.j)
    v = b.grid.movement(p.k, p.l)
    slope = rate(p.difference(b.grid))
    d = FIXED.get(setting, b.lo)
    require((b.contains(d) if setting in FIXED else d == b.lo and not b.contains(d))
            and expected == scaled(slope, d), 'invalid limiting witness')
    return dict(setting=setting, **records(e), **ends(e.model), products=vector(e.products),
                band=k, delta=d, steps_a=vector(a), steps_b=vector(v), **length('gap', expected))


def examples(entries, book, costs, flags, tables):
    labels = ('map_position', 'map_combined', 'all_position', 'all_combined')
    for e in entries:
        for setting in PROBES:
            active = flags.get((e.number, setting), set())
            wide = e.site[0] == 'wide' and e.geometry == 1216
            if not wide and not active:
                continue
            value, ks = costs[e.geometry][setting]
            for k in ks:
                example = witness(e, k, book[k], setting, value)
                indicators = {key: int(key in active) for key in labels}
                if active:
                    tables['ties'].append(dict(**example, **indicators))
                if wide:
                    require(e.link and e.orientation == 'both', 'lost Wide link')
                    tables['wide'].append(dict(**example, **indicators))


def build(entries):
    tables = defaultdict(list)
    book = patterns(tables)
    costs, columns = geometry(entries, book, tables)
    flags = summarize(entries, book, costs, columns, tables)
    examples(entries, book, costs, flags, tables)
    inventory = dict(bands=300, geometry=3290, summary=132, profile=3800, ties=658, wide=12)
    require({k: len(v) for k, v in tables.items()} == inventory, 'changed table inventory')
    return tables


def run(folder: Path):
    tables = build(recover())
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'), data)
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
