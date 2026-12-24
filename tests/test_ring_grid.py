"""Signed geometry, interpolation and independent flux checks for R354."""
import unittest

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_grid import (TAU, CartesianRim, Grid, Trace, TrigRim, analytic,
                                     checked_trace, partitions, separation)
from physics_first.ring_grid_check import charges, compare, inputs


class GridTests(unittest.TestCase):
    def test_periodic_grid_line_counts_once_at_each_root(self):
        # A z line meets the seam and an interior knot to floating-point precision.
        center = np.array([-3.5, np.nextafter(-7.5, 0.)])
        one_line = (np.array([-20.]), np.array([-7.5]))
        for sign in (1, -1):
            for method, n in ((TrigRim, 128), (CartesianRim, 512)):
                curve = method(center, sign, np.full(n, 1.5))
                cuts = curve.edges(one_line)
                self.assertEqual(len(cuts), 2)
                self.assertLess(separation(cuts, np.array([0., np.pi])), 1e-11)

    def test_ellipse_fields_and_drift(self):
        rows = analytic()
        self.assertEqual(len(rows), 8)
        for row in rows:
            for key in ('net', 'circulation'):
                for field in (key, 'alt_'+key):
                    self.assertAlmostEqual(row[field], row['expected_'+key], places=6)
            self.assertLess(max(row['drift'], row['alt_drift']), 1e-8)
            self.assertLess(row['edge_shift'], 1e-7)

    def test_reject_uncertified_rim(self):
        with self.assertRaisesRegex(ValueError, 'convexity'):
            TrigRim(np.zeros(2), 1, np.tile([2., 1.], 64))
        with self.assertRaisesRegex(ValueError, 'rim'):
            TrigRim(np.zeros(2), 0, np.ones(128))

    def test_common_lattice_and_bilinear_reproduction(self):
        def field(points):
            x, z = points.T
            return np.column_stack((1+x*z-3*x, 4*z-x*z))
        for center in ([-4., -7.5], [-29.98, 7.5]):
            grid = Grid.sample(center, 1.8, (.125, .5, 0.), field)
            for axis, phase in zip(grid.axes, (.5, 0.), strict=True):
                np.testing.assert_array_equal(axis/.125 % 1., phase)
            points = center+np.array([[-.83, .45], [0., 0.], [.06, -.04], [.0625, .125]])
            for method in (grid.interpolate, grid.independent):
                np.testing.assert_allclose(method(points), field(points), atol=1e-12, rtol=0)
            with self.assertRaisesRegex(ValueError, 'missing node'):
                grid.interpolate(np.array([[0., 0.]]))

    def test_grid_corners_and_seam(self):
        rim = TrigRim(np.zeros(2), 1, np.full(128, np.sqrt(2)))
        alt = CartesianRim(np.zeros(2), 1, np.full(512, np.sqrt(2)))
        grid = Grid.sample(np.zeros(2), 1.5, (1., 0., 0.), lambda p: p)
        a, b = rim.edges(grid.axes), alt.edges(grid.axes)
        self.assertEqual((len(a), len(b)), (12, 12))
        self.assertEqual(len(partitions(a, np.array([0., TAU]))), 9)
        row, _ = checked_trace(rim, grid, a, alt, b)
        self.assertAlmostEqual(row['net'], 4*np.pi, places=10)
        self.assertAlmostEqual(row['circulation'], 0., places=10)
        with self.assertRaisesRegex(ValueError, 'numbers of grid cuts'):
            checked_trace(rim, grid, a, alt, b[1:])

    def test_coarse_unsplit_path_is_caught(self):
        rim = TrigRim(np.zeros(2), 1, np.full(128, 1.2))
        grid = Grid.sample(np.zeros(2), 1.3, (.125, .5, 0.), lambda p: p)
        path = Trace(rim, grid, np.array([]))
        with self.assertRaisesRegex(ValueError, 'missed edge'):
            path.integrate(12, path.crossings(2, 1e-12))

    def test_negative_effect_flips_percent_and_far_sign(self):
        _, _, factor, references, _ = inputs()
        base = references['gap_low']
        def fixed(value):
            return Interval(value, value, value)
        f, b = (float(base[k]) for k in ('facing', 'far'))
        too_much = compare(fixed(f), fixed(b+.1), factor, base)
        self.assertGreater(too_much['back_pct'], 0.)
        self.assertLess(too_much['back'], 0.)
        self.assertEqual(too_much['decision'], 'fail')
        on_edge = b+float(base['effect'])*1.01/factor.value
        edge = compare(fixed(on_edge), fixed(b), factor, base)
        self.assertAlmostEqual(edge['pct'], 1., places=10)
        self.assertEqual(edge['decision'], 'unresolved')
        self.assertEqual(compare(fixed(f), fixed(b), factor, base)['decision'], 'pass')

    def test_charges_reject_failed_independent_estimate(self):
        row = {k: 1. for k in ('net', 'alt_net', 'crossings', 'edges')}
        row['alt_net'] += 2.1e-5
        with self.assertRaisesRegex(ValueError, 'independent net'):
            charges({o: {'fine': row} for o in ('peak', 'line')})
