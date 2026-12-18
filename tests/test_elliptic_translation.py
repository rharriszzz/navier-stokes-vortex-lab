"""Independent identities, controls and paired sign accounting for R308."""
from fractions import Fraction as F
import importlib.util
import unittest
from unittest.mock import patch

import numpy as np


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'requires the water control environment')
class TranslationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import elliptic_translation_check as driver
        from physics_first.liquid_imex import Liquid
        cls.driver, cls.op = driver, driver.op
        cls.h = driver.SPACINGS[0]
        water = Liquid()
        cls.rho, cls.nu = water.rho, water.mu/water.rho

    def test_rational_transfer_on_divergent_data(self):
        op = self.op
        j, i = np.indices((9, 10))
        e = op.Edges((i**3-j*i)*F(1, 5), (i**4+j**2)*F(-1, 8))
        h, rho, speed = F(2, 5), F(3, 2), F(2, 25)
        interior = np.s_[:, 2:-2]
        for _, weight in self.driver.METHODS:
            zero = op.flux_work.rates(e, rho, h, weight=weight)
            full = op.flux_work.rates(op.Edges(e.x+speed, e.y), rho, h, weight=weight)
            self.assertTrue(np.any(zero.face_density.x[interior]))
            for k in range(2):
                np.testing.assert_array_equal(zero.face_density[k], full.face_density[k])
                delta = full.acceleration[k]-zero.acceleration[k]
                expected = -speed*op.difference(e[k], j[interior], i[interior], h, weight)
                np.testing.assert_array_equal(delta[interior], expected)
            self.assertTrue(np.any((full.momentum.x-zero.momentum.x)/rho !=
                                   full.acceleration.x-zero.acceleration.x))

    def test_stencil_polynomial_moments(self):
        i = np.array([3, 5, 6])
        j = np.zeros_like(i)
        x = np.arange(9)[None, :]*.5
        for w in (0., -1/6):
            value = self.op.difference(x**3, j, i, .5, w)
            np.testing.assert_allclose(value, 3*x[j, i]**2 + (1+6*w)*.5**2, atol=1e-14)

    def test_outward_increment_and_reversal(self):
        x, y = np.array([.002, -.002]), np.zeros(2)
        area, outward = self.op.increments(x, y, self.h, 0., .08)
        self.assertGreater(area[0], 0)
        self.assertLess(outward[0], 0)
        np.testing.assert_allclose(area, -outward, rtol=1e-12)
        np.testing.assert_allclose(area, -area[::-1], rtol=1e-12)
        np.testing.assert_array_equal(self.op.increments(x, y, self.h, 0., -.08),
                                      [-area, -outward])

    def test_fifth_derivatives_by_axis_polynomials(self):
        op = self.op
        h = self.h
        i = round(op.ellipse.HALF_SIDE/h)+5
        core = dict(j=np.array([i]), i=np.array([i]), gamma=np.array([1.]))
        x, y = op.local.centers(i, i, h)
        a, b = op.local.ALPHA, op.local.BETA
        X = np.polynomial.Polynomial([0., 1.])
        r = 1-a*X**2-b*y*y
        # Differentiate analytic y derivatives along x as 1D polynomials.
        dx5 = -(r**8).deriv(5)(x)
        dx3y2 = (16*b*r**7-224*b*b*y*y*r**6).deriv(3)(x)
        dxy4 = (-672*b*b*r**6 + 16128*b**3*y*y*r**5 - 26880*b**4*y**4*r**4).deriv()(x)
        lead = op.leading(core, h, 0., .08)
        scale = -.08*h**4*op.ellipse.C
        np.testing.assert_allclose(lead['derivative'], scale*(dx5+dx3y2), rtol=1e-12)
        np.testing.assert_allclose(lead['sampling'], scale*(dx5-2*dx3y2+dxy4)/24, rtol=1e-12)

    def test_constant_velocity_has_no_exterior_jump(self):
        for weight in (0., -1/6):
            fields, errors = self.op.fields(np.zeros((24, 24)), self.rho, self.nu,
                                            self.h, weight, -.08)
            self.assertFalse(any(np.any(a) for a in fields.values()))
            self.assertFalse(any(errors.values()))

    def test_translated_curls_from_a_compact_stream_function(self):
        op = self.op
        h = self.h
        psi = np.zeros((32, 32))
        psi[12:16, 10:14] = np.arange(16).reshape(4, 4)*1e-6
        j, i = np.mgrid[8:20, 6:18]
        core = dict(j=j.ravel(), i=i.ravel())
        for w in (0., -1/6):
            baseline = op.local.sample(psi, self.rho, self.nu, h, w, core)
            for speed in (-.08, .08):
                grid, _ = op.sample(psi, self.rho, self.nu, h, w, speed, core)
                predicted = op.predict(psi, core, h, w, speed)
                np.testing.assert_allclose(grid['loop'], baseline['loop'], atol=1e-19, rtol=0)
                np.testing.assert_allclose(grid['stress'], baseline['stress'], atol=1e-18, rtol=0)
                np.testing.assert_allclose(grid['transport']-baseline['transport'], predicted,
                                           atol=1e-16, rtol=0)

    def test_compact_margin_and_stencil_guards(self):
        psi = np.zeros((32, 32))
        psi[3, 15] = 1.
        with self.assertRaisesRegex(ValueError, 'margin'):
            self.op.fields(psi, self.rho, self.nu, self.h, 0., .08)
        for k in (2, 29):
            core = dict(i=np.array([k]), j=np.array([7]))
            with self.assertRaisesRegex(ValueError, 'exterior'):
                self.op.predict(psi, core, self.h, 0., .08)

    def test_quadrature_refusal(self):
        core = dict(j=np.array([56]), i=np.array([56]), advection=np.zeros(1),
                    outward=np.zeros(1))
        with patch.object(self.op, 'increments', return_value=(np.ones(1), np.ones(1))):
            with self.assertRaisesRegex(ValueError, 'area and boundary'):
                self.op.reference(core, self.h, 0.)

    def test_paired_counts_and_thresholds(self):
        exact = np.array([.5, .3, -1., -.2, 1., 1., 1.])
        start = np.array([1., -1., 2., 1., 0., -1., 1.])
        end = np.array([-1., 1., 1., -1., -1., 1e-6, 1.])
        c = self.driver.changes(exact, start, end, .5)
        self.assertEqual((c['introduced'], c['corrected'], c['retained']), (1, 2, 1))
        self.assertEqual((c['false_growth'], c['false_decay'], c['unpaired']), (1, 2, 2))
        self.assertEqual(c['strong']['introduced'], 1)
        self.assertEqual(c['strong']['corrected'], 0)
        self.assertEqual(c['strong']['unresolved'], 1)

    def test_stop_at_prerequisite_or_first_control(self):
        d = self.driver
        with patch.object(d.previous, 'run', return_value=({'stop': 'failed'}, {})), \
                patch.object(d, 'compare') as comparison:
            result, fields = d.run()
            self.assertEqual(result['stop'], 'R307 prerequisite failed')
            self.assertFalse(fields)
            comparison.assert_not_called()
        prior = dict.fromkeys(('prerequisites R304 R305 R306 density_kg_m3 nu_m2_s temperature_K '
                               'pressure_Pa core_per_s strong_per_s sign_limit_per_s quadrature_limit '
                               'area_order edge_order loop_limit rate_limit_per_s wide_bits pooled').split())
        prior['stop'] = d.COMPLETE
        with patch.object(d.previous, 'run', return_value=(prior, {})), \
                patch.object(d.op, 'fields', side_effect=ValueError('bad margin')) as first:
            result, fields = d.run()
            self.assertIn('bad margin', result['stop'])
            self.assertFalse(fields)
            first.assert_called_once()
