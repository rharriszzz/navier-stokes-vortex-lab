"""Exact, smooth and signed archive checks for the R316 static comparison."""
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
class GradientTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import elliptic_gradient_check as driver
        cls.driver, cls.op = driver, driver.op
        cls.base, cls.terms = driver.prerequisites(ROOT)
        cls.pairs = cls.op.paired_terms(cls.terms)

    def test_pairing_matches_all_products_on_divergent_rational_data(self):
        y, x = np.indices((9, 7))
        e = self.driver.Edges((x*y-x*x+2)*F(1, 3), (3*y+x*x-y*y)*F(1, 5))
        self.assertEqual(len(self.pairs), 45)
        result = self.op.correction(e, self.pairs)
        for a, b in zip(result, self.driver.witness.correction(e, self.terms)):
            np.testing.assert_array_equal(a, b)
            self.assertTrue(a.any())

    def test_uniform_flow_is_exactly_zero(self):
        self.assertEqual(self.driver.uniform_check(self.pairs, self.base), 3)
        e = self.driver.Edges(np.full((7, 8), .173), np.full((7, 8), -.914))
        self.assertFalse(any(a.any() for a in self.op.correction(e, self.pairs)))

    def test_broken_pair_rejected(self):
        with self.assertRaisesRegex(ValueError, 'half-turn'):
            self.op.paired_terms(dict(list(self.terms.items())[1:]))

    def test_stream_translation_identity_and_perturbed_coefficient(self):
        self.assertEqual(self.op.translation_identity(self.terms), [8, 6])
        changed = dict(self.terms)
        key = next(k for k in changed if not k[0][0] % 2)
        changed[key] += F(1, 144)
        with self.assertRaisesRegex(ValueError, 'translation'):
            self.op.translation_identity(changed)

    def test_translation_of_arbitrary_compact_stream_matches_two_intervals(self):
        d = self.driver
        h, speed = F(1, 3), F(-7, 11)
        psi = np.full((13, 15), F(0))
        psi[4:8, 5:10] = np.arange(20).reshape(4, 5)**2*F(1, 17)
        field = d.stream(psi, h)
        def rates(u):
            e = d.Edges(field.x+u, field.y)
            base, long = (d.flux_work.rates(e, F(5), h, weight=w).acceleration
                          for w in (0, F(-1, 6)))
            q = self.op.correction(e, self.pairs)
            return [a+b/h-c for a, b, c in zip(base, q, long)]
        difference = rates(speed)
        self.assertTrue(any(a.any() for a in difference))
        for a, b in zip(difference, rates(0)):
            np.testing.assert_array_equal(a, b)

    def test_gradient_has_the_sign_of_grid_minus_exact(self):
        # R315 u = (1-x)y, v = (x²+y²)/2. At zero only u_y, u_xy, v_xx, v_yy survive.
        def derivative(i, *axes):
            return {(0, 1): 1, (0, 0, 1): -1, (1, 0, 0): 1,
                    (1, 1, 1): 1}.get((i, *sorted(axes)), 0)
        self.assertEqual(self.op.determinant_derivative(derivative, 0), -1)
        self.assertEqual(self.op.determinant_derivative(derivative, 1), 0)

    def test_smooth_signed_remainder_on_both_lattices(self):
        checks = self.driver.smooth_checks(self.terms)
        self.assertEqual(len(checks), 18)
        self.assertEqual({r['speed'] for r in checks}, {0., -.08, .08})
        self.assertTrue(all(r['residual']['rms_order'] > 3.7 for r in checks[6:]))

    def test_each_shared_face_counted_once(self):
        h = self.driver.SPACINGS[0]
        core = dict(i=np.array([55, 56]), j=np.array([55, 55]))
        x, y = self.op.face_sites(core, h, 22.5)
        self.assertEqual((len(x[1]), len(y[1])), (4, 3))
        self.assertEqual(np.count_nonzero(y[1] == 0), 1)

    def test_finite_torque_requires_complete_support_and_detects_extra_load(self):
        d = self.driver
        psi = d.ellipse.corners(d.SPACINGS[0], 22.5)
        rho, nu, h = self.base['density_kg_m3'], self.base['nu_m2_s'], d.SPACINGS[0]
        field = d.stream(psi, h)
        stress = d.travel.face_fields(psi, rho, nu, h, 0., 0.)[0]['stress']
        q = self.op.correction(field, self.pairs)
        row = self.op.stationary(field, q, stress, rho, nu, h)
        self.assertLess(row['net_power'], 0.)
        q.x[6, 7] += 1.e-3
        q.x[7, 7] -= 1.e-3
        with self.assertRaisesRegex(ValueError, 'budget'):
            self.op.stationary(field, q, stress, rho, nu, h)
        field.y[-3, 5] = 1.
        with self.assertRaisesRegex(ValueError, 'margin'):
            self.op.stationary(field, q, stress, rho, nu, h)

    def test_nonfinite_face_is_never_accepted(self):
        for value in (float('nan'), float('inf'), self.op.FACE_LIMIT):
            with self.assertRaises(ValueError):
                self.op.gap(value, 0.)

    def test_changed_input_stops_before_water(self):
        d = self.driver
        with tempfile.TemporaryDirectory() as path, patch.object(d, 'compare') as compare:
            root = Path(path)
            (root/'r307').mkdir()
            (root/'r307/core.npz').write_bytes(b'changed')
            report, data = d.run(root)
            self.assertIn('changed prerequisite', report['stop'])
            self.assertFalse(data)
            compare.assert_not_called()

    def test_wave_failure_prevents_comparison(self):
        d = self.driver
        with patch.object(d, 'smooth_checks', side_effect=ValueError('wave')), \
                patch.object(d, 'compare') as compare:
            report, data = d.run()
            self.assertIn('wave', report['stop'])
            self.assertFalse(data)
            compare.assert_not_called()


class ArchiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ROOT/'r316/controls.json').read_text())
        cls.core, cls.translation, cls.sampled, cls.loops, cls.errors = (
            np.load(ROOT/name) for name in ('r307/core.npz', 'r308/translation.npz',
                                            'r309/faces.npz', 'r311/loops.npz', 'r316/errors.npz'))
        for source in (cls.core, cls.translation, cls.sampled, cls.loops, cls.errors):
            cls.addClassCleanup(source.close)

    def get(self, row, source, key):
        return np.concatenate([source[c['prefix']+key] for c in self.report['cases']
                               if c['h_m'] == row['h_m']])

    def check_norms(self, expected, values):
        self.assertAlmostEqual(np.sqrt(np.mean(values**2)), expected['rms'], places=10)
        self.assertAlmostEqual(max(abs(values)), expected['max_abs'], places=10)

    def test_complete_cases_and_budgets(self):
        self.assertEqual(self.report['stop'], 'static comparison complete')
        self.assertEqual(len(self.report['cases']), 12)
        self.assertEqual(len(self.report['pooled']), 9)
        self.assertEqual(len(self.errors.files), 12*19)
        for case in self.report['cases']:
            checks = case['checks']
            self.assertGreaterEqual(checks['margin'], 5)
            self.assertLess(checks['max_box_q'], 1)
            self.assertLess(checks['balance']['max_scaled'], 1.e-13)
            self.assertLess(checks['balance']['net_power'], 0.)

    def test_distinct_face_norms_signed_residual_and_travel(self):
        for row in self.report['pooled']:
            prefix = row['frame']+'_'
            stats = row['faces']
            def read(key):
                return self.get(row, self.errors, key)
            lead = read('prediction')
            self.assertEqual(len(lead), stats['count'])
            stress = read(prefix+'stress')
            self.check_norms(stats['norms']['stress'], stress)
            self.check_norms(stats['norms']['residual'], read(prefix+'corrected')-lead)
            for k in ('R301', 'R302', 'corrected'):
                error = read(prefix+k)
                self.check_norms(stats['norms'][k], error)
                self.check_norms(stats['norms'][k+'_full'], error+stress)
                self.check_norms(stats['norms'][k+'_travel'], error-read('zero_'+k))
            np.testing.assert_allclose(read(prefix+'corrected')-read('zero_corrected'),
                                       read(prefix+'R302')-read('zero_R302'), atol=1.e-9, rtol=0)

    def test_both_loops_from_area_integrals_and_all_replacements(self):
        limit = self.report['sign_limit_per_s']
        for row in self.report['pooled']:
            def read(source, key):
                return self.get(row, source, key)
            frame, sign = row['frame'], np.sign(row['speed'])
            tag = '' if not sign else frame+'_'
            gamma = read(self.core, 'gamma')
            # Independent area reference, instead of adding the outward edge flux.
            physical = read(self.core, 'advection')+sign*read(self.translation, 'area')
            d = read(self.core, 'diffusion')/gamma
            self.assertTrue((abs(d) > limit).all())
            for name in ('original', 'reconstructed'):
                item = row[name]
                means = self.sampled if name == 'original' else self.loops
                rates = (self.translation if sign else self.core) if name == 'original' else self.loops
                a = read(means, 'sampled_advection')+sign*read(means, 'sampled_translation')
                s = read(means, 'sampled_diffusion')
                stress = read(rates, tag+'stress')
                transport = read(self.errors, name+'_'+frame)
                grid = (transport+stress-physical)/gamma
                self.check_norms(item['norms']['corrected_transport'], (transport-a)/gamma)
                self.check_norms(item['norms']['corrected_material'], grid-d)
                self.check_norms(item['norms']['stress_evolution'], (stress-s)/gamma)
                estimates = dict(corrected=grid, exact_faces=(a+s-physical)/gamma,
                                 with_stress=(a+stress-physical)/gamma,
                                 with_transport=(transport+s-physical)/gamma)
                for method in ('R301', 'R302'):
                    estimates[method] = (read(rates, tag+method)+stress-physical)/gamma
                new = (d*grid < 0) & (abs(grid) > limit)
                for key, value in estimates.items():
                    counts = item['signs'][key]
                    paired = (abs(grid) > limit) & (abs(value) > limit)
                    bad = (d*value < 0) & (abs(value) > limit)
                    self.assertEqual(counts['wrong'], bad.sum())
                    self.assertEqual(counts['unresolved'], (abs(value) <= limit).sum())
                    strong = abs(d) >= self.report['strong_per_s']
                    self.assertEqual(counts['strong']['wrong'], (bad & strong).sum())
                    other = item['replacement'][key]
                    self.assertEqual(other['corrected'], (bad & ~new & paired).sum())
                    self.assertEqual(other['introduced'], (~bad & new & paired).sum())
                    self.assertEqual(other['retained'], (bad & new).sum())

    def test_full_component_signs_and_extremes_by_principal_axis_quadrature(self):
        """Recover acceleration without the driver's Hessian formula for advection."""
        nu = self.report['nu_m2_s']
        limit = self.report['face_limit']
        nodes, weights = np.polynomial.legendre.leggauss(18)
        # Read the common stream normalization independently of the R316 modules.
        source = json.loads((ROOT/'r305/controls.json').read_text())
        scale = source['stream_scale_m2_s']
        a, b = source['major_m']**-2, source['minor_m']**-2
        for level in range(3):
            samples = []
            for case in self.report['cases'][4*level:4*level+4]:
                p, h = case['prefix'], case['h_m']
                j, i = self.core[p+'j'], self.core[p+'i']
                theta = np.deg2rad(case['angle_deg'])
                c, s = np.cos(theta), np.sin(theta)
                for axis in (0, 1):
                    dy, dx = 1-axis, axis
                    r, t = np.unique(np.c_[np.r_[j, j+dy], np.r_[i, i+dx]], axis=0).T
                    x = (t[:, None]+dy/2+nodes*dx/2)*h-.035
                    y = (r[:, None]+dx/2+nodes*dy/2)*h-.035
                    X, Y = c*x+s*y, c*y-s*x
                    z = 1-a*X**2-b*Y**2
                    gx, gy = 2*a*X, 2*b*Y
                    u, v = -gy*8*scale*z**7, gx*8*scale*z**7
                    f1, f2, f3 = 8*scale*z**7, -56*scale*z**6, 336*scale*z**5
                    ux, uy = -f2*gx*gy, -f2*gy**2-2*b*f1
                    vx, vy = f2*gx**2+2*a*f1, f2*gx*gy
                    lap = 2*(a+b)*f2+(gx**2+gy**2)*f3
                    du, dv = -gy*(lap+4*b*f2), gx*(lap+4*a*f2)
                    def rotate(U, V):
                        return ((c*U-s*V) if axis == 0 else (s*U+c*V)) @ (weights/2)
                    samples.append((rotate(nu*du-u*ux-v*uy, nu*dv-u*vx-v*vy),
                                    rotate(s*uy-c*ux, s*vy-c*vx)))
            a0, ax = map(np.concatenate, zip(*samples))
            for row in self.report['pooled'][3*level:3*level+3]:
                true = a0+row['speed']*ax
                tag = row['frame']+'_'
                visc = self.get(row, self.errors, tag+'stress')
                for method in ('R301', 'R302', 'corrected'):
                    error = self.get(row, self.errors, tag+method)+visc
                    grid = true+error
                    sure = np.minimum(abs(true), abs(grid)) > limit
                    bad = (true*grid < 0) & sure
                    saved = row['faces']['component_signs'][method]
                    self.assertEqual(saved['wrong'], bad.sum())
                    self.assertEqual(saved['unresolved'], (~sure).sum())
                    if bad.any():
                        peak = saved['strongest']
                        self.assertAlmostEqual(abs(peak['exact']+peak['diffusion']),
                                               max(abs(true[bad])), places=11)
                peak = row['faces']['largest_total']
                self.assertAlmostEqual(peak['exact']+peak['diffusion'],
                                       true[np.argmax(abs(error))], places=11)
