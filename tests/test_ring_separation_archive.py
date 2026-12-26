"""R400. Independent rational ordering and direct regrouping of signed readings.

Use the standard library alone. No production modules, graph solver or
rounded position value enter the reconstruction.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
from math import lcm
import unittest

from tests.test_ring_coexist_archive import (CASES, NAMES, SITES, block, labels, radii,
                                             read, reading, tag)
from tests.test_ring_consistent_archive import form
from tests.test_ring_gain_archive import DOCS, ROOT, SIDES, table
from tests.test_ring_order_archive import PROBLEMS, ids, records, subset
from tests.test_ring_parity_archive import key


# Enclose √3 by adjacent rationals. Check the order of the entire finite
# lattice at both endpoints before using the lower numerator as a key.
D = 10**19
R = 17320508075688772935
XY = {D*x + R*z: (x, z) for x, z in product(range(-8, 9), repeat=2)}
COUNTS = ('individual', 'separate', 'joint_links', 'joint_disjoint',
          'disjoint_at_max_links', 'links_at_max_disjoint')


def display(p):
    x, z = XY[p]
    a, b = [round(F(x*D + z*r, 2*D)*10**9) for r in (R, R+1)]
    if a != b:
        raise ValueError('uncertain rounding')
    return F(a, 10**9)


@cache
def data(name):
    return table(name, 400)


@cache
def group(name, case):
    return [r for r in data(name) if tag(r) == case]


@cache
def coordinates():
    names = ('dx_um', 'dz_um', 'far_dx_um', 'far_dz_um')
    return {(key(r), r['index']): tuple(int(r[k]) for k in names)
            for r in table('assignments', 387) if r['model'] == 'paired'}


def movement(r):
    ab = [coordinates()[key(r), r[label]] for label in ('first', 'second')]
    return tuple(v-u for u, v in zip(*ab, strict=True))


@cache
def position(p, i):
    u, v, w, t = movement(records(p)[i])
    return (u-w)*D + (v-t)*R


def classes(case):
    return tuple(subset(case[0], label, case[1]) for label in ('alert', 'accurate'))


def folded(p, value):
    return abs(value) if p == 'pairs' else value


@cache
def raw_terms(case, side):
    """Use one exact integer scale for R394 centers and radii on a section."""
    bank = radii(case, side)
    d = lcm(*(v.denominator for row in bank for v in row))
    return [(int(h*d), int(4*q*d)) for h, q in bank]


@cache
def expression(case, i, side):
    coeff = form(case[0], i, side)
    return tuple(coeff[k] for k in NAMES)


@cache
def limits(case, side, u, v, sign):
    # Accumulate both extreme readings with one common error for each term.
    lo = hi = 0
    for a, b, (center, radius) in zip(u, v, raw_terms(case, side), strict=True):
        ends = [(a - sign*b)*x for x in (center-radius, center+radius)]
        lo += min(ends)
        hi += max(ends)
    return lo, hi


@cache
def rebuild(case):
    p, _ = case
    position_links, circulation, combined, central = set(), {}, set(), set()
    distances = Counter()
    orders = (1, -1) if p == 'pairs' else (1,)
    for i, j in product(*classes(case)):
        a, b = position(p, i), position(p, j)
        gap = min(abs(a - s*b) for s in orders)
        distances['position', gap] += 1
        if not gap:
            position_links.add((i, j))
        for s in orders:
            ends = [limits(case, side, expression(case, i, side), expression(case, j, side), s)
                    for side in SIDES]
            if all(lo == -hi for lo, hi in ends):
                central.add((i, j))
            if all(lo <= 0 <= hi for lo, hi in ends):
                if (i, j) in circulation:
                    raise ValueError('multiple feasible orders')
                circulation[i, j] = s
                distances['circulation', abs(a - s*b)] += 1
                if a == s*b:
                    combined.add((i, j))
    return position_links, circulation, combined, central, distances


class Inputs(unittest.TestCase):
    def test_manifest(self):
        folder = DOCS/'r400'
        for name, expected in [('PLAN.md', '21199c7e07fb8efb9230ed5ff78e1f541d579a5c4ff117d8e20ad92b6ebf5d78'),
                               ('inputs.sha256', '36d5782802c0af400d1772beb248dfc5103506b634db22acceda0ad7c62cddac')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), expected)
        inputs = [line.split() for line in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(inputs), len({k for h, k in inputs})), (615, 615))
        for h, k in inputs:
            self.assertEqual(sha256((ROOT/k).read_bytes()).hexdigest(), h)

    def test_rational_order(self):
        self.assertTrue(R*R < 3*D*D < (R+1)**2)
        self.assertEqual(len(XY), 289)
        previous = None
        for n, (x, z) in sorted(XY.items()):
            lo, hi = sorted((n, n+z))
            if previous is not None:
                self.assertGreater(lo, previous)
            previous = hi
            self.assertEqual(display(-n), -display(n))

    def test_all_movements(self):
        self.assertEqual(len(coordinates()), 250)
        flight = {(p, key(r), r['first'], r['second']): r
                  for p, t in [('pairs','comparisons'), ('original','assignments')]
                  for r in table(t, 390)}
        source = {(p, i): r for p in PROBLEMS for i, r in records(p).items()}
        for r in data('readings'):
            p, i = r['problem'], int(r['id'])
            old = source.pop((p, i))
            for k in ('case', 'width_mm', 'group', 'first', 'second'):
                self.assertEqual(r[k], old[k])
            self.assertEqual(tuple(int(r[k]) for k in ('facing_dx','facing_dz','far_dx','far_dz')),
                             movement(r))
            n = position(p, i)
            x, z = XY[n]
            self.assertEqual((x, z), (int(r['dx_um']), int(r['dz_um'])))
            self.assertEqual(display(n), F(r['projection_um']))
            f = flight.pop((p, key(r), r['first'], r['second']))
            self.assertEqual((x, z), (int(f['dx_um']), int(f['dz_um'])))
            self.assertEqual((x, z), (100*F(f['a'])/3, 100*F(f['b'])/3))
            self.assertEqual(f['model_sign'], 'zero' if not n else 'positive' if n > 0 else 'negative')
        self.assertFalse(flight or source)

    def test_position_groups(self):
        for case in CASES:
            classes_by_value = defaultdict(lambda: [[], []])
            for k, records_ in enumerate(classes(case)):
                for i in records_:
                    classes_by_value[folded(case[0], position(case[0], i))][k].append(i)
            rows = group('levels', case)
            for n, r in zip(sorted(classes_by_value), rows, strict=True):
                a, b = classes_by_value[n]
                self.assertEqual((ids(r['alert_ids']), ids(r['accurate_ids'])), (a, b))
                self.assertEqual((int(r['dx_um']), int(r['dz_um'])), XY[n])
                self.assertEqual(F(r['level_um']), display(n))
                self.assertEqual([int(r[k]) for k in ('alerts','accurate','links','disjoint')],
                                 [len(a), len(b), len(a)*len(b), min(len(a), len(b))])

    def test_individual_links_and_order(self):
        for case in CASES:
            p = case[0]
            pos, circ, both, central, _ = rebuild(case)
            self.assertFalse(central)
            left = pos | set(circ)
            for k, r in enumerate(group('links', case), 1):
                self.assertEqual(int(r['link']), k)
                pair = i, j = int(r['alert']), int(r['accurate'])
                left.remove(pair)
                a, b = position(p, i), position(p, j)
                direct, reverse = abs(a-b), abs(a+b)
                closest = min(direct, reverse) if p == 'pairs' else direct
                self.assertEqual(r['position_order'], 'both' if closest < direct else 'same')
                self.assertEqual((int(r['position_dx']), int(r['position_dz'])), XY[closest])
                self.assertEqual(F(r['position_gap_um']), display(closest))
                self.assertEqual(int(r['position_tie']), pair in pos)
                self.assertEqual(int(r['combined_tie']), pair in both)
                if pair in circ:
                    saved = labels(case)[k]
                    for name in ('alert', 'accurate', 'orientation'):
                        self.assertEqual(r[name], saved[name])
                    self.assertEqual(r['orientation'], 'same' if circ[pair] == 1 else 'both')
                    n = abs(a - circ[pair]*b)
                    self.assertEqual((int(r['dx_um']), int(r['dz_um'])), XY[n])
                    self.assertEqual(F(r['gap_um']), display(n))
                else:
                    self.assertNotIn(k, labels(case))
                    self.assertFalse(r['orientation']+r['gap_um']+r['dx_um']+r['dz_um'])
            self.assertFalse(left)
            self.assertEqual(len(circ), len(labels(case)))

    def test_every_distance_and_example(self):
        for case in CASES:
            _, circ, _, _, distances = rebuild(case)
            samples = group('gaps', case)
            for (pool, n), r in zip(sorted(distances), samples, strict=True):
                self.assertEqual(pool, r['pool'])
                self.assertEqual(int(r['count']), distances[pool, n])
                self.assertEqual((int(r['dx_um']), int(r['dz_um'])), XY[n])
                self.assertEqual(F(r['gap_um']), display(n))
                i, j = int(r['example_alert']), int(r['example_accurate'])
                p = case[0]
                a, b = position(p, i), position(p, j)
                left, right = classes(case)
                self.assertIn(i, left)
                self.assertIn(j, right)
                if pool == 'position':
                    self.assertEqual(n, abs(folded(p, a)-folded(p, b)))
                else:
                    self.assertEqual(n, abs(a - circ[i,j]*b))


def families(case, side):
    return {int(r['family']): read(r['values']) for r in block('families', case, side)
            if r['kind'] == 'joint'}


def regroup(case, facing, far, mode):
    """Each shared measurement is a complete bipartite graph on its two groups."""
    bins = defaultdict(lambda: [[], []])
    for group_no, items in enumerate(classes(case)):
        for i in items:
            p = position(case[0], i)
            if mode == 'position':
                raw = (p,)
            elif mode == 'circulation':
                raw = facing[i], far[i]
            else:
                raw = facing[i], far[i], p
            key_ = min(raw, tuple(-x for x in raw)) if case[0] == 'pairs' else raw
            bins[key_][group_no].append(i)
    edges = {(i, j) for a, b in bins.values() for i, j in product(a, b)}
    return edges, sum(min(len(a), len(b)) for a, b in bins.values())


@cache
def assignments(case):
    values = {}
    for side in SIDES:
        for k, x in families(case, side).items():
            if not all(abs(y-h) <= 4*q for y, (h,q) in zip(x, radii(case, side), strict=True)):
                raise ValueError('R398 assignment outside full allowance')
            values[side, k] = {i: reading(case, i, side, x) for group_ in classes(case) for i in group_}
    return values


def extrema(scores):
    links, disjoint = map(max, zip(*scores, strict=True))
    return (links, disjoint, max(b for a,b in scores if a == links),
            max(a for a,b in scores if b == disjoint))


class Bounds(unittest.TestCase):
    def check_graph(self, r, lookup, edges, minority=None):
        wanted = sorted(lookup[e] for e in edges)
        self.assertEqual(ids(r['links']), wanted)
        self.assertEqual(int(r['count']), len(wanted))
        chosen = ids(r['matching'])
        n = int(r['disjoint'])
        self.assertEqual(len(chosen), n)
        self.assertEqual(len(set(chosen)), n)
        self.assertTrue(set(chosen) <= set(wanted))
        self.assertEqual(len({v for e in edges if lookup[e] in chosen for v in e}), 2*n)
        a, b = ids(r['cover_alert']), ids(r['cover_accurate'])
        self.assertEqual(len(set(a)) + len(set(b)), n)
        self.assertEqual(len(a) + len(b), n)
        self.assertTrue(all(i in a or j in b for i, j in edges))
        if minority is not None:
            self.assertEqual(n, minority)

    def test_all_matchings_covers_and_reused_assignments(self):
        for case in CASES:
            lookup = {(int(r['alert']), int(r['accurate'])):int(r['link']) for r in group('links', case)}
            rows = group('bounds', case)
            proofs = {(r['measurement'], r['kind'], r['facing'], r['far']):r for r in rows}
            self.assertEqual(len(proofs), len(rows))
            pos, circ, both, _, _ = rebuild(case)
            edges, minority = regroup(case, {}, {}, 'position')
            self.assertEqual(edges, pos)
            self.check_graph(proofs.pop(('position','fixed','','')), lookup, edges, minority)
            old = {(r['facing'],r['far']):r for r in block('bounds',case) if r['kind']=='joint'}
            for name, active in [('circulation', set(circ)), ('combined', both)]:
                self.check_graph(proofs.pop((name,'individual','','')), lookup, active)
                covered = set()
                for i, j in product(*(families(case,side) for side in SIDES)):
                    table_ = assignments(case)
                    edges, minority = regroup(case, table_['facing',i], table_['far',j], name)
                    covered.update(edges)
                    r = proofs.pop((name, 'joint', str(i), str(j)))
                    self.check_graph(r, lookup, edges, minority)
                    if name == 'circulation':
                        prior = old.pop((str(i), str(j)))
                        for col in ('links','count','disjoint','matching','cover_alert','cover_accurate'):
                            self.assertEqual(r[col], prior[col])
                self.assertEqual(covered, active)
            self.assertFalse(old or proofs)

    def test_all_r399_assignments_by_reading(self):
        # Also check the products at smaller factors, including nonzero residuals.
        from tests.test_ring_allowance_archive import evaluated, joint
        count = 0
        for case in CASES:
            lookup = labels(case)
            scores = []
            for pair, r in joint(case).items():
                count += 1
                a, b = [{i:v for label in ('alert','accurate')
                         for i, v in evaluated(case, side, k, label).items()}
                        for side, k in zip(SIDES, pair, strict=True)]
                edges, m = regroup(case, a, b, 'circulation')
                self.assertEqual(edges, {(int(lookup[k]['alert']), int(lookup[k]['accurate']))
                                         for k in ids(r['links'])})
                self.assertEqual(m, int(r['disjoint']))
                triple, n = regroup(case, a, b, 'combined')
                self.assertEqual(triple, edges & rebuild(case)[2])
                scores.append((len(triple), n))
            total, = group('summary', case)
            self.assertEqual(extrema(scores), tuple(int(total['combined_'+s]) for s in COUNTS[2:]))
        self.assertEqual(count, 824)

    def test_summaries_and_both_endpoints(self):
        for case in CASES:
            a, b = classes(case)
            r, = group('summary', case)
            self.assertEqual((int(r['alerts']), int(r['accurate']), int(r['compared'])),
                             (len(a), len(b), len(a)*len(b)))
            rows = group('bounds', case)
            for name in ('position', 'circulation', 'combined'):
                members = [v for v in rows if v['measurement'] == name]
                indiv, = [v for v in members if v['kind'] != 'joint']
                first = int(indiv['count']), int(indiv['disjoint'])
                if name == 'position':
                    self.assertEqual(first, (int(r['position']), int(r['position_disjoint'])))
                else:
                    values = [(int(v['count']), int(v['disjoint'])) for v in members if v['kind']=='joint']
                    self.assertEqual((*first, *extrema(values)), tuple(int(r[name+'_'+k]) for k in COUNTS))
            old = {int(q['factor']):q for q in table('summary',399) if tag(q)==case}
            self.assertEqual(tuple(int(old[0][k]) for k in COUNTS), (0,)*6)
            self.assertEqual(tuple(int(old[4][k]) for k in COUNTS), tuple(int(r['circulation_'+k]) for k in COUNTS))

    def test_sums_separate_the_maps(self):
        for p in PROBLEMS:
            all_, = group('summary', (p, ('all', '')))
            maps = [group('summary', (p, site))[0] for site in SITES]
            self.assertEqual(len(maps), 10)
            for k in all_.keys() - {'problem', 'case', 'width_mm'}:
                self.assertEqual(int(all_[k]), sum(int(r[k]) for r in maps))


class Report(unittest.TestCase):
    def test_first_allowance_match(self):
        case = 'pairs', ('narrow', '0.5')
        r, = [v for v in group('links', case) if v['link'] == '29']
        self.assertEqual((r['alert'], r['accurate'], r['orientation']), ('1984','1936','same'))
        a, b = [records('pairs')[int(r[k])] for k in ('alert','accurate')]
        self.assertEqual([(v['first'],v['second']) for v in (a,b)], [('9','13'),('6','13')])
        self.assertEqual([movement(v) for v in (a,b)], [(2,0,0,-2), (2,0,1,-1)])
        self.assertEqual([XY[position('pairs',i)] for i in (1984,1936)], [(2,2), (1,1)])
        self.assertEqual((r['dx_um'], r['dz_um']), ('1','1'))
        self.assertEqual(F(r['gap_um']), display(D+R))
        samples = [v for v in table('readings',399) if tag(v)==case and v['link']=='29'
                   and v['facing_family']=='2' and v['far_family']=='277']
        common, = samples
        self.assertEqual([round(F(common[s])*10**6, 3) for s in SIDES], [F('1107.373'), F('152.734')])

    def test_finite_ranges_on_every_map(self):
        expected = {
            'pairs': [(0,2*R), (3*R,4*R)],
            'original': [(0,2*R), (-2*R,D-R)]}
        for case in CASES:
            p = case[0]
            a, b = classes(case)
            for group_, extremes in zip((b,a), expected[p], strict=True):
                values = {folded(p, position(p, i)) for i in group_}
                self.assertEqual((min(values), max(values)), extremes)
                self.assertEqual(len(values), (11 if group_ is b else 4) if p=='pairs'
                                 else (7 if group_ is b else 6))
        for p in PROBLEMS:
            rows = [r for r in data('links') if r['problem']==p]
            self.assertEqual(sum(r['orientation']=='both' for r in rows), 77 if p=='pairs' else 0)
            self.assertEqual(sum(F(r['gap_um']) > F(r['position_gap_um']) for r in rows),
                             109 if p=='pairs' else 0)

    def test_minima_and_inventory(self):
        expected = {'pairs': [(R, 172), (R, 8)], 'original': [(R-D, 76), (D, 3)]}
        for p in PROBLEMS:
            for pool, (gap, n) in zip(('position','circulation'), expected[p], strict=True):
                counts = Counter()
                for site in SITES:
                    distances = rebuild((p, site))[-1]
                    counts.update({v:count for (name, v), count in distances.items() if name==pool})
                self.assertEqual((min(counts), counts[gap]), (gap, n))
            total, = group('summary', (p, ('all','')))
            limits = tuple(int(total['circulation_'+k]) for k in COUNTS)
            self.assertEqual(limits, (377,68,274,66,65,273) if p=='pairs' else (49,37,49,37,37,49))
            self.assertFalse(any(int(total[k]) for k in total if k.startswith(('combined_','position'))))
        counts = dict(readings=3250, levels=280, links=426, gaps=465, bounds=134, summary=22)
        self.assertEqual({f.stem:len(data(f.stem)) for f in (DOCS/'r400').glob('*.csv')}, counts)
        self.assertEqual(sum(counts.values()), 4577)
        for name in counts:
            valid = set(CASES)
            if name=='summary':
                valid.update((p, ('all','')) for p in PROBLEMS)
            self.assertTrue(all(tag(r) in valid for r in data(name)))

    def test_nearest_circulation_examples(self):
        for problem, link, pair, delta, common in [
                ('pairs', 18, (1285,1500), (-3*R,-2*R), '-210.223'),
                ('original', 2, (103,119), (-D,0), '-240.179')]:
            case = problem, ('narrow','0.0')
            row = labels(case)[link]
            self.assertEqual((int(row['alert']), int(row['accurate'])), pair)
            self.assertEqual(tuple(position(problem,i) for i in pair), delta)
            self.assertEqual(row['orientation'], 'same')
            values = assignments(case)
            for i in pair:
                self.assertEqual(values['facing',1][i], 0)
                self.assertEqual(round(values['far',1][i]*10**6,3), F(common))
        self.assertEqual([movement(records('pairs')[i]) for i in (1285,1500)],
                         [(0,-1,0,2), (0,0,0,2)])
        self.assertEqual([movement(records('original')[i]) for i in (103,119)],
                         [(0,0,1,0), (0,-1,0,-1)])
        closest = Counter((r['problem'],r['case']) for r in data('links')
                          if F(r['gap_um']) == display(R if r['problem']=='pairs' else D))
        self.assertEqual(closest, {('pairs','narrow'):6, ('pairs','wide'):2, ('original','narrow'):3})

    def test_unclassified_records_stay_outside(self):
        others = [r for r in data('readings') if r['group']=='other']
        self.assertEqual(len(others), 1831)
        edge = [r for r in others if abs(position('pairs',int(r['id']))) >= 3*R]
        self.assertEqual(len(edge), 4)
        for r in edge:
            i = int(r['id'])
            self.assertEqual((r['first'],r['second'],r['width_mm']), ('4','23','0.5'))
            self.assertEqual(position('pairs', i), 3*R)
            self.assertEqual(records('pairs')[i]['band'], 'open')
        at_zero = [r for i,r in records('pairs').items() if not position('pairs',i)]
        self.assertEqual(len(at_zero), 180)
        self.assertEqual(sum(r['group']=='accurate' for r in at_zero), 133)
        self.assertEqual(sum(r['first_result']==r['second_result']=='fail' for r in at_zero), 40)
        self.assertEqual(sum('unresolved' in (r['first_result'],r['second_result']) for r in at_zero), 7)
        self.assertEqual({i for i,r in records('original').items() if r['group']=='open'}, {7,19})
        self.assertEqual([position('original', i) for i in (7,19)], [0,0])
