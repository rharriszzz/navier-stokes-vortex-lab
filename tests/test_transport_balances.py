"""Independent references for R313 work, moment arms and clipped faces."""
from fractions import Fraction as F
from math import factorial
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from physics_first import elliptic_face_rates as exact
from physics_first import elliptic_torque as ellipse
from physics_first import flux_work
from physics_first import transport_balances as op
from physics_first import transport_balances_check as driver
from physics_first.disk_circulation import Edges


class PeriodicTest(unittest.TestCase):
    def test_resonance_and_signed_fourth_moment(self):
        k = np.array([m[:2] for m in op.TRIAD])
        np.testing.assert_array_equal(k[0]+k[1], k[2])
        self.assertEqual(len(set(np.sum(k*k, axis=1))), 3)
        self.assertEqual(round(np.linalg.det(k[:2])), -5)
        quartic = 0
        for i, row in enumerate(op.MODE_WORK):
            freq = k[:, 1-i]
            self.assertEqual(sum(row), 0)
            self.assertEqual(row @ (freq**2), 0)
            quartic += int(row @ (freq**4))
        self.assertEqual(F(quartic, 32*360), F(-5, 16))

    def test_independent_segment_integral(self):
        # Form the velocities and gradients at quadrature nodes before multiplying.
        h, x, y = .23, .73, -.42
        z, weights = np.polynomial.legendre.leggauss(16)
        for i in (0, 1):
            px, py = x+i*z*h/2, y+(1-i)*z*h/2
            u = np.zeros((2, len(z)))
            gradient = np.zeros_like(u)
            for a, b, amp in op.TRIAD:
                phase = a*px+b*py
                d = amp*np.array([b, -a])
                u += np.outer(d, np.sin(phase))
                gradient += d[i]*np.outer([a, b], np.cos(phase))
            measured = op.waves(x, y, h, i, op.TRIAD, 1)
            self.assertAlmostEqual(measured[0], weights @ u[i]/2, places=13)
            self.assertAlmostEqual(measured[1], -weights @ (u*gradient).sum(axis=0)/2, places=13)

    def test_mode_work_by_projection(self):
        axis = np.arange(32)*np.pi/16
        x, y = np.meshgrid(axis, axis)
        for i in (0, 1):
            acc = op.waves(x, y, .4, i, op.TRIAD, 1)[3]
            for j, (a, b, amp) in enumerate(op.TRIAD):
                wave = amp*(b, -a)[i]*np.sin(a*x+b*y)
                self.assertAlmostEqual((wave*acc).mean(), op.MODE_WORK[i][j]/32, places=13)

    def test_reject_cubic_alias(self):
        with self.assertRaisesRegex(ValueError, 'alias'):
            op.periodic(12, 'triad')

    def test_triad_cancellation_and_reversal(self):
        point, forward, _ = op.periodic(64, 'triad')
        _, reverse, _ = op.periodic(64, 'reverse')
        self.assertAlmostEqual(point['averaging'][2], -45/128, places=13)
        self.assertAlmostEqual(point['short'][2], 45/128, places=13)
        for term in ('curvature', 'covariance', 'long', 'R302'):
            np.testing.assert_allclose(point[term], 0, atol=1e-13)
        self.assertLess(forward['sample'][2], -2e-5)
        self.assertGreater(forward['curvature'][2], 0)
        for method, _ in op.WEIGHTS:
            self.assertAlmostEqual(forward[method+'_error'][2], reverse['sample'][2], places=13)
            self.assertAlmostEqual(forward[method+'_grid'][2], 0, places=13)

    def test_shear_no_sampling_work(self):
        _, grid, info = op.periodic(64, 'shear')
        self.assertLess(info['reduced_max'], 1e-13)
        np.testing.assert_allclose(grid['sample'], 0, atol=1e-13)

    def test_density_sign_in_acceleration_coordinates(self):
        rng = np.random.default_rng(22)
        w = Edges(*rng.normal(size=(2, 9, 9)))
        zero = Edges(*(np.zeros_like(a) for a in w))
        row, _ = op.grid_budget(w, zero, {k: zero for k in op.TERMS}, 1.7, .2)
        for method, weight in op.WEIGHTS:
            state = flux_work.rates(w, 1.7, .2, weight=weight)
            ref = flux_work.power(w, state, .2)
            density = row[method+'_density']
            self.assertGreater(abs(density[2]), .001)
            self.assertAlmostEqual(density[2], -ref['density']/(.2**2*81), places=13)
            np.testing.assert_allclose(row[method+'_error']+density, 0, atol=1e-13)


class IsolatedTest(unittest.TestCase):
    def test_arms_and_component_sign(self):
        force = [np.zeros((5, 5)), np.zeros((5, 5))]
        force[0][3, 1] = 2.
        force[1][2, 4] = 3.
        y, x = np.indices((5, 5))
        result = op.integrals(force, force, .25, (x, y))
        np.testing.assert_array_equal(result, np.array([2, 3, 13, 6])/4)

    def test_full_and_partial_segments(self):
        # Axis-aligned ellipse. Clip a face at its known positive intercept.
        h = .003
        H = exact.hessian(0.)
        for i in (0, 1):
            a, b = ((ellipse.MAJOR, ellipse.MINOR) if i == 0 else (ellipse.MINOR, ellipse.MAJOR))
            p = np.full(3, a*.6)
            t = b*np.array([.2, .8, 1.2])
            mean, acc = op.segment(p, t, h, H, i, 16)
            nodes, weights = np.polynomial.legendre.leggauss(22)
            for k, fraction in enumerate((1., .5, 0.)):
                z = t[k]-h/2+h*fraction*(1+nodes)/2
                x, y = (p[k], z) if i == 0 else (z, p[k])
                u, rate, _, _ = exact.fields(x, y, H, 0.)
                for value, expected in ((mean[k], u[i]), (acc[k], rate[i])):
                    self.assertAlmostEqual(value, fraction*(weights @ expected)/2, places=13)

    def test_two_outside_endpoints_with_nonempty_chord(self):
        p = np.array([.8*ellipse.MAJOR])
        t = np.array([0.])
        H = exact.hessian(0.)
        mean, rate = op.segment(p, t, .04, H, 0, 16)
        double = op.segment(p, t, .08, H, 0, 16)[1]
        self.assertAlmostEqual(mean[0], 0., places=14)
        self.assertGreater(rate[0], 0.)
        self.assertAlmostEqual(rate[0]/double[0], 2., places=13)

    def test_signed_angular_coefficients(self):
        rho = 998.
        limit = ellipse.leading_coefficient(rho, -1/6, 22.5)
        self.assertLess(limit, 0.)
        for sign in (-1, 1):
            data = op.disk(sign*22.5, rho)
            for key, ratio in (('curvature', 2.), ('covariance', -1.), ('R302', 1.), ('R301', 0.)):
                self.assertAlmostEqual(data[key][3], ratio*sign*limit, places=13)
                np.testing.assert_allclose(data[key][:3], 0, atol=2e-13)

    def test_intermediate_ellipse_work_is_nonzero(self):
        radial = sum(coeff*F(factorial(k)*factorial(18), factorial(19+k))
                     for k, coeff in enumerate((1, -24, F(531, 2), -1100)))
        self.assertEqual(radial, F(7, 380))
        rho = 998.
        work = driver.averaging_work(rho, 22.5)
        self.assertGreater(work, .7)
        data = op.disk(22.5, rho)
        self.assertAlmostEqual(data['averaging'][2], work, places=13)
        self.assertAlmostEqual(data['short'][2], -work, places=13)
        self.assertAlmostEqual(driver.averaging_work(rho, -22.5), -work, places=13)

    def test_full_grid_matches_finite_cuts(self):
        h = driver.SPACINGS[0]
        rho = 998.
        data, info = op.compact(h, -22.5, rho)
        self.assertLess(info['velocity_error'], 1e-13)
        for k, weight in op.WEIGHTS:
            ref = ellipse.measure(ellipse.corners(h, -22.5), rho, h, float(weight))
            self.assertLess(abs(data[k+'_grid'][3]-ref['torque_cuts']), 1e-17)
        self.assertLess(abs(data['sample'][3]), 1e-17)
        self.assertGreater(data['R302_grid'][3], 0.)
        self.assertLess(data['R302_remainder'][3], 0.)

    def test_reject_insufficient_margin(self):
        with self.assertRaisesRegex(ValueError, 'margin'):
            op.compact(.0035, 0., 998.)

    def test_bad_signed_budget_is_rejected(self):
        _, row, _ = op.periodic(32, 'triad')
        row['R302_error'] *= -1
        with self.assertRaisesRegex(ValueError, 'signed_budget'):
            driver.balances(row, row, np.ones(3), {})

    def test_changed_prerequisite_stops_comparison(self):
        with TemporaryDirectory() as directory:
            target = Path(directory)/'r305/controls.json'
            target.parent.mkdir()
            target.write_text('{}')
            result = driver.run(Path(directory))
        self.assertIn('changed prerequisite', result['stop'])
        self.assertEqual(result['periodic'], [])
        self.assertEqual(result['ellipse'], [])
