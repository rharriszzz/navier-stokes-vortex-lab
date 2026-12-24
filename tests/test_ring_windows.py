"""Additive contributions of interpolation and averaging, with separate uncertainties."""
import unittest

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_windows import add_allowance, decompose, inputs, manufactured, node_error


class WindowMethods(unittest.TestCase):
    def test_moving_square_polynomials(self):
        checks = manufactured()
        self.assertEqual(len(checks), 32)
        for r in checks:
            self.assertLess(r['velocity'], 1e-10)
            self.assertLess(r['error'], 1e-9)
            self.assertLess(r['normal_y']*r['circulation'], 0.)
        self.assertEqual(len({r['net'] for r in checks}), 4)

    def test_frozen_controls(self):
        refs, means, points, nets = inputs()
        self.assertEqual((len(means), len(points), len(nets)), (12, 12, 24))
        for row in means.values():
            self.assertEqual(float(row['factor']), refs.factor.value)

    def test_joint_change(self):
        a, b, c, d = [Interval.around(v, 1e-6) for v in (3., 4., 7., 11.)]
        parts = decompose(d, b, c, a)
        self.assertEqual(parts['grid'].value, 1.)
        self.assertEqual(parts['averaging'].value, 4.)
        self.assertEqual(parts['interaction'].value, 3.)
        self.assertEqual(parts['rebuilt'].value, 11.)
        self.assertGreater(parts['interaction'].error, 4e-6)
        same = decompose(d, d, a, a)['interaction']
        self.assertEqual(same.value, 0.)
        self.assertGreater(same.error, 4e-6)

    def test_vector_and_aggregate_charges(self):
        # A velocity check uses the vector norm in the plane.
        v = np.full((3, 2), 8e-9)
        with self.assertRaisesRegex(ValueError, 'vector'):
            node_error(v, 0*v, 'vector')
        a = Interval(2., 1., 3.2)
        w = add_allowance(a, 1e-5)
        self.assertEqual(w.value, 2.)
        self.assertLess(w.low, a.low-1e-5)
        self.assertGreater(w.high, a.high+1e-5)
        with self.assertRaisesRegex(ValueError, 'node charge'):
            add_allowance(a, 2e-5)
