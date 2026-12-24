"""Check the width dependence without using the release data."""
from fractions import Fraction as F
from itertools import product
import unittest

import numpy as np

from physics_first import ring_assumed_width as model
from physics_first.ring_calibration import Interval
from physics_first.ring_cubic import CubicGrid
from physics_first.ring_grid_check import ONE
from physics_first.ring_reconstruct import reconstruction


class AssumedWidth(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(367)
        axes = (np.arange(-3, 5)*.5, np.arange(-3, 5)*.5+.25)
        self.grid = CubicGrid(axes, rng.normal(size=(8, 8, 2)), .5)
        self.xz = np.array(list(product([-.73, 0., .124, .937], [-.75, -.23, .25, .6])))

    def test_tensor_and_independent_solve(self):
        power = model.coefficients(self.grid, self.xz)
        other = model.coefficients(self.grid, self.xz, independent=True)
        np.testing.assert_allclose(power, other, atol=5e-15)
        self.assertGreater(np.max(abs(power[2])), .001)
        for ratio in (0., .163, .5, .763, 1.):
            mu = ratio**2
            full = reconstruction(ratio)(self.grid.axes, self.grid.u, .5)
            predicted = power[0]+mu*(power[1]+mu*power[2])
            np.testing.assert_allclose(predicted, full.interpolate(self.xz), atol=3e-15)
            np.testing.assert_allclose(predicted, full.independent(self.xz), atol=3e-15)

    def test_all_sixteen_powers(self):
        x, z = self.xz.T
        s = .5**2/24

        def basis(t, n):
            return t**n, -s*n*(n-1)*t**max(0, n-2)

        for i, j in product(range(4), repeat=2):
            a, b = self.grid.axes
            self.grid.u[:] = (a[:, None]**i*b[None, :]**j)[:, :, None]
            u, v = basis(x, i)
            r, q = basis(z, j)
            expected = np.stack((u*r, u*q+v*r, v*q))
            values = model.coefficients(self.grid, self.xz)
            np.testing.assert_allclose(values[:, :, 0], expected, atol=4e-15)

    def test_join_and_constant_drift(self):
        p = np.array([[0., .25], [0., .67], [.154, .25]])
        ref = model.coefficients(self.grid, p)
        for dx, dz in product([-1e-14, 1e-14], repeat=2):
            near = model.coefficients(self.grid, p+[dx, dz])
            np.testing.assert_allclose(near, ref, rtol=0, atol=1e-12)
        drift = model.coefficients(self.grid, p, drift=True)-ref
        np.testing.assert_allclose(drift[1:], 0., atol=1e-13)

    def test_signed_disk(self):
        rows = model.manufactured()
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertLess(row['discrepancy'], 1e-9)
            net, loop = row['powers'][2]
            self.assertGreater(net, .006)
            self.assertEqual(loop, -row['normal_y']*net)

    def test_incomplete_patch(self):
        for alt in (True, False):
            with self.assertRaisesRegex(ValueError, 'incomplete'):
                model.coefficients(self.grid, np.array([[-1.5, -.5]]), alt)

    def test_rational_enclosure(self):
        controls = [Interval.around(x, .01) for x in (1.2, 1., .9)]
        for width in (0., .123, .5):
            out = model.evaluate(controls, width)
            mu = 4*F(width)**2
            for a, b, c in product(*[(F(v.low), F(v.high)) for v in controls]):
                exact = a+2*(b-a)*mu+(a-2*b+c)*mu**2
                self.assertLessEqual(out.low, exact)
                self.assertGreaterEqual(out.high, exact)
        for width in (-1e-5, .5001):
            with self.assertRaisesRegex(ValueError, 'assumed width'):
                model.evaluate(controls, width)

    def test_exact_dyadic_root_and_rejections(self):
        low, high = model.isolate([-.25, .25, .75])
        self.assertLess(low, .25)
        self.assertGreater(high, .25)
        for values in ((-1, 3, 1), (-2, -1, 0), (1, 2, 3)):
            with self.assertRaisesRegex(ValueError, 'unique crossing'):
                model.isolate(values)

    def test_unresolved_or_negative_controls(self):
        for p in ((1.1, 1., 1.01), (1.1, 1.099, .9), (1.1, 1., -.1)):
            values = [Interval.around(t, .002) for t in p]
            with self.assertRaises(ValueError):
                model.boundaries(values, [ONE-abs(x) for x in values])

    def test_active_side_can_change(self):
        values = [Interval(1.125, 1.124, 1.13), Interval(1., .998, 1.002),
                  Interval(.875, .87, .876)]
        rows = model.boundaries(values, [ONE-abs(x) for x in values])
        active = {r['boundary']: r['test'] for r in rows if r['boundary']}
        self.assertEqual(active, {'miss': 'miss_low', 'pass': 'pass_high', 'central': 'central'})
