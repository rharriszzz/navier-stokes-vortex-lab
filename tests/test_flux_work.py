"""Exact transport identities and signed wave checks for scientific R301."""
from fractions import Fraction as F
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import disk_circulation as old
from physics_first.disk_circulation import Edges
from physics_first.tilted_shear_check import samples

EVIDENCE = Path(__file__).resolve().parents[1]/'docs/physics-first'


@unittest.skipUnless(importlib.util.find_spec('CoolProp'), 'requires R294 environment')
class TransportTest(unittest.TestCase):
    def setUp(self):
        from physics_first import flux_work
        self.op = flux_work
        rng = np.random.default_rng(3017)
        self.e = Edges(*(rng.integers(-8, 9, size=(5, 7))*F(1, 7) for _ in range(2)))
        self.h, self.rho = F(2, 9), F(5, 3)

    def test_exact_equivalence_with_finite_r297_including_seams(self):
        # Supply periodic neighbors to the original finite incidence matrices.
        u, v = self.e
        halo = Edges(np.pad(u, ((1, 2), (1, 1)), mode='wrap'),
                     np.pad(v, ((1, 1), (1, 2)), mode='wrap'))
        _, adv, _ = old.forces(halo, np.zeros((8, 10)), self.h, 0)
        result = self.op.rates(self.e, self.rho, self.h)
        self.assertGreater(abs(result.density).max(), 1)
        np.testing.assert_array_equal(result.acceleration.x, adv.x[1:-2, 1:-1])
        np.testing.assert_array_equal(result.acceleration.y, adv.y[1:-1, 1:-2])
        for velocity, dr, dm, acc in zip(self.e, result.face_density,
                                         result.momentum, result.acceleration):
            correction = dm/self.rho - acc
            np.testing.assert_array_equal(correction, velocity*dr/self.rho)
            self.assertGreater(abs(correction).max(), 0)

    def test_deposit_interface_fluxes_on_rectangular_grid(self):
        e, h, rho = self.e, self.h, self.rho
        ny, nx = e.x.shape

        def neighbor(idx, axis):
            j, i = idx
            return (j, (i+1)%nx) if axis == 0 else ((j+1)%ny, i)

        state = self.op.rates(e, rho, h)
        for i in range(2):
            dr, dm, dk = (np.full((ny, nx), F(0)) for _ in range(3))
            for cell in np.ndindex(ny, nx):
                for j in range(2):
                    other = neighbor(cell, j)
                    mass = rho*(e[j][cell]+e[j][neighbor(cell, i)])/2
                    l, r = e[i][cell], e[i][other]
                    for dest, q in [(dr, mass), (dm, mass*(l+r)/2), (dk, mass*l*r/2)]:
                        dest[cell] -= q/h
                        dest[other] += q/h
            np.testing.assert_array_equal(state.face_density[i], dr)
            np.testing.assert_array_equal(state.momentum[i], dm)
            np.testing.assert_array_equal(e[i]*dm-e[i]**2*dr/2, dk)
            self.assertEqual((dr.sum(), dm.sum(), dk.sum()), (0, 0, 0))
        balance = self.op.power(e, state, h)
        self.assertNotEqual(balance['momentum'], 0)
        self.assertEqual(balance['net'], 0)

    def test_exact_pressure_work_and_sign(self):
        e, h, rho = self.e, self.h, self.rho
        p = np.arange(e.x.size).reshape(e.x.shape)*F(1, 17)
        state = self.op.rates(e, rho, h, p)
        expected = -h*h*np.sum(p*state.density)/rho
        self.assertNotEqual(expected, 0)
        self.assertEqual(self.op.power(e, state, h)['net'], expected)

    def test_single_sine_error_at_face_and_corner_phases(self):
        n = 67
        for mode in [(3, 4), (-3, 4), (4, 3), (2, 2), (0, 5)]:
            k = 2*np.pi*np.hypot(*mode)
            a, b = np.array(mode)/np.hypot(*mode)
            scale = k*(k/n)**2*a*b*(b*b-a*a)/4
            phase, edge, _ = samples(n, mode, 0.)
            acc, curl = self.op.leading_error(n, mode, 0.)
            for actual, t, theta in zip(acc, (-b, a), edge):
                np.testing.assert_allclose(actual, scale*t*np.sin(2*theta), atol=1e-14)
            expected = 2*k*scale*np.cos(2*phase + k*(a+b)/n)
            np.testing.assert_allclose(curl, expected, atol=1e-13)


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'requires water control environment')
class FluxComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import flux_work_check
        cls.driver = flux_work_check

    def test_signed_error_under_refinement_and_archived_sine(self):
        archive = json.loads((EVIDENCE/'r298/controls.json').read_text())
        for amp in (0., 1/3):
            coarse, fine = [self.driver.shear_level(n, amp) for n in (128, 256)]
            for field in ('vector_residual', 'curl_residual'):
                self.assertGreater(coarse[field]/fine[field], 15)
            self.assertLess(fine['R297_max'], 2e-13)
            for j, (x, y, curl) in enumerate(zip(fine['x_sin'], fine['y_sin'], fine['curl_cos'])):
                sx, sy = 512*np.sin(np.pi*(j+1)*np.array([3, 4])/256)
                self.assertAlmostEqual(curl, sx*y-sy*x, delta=1e-12)
            if amp == 0.:
                ref = archive['waves']['oblique']['levels'][-2]['R297']
                self.assertAlmostEqual(fine['rms'], ref['vector_rms'], delta=1e-13)
                self.assertAlmostEqual(fine['curl_rms'], ref['curl_rms'], delta=1e-12)

    def test_perturbed_energy_and_guard(self):
        d = self.driver
        ref = json.loads(d.ARCHIVE.read_text())['probes'][0]
        probe = d.probe(ref)
        for row in probe['pairs']:
            for side in ('plus', 'minus'):
                state = row[side]
                self.assertGreater(abs(state['momentum']), .001)
                self.assertLess(abs(state['net']), 1e-13)
                self.assertLess(state['derivative_error'], 1e-12)
                self.assertGreater(state['positive_bound'], 0.)
            self.assertGreater(row['R300_slope'], 1.)
        _, _, e = samples(32, (3, 4), 0.)
        bad = d.rates(e, 1., 1/32)._replace(density=np.full(e.x.shape, -128.))
        with self.assertRaisesRegex(ValueError, 'Density'):
            d.differentiate(e, bad, 1/32)
        with self.assertRaisesRegex(ValueError, 'reproduce'):
            d.probe(dict(ref, probe={'eta': 0.}))

    def test_failed_reference_stops_before_waves(self):
        d = self.driver
        with patch.object(d, 'compare_water', return_value=dict(pressure_max=0., flux_errors=[.1])), \
                patch.object(d, 'periodic') as work, patch.object(d, 'shear_level') as wave:
            result = d.run()
            self.assertFalse(result['gates']['R294'])
            self.assertEqual(result['stop'], 'failed prerequisite')
            work.assert_not_called()
            wave.assert_not_called()


if __name__ == '__main__':
    unittest.main()
