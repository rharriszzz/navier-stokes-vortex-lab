"""Controls for the known-rim measurement and its decision rule."""
import unittest
from unittest.mock import patch

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_map import TAU, controls, densities, flux, integral
from physics_first.ring_map_check import compare, load_inputs, summarize, SETTINGS
from physics_first.ring_radius import DRIFT


def exact(x):
    return Interval(x, x, x)


class MapTests(unittest.TestCase):
    def setUp(self):
        angle = TAU*np.arange(128)/128
        self.circle = .002*np.column_stack([np.cos(angle), -np.sin(angle)])

    def test_ellipse_both_senses(self):
        rows = controls()
        self.assertEqual(len(rows), 6)
        for row in rows:
            for name in ('net', 'cartesian'):
                self.assertAlmostEqual(row[name], row['expected'], places=7)

    def test_rotation_zero_flux_positive_circulation(self):
        for sign in (1, -1):
            rim = self.circle*[1, sign]
            u = sign*rim[:, ::-1]*[1., -1.]*10
            q, alt, dl = densities(rim, u, sign)
            self.assertLess(np.max(np.abs([q, alt])), 1e-8)
            self.assertAlmostEqual(integral((dl*u).sum(axis=1)), 20*np.pi*.002**2, places=13)

    def test_wrong_order_and_invalid_samples(self):
        for rim, sign in ((self.circle, -1), (self.circle, 0), (self.circle[:-1], 1),
                          (self.circle*0, 1), (self.circle[::-1], 1)):
            with self.assertRaises(ValueError):
                densities(rim, rim, sign)

    def test_translation_cancels_only_in_net(self):
        v = np.tile([.015, 0.], (128, 1))
        a = flux(self.circle, v, 1, True)
        b = flux(self.circle, v+DRIFT[[0, 2]], 1, True)
        for k in ('net', 'alt_net'):
            self.assertAlmostEqual(a[k], b[k], places=9)
        for k in ('inward', 'outward'):
            self.assertAlmostEqual(a[k], 60., places=9)
            self.assertGreater(b[k], 1000.)

    def test_shear_four_arcs(self):
        v = self.circle*[4., -4.]
        row = flux(self.circle, v, 1, True)
        self.assertEqual(row['crossings'], 4)
        self.assertAlmostEqual(row['net'], 0., places=10)
        self.assertAlmostEqual(row['inward'], 32., places=9)
        self.assertAlmostEqual(row['outward'], 32., places=9)

    def test_unresolved_cancellation_ratio(self):
        row = flux(self.circle, self.circle*[4., -4.], 1, True)
        sample = dict.fromkeys(SETTINGS, row)
        _, summary, _ = summarize(dict(peak=sample, line=sample), exact(0.))
        self.assertIsNone(summary['gross_to_net'])
        with self.assertRaisesRegex(ValueError, 'archived flow'):
            summarize(dict(peak=sample, line=sample), exact(.1))

    def test_inputs_and_mismatched_manifest(self):
        cases, levels, factor, fixed = load_inputs()
        self.assertEqual((len(cases), len(levels), len(fixed)), (9, 972, 27))
        self.assertLess(factor.low, factor.value)
        self.assertLess(factor.value, factor.high)
        with patch('pathlib.Path.read_text', return_value=''):
            with self.assertRaisesRegex(ValueError, 'missing inputs'):
                load_inputs()


class DecisionTests(unittest.TestCase):
    def decision(self, error, sensitivity=0.):
        return compare(Interval.around(-10+error, sensitivity), exact(0.), exact(1.),
                       exact(-10.), exact(error), exact(0.))

    def test_threshold_and_margins(self):
        for error in (-.08, .08):
            self.assertEqual(self.decision(error)['decision'], 'pass')
            self.assertEqual(self.decision(2*error)['decision'], 'fail')
            self.assertEqual(self.decision(error, .006)['decision'], 'unresolved')
        self.assertEqual(self.decision(.1)['decision'], 'unresolved')
        self.assertEqual(self.decision(0.)['sign_residual'], 'unresolved')
        self.assertEqual(self.decision(0.)['decision'], 'pass')

    def test_viscous_sign_and_factor(self):
        # The total contrast is -4 and the water contrast is -4.5.
        row = compare(exact(-5.), exact(-.5), exact(1.2), exact(-5.), exact(.2), exact(.5))
        self.assertAlmostEqual(row['residual'], -.4)
        self.assertAlmostEqual(row['pct'], 8.)
        self.assertAlmostEqual(row['omitted'], .6)
        with self.assertRaisesRegex(ValueError, 'signed identity'):
            compare(exact(-5.), exact(-.5), exact(1.2), exact(-5.), exact(.2), exact(-.5))

    def test_quarter_rule_rejects_divisor(self):
        with self.assertRaisesRegex(ValueError, 'unresolved divisor'):
            compare(exact(-4.), exact(0.), exact(1.), Interval(-4., -5., -3.), exact(0.), exact(0.))

    def test_combined_sensitivity_matters(self):
        with self.assertRaisesRegex(ValueError, 'outside sensitivity'):
            compare(exact(-4.), exact(0.), exact(1.), exact(-4.), exact(1e-6), exact(0.))
