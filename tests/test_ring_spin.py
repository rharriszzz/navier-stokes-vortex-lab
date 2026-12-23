"""Analytic and failure controls for R345, independent of measured pair results."""
import unittest

import numpy as np

from physics_first.ring_contour_check import resolved
from physics_first.ring_radius import GAMMA, NU, A
from physics_first.ring_spin import Reading, discrepancies, interior
from physics_first.ring_spin_check import controls, inputs


class SpinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.columns = controls()['columns']

    def test_bindings(self):
        budgets, fixed, exchange, peaks = inputs()
        self.assertEqual(len(budgets), 264)
        self.assertEqual(set(fixed), set(exchange))
        self.assertEqual(set(peaks), {'8', '9'})

    def test_gaussian_viscous_loop(self):
        for row in self.columns:
            f = row['fraction']
            # From the viscous gradient at the circular rim, 2πr ν w'(r).
            r = A*np.sqrt(-np.log1p(-f))
            expected = -4*np.pi*NU*(r/A)**2*row['level']*1e6
            self.assertAlmostEqual(row['loop_rate'], expected, delta=.005)
            self.assertAlmostEqual(row['flux_rate'], expected, delta=1e-7)
            self.assertLess(row['flux_rate'], 0)
            self.assertAlmostEqual(row['loop_flux'], 1e6*GAMMA*f, places=7)
            self.assertLess(row['drift_flux_rate'], 1e-6)
            self.assertLess(row['drift_area_rate'], 1e-8)

    def test_stretch_once(self):
        for still, stretched in zip(self.columns[:3], self.columns[3:], strict=True):
            self.assertAlmostEqual(still['flux_rate'], stretched['flux_rate'])
            self.assertAlmostEqual(stretched['area_rate'], -2*stretched['area'])
            self.assertAlmostEqual(stretched['mean']-still['mean'], 2)
            self.assertAlmostEqual(stretched['interior_mean'], stretched['mean'])
            self.assertGreater(abs(stretched['displacement']), 1)
            self.assertAlmostEqual(stretched['displacement'], -stretched['euler'], places=7)

    def test_changing_weights_nonuniform_strain(self):
        # Two parcels. The more intense one expands while the weaker one contracts.
        weights = np.array([1., 2.])*1e-6
        jac = np.array([np.diag([3., -3., 0.]), np.diag([-2., 2., 0.])])
        omega = np.array([[0., 7., 0.], [0., 2., 0.]])
        row = interior(weights, jac, omega, np.zeros_like(omega))
        self.assertAlmostEqual(row['stretch'], -13)
        self.assertAlmostEqual(row['weight'], 13)
        self.assertAlmostEqual(row['interior_mean'], 1/3)
        with self.assertRaises(ValueError):
            interior(weights, jac, -omega, np.zeros_like(omega))

    def test_cancelling_defects_are_rejected(self):
        row = self.columns[-1]
        fake = dict(row, weight=row['weight']+1, loop_viscous=row['loop_viscous']-1)
        with self.assertRaises(ValueError):
            discrepancies(fake, row['fraction'])

    def test_bounds_and_refusal(self):
        x, y = Reading(-2, .1), Reading(3, .2)
        for a in (-2.1, -1.9):
            for b in (2.8, 3.2):
                for estimate, value in ((x*y, a*b), (x/y, a/b), (x-y, a-b)):
                    self.assertLessEqual(abs(value-estimate.value), estimate.error+1e-14)
        with self.assertRaises(ValueError):
            x/Reading(.1, .1)
        with self.assertRaises(ValueError):
            Reading(3, -1)
        self.assertEqual(resolved(-4, 1), 'unresolved')
        self.assertEqual(resolved(-4, .999), 'negative')
