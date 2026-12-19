"""R330 control tests. No R325 pressure measurements here."""
from decimal import Decimal as D, localcontext
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from physics_first import water_repacking as op, water_repacking_check as check


class RepackingTests(TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS
        # For the first Jacobian, dT=(de-2dr)/4, dp=17dr+3de.
        self.a = op.Trace(1., 6., 998., 293., 23., 12., 2., 4., 17., 3., 1., 35.)
        self.b = op.Trace(-1., 1., 998., 293., 25., 16., 3., 8., 19., 2., .5, -17.)

    def test_inputs(self):
        check.inputs()
        with patch.dict(check.INPUTS, {'r329/failure.txt': 'edited'}):
            self.assertRaisesRegex(ValueError, 'changed input', check.inputs)

    def test_exceedance_uses_absolute_value_and_strict_limit(self):
        y = np.zeros(check.N)
        y[3], y[5], y[7] = -check.ARCHIVED, check.LIMIT, np.nextafter(check.LIMIT, 0)
        self.assertEqual(check.failures(y), [3, 5])

    def test_changed_missing_nonfinite_refused(self):
        for x in (0., np.nextafter(check.ARCHIVED, 0), np.nan, np.inf):
            self.assertRaises(ValueError, check.failures, np.full(check.N, x))
        self.assertRaises(ValueError, check.failures, [check.ARCHIVED])

    def test_exact_float_input(self):
        self.assertEqual(self.a._replace(dr=.1).x[0], D.from_float(.1))
        self.assertNotEqual(self.a._replace(dr=.1).x[0], D('.1'))

    def test_sign_shape_finiteness_and_last_bit(self):
        for x, y in [(0., -0.), ([1.], [[1.]]), (np.inf, np.inf), (1., np.nextafter(1., 0))]:
            self.assertRaises(ValueError, op.identical, x, y)

    def test_ordered_raw_substitutions(self):
        parts = op.substitutions(self.a, self.b)
        self.assertEqual(parts, dict(density=-34, energy=-15, pr_t=-2, pt=3,
                                     er_t=4, cv=-8, arithmetic=0))
        self.assertEqual(sum(parts.values()), -52)

    def test_decimal_budget_separates_location_evaluation_and_arithmetic(self):
        a, b = self.a, self.b._replace(pressure=-16.75)
        d = op.Reading(a, a.columns, a.columns)
        p = op.Reading(b, b.columns._replace(pr_t=D(23)), b.columns._replace(pr_t=D(26)))
        self.assertEqual(op.budget(d, p), dict(density=-34, energy=-15, smooth=-1,
                                               location=-3, evaluation=1, arithmetic=D('.25')))
        self.assertEqual(sum(op.budget(p, d).values()), D('51.75'))

    def test_raw_and_decimal_budgets_agree_when_both_states_have_errors(self):
        a, b = self.a._replace(pressure=34.99), self.b._replace(pressure=-16.98)
        d = op.Reading(a, b.columns, a.columns._replace(cv=D('3.7')))
        p = op.Reading(b, a.columns, b.columns._replace(pt=D('12.1')))
        delta = D.from_float(b.pressure)-D.from_float(a.pressure)
        for parts in (op.substitutions(a, b), op.budget(d, p)):
            self.assertLess(abs(sum(parts.values())-delta), D('1e-48'))

    def test_uniform(self):
        tr = op.trace(0., 0.)
        self.assertEqual((tr.pressure, tr.dtemp, tr.native, tr.rounding), (0, 0, 0, 0))
        self.assertTrue(all(v == 0 for v in op.substitutions(tr, tr).values()))

    def test_two_phase_midpoint_refused(self):
        self.assertRaisesRegex(ValueError, 'invalid liquid branch', op.trace, -.25, -5.)

    def test_fresh_liquid_and_crossed_inputs(self):
        a, b = op.trace(.125, 13.), op.trace(.25, -5.)
        cases = check.exchanges(a, b)
        self.assertEqual(cases['density_only'], op.trace(.25, 13.)._asdict())
        self.assertEqual(cases['energy_only'], op.trace(.125, -5.)._asdict())

    def test_phase_reflection(self):
        r = np.array([0., .01, .02, .01])
        pair = r, 2*r
        op.batches(op.Liquid(), pair, pair)
        self.assertRaises(ValueError, op.batches, op.Liquid(), (r, np.roll(r, 1)), pair)
