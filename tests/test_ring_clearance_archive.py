"""R408 controls from distances to marks and the original tracing coordinates.

These checks use only the standard library and earlier independent readers.
The scope minima are rebuilt from individual orders, not from the summaries.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import pairwise, product
from math import gcd
import unittest

from tests.test_ring_coexist_archive import CASES, SITES, tag
from tests.test_ring_components_archive import (ANY, ENDPOINTS, WIDE, available, displacement,
                                                 events, gaps, length, orders, probes, span)
from tests.test_ring_contact_archive import MODES, ends, lookup, products
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_order_archive import PROBLEMS, ids, records
from tests.test_ring_reuse_archive import ordered
from tests.test_ring_separation_archive import D, R, classes, coordinates, rebuild

START = F(1, 24)
CUTS = sorted({F(2, k) for k in range(2, 49)} | {WIDE})
FIXED = {'unit': F(1), 'three_quarters': WIDE}
TESTS = (*FIXED, 'infimum')
SCOPES = tuple(product(PROBLEMS, (*SITES, ANY), MODES))


def data(name):
    return table(name, 408)


@cache
def raw(d, phase):
    # Use all marks in range, minimizing true distance with ties to the higher one.
    return tuple(min(range(-27, 28), key=lambda n: (abs(s - (phase+n*d)), -n))
                 for s in (-1, 0, 1))


@cache
def patterns():
    return {int(r['band']): tuple((int(r[p+'_minus']), int(r[p+'_plus'])) for p in ('x', 'z'))
            for r in data('bands')}


@cache
def actual(d):
    axes = {gaps(raw(d, phi)) for phi in probes(events(d)) if phi < d}
    return set(product(axes, repeat=2))


@cache
def active(d):
    valid = actual(d)
    return tuple(k for k, p in patterns().items() if p in valid)


def scope(r):
    return *tag(r), r['measurement']


@cache
def pools():
    all_ids = defaultdict(list)
    groups = defaultdict(lambda: defaultdict(list))
    for n, r in orders().items():
        p, site = tag(r)
        for m in (site, ANY):
            all_ids[p, m].append(n)
            groups[p, m, 'position'][int(r['geometry'])].append(n)
            if r['circulation_link']:
                groups[p, m, 'combined'][int(r['geometry'])].append(n)
    return all_ids, groups


def directions(r):
    i, j, s = ordered(r)
    a, b = (ends(r['problem'], p) for p in (i, j))
    return a + (b if s == 1 else b[::-1])


def movements(n, k):
    r = orders()[n]
    i, j, s = ordered(r)
    a, b = (displacement(tag(r), index, patterns()[k]) for index in (i, j))
    return a, tuple(s*x for x in b)


def numerators(root):
    """Evaluate every geometry directly from the saved indices of its four drawings.

    The returned integers are rates multiplied by 2D. Each pattern's
    phases are verified by distance comparisons in the separate sweep.
    """
    book = {}
    for r in orders().values():
        key = int(r['geometry'])
        if key not in book:
            book[key] = [coordinates()[tag(r)[1], str(t)] for t in directions(r)]
    shapes = sorted(book.items())
    for row in data('bands'):
        d = F(row['delta'])
        x, z = (raw(d, F(row[p+'_phase'])) for p in ('x', 'z'))
        # Project the absolute marked positions before taking differences.
        point = {(i, j): D*x[i+1] + root*z[j+1] for i, j in product((-1, 0, 1), repeat=2)}
        pos = {v: (point[v[:2]], point[v[2:]]) for v in set(coordinates().values())}
        column = [None]
        for key, (a, b, c, e) in shapes:
            f, g = pos[a]
            h, i = pos[b]
            j, l = pos[c]
            m, n = pos[e]
            column.append(max(abs(h-f-m+j), abs(i-g-n+l)))
        yield int(row['band']), column


class Archive(unittest.TestCase):
    def test_sources(self):
        folder = DOCS/'r408'
        for name, digest in [('PLAN.md', 'd3fbb520fcdbad59dc231b145a5de9161b7fb32680ae17596c19eaf94cc0c035'),
                             ('inputs.sha256', '621147b83bf821d4904f6b21d6b139770b2cbb3cb439c146e0d7d99225d37835')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        paths = [line.split() for line in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(paths), len({p for h, p in paths})), (783, 783))
        for digest, path in paths:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)

    def test_all_orders_signs_and_exclusions(self):
        self.assertEqual(len(coordinates()), 250)
        self.assertEqual(list(orders()), list(range(1, 31231)))
        self.assertEqual(len(data('geometry')), 3290)
        for i, (row, old) in enumerate(zip(data('geometry'), table('bounds', 405), strict=True), 1):
            self.assertEqual(int(row['geometry']), i)
            for key in ('geometry', 'order', 'problem', *ENDPOINTS):
                self.assertEqual(row[key], old[key])
        seen = set()
        for case in CASES:
            signs = (1, -1) if case[0] == 'pairs' else (1,)
            todo = set(product(*classes(case), signs))
            no_shift, signed = rebuild(case)[:2]
            self.assertFalse(no_shift)
            families = list(products(case, 'combined'))
            for n in pools()[0][case]:
                r = orders()[n]
                i, j, s = ordered(r)
                todo.remove((i, j, s))
                t = int(r['geometry'])
                seen.add(t)
                geo = data('geometry')[t-1]
                self.assertEqual((geo['problem'], geo['order']), (case[0], r['order']))
                self.assertEqual(tuple(int(geo[k]) for k in ENDPOINTS),
                                 ends(case[0], i)+ends(case[0], j))
                allowed = signed.get((i, j)) == s
                link = str(lookup(case)[i, j]) if allowed else ''
                self.assertEqual(r['circulation_link'], link)
                if allowed:
                    codes = ['/'.join(pair) for pair, f in families
                             if f[i] == tuple(s*v for v in f[j])]
                    self.assertTrue(codes)
                    self.assertEqual(codes, r['products'].split())
                else:
                    self.assertFalse(r['products'])
            self.assertFalse(todo)
        self.assertEqual(seen, set(range(1, 3291)))
        for p, labels, count in [('pairs', dict(alert=146, accurate=1023, other=1831), 377),
                                 ('original', dict(alert=100, accurate=138, open=2, unchanged=10), 49)]:
            self.assertEqual(Counter(r['group'] for r in records(p).values()), labels)
            self.assertEqual(sum(map(len, pools()[1][p, ANY, 'combined'].values())), count)

    def test_projection_bounds(self):
        self.assertTrue(R**2 < 3*D**2 < (R+1)**2)
        codes = []
        for root in (R, R+1):
            rank = {D*x+root*z: (x, z) for x, z in product(range(-96, 97), repeat=2)}
            self.assertEqual(len(rank), 193**2)
            codes.append([rank[q] for q in sorted(rank)])
        self.assertEqual(*codes)

    def test_display_and_exact_columns(self):
        for name in ('geometry', 'summary', 'profile', 'ties', 'wide'):
            for row in data(name):
                for p in (key[:-4] for key in row if key.endswith('_den')):
                    x, z, d = (row[p+t] for t in ('_x', '_z', '_den'))
                    text = row[p+('_value' if p == 'rate' else '_um')]
                    if not d:
                        self.assertFalse(x or z or text)
                        continue
                    self.assertGreater(int(d), 0)
                    self.assertEqual(gcd(int(x), int(z), int(d)), 1)
                    self.assertRegex(text, r'^\d+\.\d{9}$')
                    for root in (R, R+1):
                        self.assertEqual(F(text)*10**9, round(length(row, p, root)*10**9))


class Phases(unittest.TestCase):
    def test_sweep_all_ties_and_open_sides(self):
        self.assertEqual(len(CUTS), 48)
        self.assertEqual(list(patterns()), list(range(1, 301)))
        self.assertEqual(len(set(patterns().values())), 300)
        seen, counts = set(), Counter()
        for d in probes([F(2, 49), *CUTS, F(2)]):
            keys = {patterns()[int(r['band'])] for r in data('bands') if available(r, d)}
            for phase in probes(events(d)):
                if phase >= d:
                    continue
                indices = raw(d, phase)
                self.assertLess(max(map(abs, indices)), 27)
                errors = tuple(phase+n*d-s for n, s in zip(indices, (-1, 0, 1), strict=True))
                self.assertTrue(all(-d/2 < e <= d/2 for e in errors))
                counts[errors.count(d/2)] += 1
            if START <= d <= 1:
                self.assertEqual(keys, actual(d))
                seen.update(keys)
            else:
                self.assertEqual(keys, actual(d) & set(patterns().values()))
        self.assertEqual(seen, set(patterns().values()))
        self.assertEqual(set(counts), {0, 1, 2, 3})

    def test_arcs_and_examples(self):
        for r in data('bands'):
            d = F(r['delta'])
            self.assertTrue(START <= d <= 1 and available(r, d))
            self.assertTrue(set(span(r)) <= {*CUTS, F(2, 49), F(2)})
            for axis, p in zip(patterns()[int(r['band'])], ('x_', 'z_'), strict=True):
                lo, hi, phi = (F(r[p+v]) for v in ('lower', 'upper', 'phase'))
                self.assertTrue(-d/2 <= lo < hi <= d/2)
                self.assertEqual(phi, ((lo+hi)/2) % d)
                self.assertEqual(tuple(ids(r[p+'raw'])), raw(d, phi))
                self.assertEqual(gaps(raw(d, phi)), axis)
                for u in probes(sorted(set(events(d)) | {lo % d, hi % d})):
                    if u < d:
                        self.assertEqual(gaps(raw(d, u)) == axis, lo < u <= hi or lo < u-d <= hi)

    def test_just_above_one_half(self):
        self.assertEqual(actual(F(1, 2)), {((2, 2), (2, 2))})
        for q in (10**3, 10**12):
            d = F(1, 2)+F(1, q)
            x, z = 1-3*d/2, d/2
            self.assertEqual(gaps(raw(d, x+1/F(q))), (2, 1))
            self.assertEqual(gaps(raw(d, z+1/F(q))), (1, 2))
            self.assertNotEqual(gaps(raw(d, x)), (2, 1))
            self.assertNotEqual(gaps(raw(d, z)), (1, 2))
            self.assertEqual(gaps(raw(d, x+2/F(q))), (2, 1))
            self.assertEqual(gaps(raw(d, z+2/F(q))), (1, 2))


class Margins(unittest.TestCase):
    def check_geometry(self, root, cols):
        # Compare every candidate to the archived value by integer cross products.
        lower = {k: max(START, span(r)[0]) for k, r in enumerate(data('bands'), 1)}
        eligible = {name: active(d) for name, d in FIXED.items()}
        self.assertEqual(len(eligible['unit']), 1)
        for t, r in enumerate(data('geometry'), 1):
            truth = F(cols[eligible['unit'][0]][t], 2*D)
            self.assertEqual(truth, length(r, 'unit', root))
            self.assertGreater(truth - START*F(D+root, D), 2*truth/3)
            self.assertLessEqual(length(r, 'infimum', root), 2*truth/3)
            for name in TESTS:
                expected = 2*D*length(r, name, root)
                self.assertGreater(expected, 0)
                a, b = expected.as_integer_ratio()
                matches = []
                for k in eligible.get(name, cols):
                    d = FIXED.get(name, lower[k])
                    diff = b*cols[k][t]*d.numerator - a*d.denominator
                    if diff < 0:
                        self.fail(f'better candidate at geometry {t}, {name}, band {k}')
                    if not diff:
                        matches.append(k)
                        if name == 'infimum':
                            self.assertGreater(d, START)
                            self.assertNotIn(k, active(d))
                self.assertTrue(matches)
                self.assertEqual(matches, ids(r[name+'_bands']))

    def test_every_geometry_and_cutoff(self):
        for root in (R, R+1):
            self.check_geometry(root, dict(numerators(root)))

    def test_every_profile_entry_from_raw_positions(self):
        # At fixed d, integer comparison at R was certified to have the same order
        # at R+1, even for all possible signed differences in the enclosing box.
        cols = dict(numerators(R))
        profiles = defaultdict(list)
        for r in data('profile'):
            profiles[scope(r)].append(r)
        segments = sorted([(d, d) for d in CUTS]+list(pairwise(CUTS)))
        self.assertEqual(len(segments), 95)
        self.assertEqual(set(profiles), {s for s in SCOPES if pools()[1][s]})
        for key, rows in profiles.items():
            orders_by_shape = pools()[1][key]
            limits = {k: min(col[t] for t in orders_by_shape) for k, col in cols.items()}
            for (a, b), r in zip(segments, rows, strict=True):
                d = (a+b)/2
                self.assertEqual((a, b, d), (F(r['lo']), F(r['hi']), F(r['delta'])))
                self.assertEqual(r['kind'], 'point' if a == b else 'open')
                value = min(limits[k] for k in active(d))
                ks = [k for k in active(d) if limits[k] == value]
                winners = {n for t, nums in orders_by_shape.items()
                           if any(cols[k][t] == value for k in ks) for n in nums}
                self.assertEqual(ids(r['bands']), ks)
                self.assertEqual(int(r['orders']), len(winners))
                self.assertEqual(length(r, 'rate', R)*2*D, value)
                self.assertEqual(length(r, 'gap', R)*2*D, d*value)
                n = int(r['example_order'])
                self.assertEqual(int(r['example_band']), ks[0])
                self.assertIn(n, winners)
                self.assertEqual(cols[ks[0]][int(orders()[n]['geometry'])], value)

    def test_each_scope_all_ties_and_missing_links(self):
        todo = set(product(SCOPES, TESTS))
        indicators = defaultdict(set)
        for r in data('summary'):
            key, name = scope(r), r['setting']
            todo.remove((key, name))
            box = pools()[1][key]
            self.assertEqual(int(r['orders']), len(pools()[0][key[:2]]))
            self.assertEqual(int(r['eligible']), sum(map(len, box.values())))
            candidates = {t: length(data('geometry')[t-1], name, R) for t in box}
            if not candidates:
                self.assertEqual((key[1][0], key[2]), ('upper', 'combined'))
                self.assertEqual(r['attained'], 'no link')
                self.assertFalse(r['gap_den'] or r['half_den'] or r['increments'] or r['bands'])
                self.assertEqual([int(r[k]) for k in ('maps', 'comparisons', 'tied_orders')], [0]*3)
                continue
            value = min(candidates.values())
            self.assertEqual((length(r, 'gap', R), 2*length(r, 'half', R)), (value, value))
            winners = [t for t in box if candidates[t] == value]
            ns = [n for t in winners for n in box[t]]
            ks = {k for t in winners for k in ids(data('geometry')[t-1][name+'_bands'])}
            steps = {FIXED.get(name, span(data('bands')[k-1])[0]) for k in ks}
            self.assertEqual(r['attained'], 'yes' if name in FIXED else 'no')
            self.assertEqual(ids(r['bands']), sorted(ks))
            self.assertEqual(list(map(F, r['increments'].split())), sorted(steps))
            self.assertEqual(int(r['maps']), len({tag(orders()[n]) for n in ns}))
            self.assertEqual(int(r['comparisons']), len({ordered(orders()[n])[:2] for n in ns}))
            self.assertEqual(int(r['tied_orders']), len(ns))
            for n in ns:
                indicators[n, name].add(('all_' if key[1] == ANY else 'map_')+key[2])
        self.assertFalse(todo)
        for label in ('ties', 'wide'):
            todo = set()
            for n, r in orders().items():
                wide = tag(r)[1][0] == 'wide' and directions(r) == (13, 17, 23, 12)
                for name in TESTS:
                    include = wide if label == 'wide' else (n, name) in indicators
                    if include:
                        g = data('geometry')[int(r['geometry'])-1]
                        todo.update((n, name, k) for k in ids(g[name+'_bands']))
            for r in data(label):
                n, name, k = int(r['number']), r['setting'], int(r['band'])
                todo.remove((n, name, k))
                source = orders()[n]
                g = data('geometry')[int(source['geometry'])-1]
                for key in ('geometry', 'problem', 'case', 'width_mm', 'alert', 'accurate', 'order',
                            'circulation_link', 'products'):
                    self.assertEqual(r[key], source[key])
                for key in ENDPOINTS:
                    self.assertEqual(r[key], g[key])
                for flag in ('map_position', 'map_combined', 'all_position', 'all_combined'):
                    self.assertEqual(int(r[flag]), int(flag in indicators[n, name]))
                self.assertEqual(F(r['delta']), FIXED.get(name, span(data('bands')[k-1])[0]))
                self.assertEqual(length(r, 'gap', R), length(g, name, R))
                self.assertEqual(tuple(tuple(ids(r['steps_'+p])) for p in ('a', 'b')), movements(n, k))
            self.assertFalse(todo)


if __name__ == '__main__':
    unittest.main()
