"""Independent affine cycle audit of the joint bounds, including whole open intervals.

Use vertices for the two phases and the negative shifts. Each directed
edge is a difference constraint. Sum simple cycles, keeping strictness.
Intersect the resulting inequalities in x over each *entire* interval.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import unittest

from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_order_archive import ids
from tests.test_ring_unequal_archive import (configurations, data as earlier, raw_witness,
                                             routes)

# (constant, slope) in units of half a spacing, x = (1-δ)/δ.
CELLS = {'A': ((-1, 2), (1, -2)), 'B': ((-1, 0), (-1, 2)),
         'C': ((1, -2), (1, 0)), '-': ((-1, 0), (1, 0))}
MAX_Y, MAX_Z = (F(1, 2), 0), (1, 0)


@cache
def data(name):
    return table(name, 418)


@cache
def graph(common, family, crossings, targets):
    edges = defaultdict(list)

    def window(i, j, cell, n):
        (a, b), (c, d) = CELLS[cell]
        edges[i].append((j, (c+2*n, d, 0, 0, False)))
        edges[j].append((i, (-a-2*n, -b, 0, 0, True)))

    def bound(i, j, k, t):
        for u, v in ((i, j), (j, i)):
            edges[u].append((v, (0, 0, 2*k, 2*t, False)))

    for i, cell in enumerate(family, 1):
        window(0, i, cell, 0)
    starts = (3, 3) if common else (3, 5)
    for u in set(starts):
        bound(0, u, 1, 0)
        bound(0, u+1, 1, 0)
        bound(u, u+1, 0, 1)
    for i, u in enumerate(starts):
        for j, target in enumerate(targets):
            window(u+j, i+1, target, crossings[2*i+j])

    result = set()

    def walk(path, total):
        a, b, k, m, s = total
        for v, (c, d, h, n, strict) in edges[path[-1]]:
            nxt = a+c, b+d, k+h, m+n, s or strict
            if v == path[0]:
                result.add(nxt)
            elif v > path[0] and v not in path:
                walk((*path, v), nxt)

    for u in edges:
        walk((u,), (0, 0, 0, 0, False))
    return sorted(result)


def digits(p):
    return tuple(int(p[k]) for k in ('af', 'ab', 'bf', 'bb')), (p['facing'], p['far'])


def cycles(c, p):
    return graph(c['mode'] == 'common', c['family'], *digits(p))


def possible(costs, lo, hi, y, z):
    """Is any x in this open interval or singleton compatible with all cycles?"""
    left_closed = right_closed = lo == hi
    for a, b, k, m, strict in costs:
        base = a + k*y[0] + m*z[0]
        slope = b + k*y[1] + m*z[1]
        if not slope:
            if base < 0 or (strict and not base):
                return False
            continue
        cut = F(-base, slope)
        if slope > 0 and cut >= lo:
            left_closed = not strict and (cut > lo or left_closed)
            lo = cut
        if slope < 0 and cut <= hi:
            right_closed = not strict and (cut < hi or right_closed)
            hi = cut
        if hi < lo or (lo == hi and not (left_closed and right_closed)):
            return False
    return True


def above(costs, lo, hi, y, z):
    """All x in the piece are feasible for any simultaneous strict increases."""
    for a, b, k, m, strict in costs:
        base = a + k*y[0] + m*z[0]
        slope = b + k*y[1] + m*z[1]
        left, right = base + slope*lo, base + slope*hi
        if min(left, right) < 0 or (strict and k == m == 0 and left == right == 0):
            return False
    return True


def lines(row):
    return tuple((F(row[k+'_c']), F(row[k+'_m'])) for k in ('radius', 'mismatch'))


class Certificates(unittest.TestCase):
    def test_inputs(self):
        folder = DOCS/'r418'
        for name, digest in (('PLAN.md', '45c1d1c3ec1c4849571cc44322d991c731c5c42e97640a19dbfd679da2a9c3a9'),
                             ('inputs.sha256', '2ec94b43f70e1f328a902d3fc4837756a46d1cd28dafb3b00b35d0d45a6036f0')):
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        items = [line.split() for line in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(items), len({p for h, p in items})), (991, 991))
        for h, p in items:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(), h)

    def test_interval_logic(self):
        # A closed internal contact at x=1/4 survives, an open one does not.
        a = (-1, 4, 0, 0, False)
        b = (1, -4, 0, 0, False)
        t = F(1, 4)
        self.assertTrue(possible([a, b], 0, 1, MAX_Y, MAX_Z))
        self.assertTrue(possible([a, b], t, t, MAX_Y, MAX_Z))
        self.assertFalse(possible([a, b], t, 1, MAX_Y, MAX_Z))
        self.assertFalse(possible([a, b], 0, t, MAX_Y, MAX_Z))
        self.assertFalse(possible([a, (*b[:4], True)], 0, 1, MAX_Y, MAX_Z))
        self.assertTrue(above([(0, 0, 2, 0, True)], 0, 1, (0, 0), (0, 0)))
        self.assertFalse(above([(0, 0, 0, 0, True)], 0, 1, (0, 0), (0, 0)))

    def test_all_assignments(self):
        # Enumerate the full three-valued set, including pruned paths.
        for n, c in configurations().items():
            used = {digits(p) for p in routes(n)}
            self.assertEqual(len(used), len(routes(n)))
            for v in product((-1, 0, 1), repeat=4):
                f = int(c['df']) + v[0] - v[2]
                b = int(c['db']) + v[1] - v[3]
                if f != b or (c['kept'] == 'both' and f):
                    continue
                for t in product('ABC' if c['gaps'] == '1' else '-', repeat=2):
                    if (v, t) in used:
                        used.remove((v, t))
                    else:
                        costs = graph(c['mode'] == 'common', c['family'], v, t)
                        self.assertFalse(possible(costs, 0, F(1, 2), MAX_Y, MAX_Z))
            self.assertFalse(used)

    def test_lifted_separations(self):
        for p, row in zip(earlier('paths'), data('paths'), strict=True):
            self.assertEqual((row['path'], row['case_id']), (p['path'], p['case_id']))
            ns, refs = digits(p)
            terms = set()
            for i in (0, 2):
                for j, k in ((0, 1), (1, 0)):
                    a, b = CELLS[refs[j]][0]
                    u, v = CELLS[refs[k]][1]
                    terms.add((F(a-u, 2)+ns[i+j]-ns[i+k], F(b-v, 2)))
            saved = {tuple(map(F, q.split(','))) for q in row['mismatch'].split()}
            self.assertTrue(saved <= terms)
            for a, b in terms:
                self.assertTrue(any(c >= a and 2*c+d >= 2*a+b for c, d in saved))

    def test_joint_corners_over_whole_intervals(self):
        count = 0
        for row, prev in zip(data('bounds'), earlier('envelope'), strict=True):
            for k in ('case_id', 'lower', 'upper', 'singleton', 'x', 'delta'):
                self.assertEqual(row[k], prev[k])
            self.assertEqual(row['radius'], prev['infimum'])
            lo, hi, x = (F(row[k]) for k in ('lower', 'upper', 'x'))
            n = row['case_id']
            c = configurations()[n]
            test = {p['path']: cycles(c, p) for p in routes(n)}
            active = {k: costs for k, costs in test.items()
                      if possible(costs, lo, hi, MAX_Y, MAX_Z)}
            self.assertEqual(len(active), int(row['feasible_paths']))
            if not row['path']:
                self.assertFalse(active)
                self.assertFalse(any(row[k] for k in ('mismatch', 'radius', 'mismatch_attained',
                    'radius_attained', 'mismatch_c', 'mismatch_m', 'radius_c', 'radius_m')))
                continue
            count += 1
            y, z = lines(row)
            for line, key, cap in ((y, 'radius', MAX_Y[0]), (z, 'mismatch', 1)):
                self.assertEqual(row[key+'_attained'], '0')
                self.assertEqual((line[0]+line[1]*x)/(1+x), F(row[key]))
                self.assertLess(line[0]+line[1]*x, cap)
                for endpoint in (lo, hi):
                    self.assertTrue(0 <= line[0]+line[1]*endpoint <= cap)
            # Reject the two boundary faces even if the other allowance is maximal.
            for costs in active.values():
                self.assertFalse(possible(costs, lo, hi, y, MAX_Z))
                self.assertFalse(possible(costs, lo, hi, MAX_Y, z))
            self.assertTrue(above(active[row['path']], lo, hi, y, z))
        self.assertEqual((len(data('bounds')), count), (400, 236))


@cache
def limits(n, d):
    if not F(2, 3) < d < 1:
        return None
    x = (1-d)/d
    row, = [r for r in data('bounds') if r['case_id'] == n and
            (F(r['lower']) < x < F(r['upper']) or F(r['lower']) == x == F(r['upper']))]
    if row['path']:
        return tuple(d*(a+b*x) for a, b in lines(row))
    return None


def selected(row, m):
    d, r = F(row['delta']), F(row['radius'])
    found = set()
    for n, c in configurations().items():
        if all(c[k] == row[k] for k in ('mode', 'kept', 'gaps')):
            pair = limits(n, d)
            if pair and r > pair[0] and m > pair[1]:
                found.update(ids(c['geometries']))
    return found


def inspect_marks(test, selection, geo, saved):
    raw_witness(test, selection, geo, saved)
    for suffix in ('_a', '_b'):
        f, b = (F(saved[k+suffix]) for k in ('sf', 'sb'))
        test.assertEqual(f-b, F(saved['difference'+suffix]))
        test.assertLessEqual(abs(f-b), F(selection['mismatch']))


class Archive(unittest.TestCase):
    def test_slices(self):
        partitions = defaultdict(list)
        for i, r in enumerate(data('results'), 1):
            self.assertEqual(r['row'], str(i))
            prev = earlier('results')[int(r['prior'])-1]
            for k in ('mode', 'kept', 'gaps', 'radius', 'delta'):
                self.assertEqual(prev[k], r[k])
            d, radius = F(r['delta']), F(r['radius'])
            a, b, m = (F(r[k]) for k in ('lower', 'upper', 'mismatch'))
            self.assertEqual(m, (a+b)/2)
            self.assertTrue(0 <= a <= b <= d)
            self.assertEqual(r['singleton'], str(int(a == b)))
            for q in {m, (a+7*b)/8, (7*a+b)/8}:
                self.assertEqual(set(ids(r['geometries'])), selected(r, q))
            self.assertFalse(selected(r, 0))
            self.assertEqual(selected(r, 2*radius), set(ids(prev['geometries'])))
            self.assertEqual(selected(r, d), set(ids(prev['geometries'])))
            partitions[r['prior']].append((a, b))
        self.assertEqual(len(data('results')), 796)
        self.assertEqual(len(partitions), 228)
        for key, parts in partitions.items():
            d = F(earlier('results')[int(key)-1]['delta'])
            self.assertEqual((parts[0], parts[-1]), ((0, 0), (d, d)))
            self.assertTrue(all((a == b) == (i % 2 == 0) for i, (a, b) in enumerate(parts)))
            self.assertEqual([b for a, b in parts[:-1]], [a for a, b in parts[1:]])

    def test_witnesses(self):
        todo = {(r['row'], n) for r in data('results') for n in ids(r['geometries'])}
        self.assertEqual(len(todo), 1072)
        for w in data('witnesses'):
            n = int(w['geometry'])
            todo.remove((w['row'], n))
            r = data('results')[int(w['row'])-1]
            c = configurations()[w['case_id']]
            self.assertIn(n, ids(c['geometries']))
            for k in ('mode', 'kept', 'gaps'):
                self.assertEqual(c[k], r[k])
            inspect_marks(self, r, n, w)
        self.assertFalse(todo)

    def test_narrow(self):
        seen = set()
        for r in data('narrow'):
            d, radius, m = (F(r[k]) for k in ('delta', 'radius', 'mismatch'))
            n, = [i for i, c in configurations().items() if 1425 in ids(c['geometries'])
                  and all(c[k] == r[k] for k in ('mode', 'gaps', 'kept'))]
            seen.add((d, n, radius, m))
            v = limits(n, d)
            self.assertEqual(r['infimum'], str(v[1]) if v and radius > v[0] else '')
            accepted = 1425 in selected(r, m)
            self.assertEqual(int(r['conflict']), int(accepted))
            if accepted:
                inspect_marks(self, r, 1425, r)
            else:
                self.assertFalse(any(r[k] for k in r if k.endswith(('_a', '_b'))))
        self.assertEqual(len(seen), 252)
        for n, c in configurations().items():
            if 1425 in ids(c['geometries']):
                for d in (F(3, 4), F(4, 5), F(9, 10)):
                    for r, m in product((0, d/2), (0, d)):
                        self.assertIn((d, n, r, m), seen)

    def test_disjoint_and_signed(self):
        # R417 tests independently reconstruct each matching and covering
        # certificate, including subset enumeration. Reuse only exact matches.
        self.assertEqual(data('groups'), earlier('groups'))
        saved = {(r['geometries'], r['measurement'], r['horizontal']): r
                 for r in data('groups') if r['case'] == 'all' and r['problem'] == 'pairs'}
        self.assertEqual({r['geometries'] for r in data('results')}, {k[0] for k in saved})
        for r in data('results'):
            for h, m in product(('hidden', 'known'), ('position', 'combined')):
                tab = saved[r['geometries'], m, h]
                k = h if m == 'position' else 'signed'
                self.assertEqual((r[k], r[k+'_disjoint']), (tab['comparisons'], tab['disjoint']))
            self.assertEqual(int(r['signed']), 3 if 1425 in ids(r['geometries']) else 0)

    def test_reference_controls(self):
        self.assertTrue(all(not r['geometries'] for r in table('results', 416)
                            if r['kept'] in ('difference', 'both')))
        self.assertTrue(all(not r['geometries'] for r in data('results')
                            if not F(r['radius']) or not F(r['mismatch'])))
        self.assertTrue(all(not int(r['orders']) for r in data('groups')
                            if r['problem'] == 'original'))


if __name__ == '__main__':
    unittest.main()
