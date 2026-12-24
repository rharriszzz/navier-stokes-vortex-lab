"""Strict inequalities, absent crossings and endpoint cases for fixed square means."""
from fractions import Fraction as F
import unittest

from physics_first.ring_calibration import Interval
from physics_first.ring_width_sites import boundaries, classify, common_pass, crossing, inequalities


def increasing(x):
    return (x, x+F(1, 8), x+F(1, 4))


class WidthSiteTests(unittest.TestCase):
    def test_endpoints_and_no_crossing(self):
        for a, status, width in [(0, 'endpoint', 0.), (F(-1, 4), 'endpoint', .5),
                                 (1, 'positive', None), (-1, 'negative', None)]:
            r = crossing('q', increasing(a))
            self.assertEqual((r['status'], r['lower_mm'], r['upper_mm']), (status, width, width))
        with self.assertRaises(ValueError):
            crossing('q', (0, 0, 1))

    def test_exact_boundary_is_unresolved(self):
        # m = μ/4 - 3/64. At a = 1/4, m = 1/64 = 4δ.
        t = dict(central=increasing(F(-3, 64)), miss_low=increasing(F(-2, 64)),
                 miss_high=increasing(F(-2, 64)), pass_low=increasing(F(-4, 64)),
                 pass_high=increasing(F(-4, 64)))
        for j, result in [(0, 'fail'), (249, 'unresolved'), (250, 'unresolved'), (251, 'pass')]:
            self.assertEqual(classify(t, F(j, 1000))['decision'], result)
        active, = [r for r in boundaries(t) if r['boundary'] == 'pass']
        self.assertLess(active['lower_mm'], .25)
        self.assertGreater(active['upper_mm'], .25)
        for x in [-.0001, .501]:
            with self.assertRaises(ValueError):
                classify(t, x)

    def test_blocked_crossings_and_full_sets(self):
        for start, status in [(.4, 'full'), (1.1, 'empty')]:
            p = [Interval.around(v, .001) for v in (start, start-.04, start-.08)]
            t = inequalities(p, [Interval(1, 1, 1)-abs(v) for v in p])
            self.assertFalse(any(r['boundary'] for r in boundaries(t)))
            self.assertEqual(common_pass({'test': t}, [])['status'], status)

    def test_domain_checks(self):
        for triple in [(1., .9, 0.), (1., 1.01, .9), (1., .999, .998)]:
            p = [Interval.around(v, .001) for v in triple]
            with self.assertRaises(ValueError):
                inequalities(p, [Interval(1, 1, 1)-abs(v) for v in p])
        with self.assertRaises(ValueError):
            inequalities([Interval(v, v, v) for v in (1., .9, .8)], [Interval(0, 0, 0)]*3)

    def test_asymmetric_limits(self):
        p = [Interval(x, x-.002, x+.004) for x in (1.03, 1., .97)]
        t = inequalities(p, [Interval(1, 1, 1)-abs(v) for v in p])
        rows = boundaries(t)
        self.assertEqual({r['test'] for r in rows if r['boundary']}, {'central', 'miss_low', 'pass_low'})
        for side in ('miss', 'pass'):
            self.assertAlmostEqual(abs(float(t[side+'_low'][1])), .016)
            self.assertAlmostEqual(abs(float(t[side+'_high'][1])), .008)

    def test_never_pass_due_to_one_sided_error(self):
        t = dict(central=increasing(F(-1, 5)), miss_low=increasing(1), miss_high=increasing(F(-1, 5)),
                 pass_low=increasing(-1), pass_high=increasing(F(-1, 5)))
        self.assertEqual([r['boundary'] for r in boundaries(t) if r['boundary']], ['central'])
        self.assertEqual(classify(t, .5)['decision'], 'unresolved')
        self.assertEqual(common_pass({'a': t}, [])['status'], 'empty')
