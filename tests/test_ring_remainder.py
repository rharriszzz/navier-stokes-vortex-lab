"""Analytic and algebraic controls for R393, including slope jumps in both directions."""
from fractions import Fraction as F
from itertools import combinations, product
import unittest

import numpy as np

from physics_first.ring_mixed import H
from physics_first.ring_outline_difference import slope
from physics_first.ring_reconstruct import reconstruction
from physics_first.ring_remainder import (Arc, JUMP, forward, fraction, integrated, moment,
                                          projected, smooth)
from physics_first.ring_remainder_compare import compare, delta, pair, report
from physics_first.ring_remainder_controls import controls, kink
from physics_first.ring_remainder_measure import FIXED, Shift, scalar
from physics_first.ring_tangent import evaluate


def path(axis, start, t, transverse=.25, center=3):
    y = np.array([start])
    return Arc(axis, t, np.array([[center, center]]), y, np.array([transverse]),
               fraction(y, t), np.ones((1, 2)))


def field_grid():
    axis = np.arange(8)*H
    x, z = np.meshgrid(axis, axis, indexing='ij')
    return reconstruction(1.)((axis, axis), np.stack([x**4+z**4-x*z, np.sin(3*x-2*z)], -1), H)


class Polynomial(unittest.TestCase):
    def test_knot_jump_equals_fourth_difference(self):
        a = np.pad(slope(np.ones(1), np.ones(1))[0], (0, 1))
        b = np.pad(slope(np.zeros(1), np.zeros(1))[0], (1, 0))
        np.testing.assert_allclose(b-a, float(JUMP)*np.array([1., -4., 6., -4., 1.]), atol=2e-16)
        for d in range(4):
            self.assertLess(abs((b-a) @ np.arange(-2., 3.)**d), 2e-15)

    def test_contact_fractions(self):
        y = np.array([0., .0625, .125, .875, .9375, 1.])
        np.testing.assert_array_equal(fraction(y, .125), [1, 1, 1, 1, .5, 0])
        np.testing.assert_array_equal(fraction(y, -.125), [0, .5, 1, 1, 1, 1])
        for t in (0., -1., 1.):
            self.assertRaises(ValueError, fraction, y, t)
        self.assertRaises(ValueError, fraction, np.array([-.1]), .25)

    def test_unit_cell_moments(self):
        t = -.002
        y = np.array([0., .125, .3, 1.])
        a = np.zeros_like(y)
        b = np.ones_like(y)
        np.testing.assert_allclose(moment(y, t, a, b)[:, 2:], np.column_stack((2*b, 6*y+2*t)),
                                   rtol=1e-14)
        r = np.arange(-1., 3.)
        means = np.column_stack([np.ones(4), r, r**2+1/12, r**3+r/4])
        np.testing.assert_allclose(smooth(y, t, a, b) @ means, moment(y, t, a, b), atol=1e-14)

    def test_subdivision(self):
        y = np.array([.1, .53, .998])
        a = np.zeros_like(y)
        b = np.ones_like(y)
        for t in (-.002, .002):
            for f in (smooth, moment):
                np.testing.assert_allclose(f(y, t, a, b), f(y, t, a, y)+f(y, t, y, b), atol=2e-15)

    def test_both_sides_of_corner_and_seam(self):
        g = field_grid()
        for axis, y, t, across in product((0, 1), (0., .0625, .125, .875, .9375),
                                         (-.125, .125), (0., .25)):
            r = path(axis, y, t, transverse=across)
            p = H*(r.cell+np.array([[y, across] if not axis else [across, y]]))
            u, gradient = evaluate(g, p)
            moved = g.independent(p+H*t*np.eye(2)[axis])
            q, v = integrated(r, g.u.shape), projected(r, g.u.shape)
            np.testing.assert_allclose(q, v, rtol=0., atol=1.e-12)
            direct = forward(r, g.u)
            np.testing.assert_allclose((q*g.u).sum(axis=(1, 2)), direct, atol=1.e-11)
            np.testing.assert_allclose(moved-u-t*gradient[:, axis, :],
                                       .5*t*t*direct.sum(axis=0)[None], atol=1.e-12)

    def test_non_crossing_has_no_jump(self):
        g = field_grid()
        for a, v, t in product((0, 1), (.23, .6), (-.002, .002)):
            p = path(a, v, t)
            np.testing.assert_array_equal(integrated(p, g.u.shape)[1], 0.)
            np.testing.assert_array_equal(forward(p, g.u)[1], 0.)

    def test_exact_knot_in_positive_and_negative_direction(self):
        for axis, t in product((0, 1), (-.125, .125)):
            p = path(axis, 0., t)
            self.assertEqual(bool(p.crosses[0]), t < 0)
            w = integrated(p, (8, 8, 2))[1]
            if t < 0:
                self.assertGreater(abs(w).sum(), 0.)
            else:
                np.testing.assert_array_equal(w, 0.)

    def test_insufficient_support(self):
        for c, y, t in [(1, .001, -.002), (5, .999, .002)]:
            p = path(1, y, t, center=c)
            for f in (integrated, projected):
                self.assertRaises(ValueError, f, p, (8, 8, 2))
            self.assertRaises(ValueError, forward, p, np.zeros((8, 8, 2)))

    def test_disk_jump(self):
        a, b = kink(.002), kink(-.002)
        self.assertAlmostEqual(a[1], -b[1], places=13)
        self.assertGreater(a[1], 0)
        self.assertGreater(min(a[0], b[0]), .2)
        self.assertRaises(ValueError, kink, 0.)

    def test_all_disks(self):
        g = list(controls())
        self.assertEqual(len(g), 192)
        self.assertTrue(all(w['error'] < 1e-8 for w in g))
        for r in g:
            if r['field'] == 'smooth':
                self.assertEqual(r['contacts'], 4)
                if r['part'] == 'jump':
                    self.assertEqual(r['expected'], 0.)


def terms(x, z, extra=F(1, 100)):
    return Shift(scalar(x, F(1, 10)), scalar(z, F(1, 5)), scalar(x+z, F(3, 10)+extra))


class Comparisons(unittest.TestCase):
    def test_average(self):
        u = terms(7, 1).average(terms(-3, 2))
        self.assertEqual(u, terms(F(2), F(3, 2)))

    def test_fixed_positions(self):
        for n in range(5):
            self.assertEqual(delta({}, n, n), FIXED)
        self.assertRaises(ValueError, delta, {}, 0, 5)
        self.assertRaises(ValueError, pair, {}, -1, 3)

    def test_all_assignments(self):
        parts = {side: {i: terms(f*i, 2*i*i) if i else FIXED for i in range(5)}
                 for side, f in [('facing', 3), ('far', -2)]}
        def value(i):
            a, b = divmod(i, 5)
            return -2*b+2*b*b-3*a-2*a*a
        for i, j in combinations(range(25), 2):
            r = pair(parts, i, j)
            self.assertEqual(r.remainder.value, value(j)-value(i))
            self.assertEqual(r.remainder.reverse(), pair(parts, j, i).remainder)
            self.assertEqual(r.remainder.direct, r.smooth.direct+r.jump.direct+report(r)['extra'])

    def test_joint_discrepancies_retained(self):
        p = terms(2, -1)
        self.assertEqual(report(p)['extra'], F(1, 100))
        self.assertRaises(ValueError, report, Shift(p.smooth, p.jump, scalar(1, F(1, 10))))
        self.assertRaises(ValueError, report, Shift(p.smooth, p.jump, scalar(2, F(31, 100))))

    def test_strict_gap(self):
        self.assertEqual(report(terms(F(11, 5), 1))['larger'], 'unresolved')
        self.assertEqual(report(terms(3, -1))['larger'], 'positive')
        self.assertEqual(report(terms(-1, 3))['larger'], 'negative')
        self.assertEqual(report(FIXED)['larger'], 'fixed')

    def test_separate_verdict(self):
        row = dict(predicted=5, cost=F(1, 10), observed=6, residual=1, sign='positive')
        for k in ('direct', 'paired', 'separate'):
            row.update({k: 2, k+'_sign': 'unresolved', k+'_residual': 'unresolved'})
        record = compare(terms(3, -2), row)
        self.assertEqual(record['direct_sign'], 'unresolved')
        self.assertEqual(record['combined_sign'], 'positive')
        self.assertEqual(record['combined_cost'], F(41, 100))
