"""Controls specific to translating the same grid across different releases."""
from dataclasses import replace
import unittest

from physics_first.ring_calibration import Interval
from physics_first.ring_mixed import velocity_remainder
from physics_first.ring_transfer import CHANGES, RELEASES, validate
from physics_first.ring_transfer_check import agreement, inputs


class TransferMethods(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs, cls.results = inputs()

    def test_one_change_at_a_time(self):
        self.assertEqual(len(CHANGES), 6)
        self.assertEqual(set(CHANGES), set(RELEASES)-set(self.results))
        for label, row in RELEASES.items():
            n = sum(x != y for x, y in zip(row, RELEASES['nominal'], strict=True))
            self.assertEqual(n, int(label != 'nominal'))

    def test_reject_joint_or_mislabelled_release(self):
        label = 'tilt_low'
        row = self.refs.exact[label]
        case = self.refs.cases[label]
        for other in [replace(case, gap=.009), replace(case, gamma=.00396),
                      replace(case, tilt=.5), replace(case, core=.0018)]:
            with self.assertRaisesRegex(ValueError, 'identity'):
                validate(label, other, row, self.refs.front, self.refs.factor)
        for edited in [dict(row, role='calibration'), dict(row, fraction=.75), dict(row, effect=-1),
                       dict(row, pct=.45), dict(row, high_factor=1.08), dict(row, low_residual=-12)]:
            with self.assertRaises(ValueError):
                validate(label, case, edited, self.refs.front, self.refs.factor)

    def test_remainder_scaling(self):
        for n in (24, 28, 32):
            base = velocity_remainder(n, self.refs.cases['nominal'])
            for label in RELEASES:
                case = self.refs.cases[label]
                scaled = base*(case.gamma/.0036)*(.002/case.core)**(n+2)
                self.assertAlmostEqual(velocity_remainder(n, case)/scaled, 1., places=12)
        self.assertGreater(velocity_remainder(32, self.refs.cases['core_low']),
                           30*velocity_remainder(32, self.refs.cases['nominal']))

    def test_both_agreement_requirements(self):
        first = Interval.around(10., .1)
        second = Interval.around(10.01, .003)
        self.assertAlmostEqual(agreement(first, second, .02, 'ok').value, -.01)
        with self.assertRaisesRegex(ValueError, 'tight'):
            agreement(first, second, .005, 'tight')
        with self.assertRaisesRegex(ValueError, 'sensitivity'):
            agreement(Interval.around(10., .001), second, .02, 'disjoint')
