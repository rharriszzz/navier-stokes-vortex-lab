"""R409. Complete display windows, excluding impossible gaps before rounding."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_clearance import bands
from .ring_display import (DIGITS, ZERO, axes, candidate, multiply, phase_range, pieces, rational,
                           reported, sample_phase, slopes, union)
from .ring_display_inputs import comparison, groups, recover
from .ring_frontier_check import ends, records
from .ring_movements_check import vector
from .ring_radius import require
from .ring_rounding_check import length
from .ring_thresholds import write_csv


def span_fields(span):
    return dict(**length('lo', span.lo), **length('hi', span.hi), left=int(span.left),
                right=int(span.right))


def readings(codes):
    return dict(zip(('facing_a', 'far_a', 'facing_b', 'far_b'), codes, strict=True))


def phase_fields(axis, d, prefix):
    lo, hi = phase_range(axis, d)
    phi = sample_phase(axis, d)
    require(axes(d, phi) == (axis,), 'inconsistent sample phase')
    require(axes(d, hi if hi >= ZERO else hi+d) == (axis,), 'upper phase tie')
    return {**length(prefix+'_lo', lo), **length(prefix+'_hi', hi), **length(prefix+'_phase', phi)}


def analyze(tables, shapes, possible):
    # Keep only geometries whose infimum is strictly below the display spacing.
    ranges = defaultdict(list)
    matches = defaultdict(list)
    equal_axes = set()
    for t, digits_list in possible.items():
        if not digits_list:
            continue
        pair = comparison(shapes[t][0])
        require(all(comparison(e) == pair for e in shapes[t]), 'mixed geometry')
        for digits in digits_list:
            for k, b in enumerate(bands(), 1):
                window = candidate(pair, b, digits)
                if window is None:
                    continue
                grid = b.grid
                if grid.x == grid.z:
                    equal_axes.add((t, digits))
                v = slopes(pair, grid)
                meta = dict(geometry=t, band=k, digits=digits)
                group = defaultdict(list)
                steps = list(pieces(v, window, digits))
                for part, result in steps:
                    d = part.sample
                    require(window.contains(d), 'outside candidate span')
                    require(not result.ties or part.lo == part.hi, 'tie away from an endpoint')
                    require(all(result.values[i] % 2 == 0 for i in result.ties), 'odd tie')
                    other = reported(tuple(-s for s in v), d, digits)
                    require(other.ties == result.ties and
                            other.values == tuple(-n for n in result.values), 'asymmetric reversal')
                    tables['events'].append(dict(**meta, **span_fields(part), ties=vector(result.ties),
                        **readings(result.values), matched=int(result.matched)))
                    if result.matched:
                        group[result.values[:2]].append(part)
                ids = []
                for codes, parts in group.items():
                    for hit in union(parts):
                        d = hit.sample
                        r = reported(v, d, digits)
                        require(r.matched and r.values[:2] == codes, 'wrong match')
                        n = len(tables['windows'])+1
                        tables['windows'].append(dict(window=n, **meta, **span_fields(hit),
                            facing=codes[0], far=codes[1], **length('sample', d),
                            **phase_fields(grid.x, d, 'x'), **phase_fields(grid.z, d, 'z')))
                        ids.append(n)
                        ranges[t, digits].append(hit)
                matches[t, digits].extend(ids)
                a = grid.movement(pair.i, pair.j)
                c = grid.movement(pair.k, pair.l)
                tables['candidates'].append(dict(**meta, **span_fields(window),
                    x_minus=grid.x.negative, x_plus=grid.x.positive,
                    z_minus=grid.z.negative, z_plus=grid.z.positive,
                    steps_a=vector(a), steps_b=vector(c), pieces=len(steps), windows=vector(ids)))
    require(not equal_axes, 'unexpected shared phase candidate')
    return matches, ranges, equal_axes


def counts(items, prefix):
    return {prefix+'orders': len(items), prefix+'comparisons': len({(e.alert, e.accurate) for e in items})}


def summarize(entries, possible, matches, ranges, equal_axes, tables):
    for e in entries:
        for digits in possible[e.geometry]:
            ids = matches[e.geometry, digits]
            require(ids or not ranges[e.geometry, digits], 'window join')
            tables['orders'].append(dict(**records(e), **ends(e.model), products=vector(e.products),
                digits=digits, matched=int(bool(ids)), windows=vector(ids)))
    for p, site, mode, group in groups(entries):
        pool = [e for e in group if mode == 'position' or e.link is not None]
        for digits in DIGITS:
            meta = dict(problem=p, case=site[0], width_mm=site[1], measurement=mode, digits=digits)
            eligible = [e for e in pool if digits in possible[e.geometry]]
            hits = [e for e in eligible if matches[e.geometry, digits]]
            spans = {s for e in hits for s in ranges[e.geometry, digits]}
            blocks = union(spans)
            for n, s in enumerate(blocks, 1):
                active = [e for e in hits if any(t.contains(s.sample) for t in ranges[e.geometry, digits])]
                require(active, 'union lost an interior point')
                tables['ranges'].append(dict(**meta, block=n, **span_fields(s), **length('sample', s.sample),
                    **counts(active, 'sample_'), example_order=active[0].number))
            status = 'match' if hits else ('separated' if pool else 'no link')
            tables['summary'].append(dict(**meta, status=status, **counts(group, 'all_'),
                **counts(pool, 'eligible_'), **counts(eligible, 'candidate_'), **counts(hits, 'matched_'),
                maps=len({e.site for e in hits}), windows=len({m for e in hits for m in matches[e.geometry, digits]}),
                blocks=len(blocks), **length('first', blocks[0].lo if blocks else None),
                attained=int(blocks[0].left) if blocks else None,
                equal_phase_orders=sum((e.geometry, digits) in equal_axes for e in hits)))


def wide(entries, tables):
    e, = [entry for entry in entries if entry.number == 22246]
    pair = comparison(e)
    require(pair == (13, 17, 23, 12) and e.link, 'changed Wide order')
    examples = [
        ('half', '0.5', '0', '0'),
        ('close', '0.501', '0.2495', '0.2515'),
        ('first', '0.54', '0.23', '0.31'),
        ('zero', '0.54', '0', '0'),
        ('middle', '0.615', '0.1925', '0.4225'),
        ('last', '0.692', '0', '0.5'),
        ('three_quarters', '0.75', '0', '0.5'),
        ('unit', '1', '0', '0')]
    for name, u, h, w in examples:
        d, x, z = map(rational, map(F, (u, h, w)))
        grid = axes(d, x)[0], axes(d, z)[0]
        k, = [n for n, b in enumerate(bands(), 1) if grid == (b.grid.x, b.grid.z)]
        speed = slopes(pair, bands()[k-1].grid)
        for digits in DIGITS:
            r = reported(speed, d, digits)
            values = {}
            for key, v in zip(('f_a', 'b_a', 'f_b', 'b_b'), speed, strict=True):
                values.update(length(key, multiply(d, v)))
            tables['wide'].append(dict(example=name, delta=u, x_phase=h, z_phase=w, band=k,
                digits=digits, **values, **readings(r.values), matched=int(r.matched)))


def build(entries, shapes, possible):
    tables = defaultdict(list)
    summarize(entries, possible, *analyze(tables, shapes, possible), tables)
    wide(entries, tables)
    inventory = dict(events=284, candidates=42, windows=44, orders=96, ranges=78, summary=88, wide=16)
    require({k: len(v) for k, v in tables.items()} == inventory, 'changed inventory')
    return tables


def run(folder: Path):
    tables = build(*recover())
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'), data)
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
