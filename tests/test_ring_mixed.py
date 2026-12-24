"""Checks on the local expansion and the phase-uniform interaction bound."""
import unittest
from fractions import Fraction

import numpy as np

from physics_first.ring_grid import TrigRim
from physics_first.ring_mixed import (ORDER, WIDTH, Patch, bandwidth, bernstein, exact_modes,
                                      hull, local_dct, local_matrix, mode_values, modes,
                                      rms_table, subdivide, velocity_remainder)
from physics_first.ring_mixed_check import four, inputs, manufactured, square_probes


class MixedTests(unittest.TestCase):
    def test_exact_bernstein_subdivision(self):
        # t²−t+1/4 reaches zero at 1/2, exposed after one subdivision.
        q = [Fraction(1, 4), -1, 1]
        b = bernstein(q)
        self.assertEqual(b, [Fraction(1, 4), Fraction(-1, 4), Fraction(1, 4)])
        p, r = subdivide(b)
        self.assertEqual(p[::-1], r)
        self.assertEqual(hull(q, 1), (0, Fraction(1, 4)))
        self.assertEqual(hull(q, 0)[0], Fraction(-1, 4))

    def test_exact_modes_against_interpolation(self):
        exact = exact_modes(ORDER)
        self.assertTrue(all(r == [0] for r in exact[:4]))
        t = np.arange(17)/16
        values = mode_values(t, ORDER)
        for k, poly in enumerate(exact):
            for x, v in zip(t, values[:, k], strict=True):
                f = Fraction(x)
                expected = sum(c*f**i for i, c in enumerate(poly))
                self.assertAlmostEqual(v, float(expected), places=12)
        self.assertAlmostEqual(modes()[4]['amplitude'], 9/32)
        self.assertAlmostEqual(modes()[4]['span'], 9/32)
        self.assertAlmostEqual(modes()[4]['jump'], 2.)
        self.assertEqual(modes()[5]['jump'], 0.)

    def test_coordinate_transforms(self):
        p = np.linspace(-1.9, 1.9, 25)
        a = local_matrix(p, ORDER)
        b = local_dct(p, ORDER)
        np.testing.assert_allclose(a, b, atol=5e-15, rtol=1e-13)
        for i, x in enumerate(p):
            for t in (-1., -.25, 0., .76, 1.):
                v = np.polynomial.chebyshev.chebvander(t, ORDER-1)
                actual = np.polynomial.chebyshev.chebvander((x+t)/WIDTH, ORDER-1)
                # Avoid combining roundoff from two evaluations near a high-mode zero.
                coord = (Fraction(x)+Fraction(t))/Fraction(WIDTH)
                exact = [Fraction(1), coord]
                for _ in range(2, ORDER):
                    exact.append(2*coord*exact[-1]-exact[-2])
                reference = np.array([exact], dtype=float)
                for values in (v @ a[i], actual):
                    np.testing.assert_allclose(values, reference, rtol=0., atol=1e-14)

    def test_patch_edge_roundoff_and_rejection(self):
        center = np.array([-29.480762113533157, 7.500000000000002])
        points = square_probes(center)
        self.assertEqual(np.unique(points, axis=0).shape, (289, 2))
        self.assertLessEqual(abs(points-center).max(), WIDTH)
        field = Patch.sample(center, 10, lambda x: x-center)
        np.testing.assert_allclose(field.evaluate(points), points-center, rtol=0., atol=1e-14)
        with self.assertRaisesRegex(ValueError, 'outside patch'):
            field.evaluate(np.array([center-[WIDTH+.0001, 0.]]))

    def test_bandwidth_and_clearance(self):
        patch = Patch.sample(np.zeros(2), 32, lambda x: x)
        curve = TrigRim(np.zeros(2), 1, np.ones(128))
        self.assertEqual(bandwidth(curve, 32), 4095)
        with self.assertRaisesRegex(ValueError, 'unresolved'):
            rms_table(patch, curve, 8190)
        with self.assertRaisesRegex(ValueError, 'coverage'):
            rms_table(patch, TrigRim(np.zeros(2), 1, 2.01*np.ones(128)), 8192)

    def test_analytic_remainder(self):
        case = inputs()[0]['nominal']
        vals = [velocity_remainder(n, case) for n in (24, 28, 32)]
        self.assertTrue(vals[0] > vals[1] > vals[2] > 0)
        self.assertLess(vals[2], 2.29e-12)
        self.assertAlmostEqual(velocity_remainder(32, case, WIDTH/2)*2**32, vals[-1], places=21)

    def test_mixed_manufactured_control(self):
        checks = manufactured()
        for row in checks['polynomial']:
            self.assertGreater(abs(row['reference']), 1e-7)
            self.assertLess(row['discrepancy'], 1e-11)
            self.assertLess(abs(row['primary']), row['bound'])
        self.assertAlmostEqual(*(x['primary'] for x in checks['polynomial']), places=12)

    def test_four_terms(self):
        values = {(x, z): 2.+x-4*z+.125*x*z for x in (0., .5) for z in (0., .25)}
        self.assertEqual(four(values, (.5, .25)), .015625)
        self.assertEqual(four(values, (0., .25)), 0.)
