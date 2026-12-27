"""R403. When can both signed movements and both changes in circulation agree?"""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import product
from pathlib import Path

from .ring_coexist_check import certificate
from .ring_contact import scaled
from .ring_contact_check import MEASUREMENTS
from .ring_movements import Contact, contact
from .ring_movements_inputs import limit, recover
from .ring_movements_joint import cover
from .ring_order import numbers
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_reuse import contact as spacing, length
from .ring_reuse_check import totals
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


def vector(values):
    return ' '.join(map(str, values))


def errors(point):
    if point is None:
        return dict(errors_x='', errors_z='', errors_den=None)
    return dict(errors_x=vector(p.x for p in point.errors),
                errors_z=vector(p.z for p in point.errors), errors_den=48*point.divisor)


@cache
def corner_changes(row):
    """Possible signed corrections in units of h/2, retaining the sign at zero."""
    return {(e[0], sum(k*s for k, s in zip(row, e, strict=True)))
            for e in product((-1, 1), repeat=5)}


def at_corner(problem, c):
    possible = []
    for part, row in ((c.facing, c.facing.row[:5]), (c.far, c.far.row[5:])):
        target = scaled(part.gap, -24)
        possible.append({s for s, k in corner_changes(row) if scaled(c.h12, k) == target})
    a, b = possible
    return bool(a & b) if problem == 'original' else bool(a and b)


def geometry(c):
    return dict(facing_x=c.facing.gap.x, facing_z=c.facing.gap.z, facing_weight=c.facing.weight,
                far_x=c.far.gap.x, far_z=c.far.gap.z, far_weight=c.far.weight, binding=c.binding)


def thresholds(meta, records, circulation, prior, tables, support):
    """Minimize over the permitted orders only after comparing each with R402."""
    p = meta['problem']
    orders = ('same', 'both') if p == 'pairs' else ('same',)
    pools = {mode:{} for mode in MEASUREMENTS}
    previous = {(r['alert'],r['accurate']):r for r in prior['thresholds']}
    all_orders = {}
    for (i, a), (j, b) in product(records['alert'].items(), records['accurate'].items()):
        row = previous.pop((i, j))
        k = row['circulation_link']
        sign = row['combined_order']
        if k is not None:
            link = circulation[k]
            require((link.alert, link.accurate, link.orientation) == (i, j, sign),
                    'changed circulation assignment')
        choices = {o:contact(p, a, b, o) for o in orders}
        old = {o:spacing(p, a, b, o) for o in orders}
        require(min(c.h12 for c in old.values()) == limit(row, 'position'), 'old minimum')
        pos = min(c.h12 for c in choices.values())
        best = tuple(c for c in choices.values() if c.h12 == pos)
        pools['position'][i, j] = Link(i, j, k, best)
        joint = None
        if k is not None:
            require(old[sign].h12 == limit(row, 'combined'), 'old combined minimum')
            joint = choices[sign].h12
            pools['combined'][i, j] = Link(i, j, k, (choices[sign],))
        for o, c in choices.items():
            require(c.facing.gap-c.far.gap == old[o].difference and c.h12 >= old[o].h12,
                    'movement match outside R402')
            all_orders[i, j, o] = c
            corner = at_corner(p, c)
            eligible = k if o == sign else None
            tables['orders'].append(dict(**meta, alert=i, accurate=j, order=o,
                circulation_link=eligible, **geometry(c), **length('spacing', old[o].h12),
                **length('h', c.h12), corner=int(corner), best=int(c.h12 == pos)))
            for mode in MEASUREMENTS:
                if mode == 'position' or eligible is not None:
                    support[p, mode, c.binding].append((c.h12, i, j, o, corner))
        tables['thresholds'].append(dict(**meta, alert=i, accurate=j,
            position_orders=vector(c.orientation for c in best), **length('position', pos),
            circulation_link=k, combined_order=sign, **length('combined', joint)))
    require(not previous and len(pools['combined']) == len(circulation), 'lost comparisons')
    return pools, all_orders


def track(info, pool, orders, prior, first, tables):
    mode = info['measurement']
    summary, = [r for r in prior['summary'] if r['measurement'] == mode]
    old = limit(summary, 'h')
    require((old is None) == (first is None), 'changed availability')
    unchanged = sum(pool[r['alert'], r['accurate']].h12 == limit(r, mode)
                    for r in prior['thresholds'] if limit(r, mode) is not None)
    kept = set()
    for r in prior['contacts']:
        if r['measurement'] != mode:
            continue
        i, j, o = r['alert'], r['accurate'], r['order']
        c = orders[i, j, o]
        best = pool[i, j].h12
        require(c.h12 >= best >= first >= old == limit(r, 'h'), 'prior tie')
        if best == first:
            kept.add((i, j))
        tables['prior'].append(dict(**info, prior_link=r['link'], alert=i, accurate=j, order=o,
            **length('prior', old), **length('fixed_order', c.h12), **length('best', best),
            at_first=int(best == first), **geometry(c), **errors(c.point)))
    return dict(**length('prior', old), unchanged=unchanged, delayed=len(pool)-unchanged,
                prior_links=summary['individual'], retained=len(kept))


def bounds(info, records, links, banks, h12, tables):
    """Store individual, position and circulation witnesses and all branch exclusions."""
    p = info['problem']
    by_id, ids = {}, {}
    for k, link in links.items():
        a, b = records['alert'][link.alert], records['accurate'][link.accurate]
        for c in link.choices:
            idx = len(ids)+1
            by_id[idx], ids[idx] = c, k
            f, v = c.common(a, b, c.point)
            tables['contacts'].append(dict(**info, contact=idx, link=k, alert=link.alert,
                accurate=link.accurate, order=c.orientation, circulation_link=link.circulation,
                first_a=a.first, second_a=a.second, first_b=b.first, second_b=b.second,
                **geometry(c), **length('h', h12), corner=int(at_corner(p, c)),
                **errors(c.point), **length('common_facing', f, 24), **length('common_far', v, 24)))

    def save(kind, which, u=None, v=None, point=None):
        proof = certificate(links, sorted({ids[i] for i in which}))
        tables['bounds'].append(dict(**info, kind=kind, facing=u, far=v,
            contacts=numbers(which), **errors(point), **proof))
        return proof['count'], proof['disjoint']

    individual, separate = save('individual', ids)
    products = banks if info['measurement'] == 'combined' else [(None, None, None)]
    scores, seen = [], set()
    for u, v, flow in products:
        choices = {i:c for i, c in by_id.items()
                   if flow is None or links[ids[i]].circulation in flow}
        hits, cuts = cover(p, choices, h12)
        for group, point in hits.items():
            for i in group:
                link = links[ids[i]]
                choices[i].common(records['alert'][link.alert], records['accurate'][link.accurate],
                                  point)
            seen.update(group)
            scores.append(save('joint', group, u, v, point))
        # Keep a row even for a product excluding every first contact by circulation.
        for group, cut in (cuts.items() if cuts else [(None, None)]):
            tables['search'].append(dict(**info, facing=u, far=v, allowed=numbers(choices),
                maximal=len(hits), rejected=numbers(group or ()),
                support=numbers(cut.support(group)) if cut else '',
                weights=vector(cut.weights) if cut else '',
                **length('gap', cut.gap24 if cut else None, 24)))
    require(seen == set(by_id), 'missing first-contact construction')
    most, at_most = max(scores)
    disjoint, at_disjoint = max((m, n) for n, m in scores)
    require(most <= individual and disjoint <= separate, 'individual upper bound')
    return dict(individual=individual, separate=separate, joint_links=most, joint_disjoint=disjoint,
                disjoint_at_max_links=at_most, links_at_max_disjoint=at_disjoint)


def analyze(meta, records, circulation, banks, prior, tables, support):
    pools, orders = thresholds(meta, records, circulation, prior, tables, support)
    for mode, pool in pools.items():
        info = dict(**meta, measurement=mode)
        h12 = min((link.h12 for link in pool.values()), default=None)
        require(h12 != ZERO, 'unexpected match without error')
        ties = dict(enumerate((link for link in pool.values() if link.h12 == h12), 1))
        old = track(info, pool, orders, prior, h12, tables)
        scores = bounds(info, records, ties, banks, h12, tables)
        row = dict(**info, compared=len(pools['position']), eligible=len(pool),
                   **length('h', h12), **old, **scores)
        tables['summary'].append(row)
        yield mode, h12, row


def run(folder: Path):
    tables, results, support = defaultdict(list), defaultdict(list), defaultdict(list)
    for meta, records, links, banks, prior in recover():
        for name, h12, row in analyze(meta, records, links, banks, prior, tables, support):
            results[meta['problem'], name].append((h12, row))
    for (p, mode, binding), items in sorted(support.items()):
        h, i, j, order, _ = min(items)
        tables['support'].append(dict(problem=p, measurement=mode, binding=binding, orders=len(items),
            need_interior=sum(not r[-1] for r in items), **length('h', h),
            at_minimum=sum(r[0] == h for r in items), alert=i, accurate=j, order=order))
    for p, mode in product(PROBLEMS, MEASUREMENTS):
        row = totals(dict(problem=p, measurement=mode), results[p, mode])
        tables['totals'].append(row)
        print(p, mode, row)
    require((len(tables['orders']), len(tables['thresholds']), len(tables['prior'])) ==
            (31230, 16305, 93), 'comparison count')
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'), data)
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
