"""Sharp allowance bounds, constructive placements and the R420 reader."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_coupling import (Bounds, FINE, Layout, SELECTIONS, check, limits,
                                         pieces, possible, read, template)
from physics_first.ring_coupling_query import query
from tests.test_ring_lag import CASES, D, SPACINGS

E = F(1, 10**30)
HIGH = F(9, 10)
SMALL = {177, 481, 1425, 1577}
LARGE = set(CASES) - SMALL


def found(d, r, v, kept='difference', gaps=False, x='hidden'):
    return {n for n, p in CASES.items() if possible(p, d, r, v, kept, gaps, x)}


class Limits(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual({g: template(pair) for g, pair in CASES.items()},
                         {22: 'AAAC', 177: 'BABC', 481: 'BABC', 1425: 'ACBC',
                          1577: 'ACBC', 1893: 'AABA', 2205: 'AABC'})
        self.assertIsNone(template((0, 8, 4, 3)))
        self.assertIsNone(limits((0, 8, 4, 3), D))

    def test_any_positive(self):
        for d, (k, g) in product(SPACINGS, SELECTIONS):
            self.assertEqual(found(d, E, E, k, g), SMALL)
            self.assertEqual(found(d, E, E, k, g, 'known'), SMALL-{481, 1577})
            self.assertFalse(found(d, 0, d/2, k, g))
            self.assertFalse(found(d, d/2, 0, k, g))

    def test_strict_shift_without_gaps(self):
        for d in SPACINGS:
            w = 1-d
            self.assertEqual(found(d, w-E, d/2), SMALL)
            self.assertEqual(found(d, w, d/2), SMALL)
            self.assertEqual(found(d, w+E, E), set(CASES))
            self.assertEqual(found(d, d/2, E, 'both', False, 'known'), set(CASES)-{481, 1577})

    def test_strict_both_with_gaps(self):
        for d in SPACINGS:
            w = 1-d
            self.assertEqual(found(d, d/2, d/2, 'both', True), SMALL if d <= D else set(CASES))
            for n in LARGE:
                self.assertEqual(limits(CASES[n], d, gaps=True),
                                 None if d <= D else Bounds(2*w, 2*w))
            if d > D:
                for r, v in product((2*w-E, 2*w, 2*w+E, d/2), repeat=2):
                    expected = set(CASES) if min(r, v) > 2*w else SMALL
                    self.assertEqual(found(d, r, v, 'both', True), expected)
                    self.assertEqual(found(d, r, v, 'difference', True), expected)

    def test_spacing_endpoints(self):
        for d, (k, g) in product((E, F(1, 2), FINE-E, FINE, F(1)), SELECTIONS):
            self.assertFalse(found(d, d/2, d/2, k, g))
        for d in (FINE+E, D-E, D, D+E, 1-E):
            self.assertEqual(found(d, d/2, d/2), set(CASES))
            self.assertEqual(found(d, d/2, d/2, 'both', True), SMALL if d <= D else set(CASES))

    def test_interval_partition(self):
        for d, g, axis in product(SPACINGS, (False, True), ('radius', 'lag')):
            selected = list(pieces(d, g, axis))
            self.assertEqual(selected[0], (0, 0, 0))
            self.assertEqual(selected[-1], (d/2, d/2, d/2))
            for i, (a, b, p) in enumerate(selected):
                self.assertEqual(a == b, i % 2 == 0)
                self.assertEqual(a+b, 2*p)
                if i:
                    self.assertEqual(selected[i-1][1], a)
                def observe(t):
                    return found(d, t, d/2, gaps=g) if axis == 'radius' else found(d, d/2, t, gaps=g)
                self.assertEqual(observe(p), observe((a+9*b)/10))
                self.assertEqual(observe(p), observe((9*a+b)/10))

    def test_constructive_excess_and_reversal(self):
        for pair, d, g in product(CASES.values(), SPACINGS, (True, False)):
            point = limits(pair, d, gaps=g)
            if not point:
                continue
            for r, v in product((point.radius+E, d/2), (point.lag+E, d/2)):
                x, a, b = possible(pair, d, r, v, 'both', g)
                for t in (a, b):
                    self.assertEqual((t.facing+t.lag) % d, t.far)
                    self.assertLessEqual(abs(t.lag), v)
                    self.assertLessEqual(abs(t.shift), r)
                for reverse in (False, True):
                    u = read(*pair[:2], d, x[0], a)
                    w = read(*pair[2:], d, x[1], b)
                    for kept in ('both', 'difference'):
                        self.assertEqual(u.saved(kept, g, reverse), w.saved(kept, g, reverse))
                    if g and pair in [CASES[i] for i in LARGE]:
                        self.assertEqual(u.targets, 'AA')

    def test_half_steps_and_ties(self):
        # At phase +δ/2 the zero is assigned index 0. At phase -δ/2 it is 1.
        h = D/2
        self.assertEqual(read(0, 23, D, 'A', Layout(h, 0, h, -h)).jumps, (1, 0))
        self.assertEqual(read(0, 23, D, 'A', Layout(h, 0, -h, -h)).jumps, (0, -1))
        a = h-(1-D)
        p = read(0, 23, D, 'A', Layout(a, D-a, 0, -h))
        self.assertEqual((p.z, p.targets), ('AB', 'AB'))
        self.assertEqual(p.gaps, (1, 1, 1, 2))

    def test_narrow_opposite_signs(self):
        t = F(1, 1000)
        x, a, b = possible(CASES[1425], D, t, t, 'both', True, 'known')
        self.assertEqual((x, a.lag, b.lag, a.shift, b.shift), ('AA', t, -t, t, -t))
        expected = ((0, 2, 0, -2), (-1, 0), (2, 1, 2, 1))
        self.assertEqual(read(15, 23, D, 'A', a).saved('both', True), expected)
        self.assertEqual(read(0, 23, D, 'A', b).saved('both', True), expected)

    def test_limits_inputs(self):
        for args in ((0,), (2,), (.8,), (D, -E), (D, 0, D/2+E), (D, True),
                     (D, 0, 0, 'none'), (D, 0, 0, 'both', 1), (D, 0, 0, 'both', False, 'x')):
            with self.assertRaises(ValueError):
                check(*args)
        with self.assertRaises(ValueError):
            list(pieces(D, False, 'x'))


class Reader(unittest.TestCase):
    def test_tables(self):
        lines = query(HIGH, kept='both', gaps=True)
        self.assertEqual(len(lines), 28)
        self.assertIn('ρ {1/5}    ν {9/20}    orders 36    comparisons 36', lines)
        self.assertIn('ρ (1/5, 9/20)    ν (1/5, 9/20)    orders 66    comparisons 66', lines)

    def test_missing_and_separated(self):
        self.assertEqual(query(D, measurement='combined', site=('upper', '.5'))[-1],
                         'No signed circulation link on this map.')
        for lines in (query(D, problem='original'), query(D, order=2205, gaps=True),
                      query(FINE), query(1), query(D, horizontal='known', order=481)):
            self.assertEqual(lines[-1], 'No conflict for any allowed bounds.')

    def test_example(self):
        lines = query(D, E, E, 'both', True, measurement='combined', order=13285)
        self.assertIn('Narrow 0.0 mm    order 13285    x cells AA', lines)
        self.assertEqual(lines[6], lines[8])
        self.assertIn('retained (-1, 0)    gaps (2, 1, 2, 1)', lines[6])

    def test_point_queries(self):
        for measure, h, count in (('combined', 'hidden', 3), ('position', 'hidden', 36),
                                  ('position', 'known', 16)):
            lines = query(D, D/2, D/2, gaps=True, measurement=measure, horizontal=h, limit=0)
            self.assertEqual(len(lines), 4)
            self.assertTrue(lines[-1].endswith(f'orders {count}    comparisons {count}'))

    def test_slices(self):
        for lines in (query(HIGH, lag=F(1, 5), gaps=True), query(HIGH, radius=F(1, 5), gaps=True)):
            self.assertEqual(len(lines), 8)
            self.assertTrue(lines[3].endswith('comparisons 0'))
            self.assertTrue(all(s.endswith('comparisons 36') for s in lines[4:]))

    def test_bad_query(self):
        for opts in ({'limit': -1}, {'limit': True}, {'order': 0}, {'site': ('upper', '.1')},
                     {'measurement': 'unsigned'}, {'gaps': 0}, {'lag': -E}, {'radius': D}):
            with self.assertRaises(ValueError):
                query(D, **opts)


if __name__ == '__main__':
    unittest.main()
