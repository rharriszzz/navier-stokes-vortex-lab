"""Threshold arithmetic, ambiguity near edges and independent derivative controls."""
import itertools
import math
import unittest

import numpy as np

from physics_first.ring_onset import Budget, comparison, derivatives
from physics_first.ring_onset_check import area_budgets, load_inputs
from physics_first.ring_radius import NU


class OnsetTests(unittest.TestCase):
    def test_positive_unique_zero_and_corner_bounds(self):
        for sign in (1, -1):
            rate = Budget(sign*2., -sign*3., .1, .2)
            zero = rate.zero()
            self.assertEqual(zero.value, 5400.)
            value, error = rate.at(5400.)
            self.assertEqual(value, 0.)
            self.assertAlmostEqual(error, .35)
            corners = [3600.*v/d for v, d in itertools.product((2.8, 3.2), (1.9, 2.1))]
            self.assertEqual((zero.lower, zero.upper), (min(corners), max(corners)))
            self.assertGreater(zero.error, zero.value-zero.lower)

    def test_reject_zero_wrong_sign_unresolved_and_nonfinite(self):
        for args in ((1, 2, 0, 0), (0, -1, 0, 0), (1, 0, 0, 0), (1, -1, .25, 0),
                     (1, -1, .01, .25), (1, -1, 0, -1), (math.nan, -1, 0, 0),
                     (1, -1, math.inf, 0), (1, -1, 0, 0, -1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                Budget(*args)
        for strength in (0, -1, math.inf):
            with self.assertRaises(ValueError):
                Budget(1, -1, 0, 0).at(strength)

    def test_strength_units(self):
        first = Budget(-10, 9, 1, .5)
        other = Budget(-11, 9, 1.1, .5, 3960.)
        self.assertEqual(first.at(3960.), (-2., 1.6))
        self.assertEqual(first.zero().value, other.zero().value)

    def test_uncertain_strength_includes_product_error(self):
        budget = Budget(2, -3, .1, .2)
        value, error = budget.at(3600., 180.)
        self.assertAlmostEqual(error, .3+2.1*.05)
        extreme = max(abs(k*f+v-value) for k, f, v in
                      itertools.product((.95, 1.05), (1.9, 2.1), (-3.2, -2.8)))
        self.assertAlmostEqual(error, extreme)
        with self.assertRaises(ValueError):
            budget.at(3600., -1.)

    @staticmethod
    def compare(peak, area, error=0.):
        return comparison(Budget(3600., -peak, 0., error), Budget(-3600., area, 0., error))

    def test_disagreement_in_either_direction(self):
        for p, a, sign in ((3800, 3500, 'negative'), (3500, 3800, 'positive')):
            row = self.compare(p, a, 1)
            self.assertEqual(row['intersection'], 'overlap')
            self.assertEqual(row['midpoint_sign'], sign)
            self.assertEqual((row['start'], row['end']), (3500, 3800))
            self.assertEqual(row['separation'], p-a)
            self.assertEqual(row['separation_error'], 2)
            self.assertEqual(row['clipped_error'], 2)

    def test_clipped_edges_and_empty_intersections(self):
        for p, a, start, end, error in ((3800, 3000, 3240, 3800, 1), (4200, 3500, 3500, 3960, 1),
                                       (4100, 3100, 3240, 3960, 0)):
            row = self.compare(p, a, 1)
            self.assertEqual((row['start'], row['end'], row['clipped_error']), (start, end, error))
        for p, a in ((2700, 2500), (4200, 4400)):
            row = self.compare(p, a, 1)
            self.assertEqual(row['intersection'], 'empty')
            self.assertLess(row['clipped_width'], 0)
            self.assertIsNone(row['midpoint'])

    def test_no_decision_at_equality_or_quarter_margin(self):
        for p, a in ((3500, 3500), (3508, 3500), (3960, 3500), (3300, 3244)):
            self.assertEqual(self.compare(p, a, 1)['intersection'], 'unresolved')
        self.assertEqual(self.compare(3300, 3245, 1)['intersection'], 'overlap')
        self.assertEqual(self.compare(3250, 3000, 2)['midpoint_sign'], 'unresolved')

    def test_manufactured_cartesian_derivatives(self):
        # The y curvature is larger than the in-plane sum. Dropping it fails.
        class Field:
            def velocity(self, p):
                out = np.zeros_like(p)
                out[:, 1] = 2*p[:, 1]+3*p[:, 1]**3
                return out

            def vorticity(self, p):
                out = np.zeros_like(p)
                out[:, 1] = 5 - p**2 @ [1, 7, 3] + p[:, 0]**4
                return out

        h = .125
        second, fourth = derivatives(Field(), np.zeros((1, 3)), h)
        np.testing.assert_allclose(second, [2+3*h*h, NU*(-22+2*h*h)/5], rtol=1e-13)
        np.testing.assert_allclose(fourth, [2, -22*NU/5], rtol=1e-13)

    def test_archived_strengths_and_both_area_charges(self):
        cases, _ = load_inputs()
        budgets, _ = area_budgets(cases)
        self.assertEqual(len(budgets), 27)
        for key, b in budgets.items():
            self.assertGreaterEqual(min(b.flow_error, b.viscous_error), 2e-5)
            self.assertEqual(b.reference, cases[key[0]][0].gamma*1e6)
