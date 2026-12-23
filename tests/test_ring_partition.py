import unittest

import numpy as np

from physics_first.ring_partition import (L, Partition, cell_range, certify, coefficients,
                                          difference, evaluate)
from physics_first.ring_partition_check import controls, example, inputs


class PartitionTests(unittest.TestCase):
    def test_input_bindings(self):
        self.assertEqual(len(inputs()[0]), 264)

    def test_gaussian_and_nearly_cancelling_caps(self):
        for row in controls()['analytic']:
            self.assertGreater(row['main']['gain'], 1.)
            self.assertLess(row['main']['loss'], -1.)
            if row['bias']:
                self.assertTrue(-.001 < row['main']['tendency'] < 0)
            else:
                self.assertAlmostEqual(row['main']['gain_flux'], 1800*row['fraction'], places=8)

    def test_polynomial_and_cell_enclosure(self):
        axis = L*np.cos(np.arange(9)*np.pi/8)
        x, y = np.meshgrid(axis, axis, indexing='ij')
        c = coefficients((x*x + 3*y*y + x*y)[None])
        self.assertLess(difference(c, c[:, :3, :3])[0], 1e-12)
        grid = np.linspace(-L, L, 26)
        lo, hi = cell_range(c[0], grid)
        self.assertLessEqual(lo[12, 12], 0.)
        self.assertGreater(hi[12, 12], .01)
        self.assertAlmostEqual(evaluate(c, np.array([.1]), np.array([.2]))[0, 0], .15)
        with self.assertRaisesRegex(ValueError, 'extrapolation'):
            evaluate(c, np.array([1.26]), np.zeros(1))

    def test_extra_zeros_and_missing_contact(self):
        c = example()
        axis = L*np.cos(np.arange(33)*np.pi/32)
        x, y = np.meshgrid(axis, axis, indexing='ij')
        for t in (y*(y**2-.01)*1000, x+y, -y, 1+y*0):
            c[1] = coefficients(t)
            with self.assertRaises(ValueError):
                certify(c, 70, 215, .002, 1e-6)

    def test_flat_contact_and_outside_level(self):
        c = example()
        c[0] *= .1
        with self.assertRaisesRegex(ValueError, 'central contact'):
            certify(c, 70, 215, .002, 1e-6)
        with self.assertRaisesRegex(ValueError, 'origin or level'):
            Partition(c, [0, 0], 1, 280)

    def test_independent_errors_do_not_cancel(self):
        from physics_first.ring_partition_check import charges, RESOLUTIONS
        rows = {k: dict(gain=2., loss=-2., green_gain=2.1, green_loss=-2.1)
                for k in RESOLUTIONS}
        for key in ('gain', 'loss'):
            with self.assertRaisesRegex(ValueError, 'Green'):
                charges(rows, key)

    def test_bands_are_both_charged(self):
        from physics_first.ring_partition_check import field_charges
        report = dict(maxima=[8., 3.], sensitivity=[.25, .5], boundary=.1, sign=.2)
        self.assertEqual(field_charges(report, 'gain_area', 10)['band'], .2)
        self.assertEqual(field_charges(report, 'area', 10)['band'], 0)
        self.assertAlmostEqual(field_charges(report, 'gain_flux', 10)['rim'], .825)
        self.assertAlmostEqual(field_charges(report, 'loss', 10)['integrand'], 5.05)
