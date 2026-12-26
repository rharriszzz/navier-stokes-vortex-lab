"""Manufactured geometry, interpolation and strict tests for displaced outlines."""
from fractions import Fraction as F
from math import pi
import unittest

import numpy as np

from physics_first.ring_grid import CartesianRim, TrigRim, separation
from physics_first.ring_outline_difference import direct_change, divided, slope, step
from physics_first.ring_outline_geometry import (OFFSETS, ZERO, displacement, prepare,
                                                translated_grid, windows)
from physics_first.ring_reconstruct import corrected, reconstruction
from physics_first.ring_velocity_margins import distance
from physics_first.ring_velocity_weights import integrated, projected


class NativeGrid(unittest.TestCase):
    def setUp(self):
        self.center = np.array([-.25, .125])
        self.phase = (.5, .25)
        self.grid = reconstruction(1.).sample(self.center, 1.5, (.5, *self.phase), np.zeros_like)
        self.rim = TrigRim(self.center, 1, np.ones(128))
        self.spline = CartesianRim(self.center, 1, np.ones(512))

    def test_tangencies_at_knots_and_seam(self):
        first, other = [prepare(c, self.grid, ZERO, 1) for c in (self.rim, self.spline)]
        for split in (first, other):
            self.assertEqual(len(split.edges), 16)
            self.assertEqual(split.diagnostics['tangencies'], 4)
            self.assertAlmostEqual(split.diagnostics['area_mm2'], pi, delta=1e-9)
            self.assertEqual(split.cuts[0], 0.)
            self.assertEqual(split.cuts[-1], 2*pi)
            self.assertGreater(np.min(np.diff(split.cuts)), 0.)
        self.assertLess(separation(first.edges, other.edges), 1e-8)

    def test_two_contacts_become_crossings_or_leave_support_line(self):
        for offset in OFFSETS[1:]:
            front, alt = [prepare(c, self.grid, offset, 1) for c in (self.rim, self.spline)]
            self.assertLess(separation(front.edges, alt.edges), 1e-8)
            self.assertEqual(front.diagnostics['tangencies'], 2)
            self.assertEqual(len(front.edges), 16)
            self.assertGreater(front.diagnostics['clearance_mm'], .49)

    def test_insufficient_support_before_interpolation(self):
        grid = reconstruction(1.).sample(self.center, 1., (.5, *self.phase), np.zeros_like)
        for rim in (self.rim, self.spline):
            with self.assertRaisesRegex(ValueError, 'support'):
                prepare(rim, grid, (-1, 0), 1)

    def test_near_tangency_cannot_hide_two_crossings(self):
        shifted = self.center+[1.e-13, 0.]
        rim = TrigRim(shifted, 1, np.ones(128))
        with self.assertRaisesRegex(ValueError, 'ambiguous'):
            prepare(rim, self.grid, ZERO, 1)

    def test_orientation_and_grid_are_checked(self):
        with self.assertRaisesRegex(ValueError, 'orientation'):
            prepare(self.rim, self.grid, ZERO, -1)
        self.grid.axes[0][0] += .0001
        with self.assertRaisesRegex(ValueError, 'native grid'):
            prepare(self.rim, self.grid, ZERO, 1)

    def test_only_prescribed_offsets(self):
        self.assertEqual(len(OFFSETS), 5)
        for bad in ((0, 2), (1, 1), (-.5, 0)):
            with self.assertRaisesRegex(ValueError, 'unlisted'):
                displacement(bad)
        with self.assertRaisesRegex(ValueError, 'zero'):
            step(ZERO)
        self.assertEqual(step((0, -1)), (1, F(-1, 500)))
        self.assertEqual(step((1, 0)), (0, F(1, 500)))

    def test_translated_grid_keeps_exact_data_and_stencils(self):
        for off in OFFSETS:
            moved = translated_grid(self.grid, off)
            self.assertIs(moved.u, self.grid.u)
            for width in (0., .1875, .46875, .5):
                self.assertLess(windows(self.grid, self.phase, width, off)['position_error_mm'], 1e-12)
            a = prepare(self.rim, self.grid, ZERO, 1)
            b = prepare(self.rim, moved, off, 1)
            self.assertLess(separation(a.edges, b.edges), 1e-12)
            self.assertLess(distance(integrated(a.rim, self.grid, a.edges),
                                     integrated(b.rim, moved, b.edges)), 1e-12)

    def test_boundary_values_and_derivatives(self):
        a, b = corrected(np.array([0., 1.]), 1.)
        np.testing.assert_array_equal(np.r_[0., a], np.r_[b, 0.])
        x = np.linspace(0., 1., 121)
        y = x[::-1]
        np.testing.assert_allclose((y-x)[:, None]*slope(x, y), corrected(y, 1.)-corrected(x, 1.),
                                   atol=1.e-15, rtol=0.)
        derivative = slope(x, x)
        np.testing.assert_allclose(derivative.sum(axis=1), 0., atol=5e-16)
        np.testing.assert_allclose(derivative @ np.arange(-1., 3.), 1., atol=5e-16)

    def test_divided_basis_crosses_both_ways_on_each_axis(self):
        grid = self.grid
        i, j, k = np.indices(grid.u.shape)
        grid.u[:] = np.cos(13*i-2*j+k)
        for rim, method in ((self.rim, integrated), (self.spline, projected)):
            base = prepare(rim, grid, ZERO, 1)
            w = method(base.rim, grid, base.edges)
            for off in OFFSETS[1:]:
                moved = prepare(rim, grid, off, 1)
                d = divided(base, moved, grid)
                v = method(moved.rim, grid, moved.edges)
                t = float(step(off)[1])
                self.assertLess(distance(t*d, v-w), 2e-13)
                self.assertLess(distance(d, divided(base, moved, grid, phase=self.phase)), 1e-11)
                self.assertAlmostEqual(direct_change(base, moved, grid, method is projected),
                                       t*np.sum(d*grid.u), delta=1e-13)

    def test_mixed_reference_rejected(self):
        a = prepare(self.rim, self.grid, ZERO, 1)
        b = prepare(self.spline, self.grid, (0, 1), 1)
        with self.assertRaisesRegex(ValueError, 'reference'):
            divided(a, b, self.grid)


class SignedDecisions(unittest.TestCase):
    def test_either_margin_can_fail_and_ties_never_resolve(self):
        from physics_first.ring_outline import classify
        from physics_first.ring_velocity_margins import Margin
        for sign, result in ((1, 'pass'), (-1, 'fail')):
            c = F(4*sign)
            for l, u in [(c-1, c), (c, c+1)]:
                self.assertEqual(classify(Margin(c, l, u)), 'unresolved')
            self.assertEqual(classify(Margin(c, c-F(99, 100), c+F(99, 100))), result)
        self.assertEqual(classify(Margin(F(0), F(0), F(0))), 'unresolved')
        with self.assertRaisesRegex(ValueError, 'limits'):
            classify(Margin(F(0), F(1), F(2)))

    def test_small_change_and_cost_enter_differently(self):
        from physics_first.ring_calibration import Interval
        from physics_first.ring_outline import strict
        initial = Interval(-.98, -.982, -.979)
        before = strict(initial, F(0), F(0))
        delta, cost = F(1, 100), F(1, 1000)
        for sign in (1, -1):
            after = strict(initial, sign*delta, cost)
            for name, direction in [('lower', 1), ('upper', -1)]:
                m = before[name]
                self.assertEqual(after[name].center, m.center+sign*direction*delta)
                self.assertEqual(after[name].tests,
                                 tuple(v+sign*direction*delta-4*cost for v in m.tests))
        with self.assertRaisesRegex(ValueError, 'negative'):
            strict(initial, F(0), -cost)

    def test_uncertain_negative_scale_at_all_corners(self):
        from itertools import product
        from physics_first.ring_calibration import Interval
        from physics_first.ring_outline import propagate
        scale = Interval(-2., -2.25, -1.875)
        a, b = F(3, 4), F(11, 16)
        va, vb = F(1, 1024), F(1, 2048)
        v, error, terms = propagate(scale, F(-2), [a, b], [va, vb], a-b)
        self.assertEqual(v, -F(1, 8))
        self.assertGreaterEqual(F(terms['scaled_cost']), F(9, 4)*(va+vb))
        self.assertGreaterEqual(F(terms['scale_cost']), (a+b)/4)
        for s, u, w in product([scale.low, scale.high], (-va, va), (-vb, vb)):
            self.assertLessEqual(abs(F(s)*(a+u-b-w)-v), error)

    def test_identity_retains_asymmetric_intervals(self):
        from physics_first.ring_calibration import Interval
        from physics_first.ring_outline import limits
        p = Interval(-.8, -.803, -.798)
        self.assertEqual(limits(p, 0, 0), (p.value, p.low, p.high))
        c, e = F(3, 20), F(1, 10000)
        v, l, u = limits(p, c, e)
        self.assertEqual(v, float(F(p.value)+c))
        self.assertLessEqual(F(l), F(p.low)+c-e)
        self.assertGreaterEqual(F(u), F(p.high)+c+e)


class KnownChanges(unittest.TestCase):
    def test_signed_changes_on_a_translated_ellipse(self):
        from physics_first.ring_grid import directions
        from physics_first.ring_outline_forward import forward
        axes = np.array([1.22, .79])
        center = np.array([.192, -.318])
        area = pi*np.prod(axes)

        def means(p):
            # Add h²/12 to each quadratic term. Retain a large uniform drift.
            x, z = (p-center).T
            return np.column_stack((x*x+1/48+3*x*z+250, z*z+1/48-4*x*z-125))

        grid = reconstruction(1.).sample(center, 1.5, (.5, .125, .625), means)
        for sign in (1, -1):
            rays = directions(np.arange(256)*pi/128, sign)
            rim = TrigRim(center, sign, 1/np.linalg.norm(rays/axes, axis=1))
            baseline = prepare(rim, grid, ZERO, sign)
            for off in OFFSETS:
                x, z = displacement(off)
                split = prepare(rim, grid, off, sign)
                net, loop = forward(split, grid)
                # div = −2x+5z, signed curl = sign*(3x+4z).
                self.assertAlmostEqual(net, area*(-2*x+5*z), delta=1e-11)
                self.assertAlmostEqual(loop, sign*area*(3*x+4*z), delta=1e-11)
                self.assertAlmostEqual(direct_change(baseline, split, grid), net, delta=1e-11)

    def test_identity_on_the_same_four_point_quadrature(self):
        from physics_first.ring_grid import partitions
        center = np.array([.192, -.318])
        grid = reconstruction(1.).sample(center, 1.5, (.5, .125, .625), np.zeros_like)
        rim = TrigRim(center, 1, np.full(128, 1.24))
        a = prepare(rim, grid, ZERO, 1)
        b = prepare(rim, grid, (-1, 0), 1)
        cuts = partitions(a.edges, b.edges)
        d = divided(a, b, grid, order=4)
        diff = integrated(b.rim, grid, cuts, 4)-integrated(a.rim, grid, cuts, 4)
        self.assertLess(distance(-500*diff, d), 1e-8)

    def test_constant_and_affine_fields_have_zero_change(self):
        center = np.array([.2, .1])
        grid = reconstruction(1.).sample(center, 1.3, (.5, .125, .625),
                                         lambda p: p @ np.array([[2., -10.], [6., 4.]])+[1., -2.])
        rim = TrigRim(center, -1, np.full(128, 1.24))
        original = prepare(rim, grid, ZERO, -1)
        for off in OFFSETS[1:]:
            moved = prepare(rim, grid, off, -1)
            q = divided(original, moved, grid)
            self.assertLess(abs(np.sum(q*grid.u)), 1e-11)
            self.assertLess(np.abs(q.sum(axis=(0, 1))).max(), 1e-12)
            self.assertLess(abs(direct_change(original, moved, grid)), 1e-12)
