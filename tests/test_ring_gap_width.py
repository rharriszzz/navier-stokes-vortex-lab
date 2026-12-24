"""Independent examples for the fixed-correction transfer and its strict gates."""
from fractions import Fraction as F
from math import inf, nextafter
import unittest

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_gap_readings import trials
from physics_first.ring_gap_width import Transfer, full_charge, phase_value, selected
from physics_first.ring_gap_remainder import TERMS, check_sums, corrected
from physics_first.ring_mean_direct import Reading
from physics_first.ring_mixed import H
from physics_first.ring_offsets import PHASES
from physics_first.ring_offsets_check import fixed
from physics_first.ring_reconstruct import reconstruction
from physics_first.ring_width_range_check import Response


class FullCorrection(unittest.TestCase):
    def test_cubic_mean_with_wrong_width(self):
        # For g(x)=x³, the true mean is x³+w²x/4. A full-width
        # correction subtracts h²x/4, independently of cell position.
        xz = np.array([[.73, .22], [-.3, -.47], [.31, -.08], [0., .49]])
        for width in (0., .1875, .46875, H):
            for phase in ((0., .5), (.125, .875)):
                field = reconstruction(1.).sample(np.zeros(2), 1., (H, *phase),
                    lambda p: p**3+p*width**2/4)
                expected = xz**3+xz*(width**2-H**2)/4
                np.testing.assert_allclose(field.interpolate(xz), expected, atol=1e-14, rtol=0)
                np.testing.assert_allclose(field.independent(xz), expected, atol=1e-14, rtol=0)

    def test_direct_inventory(self):
        for ratio, count in [(0., 2), (1., 2), (3/8, 3), (15/16, 3)]:
            case = Reading('trial', ratio, (1.5, 2.25))
            samples = trials(case)
            self.assertEqual(len(samples), count)
            self.assertTrue(all(s.phase == case.phase for s in samples))
            self.assertEqual([s.width for s in samples], sorted({0., case.width, H}))

    def test_full_norm_keeps_prior_rounding(self):
        for row in selected('r365/nodes'):
            data = {k: float(row[k]) for k in ('length', 'refinement', 'primitive', 'projected',
                                               'remainder', 'numerical', 'tail', 'allowance')}
            v = full_charge(data)
            charge = F(data['length'])*F(17, 12)**2*sum(F(data[k]) for k in
                       ('refinement', 'primitive', 'projected', 'remainder'))
            self.assertGreaterEqual(F(v['full_charge']), charge)
            self.assertGreaterEqual(v['full_charge'], data['allowance'])
            self.assertGreaterEqual(v['full_numerical'], data['numerical'])
            self.assertGreaterEqual(v['full_tail'], data['tail'])
            with self.assertRaises(ValueError):
                full_charge(dict(data, projected=1e-4))

    def test_chord_wrap_uses_full_allowance(self):
        v = np.zeros((3, PHASES))
        v[2, -1], v[2, 0] = 2., 6.
        limit = dict(trapezoid=.01, assignment=.02, total=.12)
        response = Response(v, [None, None, limit], [None, None, .04])
        self.assertEqual(phase_value(response, 0.), response.at(0., 2))
        wrapped = phase_value(response, 1.-.5/PHASES)
        self.assertEqual(wrapped, phase_value(response, -.5/PHASES))
        self.assertEqual(wrapped.value, 4.)
        self.assertAlmostEqual(wrapped.error, .16)

    def test_endpoint_check_detects_a_lost_contribution(self):
        row = dict(center=1., rate_change=.25, value_shift=0., value_change=0., rate_shift=0.,
                   mixed=2.**-55, radius=.25, lower=nextafter(.75, -inf), upper=nextafter(1.25, inf))
        self.assertEqual(check_sums([row]), 1)
        with self.assertRaises(ValueError):
            check_sums([dict(row, upper=1.25)])

    def test_exact_repair_of_original_far_endpoint(self):
        records = selected('r375/original_sums')
        data = {k: np.array([float(r[k]) for r in records])
                for k in ('center', 'radius', 'lower', 'upper', *TERMS)}
        def entries(values):
            return [{k: v[j] for k, v in values.items()} for j in range(len(records))]
        with self.assertRaisesRegex(ValueError, 'residual endpoints'):
            check_sums(entries(data))
        i, = [i for i, r in enumerate(records) if r['ok']=='False']
        self.assertEqual((records[i]['side'], records[i]['origin'], records[i]['true_index']),
                         ('far', 'peak', '5'))
        def units(number):
            a, b = float(number).as_integer_ratio()
            self.assertEqual(2**71 % b, 0)
            return a*(2**71//b)
        radius = sum(units(data[k][i]) for k in TERMS)
        self.assertEqual(radius, 227648596006912529)
        self.assertEqual(units(data['radius'][i])-radius, -17)
        self.assertEqual(units(data['upper'][i])-units(data['center'][i])-radius, -1)
        repaired = corrected(data)
        self.assertEqual(check_sums(entries(repaired)), 0)
        self.assertGreater(units(repaired['upper'][i])-units(data['center'][i])-radius, 0)
        for k in ('center', *TERMS):
            np.testing.assert_array_equal(data[k], repaired[k])


class StrictTransfer(unittest.TestCase):
    def test_both_signs_and_unknown_rate(self):
        for d, e in ((.125, .25), (-.25, -.125), (-.125, .125)):
            rule = Transfer(fixed(-.625), fixed(.5), fixed(d), fixed(e))
            summary = rule.summary([])
            self.assertEqual(summary['enclosure'], 'sufficient')
            for j in range(33):
                lam = j/32
                low, high = rule.limits(lam)
                self.assertEqual(low.value, -.625-(1-lam)*e)
                self.assertEqual(high.value, .5-(1-lam)*d)
                self.assertLessEqual(summary['low_all'], low.low)
                self.assertGreaterEqual(summary['high_all'], high.high)
            for lam in (-.1, 1.01):
                with self.assertRaises(ValueError):
                    rule.limits(lam)

    def test_quarter_equality_on_either_side_is_inconclusive(self):
        for sign in (-1, 1):
            for down, up in ((.0625, 0.), (0., .0625)):
                c = sign*.75
                edge = Interval(c, c-down, c+up)
                ends = (edge, fixed(.2)) if sign < 0 else (fixed(-.2), edge)
                rule = Transfer(*ends, fixed(0.), fixed(0.))
                result = rule.summary([dict(decision='pass')])
                self.assertEqual(result['slack'], 0.)
                self.assertEqual(result['enclosure'], 'inconclusive')
                self.assertEqual(result['measured_misses'], 0)

    def test_sensitivity_at_point_can_block_a_transfer(self):
        rule = Transfer(fixed(-.75), fixed(-.5), fixed(.1), Interval(.1875, .125, .21875))
        result = rule.summary([dict(decision='pass')])
        self.assertGreater(result['low_all'], -1.)
        self.assertEqual((result['gate_true_mm'], result['gate']), (0., 'lower'))
        self.assertEqual(result['enclosure'], 'inconclusive')
        self.assertEqual(result['measured_misses'], 0)
        self.assertTrue(all(r['resolved'] for r in rule.conditions() if r['lam'] == 1))

    def test_resolved_miss_needs_observation(self):
        rule = Transfer(*map(fixed, (-.9, -.8, .1, .2)))
        self.assertLess(rule.summary([])['low_all'], -1.)
        self.assertEqual(rule.summary([])['measured_misses'], 0)
        self.assertEqual(rule.summary([dict(decision='fail')])['measured_misses'], 1)
        safe = Transfer(*map(fixed, (-.4, .2, .1, .2)))
        with self.assertRaises(ValueError):
            safe.summary([dict(decision='fail')])
