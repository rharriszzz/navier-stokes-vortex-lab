"""Manufactured and refusal tests for the two-outline comparison."""
from fractions import Fraction as F
from itertools import product
from math import pi
import unittest

import numpy as np

from physics_first.ring_grid import TrigRim
from physics_first.ring_opposite import (amplification, assignment, clearance, divided_change,
                                         opposite)
from physics_first.ring_opposite_forward import (controls, cubic, difference, evaluate, forward,
                                                 integrate, nodes)
from physics_first.ring_opposite_inputs import bind_weights
from physics_first.ring_outline_geometry import OFFSETS, ZERO, prepare, translated_grid
from physics_first.ring_reconstruct import reconstruction


def average(r, degree):
    """Integral of a monomial on the unit cell centered on r."""
    n = degree+1
    return ((r+.5)**n-(r-.5)**n)/n


class ForwardReconstruction(unittest.TestCase):
    def setUp(self):
        self.center = np.array([-.25, .125])
        self.phase = (.5, .25)
        self.grid = reconstruction(1.).sample(self.center, 1.5, (.5, *self.phase), np.zeros_like)

    def test_four_unit_averages_including_endpoints(self):
        t = np.linspace(0., 1., 19)
        for power in range(4):
            values = np.tile(average(np.arange(-1., 3.), power), (len(t), 1))
            np.testing.assert_allclose(cubic(values, t), t**power, atol=1e-14, rtol=0.)

    def test_bicubic_monomials_and_grid_line_ties(self):
        a, b = np.meshgrid(*self.grid.axes, indexing='ij')
        points = self.center+np.array(list(product([-.5, -.183, 0., .5], repeat=2)))
        x, z = points.T/.5
        for i, j in product(range(4), repeat=2):
            self.grid.u[..., 0] = average(a/.5, i)*average(b/.5, j)
            self.grid.u[..., 1] = average(a/.5, j)*average(b/.5, i)
            expected = np.column_stack([x**i*z**j, x**j*z**i])
            np.testing.assert_allclose(evaluate(self.grid, points), expected, rtol=0., atol=1e-13)

    def test_no_stencil_extrapolation(self):
        for x in (self.grid.axes[0][0], self.grid.axes[0][-2]):
            with self.assertRaisesRegex(ValueError, 'stencil'):
                evaluate(self.grid, np.array([[x, 0.]]))

    def test_incorrect_window_inverse_refused(self):
        grid = reconstruction(.5)(self.grid.axes, self.grid.u, .5)
        with self.assertRaisesRegex(ValueError, 'full-square'):
            evaluate(grid, self.center[None, :])

    def test_distinct_gauss_orders_on_unequal_arcs(self):
        cuts = np.array([0., .11, .89, 1.])
        for order in (4, 8, 12):
            t, w = nodes(cuts, order)
            self.assertEqual(len(t), 3*order)
            self.assertAlmostEqual(w @ t**(2*order-1), 1/(2*order), delta=1e-14)
        with self.assertRaisesRegex(ValueError, 'quadrature'):
            nodes(cuts, 3)

    def test_tangent_direction_and_sign(self):
        u = np.array([[2., 3.]])
        tangent = np.array([[5., 7.]])
        for sense in (1, -1):
            self.assertEqual(integrate(u, tangent, sense, np.ones(1)), (sense, 31.))
        with self.assertRaisesRegex(ValueError, 'orientation'):
            integrate(u, tangent, 0, np.ones(1))


class OpposingArcs(unittest.TestCase):
    def setUp(self):
        center = np.array([-.25, .125])
        self.phase = (.5, .25)

        def field(p):
            x, z = (p-center).T
            # Means of (x² + x³, 3z² − x) over full squares.
            return np.column_stack((x*x+1/48+x**3+x/16, 3*z*z+1/16-x))

        self.grid = reconstruction(1.).sample(center, 1.5, (.5, *self.phase), field)
        self.curve = TrigRim(center, 1, np.ones(64))
        self.paths = {d: prepare(self.curve, self.grid, d, 1) for d in OFFSETS}

    def test_preserve_even_terms(self):
        f = {d: forward(p, self.grid) for d, p in self.paths.items()}
        for (dx, dz), flow in f.items():
            x, z = dx/1000, dz/1000
            self.assertAlmostEqual(flow.net, pi*(2*x+3*x*x+.75+6*z), delta=1e-11)
            self.assertAlmostEqual(flow.loop, pi, delta=1e-11)
        even = f[1, 0].net+f[-1, 0].net-2*f[ZERO].net
        self.assertAlmostEqual(even, 6*pi*1.e-6, delta=1e-11)

    def test_union_of_reverse_cuts(self):
        for d, slope in [((1, 0), 2.), ((0, 1), 6.)]:
            a, b = self.paths[d], self.paths[opposite(d)]
            gap = difference(a, b, self.grid)
            self.assertAlmostEqual(gap.net, .002*pi*slope, delta=1e-12)
            self.assertAlmostEqual(gap.loop, 0., delta=1e-12)
            self.assertAlmostEqual(difference(b, a, self.grid).net, -gap.net, delta=1e-12)
            self.assertEqual(difference(a, a, self.grid), (0., 0.))

    def test_cannot_merge_unrelated_paths(self):
        curve = TrigRim(self.curve.center, -1, np.ones(64))
        other = prepare(curve, self.grid, (-1, 0), -1)
        with self.assertRaisesRegex(ValueError, 'different curves'):
            difference(self.paths[1, 0], other, self.grid)

    def test_common_translation_drift_and_relabel(self):
        ref = forward(self.paths[ZERO], self.grid)
        for d, branch in self.paths.items():
            moved = prepare(self.curve, translated_grid(self.grid, d), d, 1)
            c = controls(branch, moved, self.grid, self.phase, forward(branch, self.grid), ref)
            for k in ('matched_error', 'drift', 'relabeled'):
                self.assertLess(c[k], 1e-11)

    def test_unmatched_control_refused(self):
        ref = forward(self.paths[ZERO], self.grid)
        with self.assertRaisesRegex(ValueError, 'matched displacement'):
            controls(self.paths[1, 0], self.paths[-1, 0], self.grid, self.phase, ref, ref)


class SignsAndAddresses(unittest.TestCase):
    def test_relative_position_vector(self):
        for x, z in OFFSETS:
            a = assignment((x, z))
            self.assertEqual((a['far_dx_um'], a['far_dz_um']), (-x, -z))
            self.assertEqual((a['relative_dx_um'], a['relative_dz_um']), (2*x, 2*z))
            self.assertEqual(opposite(opposite((x, z))), (x, z))
        for d in ((1, 1), (2, 0), (.5, 0), (0, -2)):
            with self.assertRaisesRegex(ValueError, 'unlisted'):
                assignment(d)

    def test_partial_overlap_of_signed_vectors(self):
        f = {1: (1, 0), 2: (2, 1)}
        b = {2: (3, 1), 3: (-1, 0)}
        u = {1: (7, 0), 2: (1, 2), 3: (5, 0)}
        zero = {k: (0, 0) for k in u}
        for sign in (-1, 1):
            t = F(sign, 500)
            net = {1: (t, 0), 2: (5*t, 2*t), 3: (-t, 0)}
            r = divided_change((0, sign), f, b, net, zero, u)
            self.assertEqual(r['delta'], 11*t)
            self.assertEqual(r['delta'], r['divided'])
            self.assertEqual(r['weight_error_mm'], 0.)

    def test_wrong_far_sign_even_if_velocity_zero(self):
        q, zero = {1: (1, 2)}, {1: (0, 0)}
        with self.assertRaisesRegex(ValueError, 'vector identity'):
            divided_change((1, 0), q, q, zero, zero, zero)

    def test_incomplete_union_of_addresses(self):
        zero = {1: (0, 0)}
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            divided_change(ZERO, zero, {2: (0, 0)}, zero, zero, zero)

    def test_repeated_or_missing_address(self):
        row = dict(i='-1', j='0', wx='1.0', wz='2.0', qx='3.0', qz='4.0')
        key = (-1, 0)
        w, q = bind_weights([row], [key])
        self.assertEqual((w[key], q[key]), ((1., 2.), (3., 4.)))
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            bind_weights([row, row], [key])
        with self.assertRaisesRegex(ValueError, 'missing'):
            bind_weights([row], [key, (0, 0)])


class ConservativeComparison(unittest.TestCase):
    def test_sign_independent_ratio_and_fourfold_bounds(self):
        r = amplification(F(-2), F(10), F(1, 4), F(1, 2))
        self.assertEqual(r['ratio'], 5)
        self.assertLess(F(r['low_ratio']), F(8, 3))
        self.assertGreater(F(r['high_ratio']), 12)
        self.assertAlmostEqual(r['strict_advantage'], 5.)

    def test_zero_or_unresolved_denominator(self):
        zero = amplification(F(0), F(0), F(0), F(0))
        self.assertIsNone(zero['ratio'])
        self.assertIsNone(zero['low_ratio'])
        self.assertIsNone(zero['high_ratio'])
        r = amplification(F(1), F(-2), F(1, 4), F(1, 4))
        self.assertIsNone(r['high_ratio'])
        self.assertLess(r['strict_advantage'], 0.)
        with self.assertRaisesRegex(ValueError, 'negative'):
            amplification(F(1), F(2), F(-1), F(0))

    def test_clearance_for_both_margins_and_reverse_ties(self):
        def limits(a, b, c, d):
            return dict(minus=a, plus=b, miss_minus=c, miss_plus=d)

        safe = limits(8, 9, -8, -9)
        self.assertAlmostEqual(clearance([safe, limits(2, 3, -4, -5)]), 2.)
        self.assertAlmostEqual(clearance([limits(-2, -3, 4, 5), safe]), 4.)
        for near in (limits(0, 1, -2, -3), limits(1, 0, -2, -3),
                     limits(-1, -2, 0, 1), limits(-1, -2, 1, 0)):
            self.assertIsNone(clearance([near, safe]))
