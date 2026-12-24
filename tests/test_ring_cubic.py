"""Four-node basis, Newton differences, operator bounds and gain rules."""
import unittest

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_cubic import CubicGrid, improvements, polynomial_checks, weights


class CubicTests(unittest.TestCase):
    def test_interpolation_nodes_and_amplification(self):
        np.testing.assert_array_equal(weights(np.arange(-1., 3.)), np.eye(4))
        t = np.linspace(0, 1, 1001)
        w = weights(t)
        np.testing.assert_allclose(w.sum(axis=1), 1, atol=1e-15)
        np.testing.assert_allclose(abs(w).sum(axis=1), 1+t*(1-t), atol=1e-15)
        self.assertEqual(max(abs(w).sum(axis=1)), 1.25)
        tails = np.column_stack(((3*t**2-6*t+2)/6, 5/6+t-t*t, (3*t*t-1)/6))
        delta = 1e-5
        dw = (weights(t+delta)-weights(t-delta))/(2*delta)
        np.testing.assert_allclose(-np.cumsum(dw, axis=1)[:, :3], tails, atol=1e-9)
        self.assertLess(max(abs(tails).sum(axis=1)), 7/4)

    def test_all_tensor_monomials_and_area_moments(self):
        checks = polynomial_checks()
        self.assertEqual(len(checks['monomials']), 16)
        for row in checks['monomials']:
            self.assertLess(max(row['lagrange'], row['newton']), 1e-10)
        for row in checks['ellipse']:
            self.assertEqual(row['crossings'], 2)
            for term in ('net', 'circulation'):
                for test in [row, *row['unshifted']]:
                    self.assertAlmostEqual(test[term], row['expected_'+term], places=7)
                self.assertAlmostEqual(row['alt_'+term], row['expected_'+term], places=7)

    def test_separate_cell_lookup_and_bounds(self):
        grid = CubicGrid.sample([-4., 7.5], 2., (.25, 0., .5),
                                lambda x: np.sin(6*x)+np.cos(4*x[:, ::-1]))
        lab = np.linspace([-5.8, 6.], [-2.25, 9.], 700)
        v = grid.interpolate(lab)
        np.testing.assert_allclose(grid.independent(lab), v, rtol=0, atol=1e-13)
        u, jac = grid.field_bounds()
        self.assertLess(np.linalg.norm(v, axis=1).max(), u)
        for d in np.eye(2)*1e-6:
            slope = (grid.interpolate(lab+d)-v)/1e-6
            self.assertLess(np.linalg.norm(slope, axis=1).max(), jac)
        edge = np.array([[a[0] for a in grid.axes]])
        for fn in (grid.interpolate, grid.independent):
            with self.assertRaisesRegex(ValueError, 'incomplete'):
                fn(edge)

    def test_gain_directions_and_quarter_rule(self):
        def val(x, e):
            return Interval.around(x, e).columns('x')
        earlier = val(-.4, .01)
        for y, decision in ((.1, 'improved'), (-.48, 'unresolved'), (.5, 'degraded')):
            row = improvements(earlier, val(y, .01), dict(term='x'))
            self.assertEqual(row['decision_term'], decision)
            self.assertAlmostEqual(row['term'], .4-abs(y))
        cross = improvements(earlier, val(0., .01), dict(term='x'))
        self.assertAlmostEqual(cross['high_term'], .41)
