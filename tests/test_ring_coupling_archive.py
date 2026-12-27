"""R420 independent audit. Directed cycles cover the continuum, including strict ties."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import pairwise, permutations, product
from typing import NamedTuple
import unittest

from tests.test_ring_alignment_archive import SCOPES, marked, scope
from tests.test_ring_arrows_archive import eligible, grouped
from tests.test_ring_baseline_archive import keep
from tests.test_ring_clearance_archive import directions
from tests.test_ring_coexist_archive import CASES, tag
from tests.test_ring_components_archive import gaps, orders
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_hidden_archive import brute, geometry
from tests.test_ring_lag_archive import (LETTERS, candidate, inventory, known,
                                         observation, selected)
from tests.test_ring_order_archive import ids
from tests.test_ring_reuse_archive import ordered

CHOICES = tuple(product(('difference', 'both'), (False, True)))
CYCLES = tuple(tuple(pairwise(p + (p[0],)))
               for k in (2, 3, 4) for p in permutations(range(4), k) if min(p) == p[0])
ONE = {177, 481, 1425, 1577}
TWO = {22, 1893, 2205}


@cache
def data(name):
    return table(name, 420)


def factors(g, save):
    if g in ONE:
        return 0, 0
    return (2, 2) if save else (1, 0)


class Band(NamedTuple):
    lo: F
    hi: F
    left: bool = False
    right: bool = False

    def has(self, x):
        return self.lo < x < self.hi or (x == self.lo and self.left) or (x == self.hi and self.right)


def intersect(a, b):
    lo, hi = max(a.lo, b.lo), min(a.hi, b.hi)
    left = a.has(lo) and b.has(lo)
    if lo < hi or (lo == hi and left):
        return Band(lo, hi, left, a.has(hi) and b.has(hi))
    return None


def clip(inequalities):
    """Each condition is c + m x ≥ 0, or > 0 for strict rows, at 0 < x < 1."""
    lo, hi, left, right = F(0), F(1), False, False
    for c, m, strict in inequalities:
        if not m:
            if c < 0 or (strict and not c):
                return None
            continue
        contact = F(-c, m)
        if m > 0:
            if contact > lo:
                lo, left = contact, not strict
            elif contact == lo and strict:
                left = False
        else:
            if contact < hi:
                hi, right = contact, not strict
            elif contact == hi and strict:
                right = False
        if lo > hi or (lo == hi and not (left and right)):
            return None
    return Band(lo, hi, left, right)


@cache
def cycles(source, jumps, target, wrap):
    """Variables are zero, -s, facing phase, far phase in units of δ/2.

    Every edge u→v bounds v-u by c + m x + r y + t z. Here x, y, z
    are (1-δ), the displacement bound and the lag bound, each in those
    same units. The last flag denotes an excluded endpoint.
    """
    edges = {(0, 1): (0, 0, 1, 0, False), (1, 0): (0, 0, 1, 0, False),
             (2, 3): (2*wrap, 0, 0, 1, False), (3, 2): (-2*wrap, 0, 0, 1, False)}
    arcs = {'A': ((-1, 1), (1, -1)), 'B': ((-1, 0), (-1, 1)),
            'C': ((1, -1), (1, 0)), '-': ((-1, 0), (1, 0))}
    for base, cells, jump in ((0, source, (0, 0)), (1, target, jumps)):
        for axis, (cell, n) in enumerate(zip(cells, jump, strict=True), 2):
            (a, b), (c, d) = arcs[cell]
            edges[base, axis] = (c+2*n, d, 0, 0, False)
            edges[axis, base] = (-a-2*n, -b, 0, 0, True)
    return {tuple(map(sum, zip(*(edges[t] for t in cycle), strict=True))) for cycle in CYCLES}


@cache
def feasible(source, jump, target, yr, zr, mode):
    """Three exact cuts. The first two include contact, the third uses positive slack."""
    reaches = set()
    for k in (-1, 0, 1):
        tests = set()
        for c, m, r, t, strict in cycles(source, jump, target, k):
            # Full allowances. Further clipping a single allowance to min(1, factor*x)
            # requires both affine inequalities since r and t are nonnegative.
            tests.add((c+r+t, m, bool(strict)))
            if mode == 'radius':
                tests.add((c+t, m+yr*r, bool(strict)))
            elif mode == 'lag':
                tests.add((c+r, m+zr*t, bool(strict)))
            elif mode == 'above':
                # A zero sum can become positive with arbitrarily small excess
                # precisely when the cycle uses at least one allowance.
                tests.add((c, m+yr*r+zr*t, bool(strict and not (r or t))))
            else:
                raise ValueError(mode)
        if mode == 'above':
            tests.update(((1, -yr, True), (1, -zr, True)))
        hit = clip(tests)
        if hit is not None:
            reaches.add(hit)
    return reaches


@cache
def audit(g, kept, save, mode):
    yr, zr = factors(g, save)
    reaches = set()
    seen = 0
    for n, z in inventory():
        if n != g:
            continue
        a, b = candidate(n, z)
        for jumps in product((-1, 0, 1), repeat=4):
            u, v = jumps[:2], jumps[2:]

            def same(j):
                values = tuple(p+q for p, q in zip(a[j]+b[j], jumps, strict=True))
                return keep(values[:2], kept) == keep(values[2:], kept)

            if same(1) != same(2):
                raise ValueError('inconsistent reversal')
            if not same(1):
                continue
            for target in product('ABC' if save else '-', repeat=2):
                seen += 1
                sides = [feasible(z[:2], u, target, yr, zr, mode),
                         feasible(z[2:], v, target, yr, zr, mode)]
                for f, h in product(*sides):
                    both = intersect(f, h)
                    if both is not None:
                        reaches.add(both)
    return reaches, seen


class Continuum(unittest.TestCase):
    def test_intervals(self):
        a = Band(F(0), F(1, 2), False, True)
        b = Band(F(1, 2), F(1), True, False)
        self.assertEqual(intersect(a, b), Band(F(1, 2), F(1, 2), True, True))
        self.assertIsNone(intersect(a, Band(b.lo, b.hi)))
        self.assertEqual(clip([(1, -2, False), (-1, 2, False)]), intersect(a, b))
        self.assertIsNone(clip([(1, -2, True), (-1, 2, False)]))
        self.assertIsNone(clip([(0, 0, True)]))
        self.assertEqual(clip([(0, 0, False)]), Band(F(0), F(1)))

    def test_graph(self):
        self.assertEqual([sum(len(c) == k for c in CYCLES) for k in (2, 3, 4)], [6, 8, 6])
        self.assertEqual(len(set(CYCLES)), 20)
        self.assertEqual(set(geometry()), ONE | TWO)
        for z in ('AA', 'BC', 'CB'):
            for x in (F(1, 4), F(1, 2), F(3, 4)):
                d = 2/(2+x)
                self.assertTrue(any(a.has(x) for a in feasible(z, (0, 0), '--', 0, 0, 'radius')))
                self.assertEqual(any(a.has(x) for a in feasible(z, (0, 0), '--', 0, 0, 'lag')),
                                 z == 'AA')
                self.assertEqual((1-d)/(d/2), x)

    def test_no_lower_cost_or_contact(self):
        for g, (k, s), mode in product(geometry(), CHOICES, ('radius', 'lag')):
            bands, seen = audit(g, k, s, mode)
            self.assertGreater(seen, 0)
            self.assertFalse(bands, (g, k, s, mode, bands))

    def test_simultaneous_excess(self):
        for g, (k, s) in product(geometry(), CHOICES):
            bands, _ = audit(g, k, s, 'above')
            stop = F(1, 2) if g in TWO and s else F(1)
            boundaries = sorted({F(0), stop, F(1), *(x for b in bands for x in b[:2])})
            for x in boundaries + [(l+r)/2 for l, r in pairwise(boundaries)]:
                self.assertEqual(any(b.has(x) for b in bands), 0 < x < stop, (g, k, s, x, bands))


def actual(n, d, save):
    if not F(2, 3) < d < 1:
        return None
    y, z = factors(n, save)
    cut = y*(1-d), z*(1-d)
    return cut if max(cut) < d/2 else None


def direct(d, phase, offset):
    """Absolute nearest indices including the two ties. Offset is a physical length."""
    return tuple(min(range(-5, 6), key=lambda i: (abs(v+offset-phase-i*d), -i)) for v in (-1, 0, 1))


def verify(test, row, selected):
    g = int(row['geometry'])
    d, r, v = (F(selected[k]) for k in ('delta', 'radius', 'lag'))
    pair = geometry()[g]
    test.assertIn(row['x'], inventory()[g, row['z_a']+row['z_b']])
    for index, (t, (i, j)) in enumerate(zip('ab', (pair[:2], pair[2:]), strict=True)):
        x, p, q, s, lag = (F(row[k+'_'+t]) for k in ('x', 'facing', 'far', 'shift', 'lag'))
        test.assertTrue(all(0 <= z < d for z in (x, p, q)))
        test.assertEqual((p+lag) % d, q)
        test.assertTrue(abs(s) <= r and abs(lag) <= v)
        horizontal, a, b = (direct(d, phase, 0) for phase in (x, p, q))
        af, ab = (direct(d, phase, -s) for phase in (p, q))
        test.assertEqual(LETTERS[gaps(horizontal)], row['x'][index])
        test.assertEqual(LETTERS[gaps(a)]+LETTERS[gaps(b)], row['z_'+t])
        test.assertEqual(LETTERS[gaps(af)]+LETTERS[gaps(ab)], row['targets_'+t])
        test.assertEqual(gaps(af)+gaps(ab), tuple(ids(row['gaps_'+t])))
        jumps = a[1]-af[1], b[1]-ab[1]
        test.assertEqual(jumps, tuple(ids(row['jumps_'+t])))
        u, w = tuple(k-af[1] for k in a), tuple(k-ab[1] for k in b)
        steps, first, last, eq = observation(i, j, horizontal, a, b)
        test.assertEqual(observation(j, i, horizontal, a, b),
                         (tuple(-k for k in steps), last, first, eq))
        test.assertEqual(steps, tuple(ids(row['steps_'+t])))
        for name, count in (('start', first), ('end', last)):
            test.assertEqual(tuple(ids(row[name+'_'+t])),
                             (count[0]+u[1], count[1]+w[1]))
    for k in ('start', 'end', 'steps'):
        test.assertEqual(row[k+'_a'], row[k+'_b'])
    if selected['gaps'] == '1':
        test.assertEqual(row['gaps_a'], row['gaps_b'])


def ranges(d, save, axis):
    h = d/2
    value = factors(22, save)[axis]*(1-d)
    cuts = sorted({0, h, *(t for t in (value,) if 0 < t < h)})
    return set(pairwise(cuts)) | {(t, t) for t in cuts}


SPACINGS = {F(2, 3), F(7, 10), F(3, 4), F(39, 50), F(4, 5), F(9, 10), F(1)}


class Archive(unittest.TestCase):
    def test_binding(self):
        base = DOCS/'r420'
        for f, digest in [('PLAN.md', '346fb82e9bd058975f32e516cef0ecd3a1fed33097f4830b1443eb1436289329'),
                          ('inputs.sha256', '8f899a95efe9a442e7675a719657b0d4f464c39fd0776069633fce5af473da6f')]:
            self.assertEqual(sha256((base/f).read_bytes()).hexdigest(), digest)
        items = [line.split() for line in (base/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(items), len({p for h, p in items})), (1033, 1033))
        for h, p in items:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(), h)

    def test_orders(self):
        self.assertEqual(sum(len(grouped()[case, 0]) for case in CASES), 31230)
        todo = set().union(*(grouped()[case, 15] for case in CASES))
        self.assertEqual(len(todo), 66)
        for r in data('orders'):
            i, n = int(r['number']), int(r['geometry'])
            todo.remove(i)
            expected = orders()[i]
            for k in expected.keys() & r.keys():
                self.assertEqual(r[k], expected[k])
            self.assertEqual(tuple(int(r[t]) for t in ('start_a', 'end_a', 'start_b', 'end_b')),
                             directions(expected))
            self.assertEqual(bool(int(r['known_x'])), n in known())
            self.assertEqual(int(r['need']), 1 if n in ONE else 2)
            self.assertIn((n, r['template']), inventory())
        self.assertFalse(todo)
        self.assertEqual([int(r['number']) for r in data('orders') if r['circulation_link']],
                         [13285, 16435, 19375])

    def test_deficits(self):
        todo = set(inventory())
        self.assertEqual((len(todo), sum(map(len, inventory().values()))), (39, 207))
        choices = {int(r['geometry']): r['template'] for r in data('orders')}
        for r in data('patterns'):
            n, z = int(r['geometry']), r['z']
            todo.remove((n, z))
            self.assertEqual(set(r['x_pairs'].split()), inventory()[n, z])
            a, b = candidate(n, z)
            self.assertEqual(a[0], b[0])
            for t in (1, 2):
                f, back = (p-q for p, q in zip(a[t], b[t], strict=True))
                self.assertEqual((f, back, back-f), tuple(int(r[j]) for j in ('df', 'db', 'need')))
            self.assertEqual(int(r['template']), int(choices[n] == z))
            kind = {1: 'one', 2: 'two' if z[:2] == 'AA' else 'wrong order', 3: 'too large'}
            self.assertEqual(r['test'], kind[back-f])
            if r['test'] == 'wrong order':
                self.assertIn(z[:2], ('BA', 'AC'))
        self.assertFalse(todo)

    def test_limits(self):
        todo = set(product(SPACINGS, CHOICES, geometry()))
        for r in data('limits'):
            d, n, save = F(r['delta']), int(r['geometry']), r['gaps'] == '1'
            todo.remove((d, (r['kept'], save), n))
            result = actual(n, d, save)
            self.assertEqual((r['radius'], r['lag'], r['attained']),
                             (*map(str, result), '0') if result else ('', '', ''))
        self.assertFalse(todo)

    def test_regions(self):
        todo = {(d, k, save, r, v) for d, (k, save) in product(SPACINGS, CHOICES)
                for r, v in product(ranges(d, save, 0), ranges(d, save, 1))}
        self.assertEqual(len(todo), 344)
        for i, row in enumerate(data('results'), 1):
            self.assertEqual(i, int(row['row']))
            d, r, v = (F(row[k]) for k in ('delta', 'radius', 'lag'))
            save = row['gaps'] == '1'
            rr, vv = (tuple(F(row[c+'_'+k]) for k in ('min', 'max')) for c in 'rv')
            todo.remove((d, row['kept'], save, rr, vv))
            self.assertEqual((2*r, 2*v), (sum(rr), sum(vv)))
            active = {g for g in geometry() if (p := actual(g, d, save)) and p[0] < r and p[1] < v}
            self.assertEqual(set(ids(row['geometries'])), active)
        self.assertFalse(todo)

    def test_witnesses(self):
        todo = {(r['row'], n) for r in data('results') for n in ids(r['geometries'])}
        self.assertEqual(len(todo), 720)
        for r in data('witnesses'):
            todo.remove((r['row'], int(r['geometry'])))
            verify(self, r, data('results')[int(r['row'])-1])
        self.assertFalse(todo)

    def test_examples(self):
        todo = set()
        for d, g in product((F(4, 5), F(9, 10)), (22, 1425, 2205)):
            w, t = 1-d, F(1, 1000)
            points = [(0, t), (t, 0), (t, t), (d/2, d/2)]
            if g == 22:
                points += [(w, t), (w+t, t)]
            if g == 2205 and d == F(9, 10):
                points += [(2*w, 2*w+t), (2*w+t, 2*w), (2*w+t, 2*w+t)]
            todo.update((d, g, g != 22, r, v) for r, v in points)
        for row in data('examples'):
            d, r, v = (F(row[k]) for k in ('delta', 'radius', 'lag'))
            n, save = int(row['geometry']), row['gaps'] == '1'
            todo.remove((d, n, save, r, v))
            point = actual(n, d, save)
            found = point is not None and r > point[0] and v > point[1]
            self.assertEqual(row['match'], str(int(found)))
            if found:
                verify(self, row, row)
            else:
                self.assertFalse(any(row[k] for k in row if k.endswith(('_a', '_b'))))
        self.assertFalse(todo)

    def test_ties(self):
        for d in SPACINGS:
            if d in (F(2, 3), F(1)):
                continue
            for phase, offset in product((0, d/2, (1-d/2) % d), (0, -d/2, d/2)):
                absolute = direct(d, phase, offset)
                self.assertEqual(absolute, marked(d, phase-offset))
                for x, index in zip((-1, 0, 1), absolute, strict=True):
                    residual = x+offset-phase-d*index
                    self.assertTrue(-d/2 <= residual < d/2)

    def test_controls(self):
        for n in (416, 419):
            old = [r for r in table('results', n) if r['kept'] in ('both', 'difference')]
            self.assertTrue(old and all(not r['geometries'] for r in old))
        for row in data('results'):
            if F(row['radius']) == 0 or F(row['lag']) == 0 or F(row['delta']) in (F(2, 3), 1):
                self.assertFalse(row['geometries'])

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
        self.assertEqual(len(masks), 3)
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
