"""R329 midpoint pressure, force comparison and preflight checks."""
from decimal import Decimal as D, localcontext
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from physics_first import water_averages as avg, water_force as force
from physics_first import water_midpoint as op, water_midpoint_check as check


class MidpointTests(TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS
        self.jac = op.Columns(D(23), D(12), D(2), D(4))
        self.rho = np.array(list(map(D, (4, 6, 8, 6))))
        self.energy = np.array(list(map(D, (-1, 0, 8, 0))))

    def test_digests(self):
        check.inputs()
        with patch.dict(check.INPUTS, {'r328/phases.csv': 'other'}):
            self.assertRaisesRegex(ValueError, 'changed input', check.inputs)

    def test_total_energy_and_datum(self):
        for shift in (0, 65536, -65536):
            dr, de = op.increments(self.rho, self.energy, D(6), shift)
            np.testing.assert_array_equal(dr, [-2, 0, 2, 0])
            np.testing.assert_array_equal(de, [D('-.25'), 0, 1, 0])

    def test_invalid_means(self):
        for r in (self.rho[:-1], self.rho[:, None], 0*self.rho, -self.rho):
            with self.assertRaises(ValueError):
                op.increments(r, self.energy, D(6))

    def test_column_transform_at_fixed_energy(self):
        self.assertEqual(self.jac.pr_e, 17)
        self.assertEqual(self.jac.pe, 3)
        self.assertEqual(self.jac.pressure(1, 0), 17)
        self.assertEqual(self.jac.pressure(0, -3), -9)
        self.assertEqual(self.jac.pressure(3, -17), 0)

    def test_tangent_temperature_not_endpoint_average(self):
        # e = 2 dr + 4 dT + dT². With dr=1 and de=14 the true final
        # temperature increment is 2, while the tangent increment is 3.
        class Example:
            def pressure_energy(self, r, t):
                x, y = r-4, t-op.AMBIENT
                return 23*x+12*y, 2*x+4*y+y*y

        mid = op.evaluate(Example(), D(4), self.jac, D(1), D(14), check.STEP)
        self.assertEqual(mid.rho, D('4.5'))
        self.assertEqual(mid.temp, op.AMBIENT+D('1.5'))
        self.assertEqual(mid.jacobian.cv, 7)
        check.gap(mid.pressure(D(1), D(14)), 23+144/D(7), check.BALANCE)

    def test_derivative_refusal(self):
        class Bad:
            def pressure_energy(self, r, t):
                return r+t, -t

        for step in (D(0), check.STEP):
            with self.assertRaises(ValueError):
                op.columns(Bad(), D(5), op.AMBIENT, step)

    def test_negative_thermal_slope_is_only_a_polynomial_control(self):
        class Quadratic:
            def pressure_energy(self, r, t):
                x, y = r-4, t-op.AMBIENT
                return 7*x+11*y+(x+3*y)**2, 2*x+4*y

        r, t = D('3.5'), op.AMBIENT-D('.5')
        with self.assertRaisesRegex(ValueError, 'positive liquid'):
            op.columns(Quadratic(), r, t, check.STEP)
        self.assertEqual(op.Columns(D(3), D(-1), D(2), D(4)).pressure(-1, -6), -2)

    def test_signed_cubic_and_exact_quadratic(self):
        checks = check.manufactured()
        self.assertEqual(len(checks), 6)
        self.assertLess(max(checks.values()), check.BALANCE)

    def test_binary64_is_preserved_exactly(self):
        x = check.decimal([.1, -.1])
        self.assertGreater(x[0], D('.1'))
        self.assertEqual(x[0], D.from_float(.1))
        self.assertEqual(sum(x), 0)

    def test_uniform_liquid_and_independent_path(self):
        args, reference = check.setup()
        self.assertGreater(reference['pr_e'], 2.e6)
        self.assertLess(reference['series'], 1.e-12)
        checks = check.uniform(args)
        self.assertEqual(checks['path'], checks['inversion'])
        self.assertEqual(checks['inversion'], reference['pressure'])
        for name in ('production', 'decimal', 'mechanics'):
            self.assertEqual(checks[name], 0.)

    def test_bad_phase_or_compressibility_refused(self):
        class State:
            def update(self, *args):
                pass

            def phase(self):
                return check.CP.iphase_liquid

            def cvmass(self):
                return 1.

            def isothermal_compressibility(self):
                return -1.

        with self.assertRaisesRegex(ValueError, 'branch'):
            check.liquid_derivatives(State(), None, 1., 2.)

    def test_sign_floor(self):
        a = np.array(list(map(D, ('1e-12', '-1', '2', '3'))))
        b = np.array(list(map(D, ('2', '0', '-1', '1'))))
        self.assertEqual(op.comparison(a, b, 1.e-11), dict(same=1, opposite=1, unresolved=2))
        self.assertRaises(ValueError, op.comparison, a, b[1:], 1.e-11)

    def test_opposition_and_reversal_are_different(self):
        a = np.array([D(1), D(1), D(1), D(1)])
        b = np.array([D(-2), D('-.5'), D(0), D(1)])
        result = op.budget(a, b, a+b, 1.e-11)
        self.assertEqual(result['full_vs_added']['opposite'], 2)
        self.assertEqual(result['full_vs_midpoint']['opposite'], 1)
        self.assertEqual(result['cross'], -.75)
        self.assertEqual(result['square_residual'], 0.)

    def test_three_fields_use_the_same_face_mass(self):
        p = self.energy
        q = self.rho**2
        saved = force.measure(self.rho, p, avg.LENGTH/4)
        fields, checks, _ = check.mechanics(self.rho, p, p+q, saved)
        self.assertEqual(max(checks['r328'].values()), 0.)
        for group in fields.values():
            np.testing.assert_array_equal(group['rho_x'], saved['rho_x'])
            np.testing.assert_array_equal(group['rho_y'], saved['rho_y'])
        self.assertEqual(fields['added']['accel_x'][-1], 4/(avg.LENGTH/4))
        self.assertEqual(fields['added']['accel_y'][-2], 8/(avg.LENGTH/4))
        self.assertTrue(all(v == 0 for v in fields['added']['circulation']))

    def test_corrupt_r328_seam_refused(self):
        saved = force.measure(self.rho, self.energy, avg.LENGTH/4)
        saved['accel_y'][-1] += 1
        with self.assertRaisesRegex(ValueError, 'independent check'):
            check.mechanics(self.rho, self.energy, self.energy, saved)

    def test_limiting_force_and_zero_curl_at_fixed_density(self):
        modes = np.array([[D(3), D(0)], [D(0), D(2)]])
        kappa = 2*avg.PI/avg.LENGTH
        for n in (16, 32):
            fields = op.leading(modes, n)
            self.assertEqual(max(abs(fields['curl'])), 0)
            for m, axis in enumerate(('x', 'y'), 1):
                expected = np.array([2*m*kappa*avg.sine((D(k)+D(m)/2)/n)/3
                                     for k in range(n)])
                check.gap(fields['accel_'+axis], expected, 1.e-40)

    def test_limiting_loop_has_two_fewer_powers_than_r328(self):
        modes = np.array([[D(3), D(0)], [D(1), D(0)], [D(0), D(2)]])
        errors = []
        for n in (32, 64, 128):
            r = np.array([3+avg.cosine(D(k)/n) for k in range(n)])
            p = np.array([2*avg.cosine(D(2*k)/n) for k in range(n)])
            actual = force.measure(r, p, avg.LENGTH/n)
            errors.append(max(abs(actual['circulation']-op.leading(modes, n)['circulation'])))
        for coarse, fine in zip(errors, errors[1:]):
            self.assertTrue(55 < coarse/fine < 75)

    def test_rms_and_unresolved_order(self):
        fields = force.measure(self.rho, 0*self.energy, avg.LENGTH/4)
        fields['accel_x'][1], fields['accel_y'][2] = D(6), D(-8)
        first = check.describe(fields, {})
        self.assertEqual(first['accel']['rms'], 5)
        finer = check.describe({k: v/4 for k, v in fields.items()}, first)
        self.assertEqual(finer['accel']['order'], 2)
        self.assertIsNone(finer['curl']['order'])
