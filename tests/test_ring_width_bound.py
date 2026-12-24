"""Controls for independent true and assumed square widths, including a nonzero low mode."""
from fractions import Fraction as F
import unittest

import numpy as np

from physics_first.ring_mean_modes import gauss_modes
from physics_first.ring_width_bound import Moments, terms
from physics_first.ring_width_modes import (average, combine, direct, exact_row, mode_data,
                                            powers, values, weight_polynomials)


class EndpointModes(unittest.TestCase):
    def test_average_and_domains(self):
        self.assertEqual(average([F(0), F(0), F(1)], F(1)), [F(1, 12), 0, 1])
        self.assertEqual(average([F(0)]*4+[F(1)], F(1)), [F(1, 80), 0, F(1, 2), 0, 1])
        for value in (F(-1), F(9, 8), .5):
            with self.assertRaises(ValueError):
                average([F(1)], value)
        with self.assertRaises(ValueError):
            exact_row([F(0)]*36)
        with self.assertRaises(ValueError):
            mode_data(33)

    def test_nonzero_constant_mode(self):
        first, last = powers()
        self.assertEqual(first[:4], [[0], [0], [F(2, 75)], [0]])
        self.assertEqual(last[:4], [[0]]*4)
        for b in (0, 1):
            total = [sum(c) for c in zip(*(weight_polynomials(j)[b] for j in range(-1, 3)))]
            self.assertEqual(total, [1, 0, 0, 0])

    def test_endpoints_interpolate_exact_width(self):
        t = np.linspace(0., 1., 65)
        for ratio in (F(0), F(3, 8), F(1)):
            lam = ratio**2
            pair = values(t, ratio_squared=lam)
            np.testing.assert_allclose(pair, direct(t, ratio_squared=lam), atol=4e-14, rtol=0)
            corrected = (1-float(lam))*pair[0]+float(lam)*pair[1]
            np.testing.assert_allclose(corrected, gauss_modes(t, float(ratio)), atol=4e-14, rtol=0)

    def test_joint_middle_includes_both_orders(self):
        a, b = np.array([2., 7.]), np.array([-1., 3.])
        p = combine(np.outer(a, b))
        np.testing.assert_array_equal(p, [-2., -.5, 21.])
        for t in (0., .2, .5, .75, 1.):
            self.assertAlmostEqual(np.array([(1-t)**2, 2*t*(1-t), t*t]) @ p,
                                   ((1-t)*a[0]+t*a[1])*((1-t)*b[0]+t*b[1]))

    def test_pure_second_mode_enters_constant(self):
        a = np.zeros((5, 5))
        a[0, 2] = 3.
        pieces = terms(Moments(a, a, 0))
        self.assertEqual(float(abs(pieces['mixed']).max()), 0.)
        np.testing.assert_allclose(pieces['constant'].sum((1, 2)), np.pi/25*np.array([4., 2., 0.]),
                                   rtol=1e-14)
