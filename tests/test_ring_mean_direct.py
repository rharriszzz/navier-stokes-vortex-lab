"""Check phase selection, square means, truncation bound and displaced cubic solves."""
from math import factorial, pi
from types import SimpleNamespace
import unittest

import numpy as np

from physics_first.ring_average import square_rule
from physics_first.ring_mean_direct import H, PHASES, mean_remainder, readings
from physics_first.ring_radius_check import read
from physics_first.ring_reconstruct import reconstruction, repeat_index


class DirectReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sectors = read('r364/sectors.csv')
        cls.cases = readings('gap_low', cls.sectors)
        cls.release = SimpleNamespace(core=.002, gamma=.0036)

    def test_sign_and_off_grid_positions(self):
        self.assertEqual(self.cases[0].knots, (17144, 31758))
        self.assertEqual(self.cases[1].knots, (956, 15608))
        self.assertEqual([s.width for s in self.cases], [.5, .5, .1875, .46875])
        for s in self.cases[2:]:
            self.assertTrue(all(0 < t < 1 and not (t*PHASES).is_integer() for t in s.phase))

    def test_changed_prediction_fails(self):
        rows = [dict(r) for r in self.sectors]
        for row in rows:
            if row['argmin'] == '956':
                row['argmin'] = '955'
        with self.assertRaisesRegex(ValueError, 'frozen prediction'):
            readings('gap_low', rows)
        with self.assertRaisesRegex(ValueError, 'sector count'):
            readings('gap_low', [])

    def test_taylor_bound(self):
        for n in (4, 6, 8):
            velocity = 3600*15*factorial(n)/(pi*(2*n+1))
            expected = 4*velocity*.25**(2*n)/factorial(2*n)
            result = mean_remainder(self.release, H, n)
            self.assertGreater(result, expected)
            self.assertLess(result, expected*(1+2e-13))
            self.assertEqual(mean_remainder(self.release, 0., n), 0.)
            self.assertEqual(mean_remainder(self.release, H/2, n), result/4**n)
        for w, n in ((H*2, 8), (-.25, 8), (H, 0), (H, 1.5)):
            with self.assertRaisesRegex(ValueError, 'invalid mean'):
                mean_remainder(self.release, w, n)

    def test_manufactured_node_averages(self):
        c = np.array([-2.051, .121])
        p = np.linspace(-1., 1., 256)
        points = c+np.column_stack((p, p**2))
        def flow(xz):
            x, z = (xz-c).T
            return np.column_stack((x**3*z**3+2*x, z**2*x**3-3*z))
        for s in self.cases:
            ref = flow(points)
            x, z = (points-c).T
            v = s.width**2/12
            exact = np.column_stack(((x**3+3*v*x)*(z**3+3*v*z)+2*x,
                                     (z*z+v)*(x**3+3*v*x)-3*z))
            def means(x):
                return square_rule(x, s.width, 8, flow)
            np.testing.assert_allclose(means(points), exact, atol=1e-13, rtol=0.)
            grid = reconstruction(s.ratio).sample(c, 1.3, (H, *s.phase), means)
            for evaluate in (grid.interpolate, grid.independent):
                np.testing.assert_allclose(evaluate(points), ref, atol=1e-12, rtol=0.)
            self.assertLess(repeat_index(grid, s.phase, points), 1e-12)
