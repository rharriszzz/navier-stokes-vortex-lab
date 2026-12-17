"""Independent integrals, finite-volume controls and stop paths for R305."""
import importlib.util
import unittest
from unittest.mock import patch

import numpy as np


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'requires the water control environment')
class EllipseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import elliptic_torque_check
        cls.driver = elliptic_torque_check
        cls.op = cls.driver.ellipse

    @staticmethod
    def metric(angle):
        c, s = np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))
        axes = np.array([[c, -s], [s, c]]) @ np.diag([.024, .016])
        return axes, np.linalg.inv(axes @ axes.T)

    def test_integrate_velocity_and_cartesian_hessian_on_disk(self):
        # Polynomial integrals in q and trigonometric polynomials in azimuth.
        # No use of the reduced sin(4 theta) formula inside the quadrature.
        op = self.op
        rho, weight = 997., -1/6
        q, w = np.polynomial.legendre.leggauss(10)
        q = (q[:, None]+1)/2
        phi = np.arange(32)*np.pi/16
        unit = np.stack([np.sqrt(q)*np.cos(phi), np.sqrt(q)*np.sin(phi)])
        for angle in (0., 13., 22.5, -22.5, 45., 67.5):
            axes, g = self.metric(angle)
            x, y = np.einsum('ij,jkl->ikl', axes, unit)
            gx, gy = 2*np.einsum('ij,jkl->ikl', g, [x, y])
            d, dd = 8*op.C*(1-q)**7, -56*op.C*(1-q)**6
            u, v = -d*gy, d*gx
            xy = dd*gx*gy + 2*d*g[0, 1]
            difference = dd*(gx**2-gy**2) + 2*d*(g[0, 0]-g[1, 1])
            area = np.linalg.det(axes)*np.pi*w[:, None]/64
            moment = rho*np.sum(area*(x*v-y*u))
            coefficient = rho*weight/2*np.sum(area*xy*difference)
            self.assertAlmostEqual(moment/op.angular_momentum(rho), 1., delta=3e-14)
            self.assertAlmostEqual(coefficient, op.leading_coefficient(rho, weight, angle),
                                   delta=3e-14)

    def test_face_means_by_integrating_velocity_and_check_center_vorticity(self):
        op, h = self.op, self.driver.H
        _, g = self.metric(22.5)
        from physics_first.cylinder_spreading import oseen
        self.assertAlmostEqual(16*op.C*np.trace(g), oseen(np.array([0.]), 0.)[1][0])
        psi = op.corners(h, 22.5)
        self.assertEqual(psi.shape, (225, 225))
        flow = op.stream(psi, h)
        t, w = np.polynomial.legendre.leggauss(8)
        for i, j in [(0, 0), (12, -8), (-18, 23)]:
            for component in (0, 1):
                xy = np.array([[i], [j]]) + np.eye(2)[component, :, None]/2
                xy = h*(xy + np.eye(2)[1-component, :, None]*t/2)
                q = (xy*(g @ xy)).sum(axis=0)
                self.assertLess(q.max(), 1)
                grad = 16*op.C*(1-q)**7*(g @ xy)
                expected = w @ (-grad[1] if component == 0 else grad[0])/2
                self.assertAlmostEqual(flow[component][112+j, 112+i], expected, delta=2e-15)

    def test_positive_spin_at_both_tilts_and_opposite_torques(self):
        op, h = self.op, self.driver.H
        rho = 998.
        for angle, sign in [(22.5, -1), (-22.5, 1)]:
            row = op.measure(op.corners(h, angle), rho, h, -1/6)
            self.assertGreater(row['angular_momentum'], 0)
            self.assertGreater(sign*row['torque_rates'], 0)
            self.assertAlmostEqual(row['torque_rates']/row['torque_cuts'], 1., delta=1e-10)
            self.assertAlmostEqual(row['torque_rates']/row['prediction']['torque'], 1.,
                                   delta=1e-10)
            ratio = row['torque_rates']/(op.leading_coefficient(rho, -1/6, angle)*h**2)
            self.assertAlmostEqual(ratio, 1., delta=.01)

    def test_symmetry_and_one_interval_zeros(self):
        op, h, rho = self.op, 2*self.driver.H, 998.
        for angle, weight in [(0., -1/6), (45., -1/6), (22.5, 0.)]:
            row = op.measure(op.corners(h, angle), rho, h, weight)
            residuals = self.driver.residuals(row, rho, h, weight, angle)
            self.assertIn('zero', residuals)
            self.assertLess(max(residuals.values()), self.driver.ROUNDOFF)

    def test_wrong_reflection_or_missing_long_crossing_detected(self):
        op, h, rho = self.op, self.driver.H, 998.
        row = op.measure(op.corners(h, 22.5), rho, h, -1/6)
        row['cuts']['yx']['long_once'] /= 2
        errors = self.driver.residuals(row, rho, h, -1/6, -22.5, row)
        self.assertGreater(errors['opposite_torque'], self.driver.ROUNDOFF)
        self.assertGreater(errors['links_yx'], self.driver.ROUNDOFF)

    def test_reject_misaligned_square_or_active_seam(self):
        op, h = self.op, self.driver.H
        with self.assertRaisesRegex(ValueError, 'half side'):
            op.corners(h*1.01, 0.)
        psi = op.corners(h, 0.)
        psi[0, 20] = 1e-15
        with self.assertRaisesRegex(ValueError, 'zero margin'):
            op.measure(psi, 998., h, -1/6)

    def test_stop_before_or_during_comparison(self):
        d = self.driver
        prior = dict(prerequisites={}, stop='stream original R302 failed control')
        with patch.object(d.previous, 'run', return_value=prior), patch.object(self.op, 'measure') as run:
            self.assertEqual(d.run()['stop'], 'R304 prerequisite failed')
            run.assert_not_called()
        prior['stop'] = 'static comparison complete'
        row = self.op.measure(self.op.corners(2*d.H, 0.), d.Liquid().rho, 2*d.H, 0.)
        row['local_errors']['work_1'] = 1.
        with patch.object(d.previous, 'run', return_value=prior), \
                patch.object(self.op, 'measure', return_value=row) as run:
            report = d.run()
            self.assertTrue(report['stop'].endswith('failed control'))
            self.assertGreater(row['scaled_errors']['work_1'], d.ROUNDOFF)
            run.assert_called_once()
