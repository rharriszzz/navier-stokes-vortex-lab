"""Analytic release, zeros, orientation and uncertainty guards for R344."""
import unittest

import numpy as np

from physics_first.ring_exchange import FLOOR, TAU, FourierRim, cubic_split, root_shift
from physics_first.ring_exchange_check import SETTINGS, controls, decide, envelope, inputs


class ExchangeTests(unittest.TestCase):
    def setUp(self):
        self.angles = np.arange(128)*TAU/128

    def test_manifest_and_budget_alignment(self):
        budgets, refs = inputs()
        for (mm, paired, f, origin, label), row in budgets.items():
            self.assertIn(label, SETTINGS)
            self.assertGreater(row['condition'], .1)
            if origin == 'peak' and label == 'fine':
                ref = refs[mm, 'pair' if paired else 'isolated', f]
                self.assertEqual(row['level_rate_s2'], float(ref['level_rate_s2']))

    def test_gaussian_drift_and_known_arcs(self):
        results = controls()
        for row in results['gaussian']:
            self.assertEqual(row['count'], 0)
            self.assertEqual(row['exit'], 0.)
            self.assertLess(row['drift_speed'], 1e-6)
            self.assertAlmostEqual(row['entry'], row['exact_entry'], places=9)
        self.assertAlmostEqual(results['waves'][0]['exit'], 6., places=12)

    def test_direction_and_wrap(self):
        for shift in (0., .01, -.01, np.pi/3):
            q = 2*np.sin(self.angles+shift)
            main = FourierRim(q).split()
            self.assertAlmostEqual(main.entry, 4., places=12)
            self.assertAlmostEqual(main.exit, 4., places=12)
            self.assertEqual(len(main.roots), 2)
            self.assertLess(root_shift(main, cubic_split(q)), 1e-7)
            np.testing.assert_allclose(main.slopes, 2*np.cos(main.roots+shift), atol=1e-12)

    def test_exact_primitive_and_nyquist(self):
        t = self.angles
        wave = FourierRim(1+.3*np.cos(64*t)+.4*np.sin(3*t))
        probes = t+.015
        np.testing.assert_allclose(wave.evaluate(probes, 1),
                                   -19.2*np.sin(64*probes)+1.2*np.cos(3*probes), atol=1e-11)
        self.assertAlmostEqual(wave.split().entry, TAU, places=12)
        self.assertEqual(wave.split().exit, 0.)

    def test_reject_ambiguous_or_degenerate(self):
        for q in (np.zeros(128), np.full(128, np.nan), 1-np.cos(self.angles-.28),
                  np.sin(self.angles)*1e-5, np.cos(self.angles)-np.cos(.003)):
            with self.assertRaises(ValueError):
                FourierRim(q).split()
        with self.assertRaises(ValueError):
            FourierRim(self.angles).split(32)
        with self.assertRaises(ValueError):
            root_shift(cubic_split(np.sin(self.angles)), cubic_split(np.ones(128)))

    def test_noncompensating_changes(self):
        baseline = dict(entry=1., alt_entry=1., zero_entry=.00001, drift_entry=0., coarea=2.)
        rows = {key: baseline.copy() for key in SETTINGS}
        rows['source_256']['entry'] += FLOOR/2
        rows['divisor_64']['alt_entry'] -= FLOOR/2
        values = envelope(rows, 'entry', .001)
        self.assertAlmostEqual(values['subtotal'], 2*FLOOR+.00001+.002)
        rows['angular_64']['entry'] += 2*FLOOR
        with self.assertRaises(ValueError):
            envelope(rows, 'entry', .001)

    def test_difference_carries_both_errors(self):
        example = dict(entry=8., exit=7., water=-2., error_entry=.125, error_exit=.125,
                       error_water=.1)
        row = decide(example, dict(area_rate_mm2_s=-1, error_area_rate_mm2_s=.1))
        self.assertEqual(row['sign_net'], 'unresolved')
        self.assertEqual(row['sign_residual'], 'unresolved')
        self.assertAlmostEqual(row['error_residual'], .45)
