"""R392. Analytic derivatives on synthetic data with smooth and discontinuous slopes."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations, product
from math import pi
import unittest

import numpy as np

from physics_first.ring_average import square_rule
from physics_first.ring_flight import Observation
from physics_first.ring_grid import CartesianRim, TrigRim
from physics_first.ring_mixed import H
from physics_first.ring_outline_geometry import OFFSETS, ZERO, prepare
from physics_first.ring_parity import ZERO as IDENTITY
from physics_first.ring_reconstruct import reconstruction
from physics_first.ring_tangent import (controls, embedded, evaluate, forward, integrated, projected)
from physics_first.ring_tangent_compare import compare, net, predict, response


def grid(field, ratio=1.):
    return reconstruction(ratio).sample(np.zeros(2), 1.55, (H, 0., 0.), field)


def polynomial(p):
    x, z = p.T
    return np.column_stack((x**3*z*z-3*z+2*x*x, x+3*x*z**3-z*z))


def original(g, sign=1, cls=TrigRim):
    size = 128 if cls is TrigRim else 1024
    return prepare(cls(np.zeros(2), sign, np.full(size, .375)), g, ZERO, sign)


class Derivatives(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = grid(lambda p: square_rule(p, H, 4, polynomial))
        cls.rim = original(cls.g)

    def test_manufactured_circles(self):
        results = list(controls())
        self.assertEqual(len(results), 64)
        self.assertTrue(all(r['contacts'] == 4 and r['error'] < 1e-8 for r in results))

    def test_knot_behavior(self):
        l, u = embedded(1)
        r, v = embedded(0)
        np.testing.assert_array_equal(l, r)
        np.testing.assert_allclose(l, np.array([0., -1, 26, -1, 0])/24, atol=2e-16)
        self.assertGreater(np.linalg.norm(u-v), .5)
        for d in (u, v):
            self.assertAlmostEqual(sum(d), 0.)
            self.assertAlmostEqual(d @ np.arange(-2, 3), 1.)
        self.assertRaises(ValueError, embedded, 2)

    def test_bicubic_gradient_at_edges_and_interiors(self):
        points = np.array(list(product([-.5, 0., .123, .5], [-.121, 0., .39])))
        u, grad = evaluate(self.g, points)
        x, z = points.T
        expected = np.stack([np.column_stack((3*x*x*z*z+4*x, 1+3*z**3)),
                             np.column_stack((2*x**3*z-3, 9*x*z*z-2*z))], axis=1)
        np.testing.assert_allclose(u, polynomial(points), atol=2e-13, rtol=0)
        np.testing.assert_allclose(grad, H*expected, atol=2e-13, rtol=0)

    def test_kink_at_zero_inside_circle(self):
        # Only node-column x=1 contributes. In the disk x<0 has zero
        # field. At x>0 the polynomial is (t^3−5t/4)/6 with t=x/H.
        # Integrating its slope over the right semicircle gives this value.
        g = grid(lambda p: np.column_stack((p[:, 0] == 1., p[:, 0] == 1.)).astype(float))
        radius = .375
        exact = radius*(4*(radius/H)**2-2.5)/6
        expected = np.array([[exact, 0.], [0., 0.]])
        for s in (-1, 1):
            split = original(g, s)
            q, d, _ = forward(split, g)
            np.testing.assert_allclose(q, expected, atol=1e-12)
            np.testing.assert_allclose(d, expected, atol=1e-12)
            w = integrated(split, g)
            np.testing.assert_allclose(np.sum(w*g.u, axis=(1, 2)), expected, atol=1e-12)

    def test_affine_response(self):
        g = grid(lambda p: p @ np.array([[4., -5.], [3., 7.]])+[147., -200.])
        q, d, _ = forward(original(g), g)
        np.testing.assert_allclose([q, d], 0., atol=1e-11)

    def test_symmetry_under_orientation_and_subdivision(self):
        q = integrated(self.rim, self.g)
        alt = integrated(original(self.g, -1), self.g)
        for v in (alt, q.transpose(3, 1, 2, 0), integrated(self.rim, self.g, bisect=True),
                  integrated(self.rim, self.g, phase=(0., 0.))):
            np.testing.assert_allclose(q, v, atol=1e-12, rtol=0)

    def test_spline_divergence_projection(self):
        p = original(self.g, cls=CartesianRim)
        q = projected(p, self.g)
        np.testing.assert_allclose(integrated(p, self.g), q, atol=1e-12)
        np.testing.assert_allclose(integrated(self.rim, self.g), q, atol=1e-9)

    def test_point_inverse_excluded(self):
        other = grid(polynomial, 0.)
        self.assertRaises(ValueError, evaluate, other, np.zeros((1, 2)))
        self.assertRaises(ValueError, forward, self.rim, other)
        self.assertRaises(ValueError, integrated, self.rim, other)

    def test_unknown_or_short_stencil(self):
        self.assertRaises(ValueError, projected, self.rim, self.g)
        self.assertRaises(ValueError, evaluate, self.g, np.array([[10., 0.]]))
        self.assertRaises(ValueError, integrated, replace(self.rim, edges=np.array([])), self.g,
                          12, (.1, .2))

    def test_displaced_outline_excluded(self):
        moved = prepare(self.rim.rim.base, self.g, OFFSETS[1], 1)
        self.assertRaises(ValueError, integrated, moved, self.g)
        self.assertRaises(ValueError, forward, moved, self.g)


def obs(value, cost=F(1, 100)):
    return Observation(F(value), cost, cost, cost)


class Prediction(unittest.TestCase):
    def setUp(self):
        self.sides = dict(facing=(obs(8), obs(-4)), far=(obs(2), obs(-10)))
        self.values = response(self.sides)

    def test_sign_units_and_widths(self):
        s = self.sides['facing']
        self.assertEqual(net(s, 0, 2), obs(F(-8, 1000), F(1, 100000)))
        self.assertEqual(net(s, 4, 3), obs(F(-8, 1000), F(2, 100000)))
        self.assertEqual(net(s, 2, 3), net(s, 3, 2).reverse())

    def test_common_and_relative(self):
        self.assertEqual(self.values['mean'], (obs(6, F(2, 100)), obs(6, F(2, 100))))
        self.assertEqual(self.values['relative'], (obs(5), obs(-7)))
        self.assertEqual(predict(self.values, 0, 24), obs(F(6, 1000), F(2, 100000)))
        self.assertEqual(predict(self.values, 0, 23), obs(F(-14, 1000), F(2, 100000)))

    def test_all_combinations(self):
        def value(t):
            x, z = OFFSETS[t//5]
            b, c = OFFSETS[t%5]
            return F(8*x-4*z-2*b+10*c, 1000)
        for i, j in combinations(range(25), 2):
            p = predict(self.values, i, j)
            self.assertEqual(p.value, value(j)-value(i))
            self.assertEqual(p.reverse(), predict(self.values, j, i))

    def test_zero_and_missing_terms(self):
        for k in range(25):
            self.assertEqual(predict(self.values, k, k), IDENTITY)
        self.assertRaises(ValueError, predict, self.values, -1, 2)
        self.assertRaises(ValueError, net, self.values['far'], 0, 5)
        self.assertRaises(ValueError, response, dict(facing=[obs(3)], far=[obs(-2)]))

    def test_opposing_terms_still_cost(self):
        p = predict(self.values, 6, 18)
        self.assertEqual(p.value, 0)
        self.assertEqual(p.direct, F(4, 100000))
        self.assertEqual(compare(p, p)['sign'], 'unresolved')
        self.assertEqual(compare(IDENTITY, IDENTITY)['sign'], 'fixed')

    def test_strict_boundary(self):
        for k in (-1, 1):
            reference = obs(k, F(1, 4))
            self.assertEqual(compare(reference, obs(3*k, F(1, 4)))['direct_residual'], 'unresolved')
            r = compare(reference, obs(4*k, F(1, 4)))
            self.assertEqual(r['direct_residual'], 'positive' if k == 1 else 'negative')
            self.assertGreaterEqual(F(r['upper_abs']), 5)
