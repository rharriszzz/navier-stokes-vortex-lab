"""Polynomial inversion, continuity, arbitrary data and absolute-weight bounds."""
import math
import unittest

import numpy as np

from physics_first.ring_cubic import weights
from physics_first.ring_reconstruct import (controls, corrected, monomial_inverse, norms,
                                             reconstruction)


class ReconstructionMethods(unittest.TestCase):
    def test_mean_moment_matrix(self):
        j = np.arange(-1., 3.)
        t = np.linspace(0., 1., 13)
        for ratio in (0., .25, .5, .75, 1.):
            m = np.column_stack((np.ones(4), j, j*j+ratio**2/12, j**3+j*ratio**2/4))
            self.assertAlmostEqual(np.linalg.det(m), 12.)
            n = np.polynomial.polynomial.polyvander(t, 3)
            w = corrected(t, ratio)
            np.testing.assert_allclose(m @ monomial_inverse(ratio), np.eye(4), atol=1e-14, rtol=0.)
            np.testing.assert_allclose(w @ m, n, atol=1e-14, rtol=0.)
            np.testing.assert_allclose(n @ monomial_inverse(ratio), w, atol=1e-14, rtol=0.)
        np.testing.assert_array_equal(corrected(t, 0.), weights(t))
        for value in (-1e-10, 1.01, math.nan):
            with self.assertRaisesRegex(ValueError, 'ratio'):
                reconstruction(value)

    def test_joins(self):
        for ratio in (0., .125, .25, .5, .98, 1.):
            left, right = corrected(np.array([0., 1.]), ratio)
            self.assertEqual(right[0], 0.)
            self.assertEqual(left[-1], 0.)
            np.testing.assert_array_equal(left[:3], right[1:])
            c = ratio**2/24
            np.testing.assert_allclose(left, [-c, 1+2*c, -c, 0.], rtol=0., atol=1e-15)

    def test_operator_bounds(self):
        t = np.linspace(0., 1., 2049)
        for rho in (0., .25, .5, 1.):
            w = corrected(t, rho)
            a, b = norms(rho)
            np.testing.assert_allclose(w.sum(axis=1), 1., atol=1e-15, rtol=0.)
            self.assertLessEqual(abs(w).sum(axis=1).max(), a+1e-15)
            derivative = np.diff(w, axis=0)*(len(t)-1)
            diff_weights = -derivative[:, :3].cumsum(axis=1)
            self.assertLessEqual(abs(diff_weights).sum(axis=1).max(), b)

    def test_arbitrary_data_and_drift(self):
        t = np.arange(-3, 5)*.5
        a = np.arange(128).reshape(8, 8, 2)
        data = np.cos(a*.246)**3+np.sin(a*.918)
        x, z = np.meshgrid(np.linspace(-1., 1., 67), np.linspace(-1., 1., 15))
        pts = np.column_stack((x.ravel(), z.ravel()))
        for rho in (0., .25, .5, 1.):
            kind = reconstruction(rho)
            grid = kind((t, t), data, .5)
            values = grid.interpolate(pts)
            np.testing.assert_allclose(values, grid.independent(pts), rtol=0., atol=2e-14)
            moved = kind((t, t), data+[3., -4.], .5)
            np.testing.assert_allclose(moved.independent(pts), values+[3., -4.], rtol=0., atol=5e-14)
            self.assertLessEqual(np.linalg.norm(values, axis=1).max(), grid.field_bounds()[0])
            with self.assertRaisesRegex(ValueError, 'incomplete'):
                grid.interpolate(np.array([[-1.2, 0.]]))

    def test_polynomial_controls(self):
        results = controls()
        self.assertEqual(len(results), 32)
        for row in results:
            self.assertLess(row['integral'], 2e-5)
            self.assertLess(row['velocity'], 1e-9)
            self.assertLess(row['circulation']*row['normal_y'], 0.)
        self.assertEqual(len({r['net'] for r in results}), 1)
