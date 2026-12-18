"""R318. The diagnostic must distinguish pressure work and a local heat source."""
from fractions import Fraction as F
import json
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import cell_energy as op, cell_energy_check as check
from physics_first import flux_work
from physics_first.disk_circulation import Edges


class CellEnergyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.terms, cls.cuts, cls.saved = check.inputs()
        cls.results, cls.arrays = check.run()

    def test_input_binding(self):
        with patch.dict(check.INPUTS, {'r317/cuts.json': '0'*64}):
            with self.assertRaisesRegex(ValueError, 'cuts'):
                check.inputs()

    def test_right_face_alone(self):
        # Only one mass flux. Each neighbor owns u²/4, and both dual
        # transfers vanish. The enthalpy terms must cancel independently.
        u, v = np.full((2, 7, 9), F(0))
        u[3, 4] = F(2)
        field = Edges(u, v)
        dr, base, corrected = op.powers(field, F(3), F(1, 2), self.terms)
        old, _, _ = op.transports(field, F(3), self.cuts)
        for k in (base, corrected):
            self.assertFalse(np.any(k))
            raw = op.budget(field, F(1, 2), F(3), F(5, 7), F(101332), dr, k, old)
            self.assertEqual(raw.advected[3, 4], -F(60, 7))
            self.assertEqual(raw.compression[3, 4], -4*101332)
            self.assertEqual(list(raw.residual[3, 4:6]), [-12, 12])
            self.assertEqual(np.count_nonzero(raw.residual), 2)
        self.assertEqual(op.original_rate()[((1, 0),)*3], -F(1, 4))

    def test_density_work_is_necessary(self):
        field = dict((k, e) for k, e, _ in check.prior.fields())['general']
        state = flux_work.rates(field, check.RHO, check.H)
        incomplete = op.share([a*m for a, m in zip(field, state.momentum)])
        complete = op.power(field, state.momentum, state.density)
        self.assertEqual(check.H**2*incomplete.sum(), -F(3, 4))
        self.assertEqual(complete.sum(), 0)

    def test_axial_jump_formula_with_seam(self):
        # v(x) with arbitrary jumps, carried left. No restriction on smoothness.
        v = np.tile(np.array([F(x, 3) for x in (3, -1, 2, 4, -6, 0)]), (4, 1))
        u = np.full_like(v, F(-2))
        field = Edges(u, v)
        dr, k, _ = op.powers(field, check.RHO, check.H, self.terms)
        flux, match, _ = op.transports(field, check.RHO, self.cuts)
        jump = np.roll(v, -1, 1)-v
        excess = check.RHO*u*jump**2/4
        self.assertFalse(np.any(dr))
        np.testing.assert_array_equal(flux.x-match.x, excess)
        np.testing.assert_array_equal(op.incoming(flux, check.H)-k,
                                      (np.roll(excess, 1, 1)-excess)/check.H)

    def test_column_offsets(self):
        self.assertEqual(self.results['column']['R301'], [0, -F(1, 4), 0, F(1, 4), 0])
        self.assertEqual(self.results['column']['R301_plus_Q'],
                         [-F(1, 48), -F(1, 3), 0, F(1, 3), F(1, 48)])

    def test_coefficients_and_controls(self):
        for rule, count in zip(check.RULES, (44, 300)):
            row = self.results['coefficients'][rule]
            self.assertEqual((row['residual'], row['matched']), (count, 0))
            self.assertEqual(row['right_face_cube'], -F(1, 4))

    def test_mismatched_transfers(self):
        for q, cuts in ((self.terms, {}), ({}, self.cuts)):
            with self.assertRaisesRegex(ValueError, 'incompatible'):
                op.residuals(q, cuts)

    def test_damaged_cut(self):
        row = self.cuts['kx'].copy()
        row.pop(next(iter(row)))
        with self.assertRaisesRegex(ValueError, 'incompatible'):
            op.residuals(self.terms, dict(self.cuts, kx=row))

    def test_zero_divergence_can_conceal_different_cuts(self):
        self.assertEqual(check.closed_loop(), 4)
        row = self.results['exact']['stream']['R301']
        self.assertTrue(any(row['boundary']['sides']))
        self.assertEqual((row['min'], row['max']), (0, 0))
        self.assertEqual(self.results['exact']['stream']['R301_plus_Q']['region']['residual'],
                         -F(1, 8))

    def test_signed_seam_and_reflection(self):
        fields = self.results['exact']
        for rule, amount in zip(check.RULES, (F(2156, 1125), F(8417, 4500))):
            self.assertEqual(fields['periodic_3x2'][rule]['region']['residual'], amount)
            for name in ('pair', 'stream', 'general'):
                for key in ('min', 'max', 'positive', 'negative'):
                    self.assertEqual(fields[name][rule][key], fields[name+'_reflected'][rule][key])

    def test_no_artificial_power_with_matching(self):
        for rule in check.RULES:
            fields = self.results['exact'].values()
            self.assertEqual(sum(row[rule]['cells'] for row in fields), 1259)
            for row in fields:
                self.assertEqual(row[rule]['matched_max'], 0)
                self.assertEqual(row[rule]['net'], 0)
            self.assertEqual(self.results['exact']['constant'][rule]['positive'], 0)

    def test_moments_reject_inconsistent_rate(self):
        right, left = ((1, 0),)*3, ((-1, 0),)*3
        with self.assertRaisesRegex(ValueError, 'even'):
            op.leading({right: F(1)})
        with self.assertRaisesRegex(ValueError, 'first'):
            op.leading({right: F(1), left: F(-1)})

    def test_invalid_sample(self):
        field = Edges(*np.zeros((2, 3, 4)))
        with self.assertRaisesRegex(ValueError, 'off face'):
            op.evaluate(field, {((2, 0),): F(1)})

    def test_bad_reference(self):
        for value in (np.nan, np.inf, 3.e-9):
            with self.assertRaises(ValueError):
                check.gap(value, 0.)

    def test_smooth_signed_fields(self):
        for data in self.results['waves']:
            for rule in check.RULES:
                row = data[rule]
                a = self.arrays[f"{rule}_{data['n']}"]
                self.assertLess(row['min'], 0)
                self.assertGreater(row['max'], 0)
                self.assertLess(row['matched_max'], 2.e-9)
                # (2,1) and (-1,3) both advance by odd multiples of pi in y.
                np.testing.assert_allclose(a, -np.roll(a, len(a)//2, 0), atol=2.e-9)
                self.assertAlmostEqual(np.linalg.norm(a)/len(a), row['source']['rms'])

    def test_saved_evidence(self):
        folder = check.ROOT/'r318'
        saved = json.loads((folder/'controls.json').read_text())
        for key in ('column', 'coefficients'):
            self.assertEqual(saved[key], json.loads(json.dumps(self.results[key], default=str)))
        with np.load(folder/'sources.npz') as fields:
            self.assertEqual(set(fields.files), set(self.arrays))
            for key, a in self.arrays.items():
                np.testing.assert_allclose(a, fields[key], rtol=0, atol=2.e-9)


if __name__ == '__main__':
    unittest.main()
