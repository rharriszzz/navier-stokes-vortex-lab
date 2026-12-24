"""Independent checks of the circular sums and envelopes for R358."""
import unittest

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_grid import TAU, TrigRim
from physics_first.ring_mixed import Patch, mode_values
from physics_first.ring_offsets import (ANGLES, PHASES, assign, charges, expand, periodic_samples,
                                        response, split)
from physics_first.ring_offsets_check import controls, enclose, fixed, maximum


class OffsetTests(unittest.TestCase):
    def test_exact_spectrum_and_periodicity(self):
        theta = TAU*np.arange(64)/64
        v = np.cos(6*theta)+.67*np.sin(4*theta)
        f = np.fft.rfft(v)[:7]/64
        for half in (False, True):
            # Form the reference in extended precision, avoiding cancellation
            # between independent roundoff errors in the two angle meshes.
            t = 2*np.arccos(np.longdouble(-1))*(np.arange(80, dtype=np.longdouble)+half/2)/80
            ref = np.cos(6*t)+np.longdouble('.67')*np.sin(4*t)
            def direct(k):
                return TAU*((k*(np.arange(80)+half/2)+40) % 80-40)/80
            for y in (periodic_samples(f, 80, half), np.cos(direct(6))+.67*np.sin(direct(4))):
                np.testing.assert_allclose(y, ref, atol=1e-14, rtol=0.)
        with self.assertRaisesRegex(ValueError, 'undersampled'):
            periodic_samples(f, 12)

    def test_periodic_mass_split(self):
        loc = np.array([-.01, .002, 1., 1.875, 11.9375])
        f = np.array([[3., -2., 7., -4., 1.], [1., 2., 3., 4., 5.]])
        samples = assign(loc, f, 8)
        np.testing.assert_allclose(samples.sum(axis=1), f.sum(axis=1), rtol=0., atol=1e-13)
        np.testing.assert_allclose(samples, assign(loc+2, f, 8), rtol=0., atol=1e-13)
        self.assertAlmostEqual(samples[1, -1], .08+4+2.5)

    def test_staggered_circle_and_polynomials(self):
        rows = controls()['polynomial']
        self.assertEqual(len(rows), 4)
        for r in rows:
            self.assertLess(r['zero'], 1e-11)
            self.assertLess(r['discrepancy'], r['total'])
            self.assertGreater(r['maximum']-r['minimum'], .0001)

    def test_direct_correlation(self):
        p = np.array([.355, -.612])
        patch = Patch.sample(p, 10, lambda v: np.sin(v)+v[:, ::-1]**4)
        curve = TrigRim(p, 1, np.full(32, 1.2))
        s = expand(patch, curve, 1)
        n = 512
        f = periodic_samples(s.modes, ANGLES)
        position = periodic_samples(s.position, ANGLES)
        binned = assign(position, f, n)
        y = response(s, angles=ANGLES, phases=n)
        charge = charges(patch, curve, s, angles=ANGLES, phases=n)
        for j in (0, 7, 129, 314, n-1):
            kernel = mode_values(((np.arange(n)-j) % n)/n, patch.n)[:, 4:].T
            self.assertAlmostEqual(y[j], TAU/ANGLES*np.sum(binned*kernel), places=13)
            self.assertLess(abs(y[j]-split(patch, curve, 1, j/n, 12)), charge['total']-charge['between'])
            self.assertLess(abs(y[j]-split(patch, curve, 1, (j+.5)/n, 12)), charge['total'])

    def test_insufficient_resolution(self):
        c = np.zeros(2)
        curve = TrigRim(c, -1, np.full(128, 1.33))
        patch = Patch.sample(c, 32, lambda p: p)
        with self.assertRaisesRegex(ValueError, 'alias'):
            expand(patch, curve, 0, count=4096)
        other = expand(patch, curve, 0)
        self.assertEqual(other.degree, 4095)
        self.assertLess(abs(response(other, phases=PHASES)).max(), 1e-12)

    def test_sign_independent_decision(self):
        low = Interval(.4, .3, .51)
        high = Interval(.46, .41, .5)
        self.assertEqual(maximum(low, high), Interval(.46, .41, .51))
        base = fixed(.9).columns('pct')
        x = (fixed(-.01), fixed(.02), fixed(.01))
        self.assertEqual(enclose(base, x, x, fixed(.01))['decision'], 'sufficient')
        for uncertainty in (fixed(.2), Interval.around(.03, .01)):
            self.assertEqual(enclose(base, x, x, uncertainty)['decision'], 'inconclusive')
