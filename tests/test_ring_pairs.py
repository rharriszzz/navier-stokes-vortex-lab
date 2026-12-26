"""Method and refusal tests for R385. No archived outcomes are assumed."""
from collections import Counter
from fractions import Fraction as F
from math import pi
from types import SimpleNamespace
import unittest

from physics_first.ring_calibration import Interval
from physics_first.ring_grid_check import PERCENT
from physics_first.ring_outline_measure import PRIMARY, Measurement
from physics_first.ring_pairs import PAIRS, assignment, cancellation, corner, evaluate, resolve
from physics_first.ring_pairs_check import aggregate
from physics_first.ring_pairs_controls import analytic
from physics_first.ring_pairs_forward import divided_pair
from physics_first.ring_velocity_margins import margins

O, L, R, D, U = (0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)


class Assignment(unittest.TestCase):
    def test_cartesian_product_and_sizes(self):
        self.assertEqual(len(PAIRS), len(set(PAIRS)))
        self.assertEqual(Counter(assignment(a, b)['group'] for a, b in PAIRS), dict(
            zero=1, facing_only=4, far_only=4, equal=4, opposite=4, different_axes=8))

    def test_mean_and_difference_recover_both_shifts(self):
        for a, b in PAIRS:
            r = assignment(a, b)
            for i, axis in enumerate(('x', 'z')):
                half = r['relative_d'+axis+'_um']/2
                mean = r['mean_d'+axis+'_um']
                self.assertEqual((mean+half, mean-half), (a[i], b[i]))

    def test_no_diagonal_or_new_offset(self):
        for bad in ((1, 1), (0, 2), (0, -.5)):
            for args in ((O, bad), (bad, O)):
                with self.assertRaisesRegex(ValueError, 'unlisted'):
                    assignment(*args)

    def test_mixed_difference_does_not_require_oddness(self):
        def f(d):
            x, z = d
            return 3*x - 4*z + 17*x*x + 2*z*z
        values = {(a, b): f(a)-5*f(b)+7 for a, b in PAIRS}
        self.assertNotEqual(f(L), -f(R))
        self.assertTrue(all(corner(values, a, b) == 0 for a, b in PAIRS))
        values[L, U] += F(1, 2**85)
        self.assertEqual(corner(values, L, U), F(1, 2**85))
        self.assertEqual(corner(values, U, L), 0)

    def test_missing_single_is_not_zero(self):
        with self.assertRaises(KeyError):
            corner({(L, D): 4, (O, O): 2}, L, D)

    def test_nonlinear_disk_terms(self):
        x = 1/1000
        f, g = analytic(R, O)
        self.assertAlmostEqual(f/pi, 2*x+3*x*x)
        self.assertAlmostEqual(g/pi, 4*x+3*x*x)
        self.assertAlmostEqual((analytic(R, O)[0]+analytic(L, O)[0])/pi, 6*x*x, places=15)
        self.assertAlmostEqual(analytic(R, U)[1]/pi, 2*x-3*x*x, places=15)
        for a, b in PAIRS:
            self.assertEqual(analytic(a, b), tuple(-v for v in analytic(b, a)))


class DividedWeights(unittest.TestCase):
    def setUp(self):
        self.q = {1: (2, 3), 2: (-5, 4)}
        self.r = {2: (2, -3), 3: (-1, 0)}
        self.u = {1: (2, -1), 2: (-3, 5), 3: (7, 8)}
        self.base = {k: (F(2), F(-1)) for k in self.u}
        # Facing down and far right. Shared address 2 gets -q-r.
        delta = {1: (-2, -3), 2: (3, -1), 3: (1, 0)}
        self.w = {k: (F(2)+F(i, 500), F(-1)+F(j, 500)) for k, (i, j) in delta.items()}

    def test_partial_overlap_and_different_axes(self):
        result = divided_pair(D, R, self.q, self.r, self.w, self.base, self.u)
        self.assertEqual(result['delta'], F(-1-14+7, 500))
        self.assertEqual(result['divided'], result['delta'])
        self.assertEqual(result['weight_error_mm'], 0)

    def test_nonzero_far_step_with_fixed_facing(self):
        result = divided_pair(O, D, {1: (0, 0)}, {1: (5, -2)},
                              {1: (F(5, 500), F(-2, 500))}, {1: (0, 0)}, {1: (8, 7)})
        self.assertEqual(result['divided'], F(26, 500))

    def test_sign_error_detected_even_at_zero_velocity(self):
        with self.assertRaisesRegex(ValueError, 'coefficient'):
            divided_pair(D, L, self.q, self.r, self.w, self.base, {k: (0, 0) for k in self.u})

    def test_missing_address_refused(self):
        del self.u[3]
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            divided_pair(D, R, self.q, self.r, self.w, self.base, self.u)

    def test_moving_weight_on_unchanged_side_refused(self):
        with self.assertRaisesRegex(ValueError, 'fixed outline'):
            divided_pair(O, R, self.q, self.r, self.w, self.base, self.u)


class Decisions(unittest.TestCase):
    def setUp(self):
        self.row = dict(assumed_mm='0.5')
        for k, v in [('factor', 1.), ('effect', -100.), ('estimate', -99.25), ('pct', -.75)]:
            for p in ('', 'low_', 'high_'):
                self.row[p+k] = str(v)
        self.scale = PERCENT*Interval(1., 1., 1.)/Interval(-100., -100., -100.)
        self.sample = SimpleNamespace(meta=lambda: dict(case='fixture', width_mm=0.))

        def items(base, changes):
            return {d: Measurement(net={PRIMARY: F(base)+v}, common={PRIMARY: float(v)},
                                   paired_cost=.001 if d != O else 0.,
                                   separate_cost=.01 if d != O else 0.)
                    for d, v in changes.items()}

        self.parts = {'facing': items(-100.25, {O: 0, L: F(1, 2), R: F(-3, 4)}),
                      'far': items(-1., {O: 0, D: F(1, 2), U: F(-1, 2)})}

    def outcome(self, a, b, model='paired'):
        return evaluate(self.row, self.scale, self.sample, self.parts, a, b, model)

    def explain(self, a, b):
        results = {p: self.outcome(*p) for p in ((a, b), (O, b), (a, O))}
        return cancellation(results, a, b)

    def test_zero_preserves_original_limits(self):
        r = self.outcome(O, O)
        self.assertEqual(r.response['cost'], 0)
        self.assertEqual((r.summary['low_pct'], r.summary['high_pct']), (-.75, -.75))

    def test_fixed_side_has_zero_added_cost(self):
        for model, cost in [('paired', .001), ('separate', .01)]:
            for a, b, ca, cb in ((O, U, 0, cost), (L, O, cost, 0)):
                r = self.outcome(a, b, model)
                self.assertEqual((r.response['facing_cost'], r.response['far_cost']), (ca, cb))
                self.assertEqual(r.summary['decision'], 'fail')

    def test_missing_and_spurious_costs_refused(self):
        for d, charge in ((L, 0.), (O, .001)):
            self.parts['facing'][d].paired_cost = charge
            with self.assertRaisesRegex(ValueError, 'section change cost'):
                self.outcome(d, U)

    def test_reinforcing_changes(self):
        r = self.outcome(L, U)
        self.assertEqual(r.response['delta_pct'], -1)
        self.assertEqual(r.summary['decision'], 'fail')
        self.assertEqual(self.explain(L, U)['direction'], 'reinforce')

    def test_equal_and_opposite_contributions_keep_both_costs(self):
        r = self.outcome(L, D)
        self.assertEqual(r.response['delta_pct'], 0)
        self.assertGreater(r.response['cost'], .002)
        self.assertEqual(r.summary['change_sign'], 'unresolved')
        self.assertTrue(self.explain(L, D)['hides_single_miss'])
        self.assertFalse(self.explain(L, D)['hides_large_change'])

    def test_baseline_hides_large_change(self):
        r = self.explain(R, D)
        self.assertEqual(r['total_points'], F(5, 4))
        self.assertFalse(r['hides_single_miss'])
        self.assertTrue(r['hides_large_change'])

    def test_unresolved_single_distinguished_from_miss(self):
        item = self.parts['facing'][L]
        item.net[PRIMARY] -= F(1, 4)
        item.common[PRIMARY] = .25
        r = self.explain(L, D)
        self.assertTrue(r['single_unresolved'])
        self.assertFalse(r['hides_single_miss'])

    def test_open_strict_boundary_on_each_side_in_both_directions(self):
        original = Interval(-.25, -.26, -.23)
        for name, m in margins(original).items():
            cost = F(1, 64)
            distance = 4*(max(m.center-m.low, m.high-m.center)+cost)
            for sign, state in [(1, 'pass'), (-1, 'fail')]:
                for step, expected in ((0, 'unresolved'), (F(1, 2**80), state)):
                    shift = sign*(distance+step)-m.center
                    delta = shift if name == 'lower' else -shift
                    _, verdict = resolve({}, original, delta, cost)
                    self.assertEqual(verdict['decision'], expected)
                    self.assertEqual(verdict['decision_clearance'] is None, step == 0)

    def test_invalid_model_and_duplicate_observation_refused(self):
        with self.assertRaisesRegex(ValueError, 'charge model'):
            self.outcome(O, D, 'shared')
        with self.assertRaisesRegex(ValueError, 'repeated observation'):
            aggregate({(O, D, 'paired'): [(self.outcome(O, D).summary, {})]*10})
