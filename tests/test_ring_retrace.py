"""R387. Signed comparison, sensitivity and rejection tests."""
from fractions import Fraction as F
from itertools import product
from math import pi
from types import SimpleNamespace
import unittest

from physics_first.ring_calibration import Interval
from physics_first.ring_grid_check import PERCENT
from physics_first.ring_outline_geometry import OFFSETS
from physics_first.ring_outline_measure import PRIMARY
from physics_first.ring_retrace import (ASSIGNMENTS, COMPARISONS, EDGES, IDENTITY, Difference,
                                        charges, compare, outcomes, scaled, select, separation)
from physics_first.ring_retrace_controls import exact
from physics_first.ring_retrace_forward import secant

O, L, R, D, U = OFFSETS


class Assignment(unittest.TestCase):
    def test_unordered_pairs_include_each_distinct_assignment(self):
        self.assertEqual(ASSIGNMENTS, tuple(divmod(i, 5) for i in range(25)))
        self.assertEqual(set(COMPARISONS), {(a, b) for a, b in product(range(25), repeat=2) if a < b})
        self.assertEqual(len(COMPARISONS), 300)
        self.assertEqual(len(EDGES), 10)

    def test_no_oriented_double_count(self):
        self.assertEqual(outcomes('fail', 'pass'), 'pass_fail')
        self.assertEqual(outcomes('pass', 'fail'), 'pass_fail')
        self.assertEqual(outcomes('unresolved', 'fail'), 'fail_unresolved')
        with self.assertRaises(ValueError):
            outcomes('pass', 'uncertain')

    def test_identity_is_not_an_unresolved_shift(self):
        self.assertEqual(select({}, 2, 2), IDENTITY)
        self.assertEqual(IDENTITY.direction('separate', True), 'fixed')
        self.assertEqual(Difference(F(0), F(0), 1., 2.).direction('paired'), 'unresolved')
        with self.assertRaises(ValueError):
            select({}, 5, 5)

    def test_reversal_preserves_cost(self):
        p = Difference(F(-1), F(-9, 10), .2, .25)
        q = select({(0, 3): p}, 3, 0)
        self.assertEqual(q, Difference(F(1), F(9, 10), .2, .25))
        self.assertEqual(q.direction('paired'), 'positive')
        self.assertEqual(q.direction('separate'), 'unresolved')
        self.assertEqual(q.reverse(), p)

    def test_invalid_pair_refused(self):
        for a, b in [(1, 1), (2, 1), (-1, 0), (0, 25)]:
            with self.assertRaises(ValueError):
                compare(a, b, 'paired', {}, {}, None, None, None)

    def test_mixed_versus_radial(self):
        for s in (-1, 1):
            n, c = exact(L, U, 'mixed', s)
            self.assertAlmostEqual(n, -.002*pi, places=14)
            self.assertAlmostEqual(c, s*pi*(.006+3e-6), places=14)
            self.assertEqual(exact(L, U, 'radial', s), (0, 0))
            self.assertAlmostEqual(exact(D, O, 'radial', s)[1], 4e-6*s*pi, places=14)

    def test_all_analytic_triangle_identities(self):
        for a, b, c in product(OFFSETS, repeat=3):
            for k in ('mixed', 'radial'):
                total = [exact(i, j, k, -1) for i, j in [(a, b), (b, c), (c, a)]]
                for v in zip(*total, strict=True):
                    self.assertAlmostEqual(sum(v), 0., places=14)


class Accounting(unittest.TestCase):
    def setUp(self):
        self.k = Interval(1.5, 1.49, 1.51)
        self.scale = PERCENT*self.k/Interval(-10., -10.1, -9.9)
        self.s = F(-15)
        self.df = Difference(F(1, 8), F(1, 8), .001, .01)
        self.dg = Difference(F(-1, 8), F(-1, 8), .002, .02)

    def test_unchanged_side_and_units(self):
        p, r, v, e, terms = scaled(self.k, self.scale, self.s, self.df, IDENTITY, 'paired')
        self.assertEqual((p, v), (F(-15, 8), F(-3, 16)))
        self.assertGreater(r, .015)
        self.assertGreater(e, .0015)
        self.assertGreaterEqual(terms['section_cost'], self.df.paired)

    def test_both_costs_survive_exact_cancellation(self):
        p, r, v, e, _ = scaled(self.k, self.scale, self.s, self.df, self.df, 'separate')
        self.assertEqual((p, v), (0, 0))
        self.assertGreater(r, .30)
        self.assertGreater(e, .03)

    def test_larger_difference_than_two_points(self):
        p, r, v, e, _ = scaled(self.k, self.scale, self.s, self.df, self.dg, 'paired')
        self.assertEqual(separation(p, r)['two_points'], 'above')
        self.assertEqual(p, -F(15, 4))
        self.assertEqual(v, -F(3, 8))
        self.assertGreater(e, 0)

    def test_incompatible_direct_change(self):
        wrong = Difference(self.df.value, F(0), .001, .002)
        with self.assertRaises(ValueError):
            scaled(self.k, self.scale, self.s, wrong, self.dg, 'separate')

    def test_strict_two_point_edges(self):
        for sign in (1, -1):
            for x, expected in [(1, 'below'), (1.5, 'unresolved'), (2, 'unresolved'),
                                (2.5, 'unresolved'), (2.75, 'above')]:
                self.assertEqual(separation(sign*F(x), F(1, 8))['two_points'], expected)
            self.assertEqual(separation(sign*(F(5, 2)+F(1, 10**18)), F(1, 8))['two_points'], 'above')

    def test_no_unrecorded_cost_model(self):
        with self.assertRaises(ValueError):
            self.df.cost('free')
        with self.assertRaises(ValueError):
            separation(2, F(-1))

    def test_both_endpoint_costs_and_all_residuals(self):
        small, wide, extra = charges((0., 6.), (1., 5.), 1., 2., 3., 4., 5.)
        self.assertGreater(extra, 15)
        self.assertGreater(small, 16)
        self.assertGreater(wide, 26)
        with self.assertRaises(ValueError):
            charges((0., 0.), (1., 5.), 1., 2., 3., 4., 5.)

    def test_signed_secants_on_distinct_axes(self):
        u = {3: (4, 7)}
        w = {L: {PRIMARY: {3: (-1, 2)}}, U: {PRIMARY: {3: (1, 5)}}}
        q = {L: {3: (500, -1000)}, U: {3: (500, 2500)}}
        obj = SimpleNamespace(weights=w, divided=q)
        for s in (-1, 1):
            a, b, err = secant(obj, 1, 4, u, s)
            self.assertEqual(a, dict(net=29, loop=-2*s))
            self.assertEqual(a, b)
            self.assertEqual(err, 0)
        q[L][3] = (500, 1000)
        with self.assertRaisesRegex(ValueError, 'secant'):
            secant(obj, 1, 4, u, 1)
