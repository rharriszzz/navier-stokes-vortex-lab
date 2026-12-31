"""R436. Exact error, contact, constructions and saved record decisions."""
import argparse
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from functools import cache
from io import StringIO
from itertools import pairwise, product
import unittest
from unittest.mock import patch

from physics_first.ring_lag_arc import Onset
from physics_first.ring_lag_mismatch import given
from physics_first.ring_lag_readings import R, W, Z, Row, calibrate, collect
from physics_first.ring_lag_readings_audit import MODES, analyze, compare
from physics_first.ring_lag_readings_bounds import Limit, Line, first, intervals, peak, profile, projected
from physics_first.ring_lag_readings_cases import scenarios
from physics_first.ring_lag_readings_query import calibration, main, pair, query, zeros
from physics_first.ring_lag_report_query import selection
from physics_first.ring_lag_report_regions import minimum
from physics_first.ring_lag_sequence_audit import analyze as ordered
from physics_first.ring_lag_steps_cases import H, N, P, TINY, U, exact
from physics_first.ring_lag_zero import Pair
from physics_first.ring_lag_zero_audit import outcome
from physics_first.ring_lag_zero_cases import directions, observed
from tests import ring_lag_readings_oracle as proof

CASES = {name: (h, k, r, c, t) for name, h, k, r, c, t in scenarios()}
A, B, C, D, X, Y, WIDE = map(F, ('.01', '.02', '.03', '.04', '.1', '.15', '.2'))
START = Onset(F(0), True)


@cache
def run(name, mode='readings', **kw):
    return compare(*CASES[name], **kw)[mode]


def at(name, e, mode='readings', **kw):
    return run(name, mode, **kw).at(e)


def cost(name, e, mode='readings', **kw):
    result = at(name, e, mode, **kw)
    return result.state if result.union is None else minimum(result.union, {1425})


def stats(name, e, mode='readings', measurement='position', horizontal='hidden'):
    a = run(name, mode)
    return outcome(selection('pairs', measurement, horizontal, None, None), a.tiles, a.at(e).stage)


def singleton(value):
    return ((value, value, True, True),)


def measure(w):
    return max((abs(x.z-y.z) for x, y in pairwise(w.steps)), default=F(0))


class Upper(unittest.TestCase):
    def test_tied_caps_require_both(self):
        part = Limit(2, 1, START, (Line(D), Line(0, 2, True)))
        self.assertEqual(peak([part], B), (D, False, 2, 1))
        self.assertEqual(peak([part], B+TINY).attained, True)

    def test_tied_alternatives_require_only_one(self):
        left = Limit(1, 1, START, (Line(D, 0, True),))
        right = Limit(1, -1, Onset(A, True), (Line(D),))
        self.assertEqual(peak([left, right], A-TINY), (D, False, 1, 1))
        self.assertEqual(peak([left, right], A), (D, True, 1, -1))
        self.assertEqual(first([left, right], Onset(D, True), D), (A, True))

    def test_contact_can_change_without_a_value_change(self):
        a = Limit(1, 1, START, (Line(A, 0, True),))
        b = Limit(2, -1, Onset(B, False), (Line(A),))
        x, y = profile((a, b), D)
        self.assertEqual(x.span, (0, B, True, True))
        self.assertEqual(y.span, (B, D, False, True))
        self.assertTrue(x.line.strict)
        self.assertFalse(y.line.strict)

    def test_tie_at_a_switch_of_orientation(self):
        a = Limit(1, 1, START, (Line(A, 0, True),))
        b = Limit(1, -1, Onset(B, True), (Line(-C, 2),))
        x, y = profile((a, b), D)
        self.assertEqual((x.span.hi, x.span.right), (B, False))
        self.assertEqual(y.span, (B, D, True, True))
        self.assertEqual(peak((a, b), B), (A, True, 1, -1))
        self.assertEqual(peak((a, b), B+TINY).value, A+2*TINY)

    def test_branch_can_jump_at_an_open_activation(self):
        a = Limit(1, -1, START, (Line(A),))
        b = Limit(2, 1, Onset(B, False), (Line(D),))
        self.assertEqual(first([a, b], Onset(C, False), D), (B, False))
        self.assertEqual(peak([a, b], B).value, A)
        self.assertEqual(peak([a, b], B+TINY).value, D)

    def test_strict_constant_and_open_start_survive_closing(self):
        a = Limit(1, 1, Onset(B, False), (Line(A, 0, True),))
        self.assertIsNone(a.first(Onset(A, True), D))
        self.assertEqual(a.first(Onset(A, True), D, True), (B, False))
        self.assertIsNone(a.first(Onset(A, False), D, True))
        self.assertIsNone(a.first(Onset(A, True), B, True))

    def test_term_supporting_only_the_left_endpoint(self):
        a = Limit(1, -1, START, (Line(A, 0), Line(A, 1, True)))
        self.assertEqual(first([a], Onset(A, True), D), (0, False))
        self.assertEqual(first([a], Onset(A, True), D, close=True), (0, True))

    def test_last_error_and_zero_domain(self):
        a = Limit(1, -1, START, (Line(0, 2),))
        self.assertEqual(first([a], Onset(2*D, True), D), (D, True))
        self.assertIsNone(first([a], Onset(2*D, False), D))
        self.assertIsNone(first([a], None, D))
        self.assertEqual(profile((a,), F(0))[0].span, (0, 0, True, True))
        self.assertFalse(profile((), F(0)))

    def test_sum_can_couple_individual_extremes(self):
        q = collect((Row(Z, 0, C), Row(-Z, 0, C), Row(W, 0, C), Row(-W, 0, C),
                     Row(-Z, -W, -D, True), Row(-R, 0, 0), Row(R, 0, H)))
        for v in projected(q, 1):
            self.assertEqual(v.active(0), Line(B, 0, True))

    def test_difference_wins_before_the_corner(self):
        for strict in (False, True):
            q = collect((Row(Z, 0, C), Row(-Z, 0, C), Row(W, 0, C), Row(-W, 0, C),
                         Row(-Z, W, B, strict), Row(-R, 0, 0), Row(R, 0, H)))
            neg, pos = projected(q, 1)
            self.assertEqual(neg.active(0), Line(2*C))
            self.assertEqual(pos.active(0), Line(B, 0, strict))

    def test_unmeasured_means_full_radius(self):
        for c, value in (((None, None), 2*D), ((None, 0), D), ((B, C), A),
                         ((B, -C), B+C), ((D,), 0), ((), 0)):
            self.assertEqual(peak(intervals(c, D), 0)[:2], (value, True))

    def test_interval_clipping_and_two_slopes(self):
        limits = intervals((-B, A), C)
        expected = ((0, C), (A, C+B), (A+TINY, C+B+TINY), (B, 2*C), (2*C, 2*C))
        for e, value in expected:
            self.assertEqual(peak(limits, e)[:2], (value, True))


class History(unittest.TestCase):
    def test_empty(self):
        for k, r in product((0, H), (0, D, H)):
            model = calibrate((), k, r)
            self.assertEqual(model.realize(0, H, r), (0, H, None, ()))
            self.assertEqual(model.sections(2*r), ())
            self.assertEqual(model.changes(r), ())
            self.assertEqual(model.upper(r), (0, True, 0, 0))
            self.assertEqual(model.lower(r), (0, True))
            self.assertEqual(analyze(model).at(0).state, 'possible history')
            self.assertEqual(analyze(model).support([1], 0), ())

    def test_radius_zero_has_one_point(self):
        a = run('pinned-zero')
        stage, = a.stages
        self.assertEqual(stage.span, (0, 0, True, True))
        self.assertEqual(a.model.sections(0), (singleton(0),)*2)
        self.assertEqual(cost('pinned-zero', 0), '1')

    def test_one_check_can_restrict_a_record_with_no_motion(self):
        a = run('A-stages')
        self.assertEqual(a.model.first(), (A, True))
        self.assertIsNone(a.model.upper(0))
        self.assertEqual(a.model.upper(A), (0, True, 0, 0))
        self.assertEqual(a.at(A).state, 'impossible target')
        self.assertEqual(at('A-stages', A, 'sharp').state, 'possible')

    def test_no_transition(self):
        for name, (h, k, r, c, t) in CASES.items():
            if len(h) <= 1:
                model = run(name).model
                if model.first():
                    self.assertEqual(model.upper(2*r), (0, True, 0, 0))
                    self.assertEqual(model.changes(2*r), ())

    def test_lengths_must_be_exact(self):
        for bad in (0.0, None, False, '0', -TINY, H+TINY):
            with self.assertRaises(ValueError):
                calibrate((), bad, 0)
            with self.assertRaises(ValueError):
                calibrate((), 0, bad)
        h, k, r, c, _ = CASES['B-shared']
        with self.assertRaises(ValueError):
            calibrate((h[0].step,), k, r)
        model = calibrate(h, k, r, c)
        a = analyze(model)
        for bad in (0.0, None, False, '0', -TINY, D+TINY):
            for fn in (model.at, model.sections, model.changes, model.lower, model.upper,
                       model.extreme, a.at, a.cap):
                with self.assertRaises(ValueError):
                    fn(bad)
            with self.assertRaises(ValueError):
                model.realize(X, X, bad)
            with self.assertRaises(ValueError):
                model.fit(A, bad)
        for bad in (0, -TINY, False, .01):
            with self.assertRaises(ValueError):
                model.extreme(A, tolerance=bad)

    def test_unknown_readings_and_invalid_inputs(self):
        h, k, r, _, _ = CASES['B-shared']
        for bad in ((), (None,), (0, 0, 0), (False, 0), (0.0, 0), ('0', 0), (B+TINY, -B), (0, -B-TINY)):
            with self.assertRaises(ValueError):
                calibrate(h, k, r, bad)
        self.assertEqual(calibrate(h, k, r).readings, (None, None))
        self.assertEqual(calibrate(h, k, r, (-r, r)).readings, (-r, r))

    def test_known_edges_are_additional_constraints(self):
        self.assertEqual(cost('B-shared', A, edges=(WIDE, X)), 'impossible history')
        self.assertEqual(cost('B-shared', A+TINY, edges=(WIDE, X)), '4')
        self.assertEqual(cost('B-shared', D, edges=(X, X-A)), 'impossible target')
        a = run('B-shared', edges=(WIDE, X))
        with self.assertRaises(ValueError):
            a.model.realize(Y, X, D)
        for bad in ((-TINY, 0), (0, H+TINY), (0.0, 0), (0, False), (), (H,)):
            with self.assertRaises(ValueError):
                run('empty', edges=bad)

    def test_invalid_position_vectors(self):
        model = run('B-shared').model
        for bad in ((A, 0), (0,), (0, 0, 0), (0.0, A), (False, A), (0, B+TINY), ('0', 0)):
            with self.assertRaises(ValueError):
                model.realize(WIDE, X, D, zeros=bad)
        with self.assertRaisesRegex(ValueError, 'change cap'):
            model.realize(WIDE, X, D, zeros=(0, B), cap=A)
        with self.assertRaisesRegex(ValueError, 'infeasible'):
            model.realize(WIDE, X, A)
        with self.assertRaisesRegex(ValueError, 'change cap'):
            model.realize(WIDE, X, D, cap=.01)

    def test_invalid_selection(self):
        a = run('B-shared')
        for i in (0, 100, -1, False, 1.0):
            with self.assertRaises(ValueError):
                a.support([i], 0)
        with self.assertRaises(ValueError):
            run('B-shared', 'sharp').support([1], 0)
        self.assertIsNone(a.support([], 0))
        with self.assertRaises(ValueError):
            analyze(a.model, 'bad')

    def test_full_range_and_only_last_error(self):
        for name, first_e in (('full-change', H), ('full-change-swap', 2*H)):
            a = run(name)
            self.assertEqual(a.model.first(), (first_e, True))
            self.assertIsNone(a.model.sections(first_e-TINY))
            self.assertEqual(a.model.sections(first_e), (singleton(-H), singleton(H)))
            self.assertEqual(a.model.upper(first_e), (2*H, True, 1, 1))
            self.assertEqual(a.model.lower(first_e), (2*H, True))
        self.assertEqual(a.stages[-1].span, (2*H, 2*H, True, True))

    def test_separations_below_decimal_roundoff(self):
        self.assertEqual(run('touch').model.first(), (D, True))
        self.assertEqual(run('miss').model.first(), (D+TINY, True))
        self.assertEqual(run('opposite').model.first(), (A, True))

    def test_contradictions_cannot_be_summarized(self):
        for name in ('conflict-equal', 'wrong-reading', 'outside-limit', 'half-impossible'):
            for mode in MODES:
                a = run(name, mode)
                e = a.model.maximum
                self.assertFalse(a.model.regions)
                self.assertIsNone(a.thresholds(())['history'])
                self.assertEqual(a.at(e).state, 'impossible history')
                self.assertIsNone(a.cap(e))
                self.assertIsNone(a.model.extreme(e))
                self.assertIsNone(a.model.lower(e))
                self.assertIsNone(a.model.fit(e, 0))

    def test_strict_positive_error_and_strict_positive_cap(self):
        model = run('conflict').model
        self.assertEqual(model.first(), (0, False))
        self.assertEqual(model.lower(TINY), (0, False))
        self.assertEqual(model.upper(TINY)[:2], (2*TINY, True))
        self.assertIsNone(model.fit(TINY, 0))
        self.assertLessEqual(measure(model.fit(TINY, TINY/10)), TINY/10)

    def test_physical_zero_and_half_steps(self):
        self.assertEqual(run('zero-from-zero').model.first(), (C, True))
        self.assertEqual(cost('zero-from-zero', C), '0')
        self.assertEqual(cost('zero-resolved', C), 'impossible history')
        for key, cut in [('forward-half', (B, True)), ('backward-half', (A, True)),
                         ('half-open', (0, False))]:
            self.assertEqual(run(key+'-from-zero').model.first(), cut)
        forward = at('forward-half-from-zero', B).pieces[0].witness.steps[-1]
        backward = at('backward-half-from-zero', A).pieces[0].witness.steps[-1]
        self.assertEqual((forward.x, backward.y), (H, H))
        self.assertEqual(cost('half-open-from-zero', 0), 'impossible history')
        self.assertEqual(cost('half-open-from-zero', TINY), '4')

    def test_linear_measurements_do_not_wrap(self):
        for z in (-H, H):
            obs = observed(exact(H, N, N), z+H, z-H)
            model = calibrate((obs,), 0, H, (-z,))
            self.assertEqual(model.first(), (2*H, True))
            self.assertEqual(model.sections(2*H), (singleton(z),))

    def test_split_middle_uses_one_position_at_both_joins(self):
        model = run('split-middle').model
        self.assertEqual(model.first(), (X, True))
        self.assertEqual(model.sections(X)[1], ((-X, -X/2, True, True), (X/2, X, True, True)))
        self.assertEqual(model.lower(X), (Y, True))
        self.assertEqual(model.upper(X)[:2], (WIDE, True))
        self.assertEqual(model.changes(X), (((0, X/2, True, True), (Y, WIDE, True, True)),)*2)
        self.assertIsNone(model.fit(X, Y-TINY))
        self.assertEqual(measure(model.fit(X, Y)), Y)

    def test_repeated_measurements_keep_their_indices(self):
        obs = Pair(exact(0, U, U))
        model = calibrate((obs,)*3, 0, B, (B, None, -B))
        self.assertEqual(model.lower(0), (B, True))
        self.assertEqual(model.upper(0)[:2], (D, True))
        self.assertEqual(tuple(q.z for q in model.fit(0, B).steps), (B, 0, -B))
        self.assertEqual(model.sections(0), (singleton(B), ((-B, B, True, True),), singleton(-B)))


class Guarantees(unittest.TestCase):
    def test_largest_actual_step_and_one_quiet_fit(self):
        model = run('B-middle').model
        for e in (0, TINY, A, B, B+TINY, C, 2*C):
            self.assertEqual(model.lower(e), (0, True))
            self.assertEqual(model.upper(e)[:2], (2*min(C, e), True))
            self.assertEqual(measure(model.fit(e, 0)), 0)
            self.assertEqual(measure(model.extreme(e)), 2*min(C, e))

    def test_readings_change_the_decision_with_the_same_sharp_limit(self):
        for e in (0, A, C, 2*C):
            a = run('B-middle-only').model
            b = run('B-middle-missing').model
            self.assertEqual(a.upper(e)[:2], b.upper(e)[:2])
            self.assertEqual(a.upper(e)[:2], (C+min(C, e), True))
        for e in (F(0), A, C-TINY, C, 2*C):
            first = run('A-middle-only').model.upper(e)
            last = run('A-middle-missing').model.upper(e)
            self.assertEqual(first[:2], (C+min(C, e), e < C))
            self.assertEqual(last[:2], (first.value, False))
        for name in ('A-middle', 'B-middle'):
            self.assertEqual(run(name+'-only').stages, run(name).stages)
            self.assertEqual(len(run(name+'-missing').stages), 1)
        self.assertEqual(cost('B-middle-only', 0), '1')
        self.assertEqual(cost('B-middle-missing', 0), '4')
        self.assertEqual(cost('B-middle-only', 0, 'sharp'), '4')

    def test_complete_ranges_do_not_combine_across_bands(self):
        model = run('common-band').model
        self.assertEqual(model.sections(B), (((-B, B, True, True),),)*2)
        self.assertEqual(model.changes(B), (((-A, A, False, False),),))
        self.assertEqual(peak(model.independent, B)[:2], (D, True))
        self.assertEqual(model.upper(B)[:2], (A, False))
        self.assertIsNone(model.sections(B, given((X, X))))

    def test_common_band_strict_transition(self):
        model = run('common-band').model
        self.assertEqual(model.upper(A/2-TINY)[:2], (A-2*TINY, True))
        self.assertEqual(model.upper(A/2)[:2], (A, False))
        self.assertEqual(model.upper(2*B)[:2], (A, False))
        self.assertEqual(run('partial-band').model.upper(0)[:2], (A, False))

    def test_incompatible_raw_intervals_can_have_a_positive_bound(self):
        model = run('displaced-band').model
        self.assertEqual(model.first(), (C/2, False))
        self.assertIsNone(model.upper(C/2))
        self.assertEqual(peak(model.independent, 0)[:2], (D, True))
        self.assertEqual(model.upper(C/2+TINY)[:2], (A, False))
        for mode in MODES:
            self.assertIsNone(run('displaced-band', mode).cap(C/2))

    def test_near_ends_are_achievable_at_arbitrary_precision(self):
        for name, e, expected in (('common-band', A/2, A), ('A-middle', C, 2*C),
                                  ('B-open-limit', B, D), ('partial-band', 0, A)):
            model = run(name).model
            self.assertEqual(model.upper(e)[:2], (expected, False))
            for tol in (F(1, 10**6), TINY, F(1, 10**50)):
                w = model.extreme(e, tolerance=tol)
                self.assertTrue(expected-tol < measure(w) < expected)
                proof.validate(model.pairs, model.kappa, model.rho, model.readings, e, w)

    def test_movement_at_an_open_endpoint(self):
        model = run('B-open-limit').model
        self.assertEqual(model.upper(B-TINY)[:2], (D-TINY, True))
        self.assertEqual(model.upper(B)[:2], (D, False))
        self.assertEqual(model.upper(2*C-TINY)[:2], (D, False))
        self.assertEqual(model.upper(2*C)[:2], (D, True))
        self.assertEqual(model.changes(B), (((-D, 0, False, True),),))
        self.assertEqual(model.changes(2*C), (((-D, 0, False, True), *singleton(D)),))
        self.assertEqual(model.extreme(2*C).steps[-1].z, D)

    def test_open_upper_limit_keeps_an_isolated_match_out(self):
        for name in ('B-open-limit', 'B-open-reverse'):
            for mode, start in zip(MODES, (2*C, 2*C, B, A), strict=True):
                self.assertEqual(run(name, mode).thresholds((1425,))['lower'], (start, True))
                self.assertEqual(cost(name, start-TINY, mode), '1')
                self.assertEqual(cost(name, start, mode), '4')

    def test_a_zero_motion_history_may_require_an_exact_location(self):
        a = run('A-stages')
        self.assertEqual(a.model.upper(B)[:2], (0, True))
        self.assertEqual(cost('A-stages', B), 'impossible target')
        self.assertEqual(cost('A-stages', B, 'sharp'), 'fail')

    def test_long_repetition_and_irregular_indications(self):
        h = (Pair(exact(0, U, U)),)*41
        c = (-C,)+(None,)*39+(C,)
        model = calibrate(h, 0, C, c)
        self.assertEqual(model.upper(0)[:2], (2*C, True))
        self.assertEqual(model.lower(0), (2*C/40, True))
        self.assertEqual(measure(model.fit(0, 2*C/40)), 2*C/40)
        self.assertEqual(model.lower(C), (0, True))


class Records(unittest.TestCase):
    def test_both_original_records(self):
        for name, start, end in (('A-middle', '2', 'fail'), ('B-middle', '1', '4')):
            self.assertEqual(cost(name, B), start)
            self.assertEqual(cost(name, B+TINY), end)
            for mode in MODES[1:]:
                self.assertEqual(cost(name, A/2, mode), start)
                self.assertEqual(cost(name, A/2+TINY, mode), end)

    def test_combined_and_positional_selections(self):
        for name, pairs in (('A-middle', (('4', '4', '2'), ('fail', 'fail', 'fail'))),
                            ('B-middle', (('2', '1', '1'), ('fail', '4', '4')))):
            for e, wanted in zip((B, B+TINY), pairs, strict=True):
                hidden = stats(name, e)
                known = stats(name, e, horizontal='known')
                signed = stats(name, e, measurement='combined')
                self.assertEqual((hidden.least, known.least, signed.least), wanted)
                self.assertEqual(signed, stats(name, e, measurement='combined', horizontal='known'))

    def test_readings_stay_attached_to_the_checks(self):
        for name, choice in (('A', 'all'), ('B', 'lower')):
            for pos, limit in (('near', A), ('middle', A/2), ('far', A), ('interval-ends', A/4)):
                self.assertEqual(run(name+'-'+pos).thresholds((1425,))[choice], (B, False))
                self.assertEqual(run(name+'-'+pos, 'sharp').thresholds((1425,))[choice], (limit, False))
        for name, value in (('B-once', A/2), ('B-twice', A/3)):
            self.assertEqual(run(name).thresholds((1425,))['two'], (B, False))
            self.assertEqual(run(name, 'sharp').thresholds((1425,))['two'], (value, False))

    def test_displaced_middle_reading_changes_direction(self):
        for name, sign, choice in (('A-middle', 1, 'all'), ('B-middle', -1, 'lower')):
            for tag, offset in (('-plus', A), ('-minus', -A)):
                self.assertEqual(run(name+tag).thresholds((1425,))[choice], (B+sign*offset, False))
                self.assertEqual(run(name+tag, 'sharp').thresholds((1425,))[choice], (0, False))

    def test_one_extra_setting_behind_the_change_limit(self):
        a = run('B-middle')
        x = a.model.realize(F('.135'), F('.145'), A, zeros=(0, A, -A, 0, 0))
        self.assertEqual(measure(x), B)
        b = run('B-middle', 'sharp')
        y, = (q for q in b.at(A).pieces if 1425 in q.masks[1])
        self.assertEqual(y.witness.steps[2].z, F('.0275'))
        self.assertEqual(measure(y.witness), C/2)
        self.assertEqual(proof.validate(*CASES['B-middle'][:4], A, y.witness, keep=False)[1], [2, 3, 4])
        with self.assertRaisesRegex(ValueError, 'lost zero readings'):
            proof.validate(*CASES['B-middle'][:4], A, y.witness)

    def test_single_middle_error_can_allow_a_match(self):
        steps = (0, 0, C, 0, 0)
        w = run('B-middle-missing').model.realize(WIDE, X, 0, zeros=steps)
        self.assertEqual((w.steps[2].x, w.steps[2].y), (Y, WIDE+A))
        self.assertEqual(cost('B-middle-missing', 0, edges=(WIDE, X)), '4')
        with self.assertRaises(ValueError):
            run('B-middle-only').model.realize(WIDE, X, B, zeros=steps)

    def test_strict_corner(self):
        self.assertEqual(cost('B-shared', A), '1')
        self.assertEqual(cost('B-shared', A+TINY), '4')
        self.assertEqual(cost('B-shared', 0, 'sharp'), '1')
        self.assertEqual(cost('B-shared', TINY, 'sharp'), '4')
        for d in (TINY, A/2, A):
            w = run('B-shared').model.realize(WIDE, X, A+d, zeros=(A-d, A+d))
            self.assertEqual(measure(w), 2*d)
            self.assertEqual([q.x for q in w.steps], [X+d, WIDE+d])

    def test_displaced_corner_and_target_gate(self):
        for name, value in (('low', '1'), ('line', 'impossible target'), ('high', '0'),
                            ('up', '4'), ('down', 'impossible target'), ('unread', '4')):
            self.assertEqual(cost('B-shared-'+name, 0), value)
        self.assertEqual(cost('B-shared-line', TINY), '4')
        self.assertEqual(cost('B-shared-down', A), 'impossible target')
        self.assertEqual(cost('B-shared-down', A+TINY), '4')

    def test_isolated_contact_has_different_cost_at_equality(self):
        for key, before, after in (('A-isolated', '2', 'fail'), ('B-isolated', '1', '4')):
            self.assertEqual(cost(key, D-TINY), before)
            self.assertEqual(cost(key, D), after)
            self.assertEqual(cost(key, B, 'sharp'), before)
            self.assertEqual(cost(key, B, 'intervals'), after)

    def test_only_one_error_value_for_one_count(self):
        self.assertEqual(cost('B-singleton', B-TINY), 'impossible history')
        self.assertEqual(cost('B-singleton', B), '1')
        self.assertEqual(cost('B-singleton', B+TINY), '4')
        self.assertEqual(cost('B-singleton', B, 'intervals'), '4')

    def test_signed_orders_stay_together(self):
        for name in CASES:
            for mode in MODES:
                a = run(name, mode)
                for s in a.stages:
                    result = outcome(selection('pairs', 'combined', 'hidden', None, None), a.tiles, s)
                    if result:
                        self.assertTrue(result.joint and result.together)
                        for matches in result.lists:
                            self.assertIn(tuple(matches), ((), (13285, 16435, 19375)))

    def test_separate_and_joint_disjoint_counts(self):
        for name, mode, e, expected in (
                ('four-counts', 'readings', 0, (16, 16)),
                ('four-counts', 'readings', A, (16, 16)),
                ('four-counts', 'sharp', 0, (26, 20)),
                ('four-counts', 'sharp', TINY, (26, 26)),
                ('four-counts', 'readings', A+TINY, (26, 26)),
                ('four-counts-high', 'readings', 0, (20, 20)),
                ('four-counts-line', 'readings', 0, (10, 10)),
                ('four-counts-down', 'readings', 0, (26, 26)),
                ('four-sum', 'readings', 2*H, (26, 20))):
            result = stats(name, e, mode)
            self.assertEqual((result.disjoint[-1], result.maximum[-1]), expected)
            self.assertEqual(bool(result.full[-1]), expected[0] == expected[1])
        self.assertEqual(stats('four-counts', B, horizontal='known').maximum[-1], 6)

    def test_joint_list_and_joint_maximum_are_separate(self):
        result = stats('four-counts', 0, 'sharp')
        self.assertIsNone(result.joint)
        self.assertEqual(result.together, 5)
        self.assertIsNone(stats('same-maxima', D).joint)
        self.assertTrue(stats('same-maxima', D).together)

    def test_one_band_and_one_sequence_at_all_three_geometries(self):
        a = run('four-counts')
        for d in (TINY, A/2, A):
            w = a.model.realize(X/2+d/2, WIDE, A+d, zeros=(A+d, A-d))
            self.assertEqual([q.x for q in w.steps], [X/2+d, WIDE+d])
            self.assertEqual(at('four-counts', A+d, edges=(w.m, w.p)).union[-1], (177, 481, 1577))


class Independent(unittest.TestCase):
    def test_direct_interval_check_accepts_both_input_representations(self):
        from tests.test_ring_lag_readings_archive import archived, direct
        h, k, r, c, _ = CASES['B-shared']
        for pairs in (h, archived()['B-shared'][0]):
            self.assertEqual(direct(pairs, k, r, c, WIDE, X), (A, True))

    def test_whole_history_reversal(self):
        for name, (h, k, r, c, t) in CASES.items():
            front = compare(h, k, r, c, t)
            back = compare(h[::-1], k, r, c[::-1], t)
            for mode in MODES:
                self.assertEqual(front[mode].stages, back[mode].stages)
            a, b = front['readings'].model, back['readings'].model
            for e in {F(0), r, 2*r}:
                self.assertTrue(proof.graph.equal(a.at(e), b.at(e)))
                x, y = a.upper(e), b.upper(e)
                self.assertEqual(x[:2] if x else None, y[:2] if y else None)
                if x:
                    self.assertEqual(a.sections(e), b.sections(e)[::-1])
                    self.assertEqual(a.changes(e), tuple(tuple((-v, -u, q, p) for u, v, p, q in s[::-1])
                                                         for s in b.changes(e)[::-1]))

    def test_original_model_when_readings_are_uninformative(self):
        for name, (h, k, r, c, t) in CASES.items():
            selected = run(name, 'sharp').sequence
            expected = ordered(selected, t).at(2*r)
            for mode, unread in compare(h, k, r, None, t).items():
                self.assertEqual(len(unread.stages), 1)
                for here in (unread.at(0), run(name, mode).at(2*r)):
                    self.assertEqual(here.stage.tiles, expected.stage.tiles)
                    self.assertEqual(here.union, expected.union)
                    self.assertTrue(proof.graph.equal(here.bands, expected.bands))

    def test_complete_profiles_with_and_without_fixed_edges(self):
        for name, (h, k, r, c, t) in CASES.items():
            for edges in (None, (0, 0), (WIDE, X), (H, H)):
                a = calibrate(h, k, r, c, edges=edges)
                alt = proof.prepare(h, k, r, c, given(edges))
                self.assertEqual(proof.ordered.events(a.first()), alt.start)
                proof.check_profile(alt, profile(a.limits, 2*r))
                proof.check_profile(alt, profile(a.independent, 2*r), True)

    def test_each_mode_at_all_tile_contacts(self):
        for name, (h, k, r, c, t) in CASES.items():
            alt = proof.prepare(h, k, r, c)
            for mode in MODES:
                a = run(name, mode)
                cuts = {s.span.lo for s in a.stages}
                for e in proof.ordered.probes(2*r, cuts):
                    here = a.at(e)
                    self.assertTrue(proof.graph.equal(here.bands, alt.bands(e, mode)))
                    for p in here.pieces:
                        v, missed = proof.validate(h, k, r, c, e, p.witness, keep=mode == 'readings')
                        cap, included = alt.peak(e, mode)
                        self.assertTrue(v < cap or v == cap and included)
                        if mode == 'readings':
                            self.assertFalse(missed)
                            self.assertEqual(a.support((p.tile,), e), alt.sections(e, a.tiles[p.tile-1].box))

    def test_changes_from_summarizing_the_zero(self):
        rows = (('readings', 'sharp', (51, 47, 4, 31, 37, 32)),
                ('sharp', 'closed', (2, 2, 0, 2, 2, 2)),
                ('closed', 'intervals', (6, 6, 1, 6, 6, 6)),
                ('readings', 'intervals', (57, 53, 5, 37, 43, 38)))
        selections = (('position', 'hidden'), ('position', 'known'), ('combined', 'hidden'))
        pools = [set(selection('pairs', m, h, None, None).numbers) for m, h in selections]
        for before, after, totals in rows:
            different = [set() for _ in totals]
            for name in CASES:
                left, right = run(name, before), run(name, after)
                levels = {s.span.lo for s in left.stages+right.stages}
                for e in proof.ordered.probes(left.model.maximum, levels):
                    x, y = (a.at(e).stage for a in (left, right))
                    self.assertEqual(bool(x.tiles), bool(y.tiles))
                    self.assertTrue(set(x.tiles) <= set(y.tiles))
                    if x.tiles != y.tiles:
                        different[0].add(name)
                    if x.union != y.union:
                        different[1].add(name)
                    if (x.union is None) != (y.union is None):
                        different[2].add(name)
                    if x.union is not None:
                        for pool, items in zip(pools, different[3:], strict=True):
                            if minimum(x.union, pool) != minimum(y.union, pool):
                                items.add(name)
            self.assertEqual(tuple(map(len, different)), totals)

    def test_limit_differences_against_the_raw_intervals(self):
        possible, open_end, gap = set(), set(), set()
        for name in CASES:
            a = run(name).model
            cuts = {v for limits in (a.limits, a.independent) for s in profile(limits, a.maximum)
                    for v in s.span[:2]}
            for e in proof.ordered.probes(a.maximum, cuts):
                high = a.upper(e)
                if not high:
                    continue
                possible.add(name)
                if not high.attained:
                    open_end.add(name)
                simple = peak(a.independent, e)
                self.assertTrue(simple.attained and simple.value >= high.value)
                if simple.value > high.value:
                    gap.add(name)
        self.assertEqual((len(possible), len(open_end), len(gap)), (93, 16, 27))

    def test_profile_rejects_a_false_closed_end(self):
        a = run('common-band').model
        alt = proof.prepare(*CASES['common-band'][:4])
        parts = profile(a.limits, a.maximum)
        self.assertTrue(parts[-1].line.strict)
        bad = parts[-1]._replace(line=parts[-1].line._replace(strict=False))
        with self.assertRaises(AssertionError):
            proof.check_profile(alt, (*parts[:-1], bad))

    def test_profile_rejects_a_missing_point(self):
        a = run('common-band').model
        alt = proof.prepare(*CASES['common-band'][:4])
        first, last = profile(a.limits, a.maximum)
        with self.assertRaises(AssertionError):
            proof.check_profile(alt, (first, last._replace(span=last.span._replace(left=False))))


def lines(name, **kw):
    return '\n'.join(query(*CASES[name], **kw))


def cli(*args, invalid=False):
    stream = StringIO()
    with patch('sys.argv', ['reader', *args]), redirect_stdout(stream), redirect_stderr(stream):
        if invalid:
            try:
                main()
            except SystemExit as exc:
                if exc.code == 2:
                    return stream.getvalue()
                raise
            raise ValueError('invalid command accepted')
        main()
    return stream.getvalue().rstrip()


class Reader(unittest.TestCase):
    def test_short_and_full_input(self):
        text = '0 .4 P 0 .4 U 0 .4'
        self.assertEqual(pair(text), Pair(directions(P, U)))
        self.assertEqual(pair(text+' .11 .11 -.15 -.07'), CASES['B-shared'][0][0])
        for extra in (' 1', ' 1 2', ' 2 1 3 4', ' x y 1 2', ' 1 2 3 1/0'):
            with self.assertRaises(argparse.ArgumentTypeError):
                pair(text+extra)

    def test_all_examples(self):
        self.assertEqual(cli('--list').splitlines(), list(CASES))
        for name in CASES:
            self.assertEqual(cli('--scenario', name), lines(name))

    def test_exact_record(self):
        result = cli('--mismatch', '0', '--exact', '0', '--bound', '.2',
                     '--direction', U, '--reading', '0', '--radius', '0', '--rho', '0', '--epsilon', '0')
        self.assertIn('s in [0, 0]', result)
        self.assertIn('At ε = 0 · possible', result)
        self.assertIn('Signed changes · none', result)

    def test_raw_pair_command(self):
        self.assertEqual(cli('--pair', '0 .4 P 0 .4 U 0 .4 .11 .11 -.15 -.07',
            '--pair', '0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19',
            '--mismatch', '0', '--a', '-.001', '--b', '.001', '--bound', '.2',
            '--direction', U, '--reading', '.35', '--radius', '.25',
            '--rho', '.02', '--zeros', '0 0', '--compare', '--measurement', 'combined', '--counts', 'lower'),
            lines('B-shared', controls=True, measurement='combined', choice='lower'))

    def test_new_cap_is_explicit(self):
        self.assertEqual(cli('--scenario', 'B-shared', '--mismatch', '2/5'), lines('B-relaxed'))
        self.assertEqual(cli('--scenario', 'B-shared', '--rho', '1/100'), lines('B-shared-limit'))

    def test_calibration_only(self):
        h, k, r, c, _ = CASES['opposite']
        text = cli('--scenario', 'opposite', '--calibration', '--epsilon', '.02', '--compare', '--support')
        self.assertEqual(text, '\n'.join(calibration(h, k, r, c, B, controls=True, support=True)))
        self.assertIn('History ε ≥0.01', text)
        self.assertIn('At ε = 0.02 · possible history', text)
        self.assertNotIn('target', text)

    def test_printed_regions_and_raw_endpoints(self):
        text = lines('B-shared', epsilon=0, choice='all', limit=0)
        self.assertIn('m+p < 0.42', text)
        self.assertIn('r+ [0.11, 0.11], r− [-0.15, -0.07]', text)
        self.assertNotIn('True offsets ', text)
        self.assertIn('Possible true offsets', text)

    def test_order_selection_and_signed_products(self):
        result = lines('B-pin', order=13285, measurement='combined', choice='none', ids=True, epsilon=0)
        self.assertIn('eligible orders 1', result)
        self.assertIn('union order IDs 13285', result)
        self.assertIn('saved order IDs 13285', result)
        self.assertEqual(result.count('link 76    product'), 2)

    def test_missing_link_is_distinct_from_separation(self):
        a = lines('B-pin', site=('upper', 0), measurement='combined')
        self.assertIn('no signed circulation link', a)
        self.assertNotIn('separated', a)
        b = lines('B-pin', problem='original', measurement='combined')
        self.assertIn('eligible orders 49', b)
        self.assertIn('separated', b)
        self.assertIn('no signed circulation link', lines('B-pin', order=22, measurement='combined'))

    def test_impossible_states_before_order_selection(self):
        a = lines('A-stages-from-zero', site=('upper', 0), measurement='combined')
        self.assertIn('[0, 0.01) | impossible history', a)
        self.assertIn('[0.01, 0.0295] | impossible target', a)
        self.assertIn('(0.0295, 0.03] | no signed circulation link', a)

    def test_joint_list_and_maximum_are_labeled(self):
        a = lines('four-counts', choice='all', epsilon=0, support=True, controls=True)
        self.assertIn('16/16/16 | fail | match at some settings', a)
        self.assertIn('26/26/20 | fail | match at some settings', a)
        self.assertIn('All lists together · tile none · all maxima together · tile 5', a)
        self.assertIn('z1 {0} · z2 {0}', a)
        self.assertNotIn('Geometry 1577', lines('four-counts', horizontal='known', epsilon=0, support=True))

    def test_known_edges_and_unattained_origin(self):
        text = cli('--scenario', 'half-open-from-zero', '--epsilon', '0', '--edges', '0', '0')
        self.assertIn('Known distances m 0, p 0', text)
        self.assertIn('History ε >0', text)
        self.assertIn('At ε = 0 · impossible history', text)

    def test_programmatic_validation_before_cache(self):
        lines('empty', epsilon=0, edges=(0, 0))
        for args in (dict(epsilon=False), dict(edges=(0, .0)), dict(limit=True), dict(limit=-1),
                     dict(order=1.0), dict(problem='wrong'), dict(horizontal='wrong'),
                     dict(choice='wrong'), dict(measurement='wrong'), dict(site=('lower', .0))):
            with self.assertRaises(ValueError):
                lines('empty', **args)
        with self.assertRaises(ValueError):
            query([], False, H, (), CASES['empty'][4])
        with self.assertRaises(ValueError):
            calibration(['bad'], H, H)
        with self.assertRaises(ValueError):
            calibration([], 0, 0, controls=0)

    def test_disconnected_marginals(self):
        text = cli('--scenario', 'split-middle', '--calibration', '--epsilon', '.15', '--support')
        self.assertIn('z1 {-0.1} · z2 [-0.1, -0.05] ∪ [0.05, 0.1] · z3 {0.1}', text)
        self.assertIn('z2−z1 · [0, 0.05] ∪ [0.15, 0.2]', text)

    def test_open_threshold_and_exact_fraction(self):
        text = cli('--scenario', 'B-twice', '--epsilon', '1/300', '--measurement', 'combined', '--compare')
        self.assertIn('lower >1/300 · two >1/300 · all never', text)
        self.assertIn('[0, 1/300] | 3/3/3 | 0/0/0', text)
        self.assertIn('At ε = 1/300 · possible', text)

    def test_missing_and_displaced_readings(self):
        self.assertEqual(zeros('.02 ? -1/100'), (B, None, -A))
        self.assertEqual(lines('B-shared-unread'), cli('--scenario', 'B-shared', '--unread'))
        self.assertEqual(lines('B-middle-only'), cli('--scenario', 'B-middle', '--zeros', '? ? 0 ? ?'))
        self.assertEqual(lines('B-middle-plus'), cli('--scenario', 'B-middle', '--zeros', '0 0 .01 0 0'))
        self.assertEqual(lines('B-shared-low'), cli('--scenario', 'B-shared', '--zeros=-1/100 -.01'))

    def test_open_end_and_missed_reading(self):
        text = lines('B-open-limit', epsilon=B, controls=True, limit=0)
        self.assertIn('every fit has D < 0.04', text)
        self.assertIn('within 0.000001 µm of excluded limit', text)
        self.assertIn('D 0.04 · missed readings 2', text)
        self.assertIn('[0.02, 0.06) | D < 0.04 | z1−z2', text)

    def test_two_distinct_extreme_assignments(self):
        text = lines('B-middle', epsilon=A, choice='lower', measurement='combined', controls=True)
        self.assertIn('A fit exists for change caps ≥0 · every fit has D ≤ 0.02', text)
        self.assertIn('D 0 · missed readings none', text)
        self.assertIn('D 0.02 · missed readings none', text)
        self.assertIn('D 0.015 · missed readings 2 3 4', text)
        self.assertIn('First match · none ≥0 · lower >0.005 · two >0.005 · all never', text)

    def test_reading_validation_even_on_a_cache_hit(self):
        h, k, r, c, t = CASES['B-shared']
        query(h, k, r, c, t, A)
        for value in (0.0, False, '0', B+TINY):
            with self.assertRaises(ValueError):
                query(h, k, r, (value, 0), t, A)
        for flag in (dict(controls=1), dict(support='all')):
            with self.assertRaises(ValueError):
                query(h, k, r, c, t, A, **flag)

    def test_invalid_zero_inputs(self):
        for flags in (('--zeros', '?'), ('--zeros', ''), ('--zeros', '0 -1/0'),
                      ('--zeros', '0 .021'), ('--zeros', '0 0', '--unread'),
                      ('--epsilon', '-.001'), ('--epsilon', '0.040001')):
            self.assertIn('error:', cli('--scenario', 'B-shared', *flags, invalid=True))

    def test_malformed_commands(self):
        for args in ((), ('--mismatch', '0'), ('--scenario', 'bad'), ('--calibration',),
                     ('--scenario', 'touch', '--pair', '0 .4 U 0 .4 N 0 .4'),
                     ('--scenario', 'empty', '--exact', '0'), ('--a', '0', '--exact', '0'),
                     ('--scenario', 'empty', '--rho', '-.1'), ('--scenario', 'empty', '--limit', '-1'),
                     ('--scenario', 'empty', '--mismatch', '.41'), ('--pair', '0 .4 U 0 .4 N 0 .4 0 0'),
                     ('--scenario', 'touch', '--order', '0'), ('--scenario', 'touch', '--map', 'bad', '0'),
                     ('--scenario', 'empty', '--calibration', '--ids'),
                     ('--scenario', 'empty', '--calibration', '--support'),
                     ('--scenario', 'empty', '--support'), ('--scenario', 'empty', '--epsilon', '.81'),
                     ('--scenario', 'B-shared', '--epsilon', '.041'), ('--mismatch', '0', '--calibration'),
                     ('--rho', '0', '--calibration'), ('--rho', '0', '--mismatch', '0')):
            self.assertIn('error:', cli(*args, invalid=True))


if __name__ == '__main__':
    unittest.main()
