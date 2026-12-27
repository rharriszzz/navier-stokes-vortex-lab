"""R418. Joint bounds, evidence from direct marks, and comparison certificates."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_baseline_check import selections
from .ring_mismatch import (bounds, candidate, frontier, options, regions, routes,
                            threshold, witness)
from .ring_mismatch_inputs import recover
from .ring_movements_check import vector
from .ring_radius import require
from .ring_thresholds import write_csv
from .ring_unequal import cases
from .ring_unequal import threshold as previous_bound
from .ring_unequal_check import OPTIONS, inputs, pairs, ranges, verify


def direct(d, r, m, c, geo, proof):
    data = verify(d, r, c, geo, proof)
    for side, p in zip('ab', proof[1:], strict=True):
        diff = p.facing - p.far
        require(abs(diff) <= m, 'center mismatch')
        data['difference_' + side] = diff
    return data


def certify(tables, geometry, prior):
    ids = {}
    for i, c in enumerate(cases(), 1):
        ids[c] = i
        geos = [g for g in geometry if inputs(g, c.mode, c.kept, c.gaps) == c]
        require(vector(g['geometry'] for g in geos) == prior['cases'][i-1]['geometries'], 'case')
        paths = {}
        for rule, terms in routes(c):
            order = len(tables['paths']) + 1
            p = rule.path
            old = prior['paths'][order-1]
            require(old['case_id'] == i and old['path'] == order, 'path index')
            require(all(old[k] == v for k, v in p._asdict().items()), 'assignment')
            paths[p] = order
            tables['paths'].append(dict(path=order, case_id=i, mismatch=pairs(terms)))
        for lo, hi, x in regions(c):
            d = 1 / (1+x)
            sol, goal = frontier(c, x), candidate(c, x)
            limits = bounds(c, d)
            tested = list(options(c, x))
            require((sol is None) == (goal is None) == (limits is None), 'availability')
            require(previous_bound(c, d) == (limits.radius if limits else None), 'R417 radius')
            row = dict(case_id=i, lower=lo, upper=hi, singleton=int(lo == hi),
                       x=x, delta=d, feasible_paths=len(tested))
            for k in ('path', 'radius_c', 'radius_m', 'mismatch_c', 'mismatch_m',
                      'radius', 'mismatch', 'radius_attained', 'mismatch_attained'):
                row[k] = None
            if sol is not None:
                y, z, p = sol
                require((y(x), z(x)) == (goal[0](x), goal[1](x)), 'point bounds')
                require(lo == hi or (y, z) == goal, 'interval coefficients')
                require(all(q.radius(x) >= y(x) and q.mismatch(x) >= z(x)
                            for q in tested), 'lower certificate')
                a, b = limits
                require(witness(c, d, a, d) is None and witness(c, d, d/2, b) is None,
                        'strict boundary')
                for r, m in product(((a+d/2)/2, d/2), ((b+d)/2, d)):
                    proof = witness(c, d, r, m)
                    require(proof is not None, 'joint construction')
                    for g in geos:
                        direct(d, r, m, c, g, proof)
                row.update(path=paths[p], radius_c=y.c, radius_m=y.m, mismatch_c=z.c,
                           mismatch_m=z.m, radius=a, mismatch=b, radius_attained=0,
                           mismatch_attained=0)
            else:
                require(not tested and witness(c, d, d/2, d) is None, 'excluded case')
            tables['bounds'].append(row)
    return ids


def evaluate(tables, geometry, lookup, prior):
    # For each R417 radius interval and singleton, split the mismatch axis
    # at every remaining cutoff. Include the entire interval [0, δ].
    masks = set()
    for selection in prior['results']:
        d, r = selection['delta'], selection['radius']
        jobs = [inputs(g, selection['mode'], selection['kept'], bool(selection['gaps']))
                for g in geometry]
        first = [threshold(c, d, r) for c in jobs]
        control = []
        for g, c in zip(geometry, jobs, strict=True):
            require(witness(c, d, r, 0) is None, 'R416 common center shift')
            item = witness(c, d, r, 2*r)
            if item:
                direct(d, r, 2*r, c, g, item)
                control.append(g['geometry'])
        require(vector(control) == selection['geometries'], 'R417 full difference allowance')
        for lo, hi, m in ranges(first, 2*d):
            index = len(tables['results']) + 1
            found = []
            for g, c, q in zip(geometry, jobs, first, strict=True):
                proof = witness(c, d, r, m)
                require(bool(proof) == (q is not None and m > q), 'allowance')
                if proof:
                    found.append(g['geometry'])
                    data = direct(d, r, m, c, g, proof)
                    tables['witnesses'].append(dict(row=index, case_id=lookup[c],
                                                      geometry=g['geometry'], **data))
            masks.add(tuple(found))
            tables['results'].append(dict(row=index, prior=selection['row'],
                delta=d, mode=selection['mode'], kept=selection['kept'], gaps=selection['gaps'],
                radius=r, lower=lo, upper=hi, singleton=int(lo == hi), mismatch=m,
                geometries=vector(found)))
    return masks


def narrow(tables, geometry):
    geo, = [g for g in geometry if g['geometry'] == 1425]
    eps = F(1, 1000)
    for d, (mode, kept, gaps) in product((F(3, 4), F(4, 5), F(9, 10)), OPTIONS):
        c = inputs(geo, mode, kept, gaps)
        lim = bounds(c, d)
        radii = {F(0), d/2}
        if lim:
            radii.update((lim.radius, lim.radius + eps))
        for r in sorted(radii):
            first = threshold(c, d, r)
            checks = {F(0), 2*r, d}
            if first is not None:
                checks.update((max(F(0), first-eps), first, first+eps))
            for m in sorted(checks):
                proof = witness(c, d, r, m)
                row = dict(delta=d, mode=mode, kept=kept, gaps=int(gaps), radius=r,
                           infimum=first, mismatch=m, conflict=int(bool(proof)))
                for side, k in product('ab', ('phase', 'sf', 'sb', 'difference', 'gaps_f',
                                              'gaps_b', 'start', 'end')):
                    row[k+'_'+side] = None
                if proof:
                    row.update(direct(d, r, m, c, geo, proof))
                tables['narrow'].append(row)


def build(orders, summary, geometry, prior):
    tables = defaultdict(list)
    ids = certify(tables, geometry, prior)
    masks = evaluate(tables, geometry, ids, prior)
    selections(tables, orders, summary, masks)
    require(tables['groups'] == prior['groups'], 'surviving subsets')
    narrow(tables, geometry)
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
