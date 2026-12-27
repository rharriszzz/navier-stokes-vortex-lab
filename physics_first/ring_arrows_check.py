"""R410. Signed arrow subsets on both sides, with and without movement sizes."""
import argparse
from collections import defaultdict
from pathlib import Path

from .ring_arrows import (ALL, MASKS, READOUTS, arrows, label, matching_masks, minimal, one_less,
                          same_directions, signs)
from .ring_arrows_inputs import comparison, groups, recover
from .ring_clearance import UNIT, bands
from .ring_flight_check import rows
from .ring_frontier_check import records
from .ring_movements_check import vector
from .ring_radius import require
from .ring_thresholds import write_csv


def geometry(entries, tables):
    require(len(bands()) == 300 and all(same_directions(b.grid) for b in bands()),
            'sign changed under coordinate recording')
    shapes = {}
    for e in entries:
        p = comparison(e)
        require(shapes.setdefault(e.geometry, p) == p, 'inconsistent geometry')
    require(list(shapes) == list(range(1, 3291)), 'geometry inventory')
    for t, p in shapes.items():
        v = arrows(p)
        a, b = UNIT.movement(p.i, p.j), UNIT.movement(p.k, p.l)
        tables['geometry'].append(dict(geometry=t, start_a=p.i, end_a=p.j, start_b=p.k, end_b=p.l,
            movement_a=vector(a), movement_b=vector(b), signs_a=vector(v.a), signs_b=vector(v.b),
            different=v.different, fields=label(v.different), agrees=vector(matching_masks(v.different))))
    return {t: arrows(p).different for t, p in shapes.items()}


def counts(items):
    return dict(orders=len(items), comparisons=len({(e.alert, e.accurate) for e in items}),
                alerts=len({e.alert for e in items}), accurate=len({e.accurate for e in items}),
                maps=len({e.site for e in items}))


def consider(meta, readout, eligible, active, diff, hits, tables):
    """Aggregate the records a warning could confuse for each selection."""
    meta = dict(**meta, readout=readout)
    pool = {mask: [] for mask in MASKS}
    for e in active:
        for mask in matching_masks(diff[e.geometry]):
            pool[mask].append(e)
    good = {m for m in MASKS if not pool[m]} if eligible else set()
    sufficient = minimal(good)
    require(all((m in good) == any(m & s == s for s in sufficient) for m in MASKS),
            'incomplete family of minimal selections')
    for m, found in pool.items():
        example = found[0].number if found else None
        tables['summary'].append(dict(**meta, mask=m, keep=label(m), **counts(found),
            status='match' if found else ('separated' if eligible else 'no link'),
            minimal=int(m in sufficient), example_order=example))
        if m in sufficient:
            for missing, smaller in one_less(m):
                w = pool[smaller][0]
                require(missing in label(diff[w.geometry]).split(), 'redundant direction')
                tables['removals'].append(dict(**meta, mask=m, removed=missing, smaller=smaller,
                    **records_for(w, diff), windows=vector(hits[w.number]) if readout == 'tenths' else ''))
    outcome = 'separated' if good else ('insufficient' if eligible else 'no link')
    tables['minimal'].append(dict(**meta, eligible_orders=len(eligible), status=outcome,
        no_signs=len(active), all_signs=len(pool[ALL]), sufficient=len(good),
        smallest=min((m.bit_count() for m in sufficient), default=None), minimal=vector(sufficient),
        example_order=pool[ALL][0].number if pool[ALL] else None))


def records_for(e, diff):
    return dict(example_order=e.number, geometry=e.geometry, different=diff[e.geometry],
                circulation_link=e.link, products=vector(e.products))


def summarize(entries, hits, diff, earlier, tables):
    prior = {(r['problem'], r['case'], r['width_mm'], r['measurement'], r['digits']): r
             for r in earlier}
    for p, site, mode, group in groups(entries):
        meta = dict(problem=p, case=site[0], width_mm=site[1], measurement=mode)
        eligible = [e for e in group if mode == 'position' or e.link is not None]
        for i, readout in enumerate(READOUTS):
            active = eligible
            if i:
                active = [e for e in eligible if e.number in hits] if i == 1 else []
                r = prior[p, *site, mode, i]
                require(len(eligible) == r['eligible_orders'] and len(active) == r['matched_orders']
                        and counts(active)['comparisons'] == r['matched_comparisons'], 'R409 controls')
            consider(meta, readout, eligible, active, diff, hits, tables)


def details(entries, hits, windows, diff, tables):
    """Keep every all-sign collision and every order that the tenths display can hide."""
    assigned = {(r['case'], r['width_mm'], int(r['index'])): r
                for r in rows(387, 'assignments') if r['model'] == 'paired'}
    book = bands()
    for e in entries:
        n, t = e.number, e.geometry
        masks = matching_masks(diff[t])
        ids = hits.get(n, ())
        if diff[t] and not ids:
            continue
        pair = comparison(e)
        for wid in ids:
            grid = book[windows[wid]['band']-1].grid
            v = arrows(pair)
            require(signs(grid.movement(pair.i, pair.j)) == v.a and
                    signs(grid.movement(pair.k, pair.l)) == v.b, 'display changed signs')
        info = {}
        for name, index in zip(('start_a', 'end_a', 'start_b', 'end_b'), pair, strict=True):
            source = assigned[*e.site, index]
            info[name] = index
            for key in ('slowing', 'pct', 'decision'):
                info[name+'_'+key] = source[key]
        tables['examples'].append(dict(**records(e), products=vector(e.products), **info,
            different=diff[t], all_signs=int(not diff[t]), tenths=int(bool(ids)),
            agrees=vector(masks), windows=vector(ids)))


def build(entries, hits, windows, earlier):
    tables = defaultdict(list)
    for mask in MASKS:
        tables['subsets'].append(dict(mask=mask, keep=label(mask), size=mask.bit_count(),
                                      drop=vector(m for _, m in one_less(mask))))
    diff = geometry(entries, tables)
    summarize(entries, hits, diff, earlier, tables)
    details(entries, hits, windows, diff, tables)
    inventory = dict(subsets=16, geometry=3290, summary=2112, minimal=132, removals=187, examples=143)
    require({k: len(v) for k, v in tables.items()} == inventory, 'changed arrow inventory')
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
