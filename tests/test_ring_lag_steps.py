"""R432. Boundary examples for a fixed direction band and paired opposite steps."""
from argparse import ArgumentTypeError
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
from unittest.mock import patch
import unittest

from physics_first.ring_lag_edges import offsets
from physics_first.ring_lag_edges_regions import decisions
from physics_first.ring_lag_report_regions import minimum
from physics_first.ring_lag_steps import (Answer, FULL, H, HALF, Interval, Region, SQUARE, Step,
                                         bounds, calibrate, magnitudes, readings, realize, region)
from physics_first.ring_lag_steps_audit import Target, compare, evaluate
from physics_first.ring_lag_steps_cases import A, B, N, P, TINY, U, bracket, exact, report, scenarios
from physics_first.ring_lag_steps_query import calibration, main, pair, query
from tests import ring_lag_steps_oracle as direct

CASES = {name: (steps, target) for name, steps, target in scenarios()}
X, Y, Z, W = map(F, ('.1', '.15', '.2', '.3'))


def run(name, **kwargs):
    return compare(*CASES[name], **kwargs)


def admits(zones, m, p):
    return sum(z.admits(F(m), F(p)) for z in zones)


def cost(masks):
    return minimum(masks, {1425}) if masks is not None else None


def costs(name):
    return tuple(cost(r.union) for r in run(name).values())


def lines(name, **kwargs):
    return query(*CASES[name], **{'measurement': 'combined', **kwargs})


class Steps(unittest.TestCase):
    def test_empty_history_and_exact_known_limits(self):
        self.assertEqual(calibrate([]), (SQUARE,))
        self.assertEqual(realize([], 0, H), ())
        for m, p in product((0, X, Z, H), repeat=2):
            z, = calibrate([], edges=(m, p))
            self.assertEqual(z.point(), (m, p))
            self.assertEqual(z[:2], ((m, m, True, True), (p, p, True, True)))

    def test_zero_never_resolves(self):
        for a, b in direct.PAIRS:
            expected = (SQUARE,) if a == b == U else ()
            self.assertEqual(calibrate([exact(0, a, b)]), expected)

    def test_both_raw_half_steps_use_only_the_negative_edge(self):
        for a, b in direct.PAIRS:
            t = exact(H, a, b)
            self.assertEqual(readings(t), ((HALF,),)*3)
            for m, p in product((0, H-TINY, H), repeat=2):
                d = U if m == H else N
                expected = int(a == b == d)
                self.assertEqual(admits(calibrate([t]), m, p), expected)
                self.assertEqual(bool(magnitudes(t, m, p)[2]), bool(expected))

    def test_half_step_and_ordinary_unresolved_options_are_disjoint(self):
        steps, _ = CASES['B-half-option']
        regions = calibrate(steps)
        self.assertEqual(len(regions), 2)
        for m, p in product((0, X-TINY, X, H-TINY, H), repeat=2):
            self.assertEqual(admits(regions, m, p), int(m == H or min(m, p) >= X))
        self.assertEqual(realize(steps, H, 0), ((H, H),))

    def test_all_four_ordinary_answer_pairs(self):
        for u, v in direct.PAIRS:
            for m, p in product((0, X-TINY, X, X+TINY, H), repeat=2):
                expected = (U if p >= X else P, U if m >= X else N)
                self.assertEqual(admits(calibrate([exact(X, u, v)]), m, p), int((u, v) == expected))

    def test_exact_opposites_and_zero_error(self):
        t = bracket(0, H, P, X, 0, N, -X, 0)
        self.assertEqual(calibrate([t]), calibrate([exact(X, P, N)]))
        wrong = bracket(0, H, P, X, 0, N, -X-TINY, 0)
        self.assertFalse(calibrate([wrong]))
        self.assertEqual(realize([wrong], 0, 0, separate=True), ((X, X+TINY),))
        self.assertRaises(ValueError, realize, [wrong], 0, 0)

    def test_each_reading_must_fit_the_issued_bracket(self):
        steps, _ = CASES['B-step-outside']
        self.assertEqual(readings(*steps), ((), (), ()))
        self.assertFalse(calibrate(steps, separate=True))

    def test_just_one_common_magnitude(self):
        steps, _ = CASES['B-one-point']
        self.assertEqual(readings(steps[-1])[-1], ((Z, Z, True, True),))
        self.assertEqual(realize(steps, X, Y), ((X, X), (Z, Z)))
        self.assertFalse(calibrate(steps, edges=(Z, Y)))
        self.assertTrue(calibrate(steps, edges=(Z, Y), separate=True))
        revised, _ = CASES['B-no-point']
        self.assertFalse(readings(revised[-1])[-1])
        self.assertFalse(calibrate(revised))
        self.assertTrue(calibrate(revised, separate=True))

    def test_three_disconnected_components(self):
        steps, _ = CASES['B-three-pieces']
        self.assertEqual(readings(*steps)[2], ((0, X/2, True, True), (Y, X+Y, True, True),
                                              (W+X/2, H, True, True)))
        zones = calibrate(steps)
        self.assertEqual(len(zones), 3)
        self.assertEqual([z.order for z in zones], ['p<m']*3)
        self.assertTrue(admits(zones, Y-TINY, X/2-TINY))
        self.assertFalse(admits(zones, Y-TINY, X/2))
        self.assertTrue(admits(zones, Y, X/2))
        self.assertTrue(admits(zones, H, H-TINY))
        self.assertFalse(admits(zones, H, H))
        self.assertEqual(magnitudes(*steps, H, W)[-1], ((W+X/2, H, True, False),))

    def test_reflection_away_from_half(self):
        a, _ = CASES['B-three-pieces']
        b, _ = CASES['B-three-reflected']
        for m, p in direct.probes(direct.cuts_of(*a)):
            self.assertEqual(admits(calibrate(a), m, p), admits(calibrate(b), p, m))
            self.assertEqual(magnitudes(*a, m, p)[-1], magnitudes(*b, p, m)[-1])

    def test_almost_half_and_both_readings_at_minus_half(self):
        t = bracket(0, H, P, -H, TINY, N, -H, TINY)
        self.assertEqual(readings(t)[-1], ((H-TINY, H, True, True),))
        self.assertEqual(magnitudes(t, H-TINY, 0)[-1], ((H-TINY, H, False, False),))
        self.assertEqual(realize([t], 0, 0), ((H-TINY/2,)*2,))

    def test_wrong_sign_on_the_forward_step_requires_the_seam(self):
        steps, _ = CASES['B-wrong-sign']
        self.assertFalse(calibrate(steps))
        self.assertEqual(realize(steps, 0, 0, separate=True), ((H, 0),))

    def test_whole_circle_still_requires_one_true_value(self):
        steps, _ = CASES['full-error']
        self.assertEqual(readings(*steps), ((FULL,),)*3)
        self.assertEqual(magnitudes(*steps, X, Y)[-1], ((X, Y, False, True),))
        self.assertFalse(magnitudes(*steps, X, X)[-1])
        self.assertEqual(magnitudes(*steps, 0, H)[-1], ((0, H, False, False),))

    def test_nonexact_or_reversed_inputs(self):
        t = exact(0, U, U)
        for x in (-TINY, H+TINY, .2, True, '1/8', None):
            self.assertRaises(ValueError, Answer, U, 0, x)
            self.assertRaises(ValueError, Step, 0, x, t.forward, t.backward)
            self.assertRaises(ValueError, Step, x, H, t.forward, t.backward)
            self.assertRaises(ValueError, magnitudes, t, 0, x)
            self.assertRaises(ValueError, calibrate, (), edges=(x, 0))
        for x in (H, -H-TINY, 0.0, True):
            self.assertRaises(ValueError, Answer, P, x, X)
        self.assertRaises(ValueError, Step, Y, X, t.forward, t.backward)
        self.assertRaises(ValueError, Answer, 'wrong', 0, 0)
        self.assertRaises(ValueError, Step, 0, H, (U, 0, 0), t.backward)
        self.assertRaises(ValueError, calibrate, [t.forward])
        self.assertRaises(ValueError, calibrate, [t], edges=[0])
        self.assertRaises(ValueError, calibrate, [t], separate=1)
        self.assertRaises(ValueError, realize, [t], 0, 0, separate='False')
        self.assertRaises(ValueError, realize, [], 0.0, 0)
        self.assertRaises(ValueError, bounds, (), close=1)

    def test_exact_target_validation(self):
        for values in ((X, 0, Z, U, 0, X), (-H-TINY, H, Z, U, 0, X),
                       (0, 0, H+TINY, U, 0, X), (0, 0, H, 'either', 0, X),
                       (0, 0, X, U, H, 0), (0, 0, X, P, -H, -TINY)):
            self.assertRaises(ValueError, Target, *values)
        for i in (0, 1, 2, 4, 5):
            values = [0, 0, 0, U, 0, 0]
            values[i] = 0.0
            self.assertRaises(ValueError, Target, *values)


class FixedBand(unittest.TestCase):
    def test_nonempty_projections_do_not_imply_consistent_pair(self):
        x = Interval(X, Y, True, True)
        a = region(x, x, 'm<p')
        b = region(x, x, 'p<m')
        self.assertEqual(a[:2], ((X, Y, True, False), (X, Y, False, True)))
        self.assertFalse(a.meet(b))
        self.assertTrue(bounds((a,))[0].meet(bounds((b,))[0]))
        self.assertRaises(ValueError, region, x, x, 'both')

    def test_strict_order_drops_redundant_bounds(self):
        x = Interval(X, Y, True, False)
        y = Interval(Y, W, True, True)
        self.assertEqual(region(x, y, 'm<p'), Region(x, y))
        self.assertIsNone(region(x, y, 'p<m'))
        contact = Interval(Y, Y, True, True)
        self.assertEqual(region(y, contact), Region(y, contact))
        self.assertIsNone(region(y, contact, 'm<p'))
        both = region(contact, y, 'm<p')
        self.assertEqual(both.point(), (Y, (Y+W)/2))

    def test_opposed_directions_require_opposite_strict_orders(self):
        steps, _ = CASES['B-contradiction']
        u, v = (calibrate([x]) for x in steps)
        self.assertEqual((u[0].order, v[0].order), ('m<p', 'p<m'))
        self.assertFalse(calibrate(steps))
        self.assertTrue(admits(calibrate(steps, separate=True), X, X))
        self.assertTrue(admits(bounds(u), X, X))
        self.assertTrue(admits(bounds(v), X, X))

    def test_contradictory_repeated_exact_steps(self):
        self.assertTrue(all(not r.zones for r in run('B-exact-conflict').values()))

    def test_repeating_equivalent_answers(self):
        self.assertEqual(run('B-ordered'), run('B-repeat'))

    def test_magnitude_is_common_only_within_each_pair(self):
        steps, _ = CASES['B-different']
        self.assertLess(steps[0].hi, steps[1].lo)
        (x, y), (s, t) = realize(steps, X/2, W)
        self.assertTrue(x == y < s == t)

    def test_order_permutation_and_queries_with_iterators(self):
        for steps, t in CASES.values():
            forward = compare(steps, t)
            reverse = compare(reversed(steps), t)
            for mode, audit in forward.items():
                back = reverse[mode]
                self.assertEqual((audit.state, audit.union), (back.state, back.union))
                self.assertEqual(bounds(audit.zones), bounds(back.zones))

    def test_no_limits_created_for_empty_history_set(self):
        for mode in ('paired', 'bounds', 'closed'):
            r = run('B-no-point')[mode]
            self.assertEqual(r.state, 'impossible history')
            self.assertEqual(r.pieces, ())
            self.assertIsNone(r.joint)

    def test_impossible_target_preserves_the_calibration(self):
        r = run('B-impossible')['paired']
        self.assertTrue(r.zones and r.pieces)
        self.assertEqual(r.state, 'impossible target')
        self.assertTrue(all(x.masks is None for x in r.pieces))
        self.assertEqual(r.zones, run('B-strict')['paired'].zones)
        self.assertEqual(costs('B-strict'), ('0',)*4)

    def test_fixed_edges_can_disprove_history_or_just_target(self):
        self.assertEqual(run('B-paired', edges=(X, Z))['paired'].state, 'impossible history')
        self.assertEqual(run('B-impossible', edges=(X, Y))['paired'].state, 'impossible target')
        self.assertEqual(run('B-paired', edges=(X, Y))['paired'].state, 'possible')

    def test_empty_list_recovers_the_previous_answer(self):
        for _, target in CASES.values():
            for m, p in product((0, X, H), repeat=2):
                r = evaluate(calibrate([], edges=(m, p)), target)
                self.assertEqual(r.union, decisions(*target.at(m, p)))
                self.assertEqual(r.joint, None if r.union is None else (m, p))

    def test_possible_edges_are_closed_under_coordinatewise_maximum(self):
        for steps, _ in CASES.values():
            for split in (False, True):
                regions = calibrate(steps, separate=split)
                for a, b in product(regions, repeat=2):
                    m, p = map(max, zip(a.point(), b.point(), strict=True))
                    self.assertEqual(admits(regions, m, p), 1)
                    realize(steps, m, p, separate=split)

    def test_open_bounds_need_no_extreme_point(self):
        r = run('B-paired')['paired']
        self.assertFalse(admits(r.zones, Z, Z))
        self.assertTrue(all(X <= x < Z for x in r.joint))
        t = CASES['B-paired'][1]
        self.assertEqual(decisions(*t.at(*r.joint)), r.union)

    def test_one_band_realizes_the_full_union(self):
        for steps, target in CASES.values():
            audits = compare(steps, target)
            self.assertEqual(audits['paired'].union, audits['bounds'].union)
            for audit in audits.values():
                masks = [x.masks for x in audit.pieces if x.masks is not None]
                if not masks:
                    self.assertIsNone(audit.union)
                    self.assertIsNone(audit.joint)
                    continue
                expected = tuple(tuple(sorted(set().union(*axis))) for axis in zip(*masks, strict=True))
                self.assertEqual(expected, audit.union)
                self.assertEqual(admits(audit.zones, *audit.joint), 1)
                self.assertEqual(direct.decode(direct.truth(target, *audit.joint)), expected)

    def test_robust_counts_can_survive_a_spurious_local_cost(self):
        result = run('B-ordered')
        actual, loose = result['paired'], result['bounds']
        self.assertEqual({cost(x.masks) for x in actual.pieces}, {None, '1', '4'})
        self.assertEqual({cost(x.masks) for x in loose.pieces}, {None, '0', '1', '4'})
        self.assertEqual((cost(actual.union), cost(loose.union)), ('4', '4'))
        self.assertFalse(admits(actual.zones, Z, X/2))
        self.assertTrue(admits(loose.zones, Z, X/2))
        self.assertEqual(cost(decisions(*CASES['B-ordered'][1].at(Z, X/2))), '0')


class Narrow(unittest.TestCase):
    def test_common_floor_protects_two(self):
        steps, _ = CASES['A-paired']
        self.assertEqual(readings(steps[0]), (((Y, Z, True, True),), ((X, Z, True, True),),
                                              ((Y, Z, True, True),)))
        joint, = calibrate(steps)
        self.assertEqual(joint[:2], ((Y, Z, True, False),)*2)
        self.assertEqual(costs('A-paired'), ('2', 'fail', '2', '2'))
        self.assertFalse(joint.admits(Y-TINY, Y))
        self.assertTrue(admits(calibrate(steps, separate=True), Y-TINY, Y))

    def test_negative_report_two_strict_contacts(self):
        self.assertEqual(costs('A-before'), ('fail',)*4)
        self.assertEqual(costs('A-exact'), ('2',)*4)
        self.assertEqual(costs('A-below'), ('fail',)*4)
        self.assertEqual(costs('A-isolated'), ('1',)*4)
        self.assertEqual(costs('A-impossible'), (None,)*4)
        loose = run('A-limit')['closed']
        self.assertTrue(any(r.masks is None for r in loose.pieces))
        self.assertTrue(all(r.masks is not None for r in run('A-limit')['paired'].pieces))

    def test_opposite_wrap_pieces_can_raise_the_count_together(self):
        self.assertEqual(costs('A-negative-only'), ('2', '2', '2', 'fail'))
        self.assertEqual(costs('A-positive-only'), ('4', '4', '4', 'fail'))
        both = run('A-both')['paired']
        self.assertEqual({cost(x.masks) for x in both.pieces}, {None, '2', '4', 'fail'})
        self.assertEqual(cost(both.union), 'fail')
        self.assertTrue(min(both.joint) >= X+Y)

    def test_the_strict_cap_protects_one(self):
        steps, _ = CASES['B-paired']
        self.assertEqual(readings(steps[-1])[2], ((Y, Z, True, True),))
        joint, = calibrate(steps)
        self.assertEqual(joint[:2], ((X, Z, True, False),)*2)
        self.assertEqual(costs('B-before'), ('4',)*4)
        self.assertEqual(costs('B-paired'), ('1', '4', '1', '4'))
        self.assertEqual(costs('B-exact'), ('1', '1', '1', '4'))
        self.assertEqual(costs('B-above'), ('4',)*4)
        self.assertEqual(costs('B-one-point'), costs('B-paired'))

    def test_singleton_wrap_contact(self):
        _, t = CASES['B-paired']
        self.assertEqual(offsets(Z, Z, X, U, t.ell, t.eta), ((-Z, -Z, True, True), (X, X, True, True)))
        self.assertEqual(offsets(Z, Z-TINY, X, U, t.ell, t.eta), ((X, X, True, True),))
        self.assertFalse(offsets(Z, Z-TINY, X-TINY, U, t.ell, t.eta))

    def test_adjusting_the_record_alone(self):
        self.assertEqual(costs('B-reached'), ('4',)*4)
        self.assertEqual(costs('B-more-error'), ('fail',)*4)
        self.assertEqual(costs('B-reflected'), ('2',)*4)

    def test_no_finite_consistent_history_forces_a_zero_edge(self):
        for steps, _ in CASES.values():
            for z in calibrate(steps):
                m, p = z.point()
                xs = realize(steps, m, p)
                resolved = [x for s, (x, _) in zip(steps, xs, strict=True)
                            if s.forward.direction != U or s.backward.direction != U]
                positive = min([H, *resolved])/2
                m, p = max(m, positive), max(p, positive)
                self.assertGreater(min(m, p), 0)
                for s, (x, y) in zip(steps, xs, strict=True):
                    self.assertTrue(s.forward.accepts(x, m, p) and s.backward.accepts(-y, m, p))
                for case in (A, B):
                    self.assertIn(1425, decisions(*report(case, U, 0, TINY).at(m, p))[-1])

    def test_arbitrarily_near_zero_and_exact_zero(self):
        for c in ('A', 'B'):
            self.assertEqual(costs(c+'-near-zero'), ('fail',)*4)
            self.assertEqual(costs(c+'-at-zero'), ('0',)*4)
            steps, target = CASES[c+'-near-zero']
            for given in ((0, TINY/2), (TINY/2, 0), (0, 0)):
                self.assertNotIn(1425, compare(steps, target, edges=given)['paired'].union[-1])

    def test_at_the_half_target(self):
        self.assertEqual(costs('half-negative'), ('0',)*4)
        self.assertEqual(costs('half-unresolved'), ('0',)*4)
        self.assertEqual(costs('half-positive-target'), (None,)*4)
        self.assertEqual(costs('beside-half'), ('0',)*4)
        self.assertEqual(costs('zero-bound'), ('0',)*4)
        self.assertEqual(costs('zero-miss'), (None,)*4)


class Reader(unittest.TestCase):
    def test_fractions_and_names(self):
        t = pair('1/10 .2 unresolved .175 .025 U -.15 1/20')
        self.assertEqual(t, CASES['A-paired'][0][0])
        self.assertEqual(pair('2/5 2/5 N -2/5 0 negative -.4 0'), exact(H, N, N))

    def test_malformed_pairs(self):
        for text in ('', '0 .4 P .2 .1', '.2 .1 P .2 .1 N -.2 .1', '0 0 N 0 0 U 1/0 0',
                     '0 .4 P .4 0 N -.4 0', '0 .4 p 0 .4 N 0 .4', '0 .4 U 0 .4 U 0 .5'):
            self.assertRaises(ArgumentTypeError, pair, text)

    def test_history_only(self):
        steps, _ = CASES['B-contradiction']
        result = calibration(steps, controls=True)
        self.assertEqual(result.count('impossible history'), 3)
        self.assertFalse(any('target' in r for r in result))
        steps, _ = CASES['B-three-pieces']
        self.assertIn('  m (0, 0.15), p [0, 0.05) and p<m', calibration(steps))
        self.assertIn('  m [0, 0.4], p [0, 0.4]', calibration([]))

    def test_impossible_history_precedes_target_and_link(self):
        self.assertEqual(lines('B-no-point', order=22)[-1], 'impossible history')
        self.assertTrue(lines('B-impossible', order=22)[-1].endswith(' | impossible target'))
        for options in (dict(site=('upper', '.5')), dict(order=22)):
            result = lines('B-paired', **options)
            self.assertIn('Union over possible edges | no signed circulation link', result)
            self.assertFalse(any('separated' in x for x in result))

    def test_saved_counts_do_not_expand(self):
        result = lines('A-paired', choice='lower', ids=True)
        self.assertIn('Union over possible edges | 3/3 | 3/3 | 0/0 | 0/0 | 2 | match', result)
        self.assertIn('  saved order IDs 13285 16435 19375', result)
        self.assertIn('Saved lower · match at every feasible band · least by band 2 · least throughout 2',
                      result)
        self.assertEqual(sum('recorded steps' in s for s in result), 2)
        result = lines('A-paired', choice='two', ids=True)
        self.assertIn('Union over possible edges | 3/3 | 3/3 | 0/0 | 0/0 | 2 | separated', result)
        self.assertIn('  saved order IDs none', result)
        self.assertFalse(any('recorded steps' in s for s in result))

    def test_verdict_includes_variation_between_feasible_bands(self):
        result = lines('B-ordered', choice='lower', controls=True)
        self.assertIn('Saved lower · match at some feasible bands · least by band 1, 4 · least throughout 4',
                      result)
        self.assertIn('Saved lower · match at some feasible bands · least by band 0, 1, 4 · least throughout 4',
                      result)
        self.assertEqual(sum('outside the calibration' in x for x in result), 2)

    def test_all_products_with_actual_offsets(self):
        result = lines('B-paired', choice='none', limit=3, controls=True)
        self.assertEqual(sum('recorded steps' in s for s in result), 6)
        self.assertEqual(sum('True offsets' in s for s in result), 3)
        self.assertEqual(sum('link 69 ' in s for s in result), 2)
        self.assertEqual(sum('link 76 ' in s for s in result), 4)
        for key in ('1/1', '1/2'):
            self.assertEqual(sum('product '+key in s for s in result), 3)
        self.assertFalse(any('saved counts (' in s for s in result))
        self.assertFalse(any('product' in s for s in lines('B-paired', choice='none', measurement='position')))

    def test_original_and_outside_movements(self):
        for opt in (dict(problem='original'), dict(problem='original', order=29851, measurement='position'),
                    dict(order=1, measurement='position')):
            self.assertIn('Union over possible edges | 0/0 | 0/0 | 0/0 | 0/0 | 0 | separated',
                          lines('B-paired', choice='none', **opt))

    def test_order_and_width(self):
        result = lines('B-reached', site=('NARROW', '3/16'), order=16435, ids=True)
        self.assertIn('Narrow 0.1875 mm', result[0])
        self.assertIn('  saved order IDs 16435', result)
        self.assertIn('Union over possible edges | 1/1 | 1/1 | 1/1 | 0/0 | 4 | match', result)
        self.assertRaises(ValueError, lines, 'B-reached', site=('Narrow', '3/16'), order=13285)

    def test_validation(self):
        for opt in (dict(order=True), dict(order=-1), dict(limit=True), dict(limit=-1),
                    dict(choice='3'), dict(horizontal='wrong'),
                    dict(site=('narrow', 0.0)), dict(site='narrow'), dict(problem='wrong'),
                    dict(measurement='wrong'), dict(edges=(0, H+TINY))):
            self.assertRaises(ValueError, lines, 'A-paired', **opt)

    def test_command_line(self):
        args = ['reader', '--pair', '.10 .10 U .1 0 U -.1 0',
                '--pair', '.15 .25 P .175 .025 N -.2 .05',
                '--a=-1/1000', '--b', '.001', '--direction', U, '--reading', '.35',
                '--radius', '1/4', '--bound', '.2', '--measurement', 'combined', '--compare']
        out = StringIO()
        with patch('sys.argv', args), redirect_stdout(out):
            main()
        self.assertEqual(out.getvalue().splitlines(), lines('B-paired', controls=True))

    def test_command_line_errors(self):
        args = '--exact 0 --bound 0 --direction unresolved --reading 0 --radius 0'.split()
        for extra in ([], ['--calibration', '--order', '22'], ['--calibration', '--ids'],
                      ['--calibration', '--a', '0'], ['--calibration', '--edges', '.5', '0'],
                      ['--pair', '.1 .2 P'], [*args, '--a', '0'], [*args, '--limit', '-1'],
                      [*args, '--calibration'], [*args, '--edges', '0', '.5']):
            with patch('sys.argv', ['reader', *extra]), redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as result:
                    main()
                self.assertEqual(result.exception.code, 2)


if __name__ == '__main__':
    unittest.main()
