"""Physical normalization, conservation, signs and stopping rules for R306."""
import importlib.util
import unittest
from unittest.mock import patch

import numpy as np


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'requires the water control environment')
class EnstrophyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import elliptic_enstrophy_check
        cls.driver = elliptic_enstrophy_check
        cls.op = cls.driver.budget
        cls.h = cls.driver.previous.H
        water = cls.driver.previous.Liquid()
        cls.rho, cls.nu = water.rho, water.mu/water.rho

    def test_continuum_and_direct_viscous_integrals(self):
        for nu in (self.nu, 2*self.nu):
            ref = self.driver.reference(nu)
            self.assertLess(max(ref['scaled_errors'].values()), self.driver.ROUNDOFF)
            self.assertAlmostEqual(ref['z'], .0286963550055454, delta=2e-16)
            self.assertAlmostEqual(ref['rate_per_s']*self.nu/nu, -.316211271009792, delta=2e-15)
            self.assertLess(ref['quadrature']['viscous'], 0)
            self.assertLess(ref['quadrature']['dissipation'], 0)

    def test_coordinate_scaling_at_fixed_stream_amplitude(self):
        # Doubling both semiaxes divides vorticity by four and multiplies area by four.
        ellipse = self.op.ellipse
        z, loss = self.op.continuum(self.nu)
        with patch.object(ellipse, 'MAJOR', 2*ellipse.MAJOR), \
                patch.object(ellipse, 'MINOR', 2*ellipse.MINOR):
            check = self.op.quadrature(self.nu)
            self.assertAlmostEqual(check['z']/z, .25, delta=1e-14)
            self.assertAlmostEqual(check['dissipation']/loss, 1/16, delta=1e-14)

    def test_nonzero_face_density_rate_matters_to_the_scalar(self):
        # One horizontal edge of speed 2 between two loops gives Z = 4.
        # m' = 3, r' = 1, rho = 4 give u' = 1/4 and Z' = 1.
        edges = self.op.Edges
        def field(value):
            u = np.zeros((4, 5))
            u[1, 2] = value
            return edges(u, np.zeros((3, 6)))
        self.assertAlmostEqual(self.op.scalar_derivative(field(2), 4, field(3), field(1)), 1.)
        self.assertAlmostEqual(self.op.scalar_derivative(field(2), 4, field(3), field(0)), 3.)

    def test_compact_single_corner_and_finite_stress(self):
        # The discrete Laplacian of one impulse has coefficients (-4,1,1,1,1).
        psi = np.zeros((17, 19))
        psi[8, 8] = 3.
        h, nu = .25, .125
        for weight in (0., -1/6):
            row = self.op.measure(psi, 2., nu, h, weight)
            self.assertEqual(row['z'], 10*9/h**2)
            self.assertEqual(row['circulation'], 0.)
            self.assertEqual(row['advection'], 0.)
            self.assertAlmostEqual(row['viscous'], -112*9*nu/h**4)
            self.assertEqual(row['viscous'], row['dissipation'])
            self.assertAlmostEqual(row['scalar']['total'], row['viscous'])

    def test_signed_transport_and_reflection_at_original_spacing(self):
        for weight, sign in ((0., -1), (-1/6, 1)):
            plus, minus = [self.op.measure(self.op.ellipse.corners(self.h, angle),
                                           self.rho, self.nu, self.h, weight)
                           for angle in (22.5, -22.5)]
            self.assertGreater(sign*plus['advection'], 0)
            self.assertAlmostEqual(plus['advection'], -minus['advection'], delta=1e-16)
            for key in ('z', 'viscous'):
                self.assertAlmostEqual(plus[key], minus[key], delta=1e-16)
            for row in (plus, minus):
                self.assertLess(row['viscous'] + row['advection'], 0)
                self.assertAlmostEqual(row['viscous'], row['dissipation'], delta=1e-16)

    def test_distinct_normalizations_and_order(self):
        exact = dict(z=5., viscous=-10., rate_per_s=-2.)
        coarse = dict(z=4., advection=2., viscous=-8., total=-6., angle_deg=22.5)
        fine = dict(z=4.75, advection=.5, viscous=-9.5, total=-9., angle_deg=22.5)
        self.driver.compare(coarse, exact, None)
        self.driver.compare(fine, exact, coarse)
        self.assertEqual(coarse['relative_errors'], dict(advection=.2, viscous=.2,
                                                        total=.4, fractional=.25))
        for name in ('z', 'advection', 'viscous', 'total'):
            self.assertAlmostEqual(fine['order'][name], 2.)

    def test_reject_discarded_faces_and_inadequate_margin(self):
        for axis, index in [(0, (7, -1)), (1, (-1, 7))]:
            e = self.op.Edges(*np.zeros((2, 13, 15)))
            e[axis][index] = 1e-30
            with self.assertRaisesRegex(ValueError, 'discarded face'):
                self.op.interior(e)
        psi = np.zeros((13, 15))
        psi[2, 7] = 1e-30
        with self.assertRaisesRegex(ValueError, 'zero margin'):
            self.op.measure(psi, self.rho, self.nu, self.h, 0.)

    def test_stop_before_or_during_measurement(self):
        d = self.driver
        prior = dict(prerequisites={}, R304='static comparison complete', stop='failed',
                     density_kg_m3=self.rho, viscosity_Pa_s=self.nu*self.rho,
                     pressure_Pa=101325., temperature_K=293.15)
        with patch.object(d.previous, 'run', return_value=prior), \
                patch.object(self.op, 'measure') as measure:
            self.assertEqual(d.run()['stop'], 'R305 prerequisite failed')
            prior['stop'] = 'static comparison complete'
            with patch.object(self.op, 'continuum', return_value=(1., -1.)):
                self.assertEqual(d.run()['stop'], 'continuum reference failed')
            measure.assert_not_called()
        row = self.op.measure(self.op.ellipse.corners(2*self.h, 0.), self.rho, self.nu, 2*self.h, 0.)
        row['scalar']['viscous'] *= -1
        with patch.object(d.previous, 'run', return_value=prior), \
                patch.object(self.op, 'measure', return_value=row) as measure:
            result = d.run()
            self.assertTrue(result['stop'].endswith('failed control'))
            self.assertGreater(row['scaled_errors']['scalar_viscous'], d.ROUNDOFF)
            measure.assert_called_once()
