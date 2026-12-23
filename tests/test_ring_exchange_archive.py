"""Audit R344 profiles, section integrals, release budgets and decisions."""
import json
import unittest

import numpy as np
from scipy.interpolate import make_interp_spline

from physics_first.ring_radius import NU, Section
from physics_first.ring_radius_check import EVIDENCE, read
from physics_first.ring_strain import dot


def table(name):
    return np.genfromtxt(EVIDENCE/f'r344/{name}.csv', names=True, delimiter=',',
                         dtype=None, encoding='utf8')


def case(row):
    return row['gap_mm'], row['case'], row['fraction']


def rim(row):
    return *case(row), row['origin']


def select(data, key):
    return [r for r in data if rim(r) == key]


class ExchangeArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.checks = {rim(r): r for r in table('checks')}
        cls.rates = {case(r): r for r in table('rates')}
        cls.profiles = table('profiles')
        cls.crossings = table('crossings')
        cls.changes = {(rim(r), r['resolution']): r for r in table('changes')}
        cls.old = {(float(r['gap_mm']), r['case'], float(r['fraction'])): r
                   for r in read('r339/comparison.csv')}

    def test_every_profile_and_independent_arc_quadrature(self):
        self.assertEqual(len(self.checks), 24)
        self.assertEqual(len(self.profiles), 24*128)
        self.assertEqual(len(self.crossings), 24*4)
        nodes, weights = np.polynomial.legendre.leggauss(48)
        for key, row in self.checks.items():
            data = np.array(select(self.profiles, key))
            t = data['angle_rad']
            np.testing.assert_allclose(t, np.arange(128)*np.pi/64)
            expected = (data['stretch_s2']+data['diffusion_s2']-row['level_rate_s2'])
            speed = 1000*expected/data['gradient_s_m']
            np.testing.assert_allclose(speed, data['relative_mm_s'], atol=1e-12)
            self.assertLess(abs(speed-data['alt_mm_s']).max(), 1e-5)
            q = speed*data['arc_mm_rad']
            np.testing.assert_allclose(q, data['density_mm2_s_rad'], atol=1e-10)
            water = 2*np.pi*np.mean(data['water_mm_s']*data['arc_mm_rad'])
            self.assertAlmostEqual(water, row['water'], places=9)
            roots = select(self.crossings, key)
            lo, hi = [r['angle_rad'] for r in roots if r['method'] == 'Fourier']
            independent = [r['angle_rad'] for r in roots if r['method'] == 'cubic']
            np.testing.assert_allclose([lo, hi], independent, atol=2e-5, rtol=0)
            # A third integral on the saved samples uses quintic interpolation
            # and Gauss quadrature, without either production antiderivative.
            curve = make_interp_spline(np.r_[t, 2*np.pi], np.r_[q, q[0]], k=5,
                                       bc_type='periodic')
            pieces = [(.5*(b-a))*(weights @ curve(.5*(a+b+(b-a)*nodes)))
                      for a, b in ((0., lo), (lo, hi), (hi, 2*np.pi))]
            self.assertAlmostEqual(sum(max(v, 0.) for v in pieces), row['entry'], places=6)
            self.assertAlmostEqual(sum(max(-v, 0.) for v in pieces), row['exit'], places=6)

    def test_direct_zero_locations(self):
        for key, row in self.checks.items():
            gap, label, _, _ = key
            section = Section(gap/1000, label == 'pair')
            samples = np.array(select(self.profiles, key))
            xz = np.column_stack((samples['x_mm'], samples['z_mm']))
            t = np.r_[samples['angle_rad'], 2*np.pi]
            position = make_interp_spline(t, np.vstack((xz, xz[0])), k=5, bc_type='periodic')
            angles = [r['angle_rad'] for r in select(self.crossings, key)]
            points = np.zeros((len(angles), 3))
            points[:, [0, 2]] = position(angles)/1000
            _, jac, w, lap, gradient = section.state(points)
            self.assertLess(abs(w[:, 1]-row['level_s']).max(), 1e-6)
            excess = dot(jac[:, 1], w)+NU*lap[:, 1]-row['level_rate_s2']
            self.assertLess(max(abs(excess)*1000/np.linalg.norm(gradient, axis=1)), 1e-5)

    def test_independent_budgets_and_drift(self):
        for key, row in self.checks.items():
            self.assertEqual(row['count'], 2)
            for field in ('strain_water', 'alt_water', 'flow_water'):
                self.assertLess(abs(row[field]-row['water']), 1e-4)
            for field in ('entry', 'exit'):
                self.assertLess(abs(row[field]-row['alt_'+field]), 1e-4)
            for field in ('drift_entry', 'drift_exit', 'drift_water', 'drift_speed'):
                self.assertLess(abs(row[field]), 1e-6)
            self.assertLess(abs(row['entry']-row['exit']-row['viscous']), 1e-4)
            saved = float(self.old[key[:3]]['area_rate_mm2_s'])
            for prefix in ('', 'alt_'):
                net = row[prefix+'entry']-row[prefix+'exit']+row[prefix+'water']
                self.assertLess(abs(net-saved), 1e-4)
        control = json.loads((EVIDENCE/'r344/controls.json').read_text())
        self.assertEqual(len(control['isolated_position_errors']), 3)
        self.assertEqual(control['refused_contacts'], 2)

    def test_all_refinements_and_zeros(self):
        self.assertEqual(len(self.changes), 264)
        bounds = table('uncertainty')
        zeros = table('zeros')
        self.assertEqual(len(bounds), 72)
        self.assertEqual(len(zeros), 72)
        for key, row in self.checks.items():
            variations = [a for (r, _), a in self.changes.items() if r == key]
            self.assertEqual(len(variations), 11)
            self.assertTrue(all(a['count'] == 2 for a in variations))
            trials = select(zeros, key)
            self.assertEqual([a['brackets'] for a in trials], [128, 512, 2048])
            for item in trials:
                self.assertLessEqual(item['shift_rad'], item['tolerance']+1e-12)
                for rate in ('entry', 'exit'):
                    self.assertLess(abs(item[rate]-row[rate]), item['bound']+1e-11)
            for panel in select(bounds, key):
                name = panel['rate']
                self.assertEqual(panel['floor'], .0001)
                self.assertEqual(panel['independent'], abs(row[name]-row['alt_'+name]))
                for label in ('source_256', 'radial_12', 'angular_64', 'digits_9', 'divisor_64'):
                    axis = label.split('_')[0]
                    column = 'alt_'+name if axis == 'divisor' else name
                    change = abs(row[column]-self.changes[key, label][column])
                    self.assertEqual(panel[axis], change)
                    self.assertLess(change, .0001)
                if name != 'water':
                    level = float(self.old[key[:3]]['error_level_rate_s2'])
                    self.assertEqual(panel['level'], level*row['coarea'])
                    self.assertGreaterEqual(panel['zeros'], trials[1]['bound'])
                self.assertAlmostEqual(panel['subtotal'], sum(panel[k] for k in
                    bounds.dtype.names[5:-3]), places=15)
                other = next(b for b in bounds if case(b) == key[:3] and b['rate'] == name
                             and b['origin'] != key[3])
                total = max(panel['subtotal'], other['subtotal'])+panel['shift']
                self.assertEqual(total, self.rates[key[:3]]['error_'+name])

    def test_both_sides_and_decisions(self):
        self.assertEqual(self.rates.keys(), self.old.keys())
        for (gap, label, f), row in self.rates.items():
            other = self.old[gap, label, f]
            self.assertEqual(row['r339'], float(other['area_rate_mm2_s']))
            for field in ('entry', 'exit', 'water', 'net', 'fixed', 'residual'):
                value, error = row[field], row['error_'+field]
                self.assertGreater(error, 0.)
                verdict = 'positive' if value > 0 else 'negative'
                self.assertEqual(row['sign_'+field], verdict if error < abs(value)/4
                                 else 'unresolved')
                if label == 'difference' and field != 'residual':
                    a, b = self.rates[gap, 'pair', f], self.rates[gap, 'isolated', f]
                    self.assertAlmostEqual(value, a[field]-b[field], places=11)
                    self.assertAlmostEqual(error, a['error_'+field]+b['error_'+field], places=14)
            self.assertEqual(row['error_net'], row['error_entry']+row['error_exit'])
            self.assertEqual(row['error_fixed'], row['error_net']+row['error_water'])
            self.assertEqual(row['error_residual'],
                             row['error_fixed']+float(other['error_area_rate_mm2_s']))
            self.assertEqual(row['sign_residual'], 'unresolved')
            self.assertEqual((row['sign_entry'], row['sign_exit']), ('positive', 'positive'))
            if label == 'difference':
                sign = 'positive' if gap == 8 and f == .75 else 'unresolved'
                self.assertEqual(row['sign_net'], sign)
