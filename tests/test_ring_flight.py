"""Units, algebra and symmetry in the leading circulation estimate."""
from fractions import Fraction as F
from itertools import combinations

import numpy as np
import unittest

from physics_first.ring_flight import (CIRCULATION, RADIUS, SPEED, Observation, Prediction,
                                       assess, prediction, sqrt3)
from physics_first.ring_flight_check import choose, relative
from physics_first.ring_flight_controls import check_geometry, controls, integrate
from physics_first.ring_retrace import ASSIGNMENTS


class Geometry(unittest.TestCase):
    def test_si_conversion(self):
        self.assertEqual(1000*F('0.015'), RADIUS)
        self.assertEqual(10**6*F('0.0036')/2, CIRCULATION)
        self.assertEqual(SPEED, 60)

    def test_actual_frames(self):
        facing, far = check_geometry()
        self.assertEqual((facing['tangent_y'], far['tangent_y']), (1., -1.))
        for k in ('x', 'z'):
            self.assertAlmostEqual(facing['radial_'+k], -far['radial_'+k], places=14)
            self.assertAlmostEqual(facing['flight_'+k], far['flight_'+k], places=14)

    def test_signed_angular_integrations(self):
        result = list(controls())
        self.assertEqual(len(result), 192)
        for r in result:
            self.assertAlmostEqual(r['axial'], -r['circulation']/30, places=11)
            self.assertAlmostEqual(r['radial'], 0., places=11)

    def test_scaling(self):
        for radius in (5., 15., 150.):
            for circulation in (120., -580., 0.):
                d, r, a = integrate(.31, -1, circulation, radius, 1., 90., 23)
                self.assertAlmostEqual(d @ a, -circulation/(2*radius), places=11)
                self.assertAlmostEqual(d @ r, 0., places=11)

    def test_invalid_geometry(self):
        for s, radius, core, n in [(0, 15., 1., 16), (1, 2., 3., 16), (-1, 15., 2., 1)]:
            self.assertRaises(ValueError, integrate, 0., s, 1800., radius, core, 0., n)

    def test_exact_radical(self):
        for digits in (1, 7, 24, 53):
            lo, hi = sqrt3(digits)
            self.assertLess(lo**2, 3)
            self.assertGreater(hi**2, 3)
            self.assertEqual(hi-lo, F(1, 10**digits))
        self.assertRaises(ValueError, sqrt3, 0)

    def test_signed_translation(self):
        self.assertEqual(prediction(1, 0, True), Prediction(F(-3, 100), F(0)))
        self.assertEqual(prediction(0, -1, True), Prediction(F(0), F(3, 100)))
        self.assertEqual(prediction(-1, 1).sign, 'positive')
        self.assertEqual(prediction(1, -1).sign, 'negative')
        self.assertEqual(prediction(0, 0).sign, 'zero')
        self.assertRaises(ValueError, prediction, .5, 0)

    def test_diagonal_and_vertical(self):
        self.assertAlmostEqual(float(prediction(2, 2).value), .06*(np.sqrt(3)+1), places=14)
        self.assertAlmostEqual(float(prediction(2, -2).value), .06*(1-np.sqrt(3)), places=14)
        self.assertEqual(relative(19, 23), (0, 4))
        self.assertEqual(relative(18, 24), (0, 0))

    def test_all_positions(self):
        for i, j in combinations(range(len(ASSIGNMENTS)), 2):
            p = prediction(*relative(i, j))
            self.assertEqual(-p, prediction(*relative(j, i)))
            self.assertEqual(p, prediction(*relative(0, j))-prediction(*relative(0, i)))
            self.assertEqual(p.sign == 'zero', relative(i, j) == (0, 0))


class Measurements(unittest.TestCase):
    def test_preserve_costs_in_differences(self):
        q = Observation(F(5), F(1), F(3), F(7))
        self.assertEqual(q.minus(q), Observation(F(0), F(2), F(6), F(14)))
        self.assertEqual(choose({(2, 4): q}, 4, 2), q.reverse())
        self.assertEqual(choose({}, 1, 1).costs, (0, 0, 0))

    def test_strict_each_side(self):
        p = prediction(1, 0)
        for s, result in ((1, 'positive'), (-1, 'negative')):
            q = Observation(p.value+s*F(1, 100), F(1, 500), F(1, 400), F(1, 200))
            r = assess(p, q)
            self.assertEqual(r['direct_residual'], result)
            self.assertEqual(r['paired_residual'], 'unresolved')
            self.assertEqual(r['separate_residual'], 'unresolved')

    def test_absent_costs(self):
        self.assertRaises(ValueError, Observation, F(1), F(0), F(1), F(1))
        self.assertRaises(ValueError, Observation, F(0), F(-1), F(1), F(1))
        self.assertRaises(ValueError, assess, prediction(1, 0), choose({}, 2, 2))

    def test_nonzero_change_with_same_relative_position(self):
        r = assess(prediction(0, 0), Observation(F(1), F(1, 10), F(1, 8), F(1, 4)))
        self.assertEqual((r['ratio'], r['low_ratio'], r['high_ratio']), (None, None, None))
        self.assertEqual(r['direct_residual'], 'positive')
        self.assertEqual(r['separate_residual'], 'unresolved')

    def test_arithmetic_reversal(self):
        p = prediction(1, -2)
        obs = Observation(F('-.07'), F('.001'), F('.002'), F('.01'))
        a, b = assess(p, obs), assess(-p, obs.reverse())
        for k in ('low_abs', 'high_abs', 'ratio', 'low_ratio', 'high_ratio', 'root_cost'):
            self.assertEqual(a[k], b[k])

    def test_negative_ratio_allowed(self):
        p = prediction(0, -1)
        obs = Observation(F('.1'), F('.01'), F('.02'), F('.1'))
        r = assess(p, obs)
        self.assertLess(r['high_ratio'], 0.)
        self.assertGreater(r['high_ratio'], r['low_ratio'])
        self.assertEqual(r['direct_sign'], 'positive')
        self.assertEqual(r['model_sign'], 'negative')
