"""Independent checks on circular-vortex sampling, transport and archived rates."""
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from physics_first.water_scales import scales

EVIDENCE = Path(__file__).resolve().parents[1]/'docs/physics-first/r303'
WATER = all(importlib.util.find_spec(p) for p in ('CoolProp', 'scipy'))


@unittest.skipUnless(WATER, 'requires the water environment')
class OperatorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import circular_transfer_check as check
        cls.check = check

    def test_matched_centers_and_boundary_guards(self):
        c = self.check
        p = c.Patch()
        idx = c.matched(p, 3)
        np.testing.assert_allclose(p.center[idx]/3, p.center[p.strong], atol=1e-17, rtol=0.)
        for invalid in (0, 2, 5):
            with self.assertRaises(ValueError):
                c.matched(p, invalid)
        e = c.vortex.samples(p.edges, c.H)
        a, _ = c.vortex.transport(e, 1., c.H, c.TWO_INTERVAL)
        self.assertTrue(np.isfinite(p.select(a)).all())
        with self.assertRaises(ValueError):
            c.vortex.circulation(a, c.H, np.s_[:])

    def test_face_flux_and_tangential_line_are_different(self):
        from physics_first.disk_circulation import divergence
        c = self.check
        p = c.Patch()
        mean = c.vortex.samples(p.edges, c.H, average='face')
        tangent = c.vortex.samples(p.edges, c.H, average='line')
        for a, b in zip(mean, c.vortex.stream_means(p.edges, c.H)):
            np.testing.assert_allclose(a, b, atol=1e-13, rtol=0.)
        self.assertLess(abs(divergence(mean, c.H)[1:-1, 1:-1]).max(), 1e-12)
        expected = c.vortex.area_circulation(p.corners[p.strong])
        line = c.vortex.circulation(tangent, c.H, p.strong)
        measured = c.vortex.circulation(mean, c.H, p.strong)
        np.testing.assert_allclose(line, expected, rtol=1e-12, atol=0.)
        self.assertGreater(abs(measured/expected-1).max(), 1e-4)

    def test_divergent_samples_need_the_face_density_term(self):
        from physics_first.disk_circulation import divergence, forces
        c = self.check
        p = c.Patch()
        e = c.vortex.samples(p.edges, c.H)
        acc, dr = c.vortex.transport(e, 998., c.H, 0)
        cell = -998.*divergence(e, c.H)
        expected = c.Edges((cell[:, 1:]+cell[:, :-1])/2, (cell[1:]+cell[:-1])/2)
        np.testing.assert_allclose(p.select(dr), p.select(expected), atol=2e-10, rtol=0.)
        _, reference, _ = forces(e, np.zeros_like(cell), c.H, 0.)
        np.testing.assert_allclose(p.select(acc), p.select(reference), atol=1e-12, rtol=0.)
        # Omitting this term would change the measured velocity acceleration.
        self.assertGreater(abs(p.select(e)*p.select(dr)/998.).max(), 1e-5)

    def test_stop_on_prerequisite_or_radial_failure(self):
        c = self.check
        with TemporaryDirectory() as tmp, patch.object(c.flux_work_check, 'run') as prior:
            path = Path(tmp)
            prior.return_value = dict(gates={'rigid': False}, stop='failed prerequisite')
            with patch.object(c, 'inputs') as inputs:
                self.assertEqual(c.run(path)['stop'], 'R301 failed')
                inputs.assert_not_called()
            prior.return_value = dict(gates={'rigid': True}, stop='static comparison complete')
            original = c.radial

            def fail(*args):
                result = original(*args)
                result['total']['radial_rms_m_s2'] = .001
                return result

            with patch.object(c, 'radial', side_effect=fail) as measure:
                self.assertEqual(c.run(path)['stop'], 'midpoint_one failed radial gate')
                self.assertEqual(measure.call_count, 1)
            self.assertFalse((path/'core.npz').exists())


class EvidenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((EVIDENCE/'controls.json').read_text())
        with np.load(EVIDENCE/'core.npz') as fields, np.load(EVIDENCE.parent/'r297/core.npz') as old:
            cls.data, cls.old = dict(fields), dict(old)

    def test_masks_rates_sign_transitions_and_extrema(self):
        f = self.data
        self.assertEqual(self.report['stop'], 'static comparison complete')
        for gate in ('R301', 'R302'):
            self.assertTrue(all(self.report[gate]['gates'].values()))
        for key in ('cell_id', 'center_m', 'cell_reference_s'):
            np.testing.assert_array_equal(f[key], self.old[key])
        ref = f['cell_reference_s']
        before = self.old['rate_total']*ref < 0
        counts = dict(midpoint_one=(176, 300, 0, 0), midpoint_two=(36, 36, 404, 0),
                      face_one=(176, 308, 0, 8), face_two=(40, 36, 400, 0))
        for name, expected in counts.items():
            row = self.report['cases'][name]
            self.assertEqual(row['radial']['edges'], 57896)
            self.assertLess(row['radial']['total']['radial_rms_m_s2'], .001)
            p, a, v, total = (f[name+'_rate_'+k] for k in ('pressure', 'advection', 'stress', 'total'))
            np.testing.assert_allclose(total, p+a+v, atol=2e-13, rtol=0.)
            self.assertLess(abs(p).max(), 5e-13)
            self.assertTrue((v*ref > 0).all())
            wrong = total*ref < 0
            self.assertEqual(((wrong & (total > 0)).sum(), (wrong & (total < 0)).sum(),
                              (before & ~wrong).sum(), (wrong & ~before).sum()), expected)
            self.assertEqual((row['corrected_signs'], row['new_sign_errors']), expected[2:])
            for key, mask in [('worst', True), ('worst_wrong', wrong)]:
                i = np.argmax(abs(total-ref)*mask)
                self.assertEqual(row[key]['cell_id'], f['cell_id'][i])
                self.assertAlmostEqual(row[key]['total'], total[i])
            self.assertEqual(row['current']['above_002_s'], (abs(total-ref) > .02).sum())
        np.testing.assert_allclose(f['midpoint_one_rate_total'], self.old['rate_total'], atol=1e-10,
                                   rtol=0.)

    def test_reduced_circular_coefficients_from_power_series(self):
        f = self.data
        profile = scales(.01, .1)
        a2 = profile.gaussian_width_m**2
        scale = profile.circulation_m2_s/(2*np.pi*a2)
        h = self.report['coarse']['h_m']
        x, y = f['center_m'].T
        s = x*x+y*y
        # Evaluate the two reduced coefficients with dimensional derivatives,
        # independent of the general four-derivative quadrature in the driver.
        coeff = [1.]
        for k in range(1, 26):
            coeff.append(-coeff[-1]/(k+1))
        series = np.polynomial.Polynomial(coeff)
        v, d, dd, d3 = (scale*series.deriv(i)(s/a2)/a2**i for i in range(4))
        g = 2*scale*np.exp(-s/a2)
        mid = 2/3*(s*(d*d3+dd**2)+11*d*dd)
        face = 2/3*v*d3 + 6*d*dd
        for name, term in [('midpoint_two', mid), ('face_two', face)]:
            rate = h*h*x*y*(x*x-y*y)*term/g
            np.testing.assert_allclose(rate, f[name+'_leading_advection_s'], rtol=0., atol=1e-15)
        np.testing.assert_allclose(f['midpoint_one_leading_advection_s'],
                                   self.old['leading_advection_s'], rtol=0., atol=1e-15)
        np.testing.assert_array_equal(np.sign(f['cell_reference_s']+f['face_two_leading_advection_s']),
                                      np.sign(f['face_two_rate_total']))

    def test_bias_and_unscaled_curl_refine_at_matched_points(self):
        f = self.data
        h = self.report['coarse']['h_m']
        for name, row in self.report['cases'].items():
            gamma = f[name+'_circulation_m2_s']
            bias = gamma/f['true_circulation_m2_s']-1
            fine = f[name+'_fine_circulation_m2_s']/f['fine_true_circulation_m2_s']-1
            predicted = f[name+'_leading_bias']
            self.assertLess(abs(bias-predicted).max(), 1.1e-7)
            self.assertLess(abs(fine-predicted/9).max(), 1.3e-9)
            raw = gamma*f[name+'_rate_advection']/h**2
            refined = f[name+'_fine_advective_curl_s2']
            ratio = np.linalg.norm(raw)/np.linalg.norm(refined)
            self.assertAlmostEqual(ratio, row['refinement']['ratio'])
            self.assertLess(abs(np.log(ratio)/np.log(3)-2), .025)
            self.assertLess(np.linalg.norm(raw-9*refined)/np.linalg.norm(raw), .025)


if __name__ == '__main__':
    unittest.main()
