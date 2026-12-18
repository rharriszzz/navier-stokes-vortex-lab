"""Exact and smooth transport controls, failure paths and independent R312 budgets."""
from fractions import Fraction as F
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'
WATER = all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy'))


@unittest.skipUnless(WATER, 'requires the water control environment')
class TransportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import elliptic_transport_check as driver
        cls.driver, cls.op, cls.controls = driver, driver.op, driver.controls

    def test_quartic_exact_coefficients(self):
        rows = self.controls.polynomial_checks()
        self.assertEqual(len(rows), 9)
        self.assertEqual([r['R302'] for r in rows if r['quantity'] == 'curl'],
                         ['19/6', '-2/3', '-64/3'])

    def test_transverse_product_includes_covariance(self):
        # u = xy, v = y. Average −(u u_x + v u_y) along y at (2,3).
        m = self.controls
        velocity = ({(1, 1): F(1)}, {(0, 1): F(1)})
        p = m.polynomial_acceleration(velocity, 0)
        self.assertEqual(m.polynomial_mean(p, 0, F(2), F(3), F(1)), -24-F(1, 6))

    def test_wave_refinement_and_both_phases(self):
        rows = self.controls.wave_checks()
        self.assertEqual(len(rows), 18)
        self.assertEqual({r['quantity'] for r in rows}, {'x', 'y', 'curl'})
        self.assertTrue(all(r['rms_order'] > 3.7 for r in rows if r['n'] > 64))

    def test_parallel_shear_cancellation_for_general_orientation(self):
        # Derivatives of (−4,3) f(3x+4y) at a point, through fourth order.
        def d(i, *axes):
            return F((-4, 3)[i]*(5, -2, 1, -7, 13)[len(axes)]
                     * 3**axes.count(0)*4**axes.count(1))
        for row in [self.op.coefficients(d, i) for i in (0, 1)]+[self.op.curl_coefficients(d)]:
            self.assertNotEqual(row['R301'], 0)
            self.assertEqual(row['R302'], 0)
            self.assertEqual(row['curvature'], 0)
            self.assertEqual(row['covariance'], 0)

    def test_boost_changes_only_one_interval_coefficient(self):
        x, y = .61, -.26
        base = self.controls.wave_derivatives(x, y)
        def shifted(i, *axes):
            return base(i, *axes)+(0 if axes else (4, -3)[i])
        for i in (0, 1):
            a, b = (self.op.coefficients(d, i) for d in (base, shifted))
            self.assertAlmostEqual(b['R302'], a['R302'])
            expected = -(4*base(i, 0, 0, 0)-3*base(i, 1, 1, 1))/6
            self.assertAlmostEqual(b['R301']-a['R301'], expected)

    def test_reduced_curl_on_arbitrary_stream_jets(self):
        rng = np.random.default_rng(312)
        for _ in range(20):
            p = {(a, b): F(int(rng.integers(-10, 11))) for a in range(6) for b in range(6-a)}
            terms = self.op.curl_coefficients(self.op.velocity_derivatives(p))
            self.assertEqual(6*terms['curvature'], p[2, 0]*p[1, 3]-p[0, 2]*p[3, 1])
            self.assertEqual(12*terms['covariance'], p[2, 0]*p[3, 1]-p[0, 2]*p[1, 3]
                             + p[1, 1]*(p[0, 4]-p[4, 0]))

    def test_finite_cut_and_smooth_support(self):
        h = self.driver.SPACINGS[0]
        def core(i):
            return dict(j=np.array([56]), i=np.array([i]))
        self.assertLess(self.op.support(core(56), h, 0.)['max_box_q'], 1.)
        with self.assertRaisesRegex(ValueError, 'support'):
            self.op.support(core(90), h, 0.)
        with self.assertRaisesRegex(ValueError, 'margin'):
            self.op.support(core(4), h, 0.)

    def test_zero_speed_budget_keeps_transport_and_stress_separate(self):
        def value(x):
            return np.array([x], dtype=float)
        core = dict(gamma=value(2), outward=value(-3), advection=value(3), diffusion=value(-1))
        exact = dict(advection=value(3.25), diffusion=value(-.75), translation=value(19))
        grid = dict(transport=value(4.75), stress=value(-1.25))
        data = self.op.budget(core, exact, grid, value(.25))
        for key, expected in dict(truth=-.5, measurement=.25, transport=.75, stress=-.25,
                                  forecast=-.25, remainder=.5, grid=.25).items():
            self.assertEqual(data[key].item(), expected)

    def test_precision_cannot_change_unresolved_sign(self):
        data = {k: np.ones(1) for k in ('truth', 'transport', 'prediction', *self.driver.DIAGNOSES)}
        data.update(remainder=np.zeros(1), measured=np.array([1.e-6]))
        with self.assertRaisesRegex(ValueError, 'changed sign'):
            self.driver.check_budget(data, data | dict(measured=np.array([1.001e-6])))

    def test_symmetry_zeros_do_not_count_as_opposed(self):
        values = np.ones(3)
        data = dict(truth=values, grid=-values, curvature=np.array([1., 1.e-6, 1.e-18]),
                    covariance=-values, curvature_only=values, covariance_only=values)
        counts = self.driver.curvature_budget(data)
        self.assertEqual(counts['opposed'], 1)
        self.assertEqual(counts['unresolved'], 2)

    def test_changed_prerequisite_stops_before_controls(self):
        with tempfile.TemporaryDirectory() as path, patch.object(self.controls, 'polynomial_checks') as poly:
            root = Path(path)
            (root/'r307').mkdir()
            (root/'r307/core.npz').write_bytes(b'wrong input')
            report, fields = self.driver.run(root)
            self.assertIn('changed prerequisite', report['stop'])
            self.assertFalse(fields)
            poly.assert_not_called()

    def test_failed_wave_suppresses_comparison(self):
        with patch.object(self.controls, 'polynomial_checks', return_value=[]), \
                patch.object(self.controls, 'wave_checks', side_effect=ValueError('wave failed')), \
                patch.object(self.driver, 'compare') as compare:
            report, fields = self.driver.run()
            self.assertIn('wave failed', report['stop'])
            self.assertFalse(fields)
            compare.assert_not_called()

    def test_failed_comparison_discards_partial_archive(self):
        def fail(*args):
            args[-1]['partial'] = True
            raise ValueError('failed reflection')
        with patch.object(self.controls, 'polynomial_checks', return_value=[]), \
                patch.object(self.controls, 'wave_checks', return_value=[]), \
                patch.object(self.driver, 'compare', side_effect=fail):
            report, fields = self.driver.run()
            self.assertIn('failed reflection', report['stop'])
            self.assertFalse(fields)


class ArchiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ROOT/'r312/controls.json').read_text())
        cls.core = np.load(ROOT/'r307/core.npz')
        cls.loops = np.load(ROOT/'r311/loops.npz')
        cls.terms = np.load(ROOT/'r312/terms.npz')
        for source in (cls.core, cls.loops, cls.terms):
            cls.addClassCleanup(source.close)

    def test_terms_and_case_orders(self):
        self.assertEqual(self.report['stop'], 'static comparison complete')
        self.assertEqual(len(self.terms.files), 12*8)
        before = {}
        for c in self.report['cases']:
            p = c['prefix']
            one, two = self.terms[p+'R301'], self.terms[p+'R302']
            np.testing.assert_allclose(one, sum(self.terms[p+k] for k in
                                                ('averaging', 'interpolation', 'short')), atol=5.e-15)
            np.testing.assert_allclose(two, one+self.terms[p+'long'], atol=5.e-15)
            np.testing.assert_allclose(two, self.terms[p+'curvature']+self.terms[p+'covariance'],
                                       atol=5.e-15)
            for method in ('R301', 'R302'):
                for name in ('per_s', 'face_m_s2'):
                    values = c[method][name]['remainder']
                    key = (c['angle_deg'], method, name)
                    if key in before:
                        for norm in ('rms', 'max_abs'):
                            order = np.log2(before[key][norm]/values[norm])
                            self.assertAlmostEqual(order, values[norm+'_order'])
                    before[key] = values

    def test_rebuild_all_rates_from_area_integrals(self):
        """Use −area advection instead of the outward edge flux, including stress."""
        limit = self.report['sign_limit_per_s']
        for row in self.report['pooled']:
            prefixes = [c['prefix'] for c in self.report['cases'] if c['h_m'] == row['h_m']]
            def get(source, name):
                return np.concatenate([source[p+name] for p in prefixes])
            gamma = get(self.core, 'gamma')
            method = row['method']
            area = get(self.core, 'advection')
            d = get(self.core, 'diffusion')/gamma
            measured_t = get(self.loops, 'sampled_advection')
            measured_s = get(self.loops, 'sampled_diffusion')
            numerical_t = get(self.loops, method)
            numerical_s = get(self.loops, 'stress')
            grid = (numerical_t+numerical_s-area)/gamma
            t = (numerical_t-measured_t)/gamma
            stress = (numerical_s-measured_s)/gamma
            p = get(self.terms, method)
            measured = (measured_t+measured_s-area)/gamma
            rates = dict(measured=measured, grid=grid, forecast=(measured_t+numerical_s-area)/gamma+p,
                         leading_only=d+p, with_transport=(numerical_t+measured_s-area)/gamma,
                         with_stress=measured+stress, without_measurement=d+t+stress)
            self.assertGreater(min(abs(d)), limit)
            self.assertGreater(min(abs(grid)), limit)
            actual = grid*d < 0
            for key, rate in rates.items():
                counts = row['signs'][key]
                paired = abs(rate) > limit
                bad = (rate*d < 0) & paired
                self.assertEqual(counts['wrong'], bad.sum())
                self.assertEqual(counts['unresolved'], (~paired).sum())
                self.assertEqual(counts['retained'], (actual & bad).sum())
                self.assertEqual(counts['corrected'], (actual & ~bad & paired).sum())
                self.assertEqual(counts['introduced'], (~actual & bad).sum())
                strong = abs(d) >= self.report['strong_per_s']
                self.assertEqual(counts['strong']['wrong'], (bad & strong).sum())
            for key, error in dict(measurement=measured-d, stress=stress, transport=t,
                                   prediction=p, remainder=t-p).items():
                norms = row['per_s'][key]
                self.assertAlmostEqual(norms['rms'], np.sqrt(np.mean(error**2)), places=10)
                self.assertAlmostEqual(norms['max_abs'], max(abs(error)), places=10)
            mismatch = (p*t < 0) & (np.minimum(abs(p), abs(t)) > limit)
            self.assertEqual(row['transport_signs']['opposite'], mismatch.sum())
            self.assertAlmostEqual(row['transport_signs']['squared_error_fraction'],
                                   np.sum(t[mismatch]**2)/np.sum(t*t))
            if method == 'R302':
                for key in ('curvature', 'covariance'):
                    isolated = rates['with_stress']+get(self.terms, key)
                    mask = (isolated*d < 0) & (abs(isolated) > limit)
                    self.assertEqual(row['terms'][key]['captured'], (mask & actual).sum())
