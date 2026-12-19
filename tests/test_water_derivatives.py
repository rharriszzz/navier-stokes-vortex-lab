"""R331 preflight. Includes an R325 reflection regression with a saved pressure."""
from decimal import Decimal as D, localcontext
from math import inf, nextafter, ulp
from unittest import TestCase
from unittest.mock import patch

from physics_first import water_derivatives as op, water_derivatives_check as check
from physics_first.isobar_curvature import Interval


class DerivativeTests(TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS

    def test_input_chain(self):
        check.inputs()
        with patch.dict(check.INPUTS, {'r330/phases.csv': 'changed'}):
            self.assertRaisesRegex(ValueError, 'changed input', check.inputs)

    def test_specific_energy_identity(self):
        # f = 5x + 7x²/2 + 3xy - 2y² with x = rho-2 and y = T-3.
        f = {(1, 0): D(5), (2, 0): D(7), (1, 1): D(3), (0, 2): D(-4)}
        jac = op.coefficients(D(2), D(3), f)
        self.assertEqual(jac, (48, 12, -4, 12))
        self.assertEqual((jac.pr_e, jac.pe), (52, 1))
        self.assertEqual(jac.pressure(D(1), D(8)), 60)

    def test_uncertain_rounding_refused(self):
        self.assertEqual(op.rounded(Interval(1, D(1)+D('1e-20'))), 1.)
        self.assertRaises(ValueError, op.rounded, Interval(1, nextafter(1., inf)))
        self.assertRaises(ValueError, op.rounded, Interval(inf))

    def test_bad_state_and_signs(self):
        self.assertRaises(ValueError, op.analytic, None, D(999), D(293))
        f = {(1, 0): Interval(0), (2, 0): Interval(1),
             (1, 1): Interval(1), (0, 2): Interval(1)}
        with patch.object(op, 'derivatives', return_value=f):
            self.assertRaisesRegex(ValueError, 'signs', op.analytic, None, D(998), D(293))

    def test_original_arithmetic_and_last_bit(self):
        h = dict(rho=998., er=-4., cv=12.)
        tr = op.Trace(1., 8., 998.5, 293.65, 48., 12., -4., 12., 52., 1., 1., 60.)
        op.verify_original(tr, h)
        for key in ('pressure', 'dtemp', 'rho_mid', 'temp_mid'):
            changed = tr._replace(**{key: nextafter(getattr(tr, key), inf)})
            self.assertRaises(ValueError, op.verify_original, changed, h)

    def test_cancellation_keeps_operation_order(self):
        # The rounded division precedes the second multiplication.
        dt, p = op.contract(1., -1., (1., 10., 0., 10.))
        self.assertEqual((dt, p), (-.1, 0.))
        self.assertNotEqual(D.from_float(dt)*10+1, 0)

    def test_signed_terms(self):
        tr = op.Trace(1., 8., 998.5, 293.65, 48., 12., -4., 12., 52., 1., 1., 60.)
        c = tr.columns
        shifted = c._replace(pr_t=D('49.5'))
        series = c._replace(pr_t=D('49.50000000000000001'))
        out = op.reading(tr, c, shifted, series, tuple(map(float, series)))
        self.assertEqual(out['location'], 1.5)
        self.assertEqual(out['series'], 1.e-17)
        self.assertEqual(out['coefficients'], -1.e-17)
        self.assertEqual(out['arithmetic'], 0.)
        self.assertEqual(out['error'], 1.5)
        self.assertEqual(out['pr_t_error'], -1.e-17)
        self.assertRaisesRegex(ValueError, 'sign', op.reading, tr, c, c, c,
                               (-100., 12., -4., 12.))

    def test_relative_checks_include_energy(self):
        c = op.Columns(*map(D, (48, 12, -4, 12)))
        self.assertEqual(len(check.relative_columns(c, c)), 6)
        self.assertRaises(ValueError, check.relative_columns, c, c._replace(er_t=D(-5)))

    def test_strict_limit_on_each_comparison(self):
        row = dict(phase=0, change=0., direct_error=0., direct_raw_error=0.,
                   packed_error=0., packed_raw_error=0.)
        for key in row.keys()-{'phase'}:
            for sign in (-1, 1):
                item = dict(row, **{key: sign*1.e-5})
                self.assertEqual(check.decision([item])['failures'][key], [0])
                item[key] = sign*nextafter(1.e-5, 0)
                self.assertTrue(check.decision([item])['passed'])

    def test_peak_includes_both_signs(self):
        rows = [dict(phase=k, value=v) for k, v in enumerate([3, 0, -3])]
        self.assertEqual(check.peak(rows, 'value'), dict(phases=[0, 2], signed=[3, -3]))

    def test_tie_requires_correct_side(self):
        lo = 998.
        a = op.Trace(ulp(lo)*2193/2048, 0., nextafter(lo, inf), 293., *([0.]*8))
        b = a._replace(dr=ulp(lo), rho_mid=lo)
        check.check_tie(a, b, dict(rho=lo))
        self.assertRaises(ValueError, check.check_tie, a, b._replace(dr=0.), dict(rho=lo))

    def test_uniform_water_both_precisions(self):
        args, _ = check.prior.setup()
        checks = {}
        evaluate = check.evaluator(args[0], checks)
        evaluate(args[3], check.prior.AMBIENT)
        result, _ = check.alternate(check.trace(0., 0.), args, evaluate, checks)
        self.assertEqual(evaluate.cache_info().currsize, 2)
        for key in ('pressure', 'error', 'dtemp', 'native_error'):
            self.assertEqual(result[key], 0)
        self.assertLess(checks['relative_er_t'], 1.e-12)

    def test_reflect_each_residual_against_its_own_reference(self):
        # Identical archived production readings at 38 and 90. The raw
        # Decimal midpoint references differ below the last binary place.
        args, _ = check.prior.setup()
        ref = check.replay.means()
        raw, *_ = check.replay.routes(ref, args[3], args[4])
        ideals, rows = [], []
        p = -44.77406128856819
        for k in (38, 38, 90):
            x = raw[0][k], raw[1][k]
            value = check.mid.evaluate(args[0], args[3], args[5], *x, check.prior.STEP)
            ideal = value.pressure(*x)
            ideals.append(ideal)
            error = float(D.from_float(p)-ideal)
            rows.append(dict(phase=k, direct_pressure=p, packed_pressure=p,
                             direct_raw_error=error, packed_raw_error=error))
        self.assertEqual(float(ideals[1]), float(ideals[2]))
        self.assertNotEqual(rows[1]['direct_raw_error'], rows[2]['direct_raw_error'])
        check.reflection(rows, ideals)
        for key in ('direct_pressure', 'packed_raw_error'):
            changed = dict(rows[1])
            changed[key] = nextafter(changed[key], inf)
            self.assertRaises(ValueError, check.reflection, [rows[0], changed, rows[2]], ideals)
        self.assertRaises(ValueError, check.reflection, rows, [*ideals[:2], ideals[2]+D('1e-17')])
