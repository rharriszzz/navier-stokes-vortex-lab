"""Independent field, geometry, attribution and refusal checks for R309."""
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'requires the water control environment')
class FaceRatesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import elliptic_face_rates_check as driver
        cls.driver, cls.op = driver, driver.op
        cls.h, cls.nu = driver.SPACINGS[0], 1.e-6

    def test_rates_against_velocity_jacobian_and_laplacian(self):
        op = self.op
        H = op.hessian(-22.5)
        r = np.array([.004, -.002])
        fields = op.fields(*r, H, self.nu)
        # Complex steps differentiate both velocity components independently.
        jac = np.array([np.imag(op.fields(*(r+1j*1e-20*e), H, self.nu)[0])/1e-20
                        for e in np.eye(2)]).T
        np.testing.assert_allclose(fields[1], -jac @ fields[0], rtol=1e-13)
        np.testing.assert_allclose(fields[2], -op.SPEED*jac[:, 0], rtol=1e-13)
        # Exact second derivatives of polynomial restrictions to each grid line.
        def second(axis):
            x, y = (np.polynomial.Polynomial([p, dp]) for p, dp in zip(r, axis))
            xx, xy, yy = H
            f = 8*op.ellipse.C*(1-(xx*x*x+2*xy*x*y+yy*y*y)/2)**7
            return np.array([(-f*(xy*x+yy*y)).deriv(2)(0), (f*(xx*x+xy*y)).deriv(2)(0)])
        np.testing.assert_allclose(fields[3], self.nu*sum(map(second, np.eye(2))), rtol=1e-13)

    def test_actual_edges_and_transverse_means_on_cubic(self):
        op = self.op
        x = np.zeros(1)
        def cubic(px, py, H, nu):
            return ((0*py, px**3),)*4
        with patch.object(op, 'fields', side_effect=cubic):
            for transverse, factor in ((True, .5), (False, .25)):
                result = op.integrate(x, x, self.h, None, self.nu, 16, transverse=transverse)
                np.testing.assert_allclose(result['loop'], factor*self.h**4, atol=0., rtol=1e-13)

    def test_integrate_degree_29_and_orientation(self):
        op = self.op
        x, y = np.array([.1]), np.array([.4])
        def highest(px, py, H, nu):
            return ((py**29, 0*px),)*4
        with patch.object(op, 'fields', side_effect=highest):
            out = op.integrate(x, y, .8, None, self.nu, op.ORDER, transverse=True)
        expected = -((1.2**30-.4**30)-(.4**30-(-.4)**30))/30
        np.testing.assert_allclose(out['loop'], expected, rtol=1e-13)

    def test_transverse_endpoints_beyond_actual_edges(self):
        op = self.op
        x = np.array([op.ellipse.MAJOR-.75*self.h])
        self.assertLess(((x+self.h/2)/op.ellipse.MAJOR)**2+(.5*self.h/op.ellipse.MINOR)**2, 1)
        with self.assertRaisesRegex(ValueError, 'outside ellipse'):
            op.check_interior(x, np.zeros(1), self.h, op.hessian(0.))

    def test_shift_and_diffusion_from_scalar_samples(self):
        op = self.op
        x = np.array([.002, -.004])
        y = np.array([-.001, .002])
        for angle in self.driver.ANGLES:
            direct = op.integrate(x, y, self.h, op.hessian(angle), self.nu, op.ORDER,
                                  transverse=True)
            for key, value in op.stream_checks(x, y, self.h, angle, self.nu).items():
                np.testing.assert_allclose(direct[key], value, atol=0., rtol=1e-10)

    def test_independent_area_and_true_loops(self):
        op = self.op
        from physics_first.elliptic_translation import increments
        x, y = np.array([.005]), np.array([.001])
        gamma, a, d = op.local.area_integrals(x, y, self.h, 22.5, self.nu)
        shift, _ = increments(x, y, self.h, 22.5, op.SPEED)
        direct = op.integrate(x, y, self.h, op.hessian(22.5), self.nu, op.ORDER,
                              transverse=False)
        np.testing.assert_allclose(list(direct.values()), [gamma, a, shift, d], rtol=1e-12)

    def test_splits_with_opposite_contributions_and_nonzero_stress_change(self):
        op = self.op
        def arrays(**kw):
            return {k: np.array([float(v)]) for k, v in kw.items()}
        core = arrays(gamma=2, diffusion=-1, advection=4, outward=-4, stress=-1, R302=3)
        moving = arrays(area=2, edge=-2, minus_R302=6, minus_stress=-2)
        sampled = arrays(advection=6, translation=1, diffusion=-2)
        zero = op.attribution(core, moving, sampled, 'R302', 'zero', 0)
        minus = op.attribution(core, moving, sampled, 'R302', 'minus', -1)
        self.assertEqual(zero['transport_evolution'], -1.5)
        self.assertEqual(zero['transport_measurement'], 1.)
        self.assertEqual(minus['sampled'], .5)
        change = {k: a-zero[k] for k, a in minus.items()}
        self.assertEqual(change['stress_evolution'], -.5)
        for values in (zero, minus, change):
            self.assertFalse(any(op.closure(values).values()))
        change['transport_evolution'] += .01
        with self.assertRaisesRegex(ValueError, 'comparison failed'):
            op.closure(change)

    def test_offset_and_signed_example(self):
        result = self.driver.cancellation(dict(total_measurement=np.array([-.3, .2, .6]),
                                               total_evolution=np.array([.4, .8, -.1]),
                                               total_error=np.array([.1, 1., .5])), {})
        self.assertEqual(result['opposed'], 2)
        self.assertEqual(result['smaller_than_both'], 1)
        self.assertEqual(result['example']['total_measurement'], -.3)

    def test_corrupted_area_refused(self):
        op = self.op
        idx = np.array([55, 56])
        core = dict(i=idx, j=idx, gamma=np.ones(2), advection=np.zeros(2), diffusion=np.zeros(2))
        with self.assertRaisesRegex(ValueError, 'area disagree'):
            op.reference(core, dict(area=np.zeros(2)), self.h, 0., self.nu)

    def test_no_archive_after_failed_prerequisite_or_control(self):
        driver = self.driver
        with patch.object(driver.baseline, 'run', return_value=({'stop': 'failed'}, {})), \
                patch.object(driver, 'compare') as comparison:
            result, archive = driver.run()
            self.assertEqual(result['stop'], 'R308 prerequisite failed')
            self.assertFalse(archive)
            comparison.assert_not_called()
        prior = dict(stop=driver.COMPLETE, pooled=[dict(method='R302', h_m=driver.SPACINGS[1],
                                                       plus=dict(worst_new={}))])
        with patch.object(driver.baseline, 'run', return_value=({}, {})), \
                patch.object(driver.previous, 'run_from_baseline', return_value=(prior, {})), \
                patch.object(driver, 'compare', side_effect=ValueError('bad face')):
            result, archive = driver.run()
            self.assertIn('bad face', result['stop'])
            self.assertFalse(archive)


class ArchiveTest(unittest.TestCase):
    def test_material_signs_and_errors_from_area_integrals(self):
        """Independently replace the outward flux by minus the fixed area transport."""
        root = Path(__file__).resolve().parents[1]/'docs/physics-first'
        report = json.loads((root/'r309/controls.json').read_text())
        self.assertEqual(report['stop'], 'static comparison complete')
        with np.load(root/'r307/core.npz') as core, np.load(root/'r308/translation.npz') as moving, \
                np.load(root/'r309/faces.npz') as faces:
            self.assertEqual(len(faces.files), 96)
            for row in report['pooled']:
                prefixes = [c['prefix'] for c in report['cases'] if c['h_m'] == row['h_m']]
                self.assertEqual(len(prefixes), 4)

                def get(data, key):
                    return np.concatenate([data[p+key] for p in prefixes])

                gamma = get(core, 'gamma')
                d = get(core, 'diffusion')/gamma
                strong = abs(d) >= report['strong_per_s']
                self.assertGreater(abs(d).min(), report['sign_limit_per_s'])
                method = row['method']
                rates = {}
                for frame, sign in (('zero', 0), ('minus', -1), ('plus', 1)):
                    area = get(core, 'advection')+sign*get(moving, 'area')
                    face = (get(faces, 'sampled_advection') + sign*get(faces, 'sampled_translation')
                            - area + get(faces, 'sampled_diffusion'))/gamma
                    source, tag = (moving, frame+'_') if sign else (core, '')
                    grid = (get(source, tag+method)-area+get(source, tag+'stress'))/gamma
                    rates[frame] = np.array([face, grid])
                    for label, rate in zip(('sampled', 'grid'), rates[frame]):
                        counts = row[frame]['counts'][label]
                        resolved = abs(rate) > report['sign_limit_per_s']
                        wrong = (d*rate < 0) & resolved
                        self.assertEqual(counts['total'], len(rate))
                        self.assertEqual(counts['false_growth'], (wrong & (d < 0)).sum())
                        self.assertEqual(counts['false_decay'], (wrong & (d > 0)).sum())
                        self.assertEqual(counts['unresolved'], (~resolved).sum())
                        self.assertEqual(counts['strong']['wrong'], (wrong & strong).sum())
                    for mode, delta in (('absolute', rates[frame]-d),
                                        ('change', rates[frame]-rates['zero'])):
                        for key, values in (('measurement', delta[0]), ('evolution', delta[1]-delta[0]),
                                            ('error', delta[1])):
                            norm = row[frame][mode]['norms']['total_'+key]
                            self.assertAlmostEqual(np.sqrt(np.mean(values**2)), norm['rms'], places=10)
                            self.assertAlmostEqual(abs(values).max(), norm['max_abs'], places=10)
                plus, minus = rates['plus'], rates['minus']
                flips = (plus*minus < 0) & (np.minimum(abs(plus), abs(minus)) > report['sign_limit_per_s'])
                self.assertEqual(row['opposite_speed_signs'],
                                 dict(sampled=flips[0].sum(), grid=flips[1].sum(),
                                      both=flips.all(axis=0).sum()))
