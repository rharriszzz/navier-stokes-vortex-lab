"""Pressure constancy depends on both conservative rates in translating water."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import json
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import water_translation_check as check
from physics_first import water_isobar as water
from physics_first.water_translation import Isobar, departures, evaluate


class Manufactured(unittest.TestCase):
    speeds = (F(1), F(-1, 4))
    h = F(1, 2)

    def setUp(self):
        self.a = check.manufactured(F(2))
        self.result = self.apply(self.a)

    def apply(self, a):
        return evaluate(a, check.P0, self.speeds, self.h)

    def test_bindings(self):
        check.inputs()
        with patch.dict(check.INPUTS, {'r319/controls.json': '0'*64}):
            with self.assertRaisesRegex(ValueError, 'controls'):
                check.inputs()

    def test_pressure_mean_stays_rational(self):
        # Integer absolute pressure used to promote the mean to float.
        self.assertEqual(self.result.flow.pressure.dtype, object)
        for v in (*self.result.dp, *self.result.total):
            self.assertTrue(all(isinstance(x, F) for x in v.flat))
        first = self.apply(check.manufactured(F(0)))
        self.assertEqual(first.total.specific[0, 0], F(12601, 7168))

    def test_exact_curve_separation(self):
        cases = check.exact_checks()
        self.assertEqual(cases['affine']['origin']['volume'], 0)
        self.assertEqual(cases['affine']['origin']['specific'], F(25, 56))
        self.assertEqual(cases['quadratic']['origin']['volume'], F(5, 9))
        self.assertEqual(cases['uniform']['peak'], dict.fromkeys(
            ('pressure', 'curvature', 'interpolation'), F(0)))

    def test_independent_chain_rule(self):
        b = self.result.budget
        for total, dp in zip(self.result.total, self.result.dp):
            # Differentiate p = p0 + I - 3 rho - 5 - 2 rho².
            expected = total-b.kinetic-(3+4*self.a.rho)*b.density_rate
            np.testing.assert_array_equal(expected, dp)

    def test_single_density_jump(self):
        r = np.full((3, 7), F(1))
        r[:, 0] = F(2)
        s = r*0
        a = Isobar(r, s, s, r, s)
        dp = evaluate(a, 8, (F(1), F(0)), F(1)).dp
        np.testing.assert_array_equal(dp.original[0], [0, 1, 0, 0, 0, 0, -1])
        self.assertFalse(np.any(dp.specific) or np.any(dp.volume))

    def test_velocity_and_local_mass_work(self):
        b = self.result.budget
        self.assertTrue(np.any(b.kinetic))
        for w, ax, dm in zip(self.speeds, (1, 0), b.momentum_rate):
            dr = b.density_rate
            np.testing.assert_array_equal(2*dm, w*(dr+np.roll(dr, -1, ax)))
        self.assertFalse(np.any(b.compression))
        self.assertTrue(all(v == 0 for v in check.balances(self.result)['means'].values()))

    def test_energy_datum(self):
        delta = F(-4, 9)
        moved = self.apply(self.a.shifted(delta))
        for i, rate in enumerate(moved.total):
            np.testing.assert_array_equal(rate-self.result.total[i],
                                          delta*moved.budget.density_rate)
            np.testing.assert_array_equal(moved.dp[i], self.result.dp[i])

    def test_seam_and_axis_exchange(self):
        def moved(v):
            return np.roll(v.T, (2, -1), (0, 1))
        data = Isobar(*map(moved, self.a))
        other = evaluate(data, check.P0, self.speeds[::-1], self.h)
        check.balances(other)
        for dp, ref in zip(other.dp, self.result.dp):
            np.testing.assert_array_equal(dp, moved(ref))

    def test_pressure_term_scales_with_absolute_pressure(self):
        high = evaluate(self.a, 2*check.P0, self.speeds, self.h)
        low = self.result.dp
        np.testing.assert_array_equal(high.dp.original-low.original, low.original-low.specific)
        np.testing.assert_array_equal(high.dp[1:], low[1:])

    def test_wrong_energy_rate_detected_despite_conservation(self):
        bad = self.result.total.volume.copy()
        bad[0, 0] += 1
        bad[-1, -1] -= 1
        total = self.result.total._replace(volume=bad)
        with self.assertRaisesRegex(ValueError, 'volume_local'):
            check.balances(self.result._replace(total=total))

    def test_invalid_states(self):
        bad = self.a.pe.copy()
        bad[-1, 0] = np.nan
        for a in (self.a._replace(rho=-self.a.rho), self.a._replace(pe=bad),
                  self.a._replace(pr=self.a.pr[:-1]), self.a._replace(pe=-self.a.pe)):
            with self.assertRaises(ValueError):
                self.apply(a)


class LiquidWater(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table, cls.binary, cls.report, cls.records = water.reference(16)
        cls.a = water.field(cls.table, 16)
        cls.h = water.WIDE('0.1')/16

    def test_liquid_ambient(self):
        hot, ambient, cold = self.report['samples']
        self.assertLess(hot['rho'], ambient['rho'])
        self.assertLess(ambient['rho'], cold['rho'])
        self.assertEqual(ambient['s'], 0)
        self.assertAlmostEqual(ambient['rho'], 998.207150468, places=8)
        self.assertAlmostEqual(ambient['pe'], 108.414297, places=5)
        self.assertLess(self.report['decimal_pressure'], 1.e-20)
        self.assertLess(self.report['pt_pressure'], .003)
        self.assertLess(self.report['inversion_pressure'], .003)

    def test_sound_speed_identity(self):
        # Independent caloric derivative check along constant entropy.
        a = self.table
        c2 = a.pr+a.pe*check.P0/a.rho**2
        self.assertAlmostEqual(float(np.sqrt(c2[4])), 1482.34617485, places=7)

    def test_saved_reference(self):
        self.assertEqual(len(self.records), 9)
        for index, temp, *values, midpoint in self.records:
            self.assertAlmostEqual(float(temp), 293.15+2*np.cos(np.pi*index/8))
            self.assertTrue(np.isfinite(midpoint))
            for value, arr in zip(values, self.table):
                self.assertEqual(water.WIDE(str(value)), arr[index])

    def test_nested_periodic_sampling(self):
        coarse = water.field(self.table, 8)
        for fine, low in zip(self.a, coarse):
            np.testing.assert_array_equal(fine[::2, ::2], low)
            np.testing.assert_array_equal(fine[-1], np.roll(fine[0], 2))
        with self.assertRaises(ValueError):
            water.field(self.table, 7)

    def test_tangent_departure_in_energy_units(self):
        a = self.a
        b = evaluate(a, check.P0, check.SPEEDS, self.h)
        for total, dp in zip(b.total, b.dp):
            departure = total-b.budget.kinetic-a.slope*b.budget.density_rate
            np.testing.assert_allclose(dp, a.pe*departure/a.rho, rtol=0, atol=check.FLOOR)

    def test_pressures_and_fluxes(self):
        stats, checks, fields = check.measure(self.a, water.field(self.binary, 16),
                                               self.h, float(self.report['rho0']), {})
        self.assertEqual(checks['reversal'], 0)
        self.assertLess(checks['solver'], 1.e-12)
        self.assertEqual(stats['volume']['unresolved'], 32)
        self.assertGreater(stats['volume']['rms'], stats['interpolation']['rms'])
        np.testing.assert_allclose(fields['volume']+fields['interpolation']+fields['pressure'],
                                   fields['original'], atol=check.FLOOR, rtol=0)

    def test_independent_tangent_detects_wrong_derivative(self):
        a = self.a
        b = a._replace(pe=a.pe*2)
        dp = evaluate(b, check.P0, check.SPEEDS, self.h).dp
        tangent = departures(b, check.P0, check.SPEEDS, self.h).rates()
        with self.assertRaises(ValueError):
            check.gap(dp.specific, tangent.specific, check.FLOOR)

    def test_noise_and_precision_limits(self):
        with self.assertRaises(ValueError):
            water.reference(7)
        with self.assertRaises(ValueError):
            check.gap(np.array([np.nan]), 0, check.FLOOR)
        with self.assertRaises(ValueError):
            check.gap(np.array([check.FLOOR]), 0, check.FLOOR)


class ArchivedFields(unittest.TestCase):
    """Rebuild all signed rates using only the archived decimal table."""

    def test_pressure_rates_from_face_transfers(self):
        folder = check.ROOT/'r320'
        report = json.loads((folder/'controls.json').read_text())
        with (folder/'isobar.csv').open() as source:
            table = [{k: D(v) for k, v in row.items()} for row in csv.DictReader(source)]
        self.assertEqual([r['phase'] for r in table], list(range(129)))
        with localcontext() as ctx, np.load(folder/'rates.npz') as archive:
            ctx.prec = 48
            self.assertEqual(len(archive.files), 15)
            for grid in report['grids']:
                n = grid['n']
                expected = np.array([self.phase(table, n, t) for t in range(n)], float)
                j, i = np.indices((n, n))
                for k, key in enumerate(('original', 'specific', 'volume', 'interpolation', 'pressure')):
                    field = archive[f'{key}_{n}']
                    limit = check.PRESSURE_FLOOR if key == 'pressure' else check.FLOOR
                    np.testing.assert_allclose(field, expected[(i+2*j) % n, k], rtol=0, atol=limit)
                    stats = grid['rates'][key]
                    self.assertEqual((abs(field) <= limit).sum(), stats['unresolved'])
                    self.assertEqual((field > limit).sum(), n*(n//2-1))
                    self.assertEqual((field < -limit).sum(), n*(n//2-1))
                    self.assertAlmostEqual(np.sqrt(np.mean(field**2))/stats['rms'], 1., places=13)
                    self.assertEqual((field.min(), field.max()), (stats['min'], stats['max']))

    @staticmethod
    def phase(table, n, t):
        def point(index):
            k = index*(256//n) % 256
            return table[min(k, 256-k)]

        a = point(t)
        dr = 0
        energy = [0]*3
        for w, stride in ((D(1)/16, 1), (D(1)/32, 2)):
            for sign in (1, -1):
                b = point(t+sign*stride)
                factor = -sign*w*n*10
                r = (a['rho']+b['rho'])/2
                s = (a['s']+b['s'])/2
                dr += factor*r
                energy[0] += factor*r*(s+101325*(1/a['rho']+1/b['rho'])/2)
                energy[1] += factor*(r*s+101325)
                energy[2] += factor*((a['rho']*a['s']+b['rho']*b['s'])/2+101325)
        dp = [(d-a['slope']*dr)*a['pe']/a['rho'] for d in energy]
        return [*dp, dp[1]-dp[2], dp[0]-dp[1]]
