"""R410 controls from raw positions, grouping observations and dropping signs.

Standard library and prior independent archive readers only. The grouped
comparisons never use the production mask comparison or minimality code.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
import unittest

from tests.test_ring_clearance_archive import CUTS, active, directions, patterns, raw
from tests.test_ring_coexist_archive import CASES, SITES, tag
from tests.test_ring_components_archive import ANY, events, gaps, orders, probes
from tests.test_ring_contact_archive import MODES, ends, lookup, products
from tests.test_ring_display_archive import ROOTS, interval, lookup_codes
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_order_archive import PROBLEMS, ids, records
from tests.test_ring_reuse_archive import ordered
from tests.test_ring_separation_archive import classes, coordinates, rebuild

NAMES = ('fx', 'fz', 'bx', 'bz')
SETS = {sum(2**j for j in t): t for n in range(5) for t in combinations(range(4), n)}
DISPLAYS = ('directions', 'tenths', 'hundredths')
SCOPES = tuple(product(PROBLEMS, (*SITES, ANY), MODES, DISPLAYS))


def data(name):
    return table(name, 410)


def group_id(r):
    return *tag(r), r['measurement'], r['readout']


def name(s):
    return ' '.join(NAMES[i] for i in s) or 'none'


def encode(values):
    return sum(2**i for i in values)


def sign(x):
    return 0 if x == 0 else (-1 if x < 0 else 1)


@cache
def movement(p, site, i):
    a, b = (coordinates()[site, str(j)] for j in ends(p, i))
    return tuple(y-x for x, y in zip(a, b, strict=True))


def moved(row):
    (p, site), (i, j, s) = tag(row), ordered(row)
    return movement(p, site, i), tuple(s*x for x in movement(p, site, j))


def same(v, w, selected):
    return all(sign(v[i]) == sign(w[i]) for i in selected)


@cache
def grouped():
    """Index the accurate records by direction tuple, then look up the alerts."""
    index = defaultdict(dict)
    for n, r in orders().items():
        index[tag(r)][ordered(r)] = n
    result = defaultdict(set)
    for case in CASES:
        alert, accurate = classes(case)
        orientations = (1, -1) if case[0] == 'pairs' else (1,)
        for mask, fields in SETS.items():
            by_signs = defaultdict(list)
            for j, s in product(accurate, orientations):
                b = movement(*case, j)
                by_signs[tuple(s*sign(b[k]) for k in fields)].append((j, s))
            for i in alert:
                a = movement(*case, i)
                for j, s in by_signs[tuple(sign(a[k]) for k in fields)]:
                    n = index[case][i, j, s]
                    result[case, mask].add(n)
    return result


@cache
def tenths():
    return {int(r['number']): ids(r['windows']) for r in table('orders', 409) if r['matched']=='1'}


@cache
def eligible(p, site, mode):
    groups = (SITES if site == ANY else [site])
    return {n for m in groups for n in grouped()[(p, m), 0]
            if mode == 'position' or orders()[n]['circulation_link']}


def match_sets(key):
    p, site, mode, readout = key
    retained = eligible(p, site, mode)
    if readout == 'tenths':
        retained = retained.intersection(tenths())
    if readout == 'hundredths':
        retained = set()
    pool = SITES if site == ANY else [site]
    return {m: {n for u in pool for n in grouped()[(p, u), m] & retained} for m in SETS}


class Inputs(unittest.TestCase):
    def test_manifest(self):
        folder = DOCS/'r410'
        for name, digest in [('PLAN.md', '47c44ead6738e69df3dc03dbd6c63db55e6a8e0c0254bd13fd0b86100902b583'),
                             ('inputs.sha256', '671eae631e036ba8c78fe59209f639b2b5391fdbb0909f72473051ad97ec61bb')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        rows = [s.split() for s in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows), len({p for h, p in rows})), (824, 824))
        for h, p in rows:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(), h)

    def test_directions_and_signed_assignments(self):
        self.assertEqual(len(orders()), 31230)
        seen = set()
        for case in CASES:
            alert, accurate = classes(case)
            todo = set(product(alert, accurate, (1, -1) if case[0]=='pairs' else (1,)))
            signed = rebuild(case)[1]
            families = list(products(case, 'combined'))
            for n in grouped()[case, 0]:
                r = orders()[n]
                self.assertEqual(tag(r), case)
                i, j, s = ordered(r)
                todo.remove((i, j, s))
                seen.add(n)
                code = str(lookup(case)[i, j]) if signed.get((i, j)) == s else ''
                self.assertEqual(r['circulation_link'], code)
                if code:
                    valid = ['/'.join(code) for code, f in families if f[i] == tuple(s*v for v in f[j])]
                    self.assertTrue(valid)
                    self.assertEqual(valid, r['products'].split())
                else:
                    self.assertFalse(r['products'])
            self.assertFalse(todo)
        self.assertEqual(seen, set(orders()))
        for p, expected in [('pairs', dict(alert=146, accurate=1023, other=1831)),
                            ('original', dict(alert=100, accurate=138, open=2, unchanged=10))]:
            self.assertEqual(Counter(v['group'] for v in records(p).values()), expected)

    def test_each_phase_tie_and_small_increments(self):
        self.assertEqual(len(coordinates()), 250)
        seen = set()
        for d in probes(CUTS):
            patterns_d = set()
            for phi in probes(events(d)):
                if phi == d:
                    continue
                indices = raw(d, phi)
                for a, b in product((-1, 0, 1), repeat=2):
                    self.assertEqual(sign(b-a), sign(indices[b+1]-indices[a+1]))
                patterns_d.add(gaps(indices))
            combos = set(product(patterns_d, repeat=2))
            self.assertEqual(combos, {patterns()[k] for k in active(d)})
            seen.update(combos)
        self.assertEqual(seen, set(patterns().values()))
        for d in (F(1, 25), F(1, 10**25), F(7, 10**25)):
            for phi in probes(events(d)):
                if phi == d:
                    continue
                indices = []
                for s in (-1, 0, 1):
                    n = (s-phi)//d
                    indices.append(min((n, n+1), key=lambda j: (abs(s-phi-j*d), -j)))
                self.assertTrue(indices[0] < indices[1] < indices[2])

    def test_subsets(self):
        self.assertEqual(len(data('subsets')), 16)
        for i, r in enumerate(data('subsets')):
            self.assertEqual(int(r['mask']), i)
            self.assertEqual(r['keep'], name(SETS[i]))
            self.assertEqual(int(r['size']), len(SETS[i]))
            self.assertEqual(ids(r['drop']), [encode(set(SETS[i])-{k}) for k in SETS[i]])

    def test_reversals_and_geometry_keys(self):
        self.assertEqual(len(data('geometry')), 3290)
        todo = set(range(1, 3291))
        for n, r in orders().items():
            t = int(r['geometry'])
            a, b = moved(r)
            row = data('geometry')[t-1]
            self.assertEqual(int(row['geometry']), t)
            self.assertEqual(tuple(int(row[x]) for x in ('start_a', 'end_a', 'start_b', 'end_b')),
                             directions(r))
            for p, m in (('a', a), ('b', b)):
                self.assertEqual(ids(row['movement_'+p]), list(m))
                self.assertEqual(ids(row['signs_'+p]), list(map(sign, m)))
            if t not in todo:
                continue
            todo.remove(t)
            different = tuple(i for i in range(4) if sign(a[i]) != sign(b[i]))
            self.assertEqual(row['fields'], name(different))
            self.assertEqual(int(row['different']), encode(different))
            self.assertEqual(ids(row['agrees']), sorted(m for m, s in SETS.items() if same(a, b, s)))
        self.assertFalse(todo)

    def test_exact_tenths_witnesses_and_control(self):
        self.assertEqual(len(tenths()), 77)
        for root in ROOTS:
            windows = defaultdict(set)
            for w in table('windows', 409):
                key = int(w['geometry']), int(w['band'])
                windows[key].add((int(w['facing']), int(w['far']), interval(w, root)))
            for r in table('candidates', 409):
                key = int(r['geometry']), int(r['band'])
                self.assertEqual(windows[key], lookup_codes(*key, root))
        for r in table('summary', 409):
            if r['digits']=='2':
                self.assertEqual(r['matched_orders'], '0')
        self.assertEqual({w for values in tenths().values() for w in values}, set(range(1, 45)))


class Decisions(unittest.TestCase):
    def test_summary_and_minimal_sets(self):
        controls = {group_id(r): r for r in data('minimal')}
        answers = {(group_id(r), int(r['mask'])): r for r in data('summary')}
        self.assertEqual(set(controls), set(SCOPES))
        self.assertEqual(len(controls), len(data('minimal')))
        self.assertEqual(len(answers), len(data('summary')))
        self.assertEqual(len(answers), len(SCOPES)*16)
        for key in SCOPES:
            r = controls[key]
            known = eligible(*key[:3])
            by_mask = match_sets(key)
            sufficient = [m for m in SETS if not by_mask[m] and known]
            least = sorted(m for m in sufficient if all(by_mask[x] for x in SETS
                           if set(SETS[x]) < set(SETS[m])))
            self.assertEqual(ids(r['minimal']), least)
            self.assertEqual(int(r['sufficient']), len(sufficient))
            self.assertEqual(r['smallest'], str(min(len(SETS[i]) for i in least)) if least else '')
            state = 'no link' if not known else ('insufficient' if by_mask[15] else 'separated')
            self.assertEqual(r['status'], state)
            self.assertEqual(int(r['eligible_orders']), len(known))
            self.assertEqual(int(r['no_signs']), len(by_mask[0]))
            self.assertEqual(int(r['all_signs']), len(by_mask[15]))
            self.assertEqual(r['example_order'], str(min(by_mask[15])) if by_mask[15] else '')
            for m, ns in by_mask.items():
                row = answers[key, m]
                records_here = [orders()[n] for n in ns]
                self.assertEqual(row['keep'], name(SETS[m]))
                self.assertEqual(int(row['orders']), len(ns))
                self.assertEqual(int(row['comparisons']), len({ordered(v)[:2] for v in records_here}))
                self.assertEqual(int(row['maps']), len({tag(v) for v in records_here}))
                self.assertEqual(int(row['alerts']), len({v['alert'] for v in records_here}))
                self.assertEqual(int(row['accurate']), len({v['accurate'] for v in records_here}))
                self.assertEqual(int(row['minimal']), int(m in least))
                self.assertEqual(row['example_order'], str(min(ns)) if ns else '')
                self.assertEqual(row['status'], 'no link' if not known else ('match' if ns else 'separated'))

    def test_all_removal_witnesses(self):
        expected = {(group_id(r), m, i) for r in data('minimal')
                    for m in ids(r['minimal']) for i in SETS[m]}
        for r in data('removals'):
            key, mask, index = group_id(r), int(r['mask']), NAMES.index(r['removed'])
            expected.remove((key, mask, index))
            n, smaller = int(r['example_order']), int(r['smaller'])
            src = orders()[n]
            self.assertEqual(smaller, encode(set(SETS[mask])-{index}))
            self.assertIn(n, eligible(*key[:3]))
            self.assertIn(n, grouped()[tag(src), smaller])
            self.assertNotIn(n, grouped()[tag(src), mask])
            a, b = moved(src)
            self.assertNotEqual(sign(a[index]), sign(b[index]))
            self.assertTrue(same(a, b, SETS[smaller]))
            for col in ('geometry', 'circulation_link', 'products'):
                self.assertEqual(r[col], src[col])
            self.assertEqual(int(r['different']), encode(i for i in range(4) if sign(a[i])!=sign(b[i])))
            self.assertEqual(ids(r['windows']), tenths()[n] if key[3]=='tenths' else [])
        self.assertFalse(expected)

    def test_all_full_sign_and_tenths_matches(self):
        examples = {int(r['number']): r for r in data('examples')}
        self.assertEqual(len(examples), len(data('examples')))
        all_signs = {n for c in CASES for n in grouped()[c, 15]}
        self.assertEqual(set(examples), all_signs | set(tenths()))
        self.assertTrue(all_signs.isdisjoint(tenths()))
        assigned = {(r['case'], r['width_mm'], int(r['index'])): r
                    for r in table('assignments', 387) if r['model']=='paired'}
        for n, r in examples.items():
            src = orders()[n]
            for k in ('geometry', 'problem', 'case', 'width_mm', 'alert', 'accurate', 'order',
                      'circulation_link', 'products'):
                self.assertEqual(r[k], src[k])
            for p, i in zip(('start_a', 'end_a', 'start_b', 'end_b'), directions(src), strict=True):
                self.assertEqual(int(r[p]), i)
                ref = assigned[*tag(src)[1], i]
                for k in ('slowing', 'pct', 'decision'):
                    self.assertEqual(r[p+'_'+k], ref[k])
            self.assertEqual(int(r['all_signs']), int(n in all_signs))
            self.assertEqual(int(r['tenths']), int(n in tenths()))
            self.assertEqual(ids(r['windows']), tenths().get(n, []))
            masks = sorted(m for m in SETS if n in grouped()[tag(src), m])
            self.assertEqual(ids(r['agrees']), masks)
            self.assertEqual(int(r['different']), encode(i for i in range(4) if 2**i not in masks))

    def test_opposite_directions_and_double_moves(self):
        earlier = {int(r['number']): r for r in data('examples')}
        full = [n for n, r in earlier.items() if r['all_signs']=='1']
        self.assertEqual(len(full), 66)
        self.assertEqual({n for n in full if earlier[n]['circulation_link']}, {13285, 16435, 19375})
        for n in full:
            a, b = moved(orders()[n])
            self.assertTrue(max(abs(a[1]), abs(a[3])) == 2)
            self.assertLessEqual(max(abs(b[1]), abs(b[3])), 1)
        for n in tenths():
            if orders()[n]['problem'] == 'pairs':
                a, b = moved(orders()[n])
                self.assertTrue(a[0]*b[0] < 0 or a[2]*b[2] < 0)
                self.assertEqual((sign(a[1]), sign(a[3])), (sign(b[1]), sign(b[3])))


if __name__ == '__main__':
    unittest.main()
