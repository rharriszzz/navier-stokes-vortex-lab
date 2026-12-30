"""R434. Build the common zero comparison and its reconstruction certificates."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

from .ring_lag_edges import offsets, wrap
from .ring_lag_edges_check import constructions, span
from .ring_lag_mismatch_cases import scenarios as previous_cases
from .ring_lag_mismatch_check import Catalog, axes, condition
from .ring_lag_report import contains
from .ring_lag_report_check import costs, masks_as_fields
from .ring_lag_report_regions import minimum, narrow
from .ring_lag_steps_cases import A, B
from .ring_lag_steps_check import inputs_for
from .ring_lag_zero import H, ZERO, Pair
from .ring_lag_zero_audit import COUNTS, compare
from .ring_lag_zero_cases import scenarios
from .ring_lag_zero_constraints import M, P
from .ring_lag_zero_inputs import recover
from .ring_movements_check import vector
from .ring_radius import require
from .ring_thresholds import write_csv

VARIABLES = {(M, 0): 'm', (-M, 0): 'neg_m', (P, 0): 'p', (-P, 0): 'neg_p',
             (M, P): 'm_plus_p', (-M, -P): 'neg_m_minus_p',
             (M, -P): 'm_minus_p', (-M, P): 'p_minus_m'}


def unrestricted(tables, prior):
    """Remove all raw information. Recover the R433 tile lists at all stored bounds."""
    cases = {n: (tuple(map(Pair, steps)), t) for n, steps, t in previous_cases()}
    tiles = {(r['scenario'], r['interval']): r['tiles'] for r in prior['ranges']}
    controls = {(r['scenario'], r['sample'], r['mode']): r for r in prior['controls']}
    for row in prior['summary']:
        label, i, k = row['scenario'], row['sample'], row['kappa']
        history, target = cases[label]
        checks = compare(history, k, target)
        reached = tiles[label, row['interval']]
        for mode, analysis in checks.items():
            source = {'tight': 'bounds', 'closed': 'closed'}.get(mode)
            expected = controls[label, i, source] if source else row
            require(len(analysis.stages) == 1, 'unrestricted endpoints changed with radius')
            stage, = analysis.stages
            if not source:
                require(vector(stage.tiles) == reached, 'unrestricted R433 tiles')
            require(all(expected[key] == value for key, value in masks_as_fields(stage.union).items()),
                    'unrestricted R433 union')
            for radius in (ZERO, H):
                audit = analysis.at(radius)
                require(audit.state == expected['state'] and
                        (audit.union is None or audit.joint is not None), 'R433 attainment')
        tables['unrestricted'].append(dict(scenario=label, sample=i, kappa=k, tiles=reached,
            state=row['state'], **masks_as_fields(checks['shared'].stages[0].union)))
    require(len(cases) == 69 and len(tables['unrestricted']) == 301, 'R433 control count')


def zero_sets(tables, name, analysis, geometries):
    """Actual z projections, before the radius check. Empty sets have no rows."""
    def add(kind, indices, tile=None, geometry=None, choice=None):
        for i, s in enumerate(analysis.support(indices), 1):
            tables['zeros'].append(dict(scenario=name, kind=kind, tile=tile, geometry=geometry,
                                        choice=choice, part=i, **span(s)))

    tiles = {i: t.masks for i, t in enumerate(analysis.tiles, 1)}
    possible = {i: t for i, t in tiles.items() if t is not None}
    add('history', tiles)
    add('target', possible)
    for i in tiles:
        add('tile', (i,), tile=i)
    for n in sorted(geometries):
        for j, key in enumerate(COUNTS):
            add('match', (i for i, t in possible.items() if n in t[j]), geometry=n, choice=key)


def bounds(rows):
    fields = dict.fromkeys(VARIABLES.values())
    for i, j, value, strict in rows:
        fields[VARIABLES[i, j]] = ('<' if strict else '<=')+str(value)
    return fields


def together(local, target):
    return next((i for i, values in local.items() if values == target), None)


def per_scope(tables, ref, catalog, key, number, eligible, pool, stage, tiles):
    """Use the R432 matching and cover for *each* graph, union or local."""
    def graphs(masks):
        return tuple(catalog.groups[key, vector(m)] for m in masks)

    def column(g, field):
        return tuple(r[field] for r in g)

    combined = graphs(stage.union)
    tags = vector(column(combined, 'id'))
    data = dict(groups=tags, orders=None, disjoint=None, attainable=None, full_tiles=None,
                best_tiles=None, joint_lists=None, joint_maxima=None, least='no link', local_costs=None)
    if eligible:
        local = {i: tiles[i-1].masks for i in stage.tiles if tiles[i-1].masks is not None}
        selected = {i: graphs(m) for i, m in local.items()}
        lists = {i: column(g, 'order_ids') for i, g in selected.items()}
        match = {i: column(g, 'disjoint') for i, g in selected.items()}
        all_ids = column(combined, 'order_ids')
        disjoint = column(combined, 'disjoint')
        maximum = tuple(map(max, zip(*match.values(), strict=True)))
        require(all(a <= b for a, b in zip(maximum, disjoint, strict=True)), 'union upper bound')
        full = [next((i for i, g in lists.items() if g[j] == ids), 0) for j, ids in enumerate(all_ids)]
        best = [next(i for i, g in match.items() if g[j] == v) for j, v in enumerate(maximum)]
        least = minimum(stage.union, pool)
        choices = sorted({minimum(m, pool) for m in local.values()})
        require(least == choices[-1], 'robust cost has no witness')
        data.update(orders=vector(column(combined, 'orders')), disjoint=vector(disjoint),
                    attainable=vector(maximum), full_tiles=vector(full), best_tiles=vector(best),
                    joint_lists=together(lists, all_ids), joint_maxima=together(match, maximum),
                    least=least, local_costs=vector(choices))
    else:
        require(all(g['status'] == 'no link' for g in combined), 'missing signed link')
    tables['by_map'].append(dict(**ref, scope=number, **data))


def sweep(tables, name, analysis, catalog, earlier):
    meta = dict(scenario=name, mode=analysis.mode)
    for r in earlier['geometry']:
        starts = analysis.thresholds((r['geometry'],))
        tables['orders'].append(dict(**meta, geometry=r['geometry'], known_x=r['known_x'],
            order_ids=r['order_ids'], signed_orders=r['signed_orders'], links=r['links'],
            **{k: condition(starts[k]) for k in COUNTS}))
    for _, (number, pool, eligible) in catalog.sites.items():
        starts = analysis.thresholds(pool)
        limits = {k: condition(c) if eligible or k not in COUNTS else 'no link' for k, c in starts.items()}
        tables['onsets'].append(dict(**meta, scope=number, **limits))
    for i, row in enumerate(analysis.stages, 1):
        ref = dict(**meta, interval=i)
        state = ('impossible history' if not row.tiles else
                 'impossible target' if row.union is None else 'possible')
        joint = next((j for j in row.tiles if row.union is not None
                      and analysis.tiles[j-1].masks == row.union), None)
        tables['ranges'].append(dict(**ref, **span(row.span), tiles=vector(row.tiles),
            state=state, joint=joint, **masks_as_fields(row.union), **costs(row.union, catalog.pools)))
        if row.union is not None:
            for key, (number, pool, eligible) in catalog.sites.items():
                per_scope(tables, ref, catalog, key, number, eligible, pool, row, analysis.tiles)


def record(tables, ref, history, point, piece, geometries, shared):
    """Only the two physical models carry assignments and mark certificates."""
    a, b, nu, m, p, d, ell, eta = point
    for j, (obs, act) in enumerate(zip(history, piece.witness.steps, strict=True), 1):
        s = obs.step
        z, x, y, plus, minus = act
        tables['assignments'].append(dict(**ref, pair=j, zero=z, r_plus=plus, r_minus=minus,
            x_plus=x, x_minus=y, difference=abs(x-y), lag_plus=wrap(x), lag_minus=-y,
            error_plus=abs(wrap(x-s.forward.ell)), error_minus=abs(wrap(-y-s.backward.ell))))
    allowed = offsets(nu, m, p, d, ell, eta)
    require(bool(allowed) == (piece.masks is not None), 'feasible observed report')
    for j, part in enumerate(allowed, 1):
        tables['offsets'].append(dict(**ref, part=j, **span(part)))
    if (a, b, nu) in (A, B):
        case = 'A' if (a, b, nu) == A else 'B'
        expected = tuple(1425 in q for q in piece.masks) if piece.masks is not None else None
        require(narrow(case, allowed) == expected, 'Narrow rule')
    if piece.masks is not None:
        constructions(tables, point, geometries, piece.masks, allowed, shared, 'profile', ref)


def checkpoints(name, checks):
    cuts = {ZERO, H} | {r.span.lo for a in checks.values() for r in a.stages}
    probes = cuts | {(lo+hi)/2 for lo, hi in pairwise(sorted(cuts))}
    if name.startswith(('A-', 'B-', 'four-')):
        probes.update(map(F, ('.01', '.02', '.03', '.04')))
    if name in ('conflict', 'half-open', 'strict'):
        probes.add(min(cuts-{ZERO})/10**18)
    return sorted(probes)


def samples(tables, name, checks, geometries, shared):
    for i, rho in enumerate(checkpoints(name, checks), 1):
        for mode, analysis in checks.items():
            ref = dict(scenario=name, sample=i, mode=mode)
            here = analysis.at(rho)
            j, = (n for n, r in enumerate(analysis.stages, 1) if contains(r.span, rho))
            tables['summary'].append(dict(**ref, rho=rho, interval=j, state=here.state,
                bands=len(here.bands), pieces=len(here.pieces),
                feasible_pieces=sum(p.masks is not None for p in here.pieces),
                joint=here.joint.tile if here.joint else None, **masks_as_fields(here.union)))
            for n, rows in enumerate(here.bands, 1):
                tables['bands'].append(dict(**ref, band=n, **bounds(rows)))
            for p in here.pieces:
                meta = dict(**ref, tile=p.tile)
                tables['pieces'].append(dict(**meta, minus=p.m, plus=p.p,
                    zero=p.witness.zero if p.witness else None, feasible=int(p.masks is not None)))
                if p.witness:
                    point = analysis.target.at(p.m, p.p)
                    record(tables, meta, analysis.model.pairs, point, p, geometries, shared)


def build(inputs, earlier, prior):
    tables = defaultdict(list)
    orders, geometries, _, _ = inputs
    catalog = Catalog(tables, orders, earlier)
    require(tables['scopes'] == prior['scopes'], 'R433 scopes')
    unrestricted(tables, prior)
    shared = {}
    for name, history, k, t in scenarios():
        inputs_for(tables, name, tuple(o.step for o in history), t)
        tables['cases'][-1].update(kappa=k)
        for i, obs in enumerate(history, -len(history)):
            tables['steps'][i].update(r_plus_lo=obs.plus[0], r_plus_hi=obs.plus[1],
                                      r_minus_lo=obs.minus[0], r_minus_hi=obs.minus[1])
        checks = compare(history, k, t)
        for i, (box, masks) in enumerate(checks['shared'].tiles, 1):
            starts = {mode: condition(a.cuts[i-1]) for mode, a in checks.items()}
            tables['tiles'].append(dict(scenario=name, tile=i, **axes(box), **starts,
                feasible=int(masks is not None), **masks_as_fields(masks), **costs(masks, catalog.pools)))
        zero_sets(tables, name, checks['shared'], geometries)
        for analysis in checks.values():
            sweep(tables, name, analysis, catalog, earlier)
        samples(tables, name, checks, geometries, shared)
    require(len({r['scenario'] for r in tables['cases']}) == len(tables['cases']) == 43,
            'R434 scenario inventory')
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
