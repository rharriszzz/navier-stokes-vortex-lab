"""R389. Corner crossings, signed conventions and direct costs."""
from fractions import Fraction as F
from itertools import permutations, product
import unittest

import numpy as np

from physics_first.ring_loop import RESOLVED
from physics_first.ring_outline_geometry import OFFSETS
from physics_first.ring_reconstruct import monomial_inverse
from physics_first.ring_retrace import Difference, select
from physics_first.ring_secant import MOVED, coefficients, parts, steps
from physics_first.ring_secant_compare import check_update, direct_cost, summary


class TensorDifferences(unittest.TestCase):
    def setUp(self):
        self.p = np.array([[4.001, 4.999], [4.999, 4.001], [3.125, 4.875],
                           [4., 5.], [3.875, 4.001], [5.998, 5.002]])
        self.dn = np.array([[2., 3.], [-1., 2.], [1., 0.], [3., -1.], [0., 1.], [1., 1.]])
        self.shape = (10, 11, 2)

    def independent(self, points):
        """Subtract whole inverse moment stencils at the two endpoints."""
        result = np.zeros(self.shape)
        inverse = monomial_inverse(1.)
        for p, weight in zip(points, self.dn, strict=True):
            i, j = np.floor(p).astype(int)
            x, z = [np.array([1., t, t*t, t*t*t]) @ inverse for t in p-[i, j]]
            result[i-1:i+3, j-1:j+3] += x[:, None, None]*z[None, :, None]*weight
        return result

    def test_steps(self):
        self.assertEqual(len(MOVED), 6)
        for i, j in MOVED:
            a, b = OFFSETS[i], OFFSETS[j]
            h, t = steps(a, b)
            self.assertEqual(t, F(1, 250))
            self.assertEqual(steps(b, a), (tuple(-x for x in h), t))
            self.assertEqual([int(500*x) for x in h], [v-u for u, v in zip(a, b, strict=True)])
        self.assertEqual(steps(OFFSETS[0], OFFSETS[1]), ((F(-1, 500), 0), F(1, 500)))

    def test_invalid_steps(self):
        for a, b in [((0, 1), (0, 1)), ((1, 1), (1, 0)), ((0, 0), (2, 0))]:
            self.assertRaises(ValueError, steps, a, b)

    def test_all_ordered_displacements(self):
        base = self.independent(self.p)
        for a, b in permutations(OFFSETS, 2):
            h, length = steps(a, b)
            delta = np.array(h, dtype=float)
            result = coefficients(self.p, self.dn, self.shape, h)
            expected = (self.independent(self.p+delta)-base)/float(length)
            np.testing.assert_allclose(result, expected, rtol=0., atol=1e-10)

    def test_change_of_coordinates(self):
        for i, j in MOVED:
            h, _ = steps(OFFSETS[i], OFFSETS[j])
            a = coefficients(self.p, self.dn, self.shape, h)
            b = coefficients(self.p[:, ::-1], self.dn[:, ::-1], (11, 10, 2), h[::-1])
            np.testing.assert_allclose(a, b.swapaxes(0, 1)[:, :, ::-1], rtol=0., atol=1e-13)

    def test_reversal_and_orientation(self):
        for i, j in MOVED:
            h, _ = steps(OFFSETS[i], OFFSETS[j])
            a = coefficients(self.p, self.dn, self.shape, h)
            b = coefficients(self.p+np.array(h, dtype=float), self.dn, self.shape,
                             tuple(-x for x in h))
            np.testing.assert_allclose(a, -b, rtol=0., atol=1e-11)
            np.testing.assert_array_equal(a, -coefficients(self.p, -self.dn, self.shape, h))

    def test_tensor_cubic_square_means(self):
        # Cubics in BOTH axes, including the x³z³ interaction, at double crossings.
        p = self.p[:2]
        for i, j in MOVED:
            h, length = steps(OFFSETS[i], OFFSETS[j])
            delta = np.array(h, dtype=float)
            w = coefficients(p, self.dn[:2], self.shape, h)
            for a, b in product(range(4), repeat=2):
                def averages(k, n):
                    u = np.arange(n, dtype=float)-5
                    return ((u+.5)**(k+1)-(u-.5)**(k+1))/(k+1)

                def truth(y):
                    x, z = (y-5).T
                    return x**a*z**b
                field = np.outer(averages(a, 10), averages(b, 11))
                actual = np.einsum('ij,ijk->k', field, w)*float(length)
                target = (truth(p+delta)-truth(p)) @ self.dn[:2]
                np.testing.assert_allclose(actual, target, rtol=0., atol=1e-12)

    def test_no_zero_length_branch(self):
        for h in ((0, 0), (0, 1), (-2, 0)):
            self.assertRaises(ValueError, coefficients, self.p, self.dn, self.shape, h)
        self.assertRaises(ValueError, lambda: list(parts(np.array([.5]), 0.)))

    def test_starts_on_line(self):
        a, = parts(np.array([0.]), -.002)
        self.assertEqual(a[1], -1)
        b, = parts(np.array([0.]), .002)
        self.assertEqual(b[1], 0)
        self.assertAlmostEqual(float(a[2].sum()), 0., places=13)

    def test_missing_support(self):
        self.assertRaises(ValueError, coefficients, self.p, self.dn, (6, 6, 2), (F(1, 500), F(0)))
        self.assertRaises(ValueError, coefficients, self.p, self.dn[:1], self.shape,
                          (F(1, 500), F(0)))


class ChargeChecks(unittest.TestCase):
    def test_forward_terms(self):
        c, scaled = direct_cost(.25, .125, F(1, 250), 1., .001, .002, .003)
        self.assertGreater(scaled, F(1, 250))
        self.assertGreater(c, sum(map(F, (.25, .125, scaled, .002, .002, .003))))
        self.assertAlmostEqual(c, .386, places=13)

    def test_no_missing_costs(self):
        for inputs in [(0., .1, 1., .2, .1, 0., 0.), (.2, .1, 1., .2, .0, .0, .0),
                       (.2, .1, 1., .2, .1, .1, -.1), (.2, .1, 0., .2, .1, .1, .1)]:
            self.assertRaises(ValueError, direct_cost, *inputs)

    def test_reversal_and_fixed_contributions(self):
        change = Difference(F(1), F(1), .2, .4)
        edges = {(1, 4): change}
        self.assertEqual(select(edges, 4, 1).direction('paired'), 'negative')
        self.assertEqual(select(edges, 1, 4).direction('separate'), 'unresolved')
        same = select(edges, 4, 4)
        self.assertEqual(same.direction('paired', True), 'fixed')
        self.assertEqual((same.paired, same.value), (0, 0))

    def test_opposing_decisions(self):
        self.assertRaises(ValueError, check_update, 'negative', 'positive', RESOLVED)
        self.assertRaises(ValueError, check_update, 'below', 'above', ('above', 'below'))
        self.assertIsNone(check_update('unresolved', 'positive', RESOLVED))

    def test_both_transition_tables(self):
        row = dict(two_points='above', old_points='unresolved', band='incompatible',
                   old_band='incompatible', old_resolved='0', resolved=1, outcomes='pass_fail')
        groups = list(summary([row]))
        self.assertEqual(len(groups), 18)
        self.assertEqual(sum(r['total'] for r in groups), 2)
        self.assertTrue(all(r['old_neither'] == r['one'] == 1 for r in groups if r['total']))
