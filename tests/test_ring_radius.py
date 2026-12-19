"""Analytic sign, geometry, derivative and decision checks for R338."""
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import ring_radius as rr
from physics_first import ring_radius_check as check


class RadiusTests(unittest.TestCase):
    def test_preflight(self):
        self.assertEqual(set(check.release_checks()), {'8', '9'})

    def test_gaussian_dissipation(self):
        for row in check.column_checks():
            self.assertLess(row['diffusion'], 0)
            self.assertAlmostEqual(row['transport'], 0., places=14)
            self.assertGreater(row['speed_mm_s'], 0)

    def test_linear_strain_changes_sign(self):
        # Manufactured instantaneous control. The added velocity is curl free.
        class Strain(check.DiffusingColumn):
            strain = np.diag([-1., 2., -1.])

            def velocity(self, p):
                return super().velocity(p) + p @ self.strain

            def state(self, p):
                u, jac, w, lap, grad = super().state(p)
                return u, jac+self.strain, w, lap, grad

        section = Strain()
        row = rr.budget(section, section.origin, .5)
        check.verify_budget(row)
        self.assertAlmostEqual(row['fractional_s'], 2*rr.NU/rr.A**2 - 1, places=11)
        self.assertLess(row['speed_mm_s'], 0)
        self.assertAlmostEqual(row['stretch'], 2*row['flux'])

    def test_three_dimensional_curl(self):
        class Linear:
            @staticmethod
            def vorticity(p):
                return p[:, [1, 2, 0]] * np.array([2., 3., 4.])
        result = rr.curl_bessel(Linear(), np.array([[0., 0., .002]]), 128)
        np.testing.assert_allclose(result, [[-3., -4., -2.]], atol=1e-12)

    def test_signed_gaussian_gradient_against_bessel(self):
        section = rr.Section(.008, True)
        p = section.origin + .001*section.basis
        h = rr.A/4096
        fd = [(section.vorticity(p+h*e)-section.vorticity(p-h*e))[:, 1]/(2*h)
              for e in rr.rs.AXES]
        np.testing.assert_allclose(section.gradient(p), np.array(fd).T, rtol=2e-7, atol=1e-7)

    def test_no_substitute_for_missing_or_ill_conditioned_radius(self):
        s = check.DiffusingColumn()
        self.assertIsNone(rr.crossing(s, s.origin, .99, check.FINE))
        self.assertIsNone(rr.crossing(s, s.origin, .001, check.FINE))
        self.assertRaises(ValueError, rr.crossing, s, s.origin, 0., check.FINE)

    def test_independent_transport_check_rejects_canceling_errors(self):
        row = check.column_checks()[1]
        row['loop_transport'] += .001
        row['loop_diffusion'] -= .001
        with self.assertRaisesRegex(ValueError, 'transport'):
            check.verify_budget(row)

    def test_unknown_and_threshold_are_unresolved(self):
        self.assertEqual(check.classify(.01, .0025), 'unresolved')
        self.assertEqual(check.classify(-.01, .00249), 'negative')
        self.assertEqual(check.classify(0., 0.), 'unresolved')
        self.assertRaises(ValueError, rr.within, np.nan, 1, 'finite')

    def test_input_guard(self):
        with patch.object(check, 'sha256') as mock:
            mock.return_value.hexdigest.return_value = 'changed'
            self.assertRaises(ValueError, check.verify_inputs)
