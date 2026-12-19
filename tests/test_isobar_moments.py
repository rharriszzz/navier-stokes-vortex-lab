"""R323. Independent point, finite-cut, orientation and precision checks."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from physics_first import isobar_moments_check as check
from physics_first.disk_circulation import Edges
from physics_first.isobar_moments import audit, centered, deposit, measure
from physics_first.isobar_pair import assemble
from physics_first.water_translation import Isobar


SPEEDS = F(1), F(1, 2)


class Isolated(TestCase):
    def setUp(self):
        self.states = check.budget.polynomial(3)
        self.exterior = tuple(x[2] for x in self.states)
        self.a, self.w = check.pattern(self.states, SPEEDS, 'horizontal')
        self.h = F(1)
        self.y = assemble(self.a, self.w, check.P0, self.h)

    def verify(self):
        audit(self.a, self.y, self.exterior, self.w, check.P0, self.h, True)

    def moments(self, origin=(0, 0)):
        return measure(self.a.rho, self.y, F(4), self.w, self.h, origin)

    def test_finite_deposit(self):
        x, y = (np.full((6, 8), F(n)) for n in (5, 8))
        x[2, 3] += 2
        y[2, 3] -= 3
        rate = deposit(Edges(x, y), (5, 8), F(1, 2))
        self.assertEqual(np.count_nonzero(rate), 3)
        self.assertEqual((rate[2, 3], rate[2, 4], rate[3, 3]), (2, 4, -6))

    def test_exact_cubic_mass_and_torque(self):
        self.verify()
        m = self.moments()
        self.assertEqual(m.excess_mass, -5)
        self.assertEqual(m.momentum, (-5, F(-5, 2)))
        self.assertEqual(m.error, (F(7, 15), F(37, 90)))
        self.assertEqual(m.cross, (F(-34, 15), F(-94, 45)))
        self.assertEqual(m.torque, F(-8, 45))
        self.assertEqual(m.pressure_peak, 0)
        self.assertEqual(m, self.moments((F(-7, 3), F(5, 6))))

    def test_centered_pressure_even_when_moments_are_correct(self):
        self.y = centered(self.a, self.w, check.P0, self.h)
        audit(self.a, self.y, self.exterior, self.w, check.P0, self.h, False)
        m = self.moments()
        self.assertEqual(m.error, (0, 0))
        self.assertEqual(m.torque, 0)
        # At the left C cell G(1)-G(4)-G'(4)(1-4) = 81.
        self.assertEqual(self.y.dp[6, 5], F(-81, 2))
        self.assertEqual(m.pressure_peak, F(81, 2))

    def test_centered_mechanics_through_quadratic(self):
        for degree in (1, 2):
            a, w = check.pattern(check.budget.polynomial(degree), SPEEDS, 'horizontal')
            y = assemble(a, w, check.P0, self.h)
            m = measure(a.rho, y, F(4), w, self.h)
            self.assertEqual(m.first_rate, m.momentum)
            self.assertEqual((m.torque, m.pressure_peak), (0, 0))
            self.assertTrue(np.array_equal(y.mass, y.stored))

    def test_pressure_and_moments_after_datum_shift(self):
        t = F(137, 5)
        shifted = assemble(self.a.shifted(t), self.w, check.P0, self.h)
        self.assertEqual(self.moments(), measure(self.a.rho, shifted, F(4), self.w, self.h))
        self.assertTrue(np.array_equal(shifted.dh-self.y.dh, t*self.y.dr))

    def test_scaling_and_axis_exchange(self):
        a, w = check.pattern(self.states, SPEEDS, 'exchanged')
        h = F(3, 7)
        y = assemble(a, w, check.P0, h)
        m = measure(a.rho, y, F(4), w, h)
        self.assertEqual(m.torque, F(8, 45)*h*h)
        self.assertEqual(m.error, (F(37, 90)*h*h, F(7, 15)*h*h))
        self.assertTrue(np.array_equal(y.dr*h, self.y.dr.T))

    def test_single_cell_moves_incorrectly_without_torque(self):
        a, w = check.pattern(self.states, SPEEDS, 'single')
        m = measure(a.rho, assemble(a, w, check.P0, self.h), F(4), w, self.h)
        self.assertEqual(m.error, (F(3, 5), F(3, 10)))
        self.assertEqual(m.torque, 0)

    def test_signs(self):
        shifts, _, _ = check.displacements(self.states, 3)
        cases = check.series(self.states, self.h, self.w, shifts, True)
        self.assertEqual([cases[k]['torque']*45 for k in check.CASES],
                         [-8, -8, 8, -8, 8, 0, 0, 0])
        self.assertEqual(cases['axial']['error'], (F(7, 15), 0))

    def test_seam_cannot_be_treated_as_isolated(self):
        check.check_seams(self.a, self.w, self.h, assemble, self.y)
        self.a = Isobar(*(np.roll(x, 7, axis=0) for x in self.a))
        self.y = assemble(self.a, self.w, check.P0, self.h)
        with self.assertRaisesRegex(ValueError, 'margin'):
            self.verify()

    def test_seam_comparison_detects_one_bad_cut(self):
        self.y.dual[1].x[7, 7] += 1
        with self.assertRaisesRegex(ValueError, 'wrap'):
            check.check_seams(self.a, self.w, self.h, assemble, self.y)

    def test_equal_boundary_bias_is_forbidden(self):
        self.y.momentum[1].x[:] += 1
        with self.assertRaisesRegex(ValueError, 'margin'):
            self.verify()

    def test_extra_layer_is_required(self):
        self.y.kinetic.x[1, 4] += 1
        with self.assertRaisesRegex(ValueError, 'margin'):
            self.verify()

    def test_zero_sum_bad_pressure(self):
        self.y.dp[6, 5] += 1
        self.y.dp[6, 7] -= 1
        with self.assertRaisesRegex(ValueError, 'pressure'):
            self.verify()

    def test_closed_loop_preserves_rates_but_changes_kinetic_flux(self):
        for f in (self.y.kinetic, self.y.total):
            f.x[6, 6] += 1
            f.y[6, 7] += 1
            f.x[7, 6] -= 1
            f.y[6, 6] -= 1
        with self.assertRaisesRegex(ValueError, 'shared kinetic flux'):
            self.verify()

    def test_missing_angular_load(self):
        self.y.dm.y[6, 6] += 1
        self.y.dm.y[6, 7] -= 1
        with self.assertRaisesRegex(ValueError, 'torque'):
            self.moments()
        with self.assertRaisesRegex(ValueError, 'acceleration'):
            self.verify()

    def test_missing_mass_moment(self):
        self.y.dr[6, 6] += 1
        self.y.dr[6, 7] -= 1
        with self.assertRaisesRegex(ValueError, 'mass moment'):
            self.moments()

    def test_inputs_and_bad_face_count(self):
        check.inputs()
        with patch.dict(check.INPUTS, {'r322/controls.json': '0'*64}):
            with self.assertRaisesRegex(ValueError, 'controls.json'):
                check.inputs()
        with self.assertRaisesRegex(ValueError, 'face count'):
            check.series(self.states, self.h, self.w, dict(CA=0, AB=0, BC=0), True)


class Water(TestCase):
    def test_three_intersections_and_torque_from_decimal_table(self):
        with (check.ROOT/'r320/isobar.csv').open() as f:
            rows = list(csv.DictReader(f))
        with localcontext() as ctx:
            ctx.prec = 65
            a, b, c = [(D(rows[i]['rho']), D(rows[i]['s']), D(rows[i]['slope']))
                       for i in (128, 64, 0)]

            def shift(left, right):
                r, s, q = left
                R, S, Q = right
                return (R*(S-Q)-r*(s-q))/(q-Q)-(r+R)/2

            sx = shift(c, a)+shift(a, b)+shift(b, c)
            sy = 2*(shift(c, a)+shift(b, c))
            tau = (sx-sy)/5120000
            states = Isobar(*(np.array([F(rows[i][k]) for i in (128, 64, 0)])
                              for k in Isobar._fields))
            grid, speeds = check.pattern(states, check.budget.SPEEDS, 'horizontal')
            h = F(1, 100)
            result = assemble(grid, speeds, check.P0, h)
            m = measure(grid.rho, result, states.rho[2], speeds, h)
            self.assertLess(abs(check.prior.decimal(m.torque)-tau), D('1e-18'))
            self.assertTrue(m.error[0] > m.error[1] > 0 and m.torque < 0)
            self.assertEqual(m.pressure_peak, 0)

    def test_uncertainty_accounts_for_repeated_faces(self):
        bounds = dict(CA=F(1), AB=F(4), BC=F(2))
        result = check.sensitivity(bounds, F(2), SPEEDS, dict(error=(28, -13), torque=-14))
        self.assertEqual(result['error'], [28, 12])
        self.assertEqual(result['torque'], 14)
        self.assertEqual(result['resolved'], [False, True, False])

    def test_unresolved_denominator(self):
        a = check.prior.point(check.budget.polynomial(1), 0)
        with self.assertRaisesRegex(ValueError, 'slope gap'):
            check.uncertainty(a, a, F(0))
