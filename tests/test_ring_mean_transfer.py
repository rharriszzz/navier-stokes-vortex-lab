"""Small controls for units, signs and common-width placement selection."""
import unittest

from physics_first.ring_calibration import Interval
from physics_first.ring_mean_transfer import CASES, FULL, POINT, signed_limits
from physics_first.ring_offsets_check import fixed


class WidthTransferTests(unittest.TestCase):
    def setUp(self):
        self.sides = dict(facing=dict(constant=fixed(2.), mixed=fixed(.1), zero=fixed(.6)),
                          far=dict(constant=fixed(-1.), mixed=fixed(.3), zero=fixed(.4)))

    def test_placement_in_both_limits(self):
        self.assertEqual(len(CASES), 5)
        self.assertEqual({(v.phase, v.width) for v in POINT},
                         {((p, q), 0.) for p in (0., .5) for q in (0., .5)})
        self.assertEqual((FULL.phase, FULL.width), ((0., .5), .5))

    def test_signed_constant_and_unsigned_residual(self):
        r = signed_limits(fixed(2.), fixed(-10.), self.sides)
        self.assertEqual(r['constant'], -60.)
        self.assertEqual(r['mixed'], 8.)
        self.assertEqual(r['zero'], 20.)
        self.assertLess(r['low_constant'], -60.)
        self.assertGreater(r['high_mixed'], 8.)
        for name in ('constant', 'mixed', 'zero'):
            for side in self.sides.values():
                side[name] = fixed(3.)*side[name]
        other = signed_limits(fixed(2.), fixed(-30.), self.sides)
        for name in ('constant', 'mixed', 'zero'):
            self.assertAlmostEqual(r[name], other[name])

    def test_error_propagation_for_cancelling_changes(self):
        for side in self.sides.values():
            side['constant'] = Interval.around(.01, .002)
        r = signed_limits(Interval.around(1., .01), Interval.around(-10., .3), self.sides)
        self.assertEqual(r['constant'], 0.)
        self.assertEqual(r['sign_constant'], 'unresolved')
        self.assertLess(r['low_constant'], -.04)
        self.assertGreater(r['high_constant'], .04)

    def test_reject_unresolved_or_reversed_scale(self):
        for factor, effect in ((fixed(1.), fixed(2.)), (fixed(-1.), fixed(-2.)),
                               (fixed(1.), Interval.around(-1., .25))):
            with self.assertRaisesRegex(ValueError, 'percentage scale'):
                signed_limits(factor, effect, self.sides)
