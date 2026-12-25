"""Synthetic controls for the R379 linear measurement and strict decisions."""
from fractions import Fraction as F
from itertools import product
from math import inf, nextafter, pi
import unittest

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_grid import CartesianRim, TrigRim, directions
from physics_first.ring_reconstruct import reconstruction
from physics_first.ring_velocity_controls import trace
from physics_first.ring_velocity_margins import (Gain, Margin, TICKS, allowance, distance, gain,
                                                 margins, outward)
from physics_first.ring_velocity_sites import common_values, response
from physics_first.ring_velocity_weights import contrast, gather, integrated, node_keys, projected


class SharedNodes(unittest.TestCase):
    def test_cancel_before_taking_magnitudes(self):
        a, b, c = (1, 0), (2, 0), (3, 0)
        front = {a: (1., -3.), b: (2., 5.)}
        back = {b: (2., 4.), c: (0., -1.)}
        w = contrast(front, back)
        self.assertEqual(w, {a: (1, -3), b: (0, 1), c: (0, 1)})
        extrema = [response(w, {a: p[:2], b: p[2:4], c: p[4:]})
                   for p in product((-1, 1), repeat=6)]
        self.assertEqual((min(extrema), max(extrema)), (-6, 6))
        self.assertEqual(contrast(front, front), {a: (0, 0), b: (0, 0)})

    def test_shared_sensor_cannot_have_two_readings(self):
        p = (1, -5)
        parts = dict(facing={p: (1., 2.)}, far={p: (1., 2.)})
        self.assertEqual(common_values(parts), parts['facing'])
        parts['far'][p] = (1., nextafter(2., inf))
        with self.assertRaisesRegex(ValueError, 'shared node'):
            common_values(parts)

    def test_addresses_must_be_unique_and_complete(self):
        with self.assertRaisesRegex(ValueError, 'node count'):
            gather([(0, 0)]*2, np.ones((2, 2)))
        with self.assertRaisesRegex(ValueError, 'addresses'):
            response({(1, 2): (1, 2)}, {(2, 1): (1, 2)})

    def test_subtraction_does_not_drop_a_small_term(self):
        k = (0, 0)
        w = contrast({k: (1., 1.)}, {k: (2.**-57, -2.**-57)})
        self.assertEqual(w[k], (1-F(1, 2**57), 1+F(1, 2**57)))


class FluxProjection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.center = np.array([-.25, .125])
        cls.phase = (.5, .25)
        cls.grid = reconstruction(1.).sample(cls.center, 1.5, (.5, *cls.phase), np.zeros_like)
        # Both axes are tangent to grid lines at their extrema.
        radius = np.ones(128)
        cls.rim = TrigRim(cls.center, -1, radius)
        cls.cartesian = CartesianRim(cls.center, -1, np.ones(512))
        cls.weights = integrated(cls.rim, cls.grid, cls.rim.edges(cls.grid.axes))

    def test_integer_labels_and_wrong_offset(self):
        original = node_keys(self.grid, self.phase)
        shifted = node_keys(self.grid, (3.5, -1.75))
        self.assertEqual(shifted, [(i-3, j+2) for i, j in original])
        with self.assertRaisesRegex(ValueError, 'shared grid'):
            node_keys(self.grid, (.5, .375))

    def test_unit_vectors_and_affine_flux(self):
        p = np.stack(np.meshgrid(*self.grid.axes, indexing='ij'), axis=-1)
        self.assertLess(np.max(abs(self.weights.sum(axis=(0, 1)))), 1e-13)
        matrix = np.einsum('ijc,ijd->cd', self.weights, p)
        np.testing.assert_allclose(matrix, pi*np.eye(2), atol=1e-13, rtol=0.)

    def test_spline_moment_projection_at_tangency(self):
        other = self.cartesian
        w = projected(other, self.grid, other.edges(self.grid.axes))
        self.assertLess(distance(w, self.weights), 2e-5)

    def test_basis_impulses_on_both_components(self):
        # Forward evaluation of single-node fields, with all other entries zero.
        for i, j, c in [(2, 4, 0), (3, 6, 1), (6, 2, 0), (5, 4, 1)]:
            impulse = np.zeros_like(self.grid.u)
            impulse[i, j, c] = 1.
            flux = trace(self.rim, self.grid, impulse, False)
            self.assertAlmostEqual(flux, self.weights[i, j, c], delta=1e-13)
            self.assertAlmostEqual(trace(self.cartesian, self.grid, impulse, True),
                                   flux, delta=2e-8)

    def test_orientation_preserves_outward_flux(self):
        rim = TrigRim(self.center, 1, np.ones(128))
        other = integrated(rim, self.grid, rim.edges(self.grid.axes))
        self.assertLess(distance(other, self.weights), 1e-12)

    def test_cubic_means_on_displaced_ellipse(self):
        a, b = 1.22, .79
        x, z = np.meshgrid(*self.grid.axes, indexing='ij')
        x, z = x-self.center[0], z-self.center[1]
        # Means of x^3, z^3 over a square of width h add h² x/4, h² z/4.
        readings = np.stack((x**3+x/16, 2*(z**3+z/16)), axis=-1)
        expected = pi*a*b*(3*a*a+6*b*b)/4
        for sign in (1, -1):
            rays = directions(np.arange(256)*pi/128, sign)
            radius = 1/np.linalg.norm(rays/[a, b], axis=1)
            rim = TrigRim(self.center, sign, radius)
            w = integrated(rim, self.grid, rim.edges(self.grid.axes))
            self.assertAlmostEqual((w*readings).sum(), expected, delta=1e-11)


class StrictMargins(unittest.TestCase):
    def test_distance_charges_sign_reversal_even_at_constant_norm(self):
        a = np.array([1., -1., 2.**-57])
        self.assertGreaterEqual(F(distance(a, -a)), 4+F(1, 2**56))
        self.assertGreaterEqual(F(outward(1., 2.**-57)), 1+F(1, 2**57))
        with self.assertRaisesRegex(ValueError, 'negative cost'):
            outward(-.1)

    def test_scale_and_weight_deviations_include_cross_term(self):
        scale = Interval(-2., -2.125, -1.75)
        g, record = gain(F(5), .25, scale)
        self.assertEqual(g.value, 10)
        self.assertGreaterEqual(F(g.error), F(5, 4)+F(17, 32))
        self.assertGreaterEqual(F(record['strict_cost']), g.value+4*F(g.error))
        # A change can rotate the vector without changing its norm.
        for ds, i, sign in product((-.125, .25), (0, 1), (-1, 1)):
            original = np.array([3., -2.])
            moved = original.copy()
            moved[i] += .25*sign
            self.assertLessEqual(abs((scale.value+ds)*moved-scale.value*original).sum(), g.error)

    def test_upper_margin_can_limit(self):
        p = Interval(.96, .959, .963)
        sides = margins(p)
        self.assertLess(min(sides['upper'].tests), min(sides['lower'].tests))
        self.assertLess(sides['upper'].tests[0], sides['upper'].tests[1])

    def test_either_deviation_can_block(self):
        for m in [Margin(F(4), F(3), F(4)), Margin(F(4), F(4), F(5))]:
            self.assertEqual(allowance({'side': m}, Gain(F(1), 0.)), (0, None))

    def test_exact_decimal_threshold_excludes_equality(self):
        m = Margin(F(1, 4), F(1, 4), F(1, 4))
        g = Gain(F(2), .125)
        limit, ticks = allowance({'side': m}, g)
        self.assertEqual(limit, F(1, 10))
        self.assertEqual(ticks, TICKS//10-1)
        self.assertEqual(m.reduced(g, limit).tests, (0, 0))
        self.assertGreater(min(m.reduced(g, F(ticks, TICKS)).tests), 0)

    def test_deterministic_loss_enters_once_and_sensitivity_four_times(self):
        g = Gain(F(45), .125)
        m = Margin(F(10), F(9), F(12))
        limit, ticks = allowance({'side': m}, g)
        self.assertEqual(limit, F(2)/(45+F(1, 2)))
        for b in (F(0), F(ticks, TICKS), limit):
            final = m.reduced(g, b)
            self.assertEqual(final.tests, (6-F(91, 2)*b, 2-F(91, 2)*b))
            self.assertEqual(final.center, 10-45*b)

    def test_every_sign_assignment_in_a_small_box(self):
        # Three unrelated component errors and two alternate coefficient vectors.
        # Rebuild both strict inequalities for each actual signed margin.
        nominal = (F(3), -F(5), F(1))
        deviations = ((F(1, 8), F(0), -F(1, 4)), (-F(1, 4), F(1, 8), F(0)))
        scale = Interval(-2., -2.0625, -1.9375)
        g, _ = gain(F(9), .375, scale)
        p = Interval(-.875, -.890625, -.8671875)
        _, ticks = allowance(margins(p), g)
        b = F(ticks, TICKS)
        for pattern, delta, s in product(product((-b, b), repeat=3), deviations,
                                         (F(scale.low), F(scale.high))):
            base = F(p.value)-2*sum(x*y for x, y in zip(nominal, pattern, strict=True))
            change = s*sum((x+d)*y for x, d, y in zip(nominal, delta, pattern, strict=True))
            for endpoint in (F(p.low), F(p.high)):
                uncertainty = abs(endpoint+change-base)
                self.assertGreater(1-abs(base), 4*uncertainty)
