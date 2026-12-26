"""Synthetic controls for the R381 signed measurement and strict angle bounds."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import atan, cos, factorial, pi, sin
import unittest

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_direction import budget, decide
from physics_first.ring_direction_bounds import (DEG, PI, RAD, Bounds, Cost, Response, allowance,
                                                alternating, costs, decimal, degree_ticks,
                                                maximum, root)
from physics_first.ring_direction_forward import (RotatedRim, circles, coordinate_check, integrals,
                                                  orientation, quarter, rotate, signed_loop)
from physics_first.ring_gain import components
from physics_first.ring_grid import CartesianRim, TrigRim
from physics_first.ring_grid_check import ONE
from physics_first.ring_phase import AxisCuts
from physics_first.ring_reconstruct import reconstruction
from physics_first.ring_velocity_sites import common_values
from physics_first.ring_velocity_weights import contrast


class Enclosures(unittest.TestCase):
    def test_sine_and_cosine_difference(self):
        for x in [F(0), F(1, RAD), F(3305, RAD), F(1, 16), F(1, 3), F(1)]:
            for first in (1, 2):
                bound = alternating(x, first)
                terms = [(-1)**n*x**(2*n+first)/factorial(2*n+first) for n in range(18)]
                self.assertLessEqual(bound.low, sum(terms))
                self.assertGreaterEqual(bound.high, sum(terms[:-1]))

    def test_cosine_difference_survives_near_zero(self):
        t = F(1, RAD)
        self.assertEqual(1-cos(t), 0)
        self.assertGreater(alternating(t, 2).low, t*t/3)

    def test_domain_and_direction_checks(self):
        for bad in (F(-1, RAD), 1+F(1, RAD)):
            with self.assertRaises(ValueError):
                alternating(bad, 1)
        with self.assertRaises(ValueError):
            alternating(1, 3)
        with self.assertRaises(ValueError):
            maximum(1, -1, Bounds(0, 0), Bounds(0, 0))
        with self.assertRaises(ValueError):
            degree_ticks(-1)

    def test_pi_and_downward_conversion(self):
        pi_digits = F('3.14159265358979323846264338327950288419716939937510')
        self.assertLess(PI.low, pi_digits)
        self.assertGreater(PI.high, pi_digits+F(1, 10**50))
        for ticks in [0, 1, 3305, 35816, RAD]:
            angle = F(ticks, RAD)
            degrees = degree_ticks(angle)
            self.assertLessEqual(F(degrees, DEG)*PI.high, 180*angle)
            self.assertGreater(F(degrees+1, DEG)*PI.low, 180*angle)
            self.assertEqual(F(decimal(ticks, RAD)), angle)
        self.assertEqual(decimal(0, DEG), '0.000000000')

    def test_square_root_including_irrational_and_tiny(self):
        for value in (F(0), F(16), F(1, 7), F(1, 10**84), F(10**85, 7)):
            lo, hi = root(value)
            self.assertLessEqual(lo**2, value)
            self.assertGreaterEqual(hi**2, value)
            self.assertLessEqual(hi-lo, F(1, 10**36))

    def test_interior_peak_beats_both_endpoints(self):
        # The maximum at atan(3/4) is exactly 5−4, above the endpoint.
        peak = costs(Response(-4, -3, 0, 0), 1)['lower']
        self.assertEqual((peak.where, peak.loss), ('interior', (1, 1)))
        self.assertLess(3*sin(1)-4*(1-cos(1)), peak.loss.low)
        self.assertEqual(peak.decision(1), 'excluded equality')

    def test_ambiguous_derivative_includes_stationary_value(self):
        span, where = maximum(-4, 3, Bounds(F(59, 100), F(61, 100)),
                               Bounds(F(19, 100), F(21, 100)))
        self.assertEqual(where, 'endpoint or interior')
        self.assertLess(span.low, 1)
        self.assertGreaterEqual(span.high, 1)

    def test_zero_and_endpoint_maxima(self):
        q = costs(Response(7, 0, 0, 0), F(1, 2))
        self.assertEqual(q['upper'].where, 'zero')
        self.assertEqual(q['upper'].strict, (0, 0))
        self.assertEqual(q['lower'].loss, alternating(F(1, 2), 2).scale(7))

    def test_cover_both_angle_signs_and_coefficient_corners(self):
        for normal, crossed, radius in product((-23, 5), (-1, 3), (F(1), F(1, 5))):
            bounds = costs(Response(normal, crossed, F(1, 4), F(1, 8)), radius)
            for dx, dz in product((-.25, .25), (-.125, .125)):
                for angle in np.linspace(-float(radius), float(radius), 101):
                    shift = (normal+dx)*(cos(angle)-1)+(crossed+dz)*sin(angle)
                    for key, value in [('lower', -shift), ('upper', shift)]:
                        q = bounds[key]
                        self.assertLessEqual(value, float(q.loss.high+q.extra.high)+1e-13)


class StrictAngles(unittest.TestCase):
    def test_open_plateau_steps_back(self):
        # Failure begins exactly at the interior maximum and persists thereafter.
        n = allowance({'lower': F(1), 'upper': F(100)}, Response(-4, 3, 0, 0))
        self.assertLess(n/RAD, atan(.75))
        self.assertGreater((n+1)/RAD, atan(.75))

    def test_straddling_an_open_cutoff_preserves_uncertainty(self):
        cost = Cost(Bounds(1, 2), Bounds(F(1, 4), F(1, 2)), 'endpoint')
        self.assertEqual(cost.decision(5), 'sufficient')
        self.assertEqual(cost.decision(3), 'unresolved')
        self.assertEqual(cost.decision(1), 'outside sufficient bound')

    def test_smallest_nonzero_step_may_be_unresolved(self):
        r = Response(0, 1, 0, 0)
        self.assertIsNone(allowance({'lower': 0, 'upper': 1}, r))
        self.assertEqual(allowance({'lower': 1, 'upper': F(1, 2*RAD)}, r), 0)
        self.assertEqual(allowance({'lower': 1, 'upper': 1}, r), RAD)

    def test_unchanged_numerical_cost_at_zero(self):
        for c in costs(Response(2, -1, F(3), F(4)), F(0)).values():
            self.assertEqual((c.loss, c.extra), ((0, 0), (0, 0)))
        with self.assertRaises(ValueError):
            Response(1, 1, -1, 0)

    def test_either_margin_can_limit_the_angle(self):
        for sign in (1, -1):
            p = Interval.around(sign*.98, .001)
            row = dict(case='test', width_mm='0', **p.columns('pct'), **(ONE-abs(p)).columns('margin'))
            tables = defaultdict(list)
            b = decide(row, {}, Response(100, 5, F(1, 8), F(1, 2)), tables)
            self.assertGreater(b, 0)
            result, = tables['summary']
            self.assertEqual(result['limiting'], 'lower' if sign < 0 else 'upper')
            self.assertEqual(result['worst_sign'], sign)
            self.assertLess(result['next_remaining'], 0)

    def test_unresolved_initial_interval(self):
        p = Interval.around(.99, .01)
        row = dict(case='test', width_mm='0', **p.columns('pct'), **(ONE-abs(p)).columns('margin'))
        tables = defaultdict(list)
        self.assertEqual(decide(row, {}, Response(1, 1, 0, 0), tables), 0)
        self.assertEqual(tables['summary'][0]['outcome'], 'unresolved')
        self.assertIsNone(tables['summary'][0]['sufficient_rad'])


class SignedFlux(unittest.TestCase):
    def test_quarter_turn_and_inverse(self):
        values = np.array([[1., 0.], [0., 1.], [2., -3.]])
        np.testing.assert_array_equal(quarter(values), [[0, 1], [-1, 0], [3, 2]])
        np.testing.assert_array_equal(quarter(quarter(values)), -values)
        np.testing.assert_allclose(rotate(values, pi/2), quarter(values), atol=1e-15)
        np.testing.assert_allclose(rotate(rotate(values, -.38), .38), values, atol=1e-15)

    def test_common_address_cancels_only_matching_weights(self):
        w = contrast({0: (2., 7.), 1: (5., -6.)}, {0: (2., 5.), 1: (5., -6.)})
        u = common_values({'facing': {0: (3., -4.)}, 'far': {0: (3., -4.), 1: (1., 2.)}})
        self.assertEqual(components(w, {k: (-z, x) for k, (x, z) in u.items()}), (0, 6))
        with self.assertRaisesRegex(ValueError, 'shared'):
            common_values({'facing': {0: (1., 2.)}, 'far': {0: (2., 1.)}})

    def test_far_loop_reverses_endpoints(self):
        loop = Interval(12., 11., 14.)
        self.assertEqual(signed_loop(loop.columns('circulation'), -1), Interval(-12., -14., -11.))
        with self.assertRaises(ValueError):
            signed_loop(Interval(1., -1., 2.).columns('circulation'), 1)

    def test_crossed_components_retain_the_scale_product(self):
        parts = {'facing': (F(9), F(-1)), 'far': (F(-6), F(2))}
        charges = {'facing': F(1, 32), 'far': F(1, 64)}
        scale = Interval(-4., -4.125, -3.75)
        c, error, terms = budget(parts, charges, scale, F(-4), F(-48))
        self.assertEqual((c, terms['magnitude']), (-48, 18))
        self.assertGreaterEqual(F(error), F(18, 4)+F(33, 8)*F(3, 64))
        with self.assertRaises(ValueError):
            budget(parts, charges, scale, F(-4), F(48))

    def test_displaced_disk_and_both_senses(self):
        rows = circles()
        self.assertEqual(len(rows), 12)
        for r in rows:
            self.assertLess(max(r['net_error'], r['loop_error']), 1e-8)
            self.assertGreater(r['loop'], 0)

    def test_rectangular_grid_and_elliptical_path_rotate_together(self):
        center = np.array([-.3, 1.2])
        a, b = 1.8, 1.25
        axes = (.5*np.arange(-7, 8), .5*np.arange(-3, 10))
        x, z = np.meshgrid(*axes, indexing='ij')
        u = np.stack((3*x+7*z, 2*x-z), axis=-1)
        g = reconstruction(1.)(axes, u, .5)
        for sign, alt in product((-1, 1), (False, True)):
            n = 512 if alt else 128
            t = np.arange(n)*2*pi/n
            radii = 1/np.hypot(np.cos(t)/a, np.sin(t)/b)
            curve = (CartesianRim if alt else TrigRim)(center, sign, radii)
            with self.assertRaises(ValueError):
                orientation(curve, -sign, pi*a*b)
            cache = AxisCuts()
            q, loop = integrals(curve, g, cache, alt)
            self.assertAlmostEqual(q, 2*pi*a*b, delta=1e-7)
            self.assertAlmostEqual(loop, 5*sign*pi*a*b, delta=1e-7)
            self.assertEqual(RotatedRim(curve).sign, sign)
            control = coordinate_check(curve, g, cache, alt, q, loop)
            self.assertLess(max(control['net_error'], control['loop_error']), 1e-9)
