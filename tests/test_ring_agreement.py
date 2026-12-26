"""Algebra, signed comparisons and controls for R388."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_agreement import (Reading, compare, describe, examples, intersection,
                                          interval, limits, linear, verdict)
from physics_first.ring_agreement_check import index, trial
from physics_first.ring_retrace import Difference


def measured(x, y, e=0, f=0, d=0):
    return compare(Reading(F(x), F(e)), Reading(F(y), F(f)), F(y)-x, F(d))


class Band(unittest.TestCase):
    def test_same_units(self):
        self.assertEqual(interval(F(99)), (F(9900, 101), 100))
        self.assertEqual(interval(F(101)), (100, F(10100, 99)))
        self.assertEqual(intersection(F(101), F(99)), (100, 100))

    def test_exact_ties(self):
        for x, y in ((99, 101), (101, 99)):
            r = measured(x, y)
            self.assertEqual((r['decision'], r['percent'], r['best']), ('open', 1, 100))
            self.assertEqual(r['strict_low'], r['strict_high'])

    def test_immediately_around_tie(self):
        eps = F(1, 10**30)
        self.assertEqual(measured(101-eps, 99)['decision'], 'compatible')
        self.assertEqual(measured(101+eps, 99)['decision'], 'incompatible')

    def test_signed_linear_inequalities(self):
        self.assertEqual(linear(F(99), F(102)), (99, -501))
        self.assertEqual(linear(F(102), F(99)), (-501, 99))
        for x, y in product(map(F, (1, 50, 99, 101, 160)), repeat=2):
            lo, hi = intersection(x, y)
            self.assertEqual((lo-hi)*9999, 100*max(linear(x, y)))
            self.assertEqual(lo > hi, max(x, y)*99 > min(x, y)*101)

    def test_strict_both_directions(self):
        for m in (-4, 4):
            self.assertEqual(verdict(F(m), F(1)), 'open')
            self.assertEqual(verdict(F(m), F(10001, 10000)), 'open')
            self.assertEqual(verdict(F(m), F(9999, 10000)),
                             'compatible' if m < 0 else 'incompatible')
        self.assertRaises(ValueError, measured, 99, 100, e=F(99, 4))
        self.assertEqual(measured(99, 100, f=F(99, 4))['decision'], 'open')
        self.assertEqual(measured(99, 102, f=F(99, 4))['decision'], 'open')

    def test_no_ratio_blowup(self):
        self.assertEqual(limits(F(100), F(-2), F(1), F(1)), (0, F(25, 4)))
        self.assertEqual(limits(F(100), F(6), F(1), F(1)), (F(25, 13), F(125, 12)))
        self.assertRaises(ValueError, limits, F(8), F(3), F(1), F(1))

    def test_positive_enclosures(self):
        for v, e in ((0, 0), (-10, 0), (4, 1), (3, 1), (10, -1)):
            self.assertRaises(ValueError, Reading, F(v), F(e))
        self.assertRaises(ValueError, interval, F(0))
        self.assertRaises(ValueError, measured, 100, 101, d=-1)
        self.assertRaises(ValueError, measured, 100, 101, d=50)

    def test_wrong_subtraction(self):
        x, y = Reading(F(13), F(0)), Reading(F(14), F(0))
        self.assertRaises(ValueError, compare, x, y, F(-1), F(0))

    def test_quiet_error_in_both_readings(self):
        x, y, true = F(95), F(96), F(100)
        self.assertEqual(measured(x, y)['decision'], 'compatible')
        self.assertGreater(min(abs(100*(v/true-1)) for v in (x, y)), 1)

    def test_unequal_calibration(self):
        # The conclusion on raw readings need not hold if their scales differ.
        self.assertEqual(measured(90, 100)['decision'], 'incompatible')
        self.assertEqual(measured(90*F(10, 9), 100)['decision'], 'compatible')
        self.assertEqual(measured(100, 100)['decision'], 'compatible')
        self.assertEqual(measured(100, 100*F(11, 10))['decision'], 'incompatible')

    def test_common_calibration_scales_costs(self):
        baseline = measured(99, 102, F(1, 2), F(3, 4), F(1, 5))
        for k in (F(7, 11), F(1, 2**20), F(10**8)):
            r = measured(102*k, 99*k, k*F(3, 4), k/2, k/5)
            for a in ('lower', 'upper', 'best', 'radius', 'total', 'sum_cost', 'change_cost'):
                self.assertEqual(r[a], baseline[a]*k)
            for a in ('decision', 'percent', 'low_percent', 'high_percent'):
                self.assertEqual(r[a], baseline[a])

    def test_best_common_value(self):
        for a, b in ((100, 100), (90, 105), (99, 101), (2, 1)):
            x, y = F(a), F(b)
            *_, pct = describe(x+y, y-x)
            for offset in (-2, -1, 1, 2):
                effect = (x+y)/2+F(offset, 1000)
                peak = max(abs(100*(v/effect-1)) for v in (x, y))
                self.assertGreater(peak, pct)

    def test_exact_bounds_including_zero_crossing(self):
        for x, y in ((100, 100), (100, 101), (100, 104), (101, 100)):
            test = measured(x, y, 1, 2, F(1, 2))
            for a, b in product(range(-4, 5), repeat=2):
                p = 100*abs(y-x+F(a, 2))/(x+y+3*b)
                self.assertLessEqual(test['low_percent'], p)
                self.assertGreaterEqual(test['high_percent'], p)

    def test_fixed_difference_still_costs_twice_in_sum(self):
        data = {('facing', 'net'): {}, ('far', 'net'): {(0, 1): Difference(F(2), F(2), .1, .2)}}
        records = [Reading(F(100), F(2)), Reading(F(102), F(3))]
        r = trial(0, 1, 'paired', records, data)
        self.assertEqual((r['change'], r['sum_cost'], r['facing_cost'], r['change_cost']),
                         (2, 5, 0, F(.1)))
        self.assertEqual(r['radius'], 5+100*F(.1))
        self.assertEqual(trial(0, 1, 'separate', records, data)['change_cost'], F(.2))

    def test_controls(self):
        rows = list(examples())
        self.assertEqual(len(rows), 36)
        self.assertEqual({r['decision'] for r in rows}, {'incompatible', 'compatible', 'open'})

    def test_damaged_index(self):
        self.assertRaises(ValueError, index, [{'i': '1'}, {'i': '1'}], 'i')
