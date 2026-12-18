"""Local physical reference, signed contributions and failure handling for R307."""
import importlib.util
import unittest
from unittest.mock import patch

import numpy as np


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'requires the water control environment')
class CirculationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import elliptic_circulation_check
        from physics_first.liquid_imex import Liquid
        cls.driver = elliptic_circulation_check
        cls.op = cls.driver.local
        cls.ellipse = cls.op.ellipse
        cls.h = cls.driver.SPACINGS[0]
        water = Liquid()
        cls.rho, cls.nu = water.rho, water.mu/water.rho

    def test_center_limit_and_viscosity(self):
        zero = np.zeros(1)
        h = 1e-7
        for scale in (1., 2.):
            gamma, adv, diff = self.op.area_integrals(zero, zero, h, 22.5, scale*self.nu)
            self.assertAlmostEqual(gamma[0]/h**2/self.ellipse.OMEGA, 1., delta=2e-10)
            self.assertLess(abs(adv[0]/gamma[0]), 1e-14)
            self.assertAlmostEqual(diff[0]/gamma[0], scale*self.op.center_rate(self.nu), delta=2e-10)

    def test_flux_points_out_of_a_fixed_square_with_negative_advection(self):
        x, y = np.array([.004, .004]), np.array([.002, -.002])
        area = self.op.area_integrals(x, y, self.h, 0., self.nu)
        edge = self.op.edge_integrals(x, y, self.h, 0., self.nu)
        self.assertGreater(area[1, 0], 0)
        self.assertLess(area[1, 1], 0)
        self.assertGreater(edge[1, 1], 0)
        np.testing.assert_allclose(area, edge*np.array([[1], [-1], [1]]), rtol=2e-12)

    def test_full_square_support_and_true_core(self):
        j, i = self.op.interior_squares(self.h, 22.5)
        x, y = self.op.centers(j, i, self.h)
        c, s = np.cos(np.pi/8), np.sin(np.pi/8)
        for dx in (-.5, .5):
            for dy in (-.5, .5):
                a, b = x+self.h*dx, y+self.h*dy
                q = ((c*a+s*b)/.024)**2 + ((c*b-s*a)/.016)**2
                self.assertLess(q.max(), 1)
        data, report = self.op.reference(self.h, 22.5, self.nu)
        self.assertLess(report['selected'], report['interior'])
        self.assertTrue(np.all(data['gamma']/self.h**2 >= self.op.CORE))
        self.assertLess(max(report['quadrature_errors'].values()), self.op.QUADRATURE)
        with patch.object(self.op, 'edge_integrals', return_value=np.zeros((3, 1))):
            with self.assertRaisesRegex(ValueError, 'inconsistent'):
                self.op.reference(self.h, 22.5, self.nu)

    def test_true_denominator_and_signed_correction(self):
        data = dict(gamma=2., loop=1.5, transport=5., outward=-4., stress=-.25, diffusion=-.5)
        rates = self.op.rates(data)
        self.assertEqual(rates, dict(bias=-.25, exact=-.25, material=.375,
                                     transport_error=.5, stress_error=.125, error=.625))
        data.update(transport=4., stress=-.5)
        self.assertEqual(self.op.rates(data)['error'], 0.)

    def test_unresolved_near_zero_signs_and_worst_locations(self):
        t = self.op.SIGN_LIMIT
        exact = np.array([-1., .2, t, -t, -2., 3., .1, -.1])
        grid = np.array([.1, -2., -1., 2., t, -t, .1, -.1])
        growth, decay, unresolved = self.op.signs(exact, grid)
        np.testing.assert_array_equal(np.flatnonzero(growth), [0])
        np.testing.assert_array_equal(np.flatnonzero(decay), [1])
        np.testing.assert_array_equal(np.flatnonzero(unresolved), [2, 3, 4, 5])
        data = dict(i=np.arange(8), j=np.arange(8), gamma=np.ones(8), loop=np.ones(8),
                    diffusion=exact, stress=grid, advection=-exact, outward=exact, transport=-exact)
        row = self.driver.summarize(data, self.h, .5, None)
        self.assertEqual(row['fractions']['wrong'], .25)
        self.assertEqual(row['strongest_reversal']['i'], 0)
        self.assertEqual(row['worst_decay']['i'], 1)
        self.assertEqual(row['strong']['false_growth'], 1)
        self.assertEqual(row['strong']['false_decay'], 0)

    def test_reflection_checks_each_term_and_indices(self):
        op = self.op
        plus = dict(i=np.array([3, 6]), j=np.array([51, 60]))
        minus = dict(i=np.array([6, 3]), j=np.array([51, 60]))
        np.testing.assert_array_equal(op.reflected_indices(minus, plus, self.h), [1, 0])
        minus['i'][0] += 1
        with self.assertRaisesRegex(ValueError, 'reflected core'):
            op.reflected_indices(minus, plus, self.h)
        for key in ('advection', 'outward', 'transport', 'stress', 'diffusion', 'loop', 'gamma'):
            sign = -1 if key in ('advection', 'outward', 'transport') else 1
            op.residuals({key: 2.}, {key: 2.*sign}, 2., reflected=True)
            with self.assertRaisesRegex(ValueError, 'reflection'):
                op.residuals({key: 2.}, {key: -2.*sign}, 2., reflected=True)

    def test_paired_counts_exclude_uncertain_and_duplicate_prefixes(self):
        rows = [dict(prefix='a_', h_m=self.h)]*2
        fields = dict(a_gamma=np.ones(5), a_loop=np.ones(5), a_outward=np.zeros(5),
                      a_diffusion=np.ones(5), a_stress=np.ones(5),
                      a_R301=np.array([-2., -2., 0., -2., -1.]),
                      a_R302=np.array([0., -2., -2., -1., -2.]))
        result = self.driver.pooled(rows, fields, .5)
        self.assertEqual(result['total'], 5)
        for key in ('corrected', 'retained', 'introduced'):
            self.assertEqual(result[key], 1)
        self.assertEqual(result['R302']['unresolved'], 1)
        self.assertEqual(result['R302']['strong_reversed'], 3)

    def test_local_grid_against_stream_laplacian_and_extended_precision(self):
        op = self.op
        data, _ = op.reference(self.h, -22.5, self.nu)
        psi = self.ellipse.corners(self.h, -22.5)
        wide = op.extended_corners(self.h, -22.5)
        j, i = data['j'], data['i']
        loop = psi[j+1, i]+psi[j-1, i]+psi[j, i+1]+psi[j, i-1]-4*psi[j, i]
        for weight in (0., -1/6):
            grid = op.sample(psi, self.rho, self.nu, self.h, weight, data)
            np.testing.assert_allclose(grid['loop'], loop, atol=1e-18, rtol=0)
            repeat = op.sample(wide, self.rho, self.nu, self.h, weight, data)
            op.residuals(grid, repeat, data['gamma'])

    def test_stop_on_prerequisite_or_local_failure(self):
        d = self.driver
        prior = dict(prerequisites={}, R304=d.COMPLETE, R305=d.COMPLETE, stop='failed',
                     density_kg_m3=self.rho, nu_m2_s=self.nu, temperature_K=293.15, pressure_Pa=101325)
        with patch.object(d.previous, 'run', return_value=prior), \
                patch.object(self.op, 'reference', side_effect=ValueError('bad reference')) as ref:
            self.assertEqual(d.run()[0]['stop'], 'R306 prerequisite failed')
            ref.assert_not_called()
            prior['stop'] = d.COMPLETE
            result, fields = d.run()
            self.assertIn('bad reference', result['stop'])
            self.assertFalse(fields)
            ref.assert_called_once()
