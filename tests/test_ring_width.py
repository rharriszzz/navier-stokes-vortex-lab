"""Analytic, conditioning and propagation checks for the release widths."""
import unittest

import numpy as np

from physics_first.ring_contour_check import resolved
from physics_first.ring_exchange_check import SETTINGS
from physics_first.ring_width import (FLOORS, Measurement, boundary, interior, principal,
                                      translation, widths)
from physics_first.ring_width_check import charges, controls, inputs


class WidthTests(unittest.TestCase):
    def test_inputs(self):
        budgets, fixed, water, material, profiles = inputs()
        self.assertEqual(len(budgets), len(material))
        for (mm, paired, f, origin, label), row in budgets.items():
            key = mm, 'pair' if paired else 'isolated', f
            self.assertGreater(float(water[key]['error_level']), 0)
            self.assertGreater(float(fixed[key]['error_level_rate_s2']), 0)
            self.assertIn((*key, origin, label), material)
            self.assertEqual(len(profiles[*key, origin]), 128)

    def test_ellipse_disk_drift_gaussian(self):
        result = controls()
        self.assertEqual(len(result['gaussian']), 6)
        self.assertEqual(len(result['ellipse']), 3)
        for test in result['ellipse'][:2]:
            self.assertAlmostEqual(test['major_speed'], 0.)
            self.assertAlmostEqual(test['minor_speed'], 0.)
        self.assertGreater(abs(result['ellipse'][1]['dxy']), .1)
        self.assertLess(result['ellipse'][2]['major_speed'], 0.)

    def test_nonuniform_area_change(self):
        # Unit square about the origin. u = (x², xy), div u = 3x.
        p, w = np.polynomial.legendre.leggauss(5)
        xy = np.array(np.meshgrid(p, p)).reshape(2, -1).T/2
        m, change = interior(xy, np.outer(w, w).ravel()/4, xy*xy[:, :1], 3*xy[:, 0])
        np.testing.assert_allclose(m, [1, 0, 0, 1/12, 0, 1/12], atol=1e-14)
        np.testing.assert_allclose(change, [0, 1/3, 0, 0, 0, 0], atol=1e-14)
        np.testing.assert_allclose(translation(m, np.array([2., 3.])),
                                   [0., 2., 3., 0., 0., 0.], atol=1e-14)

    def test_product_need_not_follow_area(self):
        # Rectangle with outward speed y² on the right edge only.
        z, w = np.polynomial.legendre.leggauss(6)
        p = np.column_stack((2+0*z, z))
        points = np.vstack([p, -p, np.column_stack((2*z, z*0+1)), np.column_stack((2*z, z*0-1))])
        normal = np.repeat([[1., 0], [-1., 0], [0, 2.], [0, -2.]], 6, axis=0)
        raw = boundary(points, normal*np.tile(w, 4)[:, None], np.zeros(24),
                       np.r_[w*z*z, np.zeros(18)])
        result = widths(raw, FLOORS, True)
        self.assertAlmostEqual(result['area_fraction'].value, 1/12)
        self.assertAlmostEqual(result['excess'].value, 1/30)
        self.assertAlmostEqual(widths(raw, FLOORS, False)['product'].value, 0.)

    def test_orientation_bound_and_gap(self):
        cov = np.diag([1., 1.01])
        rate = np.array([[1., 2.], [2., -1.]])
        first = principal(cov, rate, .001, .002)
        perturbed = principal(cov+np.array([[0, -.001], [-.001, 0]]), rate+.002*np.eye(2), 0, 0)
        for name in ('minor', 'major', 'major_speed', 'minor_fraction'):
            self.assertLess(abs(first[name].value-perturbed[name].value), first[name].error)
        weak = principal(cov, rate, .002, 0)
        self.assertNotIn('angle', weak)
        self.assertEqual(resolved(weak['minor_speed'].value, weak['minor_speed'].error), 'unresolved')
        with self.assertRaises(ValueError):
            principal(cov, rate, .001, 0, circle=True)
        with self.assertRaises(ValueError):
            principal(cov, rate, 1., 0)
        with self.assertRaises(ValueError):
            principal(cov, np.triu(rate), 0., 0.)

    def test_noncompensating_refinement(self):
        def blank():
            return Measurement(*(np.zeros_like(FLOORS) for _ in range(5)),
                               dict(water_residual=0., fixed_residual=0.))
        rows = {k: blank() for k in SETTINGS}
        rows['divisor_64'].independent[2, 5] = -1e-5
        self.assertAlmostEqual(charges(rows)['subtotal'][2, 5], .00011)
        rows['fine'].independent[1:, 1] = [1e-4, -1e-4]
        with self.assertRaises(ValueError):
            charges(rows)

    def test_strict_sign(self):
        self.assertEqual(resolved(-1., .25), 'unresolved')
        self.assertEqual(resolved(-1., .249999), 'negative')
