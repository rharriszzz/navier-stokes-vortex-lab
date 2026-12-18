"""R311 independent moments, travel predictions, failure paths and archived counts."""
import importlib.util
import json
from math import comb
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'requires the water control environment')
class ReconstructionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import elliptic_reconstruction_check as driver
        cls.driver, cls.op = driver, driver.op
        cls.h, cls.nu = driver.SPACINGS[0], 1.e-6
        cls.core = dict(i=np.array([59, 61]), j=np.array([57, 56]))

    def test_quintic_moments_of_each_component(self):
        op = self.op
        h = self.h
        core = dict(i=np.array([56]), j=np.array([56]))
        for i, j, residual in ((5, 0, -9/16), (3, 2, 1/48), (1, 4, 17/240)):
            for orientation in (1, -1):
                def polynomial(x, y, H, nu):
                    x, y = x/h-.5, y/h-.5
                    vector = (x*0, x**i*y**j) if orientation == 1 else (y**i*x**j, y*0)
                    return (vector,)*4
                with patch.object(op.exact, 'fields', side_effect=polynomial):
                    faces, _ = op.transverse_faces(core, h, 0, self.nu)
                    _, measured = op.measure(faces, core, h)
                perimeter = 2*(.5**5)/(j+1)
                self.assertAlmostEqual(measured['loop'][0]/h, orientation*(perimeter+residual))

    def test_added_endpoint_outside_old_stencil(self):
        op = self.op
        core = dict(i=np.array([92]), j=np.array([56]))
        x, y = op.local.centers(core['j'], core['i'], self.h)
        self.assertLess(op.exact.check_interior(x, y, self.h, op.exact.hessian(0)), 1.)
        with self.assertRaisesRegex(ValueError, 'endpoint outside'):
            op.transverse_faces(core, self.h, 0., self.nu)

    def test_margin_and_missing_face_refused(self):
        op = self.op
        for k in (4, 107):
            with self.assertRaisesRegex(ValueError, 'margin'):
                op.margin(dict(i=np.array([k]), j=np.array([60])), 112)
        faces, _ = op.transverse_faces(self.core, self.h, 0., self.nu)
        faces['diffusion'].y[57, 58] = np.nan
        with self.assertRaisesRegex(ValueError, 'missing face'):
            op.measure(faces, self.core, self.h)

    def test_uniform_pressure_required(self):
        op = self.op
        faces, _ = op.transverse_faces(self.core, self.h, 45., self.nu)
        with patch.object(op.finite, 'gradient', return_value=faces['loop']):
            with self.assertRaisesRegex(ValueError, 'pressure'):
                op.measure(faces, self.core, self.h)

    def test_reconstructed_stream_on_random_samples(self):
        op = self.op
        psi = np.random.default_rng(311).normal(size=(25, 25))
        psi[:3] = psi[-3:] = psi[:, :3] = psi[:, -3:] = 0
        e = op.travel.interior(op.travel.stream(psi, self.h))
        loops = self.h**2*op.diagnostic.reconstructed(e, self.h)
        j, i = np.mgrid[5:19, 5:19]
        direct = op.scalar_loops(lambda x, y: psi[y, x], i, j, 1)
        np.testing.assert_allclose(direct, loops[j-1, i-1], atol=2e-14)
        for _, fraction in self.driver.METHODS:
            weight = float(fraction)
            delta = op.grid_increment(psi, dict(i=i, j=j), self.h, weight)
            expected = -op.travel.SPEED*op.travel.difference(loops, j-1, i-1, self.h, weight)
            np.testing.assert_allclose(delta, expected, atol=2e-12)

    def test_material_translation_from_complex_shift(self):
        op = self.op
        x, y = op.local.centers(self.core['j'], self.core['i'], self.h)
        xx, xy, yy = op.exact.hessian(-22.5)
        def stream(a, b):
            return -op.ellipse.C*(1-(xx*a*a+2*xy*a*b+yy*b*b)/2)**8
        shifted = op.scalar_loops(stream, x+1.e-20j, y, self.h)
        predicted = -op.travel.SPEED*shifted.imag/1.e-20
        faces, _ = op.transverse_faces(self.core, self.h, -22.5, self.nu)
        _, result = op.measure(faces, self.core, self.h)
        np.testing.assert_allclose(result['translation'], predicted, rtol=2e-11)

    def test_fifth_and_seventh_derivatives_along_oblique_lines(self):
        op = self.op
        x, y = .004, -.001
        H = op.exact.hessian(22.5)
        xx, xy, yy = H
        derivatives = op.derivatives(x, y, H)
        for k in (-2., -.8, 0., 1., 1.5):
            X = np.polynomial.Polynomial([x, 1.])
            Y = np.polynomial.Polynomial([y, k])
            psi = -op.ellipse.C*(1-(xx*X**2+2*xy*X*Y+yy*Y**2)/2)**8
            for order in (5, 7):
                direct = psi.deriv(order)(0.)
                predicted = sum(comb(order, n)*k**n*derivatives[order-n, n]
                                for n in range(order+1))
                np.testing.assert_allclose(predicted, direct, rtol=1.e-12)

    def test_constant_flow_with_pressure_and_stress(self):
        op = self.op
        psi = np.zeros((113, 113))
        for _, fraction in self.driver.METHODS:
            faces, _ = op.travel.face_fields(psi, 999., self.nu, self.h,
                                              float(fraction), -op.travel.SPEED)
            for values in op.measure(faces, self.core, self.h):
                self.assertFalse(any(np.any(a) for a in values.values()))

    def test_unresolved_replacements_and_strongest(self):
        old = np.array([1., -1., 1., 1., 1.])
        new = np.array([-1., 1., -1., 0., 1.])
        d = np.array([1., 1., -2., -3., -4.])
        result = self.driver.paired({}, dict(sampled=old, grid=old),
                                    dict(exact=d, sampled=new, grid=new), 2.)
        counts = result['grid']['counts']
        self.assertEqual([counts[k] for k in ('introduced', 'corrected', 'retained', 'unpaired')],
                         [1, 2, 1, 1])
        self.assertEqual(result['sampled']['strongest']['remaining']['exact'], -4.)
        with self.assertRaisesRegex(ValueError, 'sign'):
            self.driver.check_signs(dict(sampled=old), dict(sampled=new))

    def test_failed_prerequisite_no_archive(self):
        driver = self.driver
        with patch.object(driver.prior.baseline, 'run', return_value=({'stop': 'failed'}, {})), \
                patch.object(driver.pressure, 'compatibility') as pressure, \
                patch.object(driver, 'compare') as comparison:
            report, archive = driver.run()
            self.assertEqual(report['stop'], 'R309 prerequisite failed')
            self.assertFalse(archive)
            pressure.assert_not_called()
            comparison.assert_not_called()

    def test_failed_pressure_or_grid_control_no_archive(self):
        driver = self.driver
        base = dict(stop=driver.COMPLETE, R308_example={}, marked=dict(plus={}),
                    pooled=[dict(h_m=driver.SPACINGS[1], method='R302',
                                 plus=dict(strongest=dict(retained={})))])
        def fail(*args):
            args[-1]['partial'] = 1
            raise ValueError('bad prediction')
        with patch.object(driver.prior.baseline, 'run', return_value=({}, {})), \
                patch.object(driver.prior.previous, 'run_from_baseline', return_value=({}, {})), \
                patch.object(driver.prior, 'run_from_translation', return_value=(base, {})), \
                patch.object(driver.pressure, 'compatibility'), \
                patch.object(driver.pressure, 'mixtures') as mixtures, \
                patch.object(driver, 'compare', side_effect=fail) as comparison:
            mixtures.return_value = ({'stop': 'failed'}, {})
            report, archive = driver.run()
            self.assertFalse(archive)
            self.assertIn('R310 prerequisite failed', report['stop'])
            comparison.assert_not_called()
            mixtures.return_value = ({'stop': driver.COMPLETE}, {})
            report, archive = driver.run()
            self.assertFalse(archive)
            self.assertIn('bad prediction', report['stop'])


class ArchiveTest(unittest.TestCase):
    def test_recover_replacements_norms_and_cancellation_from_area(self):
        """Replace F by −A and re-form every material rate from the saved integrals."""
        root = Path(__file__).resolve().parents[1]/'docs/physics-first'
        report = json.loads((root/'r311/controls.json').read_text())
        self.assertEqual(report['stop'], 'static comparison complete')
        limit = report['sign_limit_per_s']
        with np.load(root/'r307/core.npz') as core, np.load(root/'r308/translation.npz') as moving, \
                np.load(root/'r309/faces.npz') as old, np.load(root/'r311/loops.npz') as new:
            self.assertEqual(len(new.files), 12*16)
            for row in report['pooled']:
                prefixes = [c['prefix'] for c in report['cases'] if c['h_m'] == row['h_m']]
                self.assertEqual(len(prefixes), 4)
                def get(archive, key):
                    return np.concatenate([archive[p+key] for p in prefixes])
                gamma = get(core, 'gamma')
                truth = get(core, 'diffusion')/gamma
                strong = abs(truth) >= report['strong_per_s']
                self.assertGreater(abs(truth).min(), limit)
                method = row['method']
                rates = {}
                for frame, sign in (('zero', 0), ('plus', 1), ('minus', -1)):
                    tag = frame+'_' if sign else ''
                    source = moving if sign else core
                    area = get(core, 'advection')+sign*get(moving, 'area')
                    def recover(sampled, grid):
                        face = (get(sampled, 'sampled_advection')+sign*get(sampled, 'sampled_translation')
                                + get(sampled, 'sampled_diffusion')-area)/gamma
                        numerical = (get(grid, tag+method)+get(grid, tag+'stress')-area)/gamma
                        return np.array([face, numerical])
                    current = rates[frame] = recover(new, new)
                    original = recover(old, source)
                    for index, key in enumerate(('sampled', 'grid')):
                        counts = row[frame]['replacement'][key]['counts']
                        a, b = original[index], current[index]
                        paired = np.minimum(abs(a), abs(b)) > limit
                        wrong = (truth*b < 0) & (abs(b) > limit)
                        self.assertEqual(counts['wrong'], wrong.sum())
                        self.assertEqual(counts['false_growth'], (wrong & (b > 0)).sum())
                        self.assertEqual(counts['unresolved'], (abs(b) <= limit).sum())
                        self.assertEqual(counts['strong']['wrong'], (wrong & strong).sum())
                        self.assertEqual(counts['corrected'], (paired & ~wrong & (truth*a < 0)).sum())
                        self.assertEqual(counts['introduced'], (paired & wrong & (truth*a > 0)).sum())
                    for kind, values in (('absolute', current-truth), ('change', current-rates['zero'])):
                        measurement, total = values
                        evolution = total-measurement
                        stats = row[frame][kind]
                        for key, error in (('measurement', measurement), ('evolution', evolution),
                                           ('error', total)):
                            norm = stats['norms']['total_'+key]
                            self.assertAlmostEqual(np.sqrt(np.mean(error**2)), norm['rms'], places=10)
                            self.assertAlmostEqual(abs(error).max(), norm['max_abs'], places=10)
                        hidden = abs(total) < np.minimum(abs(measurement), abs(evolution))
                        self.assertEqual(stats['cancellation']['smaller_than_both'], hidden.sum())
                p, m = rates['plus'], rates['minus']
                flips = (p*m < 0) & (np.minimum(abs(p), abs(m)) > limit)
                self.assertEqual(row['opposite_speed_signs'],
                                 dict(sampled=flips[0].sum(), grid=flips[1].sum(),
                                      both=flips.all(axis=0).sum()))

    def test_transport_and_stress_at_the_reversals(self):
        root = Path(__file__).resolve().parents[1]/'docs/physics-first'
        with np.load(root/'r307/core.npz') as core, np.load(root/'r308/translation.npz') as moving, \
                np.load(root/'r311/loops.npz') as loops:
            def get(source, key):
                return np.concatenate([source[f'h1_a{i}_'+key] for i in range(4)])
            gamma = get(core, 'gamma')
            d = get(core, 'diffusion')/gamma
            for frame, sign in (('plus_', 1), ('minus_', -1)):
                outward = get(core, 'outward')+sign*get(moving, 'edge')
                transport = get(loops, 'sampled_advection')+sign*get(loops, 'sampled_translation')
                stress = get(loops, 'sampled_diffusion')
                grid_t = get(loops, frame+'R302')
                grid_s = get(loops, frame+'stress')
                def wrong(a, b):
                    estimate = (a+outward+b)/gamma
                    self.assertGreater(abs(estimate).min(), 1.e-6)
                    return d*estimate < 0
                mask = wrong(grid_t, grid_s)
                self.assertEqual(mask.sum(), 22)
                self.assertFalse(wrong(transport, stress).any())
                self.assertTrue((abs(grid_t-transport) > abs(grid_s-stress))[mask].all())
                self.assertEqual(wrong(grid_t, stress)[mask].sum(), 20)
                self.assertEqual(wrong(transport, grid_s)[mask].sum(), 0)
