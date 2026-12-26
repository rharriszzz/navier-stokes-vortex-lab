"""R400. Test projected separation alone and with signed circulation changes."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_agreement_check import index
from .ring_allowance_check import COUNTS, JOINT, maxima, recover
from .ring_coexist_check import certificate
from .ring_flight_check import rows
from .ring_grid_check import verify_manifest
from .ring_order import numbers
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_separation import compare, position_key
from .ring_separation_inputs import displacements
from .ring_sides import SIDES
from .ring_thresholds import write_csv


def levels(meta, groups, tables):
    """Group by the observable alone. A level with m and n records gives m*n links."""
    bins = defaultdict(lambda: ([], []))
    for group, name in enumerate(('alert', 'accurate')):
        for i, value in groups[name].items():
            bins[position_key(meta['problem'], value)][group].append(i)
    count = disjoint = 0
    for p, (a, b) in sorted(bins.items()):
        n, m = len(a)*len(b), min(len(a), len(b))
        count += n
        disjoint += m
        tables['levels'].append(dict(**meta, dx_um=p.x, dz_um=p.z, level_um=p.um,
            alerts=len(a), accurate=len(b), links=n, disjoint=m,
            alert_ids=numbers(a), accurate_ids=numbers(b)))
    return count, disjoint


def fields(p):
    return (p.x, p.z, p.um) if p is not None else (None, None, None)


def comparisons(meta, groups, circulation, tables):
    """Compare every opposite-group pair. Keep R398 ids and append position-only links."""
    by_pair = {(v.alert, v.accurate): k for k, v in circulation.items()}
    require(len(by_pair) == len(circulation), 'duplicate circulation link')
    links = {}
    histogram = defaultdict(list)
    next_id = len(circulation) + 1
    for (i, a), (j, b) in product(groups['alert'].items(), groups['accurate'].items()):
        k = by_pair.get((i, j))
        order = circulation[k].orientation if k is not None else None
        link = compare(meta['problem'], i, j, a, b, order)
        histogram['position', link.position_gap].append((i, j))
        if k is not None:
            histogram['circulation', link.gap].append((i, j))
        elif link.position:
            k = next_id
            next_id += 1
        else:
            continue
        links[k] = link
    require(set(links) == set(range(1, next_id)), 'missing opposite-group link')
    for k, v in sorted(links.items()):
        x, z, gap = fields(v.gap)
        tables['links'].append(dict(**meta, link=k, alert=v.alert, accurate=v.accurate,
            position_order=v.position_order, position_dx=v.position_gap.x, position_dz=v.position_gap.z,
            position_gap_um=v.position_gap.um, position_tie=int(v.position),
            orientation=v.orientation, dx_um=x, dz_um=z, gap_um=gap, combined_tie=int(v.combined)))
    for (pool, gap), pairs in sorted(histogram.items()):
        example = pairs[0]
        tables['gaps'].append(dict(**meta, pool=pool, dx_um=gap.x, dz_um=gap.z, gap_um=gap.um,
            count=len(pairs), example_alert=example[0], example_accurate=example[1]))
    return links


def products(circulation, sections):
    """Use complete R398 families. Exact positions cannot create a new circulation link."""
    banks = [enumerate(sections[s].complete, 1) for s in SIDES]
    for (i, (left, x)), (j, (right, y)) in product(*banks):
        active = []
        for k, v in circulation.items():
            a, b = v.read('facing', x)
            c, d = v.read('far', y)
            require((a == b) == (sections['facing'].codes[k] in left) and
                    (c == d) == (sections['far'].codes[k] in right), 'family substitution')
            if a == b and c == d:
                active.append(k)
        yield i, j, active


def certify(meta, links, circulation, sections, tables):
    """Give an attaining matching and a record cover for every projected graph."""
    def save(measurement, kind, active, i=None, j=None):
        proof = certificate(links, sorted(active))
        tables['bounds'].append(dict(**meta, measurement=measurement, kind=kind,
                                     facing=i, far=j, **proof))
        return proof

    position = save('position', 'fixed', [i for i, v in links.items() if v.position])
    result = dict(position=position['count'], position_disjoint=position['disjoint'])
    all_products = list(products(circulation, sections))
    for name in ('circulation', 'combined'):
        keep = set(circulation) if name == 'circulation' else {i for i, v in links.items() if v.combined}
        individual = save(name, 'individual', keep)
        covered = set()
        joint = []
        for i, j, active in all_products:
            selected = keep.intersection(active)
            covered.update(selected)
            proof = save(name, 'joint', selected, i, j)
            joint.append(dict(factor=4, **proof))
        require(covered == keep, 'link lacks simultaneous construction')
        counts = dict(individual=individual['count'], separate=individual['disjoint'], **maxima(joint, 4))
        require(counts['joint_links'] <= counts['individual'] and
                counts['joint_disjoint'] <= counts['separate'], 'joint upper bound')
        result.update({name+'_'+k: v for k, v in counts.items()})
    for k in COUNTS:
        require(result['combined_'+k] <= result['circulation_'+k], 'added a circulation match')
    require(result['combined_individual'] <= result['position'] and
            result['combined_separate'] <= result['position_disjoint'], 'added a position match')
    return result


def check_endpoints(result, endpoints):
    site = result['problem'], result['case'], result['width_mm']
    for k in (*COUNTS[:2], *JOINT):
        require(int(endpoints[*site, '0'][k]) == 0, 'nonzero central result')
        require(result['circulation_'+k] == int(endpoints[*site, '4'][k]), 'R399 full endpoint')


def run(folder: Path):
    verify_manifest('r400', 615)
    cases = recover()  # R395 readings, all R397 signs and the nine R398 tables
    endpoints = index(rows(399, 'summary'), 'problem case width_mm factor')
    thresholds = index(rows(399, 'thresholds'), 'problem case width_mm link')
    tables = defaultdict(list)
    readings = displacements(tables)
    for meta, circulation, _, sections, limits in cases:
        site = meta['problem'], meta['case'], meta['width_mm']
        groups = readings.pop(site)
        for k, v in circulation.items():
            r = thresholds.pop((*site, str(k)))
            require((int(r['alert']), int(r['accurate']), r['orientation']) ==
                    (v.alert, v.accurate, v.orientation) and 0 < F(r['factor']) <= 4, 'R399 link')
        counts = levels(meta, groups, tables)
        links = comparisons(meta, groups, circulation, tables)
        scores = certify(meta, links, circulation, sections, tables)
        require(counts == (scores['position'], scores['position_disjoint']), 'level counts')
        require(all(scores['circulation_'+k] == limits[k] for k in COUNTS), 'R398 counts')
        n, m = len(groups['alert']), len(groups['accurate'])
        result = dict(**meta, alerts=n, accurate=m, compared=n*m, **scores)
        check_endpoints(result, endpoints)
        tables['summary'].append(result)
    require(not readings and not thresholds, 'unvisited map or link')
    for problem, size in zip(PROBLEMS, (14925, 1380), strict=True):
        data = [r for r in tables['summary'] if r['problem'] == problem]
        require(len(data) == 10, 'map count')
        total = {k: sum(r[k] for r in data) for k in data[0] if k not in ('problem', 'case', 'width_mm')}
        require(total['compared'] == size, 'candidate count')
        result = dict(problem=problem, case='all', width_mm='', **total)
        check_endpoints(result, endpoints)
        tables['summary'].append(result)
        print(problem, total)
    folder.mkdir()
    for name, records in tables.items():
        print(name, len(records))
        write_csv(folder/(name+'.csv'), records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
