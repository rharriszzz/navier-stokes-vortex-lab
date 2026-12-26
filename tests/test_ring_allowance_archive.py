"""R399. Audit both bounds in the archive with only standard-library operations."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
from math import gcd
import unittest

from tests.test_ring_coexist_archive import (CASES, SITES, block, checks, dot, equations, expand,
                                             labels, mask, radii, read, reading, tag)
from tests.test_ring_consistent_archive import links as earlier, terms
from tests.test_ring_gain_archive import DOCS, ROOT, SIDES, table
from tests.test_ring_order_archive import PROBLEMS, ids, subset

JOINT = ('joint_links', 'joint_disjoint', 'disjoint_at_max_links', 'links_at_max_disjoint')
COUNTS = ('individual', 'separate', *JOINT)


@cache
def data(name):
    return table(name, 399)


@cache
def group(name, case):
    return [r for r in data(name) if tag(r) == case]


@cache
def families(case, side):
    return {int(r['family']): r for r in group('families', case) if r['side'] == side}


def linear_range(coefficients, bank, t):
    """Take the minimizing and maximizing corner explicitly in each coordinate."""
    bounds = [sorted((a*(h-t*q), a*(h+t*q))) for a, (h, q) in zip(coefficients, bank, strict=True)]
    return tuple(map(sum, zip(*bounds, strict=True)))


def contact(a, bank):
    low, high = linear_range(a, bank, 1)
    if high == low:
        if low:
            raise ValueError('fixed nonzero equation in full cover')
        return F(0)
    return abs(low+high)/(high-low)


def removed(bits):
    while bits:
        bit = bits & -bits
        yield bit
        bits ^= bit


@cache
def lifetimes(case, side):
    """Find the first feasible factor for all subsets without replaying the search.

    Propagate support bounds upward and construction bounds downward, one
    equation at a time. An immediate superset ends the maximality interval.
    """
    eq = equations(case, side)
    bank = radii(case, side)
    forbidden = {mask(pair) for pair, ok in checks(case, side).items() if not ok}
    forbidden.update(mask(ids(r['equations'])) for r in block('exclusions', case, side))
    valid = sorted(expand(eq, forbidden))
    low = {s: F(0) for s in valid}
    high = {s: F(5) for s in valid}  # Sentinel strictly above the domain.
    for i, row in eq.items():
        low[mask([i])] = contact(row, bank)
    witnesses = {}
    for i, p in families(case, side).items():
        order, w = ids(p['equations']), ids(p['weights'])
        t = F(p['factor'])
        support = mask(j for j, v in zip(order, w, strict=True) if v)
        s, met = mask(order), mask(ids(p['met']))
        low[support] = max(low[support], t)
        high[met] = min(high[met], t)
        witnesses[s] = i
    for s in valid:
        for b in removed(s):
            if low[s^b] > low[s]:
                low[s] = low[s^b]
    # Before inserting the assignment for s, death[s] considers only proper supersets.
    death = {s: F(5) for s in valid}
    maximal = {}
    for s in reversed(valid):
        high[s] = min(high[s], death[s])
        if low[s] != high[s] or high[s] > 4:
            raise ValueError(f'open factor for {case}, {side}, {s}')
        if high[s] < death[s]:
            i = witnesses[s]
            p = families(case, side)[i]
            if F(p['factor']) != high[s] or mask(ids(p['met'])) != s:
                raise ValueError('missing maximal assignment')
            maximal[i] = high[s], death[s]
        for b in removed(s):
            if high[s] < death[s^b]:
                death[s^b] = high[s]
    return len(valid), maximal


@cache
def products(case):
    result = {}
    for (i, (a, b)), (j, (c, d)) in product(*(lifetimes(case, s)[1].items() for s in SIDES)):
        if max(a, c) < min(b, d):
            result[i, j] = max(a, c), min(b, d)
    return result


def joint(case):
    return {(int(r['facing']), int(r['far'])): r for r in group('bounds', case) if r['kind']=='joint'}


def scores(case, t):
    # Discard products already superseded, even though their assignments still exist.
    cells = joint(case)
    available = [(int(cells[k]['count']), int(cells[k]['disjoint']))
                 for k, (start, end) in products(case).items() if start <= t < end]
    n, m = map(max, zip(*available, strict=True))
    return n, m, max(b for a, b in available if a == n), max(a for a, b in available if b == m)


class Evidence(unittest.TestCase):
    def test_manifest(self):
        folder = DOCS/'r399'
        expected = {'PLAN.md':'91d5e43b8f73563fd88b05be2c067b198a12e518995c4ce0540a270e0c07c02c',
                    'inputs.sha256':'8563f3a4b9baf9b4f64a24c7f36d5d079e6c120762242bae6354bfd826b1d05c'}
        for name, digest in expected.items():
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        inputs = [v.split() for v in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(inputs), len({k for h, k in inputs})), (597, 597))
        for h, k in inputs:
            self.assertEqual(sha256((ROOT/k).read_bytes()).hexdigest(), h)

    def test_individual_factors_from_both_ends(self):
        for case in CASES:
            records = labels(case)
            thresholds = group('thresholds', case)
            self.assertEqual([int(r['link']) for r in thresholds], list(records))
            for r in thresholds:
                saved = records[int(r['link'])]
                a, b = int(r['alert']), int(r['accurate'])
                for col in ('alert', 'accurate', 'orientation'):
                    self.assertEqual(r[col], saved[col])
                self.assertIn(r['orientation'], ['same', 'both'] if case[0]=='pairs' else ['same'])
                sign = 1 if r['orientation']=='same' else -1
                first = []
                for side in SIDES:
                    v = terms(case[0], a, b, side, sign)
                    self.assertEqual(F(r[side]), v[-2])
                    first.append(v[-2])
                self.assertEqual(max(first), F(r['factor']))
                self.assertEqual(F(earlier(case[0])[a,b]['signed_factor']), max(first))
                self.assertTrue(0 < max(first) <= 4)

    def test_each_assignment_and_separating_combination(self):
        for case, s in product(CASES, SIDES):
            eq, bank = equations(case, s), radii(case, s)
            entries = families(case, s)
            self.assertEqual(list(entries), list(range(1, len(entries)+1)))
            self.assertEqual(len(entries), len({r['equations'] for r in entries.values()}))
            for p in entries.values():
                order, weights = ids(p['equations']), ids(p['weights'])
                self.assertEqual(order, sorted(set(order)))
                self.assertEqual(len(order), len(weights))
                x, t = read(p['values']), F(p['factor'])
                self.assertTrue(0 <= t <= 4)
                self.assertEqual(len(x), 16)
                for v, (h, q) in zip(x, bank, strict=True):
                    self.assertTrue(h-t*q <= v <= h+t*q)
                met = {i for i, a in eq.items() if not dot(a, x)}
                self.assertEqual(ids(p['met']), sorted(met))
                self.assertTrue(set(order) <= met)
                if not t:
                    self.assertFalse(any(weights))
                    continue
                self.assertEqual(gcd(*weights), 1)
                row = [dot(weights, column) for column in zip(*(eq[i] for i in order), strict=True)]
                low, high = linear_range(row, bank, t)
                self.assertEqual(low, 0)
                self.assertGreater(high, 0)
                self.assertGreater(linear_range(row, bank, t*(1-F(1, 10**90)))[0], 0)

    def test_all_subset_bounds_meet(self):
        total = 0
        for case, side in product(CASES, SIDES):
            count, windows = lifetimes(case, side)
            total += count
            self.assertTrue(all(0 <= a < b and a <= 4 for a, b in windows.values()))
            for r in families(case, side).values():
                self.assertEqual(r['side'], side)
        self.assertEqual(total, 98594)

    def test_all_family_products(self):
        for case in CASES:
            cells = joint(case)
            self.assertEqual(cells.keys(), products(case).keys())
            for k, (first, end) in products(case).items():
                self.assertEqual(F(cells[k]['factor']), first)
                self.assertLess(first, end)
            self.assertEqual(len(group('bounds', case)), len(cells)+5)

    def test_individual_and_common_certificates(self):
        for case in CASES:
            records = labels(case)
            factors = {int(r['link']): F(r['factor']) for r in group('thresholds', case)}
            for r in group('bounds', case):
                if r['kind'] == 'individual':
                    self.assertFalse(r['facing']+r['far'])
                    expected = {i for i, v in factors.items() if v <= F(r['factor'])}
                else:
                    self.assertEqual(r['kind'], 'joint')
                    allowed = {s: ids(families(case, s)[int(r[s])]['met']) for s in SIDES}
                    expected = {i for i, v in records.items() if all(int(v[s]) in allowed[s] for s in SIDES)}
                self.assertEqual(ids(r['links']), sorted(expected))
                self.assertEqual(int(r['count']), len(expected))
                chosen = ids(r['matching'])
                self.assertTrue(set(chosen) <= expected)
                self.assertEqual(len(chosen), int(r['disjoint']))
                self.assertEqual(len({records[i][k] for i in chosen for k in ('alert','accurate')}), 2*len(chosen))
                a, b = ids(r['cover_alert']), ids(r['cover_accurate'])
                self.assertEqual(len(set(a))+len(set(b)), len(chosen))
                self.assertEqual(len(a)+len(b), len(chosen))
                self.assertTrue(all(int(records[i]['alert']) in a or int(records[i]['accurate']) in b
                                    for i in expected))


@cache
def evaluated(case, side, family, group_name):
    terms_ = read(families(case, side)[family]['values'])
    return {i: reading(case, i, side, terms_) for i in subset(case[0], group_name, case[1])}


def collisions(case, pair):
    """Regroup original readings without using the link graph or its orientations."""
    by_value = defaultdict(lambda: [[], []])
    observations = {}
    for index, label in enumerate(('alert', 'accurate')):
        a, b = [evaluated(case, side, i, label) for side, i in zip(SIDES, pair, strict=True)]
        for k in a:
            v = observations[k] = a[k], b[k]
            key = min(v, (-v[0], -v[1])) if case[0] == 'pairs' else v
            by_value[key][index].append(k)
    edges = {link for left, right in by_value.values() for link in product(left, right)}
    minority = sum(min(len(a), len(b)) for a, b in by_value.values())
    return edges, minority, observations


class Counts(unittest.TestCase):
    def test_common_readings_and_minimum_mistakes(self):
        for case in CASES:
            records = labels(case)
            values = group('readings', case)
            saved = {(int(r['facing_family']), int(r['far_family']), int(r['link'])): r for r in values}
            self.assertEqual(len(values), len(saved))
            for (i, j), r in joint(case).items():
                edges, minority, actual = collisions(case, (i, j))
                self.assertEqual(minority, int(r['disjoint']))
                self.assertEqual(len(edges), int(r['count']))
                for k in ids(r['links']):
                    row = saved.pop((i, j, k))
                    a, b = int(records[k]['alert']), int(records[k]['accurate'])
                    edges.remove((a, b))
                    self.assertEqual(int(row['selected']), k in ids(r['matching']))
                    self.assertEqual(actual[a], tuple(F(row[s]) for s in SIDES))
                    d = 1 if records[k]['orientation']=='same' else -1
                    self.assertEqual(actual[a], tuple(d*v for v in actual[b]))
                self.assertFalse(edges)
            self.assertFalse(saved)

    def test_full_products_equal_r398(self):
        for case in CASES:
            old = [r for r in block('bounds', case) if r['kind']=='joint']
            new = [r for k, r in joint(case).items() if products(case)[k][1] > 4]
            for fields in (('links', 'count', 'disjoint'), ('matching', 'cover_alert', 'cover_accurate')):
                self.assertCountEqual([tuple(r[k] for k in fields) for r in old],
                                      [tuple(r[k] for k in fields) for r in new])

    def test_each_probe_and_endpoint(self):
        for case in CASES:
            entries = group('summary', case)
            self.assertEqual([int(r['factor']) for r in entries], list(range(5)))
            separate = {int(r['factor']): r for r in group('bounds', case) if r['kind']=='individual'}
            self.assertEqual(set(separate), set(range(5)))
            last = (0, 0, 0, 0)
            for t, r in enumerate(entries):
                first = tuple(int(separate[t][c]) for c in ['count', 'disjoint'])
                expected = (*first, *scores(case, t))
                self.assertEqual(expected, tuple(int(r[k]) for k in COUNTS))
                self.assertTrue(all(v >= u for v, u in zip(expected[:4], last, strict=True)))
                self.assertGreaterEqual(expected[0], expected[2])
                self.assertGreaterEqual(expected[1], expected[3])
                self.assertEqual(expected[3] == expected[4], expected[2] == expected[5])
                last = expected[:4]
            original, = block('summary', case)
            self.assertEqual(last, tuple(int(original[k]) for k in COUNTS[:4]))
            self.assertEqual([int(entries[0][k]) for k in COUNTS], [0]*len(COUNTS))

    def test_sums_of_independent_maps(self):
        for p in PROBLEMS:
            rows = group('summary', (p, ('all','')))
            self.assertEqual([int(r['factor']) for r in rows], list(range(5)))
            for t, total in enumerate(rows):
                for k in COUNTS:
                    self.assertEqual(int(total[k]), sum(int(group('summary',(p,s))[t][k]) for s in SITES))

    def test_all_changes_including_ties(self):
        for p, site in product(PROBLEMS, [*SITES, ('all','')]):
            cases = [(p, s) for s in SITES] if site[0]=='all' else [(p, site)]
            # Include both starts and ends from the independent subset calculation.
            times = sorted({t for k in cases for interval in products(k).values() for t in interval if t <= 4})
            result = []
            for t in times:
                counts = tuple(map(sum, zip(*(scores(k, t) for k in cases), strict=True)))
                if not result or counts != result[-1][1]:
                    result.append((t, counts))
            saved = [(F(r['factor']), tuple(int(r[k]) for k in JOINT)) for r in group('steps', (p,site))]
            self.assertEqual(result, saved)
            self.assertEqual(result[0], (0, (0,0,0,0)))
            for (s, before), (t, after) in zip(result, result[1:]):
                self.assertLess(s, t)
                self.assertLessEqual(before[0], after[0])
                self.assertLessEqual(before[1], after[1])


class Report(unittest.TestCase):
    def test_complete_archive_and_display_precision(self):
        counts = dict(thresholds=426, families=946, bounds=924, readings=11449, summary=110, steps=172)
        self.assertEqual({f.stem: len(data(f.stem)) for f in (DOCS/'r399').glob('*.csv')}, counts)
        all_maps = set(product(PROBLEMS, [('all', '')]))
        for name in counts:
            valid = set(CASES) | (all_maps if name in ('steps', 'summary') else set())
            self.assertTrue(all(tag(r) in valid for r in data(name)))
            if name != 'readings':
                for r in data(name):
                    self.assertLessEqual(abs(25*F(r['factor'])-F(r['percent'])), F(1, 2*10**9))
        self.assertEqual(sum(counts.values()), 14027)
        self.assertEqual(sum(any(read(p['values'])[6:]) for p in data('families')), 906)
        self.assertEqual(len([r for r in data('bounds') if r['kind']=='joint']), 824)
        self.assertEqual(sum(len(families(case, s)) for case, s in product(CASES, SIDES)), 946)

    def test_first_match_and_tradeoff(self):
        from tests.test_ring_order_archive import records
        case = 'pairs', ('narrow', '0.5')
        first = min(F(r['factor']) for r in data('thresholds') if r['problem']=='pairs')
        self.assertTrue(F('11.09') < 25*first < F('11.10'))
        self.assertEqual(scores(case, first), (3,2,2,3))
        self.assertEqual(scores(case, F(1, 2)), (12,7,4,9))
        self.assertEqual(joint(case)[2,277]['links'], '29 42 46')
        self.assertEqual(joint(case)[2,277]['matching'], '29 42')
        for k, expected in [((2,243), (12,4)), ((2,270), (9,7))]:
            row = joint(case)[k]
            self.assertLessEqual(F(row['factor']), F(1,2))
            self.assertEqual((int(row['count']),int(row['disjoint'])), expected)
        r = labels(case)[29]
        i, j = int(r['alert']), int(r['accurate'])
        left, right = records('pairs')[i], records('pairs')[j]
        self.assertEqual((left['first'], right['first'], left['second'], right['second']), ('9','6','13','13'))
        self.assertEqual(left['facing'],right['facing'])
        self.assertEqual([round(F(v['percent']), 4) for v in (left,right)], [F('2.1200'), F('1.0812')])
        self.assertEqual([round(10**6*F(v['far']), 3) for v in (left,right)], [F('143.884'), F('152.864')])
        distance = 10**6*(F(right['far'])-F(left['far']))
        low, high = linear_range(equations(case, 'far')[2], radii(case, 'far'), 4)
        radius = 10**6*(high-low)/2
        self.assertEqual((round(distance, 6),round(radius, 6)), (F('8.980482'), F('80.973579')))
        self.assertEqual(first, 4*distance/radius)
        self.assertEqual(round(distance-F('0.11')*radius, 6), F('0.073389'))
        rows = [r for r in group('readings', case) if (r['facing_family'],r['far_family'],r['link'])
                == ('2','277','29')]
        sample, = rows
        self.assertEqual([round(10**6*F(sample[s]), 3) for s in SIDES], [F('1107.373'), F('152.734')])

    def test_totals_and_last_events(self):
        for p, all_links, disjoint in [('pairs', [0,100,178,241,274], [0,29,44,59,66]),
                                       ('original', [0,18,30,37,49], [0,18,18,25,37])]:
            rows = group('summary', (p, ('all','')))
            self.assertEqual([int(v['joint_links']) for v in rows], all_links)
            self.assertEqual([int(v['joint_disjoint']) for v in rows], disjoint)
            steps = group('steps', (p, ('all','')))
            t = min(F(r['factor']) for r in steps if int(r['joint_disjoint'])==disjoint[-1])
            self.assertEqual(round(25*t, 4), F('91.6142') if p=='pairs' else F('91.7296'))
            self.assertEqual(round(25*F(steps[-1]['factor']), 4), F('91.7296'))
        thresholds = [r for r in data('thresholds') if r['problem']=='pairs']
        self.assertEqual(sum(F(r['factor'])>3 for r in thresholds), 95)
        self.assertEqual(sum(r['orientation']=='both' for r in thresholds), 77)
        self.assertTrue(all(r['case']=='narrow' for r in thresholds if F(r['factor'])<=2))
        self.assertTrue(all(r['case']=='wide' for r in data('steps') if r['problem']=='pairs'
                            and r['case']!='all' and F(r['factor'])>3
                            and int(r['joint_disjoint'])>scores(tag(r), 3)[1]))
        self.assertEqual(scores(('pairs', ('wide','0.5')), 4), (4,3,2,3))
