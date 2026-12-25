"""Synthetic checks for the R380 scale comparison."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import pi
import unittest

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_gain import (Gain, components, decide, extremes, ppm, product_budget,
                                      scaled_budget)
from physics_first.ring_gain_forward import net, relabel
from physics_first.ring_gain_inputs import addresses, velocity_change
from physics_first.ring_grid import CartesianRim, TrigRim
from physics_first.ring_grid_check import ONE
from physics_first.ring_mean_direct import Reading
from physics_first.ring_phase import AxisCuts
from physics_first.ring_reconstruct import reconstruction
from physics_first.ring_velocity_margins import TICKS
from physics_first.ring_velocity_weights import contrast


class SignedComponents(unittest.TestCase):
    def test_shared_node_and_opposite_order(self):
        w = contrast({1: (2., 5.), 2: (4., -6.)}, {1: (1., 3.), 2: (4., -5.)})
        self.assertEqual(components(w, {2: (-4., 12.), 1: (3., 5.)}), (3, -2))

    def test_small_signed_term_survives_cancellation(self):
        w = {1: (1., 2.), 2: (2.**-60, -3.), 3: (-1., 1.)}
        self.assertEqual(components(w, dict.fromkeys(w, (1., 1.))), (F(1, 2**60), 0))

    def test_missing_velocity_refused_even_for_zero_weight(self):
        with self.assertRaisesRegex(ValueError, 'addresses'):
            components({1: (0., 0.)}, {2: (0., 0.)})

    def test_duplicate_and_shifted_nodes(self):
        case = Reading('sample', 1., (0., 0.))
        row = dict(case='sample', i='2', j='-4', x_mm='1', z_mm='-2')
        self.assertEqual(addresses([row], case), {(2, -4): row})
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            addresses([row, row], case)
        with self.assertRaisesRegex(ValueError, 'phase'):
            addresses([dict(row, z_mm='-2.0000000000001')], case)

    def test_complete_cancellation_requires_shared_gain(self):
        self.assertEqual(extremes('shared', (7, -7))[0], 0)
        self.assertEqual(extremes('separate', (7, -7))[0], 14)

    def test_each_sign_and_axis_permutation(self):
        for x, z in product((-11, -3, 0, 3, 11), repeat=2):
            shared, same = extremes('shared', (x, z))
            separate, box = extremes('separate', (x, z))
            self.assertEqual(shared, abs(x+z))
            self.assertEqual(separate, abs(x)+abs(z))
            self.assertEqual(same, {k: v for k, v in box.items() if k[0] == k[1]})
            self.assertEqual(shared < separate, x*z < 0)
            for a, d in product(range(-4, 5), repeat=2):
                self.assertLessEqual(abs(a*x+d*z), 4*separate)


class ComponentIntegrals(unittest.TestCase):
    def setUp(self):
        self.cache = AxisCuts()
        self.center = np.array([-.25, .125])
        self.phase = (.5, .25)
        self.grid = reconstruction(1.).sample(self.center, 1.25, (.5, *self.phase), np.zeros_like)
        x, z = np.meshgrid(*self.grid.axes, indexing='ij')
        self.x, self.z = x-self.center[0], z-self.center[1]

    def test_signed_cubic_means_on_disk(self):
        # Radius one, tangent to grid lines. Square mean of X³ is X³+X/16.
        u = np.stack((2*(self.x**3+self.x/16)-3*self.z+18,
                      -3*(self.z**3+self.z/16)+self.x-9), axis=-1)
        for sign, alt in product((-1, 1), (False, True)):
            rim = (CartesianRim(self.center, sign, np.ones(512)) if alt else
                   TrigRim(self.center, sign, np.ones(128)))
            for x, z in [(0., 1.), (1., 0.), (1., 1.), (1.125, 1.125), (1.125, .875)]:
                flux = net(rim, self.grid, u*[x, z], self.cache, independent=alt)
                self.assertAlmostEqual(flux, pi*(6*x-9*z)/4, delta=1e-8)

    def test_relabeling_and_constant_velocity(self):
        rim = TrigRim(self.center, -1, np.ones(128))
        moved = relabel(self.grid, self.phase)
        for a, b in zip(self.grid.axes, moved.axes, strict=True):
            np.testing.assert_array_equal(a, b)
        affine = np.stack((self.x, -self.z), axis=-1)*[1.25, .75]
        for u in (affine, affine+[250., -125.]):
            self.assertAlmostEqual(net(rim, moved, u, self.cache, independent=True),
                                   pi/2, delta=1e-10)

    def test_wrong_inverse_refused(self):
        rim = TrigRim(self.center, 1, np.ones(128))
        grid = reconstruction(0.)(self.grid.axes, self.grid.u, .5)
        with self.assertRaisesRegex(ValueError, 'correction'):
            net(rim, grid, grid.u, self.cache)


class Sensitivity(unittest.TestCase):
    def test_source_change_uses_maximum_component(self):
        a = np.array([[3., -1.], [-1., 0.]])
        b = np.array([[3., 2.**-60], [-1., 1.]])
        self.assertGreaterEqual(F(velocity_change(a, b)), 1+F(1, 2**60))
        with self.assertRaisesRegex(ValueError, 'layout'):
            velocity_change(a, b.ravel())

    def test_mixed_uncertainty_is_necessary(self):
        budget = product_budget(2, F(1, 4), 3, F(1, 2), 0)
        # All weight change on the component with the largest velocity.
        exact = (2+F(1, 4))*(3+F(1, 2))-6
        self.assertLess(budget['weight_cost']+budget['velocity_cost'], exact)
        self.assertGreaterEqual(F(budget['product_cost']), exact)

    def test_full_charge_applies_to_each_component(self):
        self.assertGreaterEqual(product_budget(1, 0, 0, 0, 2)['velocity_cost'], 4)
        with self.assertRaisesRegex(ValueError, 'negative'):
            product_budget(1, -.5, 0, 1, 1)

    def test_components_can_move_oppositely_at_fixed_sum(self):
        scale = Interval(-2., -2.25, -1.875)
        p = Interval.around(-1., 1e-3)
        cx, cz = F(-70), F(41, 2)
        x, z = -2*cx, -2*cz
        error, costs = scaled_budget((x, z), scale, F(-2), F(1, 8), p)
        for s, a, b in product((F(-9, 4), F(-15, 8)), (-1, 1), (-1, 1)):
            actual = abs(s*(cx+F(a, 16))-x)+abs(s*(cz+F(b, 16))-z)
            self.assertLessEqual(actual, F(error))
        self.assertGreaterEqual(F(costs['scale_cost']), (abs(cx)+abs(cz))/4)

    def test_old_percentage_cost_is_retained(self):
        radius, _ = scaled_budget((F(50), F(50)), Interval(-1., -1., -1.),
                                  F(-1), 0., Interval(0., -.5, .2))
        self.assertGreaterEqual(radius, .5)

    def test_nonnegative_scale_refused(self):
        with self.assertRaisesRegex(ValueError, 'scale'):
            scaled_budget((1, 1), Interval(1., 1., 1.), F(1), 1., Interval(0., 0., 0.))


class OpenCutoffs(unittest.TestCase):
    @staticmethod
    def solve(p, g):
        row = {**p.columns('pct'), **(ONE-abs(p)).columns('margin')}
        tables = defaultdict(list)
        b = decide(row, {}, 'shared', g, tables)
        return b, tables['summary'][0], tables['conditions']

    def test_exact_decimal_equality_steps_back(self):
        plain = Interval(0., 0., 0.)
        # Exact cutoff at two ticks, including outward rounding of both margins.
        room = 4*F((ONE-plain).low)-3
        room = min(room, 5-4*F((ONE-plain).high))
        g = Gain(room*TICKS/2, 0.)
        b, summary, checks = self.solve(plain, g)
        self.assertEqual(summary['open_ppm'], F(2, 100))
        self.assertEqual(b, F(1, TICKS))
        self.assertEqual(summary['sufficient_ppm'], '0.01')
        self.assertTrue(all(r['passed'] for r in checks))

    def test_nonpositive_room_and_subtick_never_promise_a_positive_bound(self):
        for p, g in [(Interval(-.9, -.91, -.8), Gain(F(1), 0.)),
                     (Interval(0., 0., 0.), Gain(F(TICKS), 0.))]:
            b, summary, _ = self.solve(p, g)
            self.assertEqual((b, summary['sufficient_ppm'], summary['outcome']),
                             (0, None, 'unresolved'))

    def test_both_directions_of_numerical_cost_and_both_margins(self):
        for sign, wide in product((-1, 1), (True, False)):
            v = sign*.5
            p = Interval(v, v-(.1 if wide else .01), v+(.01 if wide else .1))
            g = Gain(F(1), .25)
            b, row, tests = self.solve(p, g)
            self.assertEqual(row['limiting'], 'lower' if sign < 0 else 'upper')
            self.assertAlmostEqual(float(b), .05, delta=1.1e-8)
            self.assertTrue(all(t['remaining_minus'] > 0 and t['remaining_plus'] > 0
                                for t in tests))

    def test_decimal_display_keeps_trailing_zero(self):
        self.assertEqual(ppm(123450), '1234.50')
        with self.assertRaisesRegex(ValueError, 'reporting'):
            ppm(-1)
