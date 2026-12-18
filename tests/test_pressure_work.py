"""R319. Pressure work must be local even when unequal masses cross a seam."""
from fractions import Fraction as F
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import pressure_work as op, pressure_work_check as check
from physics_first.disk_circulation import Edges


class PressureWorkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.states = dict(check.exact_states())
        cls.data, cls.fields = check.run()

    def test_binding(self):
        with patch.dict(check.INPUTS, {'r318/sources.npz': '0'*64}):
            with self.assertRaisesRegex(ValueError, 'sources'):
                check.inputs()

    def test_two_density_coefficients(self):
        self.assertEqual(check.coefficients(), [[-F(1, 4), F(1, 4)], [F(1, 4), -F(1, 4)]])

    def test_translation_through_seam(self):
        b = op.balance(self.states['column'])
        old, split = b.residuals()
        self.assertFalse(np.any(b.compression) or np.any(b.advection) or np.any(split))
        self.assertTrue(np.any(b.density_rate))
        # At unit x speed K is linear in *face* density. Each adjacent face
        # contributes a quarter of its mass, including the periodic seam.
        dr = b.density_rate
        exact = (np.roll(dr, 1, 1)+2*dr+np.roll(dr, -1, 1))/8
        np.testing.assert_array_equal(b.kinetic, exact)
        np.testing.assert_array_equal(dr[0], [0, F(1, 2), 0, 0, 0, 0, -F(1, 2)])
        self.assertEqual(exact[0, 2], F(1, 16))
        self.assertFalse(np.array_equal(exact, dr/2))
        expected = [0, F(1, 8), 0, 0, 0, 0, -F(1, 8)]
        self.assertEqual(self.data['exact']['column']['row_over_p0'], expected)
        np.testing.assert_array_equal(old/check.P0, np.tile(expected, (3, 1)))

    def test_kinetic_storage_linear_response(self):
        # Apply the solver's kinetic storage map to a density perturbation
        # about a positive uniform base. The velocity stays exactly one.
        b = op.balance(self.states['column'])
        r = b.density_rate.astype(float)
        mx = 2+check.solver.forward_mean(r, 1)
        state = (r, mx, np.zeros_like(r), None)
        u, v, k = check.solver.kinetic(SimpleNamespace(rho=2.), state)
        self.assertTrue(np.all(u == 1) and np.all(v == 0))
        np.testing.assert_array_equal(k-1, b.kinetic.astype(float))

    def test_alternating_density_can_hide_a_flux_difference(self):
        one = np.full((3, 6), F(1))
        r = one.copy()
        r[:, ::2] = F(2)
        state = op.State(r, 0*one, check.P0*one, Edges(one, 0*one), F(1))
        np.testing.assert_array_equal(check.excess(state).x, check.P0*one/8)
        self.assertFalse(np.any(op.balance(state).residuals()))

    def test_zero_gradient_is_not_sufficient(self):
        s = self.states['uniform_pressure']
        self.assertEqual(np.ptp(s.pressure), 0)
        self.assertTrue(np.any(op.balance(s).residuals()[0]))
        for key in ('uniform_density', 'constant_ratio'):
            a = self.states[key]
            self.assertGreater(np.ptp(a.pressure), 0)
            self.assertFalse(np.any(op.balance(a).residuals()))

    def test_negative_pressure_gradient_and_absolute_compression(self):
        # Only the right face of (0,0) moves. Pressure jumps by 4 there.
        w = np.full((3, 4), F(0))
        w[0, 0] = F(2)
        p = np.full_like(w, F(9))
        p[0, 1] += 4
        state = op.State(np.full_like(w, F(3)), w*0, p, Edges(w, w*0), F(1, 2))
        b = op.balance(state)
        self.assertEqual(b.momentum_rate.x[0, 0], -8)
        self.assertEqual(list(b.kinetic[0, :2]), [-8, -8])
        self.assertEqual(list(b.compression[0, :2]), [-36, 52])
        self.assertFalse(np.any(b.residuals()))
        off = op.balance(state._replace(pressure=p-8))
        np.testing.assert_array_equal(b.kinetic, off.kinetic)
        self.assertEqual(b.compression[0, 0]-off.compression[0, 0], -32)

    def test_mass_work_and_dual_continuity(self):
        a = self.states['divergent']
        b = op.balance(a)
        incomplete = op.share([w*dm for w, dm in zip(a.velocity, b.momentum_rate)])
        self.assertTrue(np.any(incomplete != b.kinetic))
        self.assertFalse(np.any(b.dual_error))
        np.testing.assert_array_equal(b.advective_power, check.receipts(b.kinetic_flux, a.h))

    def test_constant_reference_shift(self):
        a = self.states['divergent']
        b = op.balance(a)
        c = op.balance(a._replace(shifted=a.shifted+F(7, 3)))
        np.testing.assert_array_equal(c.advection-b.advection, F(7, 3)*b.density_rate)
        np.testing.assert_array_equal(b.residuals(), c.residuals())

    def test_changing_the_reference_transport(self):
        # For constant shifted enthalpy the old residual is zero relative to
        # w B(rho s), even though it is nonzero relative to m B(s).
        a = self.states['column']
        a = a._replace(shifted=F(2)-a.pressure/a.density)
        b = op.balance(a)
        alt = Edges(*(w*r for w, r in zip(a.velocity, op.face_means(a.density*a.shifted))))
        change = check.receipts(alt, a.h)-b.advection
        self.assertTrue(np.any(change))
        np.testing.assert_array_equal(b.residuals()[0], change)
        np.testing.assert_array_equal(b.residuals()[1], change*0)

    def test_signed_region_and_globals(self):
        rows = self.data['exact']
        for row in rows.values():
            self.assertEqual(row['net'], 0)
            self.assertEqual(row['kinetic'], -row['compression'])
            self.assertEqual(row['split_peak'], 0)
        self.assertNotEqual(rows['divergent']['seam']['net'], 0)
        self.assertNotEqual(rows['divergent']['compression'], 0)
        self.assertEqual(rows['column']['seam']['net'], -F(check.P0, 4))

    def test_axis_exchange(self):
        a = self.states['divergent']
        transposed = op.State(a.density.T, a.shifted.T, a.pressure.T,
                              Edges(a.velocity.y.T, a.velocity.x.T), a.h)
        b, c = op.balance(a), op.balance(transposed)
        for f, g in zip(b.residuals(), c.residuals()):
            np.testing.assert_array_equal(f.T, g)

    def test_invalid_inputs(self):
        a = check.smooth('translation', 8)
        for bad in (a._replace(density=-a.density), a._replace(density=a.density*0),
                    a._replace(h=0.), a._replace(shifted=a.shifted[1:]),
                    a._replace(pressure=np.full_like(a.pressure, np.nan))):
            with self.assertRaises(ValueError):
                op.balance(bad)

    def test_damaged_pressure_path(self):
        a = self.states['divergent']
        b = op.balance(a)
        with self.assertRaisesRegex(ValueError, 'independent check'):
            check.production(a, b._replace(kinetic=b.kinetic+1))

    def test_smooth_controls(self):
        for name, rows in self.data['smooth'].items():
            for row in rows:
                source = self.fields[f"{name}_{row['n']}_source"]
                self.assertLess(source.min(), 0.)
                self.assertGreater(source.max(), 0.)
                self.assertAlmostEqual(float(np.mean(source**2)**.5), row['source']['rms'])
                self.assertLess(row['split']['peak'], 1.e-9)
                self.assertLess(row['reference_gap'], 1.e-9)
                if name == 'translation':
                    self.assertEqual(row['means']['compression'], 0.)
                else:
                    h = 2*np.pi/row['n']
                    self.assertAlmostEqual(row['means']['kinetic'], np.sin(h/2)/(8*h))

    def test_saved_results(self):
        folder = check.ROOT/'r319'
        saved = json.loads((folder/'controls.json').read_text())
        self.assertEqual(saved['exact'], json.loads(json.dumps(self.data['exact'], default=str)))
        with np.load(folder/'sources.npz') as archive:
            self.assertEqual(set(archive.files), set(self.fields))
            for key, a in self.fields.items():
                np.testing.assert_allclose(a, archive[key], rtol=0, atol=1.e-9)


if __name__ == '__main__':
    unittest.main()
