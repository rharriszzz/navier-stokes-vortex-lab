import unittest
from itertools import product

from physics_first.ring_calibration import Interval, calibration, evaluate, table
from physics_first.ring_radius_check import EVIDENCE
from physics_first.ring_sides import TOTAL


def exact(x):
    return Interval(x, x, x)


class CalibrationTests(unittest.TestCase):
    def test_fixed_row_and_both_errors(self):
        rows = table(EVIDENCE/'r351/comparison.csv')
        ref, = [r for r in rows if r['gap_mm'] == '8.0' and r['fraction'] == '0.5'
                and r['quantity'] == TOTAL]
        k = calibration(ref)
        self.assertEqual(k.value, float(ref['effect'])/float(ref['contrast']))
        for i, j in product((-1, 1), repeat=2):
            x = float(ref['effect'])+i*float(ref['error_effect'])
            y = float(ref['contrast'])+j*float(ref['error_contrast'])
            self.assertLessEqual(k.low, x/y)
            self.assertGreaterEqual(k.high, x/y)
        for bad in [dict(gap_mm=9), dict(fraction=.25), dict(quantity='flow_mm2_s'),
                    dict(error_effect=8), dict(contrast=0), dict(error_contrast=3)]:
            with self.assertRaises(ValueError):
                calibration(dict(ref, **bad))

    def test_absolute_value_spanning_zero(self):
        self.assertEqual(abs(Interval(-1, -2, 3)), Interval(1, 0, 3))
        self.assertEqual(abs(Interval(-2, -3, -1)), Interval(2, 1, 3))
        self.assertEqual(abs(Interval(2, 1, 3)), Interval(2, 1, 3))
        r = evaluate(exact(-10), exact(-8), Interval(1.25, 1.24, 1.26))
        self.assertEqual(r['sign_corrected_error'], 'unresolved')
        self.assertEqual(r['low_corrected_abs'], 0)
        self.assertAlmostEqual(r['high_gain'], 2.)
        self.assertAlmostEqual(r['low_gain'], 1.92)
        self.assertEqual(r['decision'], 'improved')

    def test_gain_decisions_and_boundary(self):
        for k, decision in [(1., 'unresolved'), (1.4, 'improved'), (1.5, 'unresolved'),
                            (1.6, 'degraded'), (.5, 'degraded')]:
            r = evaluate(exact(-10), exact(-8), exact(k))
            self.assertEqual(r['other_boundary'], 1.5)
            self.assertEqual(r['decision'], decision)
        # A positive gain with a positive lower endpoint can still fail the quarter test.
        r = evaluate(exact(-10), exact(-8), Interval(1.375, 1.325, 1.425))
        self.assertGreater(r['low_gain'], 0)
        self.assertEqual(r['decision'], 'unresolved')

    def test_denominators_and_invalid_inputs(self):
        for tiny in (exact(0), Interval(4, 3, 5), Interval(-4, -5, -3)):
            with self.assertRaises(ValueError):
                exact(1)/tiny
            self.assertIsNone(evaluate(tiny, exact(2), exact(1))['corrected_pct'])
            self.assertIsNone(evaluate(exact(2), tiny, exact(1))['other_boundary'])
        for bad in [(0, 1, 2), (0, -1, float('inf')), (float('nan'), 1, 2)]:
            with self.assertRaises(ValueError):
                Interval(*bad)

    def test_corners_and_repeated_uncertainties(self):
        for sign in (-1, 1):
            e = Interval.around(sign*7., .1)
            c = Interval.around(sign*6., .2)
            factor = Interval(1.15, 1.1, 1.17)
            r = evaluate(e, c, factor)
            for x, y, k, a, b, d in product((e.low, e.high), (c.low, c.high),
                                             (factor.low, factor.high), (e.low, e.high),
                                             (c.low, c.high), (e.low, e.high)):
                raw, residual = y-x, k*b-a
                for name, value in [('gain', abs(raw)-abs(residual)),
                                    ('corrected_error', residual), ('raw_error', raw),
                                    ('raw_pct', 100*raw/d), ('corrected_pct', 100*residual/d),
                                    ('other_boundary', 2*x/y-1)]:
                    self.assertLessEqual(r['low_'+name], value)
                    self.assertGreaterEqual(r['high_'+name], value)
