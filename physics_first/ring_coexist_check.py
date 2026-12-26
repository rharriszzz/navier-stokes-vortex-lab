"""R398. From individually feasible circulation matches to simultaneous matches."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path

from .ring_coexist import inside, together
from .ring_coexist_inputs import inputs
from .ring_coexist_sets import families
from .ring_consistent import dot
from .ring_order import matching, numbers
from .ring_radius import require
from .ring_sides import SIDES
from .ring_thresholds import write_csv


def vector(x):
    return ' '.join(map(str, x))


@dataclass(frozen=True)
class Section:
    codes: dict
    tests: dict
    candidates: list
    complete: list


def section(meta, side, links, terms, tables):
    info = dict(**meta, side=side)
    k = SIDES.index(side)
    forms = dict(enumerate(dict.fromkeys(v.equations[k] for v in links.values()), 1))
    reverse = {a: i for i, a in forms.items()}
    ids = {i: reverse[v.equations[k]] for i, v in links.items()}
    for j, a in forms.items():
        tables['equations'].append(dict(**info, equation=j, coefficients=vector(a)))
    graph = {i: set() for i in forms}
    tests = {}
    for i, j in combinations_with_replacement(forms, 2):
        t = tests[i, j] = together(forms[i], forms[j], *terms)
        if t.solution is not None:
            if i != j:
                graph[i].add(j)
                graph[j].add(i)
        else:
            require(i != j, 'individual equation rejected')
        gap, u, v = t.exclusion or (None, None, None)
        tables['ranges'].append(dict(**info, first=i, second=j, low=t.low, high=t.high,
            possible=int(t.solution is not None), values=vector(t.solution or ()), u=u, v=v, gap=gap))
    candidates, cuts, solutions = families(forms, graph, *terms)
    for triple, (weights, gap) in cuts.items():
        tables['exclusions'].append(dict(**info, equations=vector(triple), weights=vector(weights), gap=gap))
    ordered = lambda groups: sorted(groups, key=lambda g: tuple(sorted(g)))
    ranked = ordered(candidates)
    full = [(g, solutions[g]) for g in ordered(solutions)]
    for kind, assignments in [('pairwise', [(g, None) for g in ranked]), ('joint', full)]:
        for i, (g, x) in enumerate(assignments, 1):
            if x is not None:
                require(inside(x, *terms), 'family bounds')
                for j, link in links.items():
                    a, b = link.read(side, x)
                    require((a == b) == (ids[j] in g), 'family membership')
            tables['families'].append(dict(**info, kind=kind, family=i, equations=numbers(g),
                                           values=vector(x or ())))
    return Section(ids, tests, ranked, full)


def compare(meta, links, blocks, tables):
    result = dict(checked=0, possible=0, disjoint=0, disjoint_possible=0,
                  facing_only=0, far_only=0, both=0)
    for i, link in links.items():
        tables['links'].append(dict(**meta, link=i, alert=link.alert, accurate=link.accurate,
            orientation=link.orientation, **{side: block.codes[i] for side, block in blocks.items()}))
    for i, j in combinations(links, 2):
        distinct = len({links[i].alert, links[i].accurate, links[j].alert, links[j].accurate}) == 4
        ok = {}
        for side, block in blocks.items():
            pair = tuple(sorted((block.codes[i], block.codes[j])))
            x = block.tests[pair].solution
            ok[side] = int(x is not None)
            if x is not None:
                for ref in (i, j):
                    a, b = links[ref].read(side, x)
                    require(a == b, 'joint substitution')
        together_ = int(all(ok.values()))
        tables['pairs'].append(dict(**meta, first=i, second=j, disjoint=int(distinct),
                                    **ok, possible=together_))
        result['checked'] += 1
        result['possible'] += together_
        result['disjoint'] += int(distinct)
        result['disjoint_possible'] += distinct*together_
        if not together_:
            failed = [s for s in SIDES if not ok[s]]
            result[failed[0]+'_only' if len(failed)==1 else 'both'] += 1
    require(sum(result[k] for k in ('possible','facing_only','far_only','both')) == result['checked'],
            'pair count')
    return result


def certificate(links, active):
    graph = defaultdict(list)
    for i in active:
        v = links[i]
        graph[v.alert].append(v.accurate)
    pairs, (left, right) = matching(graph)
    chosen = [i for i in active if pairs.get(links[i].alert) == links[i].accurate]
    require(len(chosen) == len(pairs), 'duplicated link')
    return dict(count=len(active), disjoint=len(pairs), links=numbers(active), matching=numbers(chosen),
                cover_alert=numbers(left), cover_accurate=numbers(right))


def bounds(meta, links, blocks, tables):
    base = certificate(links, list(links))
    result = dict(individual=base['count'], separate=base['disjoint'])
    tables['bounds'].append(dict(**meta, kind='individual', facing=None, far=None, **base))
    for mode in ('pairwise', 'joint'):
        groups = [block.complete if mode=='joint' else [(g, None) for g in block.candidates]
                  for block in blocks.values()]
        cases = []
        for (u, (a, x)), (v, (b, y)) in product(*(enumerate(g, 1) for g in groups)):
            case = dict(**meta, kind=mode, facing=u, far=v)
            active = [i for i in links if blocks['facing'].codes[i] in a and blocks['far'].codes[i] in b]
            proof = certificate(links, active)
            tables['bounds'].append(dict(**case, **proof))
            cases.append(proof)
            if mode == 'joint':
                for i in active:
                    first, second = links[i].read('facing', x)
                    left, right = links[i].read('far', y)
                    require(first == second and left == right, 'joint reading')
                    tables['readings'].append(dict(**meta, facing_family=u, far_family=v, link=i,
                        facing=first, far=left, selected=int(str(i) in proof['matching'].split())))
        result[mode+'_links'] = max(r['count'] for r in cases)
        result[mode+'_disjoint'] = max(r['disjoint'] for r in cases)
    for stat, previous in [('links', 'individual'), ('disjoint', 'separate')]:
        require(result['joint_'+stat] <= result['pairwise_'+stat] <= result[previous], 'bound order')
    return result


def run(folder):
    folder.mkdir()
    tables = defaultdict(list)
    groups = inputs()
    for (problem, site), (labels, terms) in groups.items():
        meta = dict(problem=problem, case=site[0], width_mm=site[1])
        links = dict(enumerate(labels, 1))
        blocks = {side: section(meta, side, links, terms[side], tables) for side in SIDES}
        counts = compare(meta, links, blocks, tables)
        limits = bounds(meta, links, blocks, tables)
        tables['summary'].append(dict(**meta, **counts, **limits))
    for problem in ('pairs', 'original'):
        data = [r for r in tables['summary'] if r['problem'] == problem]
        require(len(data) == 10, 'maps')
        total = {k: sum(r[k] for r in data) for k in data[0] if k not in meta}
        tables['summary'].append(dict(problem=problem, case='all', width_mm='', **total))
        print(problem, total)
    for name, records in tables.items():
        print(name, len(records))
        write_csv(folder/(name+'.csv'), records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
