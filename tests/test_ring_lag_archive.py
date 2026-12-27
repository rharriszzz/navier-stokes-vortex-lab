"""Independent R419 reconstruction from absolute marks and intersections of tie lines."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import pairwise, product
import unittest

from tests.test_ring_alignment_archive import SCOPES, marked, scope
from tests.test_ring_arrows_archive import eligible, grouped
from tests.test_ring_baseline_archive import keep
from tests.test_ring_clearance_archive import directions
from tests.test_ring_coexist_archive import CASES, SITES, tag
from tests.test_ring_components_archive import events, gaps, orders, probes
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_hidden_archive import PHASES, STEP, brute, geometry, indices, shifts
from tests.test_ring_order_archive import ids
from tests.test_ring_reuse_archive import ordered
from tests.test_ring_separation_archive import coordinates

LETTERS = {(1, 1): 'A', (1, 2): 'B', (2, 1): 'C'}
SIDES = {'none': (), 'facing': (0,), 'far': (1,), 'both': (0, 1)}
OPTIONS = tuple(product(('none', 'both', 'difference'), SIDES))
H = F(1, 2)


@cache
def data(name):
    return table(name, 419)


def ties(d):
    return {(n+d/2) % d for n in (-1, 0, 1)}


def changes(d, mode):
    """Each far tie moves across each facing tie as lag varies."""
    h = d/2
    raw = {F(0), h}
    if F(2, 3) < d < 1:
        raw.update(min((x-y) % d, (y-x) % d) for x, y in product(ties(d), repeat=2))
    return sorted(raw | {-x for x in raw} if mode == 'fixed' else raw)


@cache
def options(d, lag):
    # Sweep the facing phase through ties on either side. Include the ties.
    points = sorted({F(0), d, *ties(d), *((t-lag) % d for t in ties(d))})
    return frozenset(LETTERS[gaps(marked(d, q))] + LETTERS[gaps(marked(d, (q+lag) % d))]
                     for q in probes(points) if q < d)


@cache
def allowed(d, mode, value):
    if not F(2, 3) < d < 1:
        return set()
    if mode == 'fixed':
        blocks = [options(d, value)]
    else:
        edges = sorted({-value, value, *(q for q in changes(d, 'fixed') if abs(q) <= value)})
        blocks = [options(d, s) for s in probes(edges)]
        if mode == 'separate':
            blocks = [set().union(*blocks)]
    return {a+b for block in blocks for a, b in product(block, repeat=2)}


@cache
def observation(i, j, x, f, b):
    def point(q):
        where = coordinates()[SITES[0], str(q)]
        return tuple(m[z+1]-m[1] for m, z in zip((x, f, x, b), where, strict=True))
    first, last = point(i), point(j)
    steps = tuple(r-l for l, r in zip(first, last, strict=True))
    eq = tuple(int(neg == pos) for neg, pos in (gaps(f), gaps(b)))
    return steps, first[1::2], last[1::2], eq


def read(i, j, letters):
    return observation(i, j, *(marked(STEP, PHASES[c]) for c in letters))


@cache
def inventory():
    """All 7 × 27 × 27 candidate grid pairs from raw drawing coordinates."""
    grids = [''.join(c) for c in product('ABC', repeat=3)]
    found = defaultdict(set)
    for n, (i, j, k, l) in geometry().items():
        left, right = defaultdict(set), defaultdict(set)
        for g in grids:
            left[read(i, j, g)[0]].add(g)
            right[read(k, l, g)[0]].add(g)
        for v in left.keys() & right.keys():
            for a, b in product(left[v], right[v]):
                found[n, a[1:]+b[1:]].add(a[0]+b[0])
    return found


@cache
def candidate(n, z):
    i, j, k, l = geometry()[n]
    x = min(inventory()[n, z])
    return read(i, j, x[0]+z[:2]), read(k, l, x[1]+z[2:])


@cache
def sets(kept, ref):
    valid = defaultdict(set)
    for n, z in inventory():
        a, b = candidate(n, z)
        starts = keep(a[1], kept) == keep(b[1], kept)
        if starts != (keep(a[2], kept) == keep(b[2], kept)):
            raise ValueError('reversal')
        if starts and all(a[3][k] == b[3][k] for k in SIDES[ref]):
            valid[n].add(z)
    return valid


def surviving(d, mode, q, kept, ref):
    patterns = allowed(d, mode, q)
    return {n for n, options in sets(kept, ref).items() if options & patterns}


@cache
def known():
    return {n for (n, z), pairs in inventory().items() if any(a == b for a, b in pairs)}


def selected(key, numbers):
    return {n for n in eligible(*key[:3]) if int(orders()[n]['geometry']) in numbers
            and (key[3] == 'hidden' or int(orders()[n]['geometry']) in known())}


class Cells(unittest.TestCase):
    def test_source(self):
        base = DOCS/'r419'
        for f, digest in [('PLAN.md', '3a8c40c55043cf0d3f6d60551cdb06756edd7d5ea3fb1479f29ccbe87dbf9196'),
                          ('inputs.sha256', '856bdbd5637a45bb755f6fb66cba5a9871df90190fe0b15e33a143d06d734e6b')]:
            self.assertEqual(sha256((base/f).read_bytes()).hexdigest(), digest)
        items = [line.split() for line in (base/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(items), len({p for h, p in items})), (1011, 1011))
        for h, p in items:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(), h)

    def test_all_orders(self):
        self.assertEqual(sum(len(grouped()[case, 0]) for case in CASES), 31230)
        todo = set().union(*(grouped()[case, 15] for case in CASES))
        self.assertEqual(len(todo), 66)
        for r in data('orders'):
            i = int(r['number'])
            todo.remove(i)
            n = int(r['geometry'])
            expected = orders()[i]
            for k in expected.keys() & r.keys():
                self.assertEqual(r[k], expected[k])
            self.assertEqual(tuple(int(r[t]) for t in ('start_a', 'end_a', 'start_b', 'end_b')),
                             directions(expected))
            self.assertEqual(bool(int(r['known_x'])), n in known())
            self.assertEqual(set(r['z_patterns'].split()), {z for g, z in inventory() if g == n})
            for z in r['z_patterns'].split():
                self.assertEqual(set(r['x_pairs'].split()), inventory()[n, z])
        self.assertFalse(todo)

    def test_cell_inventory(self):
        todo = set(inventory())
        self.assertEqual(len(todo), 39)
        self.assertEqual(sum(map(len, inventory().values())), 207)
        for r in data('patterns'):
            n, z = int(r['geometry']), r['z']
            todo.remove((n, z))
            self.assertEqual(set(r['x_pairs'].split()), inventory()[n, z])
            a, b = candidate(n, z)
            self.assertEqual(tuple(ids(r['steps'])), a[0])
            self.assertEqual(a[0], b[0])
            for j, name in enumerate(('facing', 'far')):
                self.assertEqual(int(r[name]), int(a[3][j] == b[3][j]))
            for t, v in zip('ab', (a, b), strict=True):
                self.assertEqual(tuple(ids(r['start_'+t])), v[1])
                self.assertEqual(tuple(ids(r['end_'+t])), v[2])
            self.assertNotEqual(keep(a[1], 'difference'), keep(b[1], 'difference'))
            self.assertNotEqual(a[3], b[3])
        self.assertFalse(todo)

    def test_outside(self):
        for d in (F(1, 10**20), F(1, 3), F(1, 2), F(2, 3), F(1)):
            levels = tuple(shifts(d).values())
            self.assertTrue(all(gaps(indices(d, x)) in shifts(d) for x in events(d)))
            for i, j, k, l in geometry().values():
                def counts(a, b):
                    return {observation(a, b, *p)[0] for p in product(levels, repeat=3)}
                self.assertFalse(counts(i, j) & counts(k, l))

    def test_phase_placement(self):
        pieces = defaultdict(list)
        for j, r in enumerate(data('phases'), 1):
            self.assertEqual(int(r['phase']), j)
            d, mode = F(r['delta']), r['mode']
            lo, hi, p = map(F, (r['lower'], r['upper'], r['sample']))
            self.assertEqual((lo+hi)/2, p)
            self.assertEqual(int(r['singleton']), int(lo == hi))
            pieces[d, mode].append((lo, hi))
            for q in {p, (7*lo+hi)/8, (lo+7*hi)/8}:
                self.assertEqual(set(r['available'].split()), allowed(d, mode, q))
        self.assertEqual(len(pieces), 21)
        self.assertEqual(len(data('phases')), 141)
        for (d, mode), parts in pieces.items():
            cuts = changes(d, mode)
            expected = [(x, x) for x in cuts] + list(pairwise(cuts))
            self.assertEqual(parts, sorted(expected))

    def test_all_observations(self):
        todo = set(product(range(1, 142), OPTIONS))
        for index, r in enumerate(data('results'), 1):
            self.assertEqual(int(r['row']), index)
            pid = int(r['phase'])
            phase = data('phases')[pid-1]
            d, mode, q = F(phase['delta']), phase['mode'], F(phase['sample'])
            key = r['kept'], r['reference']
            todo.remove((pid, key))
            self.assertEqual(set(ids(r['geometries'])), surviving(d, mode, q, *key))
        self.assertFalse(todo)


def verify_witness(test, r, d, mode, q, kept, ref):
    n = int(r['geometry'])
    pair = geometry()[n]
    test.assertIn(r['x'], inventory()[n, r['z']])
    lag = []
    for index, (t, (i, j)) in enumerate(zip('ab', (pair[:2], pair[2:]), strict=True)):
        p, s, v = (F(r[k+'_'+t]) for k in ('facing', 'far', 'lag'))
        lag.append(v)
        test.assertTrue(0 <= p < d and 0 <= s < d)
        test.assertEqual((p+v) % d, s)
        if mode == 'fixed':
            test.assertEqual(v, q)
        else:
            test.assertLessEqual(abs(v), q)
        x = F(r['x_'+t]) if 'x_'+t in r else F(0)
        axes = tuple(marked(d, a) for a in (x, p, s))
        test.assertEqual([LETTERS[gaps(y)] for y in axes],
                         [r['x'][index], *r['z'][2*index:2*index+2]])
        moves, start, end, eq = observation(i, j, *axes)
        test.assertEqual(tuple(ids(r['start_'+t])), start)
        test.assertEqual(tuple(ids(r['steps'])), moves)
        if 'end_'+t in r:
            test.assertEqual(tuple(ids(r['end_'+t])), end)
        test.assertEqual(tuple(ids(r['equal'])), tuple(eq[a] for a in SIDES[ref]))
        test.assertEqual(observation(j, i, *axes), (tuple(-k for k in moves), end, start, eq))
    if mode != 'separate':
        test.assertEqual(*lag)
    test.assertIn(r['z'], sets(kept, ref)[n])


class Archive(unittest.TestCase):
    def test_witnesses(self):
        todo = {(r['row'], n) for r in data('results') for n in ids(r['geometries'])}
        self.assertEqual(len(todo), 1349)
        for r in data('witnesses'):
            todo.remove((r['row'], int(r['geometry'])))
            selection = data('results')[int(r['row'])-1]
            phase = data('phases')[int(selection['phase'])-1]
            verify_witness(self, r, F(phase['delta']), phase['mode'], F(phase['sample']),
                           selection['kept'], selection['reference'])
        self.assertFalse(todo)

    def test_first_bounds(self):
        by_key = defaultdict(list)
        for r in data('phases'):
            if r['mode'] != 'fixed':
                by_key[F(r['delta']), r['mode']].append(r)
        todo = set(product(by_key, geometry(), OPTIONS))
        self.assertEqual(len(todo), 1176)
        for r in data('onsets'):
            d, mode = F(r['delta']), r['mode']
            n = int(r['geometry'])
            obs = r['kept'], r['reference']
            todo.remove(((d, mode), n, obs))
            found = [p for p in by_key[d, mode] if n in surviving(d, mode, F(p['sample']), *obs)]
            self.assertEqual(r['infimum'], found[0]['lower'] if found else '')
            self.assertEqual(r['attained'], found[0]['singleton'] if found else '')
            for v in (0, F(1, 10**19), d/2):
                expected = bool(found and (v or r['attained'] == '1'))
                self.assertEqual(n in surviving(d, mode, v, *obs), expected)
        self.assertFalse(todo)

    def test_examples(self):
        todo = set()
        for n, ref in ((1425, 'none'), (1425, 'far'), (1425, 'facing'), (2205, 'none')):
            for mode in ('fixed', 'common', 'separate'):
                q = (0, F(1, 1000), F(2, 5))
                for v in q + ((-q[2], -q[1], -F(1, 5)) if mode == 'fixed' else ()):
                    todo.add((n, ref, mode, v))
        for r in data('examples'):
            n, ref, mode, q = int(r['geometry']), r['reference'], r['mode'], F(r['sample'])
            todo.remove((n, ref, mode, q))
            match = n in surviving(STEP, mode, q, 'none', ref)
            self.assertEqual(int(r['match']), int(match))
            if match:
                verify_witness(self, r, STEP, mode, q, 'none', ref)
            else:
                self.assertFalse(any(r[k] for k in r if k.endswith(('_a', '_b'))))
        self.assertFalse(todo)

    def test_shared_alignment(self):
        old = {int(r['number']) for r in table('conflicts', 413)
               if r['readout'] == 'full' and r['reference'] == 'none'}
        self.assertEqual(len(old), 56)
        for row in data('results'):
            p = data('phases')[int(row['phase'])-1]
            if F(p['sample']) != 0 or not F(2, 3) < F(p['delta']) < 1:
                continue
            found = {int(r['number']) for r in data('orders') if r['geometry'] in row['geometries'].split()}
            self.assertEqual(found, old if row['kept'] == row['reference'] == 'none' else set())
        self.assertTrue(all(not r['geometries'] for r in table('results', 416)
                            if r['kept'] in ('difference', 'both')))
        self.assertTrue(all(not r['geometries'] for r in table('results', 418) if F(r['radius']) == 0))

    def test_counts(self):
        totals = {(r['geometries'], r['measurement'], r['horizontal']): r for r in data('groups')
                  if r['problem'] == 'pairs' and r['case'] == 'all'}
        for r in data('results'):
            for m, h in product(('position', 'combined'), ('known', 'hidden')):
                u = totals[r['geometries'], m, h]
                k = h if m == 'position' else 'signed'
                self.assertEqual((r[k], r[k+'_disjoint']), (u['comparisons'], u['disjoint']))
            self.assertEqual(int(r['signed']), 3 if 1425 in ids(r['geometries']) else 0)

    def test_disjoint_and_covers(self):
        masks = {tuple(ids(r['geometries'])) for r in data('results')}
        self.assertEqual(len(masks), 11)
        todo = set(product(SCOPES, masks))
        for r in data('groups'):
            key, numbers = scope(r), tuple(ids(r['geometries']))
            todo.remove((key, numbers))
            pool = eligible(*key[:3])
            found = selected(key, numbers)
            for stem, group in (('eligible_', pool), ('', found)):
                self.assertEqual(int(r[stem+'orders']), len(group))
                self.assertEqual(int(r[stem+'comparisons']), len({ordered(orders()[n])[:2] for n in group}))
            self.assertEqual(r['status'], 'no link' if not pool else 'match' if found else 'separated')
            self.assertEqual(r['example_order'], str(min(found)) if found else '')
            picked = ids(r['matching'])
            size = int(r['disjoint'])
            self.assertTrue(set(picked) <= found)
            self.assertEqual(len(picked), size)
            for field in ('alert', 'accurate'):
                self.assertEqual(len({orders()[n][field] for n in picked}), size)
            left, right = ids(r['cover_alert']), ids(r['cover_accurate'])
            self.assertEqual(len(left) + len(right), size)
            self.assertEqual(len(set(left)) + len(set(right)), size)
            by_site = defaultdict(list)
            for n in found:
                i, j, _ = ordered(orders()[n])
                self.assertTrue(i in left or j in right)
                by_site[tag(orders()[n])].append(n)
            self.assertEqual(int(r['maps']), len(by_site))
            self.assertEqual(sum(brute(tuple(sorted(a))) for a in by_site.values()), size)
        self.assertFalse(todo)


if __name__ == '__main__':
    unittest.main()
