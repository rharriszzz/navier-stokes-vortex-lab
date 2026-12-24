"""Turn geometry, phase interpolation, and a check on the seam term."""
from fractions import Fraction as F
import math
import unittest

import numpy as np

from physics_first.ring_grid import TAU, TrigRim
from physics_first.ring_mixed import H
from physics_first.ring_phase_chord import (angular_length, charges, interpolate,
                                             phases_near_turns, projection_guard)
from physics_first.ring_phase_chord_check import circle_length
from physics_first.ring_offsets import Spectrum
from physics_first.ring_width_modes import mode_data


class PhaseChordTests(unittest.TestCase):
    def test_wrap_and_linear_reproduction(self):
        values = np.array([[2., 3., 4., 5.], [4., -2., 0., 8.]])
        for j in range(-8, 12):
            np.testing.assert_array_equal(interpolate(values, j/4), values[:, j % 4])
            expected = values[:, j % 4]*.375+values[:, (j+1) % 4]*.625
            np.testing.assert_array_equal(interpolate(values, (j+.625)/4), expected)

    def test_circular_tangency_and_translation(self):
        for count in [31, 128, 32768]:
            for sign in [-1, 1]:
                c = TrigRim(np.array([-.0625, .125]), sign, np.full(32, 1.25))
                bound = projection_guard(c, count)
                for d in (0, 1):
                    turn = ((c.center[d]+1.25)/H) % 1
                    for start in ((turn-.5/count) % 1, .998, 0., .147):
                        length = angular_length(c, d, start, count)
                        exact = circle_length(c.center[d], 1.25, start, count)
                        self.assertAlmostEqual(length, exact, delta=2e-11)
                        self.assertLess(length, bound['length'])

    def test_non_circular_and_inconclusive_guard(self):
        theta = np.arange(128)*(TAU/128)
        c = TrigRim(np.array([.041, -.17]), 1, 1.5+.011*np.sin(3*theta))
        for count in [23, 512]:
            bound = projection_guard(c, count)
            for trial in phases_near_turns(c, count):
                for d, t in enumerate(trial):
                    start = math.floor(t*count)/count
                    self.assertLess(angular_length(c, d, start, count), bound['length'])
        eccentric = TrigRim(np.array([0., 0.]), 1, 1.5+.20*np.cos(2*theta))
        with self.assertRaisesRegex(ValueError, 'derivative'):
            projection_guard(eccentric)
        with self.assertRaisesRegex(ValueError, 'bins'):
            projection_guard(c, 1)

    def test_jump_each_crossed_order_and_zero_mode(self):
        c = TrigRim(np.array([0., 0.]), 1, np.full(32, 1.5))
        g = projection_guard(c, 1024)
        modes = np.zeros((2, 4, 2), complex)
        modes[0, 2] = [1., -.5j]
        modes[1, 3] = [3., 1.]
        spec = Spectrum(np.array([0.]), modes, 1, 0, 0.)
        a = dict(trapezoid=.01, assignment=.003, between=.1, total=.113)
        b = charges(spec, g, [a]*3)
        jump = mode_data(6)['jump']
        expected = [2*jump[0, 4], (2*jump[1, 4]+5*jump[0, 5])/2, 5*jump[1, 5]]
        for r, target in zip(b, expected):
            self.assertAlmostEqual(r['jump'], target, delta=1e-14)
            self.assertGreaterEqual(F(r['seam']), F(r['jump'])*F(g['length'])/(4*g['count']))
            self.assertGreaterEqual(r['total'], .013+.003+r['seam'])
