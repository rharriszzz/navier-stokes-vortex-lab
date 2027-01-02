"""R440. Independent controls for nested means, split geometry and reader arithmetic."""
from fractions import Fraction as F
from itertools import product
from math import pi, sqrt
import unittest

import numpy as np
from scipy.special import j1

from physics_first.ring_fine_geometry import (
    bulk, centers, distances, integrate, quarters, switches,
)
from physics_first.ring_fine_interval import count_switches, gain, rank, walk
from physics_first.ring_fine_rules import (
    A, BUDGET, LEVELS, SATURATED, SLOPES, Sample, Scale, decision, envelope,
)
from physics_first.ring_fine_view_query import admission
from physics_first.ring_fine_wave import signed_coefficient
from physics_first.ring_grid import CartesianRim, TrigRim
from physics_first.ring_square_flux import PHASE
from physics_first.ring_square_interval import Box, Fourier, ZERO


class SquareTests(unittest.TestCase):
    def test_variance_difference(self):
        c = np.array([-.25, 1.5])
        for x, y in product(np.linspace(-.25, .25, 17), repeat=2):
            p = c+[x, y]
            child = c+np.where(p >= c, .125, -.125)
            u, v = distances(p, c, child)
            self.assertAlmostEqual(u*u-v*v, (abs(x)+abs(y))/4)
            self.assertGreaterEqual(u, v)
            self.assertLessEqual(u-v, 1/sqrt(24)+1e-15)
        self.assertGreater(SATURATED**2, F(1, 24))

    def test_limits_attained_at_center_and_corner(self):
        for x, target in [(0, 0), (.25, 1/sqrt(24))]:
            u, v = distances(np.full(2, x), np.zeros(2), np.full(2, .125))
            self.assertAlmostEqual(u-v, target)

    def test_vector_sum_constraint(self):
        q = np.array([[2, -1], [-1, 2], [1, 0], [-2, -1]])
        np.testing.assert_array_equal(np.sum(q, axis=0), [0, 0])
        for v in q:
            self.assertLessEqual(v @ v, 5)
        # Keeping all magnitudes the same does not preserve the parent reading.
        q[0] *= -1
        self.assertGreater(np.linalg.norm(q.mean(axis=0)), 0)

    def test_fine_only_plus_eta_can_be_weaker(self):
        u, v = distances(np.zeros(2), np.zeros(2), np.full(2, .125))
        self.assertLess(u, v+.04)
        x, y = distances(np.full(2, .20), np.zeros(2), np.full(2, .125))
        self.assertLess(y+.04, x)
        self.assertLess(min(u, v+.04)+min(x, y+.04), min(u+x, v+y+.08))

    def test_quarter_order(self):
        for row in quarters([np.arange(-5, 6)*.5, np.arange(4)*.5]):
            np.testing.assert_array_equal(np.diff(row), .25)
            np.testing.assert_array_equal(row[1::2]-row[::2], .25)


class GeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.axes = tuple((np.arange(-6, 7)+float(t))/2 for t in PHASE)
        cls.radius = 1.641
        cls.center = np.array([.041, -.035])
        cls.rim = TrigRim(cls.center, 1, np.full(128, cls.radius))
        cls.proof = Fourier(cls.rim, cls.center)
        cls.cuts = switches(cls.rim, cls.axes, LEVELS)

    def test_closed_walk(self):
        arcs, ranges = walk(self.proof, self.axes, LEVELS, self.cuts)
        self.assertEqual(len(arcs), 1+len(self.cuts[0])+len(self.cuts[1]))
        self.assertEqual(arcs[0][2:5], arcs[-1][2:5])
        for (a, b), x in zip(ranges, self.center):
            self.assertLess(a, x-self.radius)
            self.assertGreater(b, x+self.radius)

    def test_directions_on_circle(self):
        for sign in (1, -1):
            curve = TrigRim(self.center, sign, np.full(128, self.radius))
            cuts = switches(curve, self.axes, LEVELS)
            row = integrate(curve, self.axes, self.center, LEVELS, 12, cuts)
            self.assertAlmostEqual(row['area'], pi*self.radius**2, places=12)
            self.assertAlmostEqual(row['length'], 2*pi*self.radius, places=12)
            for k, kind in [(4*pi, 'wide'), (8*pi, 'narrow')]:
                exact = 4*pi*self.radius*j1(k*self.radius)/k
                self.assertAlmostEqual(row[kind], exact, places=11)
                self.assertAlmostEqual(row[kind+'_tangent'], 0., places=11)

    def test_independent_spline_area(self):
        peak = self.center+[.005, -.011]
        for sign in (1, -1):
            curve = CartesianRim(self.center, sign, np.full(512, self.radius))
            cuts = switches(curve, self.axes, LEVELS)
            row = integrate(curve, self.axes, peak, LEVELS, 12, cuts)
            area = bulk(curve, peak)
            for k, kind in [(4*pi, 'wide'), (8*pi, 'narrow')]:
                expected = 2*pi*self.radius*j1(k*self.radius)/k*np.cos(k*(peak-self.center)).sum()
                self.assertAlmostEqual(area[kind], expected, places=8)
                self.assertAlmostEqual(row[kind], area[kind], places=9)

    def test_gain_and_derivative(self):
        for t in (.08, .81, 1.71, 4.655):
            p, v = self.rim.path([t])
            c, d = centers(self.axes, p)
            x, y = distances(p, c, d)
            dx = np.sum((p-c)*v)/x
            dy = np.sum((p-d)*v)/y
            g, dg = gain(self.proof, Box.point(t), *(tuple(Box.point(float(k)) for k in q[0])
                                                     for q in (c, d)))
            self.assertAlmostEqual(float(g.ends()[0]), x[0]-y[0], places=13)
            self.assertAlmostEqual(float(dg.ends()[0]), dx[0]-dy[0], places=12)

    def test_missing_and_extra_switches(self):
        edges, roots, idx = self.cuts
        for a, b in [(roots[1:], idx[1:]), (np.r_[roots, roots[-1]], np.r_[idx, idx[-1]]),
                     (roots+.00001, idx), (roots, np.roll(idx, 1)), (roots, idx[:-1])]:
            with self.assertRaises(ValueError):
                walk(self.proof, self.axes, LEVELS, (edges, a, b))

    def test_missing_edge_or_grid(self):
        e, r, i = self.cuts
        for axes, cuts in [(self.axes, (e[1:], r, i)), ((self.axes[0][4:], self.axes[1]), self.cuts),
                           ((np.delete(self.axes[0], 5), self.axes[1]), self.cuts)]:
            with self.assertRaises(ValueError):
                walk(self.proof, axes, LEVELS, cuts)

    def test_rank_is_strict_at_ties(self):
        self.assertEqual(rank(LEVELS, Box.span(F(1, 100), F(3, 100))), 1)
        self.assertIsNone(rank(LEVELS, Box.point(LEVELS[1])))
        self.assertIsNone(rank(LEVELS, Box.span(F(1, 50), F(1, 9))))

    def test_nearby_opposite_crossings(self):
        def f(t):
            return (t-Box.point(F(1, 3))).square(), (t-Box.point(F(1, 3))).times(2)
        self.assertEqual(count_switches((F(1, 10**12),), f, F(2), ZERO, Box.point(1)), 2)

    def test_tangency_stops(self):
        def f(t):
            y = t-Box.point(F(1, 2))
            return y.square(), y.times(2)
        with self.assertRaisesRegex(ValueError, 'endpoint|tangency'):
            count_switches((F(0),), f, F(2), ZERO, Box.point(1))

    def test_duplicate_level_rejected(self):
        with self.assertRaisesRegex(ValueError, 'probe order'):
            walk(self.proof, self.axes, LEVELS+LEVELS[-1:], self.cuts)


class ArithmeticTests(unittest.TestCase):
    def test_scale_and_cross_term(self):
        s = Scale(F(7), F(6), F(15, 2))
        for slope, h in product(SLOPES, (F(2), F(6))):
            amount = s.charge(h, slope)
            self.assertEqual(amount, slope*A*(7*h+4*(h+15*BUDGET)))
            self.assertEqual(s.target(amount, slope), h)
            self.assertEqual(s.target(s.charge(h, slope, False), slope, False), h)

    def test_concave_interpolation(self):
        # Smooth concave parabola with horizontal tangent at the final point.
        f = lambda t: 1-(SATURATED-t)**2
        samples = [Sample(t, f(t), f(t), 2*(SATURATED-t), 2*(SATURATED-t)) for t in LEVELS]
        for i in range(280):
            t = F(i, 1000)
            low, high = envelope(samples, t)
            self.assertLessEqual(low, f(min(t, SATURATED)))
            self.assertGreaterEqual(high, f(min(t, SATURATED)))
        with self.assertRaises(ValueError):
            envelope(samples, F(-1))

    def test_correct_tangent_end(self):
        p = Sample(F(1), F(4), F(5), F(1), F(3))
        self.assertEqual(p.tangent(0), 4)
        self.assertEqual(p.tangent(2), 8)

    def test_nearby_tangent_can_tighten_a_node(self):
        nodes = [Sample(0, F(1), F(2), F(1), F(1)),
                 Sample(SATURATED, F(1), F(3, 2), F(0), F(0))]
        self.assertEqual(envelope(nodes, 0), (1, F(3, 2)))

    def test_equality_fails_strict_protection(self):
        self.assertEqual(decision(1, 2, 3), 'protected')
        self.assertEqual(decision(1, 2, 2), 'bracket')
        self.assertEqual(decision(2, 2, 2), 'insufficient')
        with self.assertRaises(ValueError):
            decision(2, 1, 3)

    def test_inclusive_mean_constraint(self):
        self.assertEqual(admission(F(1), F(1), F(1)), 'admitted')
        self.assertEqual(admission(F(1), F(1), F(2)), 'at numerical boundary')
        self.assertEqual(admission(0, F(1), F(2)), 'excluded')
        self.assertEqual(admission(0, 0, 0), 'admitted')
        self.assertEqual(admission(None, 1, 1), 'admitted')

    def test_cancellation_precedes_orientation(self):
        a = F(3), F(1, 10), F(29, 10), F(31, 10)
        b = F(-5), F(1, 10), F(-51, 10), F(-49, 10)
        sign, c = signed_coefficient(a, b, F(2))
        self.assertEqual((sign, c.center, c.error, c.low, c.high),
                         (-1, 1, F(1, 10), F(9, 10), F(11, 10)))
        with self.assertRaises(ValueError):
            signed_coefficient(a, (-a[0], a[1], -a[3], -a[2]), 1)


if __name__ == '__main__':
    unittest.main()
