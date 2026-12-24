"""Two-axis sign, periods, grid assignment and an explicit complement."""
from fractions import Fraction as F
import unittest

import numpy as np

from physics_first import ring_joint_shifts as js
from physics_first.ring_average import SquareSource
from physics_first.ring_grid import TAU, TrigRim
from physics_first.ring_mixed_check import cuts
from physics_first.ring_phase import AxisCuts
from physics_first.ring_width_bound import Moments
from physics_first.ring_width_modes import direct, mode_data


class SignedInteractionTests(unittest.TestCase):
    def test_assignment_wrap_and_integral(self):
        points = np.array([[.9375, .375, 3., -.125], [-.0625, 0., .25, 2.]])
        mass = np.array([-2., 1., 3., 4.])
        bins = js.weights(points, 8)
        wanted = np.zeros((8, 8))
        wanted[3, 0], wanted[0, 2], wanted[7, 0] = 1, 3, 4
        wanted[np.ix_([0, 7], [0, 7])] -= .5
        np.testing.assert_array_equal(js.assign(mass, bins, 8), wanted)
        np.testing.assert_array_equal(js.assign(mass, js.weights(points+7, 8), 8), wanted)
        self.assertEqual(js.interpolate(wanted, (.9375, -.0625)), .5)

    def test_correlation_orientation_and_middle_control(self):
        # Single angle-independent mass with different x and z modes and signed coefficients.
        n = 32
        m = np.zeros((5, 5, 1), complex)
        m[0, 1, 0] = -.3
        m[2, 0, 0] = 1.2
        data = js.Joint(np.array([[-2.+7/n], [1.-1/n]]), m, Moments(None, None, 0), 0.)
        for ratio in (F(1), F(1, 4)):
            observed = js.grid(data, angles=16, phases=n, ratio_squared=ratio)
            centered = mode_data(9, ratio)['center']
            x, z = [direct(((i-np.arange(n))/n) % 1., 9, ratio)-centered[:, None, :]
                    for i in [7, -1]]
            def component(i, j):
                return (-.3*np.outer(x[i, :, 4], z[j, :, 5])
                        +1.2*np.outer(x[i, :, 6], z[j, :, 4]))
            exact = TAU*np.stack([component(0, 0), (component(0, 1)+component(1, 0))/2,
                                  component(1, 1)])
            np.testing.assert_allclose(observed, exact, rtol=0., atol=2e-14)

    def test_resolution_and_shape_guards(self):
        with self.assertRaisesRegex(ValueError, 'coordinates'):
            js.weights(np.zeros((3, 100)), 16)
        with self.assertRaisesRegex(ValueError, 'surface'):
            js.interpolate(np.zeros((8, 16)), (.25, .5))
        with self.assertRaisesRegex(ValueError, 'knots'):
            js.kernels(2)
        with self.assertRaisesRegex(ValueError, 'quadrature'):
            js.grid(js.Joint(None, None, Moments(None, None, 50), 0.), angles=100)

    def test_partial_block_and_signed_remainder(self):
        center = np.array([.141, -.071])
        curve = TrigRim(center, -1, 1.+.012*np.cos(3*TAU*np.arange(32)/32))
        source = SquareSource.sample(center, 12, lambda p: p**9*p[:, ::-1]**4)
        data = js.expansion(source, curve)
        values = js.grid(data, 16384, 128)
        costs = js.charges(curve, data, 16384, 128)
        tail = js.complement(source, curve, data)
        for phase in [(.125, .875), (.001, .331), (.539, .998)]:
            knots = cuts(curve, phase, AxisCuts())
            block, all_terms = js.split(source, curve, knots, phase)
            predicted = js.interpolate(values, phase)
            for q in range(3):
                self.assertLess(abs(block[q]-all_terms[q]), tail[q]['outside'])
                self.assertLess(abs(predicted[q]-block[q]), costs[q]['total'])
                self.assertGreater(tail[q]['outside'], 0.)
