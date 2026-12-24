"""Controls for shared axes, phase periodicity and the interaction comparison."""
import unittest

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_phase import (AxisCuts, CubicGrid, H, OFFSETS, ORIGINAL, PHASES,
                                      interaction, reindex)
from physics_first.ring_grid import CartesianRim, TrigRim


class PhaseTests(unittest.TestCase):
    def test_translation_family(self):
        self.assertEqual(len(set(PHASES)), 64)
        self.assertEqual(len(set(ORIGINAL) & set(PHASES)), 4)
        self.assertEqual(min(OFFSETS), 0.)
        self.assertEqual(max(OFFSETS), .875)
        self.assertEqual(H, .5)

    def test_shifted_indices_and_cached_roots(self):
        center = np.array([-4.05, -7.46])
        curves = [TrigRim(center, 1, np.full(128, 1.615)),
                  CartesianRim(center, -1, np.full(512, 1.634))]
        cuts = AxisCuts()
        def field(p):
            return np.sin(p)*p**2
        for phase in ((.125, .625), (.125, .5), (.25, .625), (.25, .5)):
            g = CubicGrid.sample(center, 1.75, (H, *phase), field)
            a = np.linspace(0., 6., 43)
            self.assertLess(reindex(g, phase, field, curves[0].path(a)[0]), 1e-12)
            for curve in curves:
                cached = cuts.get(curve, g.axes)
                np.testing.assert_array_equal(cached, curve.edges(g.axes))
        self.assertEqual(len(cuts.cache), 8)
        with self.assertRaisesRegex(ValueError, 'integer phase period'):
            reindex(g, (0., 0.), field, np.array([center]))

    def test_mixed_shift_and_charges(self):
        e = Interval(-10., -10., -10.)
        for mixed in (0., -.25):
            f = {(p, q): Interval.around(-1.+2*p+3*q+mixed*p*q, .0001) for p, q in PHASES}
            row = interaction(f, (.5, .25), e)
            self.assertAlmostEqual(row['interaction'], mixed/8)
            self.assertAlmostEqual(row['interaction_pct'], -10*mixed/8)
            self.assertAlmostEqual(row['error_interaction'], .0004)
            self.assertEqual(row['sign_interaction_pct'], 'positive' if mixed else 'unresolved')
            anchor = interaction(f, (.5, 0.), e)
            self.assertAlmostEqual(anchor['error_interaction'], .0004)
