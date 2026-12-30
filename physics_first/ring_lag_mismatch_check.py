"""R433. Build threshold tables and actual step, mark and order certificates."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

from .ring_lag_edges import offsets, wrap
from .ring_lag_edges_check import constructions, span
from .ring_lag_mismatch import H, ZERO, realize
from .ring_lag_mismatch_audit import COUNTS, compare, first, sweep, thresholds
from .ring_lag_mismatch_cases import A, B, scenarios
from .ring_lag_mismatch_inputs import recover
from .ring_lag_report import contains
from .ring_lag_report_check import costs, masks_as_fields
from .ring_lag_report_regions import narrow
from .ring_lag_steps_check import SCOPE, inputs_for, scope
from .ring_movements_check import vector
from .ring_radius import require
from .ring_thresholds import write_csv


def condition(cut):
    if cut is None:
        return 'never'
    return ('>=' if cut.attained else '>')+str(cut.radius)


def axes(z):
    return dict(**span(z.minus, 'minus_'), **span(z.plus, 'plus_'))


def zone(z):
    return dict(**axes(z), mp=int(z.mp), pm=int(z.pm))


class Catalog:
    """Use the certificates reconstructed from R432, indexed by profile and scope."""

    def __init__(self, tables, orders, previous):
        self.pools = dict(hidden={o['geometry'] for o in orders},
                          known={o['geometry'] for o in orders if o['known_x']},
                          signed={o['geometry'] for o in orders if o['circulation_link']})
        self.profiles = {}
        for row in previous['profiles']:
            masks = tuple(tuple(map(int, row[key].split())) for key in COUNTS)
            self.profiles[row['direction'], masks] = row['profile'], row['pattern']
        self.groups = {}
        self.sites = {}
        for r in previous['groups']:
            key = scope(r)
            self.groups[key, r['geometries']] = r
            if key in self.sites:
                continue
            problem, name, width, measurement, horizontal = key
            select = [o for o in orders if o['problem'] == problem
                      and (name == 'all' or (o['case'], o['width_mm']) == (name, width))
                      and (measurement == 'position' or o['circulation_link'])
                      and (horizontal == 'hidden' or o['known_x'])]
            pool = tuple(sorted({o['geometry'] for o in select}))
            number = len(self.sites)+1
            self.sites[key] = number, pool, r['eligible_orders']
            tables['scopes'].append(dict(scope=number, **dict(zip(SCOPE, key, strict=True)),
                eligible_orders=r['eligible_orders'], eligible_comparisons=r['eligible_comparisons'],
                geometries=vector(pool), order_ids=vector(o['number'] for o in select)))
        self.minima = {(r['pattern'], scope(r)): r for r in previous['by_map']}
        require((len(self.profiles), len(self.sites), len(self.groups), len(self.minima))
                == (189, 88, 3344, 8976), 'R432 certificates')

    def fields(self, target, masks):
        profile, pattern = (self.profiles[target.direction, masks] if masks is not None
                            else (None, None))
        return dict(profile=profile, pattern=pattern, **masks_as_fields(masks), **costs(masks, self.pools))

    def limits(self, tables, label, target, stages, previous):
        """Every geometry and selection, including eligible orders with no survivors."""
        for r in previous['geometry']:
            onsets = thresholds(stages, (r['geometry'],))
            tables['orders'].append(dict(scenario=label, geometry=r['geometry'], known_x=r['known_x'],
                order_ids=r['order_ids'], signed_orders=r['signed_orders'], links=r['links'],
                **{k: condition(onsets[k]) for k in COUNTS}))
        for key, (number, pool, eligible) in self.sites.items():
            cuts = thresholds(stages, pool)
            values = {k: condition(cut) if eligible or k not in COUNTS else 'no link'
                      for k, cut in cuts.items()}
            tables['onsets'].append(dict(scenario=label, scope=number, **values))
            for t in stages:
                if t.union is None:
                    continue
                pattern = self.profiles[target.direction, t.union][1]
                row = self.minima[pattern, key]
                least = 'fail' if eligible else 'no link'
                for mask, (name, fields) in zip(t.union, COUNTS.items(), strict=True):
                    g = self.groups[key, vector(mask)]
                    require(g['id'] == row['group_'+name], 'R432 group lookup')
                    if not eligible:
                        require(g['status'] == 'no link', 'missing signed link')
                        continue
                    start = cuts[name]
                    hit = bool(start and start.admits((t.span.lo+t.span.hi)/2))
                    require(hit == bool(g['orders']) == (not set(mask).isdisjoint(pool)),
                            'order onset and actual group')
                    if not hit and least == 'fail':
                        least = str(len(fields))
                require(least == row['least'], 'R432 least choice')


def record(tables, ref, steps, k, point, masks, pairs, shared):
    """Read back every step and every use of the two explanations at this band."""
    a, b, nu, m, p, d, ell, eta = point
    assignments = realize(steps, m, p, k)
    for j, (s, (x, y)) in enumerate(zip(steps, assignments, strict=True), 1):
        tables['assignments'].append(dict(**ref, pair=j, minus=m, plus=p, x_plus=x, x_minus=y,
            difference=abs(x-y), lag_plus=wrap(x), lag_minus=-y, error_plus=abs(wrap(x-s.forward.ell)),
            error_minus=abs(wrap(-y-s.backward.ell))))
    allowed = offsets(nu, m, p, d, ell, eta)
    require(bool(allowed) == (masks is not None), 'target feasibility')
    for j, part in enumerate(allowed, 1):
        tables['offsets'].append(dict(**ref, part=j, **span(part)))
    if (a, b, nu) in (A, B):
        case = 'A' if (a, b, nu) == A else 'B'
        expected = tuple(1425 in q for q in masks) if masks is not None else None
        require(narrow(case, allowed) == expected, 'Narrow rule')
    if masks is not None:
        constructions(tables, point, pairs, masks, allowed, shared, 'profile', ref)


def checkpoints(label, stages):
    """All changes in reachability, their open gaps and selected worked readings."""
    cuts = sorted({ZERO, H} | {row.span.lo for row in stages})
    values = set(cuts) | {(lo+hi)/2 for lo, hi in pairwise(cuts)}
    if label in ('A-paired', 'B-paired', 'B-contradiction'):
        values.update((F(1, 10**18), F('.001'), F('.05')))
    if label in ('A-margin', 'B-margin', 'A-contact', 'B-contact'):
        values.update(map(F, ('.019', '.02', '.021', '.039', '.04', '.041')))
    if label in ('B-three-pairs', 'B-three-repeated', 'B-three-reversed'):
        values.add(F('.06'))
    if label == 'A-stages':
        values.add(F('.081'))
    return sorted(values)


def samples(tables, label, steps, target, stages, catalog, pairs, shared, old):
    for sample, k in enumerate(checkpoints(label, stages), 1):
        i, = [j for j, row in enumerate(stages, 1) if contains(row.span, k)]
        item = stages[i-1]
        ref = dict(scenario=label, sample=sample)
        checks = compare(steps, target, k)
        actual = checks['actual']
        require(tuple(sorted({p.tile for p in actual.pieces})) == item.tiles
                and actual.union == item.union, 'range and current bound')
        for j, z in enumerate(actual.zones, 1):
            tables['bands'].append(dict(**ref, band=j, **zone(z)))
        for j, (z, tile, masks) in enumerate(actual.pieces, 1):
            m, p = z.point()
            number, = [n for n, region in enumerate(actual.zones, 1) if region.admits(m, p)]
            meta = dict(**ref, piece=j)
            tables['pieces'].append(dict(**meta, band=number, tile=tile, **zone(z),
                minus=m, plus=p, feasible=int(masks is not None), **catalog.fields(target, masks)))
            record(tables, meta, steps, k, target.at(m, p), masks, pairs, shared)
        m, p = actual.joint if actual.joint is not None else (None, None)
        if actual.joint is not None:
            record(tables, dict(**ref, piece=0), steps, k, target.at(m, p), actual.union, pairs, shared)
        data = catalog.fields(target, actual.union)
        for pool in catalog.pools:
            choices = {costs(t.masks, catalog.pools)[pool] for t in actual.pieces if t.masks is not None}
            require(data[pool] == max(choices, default=None), 'least choice throughout')
            data[pool+'_costs'] = vector(sorted(choices))
        earlier = old.get((label, k))
        if earlier:
            require(earlier['state'] == actual.state and
                    all(earlier[key] == value for key, value in data.items() if key != 'pattern'),
                    'equal or independent step limit')
        tables['summary'].append(dict(**ref, kappa=k, interval=i, bands=len(actual.zones),
            pieces=len(actual.pieces), feasible_pieces=sum(t.masks is not None for t in actual.pieces),
            state=actual.state, minus=m, plus=p, **data))
        for mode in ('bounds', 'closed'):
            relaxed = checks[mode]
            extra = {t.masks for t in relaxed.pieces}-{t.masks for t in actual.pieces}
            tables['controls'].append(dict(**ref, mode=mode, state=relaxed.state, extra=len(extra),
                changed=int(relaxed.union != actual.union), **catalog.fields(target, relaxed.union)))


def build(inputs, previous):
    tables = defaultdict(list)
    orders, pairs, _, _ = inputs
    catalog = Catalog(tables, orders, previous)
    old = {(r['scenario'], k): r for r in previous['summary']
           for k, mode in ((ZERO, 'paired'), (H, 'separate')) if mode == r['mode']}
    shared = {}
    for name, steps, target in scenarios():
        inputs_for(tables, name, steps, target)
        stages = sweep(steps, target)
        for i, (box, masks) in enumerate(target.tiles(), 1):
            cut = first(stages, lambda t: i in t.tiles)
            tables['tiles'].append(dict(scenario=name, tile=i, **axes(box), onset=condition(cut),
                                        **catalog.fields(target, masks)))
        for i, row in enumerate(stages, 1):
            state = ('impossible history' if not row.tiles else
                     'impossible target' if row.union is None else 'possible')
            tables['ranges'].append(dict(scenario=name, interval=i, **span(row.span),
                tiles=vector(row.tiles), state=state, **catalog.fields(target, row.union)))
        catalog.limits(tables, name, target, stages, previous)
        samples(tables, name, steps, target, stages, catalog, pairs, shared, old)
    require(len({r['scenario'] for r in tables['cases']}) == len(tables['cases']) == 69,
            'R433 scenario inventory')
    for key in ('cases', 'steps', 'windows'):
        require(tables[key][:len(previous[key])] == previous[key], 'R432 '+key)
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
