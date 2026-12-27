"""R413. All hidden grid conflicts and disjoint sets with matching covers."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_anchors import REFERENCES, reference
from .ring_arrows import arrows
from .ring_components import choices
from .ring_frontier_check import records
from .ring_hidden import EXAMPLE, GRIDS, PATTERNS, READOUTS, agreements, grid_pairs, name
from .ring_hidden_inputs import comparison, groups, recover
from .ring_movements_check import vector
from .ring_order import matching, numbers
from .ring_radius import require
from .ring_thresholds import write_csv
from .ring_vertical import FINE
from .ring_vertical_check import counts


def grids(tables):
    for label, g in GRIDS.items():
        d = EXAMPLE
        require(name(g, d) == label, 'grid identity')
        phases = {}
        for axis, q in zip(('x','z'), (g.x, g.z), strict=True):
            lo, hi = q.arc(d)
            phases.update({axis+'_lower': lo, axis+'_upper': hi, axis+'_phase': q.sample(d)})
            require(choices(d, q.sample(d)) == [q], 'invalid phase')
        tables['grids'].append(dict(grid=label, delta=d, x_minus=g.x.negative, x_plus=g.x.positive,
            z_minus=g.z.negative, z_plus=g.z.positive, **phases))


def tests(pair, a, b, d, ref):
    hits = agreements(pair, a, b, d, 'pairs', ref)
    require(('full' in hits) == ('projected' in hits), 'exact projection control')
    require('full' not in hits or 'vertical' in hits, 'vertical implication')
    require('vertical' not in hits or 'maximum' in hits, 'maximum implication')
    require('maximum' not in hits or 'answer' in hits, 'interpretation implication')
    if a == b:
        require(not hits, 'R412 shared grid')
    return hits


def scenarios(tables, entries, signs):
    """Every cell product for each geometry, including all the exclusions."""
    cases = {}
    for e in entries:
        if not signs[e.geometry]:
            continue
        require(e.model.problem == 'pairs', 'unexpected original')
        pair = comparison(e)
        require(cases.setdefault(e.geometry, pair) == pair, 'geometry identity')
    options = defaultdict(list)
    for geometry, pair in sorted(cases.items()):
        for u, v in product(GRIDS, repeat=2):
            a, b = GRIDS[u], GRIDS[v]
            first, second = a.movement(pair.i, pair.j), b.movement(pair.k, pair.l)
            info = dict(scenario=len(tables['scenarios'])+1, geometry=geometry,
                        start_a=pair.i, end_a=pair.j, start_b=pair.k, end_b=pair.l,
                        grid_a=u, grid_b=v, steps_a=vector(first), steps_b=vector(second))
            for ref in REFERENCES:
                valid = tests(pair, a, b, EXAMPLE, ref)
                info[ref] = vector(valid)
                for field in valid:
                    options[geometry, ref, field].append(info['scenario'])
            tables['scenarios'].append(info)
    return options, cases


def certificate(found):
    """A disjoint lower bound and a vertex cover proving it cannot be exceeded."""
    by_pair = {}
    for e in found:
        key = e.alert, e.accurate
        by_pair[key] = min(e.number, by_pair.get(key, e.number))
    edges = defaultdict(list)
    for i, j in sorted(by_pair):
        edges[i].append(j)
    match, (left, right) = matching(edges)
    return dict(disjoint=len(match), matching=numbers(by_pair[i,j] for i,j in match.items()),
                cover_alert=numbers(left), cover_accurate=numbers(right))


def summarize(tables, entries, signs, options, previous):
    old = {(r['problem'], r['case'], r['width_mm'], r['measurement'], r['reference']): r
           for r in previous if r['report'] == 'three'}
    scenarios_by_id = {r['scenario']: r for r in tables['scenarios']}
    for p, site, mode, group in groups(entries):
        eligible = [e for e in group if mode == 'position' or e.link is not None]
        same = [e for e in eligible if signs[e.geometry]]
        for ref, field in product(REFERENCES, READOUTS):
            prior = old[p, *site, mode, ref]
            require(len(eligible) == prior['eligible_orders'] and len(same) == prior['signs_orders'],
                    'R412 eligibility')
            found = []
            samples = defaultdict(set)
            for e in same:
                ids = options[e.geometry, ref, field]
                if not ids:
                    continue
                found.append(e)
                seen = set()
                for idx in ids:
                    r = scenarios_by_id[idx]
                    u, v = r['grid_a'], r['grid_b']
                    samples['any'].add(e)
                    samples[u[1]+v[1]].add(e)
                    if u[0] == v[0]:
                        samples['shared_x'].add(e)
                    if u[1] == v[1]:
                        samples['shared_z'].add(e)
                    if u == 'AA':
                        samples['zero_a'].add(e)
                    if v == 'AA':
                        samples['zero_b'].add(e)
                    if u == v:
                        samples['shared'].add(e)
                    seen.add((u, v))
                if site[0]=='all' and mode=='position':
                    tables['conflicts'].append(dict(**records(e), products=vector(e.products),
                        reference=ref, readout=field, scenarios=vector(ids), grids=len(seen),
                        x_pairs=vector(sorted({u[0]+v[0] for u,v in seen})),
                        z_pairs=vector(sorted({u[1]+v[1] for u,v in seen}))))
            require(not samples['shared'] and len(found) == len(samples['any']), 'grid control')
            info = dict(problem=p, case=site[0], width_mm=site[1], measurement=mode, reference=ref, readout=field)
            tables['summary'].append(dict(**info, **counts(eligible, 'eligible_'), **counts(same, 'signs_'),
                **counts(found), maps=len({e.site for e in found}), **certificate(found),
                alerts=len({e.alert for e in found}), accurate=len({e.accurate for e in found}),
                shared=len(samples['shared']), shared_x=len(samples['shared_x']),
                shared_z=len(samples['shared_z']), zero_a=len(samples['zero_a']), zero_b=len(samples['zero_b']),
                status='no link' if not eligible else 'match' if found else 'separated',
                limit=(FINE if found else 1) if eligible else None,
                example_order=min((e.number for e in found), default=None)))
            if site[0] == 'all' and p == 'pairs':
                for a, b in product(PATTERNS, repeat=2):
                    subset = samples[a+b]
                    tables['offsets'].append(dict(measurement=mode, reference=ref, readout=field,
                        z_a=a, z_b=b, **counts(subset), **certificate(subset),
                        example_order=min((e.number for e in subset), default=None)))


def controls(tables, cases):
    baseline = {(r['geometry'],r['grid_a'],r['grid_b']): r for r in tables['scenarios']}
    eps = F(1, 10**18)
    for d in (F(3, 10**20), F(1, 24), F(1, 2), FINE, FINE+eps,
              F(7, 10), F(3, 4), EXAMPLE, 1-eps, F(1)):
        pairs = grid_pairs(d)
        for geometry, pair in sorted(cases.items()):
            hit_counts = defaultdict(int)
            for a, b in pairs:
                sample = baseline.get((geometry, name(a,d), name(b,d)))
                for ref in REFERENCES:
                    actual = tests(pair, a, b, d, ref)
                    require(vector(actual) == (sample[ref] if sample else ''), 'spacing control')
                    if ref == 'none':
                        for field in actual:
                            hit_counts[field] += 1
            tables['controls'].append(dict(delta=d, geometry=geometry, grid_pairs=len(pairs),
                shared=sum(a==b for a,b in pairs), **{field:hit_counts[field] for field in READOUTS}))


def narrow(tables):
    for r in tables['scenarios']:
        if r['geometry'] != 1425 or r['grid_a'][0] != 'A' or r['grid_b'][0] != 'A':
            continue
        a, b = GRIDS[r['grid_a']], GRIDS[r['grid_b']]
        tables['narrow'].append(dict(scenario=r['scenario'], delta=EXAMPLE,
            z_a=a.z.sample(EXAMPLE), z_b=b.z.sample(EXAMPLE),
            steps_a=r['steps_a'], steps_b=r['steps_b'],
            same_reference=vector(s for s in REFERENCES if reference(a.z, s)==reference(b.z, s)),
            same_maximum=int('maximum' in r['none']), same_full=int('full' in r['none']),
            same_projected=int('projected' in r['none'])))


def build(entries, signs, previous):
    tables = defaultdict(list)
    for e in entries:
        require(signs[e.geometry] == arrows(comparison(e)).agrees(15), 'direction filter')
    grids(tables)
    options, cases = scenarios(tables, entries, signs)
    summarize(tables, entries, signs, options, previous)
    controls(tables, cases)
    narrow(tables)
    require({k: len(v) for k, v in tables.items()} == dict(grids=9, scenarios=567, summary=1100,
            conflicts=692, offsets=450, controls=70, narrow=9), "R413 table inventory")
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
