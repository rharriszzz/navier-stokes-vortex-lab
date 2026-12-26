"""R386 unit tests and refusal cases independent of physical outcomes."""
from collections import defaultdict
from fractions import Fraction as F
from math import pi
import unittest

import numpy as np

from physics_first.ring_loop import (Loop, distance, divided_check, intervals, l1,
                                     projection, strict_sign, tangent)
from physics_first.ring_loop_check import match, summarize
from physics_first.ring_loop_controls import analytic, samples
from physics_first.ring_loop_forward import integrate
from physics_first.ring_grid import TrigRim
from physics_first.ring_outline_geometry import prepare
from physics_first.ring_reconstruct import reconstruction

ZERO = 0, 0
A, B = (-4, 7), (9, 3)


class SignedProducts(unittest.TestCase):
    def setUp(self):
        self.w = {A: (3, -2), B: (5, 4)}
        self.u = {B: (11, -7), A: (2, 3)}

    def test_traversal_is_not_a_magnitude(self):
        self.assertEqual(projection(self.w, self.u, 1), (40, 26))
        self.assertEqual(projection(self.w, self.u, -1), (-40, -26))

    def test_two_quarter_turns_negate(self):
        for sign in (-1, 1):
            self.assertEqual(tangent(tangent(self.w, sign), sign), {A: (-3, 2), B: (-5, -4)})

    def test_norm_and_signed_distance(self):
        self.assertEqual(l1(self.w), 14)
        for sign in (-1, 1):
            self.assertEqual(distance(tangent(self.u, sign), tangent(self.w, sign)),
                             distance(self.u, self.w))

    def test_bad_orientation_or_missing_node(self):
        for sign in (0, 2):
            with self.assertRaises(ValueError):
                tangent(self.w, sign)
        with self.assertRaises(ValueError):
            projection(self.w, {B: self.u[B]}, 1)

    def test_negative_step_keeps_even_change(self):
        for sign in (-1, 1):
            for k in (-1, 1):
                t = F(k, 500)
                q = {A: (5+t, 0), B: (0, 0)}
                added = {**self.w, A: (3+t*(5+t), -2)}
                d = divided_check(added, self.w, q, self.u, sign, (0, k))
                self.assertEqual(d['delta'], -sign*3*(5*t+t*t))
                self.assertEqual(d['weight_error'], 0)
                self.assertEqual(d['divided_error'], 0)

    def test_invisible_coefficient_defect_is_refused(self):
        zeros = dict.fromkeys(self.w, (0, 0))
        with self.assertRaisesRegex(ValueError, 'divided vector'):
            divided_check(self.w, self.w, self.w, zeros, 1, (-1, 0))

    def test_zero_requires_identity(self):
        with self.assertRaisesRegex(ValueError, 'identity'):
            divided_check(self.w, self.w, self.w, self.u, -1, ZERO)


class Decisions(unittest.TestCase):
    def test_both_signs_at_equality_and_beyond(self):
        for s, name in [(1, 'positive'), (-1, 'negative')]:
            self.assertEqual(strict_sign(4*s, 1)['sign'], 'unresolved')
            self.assertEqual(strict_sign(F(s)*(4+F(1, 10**20)), 1)['sign'], name)
            self.assertEqual(strict_sign(F(s)*(4-F(1, 10**20)), 1)['sign'], 'unresolved')

    def test_fixed_differs_from_unresolved(self):
        self.assertEqual(strict_sign(0, 0, True)['sign'], 'fixed')
        self.assertEqual(strict_sign(0, 0)['sign'], 'unresolved')
        self.assertEqual(strict_sign(0, 1)['sign'], 'unresolved')

    def test_impossible_cost(self):
        for args in [(0, -1), (0, 1, True), (1, 0, True)]:
            with self.assertRaises(ValueError):
                strict_sign(*args)

    def test_convention_and_target_differ_from_change(self):
        original = Loop(F(1801), .01, .02, 0., 0.)
        shifted = Loop(F(1800), .01, .02, .03, .5)
        tables = defaultdict(list)
        result = intervals({}, (1, 0), -1, shifted, original, tables)
        self.assertEqual(result['target']['sign'], 'unresolved')
        self.assertEqual(result['paired']['sign'], 'negative')
        self.assertEqual(result['separate']['sign'], 'unresolved')
        self.assertEqual(tables['loops'][0]['clockwise_change'], 1)

    def test_lost_circulation_is_refused(self):
        bad = Loop(F(-1), .01, .1, 0., 0.)
        with self.assertRaisesRegex(ValueError, 'lost circulation'):
            intervals({}, ZERO, 1, bad, bad, defaultdict(list))

    def test_neither_does_not_double_count_fixed_controls(self):
        items = [dict(model='paired', decision='pass', fixed=f, resolved=r)
                 for f, r in [(2, 0), (1, 0), (1, 1), (0, 2)]]
        first = next(summarize(items))
        self.assertEqual([first[k] for k in ('neither', 'moved_neither', 'either')], [2, 1, 2])

    def test_missing_field_or_change_is_refused(self):
        match({'value': F(1, 7), 'empty': None}, {'value': '1/7', 'empty': ''})
        for old in ({'value': '1/8'}, {'value': '1/7', 'more': ''}):
            with self.assertRaises(ValueError):
                match({'value': F(1, 7)}, old)


class Disk(unittest.TestCase):
    def test_stationary_loop_quadratic_loss(self):
        for width in (0., .5):
            for off in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                _, change = analytic(width, off, 'radial')
                self.assertAlmostEqual(change, -4*pi*1e-6, places=15)

    def test_mixed_odd_and_even_parts(self):
        for d, odd, even in [((1, 0), 4, 3), ((0, 1), 2, 6)]:
            left = analytic(.5, tuple(-x for x in d), 'mixed')[1]
            right = analytic(.5, d, 'mixed')[1]
            self.assertAlmostEqual((left+right)/2, even*pi*1e-6, places=15)
            self.assertAlmostEqual((right-left)/2, odd*pi*1e-3, places=15)

    def test_no_unlisted_offset_or_field(self):
        for off, field in [((1, 1), 'mixed'), ((0, 0), 'unlisted')]:
            with self.assertRaises(ValueError):
                analytic(0., off, field)

    def test_nonunit_radial_curl_and_uniform_drift(self):
        center = np.array([.083, .211])
        r = 1.14
        grid = reconstruction(1.).sample(center, 1.6, (.5, .25, .625),
                                         lambda p: samples(p-center, .5, 'radial'))
        for s in (-1, 1):
            circle = TrigRim(center, s, np.full(128, r))
            for off in (ZERO, (-1, 0), (0, 1)):
                integral = integrate(prepare(circle, grid, off, s), grid)
                target = s*pi*r*r*(10-2*r*r-4e-6*sum(k*k for k in off))
                self.assertAlmostEqual(integral['loop'], target, places=10)
