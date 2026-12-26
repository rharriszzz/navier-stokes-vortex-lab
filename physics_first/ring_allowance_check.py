"""R399. Signed circulation matches inside the accepted numerical ranges."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from . import ring_coexist_check as prior
from .ring_allowance import active, single, sweep
from .ring_coexist_check import certificate, vector
from .ring_coexist_inputs import inputs
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_order import numbers
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_sides import SIDES
from .ring_thresholds import write_csv


LEVELS = range(5)
COUNTS = ('individual', 'separate', 'joint_links', 'joint_disjoint')
JOINT = ('joint_links', 'joint_disjoint', 'disjoint_at_max_links', 'links_at_max_disjoint')


def recover():
    """Rebuild R395, R397 and all nine R398 tables before using any exclusions."""
    verify_manifest('r399', 597)
    old = defaultdict(list)
    cases = []
    for (problem, site), (labels, terms) in inputs().items():
        meta = dict(problem=problem, case=site[0], width_mm=site[1])
        links = dict(enumerate(labels, 1))
        sections = {s: prior.section(meta, s, links, terms[s], old) for s in SIDES}
        counts = prior.compare(meta, links, sections, old)
        limits = prior.bounds(meta, links, sections, old)
        old['summary'].append(dict(**meta, **counts, **limits))
        cases.append((meta, links, terms, sections, limits))
    for problem in PROBLEMS:
        data = [r for r in old['summary'] if r['problem'] == problem]
        require(len(data) == 10, 'map count')
        total = {k: sum(r[k] for r in data) for k in data[0] if k not in ('problem', 'case', 'width_mm')}
        old['summary'].append(dict(problem=problem, case='all', width_mm='', **total))
    require(len(old) == 9, 'R398 inventory')
    for name, results in old.items():
        for row, saved in zip(results, rows(398, name), strict=True):
            fields = {k: '' if v is None else str(v) for k, v in row.items()}
            require(fields == saved, 'R398 '+name)
    return cases


def section(meta, side, links, terms, previous, tables):
    """Cover every smaller range by starting with the full R398 assignment sets."""
    codes = previous.codes
    forms = {codes[i]: link.equations[SIDES.index(side)] for i, link in links.items()}
    full = [g for g, x in previous.complete]
    proofs = sweep(forms, full, *terms)
    require({proofs[i-1].equations for i in active(proofs, 4)} == set(full), 'full families')
    for i, p in enumerate(proofs, 1):
        # Some intermediate subsets attain their minimum together with extra rows.
        # Only maximal sets at a given factor are used in the products.
        met = set()
        for j, link in links.items():
            a, b = link.read(side, p.limit.values)
            if a == b:
                met.add(codes[j])
        require(p.equations <= met, 'section substitution')
        tables['families'].append(dict(**meta, side=side, family=i, equations=numbers(p.equations),
            weights=vector(p.limit.weights), factor=p.limit.factor, values=vector(p.limit.values),
            met=numbers(met)))
    return proofs


def thresholds(meta, links, terms, saved, tables):
    factors = {}
    for i, link in links.items():
        first = {s: single(row, *terms[s]) for s, row in zip(SIDES, link.equations, strict=True)}
        t = factors[i] = max(first.values())
        earlier = saved[meta['problem'], link.alert, link.accurate]
        require(0 < t <= 4 and t == F(earlier['signed_factor']), 'R397 factor')
        require(earlier['signed_choice'] == link.orientation, 'R397 orientation')
        tables['thresholds'].append(dict(**meta, link=i, alert=link.alert, accurate=link.accurate,
            orientation=link.orientation, **first, factor=t))
    return factors


def simultaneous(meta, links, sections, proofs, tables):
    """Save each pair of maximal families once, at its first common factor."""
    events = sorted({p.limit.factor for bank in proofs.values() for p in bank})
    require(events[0] == 0 and events[-1] <= 4, 'factor range')
    products = {}
    for t in events:
        for i, j in product(*(active(proofs[s], t) for s in SIDES)):
            if (i, j) in products:
                continue
            left, right = proofs['facing'][i-1], proofs['far'][j-1]
            require(t == max(left.limit.factor, right.limit.factor), 'product skipped')
            x, y = left.limit.values, right.limit.values
            common = {}
            for k, link in links.items():
                a, b = link.read('facing', x)
                c, d = link.read('far', y)
                require((a == b) == (sections['facing'].codes[k] in left.equations)
                        and (c == d) == (sections['far'].codes[k] in right.equations),
                        'incomplete maximal family')
                if a == b and c == d:
                    common[k] = a, c
            cert = certificate(links, list(common))
            cell = dict(**meta, factor=t, kind='joint', facing=i, far=j, **cert)
            products[i, j] = cell
            tables['bounds'].append(cell)
            chosen = set(map(int, cert['matching'].split()))
            for k, (a, c) in common.items():
                tables['readings'].append(dict(**meta, facing_family=i, far_family=j, link=k,
                    facing=a, far=c, selected=int(k in chosen)))
    return list(products.values())


def maxima(products, t):
    """Optimize each count separately, then maximize the other subject to that optimum."""
    scores = [(v['count'], v['disjoint']) for v in products if v['factor'] <= t]
    links, disjoint_tie = max(scores)
    disjoint, links_tie = max((b, a) for a, b in scores)
    return dict(joint_links=links, joint_disjoint=disjoint, disjoint_at_max_links=disjoint_tie,
                links_at_max_disjoint=links_tie)


def compare(meta, links, terms, sections, limits, saved, tables):
    factors = thresholds(meta, links, terms, saved, tables)
    proofs = {s: section(meta, s, links, terms[s], sections[s], tables) for s in SIDES}
    products = simultaneous(meta, links, sections, proofs, tables)
    events = {t: maxima(products, t) for t in sorted({p['factor'] for p in products})}
    for t in LEVELS:
        individual = certificate(links, [i for i, v in factors.items() if v <= t])
        tables['bounds'].append(dict(**meta, factor=t, kind='individual', facing=None, far=None, **individual))
        result = dict(individual=individual['count'], separate=individual['disjoint'], **maxima(products, t))
        require(result['joint_links'] <= result['individual'] and
                result['joint_disjoint'] <= result['separate'], 'individual bound')
        if t == 0:
            require(not any(result.values()), 'central match')
        if t == 4:
            require(all(result[k] == limits[k] for k in COUNTS), 'R398 endpoints')
        tables['summary'].append(dict(**meta, factor=t, **result))
    return events


def steps(meta, changes, tables):
    """Keep every change, including a change in whether the maxima can coincide."""
    previous = None
    for t, counts in changes.items():
        if counts != previous:
            tables['steps'].append(dict(**meta, factor=t, **counts))
            if previous is not None:
                require(all(counts[k] >= previous[k] for k in JOINT[:2]), 'decreasing maximum')
            previous = counts


def totals(problem, maps, tables):
    meta = dict(problem=problem, case='all', width_mm='')
    jumps = {}
    for t in sorted(set().union(*maps)):
        current = [m[max(s for s in m if s <= t)] for m in maps]
        jumps[t] = {k: sum(v[k] for v in current) for k in JOINT}
    steps(meta, jumps, tables)
    for t in LEVELS:
        data = [r for r in tables['summary'] if r['problem'] == problem and r['factor'] == t]
        require(len(data) == 10, 'incomplete sum')
        total = {k: sum(r[k] for r in data) for k in (*COUNTS[:2], *JOINT)}
        require(jumps[max(s for s in jumps if s <= t)] == {k: total[k] for k in JOINT}, 'event sum')
        tables['summary'].append(dict(**meta, factor=t, **total))
        print(problem, t, total)


def with_percent(row):
    """Provide a readable percentage alongside the exact factor used in every test."""
    if 'factor' not in row:
        return row
    value = round(row['factor'] * 25 * 10**9)
    whole, digits = divmod(value, 10**9)
    return {**row, 'percent': f'{whole}.{digits:09d}'}


def run(folder):
    tables = defaultdict(list)
    cases = recover()
    saved = {(r['problem'], int(r['alert']), int(r['accurate'])): r for r in rows(397, 'links')
             if int(r['signed'])}
    maps = defaultdict(list)
    for case in cases:
        meta = case[0]
        changes = compare(*case, saved, tables)
        steps(meta, changes, tables)
        maps[meta['problem']].append(changes)
    for problem in PROBLEMS:
        totals(problem, maps[problem], tables)
    folder.mkdir()
    for name, records in tables.items():
        print(name, len(records))
        write_csv(folder/(name+'.csv'), [with_percent(r) for r in records])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
