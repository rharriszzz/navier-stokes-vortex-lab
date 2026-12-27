"""Independent R407 checks from raw distances, archived displacements and signed ranges.

Standard library and earlier independent readers only. No production
rounding, span intersection, matching or readout code enters this check.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import pairwise, product
from math import gcd
import unittest

from tests.test_ring_coexist_archive import CASES, SITES, tag
from tests.test_ring_contact_archive import MODES, ends, lookup, products
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_order_archive import PROBLEMS, ids, records
from tests.test_ring_reuse_archive import ordered
from tests.test_ring_separation_archive import D, R, classes, coordinates, rebuild

ANY = ('all', '')
ENDPOINTS = ('first_a', 'second_a', 'first_b', 'second_b')
WIDE = F(3, 4)
START = F(1, 6)


def data(name):
    return table(name, 407)


def probes(values):
    for a, b in pairwise(values):
        yield a
        yield (a+b)/2
    yield values[-1]


def cuts():
    # Extend below the search to check the unclipped first band.
    # Tie lines cross at 1/k or 2/k. A crossing with the seam is at 2/(odd k).
    return sorted({F(1, 7), START, WIDE, F(3), F(5)} |
                  {F(distance, k) for distance in (1, 2) for k in range(1, 7*distance+1)})


def nearest(s, d, phase):
    # Minimize the distance to each raw mark. At equality use the higher one.
    return min(range(-9, 10), key=lambda n: (abs(s - (phase+n*d)), -n))


@cache
def raw(d, phase):
    return tuple(nearest(s, d, phase) for s in (-1, 0, 1))


def gaps(indices):
    a, b, c = indices
    return b-a, c-b


def span(row):
    return F(row['lo']), F(row['hi']) if row['hi'] else None


def available(row, d):
    a, b = span(row)
    return a < d and (b is None or d < b)


def events(d):
    return sorted({F(0), d} | {(s+d/2) % d for s in (-1, 0, 1)})


@cache
def axis_book():
    return {int(r['axis']): (int(r['negative']), int(r['positive'])) for r in data('axes')}


@cache
def grids():
    return {int(r['band']): tuple(axis_book()[int(r[k])] for k in ('x_axis', 'z_axis'))
            for r in data('bands')}


@cache
def orders():
    return {int(r['number']): r for r in table('orders', 405)}


def length(row, prefix, root):
    x, z, d = (int(row[prefix+t]) for t in ('_x', '_z', '_den'))
    return F(x*D+z*root, D*d)


class Inputs(unittest.TestCase):
    def test_bound_sources(self):
        folder = DOCS/'r407'
        for name, expected in [('PLAN.md', '6e12988b0ecae4222b16b3aa112e9134af990c03a3675306a6b8bd87e95fe392'),
                               ('inputs.sha256', '221c88d206b7980f7c5cdd5b995b296168c0284eba4acbb5a6ea0c0ef72ca4e3')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), expected)
        paths = [line.split() for line in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(paths), len({p for h, p in paths})), (763, 763))
        for digest, path in paths:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)

    def test_signed_links_and_exclusions(self):
        self.assertEqual(len(orders()), 31230)
        self.assertEqual(len(coordinates()), 250)
        by_case = defaultdict(list)
        for n, r in enumerate(table('orders', 405), 1):
            self.assertEqual(n, int(r['number']))
            by_case[tag(r)].append(r)
        self.assertEqual(set(by_case), set(CASES))
        for case in CASES:
            signs = (1, -1) if case[0] == 'pairs' else (1,)
            todo = set(product(*classes(case), signs))
            positions, signed = rebuild(case)[:2]
            self.assertFalse(positions)  # no equality even after subtracting the two true movements
            families = list(products(case, 'combined'))
            for r in by_case[case]:
                i, j, s = ordered(r)
                todo.remove((i, j, s))
                allowed = signed.get((i, j)) == s
                self.assertEqual(r['circulation_link'], str(lookup(case)[i, j]) if allowed else '')
                if allowed:
                    valid = ['/'.join(pair) for pair, f in families
                             if f[i] == tuple(s*x for x in f[j])]
                    self.assertTrue(valid)
                    self.assertEqual(valid, r['products'].split())
                else:
                    self.assertEqual(r['products'], '')
            self.assertFalse(todo)
        for p, labels, count in [('pairs', dict(alert=146, accurate=1023, other=1831), 377),
                                 ('original', dict(alert=100, accurate=138, open=2, unchanged=10), 49)]:
            self.assertEqual(Counter(r['group'] for r in records(p).values()), labels)
            self.assertEqual(sum(len(rebuild(c)[1]) for c in CASES if c[0] == p), count)

    def test_projection_and_decimals(self):
        self.assertTrue(R**2 < 3*D**2 < (R+1)**2)
        # At both bounding roots, all possible components have the same strict order.
        lattice = list(product(range(-12, 13), repeat=2))
        ranks = []
        for root in (R, R+1):
            codes = {D*x+root*z: (x, z) for x, z in lattice}
            self.assertEqual(len(codes), len(lattice))
            ranks.append([codes[k] for k in sorted(codes)])
        self.assertEqual(*ranks)
        for name in ('geometry', 'summary', 'wide'):
            for r in data(name):
                for p in (k[:-4] for k in r if k.endswith('_den')):
                    x, z, d, text = (r[p+t] for t in ('_x', '_z', '_den', '_um'))
                    if not d:
                        self.assertFalse(x or z or text)
                        continue
                    self.assertGreater(int(d), 0)
                    self.assertEqual(gcd(int(x), int(z), int(d)), 1)
                    self.assertRegex(text, r'^-?\d+\.\d{9}$')
                    for root in (R, R+1):
                        value = length(r, p, root)*10**9 + F(1, 2)
                        self.assertEqual(F(text)*10**9, value//1)


class PhaseSweep(unittest.TestCase):
    def test_axis_and_joint_coverage(self):
        self.assertEqual(list(axis_book()), list(range(1, 20)))
        self.assertEqual(list(grids()), list(range(1, 80)))
        self.assertEqual(len(set(axis_book().values())), len(data('axes')))
        self.assertEqual(len(set(grids().values())), len(data('bands')))
        events_d = cuts()
        for r in data('axes')+data('bands'):
            lower, upper = span(r)
            self.assertIn(lower, events_d)
            if upper is not None:
                self.assertIn(upper, events_d)
                self.assertLess(lower, upper)
        union = set()
        for d in probes(events_d):
            actual = set()
            for phi in probes(events(d)):
                if phi == d:
                    continue
                values = raw(d, phi)
                self.assertTrue(all(abs(n) < 9 for n in values))
                actual.add(gaps(values))
            saved = {axis_book()[int(r['axis'])] for r in data('axes') if available(r, d)}
            self.assertEqual(saved, {t for t in actual if max(t) <= 6})
            if d >= START:
                self.assertEqual(saved, actual)
            expected = set(product(saved, repeat=2))
            active = {grids()[int(r['band'])] for r in data('bands') if available(r, d)}
            self.assertEqual(expected, active)
            union.update(expected)
        self.assertEqual(union, set(grids().values()))

    def test_ties_and_each_side_in_both_axes(self):
        coincident = Counter()
        for d in probes(cuts()):
            if d < START:
                continue
            joints = set()
            probes_d = list(probes(events(d)))[:-1]
            for phi in probes_d:
                m = raw(d, phi)
                ties = 0
                for s, n in zip((-1, 0, 1), m, strict=True):
                    e = phi+n*d-s
                    self.assertTrue(-d/2 < e <= d/2)
                    ties += e == d/2
                coincident[ties] += 1
            for x, z in product(probes_d, repeat=2):
                joints.add((gaps(raw(d, x)), gaps(raw(d, z))))
            self.assertEqual(joints, {grids()[int(r['band'])] for r in data('bands') if available(r, d)})
        self.assertEqual(set(coincident), {0, 1, 2, 3})

    def check_example(self, r, axis, prefix):
        d = F(r['delta'])
        lo, hi, phase = (F(r[prefix+k]) for k in ('lower', 'upper', 'phase'))
        self.assertEqual(phase, ((lo+hi)/2) % d)
        self.assertEqual(tuple(ids(r[prefix+'raw'])), raw(d, phase))
        self.assertTrue(-d/2 <= lo < hi <= d/2)
        self.assertEqual(gaps(raw(d, phase)), axis)
        knots = sorted(set(events(d)) | {lo % d, hi % d})
        for phi in probes(knots):
            if phi < d:
                inside = lo < phi <= hi or lo < phi-d <= hi
                self.assertEqual(gaps(raw(d, phi)) == axis, inside)

    def test_all_witnesses_and_arcs(self):
        for r in data('axes'):
            self.assertTrue(available(r, F(r['delta'])))
            self.check_example(r, axis_book()[int(r['axis'])], '')
        for r in data('bands')+data('wide'):
            k = int(r['band'])
            self.assertTrue(available(data('bands')[k-1], F(r['delta'])))
            for prefix, axis in zip(('x_', 'z_'), grids()[k], strict=True):
                self.check_example(r, axis, prefix)

    def test_largest_and_smallest_steps(self):
        self.assertEqual(raw(F(3), F(0)), (0, 0, 0))
        self.assertEqual({gaps(raw(START, t)) for t in probes(events(START))}, {(6, 6)})
        for site in SITES:
            for i in range(25):
                self.assertEqual({nearest(s, F(3), F(0)) for s in coordinates()[site, str(i)]}, {0})


def displacement(case, i, pattern):
    """Use the actual x,z assigned to each side, never the tracing index formula."""
    a, b = (coordinates()[case[1], str(t)] for t in ends(case[0], i))
    # Positions at 0, 1, −1. Python's final element supplies the negative index.
    maps = [(0, positive, -negative) for negative, positive in pattern]*2
    return tuple(m[v]-m[u] for u, v, m in zip(a, b, maps, strict=True))


def project(steps):
    x, z, u, v = steps
    return D*x + R*z, D*u + R*v


@cache
def regroup():
    """Index accurate drawings by the two signed projections, then look up alerts."""
    ledger = defaultdict(dict)
    for n, r in orders().items():
        ledger[tag(r)][ordered(r)] = n
    result = defaultdict(list)
    for k, pattern in grids().items():
        for case in CASES:
            alert, accurate = classes(case)
            bins = defaultdict(list)
            for j in accurate:
                f, b = project(displacement(case, j, pattern))
                bins[f, b].append((j, 1))
                if case[0] == 'pairs':
                    bins[-f, -b].append((j, -1))
            for i in alert:
                for j, s in bins[project(displacement(case, i, pattern))]:
                    result[ledger[case][i, j, s]].append(k)
    return result


@cache
def costs():
    lower = {int(r['band']): span(r)[0] for r in data('bands')}
    out = {}
    for n, matches in regroup().items():
        best = min(lower[k] for k in matches)
        out[n] = best, [k for k in matches if lower[k] == best]
    return out


def moves(n, k):
    r = orders()[n]
    i, j, s = ordered(r)
    a, b = (displacement(tag(r), index, grids()[k]) for index in (i, j))
    return a, tuple(s*x for x in b)


class Matching(unittest.TestCase):
    def test_every_order_and_bound(self):
        self.assertEqual(set(regroup()), set(range(1, 31231)))
        geo = data('geometry')
        self.assertEqual(len(geo), 3290)
        for n, (r, old) in enumerate(zip(geo, table('bounds', 405), strict=True), 1):
            self.assertEqual(int(r['geometry']), n)
            for k in ('geometry', 'problem', 'order', *ENDPOINTS):
                self.assertEqual(r[k], old[k])
            infimum = F(r['inf_um'])
            for root in (R, R+1):
                h = length(old, 'zero_h', root)
                self.assertEqual(length(r, 'zero_h', root), h)
                scale = F(D+root, 2*D)
                self.assertLess(START*scale, h)
                self.assertGreaterEqual(infimum*scale, h)
            possible = [data('bands')[k-1] for k in ids(r['bands'])]
            self.assertFalse(any(available(b, infimum) for b in possible))
            self.assertTrue(any(available(b, F(3)) for b in possible))
            self.assertIn(infimum, (1, 2))
        seen = set()
        for n, r in orders().items():
            k = int(r['geometry'])
            seen.add(k)
            g = geo[k-1]
            i, j, s = ordered(r)
            self.assertEqual((r['problem'], r['order']), (g['problem'], g['order']))
            self.assertEqual(tuple(int(g[k]) for k in ENDPOINTS),
                             ends(r['problem'], i)+ends(r['problem'], j))
            self.assertEqual(ids(g['bands']), regroup()[n])
            self.assertEqual((F(g['inf_um']), ids(g['first_bands'])), costs()[n])
        self.assertEqual(seen, set(range(1, 3291)))

    def test_each_pattern_and_exclusion(self):
        expected = defaultdict(Counter)
        for n, ks in regroup().items():
            r = orders()[n]
            for k in ks:
                expected[k][r['problem']+'_position'] += 1
                if r['circulation_link']:
                    expected[k][r['problem']+'_combined'] += 1
        for k, r in enumerate(data('bands'), 1):
            self.assertEqual(int(r['band']), k)
            for p, mode in product(PROBLEMS, MODES):
                key = p+'_'+mode
                self.assertEqual(int(r[key]), expected[k][key])
            if span(r)[0] < 1:
                self.assertFalse(expected[k])
        self.assertTrue(all(not any(available(row, WIDE) for row in
                                     (data('bands')[k-1] for k in ks))
                            for ks in set(map(tuple, regroup().values()))))

    def test_first_limits_scopes_and_all_ties(self):
        todo = set(product(PROBLEMS, (*SITES, ANY), MODES))
        source = {(tag(r), r['measurement']): r for r in table('summary', 405)}
        flags = defaultdict(set)
        two = {k for k, r in enumerate(data('bands'), 1) if available(r, F(2))}
        for r in data('summary'):
            p, site = tag(r)
            mode = r['measurement']
            todo.remove((p, site, mode))
            same = [n for n, e in orders().items() if e['problem'] == p and
                    (site == ANY or tag(e)[1] == site)]
            pool = [n for n in same if mode == 'position' or orders()[n]['circulation_link']]
            self.assertEqual(int(r['orders']), len(same))
            self.assertEqual(int(r['comparisons']), len({ordered(orders()[n])[:2] for n in same}))
            self.assertEqual(int(r['eligible']), len(pool))
            self.assertEqual(bool(pool), mode != 'combined' or site[0] != 'upper')
            for k in ('zero_h_x', 'zero_h_z', 'zero_h_den', 'zero_h_um'):
                self.assertEqual(r[k], source[(p, site), mode][k])
            best = min((costs()[n][0] for n in pool), default=None)
            self.assertEqual(r['inf_um'], str(best) if pool else '')
            self.assertEqual(r['attained'], 'no' if pool else 'no link')
            wins = [n for n in pool if costs()[n][0] == best]
            self.assertEqual(int(r['first_orders']), len(wins))
            self.assertEqual(int(r['first_comparisons']), len({ordered(orders()[n])[:2] for n in wins}))
            self.assertEqual(int(r['first_maps']), len({tag(orders()[n]) for n in wins}))
            self.assertEqual(ids(r['first_bands']), sorted({k for n in wins for k in costs()[n][1]}))
            self.assertEqual(int(r['orders_at_two']), sum(bool(two.intersection(regroup()[n])) for n in pool))
            motions = Counter()
            for n in wins:
                flags[n].add(('all_' if site == ANY else 'map_')+mode)
                motions.update({bool(any(moves(n, k)[0])) for k in costs()[n][1]})
            self.assertEqual((int(r['zero_motion']), int(r['any_motion'])), (motions[False], motions[True]))
        self.assertFalse(todo)
        for row in data('ties'):
            n = int(row['number'])
            self.assertEqual(flags.pop(n), {k for k, v in row.items()
                                           if k.startswith(('map_', 'all_')) and v == '1'})
        self.assertFalse(flags)

    def test_each_signed_witness(self):
        for r in data('ties'):
            n = int(r['number'])
            source = orders()[n]
            for field in ('geometry', 'problem', 'case', 'width_mm', 'alert', 'accurate',
                          'order', 'circulation_link', 'products'):
                self.assertEqual(r[field], source[field])
            i, j, s = ordered(r)
            self.assertEqual(tuple(int(r[k]) for k in ENDPOINTS),
                             ends(r['problem'], i)+ends(r['problem'], j))
            if r['problem'] == 'original':
                self.assertEqual((r['first_a'], r['first_b'], s), ('0', '0', 1))
            self.assertEqual((F(r['inf_um']), ids(r['first_bands'])), costs()[n])
            for k, step in zip(ids(r['first_bands']), r['steps'].split(' | '), strict=True):
                self.assertEqual(moves(n, k), (tuple(ids(step)),)*2)

    def test_wide_all_phases_and_first_return(self):
        selected = {n for n, r in orders().items() if r['case'] == 'wide' and r['geometry'] == '1216'}
        self.assertEqual(selected, {22246, 25396, 28336})
        bands = {int(b['band']) for b in data('bands') if available(b, WIDE)}
        self.assertEqual(len(bands), 9)
        todo = set(product(selected, bands))
        gaps_um = set()
        for r in data('wide'):
            n, k = int(r['number']), int(r['band'])
            todo.remove((n, k))
            self.assertEqual(F(r['delta']), WIDE)
            for field in ('geometry', 'problem', 'case', 'width_mm', 'alert', 'accurate',
                          'order', 'circulation_link'):
                self.assertEqual(r[field], orders()[n][field])
            self.assertTrue(r['circulation_link'])
            i, j, s = ordered(r)
            self.assertEqual((ends('pairs', i), ends('pairs', j), s), ((13, 17), (12, 23), -1))
            a, b = moves(n, k)
            self.assertEqual((a, b), (tuple(ids(r['steps_a'])), tuple(ids(r['steps_b']))))
            self.assertEqual(a[2:], b[2:])
            self.assertTrue(a[0] < 0 < b[0])
            for root in (R, R+1):
                for prefix, (x, z) in [('facing_a', a[:2]), ('facing_b', b[:2]), ('far', a[2:])]:
                    self.assertEqual(length(r, prefix, root), WIDE*(x+F(root*z, D))/2)
                gap = length(r, 'facing_b', root)-length(r, 'facing_a', root)
                self.assertEqual(gap, length(r, 'gap', root))
                self.assertGreater(gap, 0)
                gaps_um.add(gap)
        self.assertFalse(todo)
        self.assertEqual(min(gaps_um), F(3, 8)*(2-F(R+1, D)))
        for n in selected:
            self.assertEqual({grids()[k] for k in regroup()[n]},
                             {((1, 0), (1, 1)), ((0, 0), (0, 0)), ((1, 0), (0, 0))})
            self.assertFalse(any(available(data('bands')[k-1], F(2)) for k in regroup()[n]))

    def test_first_signed_movements_by_side_and_increment(self):
        for problem, summary, counts, lost in (
                ('pairs', {(0,): 30, (1,): 60, (2,): 16}, dict(lower=4, narrow=92, wide=10),
                 {389, 2663, 3743, 4623, 22246, 25396, 28336}),
                ('original', {(0,): 21, (1,): 6, (0, 1): 6}, dict(narrow=27, wide=6), set())):
            found, sites, at_two = Counter(), Counter(), set()
            for n, (d, first) in costs().items():
                r = orders()[n]
                if r['problem'] != problem or not r['circulation_link'] or d != 1:
                    continue
                sites[r['case']] += 1
                choices = set()
                for k in first:
                    a, b = moves(n, k)
                    self.assertEqual(a, b)
                    choices.add(int(any(a[:2])) + int(any(a[2:])))
                found[tuple(sorted(choices))] += 1
                if not any(available(data('bands')[k-1], F(2)) for k in regroup()[n]):
                    at_two.add(n)
            self.assertEqual(found, summary)
            self.assertEqual(sites, counts)
            self.assertEqual(at_two, lost)
