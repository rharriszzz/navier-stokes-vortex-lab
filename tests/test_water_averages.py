"""R325. Geometry, EOS differential, refusals and archived signed fields."""
import csv
from decimal import Decimal as D, localcontext
import json
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from physics_first import water_averages as avg, water_averages_check as check
from physics_first.pressure_work_check import ROOT
from physics_first.water_isobar import AMBIENT, Helmholtz, liquid_point


class DecimalTest(TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS


class SquareTests(DecimalTest):
    def test_decimal_gap_before_conversion(self):
        baseline = D('1e10')
        self.assertEqual(check.gap(baseline+D('1e-21'), baseline, 1.e-20), 1.e-21)
        with self.assertRaises(ValueError):
            check.gap(baseline+D('1e-20'), baseline, 1.e-20)

    def test_inputs(self):
        check.inputs()
        with patch.dict(check.INPUTS, {'r325/PLAN.md': 'wrong'}):
            with self.assertRaisesRegex(ValueError, 'changed input'):
                check.inputs()

    def test_trig(self):
        for k in range(-16, 17):
            x = D(k)/8
            self.assertLess(abs(avg.cosine(x)**2+avg.sine(x)**2-1), D('1e-51'))
            self.assertEqual(avg.sine(x), -avg.sine(-x))
        self.assertEqual(avg.box_factor(D(0)), 1)
        self.assertLess(abs(avg.box_factor(D('.5'))), D('1e-50'))

    def test_uniform_affine_and_curved(self):
        errors = check.manufactured()
        self.assertEqual(set(errors), {'uniform', 'affine', 'curved'})
        self.assertLess(max(errors.values()), 1.e-12)

    def test_both_face_means(self):
        n = 16
        a = avg.integrate(n, lambda x: (x, 3*x))
        for k in range(n):
            for shift, half_width, face in ((1, 2, a.right), (2, 1, a.top)):
                z = avg.PI*half_width/n
                expected = avg.cosine(D(2*k+shift)/(2*n))*avg.sine(D(half_width)/(2*n))/z
                self.assertLess(abs(face[k, 0]-expected), D('1e-15'))
                self.assertLess(abs(face[k, 1]-3*expected), D('1e-15'))

    def test_reject_odd_grid(self):
        with self.assertRaises(ValueError):
            avg.integrate(7, lambda x: (x, x))

    def test_zeroth_and_nyquist(self):
        half = np.array([(D(2+(-1)**k), D(4)) for k in range(5)])
        modes = avg.spectrum(half)
        check.gap(modes, np.array([[2, 4], [0, 0], [0, 0], [0, 0], [1, 0]]), 1.e-50)

    def test_harmonic_integration(self):
        # cos(2θ) tests orientation at seams in both directions.
        half = np.array([(avg.cosine(D(k)/16), D(2)) for k in range(17)])
        a = avg.integrate(32, lambda x: (2*x*x-1, D(2)))
        check.audit(a)
        means, slopes, _ = check.quadrature(a, avg.spectrum(half))
        self.assertGreater(slopes[1, 0], 0)
        self.assertLess(slopes[-1, 0], 0)
        self.assertLess(abs(means[0, 0]-avg.box_factor(D(1)/16)), D('1e-50'))

    def test_bad_face_and_shape(self):
        a = avg.integrate(16, lambda x: (x, 3*x))
        half = np.array([(avg.cosine(D(k)/16), 3*avg.cosine(D(k)/16)) for k in range(9)])
        modes = avg.spectrum(half)
        check.quadrature(a, modes)
        for col in a:
            col[-1, 0] += 1
            with self.assertRaises(ValueError):
                check.quadrature(a, modes)
            col[-1, 0] -= 1

    def test_wrong_orientation(self):
        a = avg.integrate(16, lambda x: (x, 3*x))
        with patch.object(avg.Square, 'rates', return_value=a.rates()):
            with self.assertRaises(ValueError):
                check.audit(a)

    def test_phase_map(self):
        j, i = np.indices((8, 8))
        archive = {'volume_8': (i+2*j) % 8}
        np.testing.assert_array_equal(check.saved_rate(archive, 8), np.arange(8))
        archive['volume_8'][-1, -1] += 1
        with self.assertRaises(ValueError):
            check.saved_rate(archive, 8)

    def test_unresolved_order(self):
        s = check.summary(np.array([-1.e-7, 0, 1.e-7]), 1.e-7, {'rms': 1.})
        self.assertIsNone(s['order'])
        self.assertEqual(s['unresolved'], 3)


class LiquidTests(DecimalTest):
    def setUp(self):
        super().setUp()
        self.eos = Helmholtz()
        self.r, self.e, _ = liquid_point(self.eos, AMBIENT)

    def test_uniform(self):
        flash = check.CP.AbstractState('HEOS', 'Water')
        out = check.uniform(self.eos, flash, self.e)
        self.assertLess(out['bias'], 1.e-20)
        self.assertEqual(out['rate'], 0)

    def test_off_isobar_inversion(self):
        t = AMBIENT+D('.01')
        p, e = self.eos.pressure_energy(self.r, t)
        mean = self.r, self.r*(e-self.e)
        bias, recovered, _ = avg.invert(self.eos, mean, self.e, AMBIENT)
        self.assertLess(abs(t-recovered), D('1e-23'))
        self.assertLess(abs(p-avg.PRESSURE-bias), D('1e-18'))
        self.assertGreater(bias, 1)

    def test_reject_nonliquid(self):
        with self.assertRaises(ValueError):
            avg.invert(self.eos, (D(1), D(0)), self.e, AMBIENT)
        with self.assertRaises(ValueError):
            avg.invert(self.eos, (self.r, D(0)), self.e+20000, AMBIENT)

    def test_derivative(self):
        # A constant-temperature change in density has known de/dr.
        pr, pe, f = avg.jet(self.eos, self.r, AMBIENT)
        power = self.r*(f[1, 0]-AMBIENT*f[1, 1])
        value = avg.pressure_rate((self.r, D(0)), (1, power), pr, pe)
        delta = D('1e-6')
        plus, minus = [self.eos.pressure_energy(self.r+x, AMBIENT)[0] for x in (delta, -delta)]
        self.assertLess(abs(value-(plus-minus)/(2*delta)), D('1e-8'))

    def test_leading_translation_derivative(self):
        def coefficients(turn):
            r, _ = avg.liquid(self.eos, AMBIENT+2*avg.cosine(turn), self.e)
            return avg.prediction(self.eos, turn, r)
        z, d = D('.217'), D('1e-7')
        bias, rate = coefficients(z)
        change = (coefficients(z+d)[0]-coefficients(z-d)[0])/(2*d)
        self.assertLess(bias, 0)
        self.assertLess(abs(rate+D('1.25')*change), D('1e-6'))

    def test_variance_at_density_extrema(self):
        for z in (D(0), D('.5')):
            r, _ = avg.liquid(self.eos, AMBIENT+2*avg.cosine(z), self.e)
            bias, rate = avg.prediction(self.eos, z, r)
            self.assertLess(abs(bias)+abs(rate), D('1e-45'))


class ArchiveTests(TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT/'r325'
        with (path/'phases.csv').open() as stream:
            cls.rows = list(csv.DictReader(stream))
        cls.report = json.loads((path/'controls.json').read_text())['grids']

    def test_signed_chain_rule(self):
        # Differentiate the archived pressure profile itself in physical space,
        # independent of the two conserved-rate formulas in the driver.
        for row in self.report:
            n = row['n']
            data = [r for r in self.rows if int(r['n']) == n]
            self.assertEqual([int(r['phase']) for r in data], list(range(n)))
            freq = 2j*np.pi*np.fft.fftfreq(n, .10/n)
            for name, change in [('bias', 'rate'), ('leading_bias', 'leading_rate')]:
                y = np.array([float(r[name]) for r in data])
                expected = np.array([float(r[change]) for r in data])
                rate = -.125*np.fft.ifft(freq*np.fft.fft(y)).real
                np.testing.assert_allclose(expected, rate, atol=check.RATE_FLOOR, rtol=0)

    def test_inventory_and_comparison(self):
        self.assertEqual([row['n'] for row in self.report], list(avg.GRIDS))
        self.assertEqual(len(self.rows), sum(avg.GRIDS))
        with np.load(ROOT/'r320/rates.npz') as rates, localcontext() as ctx:
            ctx.prec = check.DIGITS
            for grid in self.report:
                n = grid['n']
                data = [r for r in self.rows if int(r['n']) == n]
                for key in ('rho_rate', 'I_rate'):
                    self.assertLess(abs(sum(D(r[key]) for r in data)), D('1e-18'))
                old = rates[f'volume_{n}'][0, :].astype(float)
                new = np.array([float(r['rate']) for r in data])
                np.testing.assert_array_equal(old, [float(r['R320_volume']) for r in data])
                resolved = (abs(new) > check.RATE_FLOOR) & (abs(old) > check.SAVED_FLOOR)
                comparison = grid['phase_comparison']
                self.assertEqual(comparison['opposite'], np.flatnonzero(resolved & (new*old < 0)).tolist())
                self.assertEqual(comparison['same'], int(sum(resolved & (new*old > 0))))
                self.assertEqual(comparison['unresolved'], np.flatnonzero(~resolved).tolist())
                self.assertAlmostEqual(np.linalg.norm(new)/np.linalg.norm(old), comparison['rms_ratio'])

    def test_bias_and_refinement(self):
        last = {}
        for grid in self.report:
            data = [r for r in self.rows if int(r['n']) == grid['n']]
            for key in ('bias', 'rate'):
                y = np.array([float(r[key]) for r in data])
                if key == 'bias':
                    self.assertTrue(np.all(y < -check.PRESSURE_FLOOR))
                leading = np.array([float(r['leading_'+key]) for r in data])
                gap = np.linalg.norm(y-leading)/np.linalg.norm(y)
                self.assertAlmostEqual(gap, grid[key+'_relative'])
                for name, field in ((key, y), (key+'_gap', y-leading)):
                    norm = np.linalg.norm(field)/np.sqrt(len(y))
                    self.assertAlmostEqual(norm, grid[name]['rms'])
                    if name in last:
                        self.assertAlmostEqual(np.log2(last[name]/norm), grid[name]['order'])
                    last[name] = norm
