"""Bind groups and all signed changes to the R394 evidence without changing a cost."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

from .ring_agreement_check import index
from .ring_flight_check import rows
from .ring_loop import RESOLVED, strict_sign
from .ring_order import Magnitude
from .ring_radius import require
from .ring_retrace import ASSIGNMENTS, COMPARISONS, EDGES, outcomes
from .ring_sides import SIDES

PROBLEMS = ('pairs', 'original')


@dataclass(frozen=True)
class Item:
    serial: int
    site: tuple
    i: int
    j: int
    group: str
    motions: tuple


def classify(problem, r):
    if problem == 'pairs':
        if r['band'] == 'incompatible':
            require(r['outcomes'] == 'pass_fail', 'conflicting incompatible outcomes')
            return 'alert'
        if r['outcomes'] == 'pass_pass':
            require(r['band'] == 'compatible', 'conflicting accurate outcomes')
            return 'accurate'
        return 'other'
    require(problem == 'original', 'unknown comparison')
    if r['index'] == '0':
        require(r['decision'] == 'pass', 'original decision')
        return 'unchanged'
    return {'pass': 'accurate', 'fail': 'alert', 'unresolved': 'open'}[r['decision']]


def read_edge(site, side, a, b, archive):
    if a == b:
        return F(0), F(0)
    r = archive[*site, side, str(min(a, b)), str(max(a, b))]
    x, e = F(r['observed']), F(r['cost'])
    require(strict_sign(x, e)['sign'] == r['sign'], 'original edge')
    return (x if b > a else -x), e


def record(problem, serial, r, edges, assignments):
    site = r['case'], r['width_mm']
    pair = problem == 'pairs'
    i, j = (int(r['first']), int(r['second'])) if pair else (0, int(r['index']))
    labels = [assignments[*site, str(k)]['decision'] for k in (i, j)]
    if pair:
        require(r['outcomes'] == outcomes(*labels), 'changed accuracy decisions')
    motions, checks = [], []
    group = classify(problem, r)
    row = dict(problem=problem, id=serial, case=site[0], width_mm=site[1], first=i, second=j,
               group=group, first_result=labels[0], second_result=labels[1],
               band=r['band'] if pair else None, points=r['two_points'] if pair else None,
               percent=F(r['delta_pct']) if pair else F(float(r['pct'])))
    for side, a, b in zip(SIDES, ASSIGNMENTS[i], ASSIGNMENTS[j], strict=True):
        value, cost = read_edge(site, side, a, b, edges)
        require((F(r[side]), F(r[side+'_cost'])) == (value, cost), 'reading or uncertainty')
        motion = Magnitude.measured(site, side, a, b, value, cost)
        require(motion == Magnitude.measured(site, side, b, a, -value, cost), 'edge orientation')
        check = strict_sign(value, cost, a == b)['sign']
        require(check == r[side+'_sign'], 'original sign')
        motions.append(motion)
        checks.append(check)
        row.update({side: value, side+'_cost': cost, side+'_abs': motion.value,
                    side+'_low': motion.low, side+'_high': motion.high, side+'_sign': check})
    require(int(r['resolved']) == sum(s in RESOLVED for s in checks)
            and int(r['fixed']) == checks.count('fixed'), 'original counts')
    return Item(serial, site, i, j, group, tuple(motions)), row


def inputs(tables):
    a = rows(394, 'assignments')
    c = rows(394, 'comparisons')
    sites = list(dict.fromkeys((r['case'], r['width_mm']) for r in a))
    require(len(sites) == 10, 'map count')
    assignments = index(a, 'case width_mm index')
    require(list(assignments) == [(*k, str(i)) for k, i in product(sites, range(25))],
            'assignment order')
    edges = index(rows(394, 'sections'), 'case width_mm side first second')
    require(set(edges) == {(*k, side, str(i), str(j))
            for k, side, (i, j) in product(sites, SIDES, EDGES)}, 'section count')
    pairs = index(c, 'case width_mm first second')
    require(list(pairs) == [(*k, str(i), str(j)) for k, (i, j) in product(sites, COMPARISONS)],
            'pair order')
    result = {}
    for p, readings, counts in [('pairs', c, dict(alert=146, accurate=1023, other=1831)),
                                ('original', a, dict(alert=100, accurate=138, open=2, unchanged=10))]:
        cases = result[p] = {}
        for i, r in enumerate(readings, start=1):
            entry, evidence = record(p, i, r, edges, assignments)
            cases[i] = entry
            tables['readings'].append(evidence)
        require(Counter(t.group for t in cases.values()) == counts, 'changed groups')
    return sites, result
