"""Sharp and limiting cases for R433, using exact distances even next to an open end."""
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import pairwise, product
import unittest
from unittest.mock import patch

from physics_first.ring_lag_mismatch import (Band, FULL, H, Interval, band, bounds,
                                             calibrate, realize)
from physics_first.ring_lag_mismatch_audit import compare, evaluate, sweep, thresholds
from physics_first.ring_lag_mismatch_cases import scenarios
from physics_first.ring_lag_mismatch_query import calibration, main, query
from physics_first.ring_lag_report_regions import minimum
from physics_first.ring_lag_steps_audit import compare as previous
from physics_first.ring_lag_steps_cases import N, P, U, TINY, bracket, exact
from tests import ring_lag_mismatch_oracle as independent

CASES = {name: (steps, t) for name, steps, t in scenarios()}
X, Y, Z, K = map(F, ('.1', '.15', '.2', '.02'))


def run(name, k, **settings):
    return compare(*CASES[name], k, **settings)['actual']


def cost(name, k, **settings):
    result = run(name, k, **settings)
    return result.state if result.union is None else minimum(result.union, {1425})


def admits(name, k, m, p):
    return sum(z.admits(F(m), F(p)) for z in calibrate(CASES[name][0], k))


def starts(name, **settings):
    return thresholds(sweep(*CASES[name], **settings), {1425})


def lines(name, k=None, **settings):
    return query(*CASES[name], k, **{'measurement': 'combined', **settings})


class Regions(unittest.TestCase):
    def test_empty_history(self):
        for k in (0, K, H):
            self.assertEqual(calibrate([], k), (Band(FULL, FULL, k),))
            self.assertEqual(realize([], H, 0, k), ())
            self.assertEqual(sweep(())[0].span, FULL)

    def test_two_diagonals_can_meet(self):
        both = band(FULL, FULL, K, True, True)
        self.assertEqual(both, band(FULL, FULL, K, True).meet(band(FULL, FULL, K, False, True)))
        self.assertTrue(both.admits(K, K))
        self.assertTrue(both.admits(K, TINY))
        self.assertFalse(both.admits(K, 0))
        self.assertFalse(both.admits(0, K))
        self.assertIsNone(band(FULL, FULL, 0, True, True))

    def test_tight_projection_after_two_cuts(self):
        z = band(FULL, Interval(X, Z, True, True), K, True, True)
        self.assertEqual(z.minus, (X-K, Z+K, False, False))
        self.assertEqual(z.plus, (X, Z, True, True))
        self.assertTrue(z.admits(*z.point()))
        self.assertFalse(z.admits(Z+K, Z))

    def test_strict_cut_can_exclude_a_single_corner(self):
        z = band(Interval(X, Z, True, True), Interval(Y, H, True, True), Z-Y, True)
        self.assertTrue(z.mp)
        self.assertFalse(z.admits(Z, Y))
        self.assertTrue(z.admits(Z-TINY, Y))
        self.assertTrue(z.admits(Z, Y+TINY))
        self.assertFalse(band(z.minus, Interval(Y, H, False, True), Z-Y, True).mp)

    def test_one_dimension_and_one_point(self):
        z = band(Interval(X, X, True, True), FULL, K, True, True)
        self.assertEqual(z.plus, (X-K, X+K, False, False))
        self.assertEqual(z.point(), (X, X))
        self.assertIsNone(z.meet(Band(FULL, Interval(X+K, X+K, True, True), K)))

    def test_mixing_bounds_is_an_error(self):
        with self.assertRaises(ValueError):
            Band(FULL, FULL, X).meet(Band(FULL, FULL, K))

    def test_no_band_has_no_marginal_range(self):
        self.assertFalse(bounds(()))
        self.assertFalse(bounds((), close=True))

    def test_zero_is_unresolved(self):
        for a, b in product((N, U, P), repeat=2):
            self.assertEqual(bool(calibrate([exact(0, a, b)], H)), (a, b) == (U, U))

    def test_both_half_steps_use_negative_offset(self):
        for a, b in product((N, U, P), repeat=2):
            steps = (exact(H, a, b),)
            for m in (0, H-TINY, H):
                d = U if m == H else N
                self.assertEqual(bool(calibrate(steps, K, edges=(m, 0))), (a, b) == (d, d))

    def test_forward_half_alone(self):
        steps, _ = CASES['forward-half']
        self.assertFalse(calibrate(steps, 0))
        m = H-TINY
        self.assertEqual(realize(steps, m, 0, TINY), ((H, m),))
        self.assertFalse(calibrate(steps, H, edges=(H, H)))

    def test_backward_half_alone(self):
        steps, _ = CASES['backward-half']
        self.assertFalse(calibrate(steps, 0))
        (x, y), = realize(steps, 0, 0, TINY)
        self.assertTrue(H-TINY <= x < y == H)
        self.assertFalse(calibrate(steps, H, edges=(0, H)))

    def test_half_or_ordinary(self):
        self.assertFalse(admits('half-or-ordinary', Z-TINY, H, 0))
        self.assertTrue(admits('half-or-ordinary', Z, H, 0))
        self.assertTrue(admits('half-or-ordinary', Y, Z, H))
        self.assertFalse(admits('half-or-ordinary', Y-TINY, Z, H))

    def test_largest_difference_is_linear(self):
        for name in ('half-and-zero', 'zero-and-half', 'B-wrong-sign'):
            self.assertEqual(starts(name)['history'], (H, True))
            self.assertFalse(run(name, H-TINY).zones)
            self.assertTrue(run(name, H).zones)

    def test_invalid_distance_and_edges(self):
        for k in (True, '.1', .1, -TINY, H+TINY, None):
            with self.assertRaises(ValueError):
                calibrate([], k)
            with self.assertRaises(ValueError):
                realize([], 0, 0, k)
        for box in ((0,), (0, 0, 0), (.1, X), (False, 0), (0, H+TINY), '00'):
            with self.assertRaises(ValueError):
                sweep([], edges=box)
        with self.assertRaises(ValueError):
            realize([], X, -TINY, H)

    def test_bad_observation_after_an_impossible_one(self):
        with self.assertRaises(ValueError):
            calibrate((exact(0, N, U), 'bad'), H)

    def test_impossible_assignment(self):
        for k in (0, K, H):
            with self.assertRaises(ValueError):
                realize([exact(Y, P, N)], Y, 0, k)
        with self.assertRaises(ValueError):
            realize(CASES['A-margin'][0], Y-TINY, Y+K, K)


class Thresholds(unittest.TestCase):
    def test_original_a_has_no_positive_margin(self):
        self.assertEqual(cost('A-paired', 0), '2')
        self.assertEqual(cost('A-paired', TINY), 'fail')
        self.assertEqual(starts('A-paired')['all'], (0, False))
        self.assertTrue(admits('A-paired', TINY, Y-TINY, Y))
        self.assertFalse(admits('A-paired', TINY, Y-2*TINY, Y))

    def test_original_b_has_no_positive_margin(self):
        self.assertEqual(cost('B-paired', 0), '1')
        self.assertEqual(cost('B-paired', TINY), '4')
        self.assertEqual(starts('B-paired')['lower'], (0, False))
        self.assertIsNone(starts('B-paired')['all'])
        self.assertTrue(admits('B-paired', TINY, Z, X))
        self.assertFalse(admits('B-paired', TINY, Z+TINY, X))

    def test_open_onset_in_a(self):
        self.assertEqual(starts('A-margin')['all'], (K, False))
        self.assertEqual([cost('A-margin', k) for k in (K-TINY, K, K+TINY)], ['2', '2', 'fail'])

    def test_open_onset_in_b(self):
        self.assertEqual(starts('B-margin')['two'], (K, False))
        self.assertEqual([cost('B-margin', k) for k in (K-TINY, K, K+TINY)], ['1', '1', '4'])
        self.assertFalse(admits('B-margin', K, Z, X))
        self.assertTrue(admits('B-margin', K+TINY, Z, X))

    def test_closed_onset_from_isolated_lower_point(self):
        self.assertEqual(starts('A-contact')['all'], (2*K, True))
        self.assertEqual(cost('A-contact', 2*K-TINY), '2')
        self.assertEqual(cost('A-contact', 2*K), 'fail')
        steps, _ = CASES['A-contact']
        self.assertEqual(realize(steps, Y-K, Y+K, 2*K)[0], (Y+K, Y-K))

    def test_closed_onset_from_isolated_upper_point(self):
        self.assertEqual(starts('B-contact')['lower'], (2*K, True))
        self.assertEqual(cost('B-contact', 2*K-TINY), '1')
        self.assertEqual(cost('B-contact', 2*K), '4')
        steps, _ = CASES['B-contact']
        self.assertEqual(realize(steps, Z, X, 2*K)[1], (Z-K, Z+K))

    def test_history_target_and_matches_are_different_events(self):
        self.assertEqual(starts('A-stages'), dict(history=(K/2, True), target=(F('.0295'), False),
            none=(F('.0295'), False), lower=(F('.0295'), False), two=(4*K, False), all=(4*K, False)))
        self.assertEqual(cost('A-stages', K/2-TINY), 'impossible history')
        self.assertEqual(cost('A-stages', K/2), 'impossible target')
        self.assertEqual(cost('A-stages', F('.0295')), 'impossible target')
        self.assertEqual(cost('A-stages', F('.0295')+TINY), '2')
        self.assertEqual(cost('A-stages', 4*K), '2')
        self.assertEqual(cost('A-stages', 4*K+TINY), 'fail')

    def test_target_without_any_signed_match(self):
        limits = starts('B-only-negative')
        self.assertEqual(limits['target'], (6*K, False))
        self.assertIsNone(limits['none'])
        self.assertEqual(cost('B-only-negative', 6*K+TINY), '0')

    def test_isolated_gap_in_readings(self):
        self.assertEqual(starts('B-no-point')['history'], (TINY, True))
        self.assertEqual(starts('B-one-point')['history'], (0, True))
        self.assertEqual(cost('B-no-point', TINY), '4')

    def test_fixed_true_steps(self):
        for k in (0, TINY, H):
            self.assertEqual(cost('A-exact', k), '2')
            self.assertEqual(cost('B-exact', k), '1')
            self.assertEqual(cost('B-exact-conflict', k), 'impossible history')

    def test_fixed_positions(self):
        for n in (22, 1893):
            slices = sweep(*CASES[f'fixed-{n}-margin'])
            self.assertEqual(thresholds(slices, {n})['none'], (K/2, False))
            self.assertIsNone(thresholds(slices, {n})['lower'])

    def test_known_edges(self):
        self.assertEqual(starts('A-paired', edges=(Y-K, Y))['all'], (K, True))
        self.assertEqual(starts('B-paired', edges=(Z, X))['two'], (0, False))
        self.assertIsNone(starts('B-paired', edges=(Z, Z))['history'])

    def test_two_observations_split_the_difference(self):
        self.assertEqual(starts('B-two-pairs')['history'], (4*K, False))
        self.assertFalse(run('B-two-pairs', 4*K).zones)
        self.assertTrue(run('B-two-pairs', 4*K+TINY).zones)

    def test_three_observations_can_all_limit_the_difference(self):
        k = F(4, 75)
        self.assertEqual(starts('B-three-pairs')['history'], (k, False))
        self.assertFalse(run('B-three-pairs', k).zones)
        self.assertTrue(run('B-three-pairs', k+TINY).zones)
        steps, _ = CASES['B-three-pairs']
        for i in range(3):
            self.assertTrue(calibrate(steps[:i]+steps[i+1:], k))

    def test_reversing_or_repeating_observations(self):
        a = sweep(*CASES['B-three-pairs'])
        for name in ('B-three-reversed', 'B-three-repeated'):
            self.assertEqual(sweep(*CASES[name]), a)

    def test_opposing_mixed_answers(self):
        self.assertEqual(starts('B-contradiction')['history'], (0, False))
        self.assertTrue(admits('B-contradiction', TINY, X, X))
        self.assertFalse(admits('B-contradiction', K, X+K, X))
        self.assertFalse(admits('B-contradiction', K, X, X+K))
        self.assertTrue(admits('B-contradiction', K, X+K-TINY, X))
        self.assertTrue(admits('B-contradiction', K, X, X+K-TINY))

    def test_tight_ranges_can_add_a_spurious_local_answer(self):
        r = compare(*CASES['B-ordered'], X)
        self.assertEqual(r['actual'].union, r['bounds'].union)

        def active(out):
            return {minimum(t.masks, {1425}) for t in out.pieces if t.masks is not None}

        self.assertEqual(active(r['actual']), {'1', '4'})
        self.assertEqual(active(r['bounds']), {'0', '1', '4'})
        self.assertEqual(active(run('B-ordered', X+TINY)), {'0', '1', '4'})

    def test_closure_can_change_the_answer(self):
        r = compare(*CASES['B-margin'], K)
        self.assertEqual([minimum(v.union, {1425}) for v in r.values()], ['1', '1', '4'])
        c = compare(*CASES['B-impossible'], 0)
        self.assertIsNone(c['actual'].union)
        self.assertIsNotNone(c['closed'].union)

    def test_zero_reading_with_and_without_error(self):
        for name, k in product('AB', (0, TINY, H)):
            self.assertEqual(cost(name+'-near-zero', k), 'fail')
            self.assertEqual(cost(name+'-at-zero', k), '0')

    def test_no_reading_can_be_forced_by_the_bound(self):
        step = bracket('.1', '.2', U, '.25', 0, U, '-.15', 0)
        self.assertFalse(calibrate([step], H))


class Continuum(unittest.TestCase):
    def test_all_examples_recover_both_limits(self):
        for name, (steps, target) in CASES.items():
            original = previous(steps, target)
            for k, method in ((0, 'paired'), (H, 'separate')):
                actual = run(name, k)
                self.assertEqual(actual.state, original[method].state, name)
                self.assertEqual(actual.union, original[method].union, name)
                self.assertEqual({r.masks for r in actual.pieces},
                                 {r.masks for r in original[method].pieces}, name)

    def test_raw_walks_for_all_tiles(self):
        for name, (steps, target) in CASES.items():
            regions = target.tiles()
            slices = sweep(steps, target)
            self.assertEqual((slices[0].span.lo, slices[-1].span.hi), (0, H))
            self.assertTrue(slices[0].span.left and slices[-1].span.right)
            for a, b in pairwise(slices):
                self.assertTrue(set(a.tiles) < set(b.tiles))
                self.assertEqual(a.span.hi, b.span.lo)
                self.assertNotEqual(a.span.right, b.span.left)
            for i, tile in enumerate(regions, 1):
                hit = next(((r.span.lo, not r.span.left) for r in slices if i in r.tiles),
                           independent.NEVER)
                self.assertEqual(hit, independent.onset(steps, tile.box), (name, i))

    def test_actual_points_and_tight_bounds(self):
        for name, (steps, t) in CASES.items():
            possible = independent.starts(steps, t)
            cuts = {F(0), H} | {cut[0] for cut in possible.values()}
            for cell in independent.axis(cuts):
                k = independent.mid(cell)
                check = compare(steps, t, k)
                actual = check['actual']
                wanted = independent.possible(possible, k)
                self.assertEqual({r.masks for r in actual.pieces},
                                 {independent.raw.decode(x) for x in wanted}, (name, k))
                expected = independent.union(wanted)
                self.assertEqual(actual.union, independent.raw.decode(expected))
                self.assertEqual(actual.union, check['bounds'].union)
                points = [z.point() for z in actual.zones]
                if expected is not None:
                    self.assertEqual(independent.raw.truth(t, *actual.joint), expected)
                    points.append(actual.joint)
                for m, p in points:
                    self.assertEqual(independent.fixed(steps, m, p),
                                     independent.onset(steps, independent.pin(m, p)))
                    independent.validate(steps, m, p, k, realize(steps, m, p, k))

    def test_swapping_steps_on_the_two_sides_below_half(self):
        a = bracket('.05', '.3', U, '.12', '.04', N, '-.23', '.1')
        b = bracket('.05', '.3', P, '.23', '.1', U, '-.12', '.04')
        for k, m, p in product((0, TINY, K, X, H), repeat=3):
            self.assertEqual(bool(calibrate([a], k, edges=(m, p))),
                             bool(calibrate([b], k, edges=(p, m))))

    def test_history_without_target_and_pinned_band(self):
        for steps, _ in CASES.values():
            for pin in ((0, 0), (H, H), (Y, Z), (Z, X), (Z, H)):
                steps_at = sweep(steps, edges=pin)
                required = independent.fixed(steps, *pin)
                hit = next(((s.span.lo, not s.span.left) for s in steps_at if s.tiles),
                           independent.NEVER)
                self.assertEqual(hit, required)

    def test_many_identical_observations_do_not_multiply_bands(self):
        steps, t = CASES['both-orders']
        for k in (0, K, Y, H):
            self.assertEqual(calibrate(steps, k), calibrate(steps*40, k))
        self.assertEqual(sweep(steps, t), sweep(steps*40, t))

    def test_construction_rejects_a_false_union(self):
        steps, t = CASES['B-paired']
        with patch('physics_first.ring_lag_mismatch_audit.combine', return_value=(X, X)):
            with self.assertRaises(ArithmeticError):
                evaluate(calibrate(steps, K), t)

    def test_corrupted_magnitudes_are_detected(self):
        with patch('physics_first.ring_lag_mismatch._choose', return_value=(Y, X)):
            with self.assertRaises(ArithmeticError):
                realize(CASES['A-paired'][0], Y, Y, 0)


class Reader(unittest.TestCase):
    def cli(self, *args, error=False):
        out = StringIO()
        with patch('sys.argv', ['reader', *args]), redirect_stdout(out), redirect_stderr(out):
            if error:
                with self.assertRaises(SystemExit) as failed:
                    main()
                self.assertEqual(failed.exception.code, 2)
            else:
                main()
        return out.getvalue()

    def test_cli_catalog(self):
        self.assertEqual(self.cli('--list').splitlines(), list(CASES))

    def test_explicit_pair_and_saved_scenario(self):
        first = self.cli('--a=-7/20', '--b=-.25', '--bound', '.25', '--direction', 'negative',
                         '--reading=-7/40', '--radius', '.0255', '--pair', '.1 .2 U .185 .015 U -.15 .05',
                         '--pair', '.2 .2 P .2 0 N -.2 0', '--measurement', 'combined',
                         '--counts', 'all', '--mismatch', '1/50')
        second = self.cli('--scenario', 'A-margin', '--measurement', 'combined',
                          '--counts', 'all', '--mismatch', '.02')
        self.assertEqual(first, second)
        self.assertIn('two >0.02 · all >0.02', first)
        self.assertIn('At κ = 0.02', first)

    def test_status_and_counts(self):
        result = lines('A-stages', F('.081'), ids=True, choice='all')
        self.assertIn('History ≥0.01 · target >0.0295', result)
        self.assertIn('[0, 0.01) | impossible history', result)
        self.assertIn('[0.01, 0.0295] | impossible target', result)
        self.assertIn('  saved order IDs 13285 16435 19375', result)
        self.assertIn('(0.08, 0.4] | 3/3 | 3/3 | 3/3 | 3/3 | fail | match at some bands | 2,fail', result)
        self.assertEqual(sum('link 76' in x for x in result), 2)

    def test_single_order_and_alignment(self):
        result = lines('B-margin', K, order=13285, choice='none', limit=0, ids=True)
        self.assertIn('  saved order IDs 13285', result)
        self.assertFalse(any('product' in x for x in result))
        for h, cost_here in (('known', '1'), ('hidden', '2')):
            r = lines('B-paired', 0, horizontal=h, measurement='position')
            self.assertEqual(next(x for x in r if x.startswith('Union |')).split(' | ')[5], cost_here)

    def test_missing_link_and_separation(self):
        missing = lines('B-margin', K, site=('Upper', '0'), ids=True)
        self.assertIn('First match · no signed circulation link', missing)
        self.assertFalse(any('separated' in x for x in missing))
        unlinked = lines('A-paired', 0, order=22)
        self.assertIn('First match · no signed circulation link', unlinked)
        original = lines('B-margin', K, problem='original')
        self.assertIn('Union | 0/0 | 0/0 | 0/0 | 0/0 | 0 | separated | 0', original)

    def test_unattainable_target_keeps_a_history_assignment(self):
        actual = lines('B-impossible', 0, controls=True)
        self.assertTrue(any(line.startswith('History alone') for line in actual))
        self.assertIn('Control · closing the ranges', actual)
        self.assertFalse(any('All four lists together' in x for x in actual))

    def test_calibration_without_drawings(self):
        result = calibration(CASES['B-three-pairs'][0], F(4, 75), controls=True)
        self.assertIn('History >4/75', result)
        self.assertEqual(result[-1], 'impossible history')
        self.assertTrue(any('and m−p < κ and p−m < κ' in x
                            for x in calibration(CASES['B-contradiction'][0], K)))

    def test_rejected_options(self):
        for args in ((), ('--scenario', 'bad'), ('--scenario', 'B-margin', '--reading', '0'),
                     ('--calibration', '--pair', 'x'), ('--calibration', '--compare'),
                     ('--calibration', '--pair', '0 .2 U 0 -.1 U 0 0'),
                     ('--calibration', '--pair', '0 .4 N .4 0 U 0 0'),
                     ('--calibration', '--mismatch', '1/0'), ('--calibration', '--mismatch', '-.01'),
                     ('--calibration', '--counts', 'none'), ('--exact', '0', '--a', '0'),
                     ('--scenario', 'A-paired', '--map', 'Upper', '.25'),
                     ('--scenario', 'A-paired', '--order', '0'),
                     ('--scenario', 'A-paired', '--limit', '-1')):
            self.assertIn('error:', self.cli(*args, error=True))

    def test_rejected_query(self):
        for settings in (dict(order=True), dict(choice='extra'), dict(horizontal='both'),
                         dict(limit=.5), dict(problem='unrelated'), dict(measurement='mixed')):
            with self.assertRaises(ValueError):
                lines('A-before', **settings)
