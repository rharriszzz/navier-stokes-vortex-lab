"""Audit saved paths and budgets without calling the material-loop driver."""
import json
from pathlib import Path
import unittest

import numpy as np
from scipy.interpolate import RectBivariateSpline


DATA = Path('docs/physics-first')
BASE = DATA/'r342'
SHARES = (.25, .5, .75)


def table(path):
    raw = np.genfromtxt(path, names=True, delimiter=',')
    assert len(raw) == 123
    return {(int(row['frame']), row['fraction']): row for row in raw}


def quadrature(n, stride):
    """Sum individual panels, including a possible final half interval."""
    w = np.zeros(n+1)
    count, left = divmod(n, stride)
    if left:
        w[-2:] = .5
    if count == 1:
        w[[0, stride]] += stride/2
    elif count:
        if count % 2:
            w[stride*(count-3):stride*count+1:stride] += np.array([1, 3, 3, 1])*3*stride/8
            count -= 3
        if count:
            a = np.ones(count+1)
            a[1:-1:2] = 4
            a[2:-1:2] = 2
            w[:stride*count+1:stride] += stride*a/3
    return w*.0005


class MaterialArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = table(BASE/'integrals.csv')
        cls.fixed = table(DATA/'r340/series.csv')
        cls.errors = table(BASE/'uncertainty.csv')
        cls.changes = table(BASE/'series.csv')
        cls.controls = json.loads((BASE/'controls.json').read_text())

    def test_paths_and_markers(self):
        history = np.genfromtxt(DATA/'ring-evolution/n16_L80_s4.csv', names=True, delimiter=',')
        known = np.array([[history[f'm{i}_{k}'] for k in ('r', 'z')] for i in range(6)])
        with np.load(BASE/'paths.npz') as paths:
            loops = paths['loops_m']
            self.assertEqual(loops.shape, (41, 3, 256, 2))
            np.testing.assert_array_equal(paths['time_s'], history['t_s'])
            np.testing.assert_array_equal(paths['fractions'], SHARES)
            delta = paths['markers_m']-known.transpose(2, 0, 1)
            np.testing.assert_array_equal(delta, paths['marker_errors_m'])
            distances = np.linalg.norm(delta, axis=-1).max(axis=1)
            self.assertLess(distances.max(), .5e-6)
            self.assertEqual(distances.max(), self.controls['geometry']['primary']['marker_m'])
            relative = loops-paths['markers_m'][:, 1, None, None, :]
        theta = np.arctan2(relative[..., 1], relative[..., 0])
        turns = np.unwrap(np.concatenate([theta, theta[..., :1]], axis=-1))
        self.assertGreater(np.diff(turns).min(), 0.)
        np.testing.assert_allclose(turns[..., -1]-turns[..., 0], 2*np.pi)
        self.assertEqual(len(self.controls['geometry']), 15)
        for checks in self.controls['geometry'].values():
            self.assertGreater(checks['gap'], 0)
            self.assertLess(checks['chord'], .00025)
            self.assertLess(checks['tail'], 1e-5)
        # Sixth-order centered differences in label index instead of Fourier differentiation.
        d = sum(c*(np.roll(loops, -k, axis=2)-np.roll(loops, k, axis=2))
                for k, c in [(1, 45), (2, -9), (3, 1)])/60
        with np.load(DATA/'ring-evolution/n16_L80_s4_fields.npz') as archive:
            r, z, fields = (archive[k] for k in ('r_m', 'z_m', 'fields'))
        for j, frame in enumerate(fields):
            u, v, w = [RectBivariateSpline(r, z, a, kx=5, ky=5).ev for a in frame[:3]]
            for i, f in enumerate(SHARES):
                row = self.raw[j, f]
                x, y = loops[j, i].T
                dx, dy = d[j, i].T
                self.assertEqual(distances[j], row['marker'])
                self.assertLess(abs((x @ dy)/row['area']-1), 1e-9)
                self.assertLess(abs((x**2 @ dy)/2/row['volume']-1), 1e-9)
                self.assertAlmostEqual(-u(x, y) @ dx-v(x, y) @ dy, row['loop'], delta=1e-12)
                self.assertAlmostEqual(u(x, y) @ dy-v(x, y) @ dx, row['flow'], delta=1e-12)
                self.assertAlmostEqual(1.003395e-6*((w(x, y)/x) @ dy), row['cylinder'], delta=1e-13)
                if not j:
                    self.assertLess(abs(w(x, y)-self.fixed[j, f]['level_s']).max(), 1e-8)
                    self.assertAlmostEqual(row['circulation'], .0036*f, delta=3.6e-12)

    def test_raw_checks_and_sensitivities(self):
        for (j, f), row in self.raw.items():
            self.assertEqual(row['time_s'], j*.0005)
            self.assertLess(abs(row['volume']/self.raw[0, f]['volume']-1), 5e-5)
            self.assertEqual(row['viscous'], row['gradient']+row['cylinder'])
            self.assertGreater(row['min_jacobian'], 0.)
            self.assertGreater(row['w_min'], 0.)
            errors = self.errors[j, f]
            for key, other, limit in [('area', 'green_area', row['area']*1e-8),
                                      ('volume', 'green_volume', row['volume']*1e-8),
                                      ('circulation', 'loop', .0036*5e-5),
                                      ('flow', 'disk_flow', 1e-8),
                                      ('viscous', 'disk_viscous', 1e-6)]:
                diff = abs(row[key]-row[other])
                self.assertLess(diff, limit)
                self.assertEqual(diff, errors[key+'_comparison'])
                parts = [errors[key+'_'+name] for name in (
                    'floor', 'marker', 'comparison', 'release', 'seed', 'precision', 'radial',
                    'labels', 'steps', 'subsampling', 'cadence', 'linear', 'cubic')]
                self.assertGreaterEqual(min(parts), 0.)
                self.assertAlmostEqual(sum(parts)/errors[key+'_error'], 1., places=13)

    def test_ratios_and_gaps(self):
        for (j, f), row in self.changes.items():
            ratios = {}
            for name in ('area', 'volume', 'circulation'):
                a, b = self.raw[j, f][name], self.raw[0, f][name]
                ea = self.errors[j, f][name+'_error']
                eb = self.errors[0, f][name+'_error']
                upper = (a+ea)/(b-eb)
                ratios[name] = (a/b, upper-a/b)
                self.assertAlmostEqual(row[name], 100*(a/b-1), places=11)
                self.assertAlmostEqual(row[name+'_error'], 100*(upper-a/b), places=11)
            (a, ea), (b, eb) = ratios['circulation'], ratios['area']
            self.assertAlmostEqual(row['mean'], 100*(a/b-1), places=11)
            self.assertAlmostEqual(row['mean_error'], 100*((a+ea)/(b-eb)-a/b), places=11)
            self.assertEqual(row['fixed'], self.fixed[j, f]['area_change_pct'])
            self.assertEqual(row['fixed_error'], self.fixed[j, f]['area_error_pp'])
            for k, a, b in [('area_gap', 'area', 'fixed'), ('area_residual', 'area', 'flow'),
                            ('circulation_residual', 'circulation', 'viscous')]:
                self.assertEqual(row[k], row[a]-row[b])
                self.assertEqual(row[k+'_error'], row[a+'_error']+row[b+'_error'])
            for k in ('volume', 'area_residual', 'circulation_residual'):
                self.assertLessEqual(abs(row[k]), row[k+'_error'])

    def test_integrated_transport(self):
        for (j, f), row in self.changes.items():
            for key, metric in [('flow', 'area'), ('viscous', 'circulation')]:
                values = np.array([self.raw[i, f][key] for i in range(j+1)])
                errors = np.array([self.errors[i, f][key+'_error'] for i in range(j+1)])
                q = quadrature(j, 1)
                change = np.sum(q*values)
                measurement = np.sum(abs(q)*errors)
                interval = abs(np.sum(quadrature(j, 2)*values)-change)
                trapezoid = abs(.00025*sum(values[1:]+values[:-1])-change)
                for name, value in [('integral', change), ('interval', interval),
                                    ('trapezoid', trapezoid), ('measurement', measurement)]:
                    self.assertAlmostEqual(row[key+'_'+name], value, delta=1e-18)
                den = self.raw[0, f][metric]
                den_error = self.errors[0, f][metric+'_error']
                upper = (abs(change)+measurement+interval+trapezoid)/(den-den_error)
                self.assertAlmostEqual(row[key], 100*change/den, places=11)
                self.assertAlmostEqual(row[key+'_error'], 100*(upper-abs(change)/den), places=11)

    def test_last_three(self):
        for f in SHARES:
            results = self.controls['reference'][str(f)]['last_three']
            self.assertEqual(len(results), 10)
            for key, verdict in results.items():
                tail = [self.changes[i, f] for i in range(38, 41)]
                signs = [np.sign(x[key]) if 4*x[key+'_error'] < abs(x[key]) else 0 for x in tail]
                expected = {3: 'positive', -3: 'negative'}.get(sum(signs), 'unresolved')
                self.assertEqual(verdict, expected)
