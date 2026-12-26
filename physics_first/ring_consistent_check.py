"""R397. Test same-map coincidences after identifying repeated numerical terms."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product
from pathlib import Path

from .ring_agreement_check import index
from .ring_ambiguity import ORIENTATIONS, allowed
from .ring_ambiguity_check import groups, key, source
from .ring_consistent import NAMES, budget, compare, dot, motion
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_order import matching, numbers
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_retrace import ASSIGNMENTS, EDGES
from .ring_sides import SIDES
from .ring_thresholds import write_csv


def banks(sites, tables):
    prefix = 'case width_mm side '
    slope = index(rows(394, 'slope_uncertainty'), prefix+'axis')
    moves = index(rows(394, 'moves'), prefix+'position')
    edges = index(rows(394, 'sections'), prefix+'first second')
    require((len(slope), len(moves), len(edges)) == (40, 80, 200), 'table lengths')
    output = {}
    for site, side in product(sites, SIDES):
        k = *site, side
        terms = []
        for axis in ('x', 'z'):
            r = slope[*k, axis]
            terms.append((-F(r['response'])/1000, F(r['full_cost'])/1000))
        for position in range(1, 5):
            r = moves[*k, str(position)]
            terms.append((F(r['remainder']), F(r['full_cost'])))
        for i, j in EDGES:
            terms.append((F(0), F(edges[*k, str(i), str(j)]['residual'])))
        centers, costs = zip(*terms, strict=True)
        for name, (x, q) in zip(NAMES, terms, strict=True):
            require(q >= 0, 'negative cost')
            tables['terms'].append(dict(case=site[0], width_mm=site[1], side=side,
                                        term=name, center=x, cost=q))
        for i, j in EDGES:
            r = edges[*k, str(i), str(j)]
            a = motion(i, j)
            require((dot(a, centers), budget(a, costs)) == (F(r['observed']), F(r['cost'])),
                    'R394 marginal center or cost')
            require(dot(a[:2], centers[:2]) == F(r['local']) and
                    budget(a[:2], costs[:2]) == F(r['local_cost']) and
                    dot(a[2:6], centers[2:6]) == F(r['remainder']) and
                    budget(a[2:6], costs[2:6]) == F(r['remainder_cost']), 'component cost')
            require(motion(j, i) == tuple(-x for x in a), 'reverse edge')
        output[k] = centers, costs
    return output


def expressions(records):
    return {i: tuple(motion(a, b) for a, b in zip(ASSIGNMENTS[int(r['first'])],
                                                ASSIGNMENTS[int(r['second'])], strict=True))
            for i, r in records.items()}


def details(pair):
    result = {}
    for side, r in zip(SIDES, pair, strict=True):
        fields = dict(difference=r.difference, separate=r.separate, cost=r.cost, slope=r.saved[0],
                      position=r.saved[1], edge=r.saved[2], gap=r.gap, multiplier=r.multiplier,
                      reading=r.reading)
        result.update({side+'_'+k: v for k, v in fields.items()})
    return result


def names(options):
    return ' '.join(name for s, name in ORIENTATIONS.items() if s in options)


def collisions(problem, records, data, tables):
    alerts, accurate = groups(records)
    forms = expressions(records)
    old = {(int(r['alert']), int(r['accurate'])): r for r in rows(396, 'contacts')
           if r['problem'] == problem and int(r['same_map'])}

    @cache
    def scalar(site, side, a, b, direction):
        return compare(a, b, direction, *data[*site, side])

    links = {}
    checked = 0
    for i, j in product(alerts, accurate):
        site = key(alerts[i])
        if site != key(accurate[j]):
            continue
        checked += 1
        choices = {}
        for signs in ORIENTATIONS:
            both = tuple(scalar(site, side, a, b, s)
                         for side, a, b, s in zip(SIDES, forms[i], forms[j], signs, strict=True))
            if all(abs(r.difference) <= 4*r.separate for r in both):
                choices[signs] = both
        if not choices:
            require((i, j) not in old, 'lost R396 orientation')
            continue
        v = old[i, j]
        require(names(choices) == v['orientations'], 'R396 orientation')
        signed = set(allowed(problem))
        require(bool(signed & choices.keys()) == bool(int(v['signed'])), 'R396 signed result')
        exact = {o for o, pair in choices.items() if all(not r.difference for r in pair)}
        require(int(bool(exact)) == int(v['absolute_center']) and
                int(bool(signed & exact)) == int(v['signed_center']), 'R396 center result')
        meta = dict(problem=problem, case=site[0], width_mm=site[1], alert=i, accurate=j)
        for o, pair in choices.items():
            tables['orientations'].append(dict(**meta, orientation=ORIENTATIONS[o],
                signed=int(o in signed), possible=int(all(r.possible for r in pair)), **details(pair)))
        keep = {o for o, pair in choices.items() if all(r.possible for r in pair)}
        require(exact <= keep, 'lost central coincidence')
        row = dict(**meta, separate=names(choices), consistent=names(keep))
        for method, options in [('absolute', set(ORIENTATIONS)), ('signed', signed)]:
            valid = choices.keys() & options
            fits = keep & options
            def margin(o):
                return max(r.gap for r in choices[o])
            def factor(o):
                return max(r.multiplier for r in choices[o])
            chosen = min((o for o in ORIENTATIONS if o in fits), key=factor, default=None)
            gap = min(map(margin, valid), default=None)
            require(bool(fits) == (gap is not None and gap <= 0), 'wrong gap')
            row.update({method+'_prior': int(bool(valid)), method: int(bool(fits)),
                        method+'_gap': gap, method+'_choice': ORIENTATIONS.get(chosen),
                        method+'_factor': factor(chosen) if chosen else None})
        tables['links'].append(row)
        links[i, j] = row
    require(old.keys() == links.keys(), 'R396 contact list')
    require(checked == (14925 if problem == 'pairs' else 1380), 'incomplete search')
    return links


def summarize(problem, site, records, links, tables):
    selected = {i: r for i, r in records.items() if site is None or key(r) == site}
    alerts, good = groups(selected)
    local = {(i, j): r for (i, j), r in links.items() if i in alerts and j in good}
    for method in ('absolute', 'signed'):
        meta = dict(problem=problem, case=site[0] if site else 'all',
                    width_mm=site[1] if site else '', method=method)
        keep = {(i, j): r for (i, j), r in local.items() if r[method]}
        prior = sum(r[method+'_prior'] for r in local.values())
        edges = {i: [] for i in alerts}
        for i, j in keep:
            edges[i].append(j)
        pairs, (left, right) = matching(edges)
        tables['summary'].append(dict(**meta, alerts=len(alerts), accurate=len(good),
            checked=sum(key(a) == key(g) for a in alerts.values() for g in good.values()),
            separate=prior, excluded=prior-len(keep), consistent=len(keep),
            alert_touched=len({i for i, j in keep}), accurate_touched=len({j for i, j in keep}),
            disjoint=len(pairs), central=sum(r[method+'_factor'] == 0 for r in keep.values()),
            boundary=sum(r[method+'_factor'] == 4 for r in keep.values())))
        tables['certificates'].append(dict(**meta,
            matching=' '.join(f'{i}/{pairs[i]}' for i in sorted(pairs)),
            cover_alert=numbers(left), cover_accurate=numbers(right)))


def run(folder):
    folder.mkdir()
    verify_manifest('r397', 557)
    tables = defaultdict(list)
    sites, inputs = source()
    data = banks(sites, tables)
    for problem in PROBLEMS:
        records = inputs[problem]
        results = collisions(problem, records, data, tables)
        for site in [*sites, None]:
            summarize(problem, site, records, results, tables)
        for r in tables['summary'][-2:]:
            print(r)
            for name in list(r)[4:]:
                require(r[name] == sum(x[name] for x in tables['summary'][-22:-2]
                                      if x['method'] == r['method']), 'sum of maps')
    for name, saved in tables.items():
        print(name, len(saved))
        write_csv(folder/(name+'.csv'), saved)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
