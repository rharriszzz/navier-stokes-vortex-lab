"""R321 tests of the thermodynamic sum, exact controls and water evidence."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import itertools
import json
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import isobar_budget_check as check
from physics_first.isobar_budget import constraint, sensitivity
from physics_first.water_translation import Isobar, evaluate


class Polynomial(unittest.TestCase):
    def setUp(self):
        self.cubic = check.polynomial(3)
        self.rho, self.q, self.pe = self.cubic.rho, self.cubic.slope, self.cubic.pe
        self.c = constraint(self.rho, self.q, self.pe, F(1), F(1))

    def test_inputs(self):
        check.inputs()
        with patch.dict(check.INPUTS, {'r320/isobar.csv': '0'*64}):
            with self.assertRaisesRegex(ValueError, 'isobar.csv'):
                check.inputs()

    def test_invalid_constraints(self):
        for r, q, pe, h in ((self.rho[:2], self.q[:2], self.pe[:2], 1),
                            (self.rho, self.q, self.pe, 0),
                            (self.rho, self.q[:2], self.pe, 1),
                            (self.rho, self.q, -self.pe, 1),
                            (-self.rho, self.q, self.pe, 1)):
            with self.assertRaises(ValueError):
                constraint(r, q, pe, F(1), F(h))
        for dr, rel in ((1, 0), (0, -1), (0, 1)):
            with self.assertRaises(ValueError):
                sensitivity(self.rho, self.q, self.pe, F(1), F(1), F(dr), F(rel))

    def test_cubic_by_hand(self):
        self.assertEqual(self.c.mass, (1, F(-3, 2), F(1, 2)))
        self.assertEqual(self.c.demand, (6, F(-45, 2), F(51, 2)))
        self.assertEqual(self.c.defect, 9)
        self.assertEqual(self.c.signed_peak, -3)
        self.assertEqual(self.c.rms, 3)
        self.assertEqual(self.c.internal_rates(self.c.least_squares), (3, F(-51, 2), F(45, 2)))
        with self.assertRaises(ValueError):
            self.c.internal_rates([F(1), F(2)])

    def test_degree_and_orientation(self):
        for degree in (1, 2, 3):
            cases = check.series(check.polynomial(degree), degree)
            order = ('ABC', 'CBA', 'BCA', 'ABCB', 'BBB', 'negative_speed')
            self.assertEqual([cases[key]['defect'] for key in order],
                             [9, -9, 9, 0, 0, -9] if degree == 3 else [0]*6)
            self.assertNotEqual(cases['ABC']['seam']['mass'], 0)
            self.assertNotEqual(cases['ABC']['seam']['kinetic'], 0)

    def test_exact_jump_integral_longer_rows(self):
        for n in range(3, 9):
            r = tuple(F(1)+F((i**3-2*i) % 7, 5) for i in range(n))
            u, h = F(-2, 3), F(1, n)
            d = [v-r[i-1] for i, v in enumerate(r)]
            for b in (F(-2), F(0), F(3, 2)):
                q = tuple(4-6*x+3*b*x*x for x in r)
                c = constraint(r, q, r, u, h)
                self.assertEqual(c.defect, -b*u*sum(y**3 for y in d)/(2*h))

    def test_zero_budget_does_not_force_local_cancellation(self):
        a = check.polynomial(2)
        grid = Isobar(*(np.tile(x, (3, 1)) for x in a))
        values = evaluate(grid, 1, (F(1), F(0)), F(1))
        self.assertTrue(np.any(values.dp.volume))
        self.assertEqual(values.dp.volume.sum(), 0)
        self.assertEqual(constraint(a.rho, a.slope, a.pe, F(1), F(1)).defect, 0)

    def test_stagnant_translation(self):
        c = constraint(self.rho, self.q, self.pe, F(0), F(2))
        self.assertFalse(any(c.mass+c.demand+c.least_squares))

    def test_wrong_mass_on_seam_is_detected(self):
        grid = Isobar(*(np.tile(x, (3, 1)) for x in self.cubic))
        result = evaluate(grid, 1, (F(1), F(1, 2)), F(1))
        result.budget.mass.x[0, -1] += 1
        with self.assertRaisesRegex(ValueError, 'mass_local'):
            check.check_rates(self.c, result, self.cubic)

    def test_zero_sum_error_in_pressure_is_detected(self):
        grid = Isobar(*(np.tile(x, (3, 1)) for x in self.cubic))
        result = evaluate(grid, 1, (F(1), F(1, 2)), F(1))
        result.dp.volume[0, 0] += 1
        result.dp.volume[0, 1] -= 1
        with self.assertRaisesRegex(ValueError, 'weighted pressure'):
            check.check_rates(self.c, result, self.cubic)

    def test_unequal_weights(self):
        # Relative to the cubic, choose p_e giving weights 1,2,4.
        c = constraint(self.rho, self.q, [F(1)]*3, F(1), F(1))
        self.assertEqual(c.signed_peak, F(-9, 7))
        self.assertEqual(c.least_squares, (F(-3, 7), F(-6, 7), F(-12, 7)))
        self.assertLess(c.rms, abs(c.signed_peak))
        self.assertEqual(sum(c.internal_rates(c.least_squares)), 0)
        self.assertEqual(sum(c.internal_rates((c.signed_peak,)*3)), 0)

    def test_sensitivity_extremes(self):
        err = F(1, 1000)
        lower = sensitivity(self.rho, self.q, self.pe, F(1), F(1), err, err)
        self.assertGreater(lower['peak_lower'], 0)
        for signs in itertools.product((-err, err), repeat=9):
            c = constraint(self.rho+signs[:3], self.q*(1+np.array(signs[3:6])),
                           self.pe*(1+np.array(signs[6:])), F(1), F(1))
            self.assertLessEqual(abs(c.defect-9), lower['defect_error'])
            self.assertGreaterEqual(abs(c.signed_peak), lower['peak_lower'])
            self.assertGreaterEqual(c.rms, lower['rms_lower'])


class Water(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = check.run()['water']
        cls.cases = cls.data['cases']
        cls.base = cls.cases['ABC']

    def test_reversals(self):
        for reverse in ('negative_speed', 'CBA'):
            other = self.cases[reverse]
            self.assertEqual(self.base['defect'], -other['defect'])
            self.assertEqual(self.base['signed_peak'], -other['signed_peak'])
            self.assertEqual(self.base['power_per_depth'], -other['power_per_depth'])
        self.assertEqual(self.cases['ABCB']['defect'], 0)
        self.assertTrue(any(self.cases['ABCB']['mass']))
        self.assertEqual(self.cases['BBB']['defect'], 0)

    def test_weighted_pressure_sum(self):
        w = self.base['weights']
        p = self.base['least_squares']
        self.assertNotEqual(sum(p), 0)
        self.assertEqual(sum(a*b for a, b in zip(p, w)), -self.base['defect'])
        self.assertLess(self.base['rms'], abs(self.base['signed_peak']))

    def test_grid_power_and_pressure_direction(self):
        self.assertGreater(self.base['defect'], 0)
        self.assertEqual(self.base['power_per_depth'], self.base['defect']/300)
        self.assertLess(self.base['signed_peak'], -10245)
        self.assertGreater(self.base['rms'], 10202)

    def test_cross_row_redistribution_cannot_avoid_bounds(self):
        # Deliberately break separate row conservation. The whole grid still
        # has zero internal power. The two sharp bounds use only that sum.
        w = self.base['weights']
        demand = self.base['demand']
        internal = np.array([demand, [F(0)]*3, [-v for v in demand]])
        self.assertEqual(internal.sum(), 0)
        self.assertNotEqual(internal[0].sum(), 0)
        dp = (internal-demand)/w
        self.assertEqual((dp*w).sum(), -3*self.base['defect'])
        self.assertLessEqual(dp.min(), self.base['signed_peak'])
        self.assertGreaterEqual(float((dp*dp).mean()), self.base['rms']**2)

    def test_seam_rotation(self):
        other = self.cases['BCA']
        for k in ('mass', 'kinetic', 'weights', 'demand', 'least_squares', 'edge'):
            a = self.base[k]
            self.assertEqual(a[1:]+a[:1], other[k])
        self.assertNotEqual(self.base['seam']['mass'], other['seam']['mass'])
        self.assertEqual(self.base['defect'], other['defect'])

    def test_independent_flash_and_sensitivity(self):
        audit = self.data['checks']
        self.assertLess(audit['inversion_pressure'], .003)
        self.assertLess(max(audit['isobar_gap'].values()), 1.e-6)
        self.assertLess(max(audit['flash_gap'].values()), .2)
        bounds = self.data['sensitivity']
        self.assertGreater(bounds['peak_lower'], .2)
        self.assertGreater(bounds['rms_lower'], .2)
        self.assertLess(bounds['defect_error'], abs(self.base['defect']))
        self.assertLess(max(v['solver'] for v in self.cases.values()), 1.e-12)

    def test_archive_from_decimal_face_fluxes(self):
        # Independent 60-digit audit. Use the tabulated isobaric slope, not
        # the driver's Jacobian. The repeated 2D rows have equal volumes.
        folder = check.prior.ROOT
        with (folder/'r320/isobar.csv').open() as f:
            rows = list(csv.DictReader(f))
        saved = json.loads((folder/'r321/controls.json').read_text())['water']
        with localcontext() as ctx:
            ctx.prec = 60
            for key, data in saved['cases'].items():
                seq = 'ABC' if key == 'negative_speed' else key
                n = len(seq)
                points = [rows[dict(A=128, B=64, C=0)[i]] for i in seq]
                r = [D(x['rho']) for x in points]
                u = D(-1 if key == 'negative_speed' else 1)/16
                faces = [u*(x+r[(i+1) % n])/2 for i, x in enumerate(r)]
                dr = [(faces[i-1]-x)*10*n for i, x in enumerate(faces)]
                demands = [d*D(x['slope']) for d, x in zip(dr, points)]
                w = [v/D(x['pe']) for v, x in zip(r, points)]
                total = sum(demands)
                np.testing.assert_allclose(data['mass'], list(map(float, dr)), atol=1.e-14)
                np.testing.assert_allclose(data['demand'], list(map(float, demands)),
                                           rtol=1.e-12, atol=1.e-10)
                self.assertAlmostEqual(data['power_per_depth'], float(total/(100*n)), delta=1.e-7)
                self.assertAlmostEqual(data['signed_peak'], float(-total/sum(w)), delta=1.e-6)
                rms = abs(total)/(n*sum(a*a for a in w)).sqrt()
                self.assertAlmostEqual(data['rms'], float(rms), delta=1.e-6)


if __name__ == '__main__':
    unittest.main()
