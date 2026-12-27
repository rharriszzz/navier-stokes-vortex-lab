"""R404. First reference shifts at each earlier spacing bound, on the same ten maps."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import pairwise, product
from pathlib import Path

from .ring_coexist_check import certificate
from .ring_contact_check import MEASUREMENTS
from .ring_movements_check import vector
from .ring_movements_inputs import limit
from .ring_order import numbers
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_registration import Contact, contact, length96
from .ring_registration_inputs import recover
from .ring_registration_joint import conflicts, witness
from .ring_reuse import length
from .ring_reuse_check import endpoints
from .ring_separation import ZERO
from .ring_thresholds import write_csv


@dataclass(frozen=True)
class Link:
    alert: int
    accurate: int
    circulation: int | None
    choices: tuple[Contact, ...]  # all orders tied at the R402 h, before choosing g

    @property
    def h12(self):
        return self.choices[0].h12

    @property
    def g96(self):
        return min(c.g96 for c in self.choices)

    def orders(self):
        return vector(c.orientation for c in self.choices if c.g96 == self.g96)


def thresholds(meta, records, links, prior, movements, tables, witnesses):
    """Compare (h,g) lexicographically. A smaller g cannot buy a larger h."""
    p = meta['problem']
    orders = ('same', 'both') if p == 'pairs' else ('same',)
    pools = {mode:{} for mode in MEASUREMENTS}
    zero = {(r['alert'], r['accurate'], r['order']):r for r in movements['orders']}
    for r, prev in zip(prior['thresholds'], movements['thresholds'], strict=True):
        i, j = r['alert'], r['accurate']
        k, sign = r['circulation_link'], r['combined_order']
        require((i, j, k, sign) == tuple(prev[key] for key in
                ('alert', 'accurate', 'circulation_link', 'combined_order')), 'changed groups or order')
        a, b = records['alert'][i], records['accurate'][j]
        options = {o:contact(p, a, b, o) for o in orders}
        h = min(c.h12 for c in options.values())
        best = tuple(c for c in options.values() if c.h12 == h)
        require(h == limit(r, 'position') and h > ZERO and
                vector(c.orientation for c in best) == r['position_orders'], 'spacing orders')
        pos = pools['position'][i,j] = Link(i, j, k, best)
        require((pos.g96 == ZERO) == (h == limit(prev, 'position')), 'zero shift position limit')
        joint = None
        if k is not None:
            link = links[k]
            require((link.alert, link.accurate, link.orientation) == (i, j, sign),
                    'changed circulation link')
            joint = pools['combined'][i,j] = Link(i, j, k, (options[sign],))
            require(joint.h12 == limit(r, 'combined') and
                    (joint.g96 == ZERO) == (joint.h12 == limit(prev, 'combined')),
                    'combined spacing or zero shift limit')
        for o, c in options.items():
            old = zero.pop((i, j, o))
            eligible = k if sign == o else None
            require(old['circulation_link'] == eligible and limit(old, 'spacing') == c.h12
                    and limit(old, 'h') >= c.h12 and (c.g96 == ZERO) == (limit(old, 'h') == c.h12),
                    'order outside earlier bounds')
            key = p, a, b, o
            if key not in witnesses:
                index = witnesses[key] = len(witnesses)+1
                point = c.witness(p)
                f, v = c.common96(a, b, point)
                tables['witnesses'].append(dict(witness=index, problem=p, order=o,
                    first_a=a.first, second_a=a.second, first_b=b.first, second_b=b.second,
                    **length('h', c.h12), **length96('g', c.g96),
                    **endpoints(dict(c.signs)), **shifts(point),
                    **length96('facing', f), **length96('far', v)))
            tables['orders'].append(dict(**meta, alert=i, accurate=j, order=o,
                witness=witnesses[key], circulation_link=eligible, **length('h', c.h12), **length96('residual', c.residual96),
                weight=c.weight, **length96('g', c.g96), at_h=int(c.h12 == h),
                at_both=int(c.h12 == h and c.g96 == pos.g96)))
        tables['thresholds'].append(dict(**meta, alert=i, accurate=j,
            **length('position_h', h), spacing_orders=r['position_orders'],
            **length96('position_g', pos.g96), position_orders=pos.orders(),
            circulation_link=k, combined_order=sign, **length('combined_h', joint.h12 if joint else None),
            **length96('combined_g', joint.g96 if joint else None)))
    require(not zero and len(pools['combined']) == len(links), 'lost comparisons')
    return pools


def shifts(point):
    """Sparse shifts. Set all unlisted tracings to zero."""
    nonzero = {t:a for t,a in enumerate(point.shifts96) if a != ZERO} if point else {}
    return dict(tracings=vector(nonzero), shift_x=vector(a.x for a in nonzero.values()),
                shift_z=vector(a.z for a in nonzero.values()), shift_den=192 if point else None)


def first_orders(info, records, pool, prior, h12, first, tables):
    earlier = {(r['alert'], r['accurate'], r['order']):r for r in prior['contacts']
               if r['measurement'] == info['measurement']}
    links, orders = {}, {}
    for (i, j), link in pool.items():
        if link.h12 != h12:
            continue
        a, b = records['alert'][i], records['accurate'][j]
        for c in link.choices:
            r = earlier.pop((i, j, c.orientation))
            k = r['link']
            require(links.setdefault(k, link) == link, 'different R402 contact')
            key = len(orders)+1
            orders[key] = k, c
            point = c.witness(info['problem'])
            f, v = c.common96(a, b, point)
            tables['contacts'].append(dict(**info, contact=key, link=k, alert=i, accurate=j,
                order=c.orientation, circulation_link=link.circulation, first_a=a.first,
                second_a=a.second, first_b=b.first, second_b=b.second, **length('h', h12),
                **length96('residual', c.residual96), weight=c.weight, **length96('g', c.g96),
                first=int(c.g96 == first), **endpoints(dict(c.signs)), **shifts(point),
                **length96('facing', f), **length96('far', v)))
    require(not earlier, 'missing first order')
    return links, orders


def subsets(info, records, links, orders, banks, tables):
    """Every subset including empty. List all applicable full circulation products."""
    require(len(orders) <= 4, 'unexpected first-contact set')
    scores = []
    combined = info['measurement'] == 'combined'
    for mask in range(1 << len(orders)):
        ids = [i for i in orders if mask & (1 << (i-1))]
        keys = sorted({orders[i][0] for i in ids})
        group = tuple(orders[i][1] for i in ids)
        products = []
        if combined:
            products = [f'{u}/{v}' for u,v,flow in banks if all(links[k].circulation in flow
                                                                for k in keys)]
        signs, opposed = conflicts(group)
        point, weights, g = None, (), None
        if not opposed and (not combined or products):
            if group:
                solution, point = witness(info['problem'], group, signs)
                g, weights = solution.g96, solution.weights
                for i in ids:
                    k, c = orders[i]
                    link = links[k]
                    c.common96(records['alert'][link.alert], records['accurate'][link.accurate], point)
            else:
                g = ZERO
        proof = certificate(links, keys)
        tables['subsets'].append(dict(**info, mask=mask, contacts=numbers(ids),
            products=vector(products), opposed=numbers(opposed), **length96('g', g),
            multipliers=vector(weights), **endpoints(signs if point else {}), **shifts(point), **proof))
        if g is not None:
            scores.append((g, proof['count'], proof['disjoint'], mask))
            if len(group) == 1:
                require(g == group[0].g96, 'singleton disagreement')
    require({m for g,n,d,m in scores if m.bit_count() == 1} ==
            {1 << (i-1) for i in orders}, 'missing singleton')
    return scores


def levels(info, links, scores, tables):
    """Each closed threshold applies until the next change, which starts a new level."""
    results = {}
    for g in sorted({v for v,n,d,m in scores}):
        available = [(n,d,-m) for v,n,d,m in scores if v <= g]
        n, at_n, a = max(available)
        d, at_d, b = max((d,n,m) for n,d,m in available)
        individual = certificate(links, sorted(k for k,link in links.items() if link.g96 <= g))
        require(n <= individual['count'] and d <= individual['disjoint'], 'individual upper bound')
        values = results[g] = dict(individual=individual.pop('count'), separate=individual.pop('disjoint'),
            joint_links=n, joint_disjoint=d, disjoint_at_max_links=at_n, links_at_max_disjoint=at_d)
        tables['levels'].append(dict(**info, **length96('g', g), **values,
            links_mask=-a, disjoint_mask=-b, **individual))
    return results


def overview(curve):
    """First positive count and earliest recovery of each limiting maximum."""
    first = min((g for g, row in curve.items() if row['individual']), default=None)
    begin = curve[first if first is not None else ZERO]
    last = curve[max(curve)]
    require(all(curve[a][k] <= curve[b][k] for a,b in pairwise(curve)
                for k in ('individual', 'separate', 'joint_links', 'joint_disjoint')),
            'nonmonotone maxima')

    def reach(key):
        if not last[key]:
            return None
        return min(g for g, row in curve.items() if row[key] == last[key])

    return dict(**length96('g', first), **{'first_'+k:v for k,v in begin.items()},
                **length96('recover_links', reach('joint_links')),
                **length96('recover_disjoint', reach('joint_disjoint')),
                **{'prior_'+k:v for k,v in last.items()})


def analyze(meta, records, links, banks, prior, movements, tables, witnesses):
    pools = thresholds(meta, records, links, prior, movements, tables, witnesses)
    for mode, pool in pools.items():
        info = dict(**meta, measurement=mode)
        old, = [r for r in prior['summary'] if r['measurement'] == mode]
        prev, = [r for r in movements['summary'] if r['measurement'] == mode]
        h = min((link.h12 for link in pool.values()), default=None)
        require(h == limit(old, 'h'), 'earlier first h')
        first = min((link.g96 for link in pool.values() if link.h12 == h), default=None)
        ties, choices = first_orders(info, records, pool, prior, h, first, tables)
        scores = subsets(info, records, ties, choices, banks, tables)
        curve = levels(info, ties, scores, tables)
        for key, count in curve[max(curve)].items():
            require(count == old[key], 'lost an R402 maximum')
            require(curve[ZERO][key] == (prev[key] if h == limit(prev, 'h') else 0),
                    'zero shift disagrees with R403')
        row = dict(**info, compared=old['compared'], eligible=len(pool),
                   zero=sum(link.g96 == ZERO for link in pool.values()),
                   **length('h', h), **overview(curve))
        tables['summary'].append(row)
        yield mode, h, curve, row


def aggregate(meta, sites, tables):
    """First h across maps, then the separate comparison at each site's own h."""
    require(len(sites) == 10, 'map inventory')
    own = [(h, curve) for h,curve,r in sites if h is not None]
    first = min(h for h,curve in own)
    for scope, maps in [('first', [c for h,c in own if h == first]), ('own', [c for h,c in own])]:
        info = dict(**meta, scope=scope, maps=len(maps), **length('h', first if scope == 'first' else None))
        combined = {}
        for g in sorted(set().union(*maps)):
            current = [c[max(v for v in c if v <= g)] for c in maps]
            row = combined[g] = {key:sum(item[key] for item in current) for key in current[0]}
            tables['aggregate'].append(dict(**info, **length96('g', g), **row))
        counts = {key:sum(r[key] for h,c,r in sites) for key in ('compared','eligible','zero')}
        tables['totals'].append(dict(**info, **counts, **overview(combined)))


def run(folder: Path):
    tables, results = defaultdict(list), defaultdict(list)
    witnesses = {}
    for case in recover():
        for mode, h, curve, row in analyze(*case, tables, witnesses):
            results[case[0]['problem'], mode].append((h, curve, row))
    for p, mode in product(PROBLEMS, MEASUREMENTS):
        aggregate(dict(problem=p, measurement=mode), results[p,mode], tables)
    expected = dict(witnesses=3290, orders=31230, thresholds=16305, contacts=93, subsets=292,
                    levels=95, summary=40, aggregate=22, totals=8)
    require({name:len(data) for name,data in tables.items()} == expected, 'comparison inventory')
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'), data)
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
