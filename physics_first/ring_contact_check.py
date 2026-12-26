"""R401. First overlap from one bounded spacing error per tracing, on each map."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path

from .ring_allowance_check import JOINT
from .ring_coexist_check import certificate
from .ring_contact import Contact, contact, earliest, micrometres, simultaneous
from .ring_contact_inputs import inputs
from .ring_order import numbers
from .ring_order_inputs import PROBLEMS
from .ring_radius import require
from .ring_separation import ZERO
from .ring_thresholds import write_csv


MEASUREMENTS = ('position', 'combined')
COUNTS = ('individual', 'separate', *JOINT)


@dataclass(frozen=True)
class Link:
    alert: int
    accurate: int
    circulation: int | None
    choices: tuple[Contact, ...]

    @property
    def h4(self):
        return self.choices[0].h4


def length(name, value4):
    """The two exact coefficients multiply 1/8 and √3/8 µm respectively."""
    fields = (None, None, None) if value4 is None else (value4.x, value4.z, micrometres(value4))
    return dict(zip((name+'_x', name+'_z', name+'_um'), fields, strict=True))


def endpoints(signs):
    return dict(minus=numbers(i for i, s in signs.items() if s == -1),
                plus=numbers(i for i, s in signs.items() if s == 1))


def thresholds(meta, records, circulation, tables):
    """Minimize over order *after* accounting for reuse of each tracing."""
    problem = meta['problem']
    by_pair = {(v.alert, v.accurate): k for k, v in circulation.items()}
    pools = {name: [] for name in MEASUREMENTS}
    for (i, a), (j, b) in product(records['alert'].items(), records['accurate'].items()):
        same = contact(problem, a, b, 'same')
        choices = [same]
        if problem == 'pairs':
            choices.append(contact(problem, a, b, 'both'))
        best = earliest(choices)
        k = by_pair.pop((i, j), None)
        pools['position'].append(Link(i, j, k, tuple(best)))
        joint = None
        if k is not None:
            joint, = [c for c in choices if c.orientation == circulation[k].orientation]
            require(joint.h4 >= best[0].h4, 'smaller bound after adding circulation')
            pools['combined'].append(Link(i, j, k, (joint,)))
        tables['thresholds'].append(dict(**meta, alert=i, accurate=j, same_weight=same.weight,
            both_weight=choices[1].weight if problem == 'pairs' else None,
            position_orders=' '.join(c.orientation for c in best), **length('position', best[0].h4),
            circulation_link=k, combined_order=joint.orientation if joint else None,
            **length('combined', joint.h4 if joint else None)))
    require(not by_pair and len(pools['combined']) == len(circulation), 'circulation coverage')
    return pools


def bounds(meta, records, links, banks, tables):
    """Intersect first-contact choices with every complete numerical product."""
    all_orders = {(k, c.orientation): c for k, link in links.items() for c in link.choices}
    for (k, order), c in all_orders.items():
        link = links[k]
        a, b = records['alert'][link.alert], records['accurate'][link.accurate]
        common = c.common4(a, b, dict(c.signs))
        tables['contacts'].append(dict(**meta, link=k, alert=link.alert, accurate=link.accurate,
            circulation_link=link.circulation, order=order, first_a=a.first, second_a=a.second,
            first_b=b.first, second_b=b.second, dx=c.difference.x, dz=c.difference.z,
            weight=c.weight, **length('h', c.h4), **endpoints(dict(c.signs)), **length('common', common)))

    def save(kind, active, i=None, j=None, signs=None):
        proof = certificate(links, sorted(active))
        tables['bounds'].append(dict(**meta, kind=kind, facing=i, far=j,
                                     **endpoints(signs or {}), **proof))
        return proof['count'], proof['disjoint']

    individual, separate = save('individual', links)
    products = banks if meta['measurement'] == 'combined' else [(None, None, None)]
    scores, covered = [], set()
    for i, j, enabled in products:
        available = {key: c for key, c in all_orders.items()
                     if enabled is None or links[key[0]].circulation in enabled}
        for group, signs in simultaneous(available):
            require(meta['problem'] == 'pairs' or 0 not in signs, 'moved the known original')
            for k, order in group:
                link = links[k]
                a, b = records['alert'][link.alert], records['accurate'][link.accurate]
                available[k, order].common4(a, b, signs)
            covered.update(group)
            scores.append(save('joint', {k for k, order in group}, i, j, signs))
    require(covered == set(all_orders), 'missing first-contact construction')
    total, at_total = max(scores)
    disjoint, at_disjoint = max((m, n) for n, m in scores)
    require(total <= individual and disjoint <= separate, 'individual upper bound')
    return dict(individual=individual, separate=separate, joint_links=total, joint_disjoint=disjoint,
                disjoint_at_max_links=at_total, links_at_max_disjoint=at_disjoint)


def analyze(meta, records, circulation, banks, tables):
    pools = thresholds(meta, records, circulation, tables)
    for name, pool in pools.items():
        info = dict(**meta, measurement=name)
        h4 = min((link.h4 for link in pool), default=None)
        require(h4 != ZERO, 'unexpected match at exact positions')
        ties = dict(enumerate((link for link in pool if link.h4 == h4), 1))
        scores = bounds(info, records, ties, banks, tables)
        row = dict(**info, compared=len(pools['position']), eligible=len(pool),
                   **length('h', h4), **scores)
        tables['summary'].append(row)
        yield name, h4, row


def totals(meta, results):
    """Do not sum unlike bounds as if all maps first touched at one value."""
    require(len(results) == 10, 'map count')
    first = min((h for h, r in results if h is not None), default=None)
    at_first = [r for h, r in results if h is not None and h == first]
    own = [r for h, r in results if h is not None]
    return dict(**meta, maps=len(results), compared=sum(r['compared'] for h, r in results),
                eligible=sum(r['eligible'] for r in own), with_contact=len(own),
                first_maps=len(at_first), **length('h', first),
                **{prefix+k: sum(r[k] for r in group) for prefix, group in
                   [('first_', at_first), ('own_', own)] for k in COUNTS})


def run(folder: Path):
    tables = defaultdict(list)
    results = defaultdict(list)
    for meta, records, circulation, banks in inputs():
        for name, h4, row in analyze(meta, records, circulation, banks, tables):
            results[meta['problem'], name].append((h4, row))
    for problem, measurement in product(PROBLEMS, MEASUREMENTS):
        row = totals(dict(problem=problem, measurement=measurement), results[problem, measurement])
        tables['totals'].append(row)
        print(problem, measurement, row)
    require(len(tables['thresholds']) == 16305, 'incomplete comparison')
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'), data)
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
