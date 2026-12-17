"""R302 checks of individual signed transfers, local deposits and shear errors."""
from fractions import Fraction as F
import importlib.util
import json
import unittest
from unittest.mock import patch

import numpy as np

from physics_first.disk_circulation import Edges
from physics_first.tilted_shear_check import samples


@unittest.skipUnless(importlib.util.find_spec('CoolProp'), 'requires R294 environment')
class TransferTest(unittest.TestCase):
    def setUp(self):
        from physics_first import flux_work
        self.op = flux_work
        rng = np.random.default_rng(302)
        self.e = Edges(*(rng.integers(-8, 9, size=(5, 7))*F(1, 7) for _ in range(2)))
        self.h, self.rho = F(2, 9), F(5, 3)

    def test_each_crossing_and_endpoint_deposit_including_seams(self):
        # Loop over links, depositing directly on the two endpoints. Separately
        # tally each link on every cut it crosses, including the wrapped cuts.
        e, h, rho = self.e, self.h, self.rho
        shape = e.x.shape
        weight = F(-1, 6)
        self.assertEqual(self.op.TWO_INTERVAL, weight)
        state = self.op.rates(e, rho, h, weight=weight)

        def shift(cell, direction, step=1):
            y, x = cell
            return (y, (x+step) % shape[1]) if direction == 0 else ((y+step) % shape[0], x)

        for i, u in enumerate(e):
            deposits = np.full((3, *shape), F(0))
            for j, v in enumerate(e):
                cuts = np.full((3, *shape), F(0))
                f = np.empty(shape, dtype=object)
                for k in np.ndindex(shape):
                    f[k] = rho*(v[k]+v[shift(k, i)])/2
                for k in np.ndindex(shape):
                    left, right = shift(k, j, -1), shift(k, j)
                    short = f[k] + (f[left]+2*f[k]+f[right])/12
                    long = -(f[k]+f[right])/12
                    for distance, q in ((1, short), (2, long)):
                        end = shift(k, j, distance)
                        l, r = u[k], u[end]
                        for n, value in enumerate((q, q*(l+r)/2, q*l*r/2)):
                            deposits[n][k] -= value/h
                            deposits[n][end] += value/h
                            for step in range(distance):
                                cuts[n][shift(k, j, step)] += value
                np.testing.assert_array_equal(cuts[0], f)
                actual = self.op.crossing(f, u, 1-j, weight)
                np.testing.assert_array_equal(actual, cuts)
            dr, dm, dk = deposits
            np.testing.assert_array_equal(state.face_density[i], dr)
            np.testing.assert_array_equal(state.momentum[i], dm)
            np.testing.assert_array_equal(u*dm-u*u*dr/2, dk)
            self.assertEqual((dr.sum(), dm.sum(), dk.sum()), (0, 0, 0))

    def test_redistribution_changes_momentum_but_preserves_mass_and_work(self):
        e, h, rho = self.e, self.h, self.rho
        baseline = self.op.rates(e, rho, h)
        p = np.arange(e.x.size).reshape(e.x.shape)*F(1, 17)
        expected = -h*h*np.sum(p*baseline.density)/rho
        self.assertNotEqual(expected, 0)
        for weight in (self.op.TWO_INTERVAL, F(3, 11)):
            state = self.op.rates(e, rho, h, weight=weight)
            np.testing.assert_array_equal(state.density, baseline.density)
            np.testing.assert_array_equal(state.face_density, baseline.face_density)
            self.assertGreater(abs(state.momentum.x-baseline.momentum.x).max(), 0)
            self.assertEqual(self.op.power(e, state, h)['net'], 0)
            full = self.op.rates(e, rho, h, p, weight=weight)
            self.assertEqual(self.op.power(e, full, h)['net'], expected)

    def test_constant_flux_reduces_to_fourth_order_centered_difference(self):
        # With constant unit flux, the endpoint velocity averages give the
        # independent five-point first derivative on an arbitrary row.
        u = self.e.x
        flux = self.op.crossing(np.full_like(u, F(1)), u, 1, self.op.TWO_INTERVAL)
        derivative = flux.momentum - np.roll(flux.momentum, 1, 1)
        expected = (np.roll(u, 2, 1) - 8*np.roll(u, 1, 1)
                    + 8*np.roll(u, -1, 1) - np.roll(u, -2, 1))/12
        np.testing.assert_array_equal(derivative, expected)


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'requires water control environment')
class ComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import flux_work_check
        cls.driver = flux_work_check

    def test_exact_single_sine_symbol_at_native_phases(self):
        # For one sine, reduce the flux product to its second harmonic
        # analytically, using sum(U_j sin d_j) = 0. See TWO_INTERVAL.md.
        n = 67
        d = self.driver
        for mode in ((3, 4), (-3, 4), (4, 3), (1, -2), (2, 2), (0, 5)):
            phase, edge, e = samples(n, mode, 0.)
            acc = d.rates(e, 1., 1/n, weight=d.TWO_INTERVAL).acceleration
            angles = np.pi*np.array(mode)/n
            s = np.sin(angles)
            a, b = np.array(mode)/np.hypot(*mode)
            velocity = np.array([-b, a])*np.sinc(angles[::-1]/np.pi)
            factor = (2*n/3)*np.dot(velocity, 7*s**5 - 4*s**7)
            x, y = factor*velocity*np.cos(angles)
            for actual, amplitude, theta in zip(acc, (x, y), edge):
                np.testing.assert_allclose(actual, amplitude*np.sin(2*theta), atol=2e-13, rtol=0)
            curl = 2*n*np.dot(np.sin(2*angles), (y, -x))
            expected = curl*np.cos(2*(phase+angles.sum()))
            np.testing.assert_allclose(d.grid.curl(acc, 1/n), expected, atol=4e-11, rtol=0)

    def test_mixture_signed_harmonics_and_refinement(self):
        d = self.driver
        coarse, fine = (d.shear_level(n, 1/3, weight=d.TWO_INTERVAL) for n in (128, 256))
        for field in ('rms', 'curl_rms'):
            self.assertGreater(coarse[field]/fine[field], 15)
        self.assertLess(fine['corrected_scaled'], 1e-13)
        self.assertLess(fine['x_sin'][2], 0)
        self.assertGreater(fine['y_sin'][2], 0)
        for k, (x, y, curl) in enumerate(zip(fine['x_sin'], fine['y_sin'], fine['curl_cos']), 1):
            sx, sy = 512*np.sin(np.pi*k*np.array([3, 4])/256)
            self.assertAlmostEqual(curl, sx*y-sy*x, delta=1e-12)

    def test_frozen_probe_checks_both_signs_against_scalar_energy(self):
        d = self.driver
        archived = json.loads(d.ARCHIVE.read_text())['probes']
        for record in archived[:2]:
            probe = d.probe(record, d.TWO_INTERVAL)
            for pair in probe['pairs']:
                self.assertLess(pair['plus']['momentum']*pair['minus']['momentum'], 0)
                for side in ('plus', 'minus'):
                    state = pair[side]
                    self.assertGreater(state['positive_bound'], 0.)
                    self.assertLess(abs(state['net']), 1e-13)
                    self.assertLess(state['derivative_error'], 1e-12)
                    self.assertLess(state['corrected_scaled'], 1e-13)

    def test_failed_local_power_stops_before_shear(self):
        d = self.driver
        failure = dict(relative={'local_power_0': 1e-13})
        with patch.object(d, 'periodic', return_value=failure), patch.object(d, 'shear_level') as wave:
            result = d.run(d.TWO_INTERVAL)
            self.assertFalse(result['gates']['periodic'])
            self.assertEqual(result['stop'], 'failed prerequisite')
            wave.assert_not_called()


if __name__ == '__main__':
    unittest.main()
