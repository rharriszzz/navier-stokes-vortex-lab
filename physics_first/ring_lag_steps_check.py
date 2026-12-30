"""R432. Make the calibration regions, joint witnesses and order certificates."""
import argparse
from collections import defaultdict
from pathlib import Path

from .ring_gaps_check import circulation
from .ring_lag_check import group_counts
from .ring_lag_edges import category, offsets, wrap
from .ring_lag_edges_check import constructions, span
from .ring_lag_report_check import by_map, costs, masks_as_fields
from .ring_lag_report_regions import narrow
from .ring_lag_steps import H, SQUARE, calibrate, readings, realize
from .ring_lag_steps_audit import COUNTS, Target, compare, evaluate
from .ring_lag_steps_cases import A, B, exact, scenarios
from .ring_lag_steps_inputs import recover
from .ring_movements_check import vector
from .ring_radius import require
from .ring_signs_check import inventory
from .ring_thresholds import write_csv

SCOPE = ('problem', 'case', 'width_mm', 'measurement', 'horizontal')


def scope(row):
    return tuple(row[k] for k in SCOPE)


def certificates(tables, inputs, previous):
    """Recompute both bounds on disjoint counts. Index all 88 scopes by order lists."""
    orders, pairs, summary, baseline = inputs
    inventory(tables, orders, pairs)
    circulation(tables, orders)
    for name in ('geometry', 'circulation'):
        require(tables[name] == previous[name], 'R431 '+name)
    pools = dict(hidden=set(pairs), known={o['geometry'] for o in orders if o['known_x']},
                 signed={o['geometry'] for o in orders if o['circulation_link']})
    profiles, patterns = {}, {}
    for r in previous['profiles']:
        masks = tuple(tuple(map(int, r[k].split())) for k in COUNTS)
        profiles[r['direction'], masks] = r['profile']
        pattern = patterns.setdefault(masks, len(patterns)+1)
        tables['profiles'].append(dict(profile=r['profile'], direction=r['direction'],
                                       pattern=pattern, **masks_as_fields(masks)))
    lists = {m for masks in patterns for m in masks}
    require((len(profiles), len(patterns), len(lists)) == (189, 102, 38), 'profile inventory')
    working = defaultdict(list)
    group_counts(working, orders, summary, lists, baseline)
    valid = {vector(m) for m in lists}
    require(working['groups'] == [r for r in previous['groups'] if r['geometries'] in valid],
            'R431 matching or cover')
    ids = {}
    for i, row in enumerate(working['groups'], 1):
        key = scope(row)
        ids[key, row['geometries']] = i
        problem, site, width, measurement, horizontal = key
        chosen = set(map(int, row['geometries'].split()))
        order_ids = [o['number'] for o in orders if o['problem'] == problem
                     and (site == 'all' or (o['case'], o['width_mm']) == (site, width))
                     and (measurement == 'position' or o['circulation_link'])
                     and (horizontal == 'hidden' or o['known_x']) and o['geometry'] in chosen]
        require(len(order_ids) == row['orders'] == row['comparisons'], 'order count')
        tables['groups'].append(dict(id=i, **row, order_ids=vector(order_ids)))
    by_map(working, profiles)
    require(working['by_map'] == previous['by_map'], 'R431 minima')
    seen = {}
    for r in working['by_map']:
        record = tables['profiles'][r['profile']-1]
        tags = {'group_'+k: ids[scope(r), record[k]] for k in COUNTS}
        row = dict(pattern=record['pattern'], **{k: v for k, v in r.items() if k != 'profile'}, **tags)
        key = row['pattern'], scope(r)
        if key in seen:
            require(seen[key] == row, 'profile with unequal minima')
        else:
            seen[key] = row
            tables['by_map'].append(row)
    require(len(ids) == 38*88 and len(seen) == 102*88, 'scope coverage')
    return profiles, pools


def fields(target, masks, profiles, pools):
    profile = profiles[target.direction, masks] if masks is not None else None
    return dict(profile=profile, **masks_as_fields(masks), **costs(masks, pools))


def controls(tables, previous, profiles, pools):
    """Pin the old edges, then remove all observations and recover the old square."""
    grids = {}
    for i, r in enumerate(previous['minimum'], 1):
        t = Target(*(r[k] for k in ('a', 'b', 'nu', 'direction', 'ell', 'eta')))
        m, p = r['minus'], r['plus']
        history = [exact(x, category(wrap(x), m, p), category(-x, m, p)) for x in (0, m, p, H)]
        audit = evaluate(calibrate(history, edges=(m, p)), t)
        require(len(audit.zones) == len(audit.pieces) == 1 and audit.pieces[0].zone.point() == (m, p),
                'known-edge limit')
        require(realize(history, m, p) == tuple((x, x) for x in (0, m, p, H)), 'exact steps')
        data = fields(t, audit.union, profiles, pools)
        require(all(data[k] == r[k] for k in ('profile', *pools))
                and int(audit.joint is not None) == r['feasible'], 'R431 control')
        tables['known'].append(dict(row=i, grid=r['grid'], report=r['report'], minus=m, plus=p,
                                    feasible=r['feasible'], **data))
        require(grids.setdefault(r['grid'], t) == t, 'grid number')
    old = defaultdict(list)
    for r in previous['edges']:
        old[r['grid']].append(r)
    require(len(grids) == len(old) == 231, 'edge grids')
    for i, t in grids.items():
        audit = evaluate((SQUARE,), t)
        for (z, masks), r in zip(audit.pieces, old[i], strict=True):
            data = dict(**span(z.minus, 'minus_'), **span(z.plus, 'plus_'),
                        feasible=int(masks is not None), **fields(t, masks, profiles, pools))
            require(z.order == 'free' and all(v == r[k] for k, v in data.items()), 'R431 edges')


def inputs_for(tables, label, steps, target):
    tables['cases'].append(dict(scenario=label, pairs=len(steps), a=target.a, b=target.b,
                                nu=target.nu, direction=target.direction, ell=target.ell, eta=target.eta))
    for i, step in enumerate(steps, 1):
        f, b = step.forward, step.backward
        tables['steps'].append(dict(scenario=label, pair=i, lo=step.lo, hi=step.hi,
            forward=f.direction, ell_plus=f.ell, eta_plus=f.eta,
            backward=b.direction, ell_minus=b.ell, eta_minus=b.eta))
        for side, spans in zip(('plus', 'minus', 'common'), readings(step), strict=True):
            for j, s in enumerate(spans, 1):
                tables['windows'].append(dict(scenario=label, pair=i, side=side, part=j, **span(s)))


def zone_fields(z):
    return dict(**span(z.minus, 'minus_'), **span(z.plus, 'plus_'), relation=z.order)


def record(tables, meta, point, masks, steps, pairs, shared):
    """Construct every matched geometry at one actual pair in the indicated region."""
    a, b, v, m, p, d, ell, eta = point
    if meta['mode'] in ('paired', 'separate'):
        answers = realize(steps, m, p, separate=meta['mode'] == 'separate')
        for i, (step, (x, y)) in enumerate(zip(steps, answers, strict=True), 1):
            tables['assignments'].append(dict(**meta, pair=i, minus=m, plus=p,
                x_plus=x, x_minus=y, lag_plus=wrap(x), lag_minus=-y,
                error_plus=abs(wrap(x-step.forward.ell)), error_minus=abs(wrap(-y-step.backward.ell))))
    allowed = offsets(v, m, p, d, ell, eta)
    require(bool(allowed) == (masks is not None), 'target feasibility')
    for i, s in enumerate(allowed, 1):
        tables['offsets'].append(dict(**meta, part=i, **span(s)))
    if (a, b, v) in (A, B):
        case = 'A' if (a, b, v) == A else 'B'
        expected = tuple(1425 in x for x in masks) if masks is not None else None
        require(narrow(case, allowed) == expected, 'Narrow short test')
    if masks is not None:
        # As in R431 use a single witness table for every choice and report.
        constructions(tables, point, pairs, masks, allowed, shared, 'profile', meta)


def compare_cases(tables, pairs, profiles, pools):
    shared = {}
    for label, steps, target in scenarios():
        inputs_for(tables, label, steps, target)
        outputs = compare(steps, target)
        for mode, audit in outputs.items():
            ref = dict(scenario=label, mode=mode)
            for i, zone in enumerate(audit.zones, 1):
                tables['bands'].append(dict(**ref, band=i, **zone_fields(zone)))
            values = {k: set() for k in pools}
            for j, (zone, masks) in enumerate(audit.pieces, 1):
                m, p = zone.point()
                band, = [i for i, z in enumerate(audit.zones, 1) if z.admits(m, p)]
                data = fields(target, masks, profiles, pools)
                if masks is not None:
                    for k in pools:
                        values[k].add(data[k])
                meta = dict(**ref, piece=j)
                tables['pieces'].append(dict(**meta, band=band, **zone_fields(zone),
                    minus=m, plus=p, feasible=int(masks is not None), **data))
                record(tables, meta, target.at(m, p), masks, steps, pairs, shared)
            m, p = audit.joint if audit.joint is not None else (None, None)
            data = fields(target, audit.union, profiles, pools)
            for k in pools:
                choices = [c for c in ('0', '1', '2', '4', 'fail') if c in values[k]]
                require(data[k] == (choices[-1] if choices else None), 'worst cost')
                data[k+'_costs'] = vector(choices)
            tables['summary'].append(dict(**ref, bands=len(audit.zones), pieces=len(audit.pieces),
                feasible_pieces=sum(r.masks is not None for r in audit.pieces),
                state=audit.state, minus=m, plus=p, **data))
            if audit.joint is not None:
                record(tables, dict(**ref, piece=0), target.at(m, p), audit.union, steps, pairs, shared)
    require(len({r['scenario'] for r in tables['cases']}) == len(tables['cases']) == 51,
            'calibration example inventory')


def build(inputs, earlier):
    tables = defaultdict(list)
    profiles, pools = certificates(tables, inputs, earlier)
    controls(tables, earlier, profiles, pools)
    compare_cases(tables, inputs[1], profiles, pools)
    return tables


def run(folder: Path):
    tables = build(*recover())
    folder.mkdir()
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)
        print(name, len(records))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
