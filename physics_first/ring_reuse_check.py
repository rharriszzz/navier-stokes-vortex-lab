"""R402. First matching changes for reused outline coordinates on the ten maps."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path

from .ring_coexist_check import certificate
from .ring_contact import scaled
from .ring_contact_check import COUNTS, MEASUREMENTS
from .ring_order import numbers
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_reuse import Contact, contact, length, simultaneous, spacing_errors
from .ring_reuse_inputs import limit, recover
from .ring_separation import ZERO
from .ring_thresholds import write_csv


@dataclass(frozen=True)
class Link:
    alert: int
    accurate: int
    circulation: int | None
    choices: tuple[Contact, ...]

    @property
    def h12(self):
        return self.choices[0].h12


def endpoints(signs):
    return dict(minus=numbers(k for k, s in signs.items() if s == -1),
                plus=numbers(k for k, s in signs.items() if s == 1))


def thresholds(meta, records, circulation, prior, tables):
    """Check inclusion for each order before minimizing over permitted orders."""
    problem = meta['problem']
    orders = ('same', 'both') if problem == 'pairs' else ('same',)
    pools = {mode: {} for mode in MEASUREMENTS}
    old = {(r['alert'], r['accurate']): r for r in prior['thresholds']}
    all_orders = {}
    for (i, a), (j, b) in product(records['alert'].items(), records['accurate'].items()):
        row = old.pop((i, j))
        choices = {o: contact(problem, a, b, o) for o in orders}
        for o, c in choices.items():
            # Collecting by coordinate cannot increase the R401 support.
            require(c.weight <= 2*row[o+'_weight'], 'larger range than R401')
            all_orders[i, j, o] = c
        h12 = min(c.h12 for c in choices.values())
        best = tuple(c for c in choices.values() if c.h12 == h12)
        k = row['circulation_link']
        pools['position'][i, j] = Link(i, j, k, best)
        require(h12 >= limit(row, 'position'), 'earlier match than R401')
        combined = None
        if k is not None:
            link = circulation[k]
            require((i, j, row['combined_order']) == (link.alert, link.accurate, link.orientation),
                    'changed circulation link')
            joint = choices[link.orientation]
            combined = joint.h12
            require(combined >= h12 and combined >= limit(row, 'combined'), 'earlier combined match')
            pools['combined'][i, j] = Link(i, j, k, (joint,))
        tables['thresholds'].append(dict(**meta, alert=i, accurate=j,
            same_weight=choices['same'].weight,
            both_weight=choices['both'].weight if problem == 'pairs' else None,
            position_orders=' '.join(c.orientation for c in best), **length('position', h12),
            circulation_link=k, combined_order=row['combined_order'], **length('combined', combined)))
    require(not old and len(pools['combined']) == len(circulation), 'changed comparison pool')
    return pools, all_orders


def compare_prior(info, pool, orders, prior, h12, tables):
    """Follow each earlier first contact even when the winning record or order changes."""
    mode = info['measurement']
    summary, = [r for r in prior['summary'] if r['measurement'] == mode]
    previous = limit(summary, 'h')
    require((previous is None) == (h12 is None), 'changed contact availability')
    unchanged = sum(pool[r['alert'], r['accurate']].h12 == limit(r, mode)
                    for r in prior['thresholds'] if limit(r, mode) is not None)
    retained = set()
    for r in prior['contacts']:
        if r['measurement'] != mode:
            continue
        i, j, o = r['alert'], r['accurate'], r['order']
        c, best = orders[i, j, o], pool[i, j].h12
        require(c.h12 >= best >= h12 >= previous == limit(r, 'h'), 'prior contact order')
        if best == h12:
            retained.add((i, j))
        tables['prior'].append(dict(**info, prior_link=r['link'], alert=i, accurate=j, order=o,
            prior_weight=r['weight'], weight=c.weight, **length('prior', previous),
            **length('fixed_order', c.h12), **length('best', best), at_first=int(best == h12),
            **endpoints(dict(c.signs))))
    return dict(**length('prior', previous), unchanged=unchanged, delayed=len(pool)-unchanged,
                prior_links=summary['individual'], retained=len(retained))


def compatibility(info, orders, links, banks, tables):
    """Which ordered contacts need opposing endpoints or incompatible circulation?"""
    for (i, a), (j, b) in combinations(orders.items(), 2):
        first, second = dict(a.signs), dict(b.signs)
        opposed = [k for k in first if first[k] == -second.get(k, 0)]
        common = [f'{u}/{v}' for u, v, active in banks
                  if {links[i[0]].circulation, links[j[0]].circulation} <= active]
        possible = not opposed and (info['measurement'] == 'position' or bool(common))
        tables['compatibility'].append(dict(**info, first=i[0], first_order=i[1],
            second=j[0], second_order=j[1], opposed=numbers(opposed),
            circulation_products=' '.join(common), possible=int(possible)))


def bounds(info, records, links, banks, tables):
    problem = info['problem']
    orders = {(k, c.orientation): c for k, link in links.items() for c in link.choices}
    for (k, order), c in orders.items():
        link = links[k]
        a, b = records['alert'][link.alert], records['accurate'][link.accurate]
        signs = dict(c.signs)
        common = c.common24(a, b, spacing_errors(problem, signs))
        tables['contacts'].append(dict(**info, link=k, alert=link.alert, accurate=link.accurate,
            circulation_link=link.circulation, order=order, first_a=a.first, second_a=a.second,
            first_b=b.first, second_b=b.second, dx=c.difference.x, dz=c.difference.z,
            weight=c.weight, **length('h', c.h12), **endpoints(signs), **length('common', common, 24)))

    def save(kind, active, u=None, v=None, signs=None):
        proof = certificate(links, sorted(active))
        tables['bounds'].append(dict(**info, kind=kind, facing=u, far=v,
                                     **endpoints(signs or {}), **proof))
        return proof['count'], proof['disjoint']

    individual, separate = save('individual', links)
    combined = info['measurement'] == 'combined'
    compatibility(info, orders, links, banks if combined else [], tables)
    scores, covered = [], set()
    for u, v, active in (banks if combined else [(None, None, None)]):
        allowed = {key: c for key, c in orders.items()
                   if active is None or links[key[0]].circulation in active}
        for group, signs in simultaneous(allowed):
            errors = spacing_errors(problem, signs)
            for k, order in group:
                link = links[k]
                allowed[k, order].common24(records['alert'][link.alert],
                                           records['accurate'][link.accurate], errors)
            covered.update(group)
            scores.append(save('joint', {k for k, order in group}, u, v, signs))
    require(covered == set(orders), 'missing first-contact construction')
    count, at_count = max(scores)
    disjoint, at_disjoint = max((m, n) for n, m in scores)
    require(count <= individual and disjoint <= separate, 'individual upper bound')
    return dict(individual=individual, separate=separate, joint_links=count, joint_disjoint=disjoint,
                disjoint_at_max_links=at_count, links_at_max_disjoint=at_disjoint)


def analyze(meta, records, circulation, banks, prior, tables, groups):
    pools, orders = thresholds(meta, records, circulation, prior, tables)
    # Include both permitted orders before selecting the better one for a link.
    for (i, j, order), c in orders.items():
        item = (abs(c.difference), c.h12, i, j, order)
        groups[meta['problem'], 'position', c.weight].append(item)
        link = pools['combined'].get((i, j))
        if link is not None and link.choices[0].orientation == order:
            groups[meta['problem'], 'combined', c.weight].append(item)
    for mode, pool in pools.items():
        info = dict(**meta, measurement=mode)
        h12 = min((link.h12 for link in pool.values()), default=None)
        require(h12 != ZERO, 'unexpected exact position match')
        ties = dict(enumerate((link for link in pool.values() if link.h12 == h12), 1))
        old = compare_prior(info, pool, orders, prior, h12, tables)
        scores = bounds(info, records, ties, banks, tables)
        row = dict(**info, compared=len(pools['position']), eligible=len(pool),
                   **length('h', h12), **old, **scores)
        tables['summary'].append(row)
        yield mode, h12, row


def support(groups):
    """An exact lower bound by maximum change Wh/2, with a witness for each row."""
    for (p, mode, w), entries in sorted(groups.items()):
        gap, h12, i, j, order = min(entries)
        require(h12 == min(row[1] for row in entries), 'gap ordering at fixed weight')
        yield dict(problem=p, measurement=mode, weight=w, orders=len(entries),
                   at_minimum=sum(row[0] == gap for row in entries),
                   **length('gap', scaled(gap, 12)), **length('h', h12),
                   alert=i, accurate=j, order=order)


def totals(meta, results):
    require(len(results) == 10, 'map count')
    first = min((h for h, r in results if h is not None), default=None)
    at_first = [r for h, r in results if h is not None and h == first]
    own = [r for h, r in results if h is not None]
    return dict(**meta, maps=len(results), with_contact=len(own), first_maps=len(at_first),
                **length('h', first), **{k: sum(r[k] for h, r in results) for k in
                    ('compared', 'eligible', 'unchanged', 'delayed', 'prior_links', 'retained')},
                **{prefix+k: sum(r[k] for r in group) for prefix, group in
                   [('first_', at_first), ('own_', own)] for k in COUNTS})


def run(folder: Path):
    tables, results, groups = defaultdict(list), defaultdict(list), defaultdict(list)
    for meta, records, links, banks, prior in recover():
        for name, h12, row in analyze(meta, records, links, banks, prior, tables, groups):
            results[meta['problem'], name].append((h12, row))
    tables['support'] = list(support(groups))
    for p, mode in product(PROBLEMS, MEASUREMENTS):
        row = totals(dict(problem=p, measurement=mode), results[p, mode])
        tables['totals'].append(row)
        print(p, mode, row)
    require(len(tables['thresholds']) == 16305 and len(tables['prior']) == 205,
            'comparison count')
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'), data)
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
