"""R437. Fixed allowances, shared shifts, sharp motion and simultaneous saved decisions."""
import argparse
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from functools import cache
from io import StringIO
from itertools import pairwise, product
import unittest
from unittest.mock import patch

from physics_first.ring_lag_arc import Onset
from physics_first.ring_lag_bias import calibrate
from physics_first.ring_lag_bias_audit import MODES, analyze, compare
from physics_first.ring_lag_bias_cases import originals, scenarios
from physics_first.ring_lag_bias_query import calibration, main, pair, query, zeros
from physics_first.ring_lag_mismatch import given
from physics_first.ring_lag_readings import calibrate as independent
from physics_first.ring_lag_readings_bounds import profile
from physics_first.ring_lag_report import contains
from physics_first.ring_lag_report_query import selection
from physics_first.ring_lag_report_regions import minimum
from physics_first.ring_lag_steps_cases import H, P, TINY, U, exact
from physics_first.ring_lag_zero import Pair, calibrate as one_zero
from physics_first.ring_lag_zero_audit import outcome
from physics_first.ring_lag_zero_cases import directions, observed
from tests import ring_lag_bias_oracle as proof

CASES = {n: (h, k, r, c, t) for n, h, k, r, c, t in originals()}
A, B, C, D, X, Y, WIDE = map(F, ('.01', '.02', '.03', '.04', '.1', '.15', '.2'))
START = Onset(F(0), True)
NEXT = Onset(F(0), False)
FREE = Pair(exact(X, U, U))
PIN = observed(exact(X, U, U), X, -X)


@cache
def run(name, e=0, mode='shared', **kw):
    h, k, r, c, t = CASES[name]
    return compare(h, k, r, c, e, t, **kw)[mode]


def at(name, b, e=0, mode='shared', **kw):
    return run(name, e, mode, **kw).at(b)


def cost(name, b, e=0, mode='shared', **kw):
    result = at(name, b, e, mode, **kw)
    return result.state if result.union is None else minimum(result.union, {1425})


def stats(name, b, e=0, mode='shared', measurement='position', horizontal='hidden'):
    a = run(name, e, mode)
    return outcome(selection('pairs', measurement, horizontal, None, None), a.tiles, a.at(b).stage)


def singleton(value):
    return ((value, value, True, True),)


def measure(w):
    return max((abs(x.z-y.z) for x, y in pairwise(w.steps)), default=F(0))


def free(c, e=0, *, separate=False):
    return calibrate([FREE]*len(c), 0, D, c, e, separate=separate)


class Corrections(unittest.TestCase):
    def test_shared_shifts_preserve_measured_differences(self):
        model = free((A, -A, 0))
        fit = model.realize(X, X, B, correction=B)
        self.assertEqual(fit.corrections, (B, B, B))
        self.assertEqual([s.z for s in fit.steps], [C, A, B])
        self.assertEqual(model.changes(B), (singleton(-B), singleton(A)))
        self.assertEqual(model.lower(B), (B, True))
        self.assertEqual(model.upper(B)[:2], (B, True))

    def test_contact_for_a_path(self):
        model = free((0, 0), A)
        self.assertEqual(model.requirements((A, C)), (B, B, B))
        fit = model.realize(X, X, B, zeros=(A, C))
        self.assertEqual(fit.correction, B)
        with self.assertRaises(ValueError):
            model.realize(X, X, B-TINY, zeros=(A, C))
        with self.assertRaises(ValueError):
            model.realize(X, X, B, zeros=(A, C), correction=B-TINY)

    def test_spread_at_arbitrary_resolution(self):
        model = free((0, 0), A)
        self.assertEqual(model.requirements((-A, A)), (B, 0, 0))
        path = -A, A+TINY
        self.assertEqual(model.requirements(path), (B+TINY, TINY, None))
        with self.assertRaises(ValueError):
            model.realize(X, X, 2*D, zeros=path)
        fit = free((0, 0), A, separate=True).realize(X, X, TINY, zeros=path)
        self.assertEqual(fit.corrections, (-TINY, TINY))

    def test_negative_correction(self):
        model = free((B, A, 0), A)
        path = -A, 0, -B
        self.assertEqual(model.requirements(path), (B, B, B))
        self.assertEqual(model.realize(X, X, C, zeros=path).correction, -B)

    def test_missing_is_unconstrained(self):
        model = free((0, None, 0))
        self.assertEqual(model.requirements((A, -D, A)), (0, A, A))
        w = model.realize(X, X, A, zeros=(A, -D, A))
        self.assertEqual(w.corrections, (A, None, A))
        self.assertEqual(model.upper(A)[:2], (D+A, True))

    def test_nonadjacent_disagreement(self):
        model = free((0, None, 0), A)
        with self.assertRaises(ValueError):
            model.realize(X, X, D, zeros=(B, 0, -B))

    def test_missing_all_readings(self):
        model = calibrate((FREE, FREE), 0, D)
        self.assertEqual(model.offsets(D), ((-D, D, True, True),))
        self.assertEqual(model.realize(X, X, D).corrections, (None, None))
        self.assertEqual(model.requirements((-D, D)), (0, 0, 0))
        self.assertEqual(model.upper(0)[:2], (2*D, True))

    def test_empty(self):
        for mode in MODES:
            model = run('empty', A, mode).model
            self.assertEqual(model.first(), START)
            self.assertEqual(model.changes(0), ())
            self.assertEqual(model.lower(A), START)
            self.assertEqual(model.upper(A), (0, True, 0, 0))
            self.assertEqual(model.fit(0, 0).steps, ())
            self.assertEqual(model.extreme(2*H).steps, ())

    def test_single_reading(self):
        for mode in MODES:
            model = run('zero', A, mode).model
            self.assertEqual(model.first(), (B, True))
            self.assertIsNone(model.changes(B-TINY))
            self.assertEqual(model.sections(B), (singleton(C),))
            self.assertEqual(model.upper(B), (0, True, 0, 0))
            self.assertEqual(model.extreme(B).corrections, (B,))

    def test_zero_radius(self):
        for mode in MODES:
            model = run('pinned-zero', 0, mode).model
            self.assertEqual(model.upper(0)[:2], (0, True))
            self.assertEqual(model.sections(0), (singleton(0), singleton(0)))
            self.assertEqual(model.lower(0), START)
            with self.assertRaises(ValueError):
                model.upper(TINY)

    def test_correction_applies_to_readings_alone(self):
        model = calibrate((PIN, FREE), 0, D, (B, 0))
        self.assertEqual(model.offsets(D), singleton(-B))
        w = model.realize(X, X, B)
        self.assertEqual(w.steps[0], (0, X, X, X, -X))
        self.assertEqual(w.steps[1], (-B, X, X, X-B, -X-B))

    def test_joint_positions_are_not_marginals(self):
        model = free((0, 0))
        self.assertEqual(model.sections(B), (((-B, B, True, True),),)*2)
        self.assertEqual(model.upper(B)[:2], (0, True))
        with self.assertRaises(ValueError):
            model.realize(X, X, B, zeros=(B, -B))

    def test_spread_and_steps_are_separate_tests(self):
        model = calibrate((PIN, FREE), 0, D, (0, 0))
        self.assertEqual(model.requirements((B, B)), (0, B, B))
        with self.assertRaises(ValueError):
            model.realize(X, X, B, zeros=(B, B))

    def test_shared_correction_extends_beyond_radius(self):
        model = free((-D, -D))
        w = model.realize(X, X, 2*D, zeros=(D, D))
        self.assertEqual(w.correction, 2*D)
        self.assertEqual(model.offsets(2*D), ((0, 2*D, True, True),))

    def test_raw_zero_does_not_wrap(self):
        model = run('full-change-swap').model
        self.assertEqual(model.requirements((-H, H)), (4*H, 2*H, None))
        self.assertIsNone(model.first())
        other = run('full-change-swap', 0, 'separate').model
        self.assertEqual(other.first(), (2*H, True))
        self.assertEqual(other.upper(2*H)[:2], (2*H, True))
        self.assertEqual(other.extreme(2*H).corrections, (-2*H, 2*H))

    def test_zero_and_half_steps(self):
        self.assertEqual(cost('zero', C), '0')
        self.assertIsNone(run('zero-resolved').model.first())
        for key, cut in [('forward-half', (B, True)), ('backward-half', (A, True)),
                         ('half-open', NEXT)]:
            self.assertEqual(run(key).model.first(), cut)
        self.assertEqual(at('forward-half', B).pieces[0].witness.steps[0].x, H)
        self.assertEqual(at('backward-half', A).pieces[0].witness.steps[0].y, H)
        self.assertIsNone(run('half-impossible').model.first())
        self.assertEqual(cost('half-open', TINY), '4')

    def test_strictly_positive_correction(self):
        self.assertEqual(run('strict', A).model.first(), NEXT)
        self.assertEqual(run('strict').model.first(), (A, False))
        self.assertEqual(cost('strict', A), 'impossible history')
        self.assertEqual(cost('strict', A+TINY), '1')

    def test_conflicting_directions(self):
        self.assertIsNone(run('conflict').model.first())
        self.assertEqual(run('conflict', 0, 'separate').model.first(), NEXT)
        self.assertEqual(run('conflict', TINY).model.first(), START)
        self.assertEqual(run('conflict', TINY).model.lower(0), NEXT)
        self.assertIsNone(run('conflict-equal').model.first())

    def test_displaced_band_uses_both_raw_checks(self):
        for e in (0, A, Y/10):
            self.assertIsNone(run('displaced-band', e).model.first())
            other = run('displaced-band', e, 'separate').model
            self.assertEqual(other.first(), (Y/10-e, False))
            self.assertEqual(other.upper(D)[:2], (A, False))
        self.assertEqual(run('displaced-band', Y/10+TINY).model.first(), START)

    def test_contradictory_history(self):
        for mode in MODES:
            model = run('wrong-reading', 2*H, mode).model
            self.assertIsNone(model.upper(2*H))
            self.assertIsNone(model.lower(2*H))
            self.assertIsNone(model.fit(2*H, 2*H))
            self.assertIsNone(model.extreme(2*H))
            self.assertIsNone(model.sections(0))
            self.assertEqual(model.limits, ())

    def test_repeated_checks_are_occurrences(self):
        model = free((0, B, 0))
        self.assertEqual(model.changes(0), (singleton(B), singleton(-B)))
        self.assertEqual(measure(model.fit(0, B)), B)
        self.assertIsNone(model.fit(0, B-TINY))

    def test_long_history(self):
        c = (A, None, -B, C)*12
        model = free(c, A)
        self.assertEqual(model.first(), START)
        path = tuple(q if q is not None else D for q in c)
        fit = model.realize(X, X, B, zeros=path)
        self.assertEqual(tuple(s.z for s in fit.steps), path)
        self.assertEqual(len(model.changes(A)), len(c)-1)


class Motion(unittest.TestCase):
    def test_quiet_fit_and_sharp_guarantee(self):
        for name in ('A-middle', 'B-middle'):
            for beta in (0, A/2, A, B, 2*C):
                model = run(name, A).model
                self.assertEqual(model.lower(beta), START)
                self.assertEqual(measure(model.fit(beta, 0)), 0)
                self.assertEqual(model.upper(beta)[:2], (B, True))
                self.assertEqual(measure(model.extreme(beta)), B)

    def test_formulae_on_both_narrow_records(self):
        for name in ('A-middle', 'B-middle'):
            for e in (0, A, Y/10, B, C-TINY, C, C+TINY, 2*C):
                for mode in MODES:
                    model = run(name, e, mode).model
                    for b in (0, TINY, A/2, A, B, C, 2*C):
                        amount = min(C, e if mode == 'shared' else e+b)
                        closed = amount < C or name == 'B-middle'
                        self.assertEqual(model.upper(b)[:2], (2*amount, closed))
                        self.assertEqual(model.lower(b), START)

    def test_change_cap_can_force_a_different_u(self):
        model = calibrate((PIN, FREE), 0, D, (0, B), A)
        self.assertEqual(model.offsets(B), ((-A, A, True, True),))
        self.assertEqual(model.realize(X, X, B).correction, 0)
        self.assertEqual(model.realize(X, X, B, cap=0).correction, -A)
        self.assertEqual(model.fit(B, 0).correction, -A)
        with self.assertRaises(ValueError):
            model.realize(X, X, B, correction=0, cap=0)

    def test_dependent_marginals_have_a_sharp_difference(self):
        model = run('common-band', A).model
        self.assertEqual(model.sections(B), (((-B, B, True, True),),)*2)
        self.assertEqual(model.changes(B), (((-A, A, False, False),),))
        self.assertEqual(model.upper(B)[:2], (A, False))

    def test_split_middle_uses_one_position_at_both_joins(self):
        model = run('split-middle', X).model
        self.assertEqual(model.sections(0)[1], ((-X, -X/2, True, True), (X/2, X, True, True)))
        self.assertEqual(model.lower(0), (Y, True))
        self.assertEqual(model.upper(0)[:2], (WIDE, True))
        self.assertEqual(model.changes(0), (((0, X/2, True, True), (Y, WIDE, True, True)),)*2)
        self.assertIsNone(model.fit(0, Y-TINY))
        self.assertEqual(measure(model.fit(0, Y)), Y)

    def test_excluded_contact_and_isolated_entry(self):
        beta = D+A
        for name in ('B-open-limit', 'B-open-reverse'):
            common, other = (run(name, A, mode).model for mode in MODES)
            for b in (0, A-TINY, A, beta-TINY, beta, 2*D):
                self.assertEqual(common.upper(b)[:2], (min(C+b, D), b < A))
                self.assertEqual(other.upper(b)[:2], (min(C+b, D), b < A or b >= beta))
                self.assertEqual(common.lower(b), (max(0, A-b), True))
                self.assertEqual(cost(name, b, A), '1')
                self.assertEqual(cost(name, b, A, 'separate'), '4' if b >= beta else '1')

    def test_signed_motion_is_disconnected(self):
        common, other = (run('B-open-limit', A, mode).model for mode in MODES)
        self.assertEqual(common.changes(2*D), (((-D, 0, False, True),),))
        self.assertEqual(other.changes(2*D), (((-D, 0, False, True), (D, D, True, True)),))
        self.assertEqual(other.extreme(2*D).steps[1].z, D)
        self.assertEqual(run('B-open-reverse', A).model.changes(2*D), (((0, D, True, False),),))

    def test_approach_a_strict_motion_limit(self):
        model = run('B-open-limit', A).model
        for tol in (F(1, 10**97), TINY, A):
            w = model.extreme(D, tolerance=tol)
            self.assertTrue(D-tol < measure(w) < D)
            self.assertEqual(w.steps[0].z, 0)
            self.assertLess(w.steps[1].z, 0)
            self.assertEqual(tuple(w.corrections), (w.correction,)*2)
        with self.assertRaises(ValueError):
            model.realize(Y, Y, D, zeros=(0, -D))

    def test_full_spread_at_singleton(self):
        model = run('B-singleton', A).model
        self.assertEqual(model.first(), (A, True))
        self.assertEqual(model.offsets(2*C), singleton(A))
        self.assertEqual(model.lower(A), (B, True))
        self.assertEqual(model.upper(A)[:2], (B, True))
        self.assertEqual(model.sections(A)[2], ((0, B, True, True),))

    def test_upper_profile_requires_exact_contacts(self):
        name = 'B-open-limit'
        h, k, r, c, _ = CASES[name]
        oracle = proof.prepare(h, k, r, c, A, 'shared')
        first, last = profile(run(name, A).model.limits, 2*r)
        with self.assertRaises(AssertionError):
            proof.check_profile(oracle, (first, last._replace(line=last.line._replace(strict=False))))
        with self.assertRaises(AssertionError):
            proof.check_profile(oracle, (first, last._replace(span=last.span._replace(left=False))))

    def test_strict_lower_cap_is_not_replaced_by_zero(self):
        model = run('conflict', A).model
        self.assertEqual(model.lower(B), NEXT)
        self.assertIsNone(model.fit(B, 0))
        tiny = measure(model.fit(B, TINY))
        self.assertTrue(0 < tiny <= TINY)

    def test_largest_change_checks_a_single_transition(self):
        model = free((B, A, -D, -D))
        self.assertEqual(model.upper(0), (A+D, True, 2, -1))
        self.assertEqual(model.lower(0), (A+D, True))
        self.assertEqual(measure(model.extreme(0)), A+D)


class Records(unittest.TestCase):
    def test_exact_pins_protect_both_narrow_records(self):
        for name, cheap, expensive in [('A-middle', '2', 'fail'), ('B-middle', '1', '4')]:
            for e in (0, A-TINY, A, A+TINY, Y/10, B, B+TINY, C, 2*C):
                for b in (0, TINY, A/2, A/2+TINY, A, A+TINY, B, B+TINY, 2*C):
                    self.assertEqual(cost(name, b, e), expensive if e+min(e, b) > B else cheap)
                    self.assertEqual(cost(name, b, e, 'separate'), expensive if e+b > B else cheap)

    def test_one_end_and_the_middle_are_enough(self):
        for name, cheap, expensive in [('A-middle', '2', 'fail'), ('B-middle', '1', '4')]:
            h, k, r, _, t = CASES[name]
            for measured in ((0, 2), (2, 4), (1, 2), (2, 3), (2,), (0, 1, 3, 4)):
                c = [0 if i in measured else None for i in range(5)]
                both = compare(h, k, r, c, A, t)
                costs = [minimum(a.at(2*r).union, {1425}) for a in both.values()]
                ok = 2 in measured and (0 in measured or 4 in measured)
                self.assertEqual(costs, [cheap if ok else expensive, expensive])

    def test_all_subsets_of_the_five_readings(self):
        for name, cheap, expensive in [('A-middle', '2', 'fail'), ('B-middle', '1', '4')]:
            h, k, r, _, t = CASES[name]
            for c in product((0, None), repeat=5):
                a = analyze(calibrate(h, k, r, c, A), t)
                pinned = c[2] == 0 and (c[0] == 0 or c[4] == 0)
                for b in (0, A, A+TINY, 2*r):
                    ok = pinned or c[2] == 0 and b <= A
                    self.assertEqual(minimum(a.at(b).union, {1425}), cheap if ok else expensive)

    def test_same_upper_limit_different_decisions(self):
        for name, cheap, expensive in [('A', '2', 'fail'), ('B', '1', '4')]:
            pin, loose = name+'-middle', name+'-interval-ends'
            for n in (pin, loose):
                self.assertEqual(run(n, A).model.upper(Y/10)[:2], (B, True))
            self.assertEqual(cost(pin, Y/10, A), cheap)
            self.assertEqual(cost(loose, Y/10, A), expensive)

    def test_the_tiniest_anchor_interval_can_matter(self):
        for name, cheap, expensive in [('A-middle', '2', 'fail'), ('B-middle', '1', '4')]:
            h, k, r, c, t = CASES[name]
            v = h[0].step.lo
            end = observed(h[0].step, (v-TINY, v+TINY), (-v-TINY, -v+TINY))
            a = analyze(calibrate((end, *h[1:-1], end), k, r, c, A), t)
            self.assertEqual(minimum(a.at(A).union, {1425}), cheap)
            self.assertEqual(minimum(a.at(A+TINY).union, {1425}), expensive)
            self.assertEqual(a.model.upper(A+TINY)[:2], (B, True))

    def test_middle_reading_alone(self):
        for name, cheap, expensive in [('A', '2', 'fail'), ('B', '1', '4')]:
            for mode in MODES:
                self.assertEqual(cost(name+'-middle-only', A, A, mode), cheap)
                self.assertEqual(cost(name+'-middle-only', A+TINY, A, mode), expensive)
                self.assertEqual(cost(name+'-middle-missing', 0, 0, mode), expensive)

    def test_opposite_effects_of_one_displaced_middle_reading(self):
        for name, direction, cheap, expensive in [('A', 'minus', '2', 'fail'), ('B', 'plus', '1', '4')]:
            for sign in ('minus', 'plus'):
                key = name+'-middle-'+sign
                self.assertEqual(cost(key, 0, A), cheap)
                self.assertEqual(cost(key, TINY, A), expensive if sign == direction else cheap)
                self.assertEqual(cost(key, 2*C, A), expensive if sign == direction else cheap)
                self.assertEqual(cost(key, 2*C, A, 'separate'), expensive)

    def test_positions_and_both_horizontal_assumptions(self):
        for name, values in [('A-middle', (('4', '4', '2'), ('fail', 'fail', 'fail'))),
                             ('B-middle', (('2', '1', '1'), ('fail', '4', '4')))]:
            for mode, wanted in zip(MODES, values, strict=True):
                hidden = stats(name, Y/10, A, mode)
                known = stats(name, Y/10, A, mode, horizontal='known')
                signed = stats(name, Y/10, A, mode, measurement='combined')
                self.assertEqual((hidden.least, known.least, signed.least), wanted)
                self.assertEqual(signed, stats(name, Y/10, A, mode, 'combined', 'known'))

    def test_extra_narrow_match_has_no_common_correction(self):
        b = Y/10
        common, other = (run('B-middle', A, mode) for mode in MODES)
        self.assertEqual(common.at(b).stage.tiles, (2,))
        self.assertEqual(other.at(b).stage.tiles, (2, 4))
        path = (0, 0, F('.02375'), 0, 0)
        m, p = F('.2025'), F('.12875')
        w = other.model.realize(m, p, b, zeros=path)
        self.assertEqual(w.steps[2], (path[2], F('.15625'), F('.20375'), F('.18'), -F('.18')))
        self.assertEqual(w.corrections, (0, 0, b, 0, 0))
        self.assertEqual(common.model.requirements(path), (path[2], path[2]-A, None))
        with self.assertRaises(ValueError):
            common.model.realize(m, p, 2*C, zeros=path)

    def test_strict_corner(self):
        self.assertIsNone(run('B-shared').cuts[3])
        self.assertEqual(run('B-shared', 0, 'separate').cuts[3], (A, False))
        for b in (A, A+TINY, D):
            self.assertEqual(cost('B-shared', b), '1')
            self.assertEqual(cost('B-shared', b, 0, 'separate'), '4' if b > A else '1')
        for e in (TINY, A/2, A, A+TINY):
            expected = START if e > A else Onset(A-e, False)
            self.assertEqual(run('B-shared', e).cuts[3], expected)
            self.assertEqual(run('B-shared', e, 'separate').cuts[3], expected)

    def test_same_marginals_at_the_corner(self):
        b = Y/10
        common, other = (run('B-shared', 0, mode).model for mode in MODES)
        self.assertEqual(common.sections(b), other.sections(b))
        self.assertEqual(common.sections(b), (((-b, b, True, True),),)*2)
        self.assertNotEqual(common.changes(b), other.changes(b))
        self.assertEqual(common.changes(b), (singleton(0),))

    def test_correction_range_inside_tile_four(self):
        a = run('B-shared', A/2)
        box = a.tiles[3].box
        self.assertEqual(a.model.offsets(A/2, box), ())
        self.assertEqual(a.model.offsets(A, box), ((A/2, A, False, True),))
        self.assertEqual(a.model.offsets(D, box), ((A/2, Y/10, False, False),))

    def test_readings_at_the_strict_corner(self):
        for mode in MODES:
            self.assertEqual(cost('B-shared-line', 0, 0, mode), 'impossible target')
            self.assertEqual(cost('B-shared-line', TINY, 0, mode), '1' if mode == 'shared' else '4')
            self.assertEqual(cost('B-shared-line', 0, TINY, mode), '4')
            self.assertEqual(cost('B-shared-up', 0, 0, mode), '4')
            self.assertEqual(cost('B-shared-down', A, 0, mode), 'impossible target')
            self.assertEqual(cost('B-shared-down', A+TINY, 0, mode), '1' if mode == 'shared' else '4')

    def test_displaced_readings_need_no_saved_counts(self):
        self.assertEqual(cost('B-shared-high', A), '0')
        self.assertEqual(cost('B-shared-high', A+TINY), '1')
        self.assertEqual(cost('B-shared-high', A+TINY, 0, 'separate'), '4')

    def test_isolated_contact(self):
        for name, cheap, expensive in [('A-isolated', '2', 'fail'), ('B-isolated', '1', '4')]:
            for mode in MODES:
                self.assertEqual(cost(name, B-TINY, B, mode), cheap)
                self.assertEqual(cost(name, B, B, mode), expensive)
            self.assertEqual(cost(name, 2*D, B-TINY), cheap)
            self.assertEqual(cost(name, 2*D, B-TINY, 'separate'), expensive)

    def test_singleton_decision(self):
        for mode in MODES:
            self.assertEqual(cost('B-singleton', A-TINY, A, mode), 'impossible history')
            self.assertEqual(cost('B-singleton', A, A, mode), '1')
            self.assertEqual(cost('B-singleton', A+TINY, A, mode), '1' if mode == 'shared' else '4')
        self.assertIsNone(run('B-singleton').model.first())

    def test_disjoint_counts_across_maps(self):
        for mode, e, b, wanted in (
                ('shared', 0, A, (16, 16)), ('separate', 0, A, (16, 16)),
                ('shared', 0, A+TINY, (26, 20)), ('separate', 0, A+TINY, (26, 26)),
                ('shared', TINY, A, (26, 26)), ('shared', A/2, A/2, (16, 16)),
                ('shared', A/2, A/2+TINY, (26, 26))):
            result = stats('four-counts', b, e, mode)
            self.assertEqual((result.disjoint[-1], result.maximum[-1]), wanted)
            self.assertEqual(bool(result.full[-1]), wanted[0] == wanted[1])

    def test_one_band_for_all_three_geometries(self):
        a = run('four-counts', TINY)
        m, p = F('.05')+TINY/2, WIDE
        w = a.model.realize(m, p, A, correction=A, zeros=(A+TINY, A-TINY))
        self.assertEqual(measure(w), 2*TINY)
        self.assertEqual(a.tiles[5].masks[-1], (177, 481, 1577))
        self.assertTrue(contains(a.tiles[5].box.minus, m) and contains(a.tiles[5].box.plus, p))

    def test_joint_list_and_joint_maximum(self):
        result = stats('four-counts', B)
        self.assertIsNone(result.joint)
        self.assertEqual(result.together, 5)
        self.assertEqual(stats('four-counts', B, mode='separate').joint, 6)

    def test_signed_orders_stay_together(self):
        for name in CASES:
            for mode in MODES:
                a = run(name, 0, mode)
                for s in a.stages:
                    result = outcome(selection('pairs', 'combined', 'hidden', None, None), a.tiles, s)
                    if result:
                        self.assertTrue(result.joint and result.together)
                        for matches in result.lists:
                            self.assertIn(tuple(matches), ((), (13285, 16435, 19375)))


class Independent(unittest.TestCase):
    def test_r434_one_physical_zero_as_a_special_case(self):
        for h, k, r, _, _ in CASES.values():
            original = one_zero(h, k)
            model = calibrate(h, k, r, (0,)*len(h))
            for b in (0, r/2, r, 2*r):
                self.assertTrue(proof.graph.equal(original.at(min(b, r)), model.at(b)))
                if model.upper(b):
                    self.assertEqual(model.upper(b)[:2], (0, True))

    def test_r436_at_zero_and_for_every_separate_correction(self):
        for _, _, h, k, r, c, e, t in scenarios():
            old = independent(h, k, r, c)
            for mode, a in compare(h, k, r, c, e, t).items():
                model = a.model
                for b in (0,) if mode == 'shared' else (0, r/3, 2*r-e, 2*r):
                    d = min(2*r, e+b)
                    self.assertTrue(proof.graph.equal(model.at(b), old.at(d)))
                    self.assertEqual(model.sections(b), old.sections(d))
                    self.assertEqual(model.changes(b), old.changes(d))
                    self.assertEqual(model.lower(b), old.lower(d))

    def test_no_readings_recover_unrestricted_positions(self):
        for h, k, r, _, t in CASES.values():
            both = compare(h, k, r, target=t)
            old = independent(h, k, r)
            for a in both.values():
                self.assertEqual(len(a.stages), 1)
                self.assertEqual(a.model.sections(0), old.sections(2*r))
                self.assertEqual(a.model.changes(2*r), old.changes(0))

    def test_fixed_band_profiles(self):
        for h, k, r, c, _ in CASES.values():
            e = r/3
            for edges in ((Y, Y), (0, 0), (WIDE, X)):
                for mode in MODES:
                    model = calibrate(h, k, r, c, e, separate=mode == 'separate', edges=edges)
                    oracle = proof.prepare(h, k, r, c, e, mode, given(edges))
                    proof.check_profile(oracle, profile(model.limits, model.maximum))
                    if mode == 'shared':
                        self.assertEqual(model.offsets(2*r), oracle.offsets(2*r))

    def test_history_reversal(self):
        for name, _, h, k, r, c, e, t in scenarios():
            forward = compare(h, k, r, c, e, t)
            backward = compare(h[::-1], k, r, c[::-1], e, t)
            for mode in MODES:
                a, b = forward[mode], backward[mode]
                self.assertEqual(a.stages, b.stages, name)
                for level in (0, r, 2*r):
                    self.assertEqual(a.model.lower(level), b.model.lower(level))
                    change = a.model.changes(level)
                    opposite = None if change is None else tuple(
                        tuple((-hi, -lo, right, left) for lo, hi, left, right in reversed(group))
                        for group in reversed(change))
                    self.assertEqual(opposite, b.model.changes(level), name)

    def test_decision_contacts_independent_of_calibration_order(self):
        for name in ('A-middle', 'B-middle', 'B-singleton', 'B-middle-plus'):
            h, k, r, c, t = CASES[name]
            order = (0, 2, 1, *range(3, len(h)))
            seq = tuple(h[i] for i in order)
            moved = tuple(c[i] for i in order)
            for mode, a in compare(seq, k, r, moved, A, t).items():
                self.assertEqual(a.stages, run(name, A, mode).stages)

    def test_unequal_mismatch_and_wrap_witness(self):
        for name in ('A-middle', 'B-middle', 'half-open', 'half-or-ordinary', 'gap'):
            h, k, r, c, _ = CASES[name]
            for mode in MODES:
                model = run(name, A, mode).model
                for b in (0, r, 2*r):
                    if w := model.extreme(b):
                        proof.validate(h, k, r, c, A, b, mode, w)

    def test_independent_checker_rejects_wrong_u(self):
        model = free((0, 0), A)
        w = model.realize(X, X, B, correction=A)
        for wrong in (w._replace(correction=0), w._replace(corrections=(0, A)),
                      w._replace(corrections=(None, None)), w._replace(correction=None)):
            with self.assertRaises(ValueError):
                proof.validate(model.pairs, 0, D, model.readings, A, B, 'shared', wrong)

    def test_fixed_band_can_eliminate_a_possible_target(self):
        self.assertEqual(cost('B-shared', D, A), '4')
        self.assertEqual(cost('B-shared', D, A, edges=(Y, X)), '1')
        self.assertEqual(cost('B-shared', D, A, edges=(0, 0)), 'impossible history')

    def test_one_shot_iterators(self):
        h, k, r, c, t = CASES['B-shared']
        a = compare(iter(h), k, r, iter(c), A, t)
        self.assertEqual(a, compare(h, k, r, c, A, t))


class Validation(unittest.TestCase):
    def test_wrong_history(self):
        for series in ([None], [FREE.step], ['raw']):
            with self.assertRaises(ValueError):
                calibrate(series, 0, H)
        with self.assertRaises(ValueError):
            calibrate((PIN,), 0, H, separate=1)
        with self.assertRaises(ValueError):
            analyze(free((0,)), object())

    def test_unknown_readings(self):
        for values in ((), (None, None), (False,), (0.,), (D+TINY,), (-D-TINY,)):
            with self.assertRaises(ValueError):
                calibrate((PIN,), 0, D, values)

    def test_radius_edges_and_cap(self):
        for bad in (-TINY, H+TINY, 0., True):
            for k, r, edges in ((bad, D, None), (H, bad, None), (0, D, (bad, 0))):
                with self.assertRaises(ValueError):
                    calibrate((PIN,), k, r, edges=edges)

    def test_individual_allowance(self):
        for e in (-TINY, 2*D+TINY, 0., True, None):
            with self.assertRaises(ValueError):
                free((0,), e)

    def test_beta_checked_before_use(self):
        model = free((0,))
        for f in (model.at, model.sections, model.offsets, model.changes, model.upper,
                  model.lower, model.extreme, analyze(model).at):
            f(0)
            for b in (-TINY, 2*D+TINY, 0., True, None):
                with self.assertRaises(ValueError):
                    f(b)

    def test_realization_inputs(self):
        model = free((0, 0))
        for kw in (dict(zeros=()), dict(zeros=(0, D+TINY)), dict(zeros=(False, 0)),
                   dict(zeros=(0, 0.)), dict(zeros=(D, D)), dict(zeros=(0, A)),
                   dict(correction=0.), dict(correction=False), dict(correction=B)):
            with self.assertRaises(ValueError):
                model.realize(X, X, A, **kw)

    def test_motion_inputs(self):
        model = free((0, B))
        for cap in (-TINY, 2*D+TINY, 0., False):
            with self.assertRaises(ValueError):
                model.fit(0, cap)
            with self.assertRaises(ValueError):
                model.realize(X, X, 0, cap=cap)
        for tol in (-TINY, 0, 2., True):
            with self.assertRaises(ValueError):
                model.extreme(A, tolerance=tol)
        with self.assertRaises(ValueError):
            model.realize(X, X, 0, zeros=(0, B), cap=B-TINY)

    def test_no_single_correction_in_control(self):
        model = free((0,), separate=True)
        with self.assertRaises(ValueError):
            model.offsets(0)
        with self.assertRaises(ValueError):
            model.realize(X, X, 0, correction=0)

    def test_marginal_request(self):
        a = run('B-shared')
        self.assertIsNone(a.support((), 0))
        self.assertIsNone(a.support((4,), D))
        for q in (0, 5, False, 1.):
            with self.assertRaises(ValueError):
                a.support((q,), B)

    def test_calibration_alone(self):
        a = analyze(free((0,)))
        self.assertEqual(a.at(B).state, 'possible history')
        self.assertEqual(a.thresholds(())['history'], START)
        self.assertIsNone(a.thresholds(())['target'])


class DirectionOfMotion(unittest.TestCase):
    """The entire set of possible absolute changes can agree across both models."""

    def test_same_position_marginals_and_opposite_signed_support(self):
        common, other = (run('B-shared-down', A, mode).model for mode in MODES)
        for b in (0, TINY, A/2, A, A+TINY, B, C, D):
            lo, hi = max(-B, A-b), min(B, A+b)
            marginals = (((lo, B, True, True),), ((-hi, hi, True, True),))
            self.assertEqual(common.sections(b), marginals)
            self.assertEqual(other.sections(b), marginals)
            self.assertEqual(common.changes(b), (((-B-hi, 0, True, True),),))
            self.assertEqual(other.changes(b), (((-B-hi, hi-lo, True, True),),))

    def test_same_entire_motion_range_different_decisions(self):
        name = 'B-shared-down'
        shared, separate = (run(name, A, mode) for mode in MODES)
        self.assertEqual(shared.cuts, (START, NEXT, NEXT, None))
        self.assertEqual(separate.cuts, (START, NEXT, NEXT, NEXT))
        for b in (0, TINY, A/2, A, A+TINY, B, C, D):
            for model in (shared.model, separate.model):
                self.assertEqual(model.lower(b), START)
                self.assertEqual(model.upper(b)[:2], (min(D, C+b), True))
            if b:
                self.assertEqual(cost(name, b, A), '1')
                self.assertEqual(cost(name, b, A, 'separate'), '4')

    def test_crossing_for_every_positive_independent_budget(self):
        for b in (TINY, A/2, A, B, C, D):
            gap = min(A, b)
            path = (A-gap, A+gap)
            common, other = (run('B-shared-down', A, mode).model for mode in MODES)
            self.assertEqual(common.requirements(path), (B+2*gap, gap, None))
            w = other.realize(WIDE, X, b, zeros=path)
            self.assertEqual(measure(w), 2*gap)
            with self.assertRaises(ValueError):
                common.realize(WIDE, X, b, zeros=path)

    def test_one_correction_needs_opposite_signs_for_two_parts(self):
        a = run('B-shared-down', A)
        self.assertEqual(a.model.offsets(A/2, a.tiles[1].box), ((-A/2, 0, True, False),))
        self.assertEqual(a.model.offsets(A/2, a.tiles[2].box), ((0, A/2, False, True),))
        self.assertEqual(a.model.offsets(A/2, a.tiles[3].box), ())

    def test_impossible_target_even_after_history_acceptance(self):
        a, d = (run('A-stages-from-zero', A, mode) for mode in MODES)
        self.assertEqual(a.model.first(), START)
        self.assertIsNone(a.thresholds((1425,))['target'])
        self.assertEqual(d.thresholds((1425,))['target'], (F('.0195'), False))


class Totals(unittest.TestCase):
    def test_entire_shifted_independent_region(self):
        """Translate the original ε axis, allowing ε above 2ρ by dropping its ceiling."""
        def translated(rows, e, maximum):
            for i, j, c, s in rows:
                if i == 6:
                    # Only the domain ceiling uses +R. The reading rows use −R.
                    self.assertEqual((j, c, s), (0, maximum, False))
                elif -6 in (i, j):
                    c += e
                yield (i, j, c, s)
            yield (-6, 0, F(0), False)

        def convert(regions):
            def v(i):
                return (3 if i > 0 else -3) if abs(i) == 6 else i
            return [[(v(i), v(j), c, s) for i, j, c, s in q] for q in regions]

        for _, _, h, k, r, c, e, _ in scenarios():
            old = independent(h, k, r, c)
            model = calibrate(h, k, r, c, e, separate=True)
            shifted = [translated(q, e, 2*r) for q in old.regions]
            self.assertTrue(proof.graph.equal(convert(shifted), convert(model.regions)))

    def test_inventory_of_motion_changes(self):
        from tests.test_ring_lag_bias_archive import rows
        groups = {tag: {r['scenario'] for r in rows('comparison') if r['motion'] == tag}
                  for tag in ('only separate', 'larger', 'contact')}
        self.assertEqual([len(v) for v in groups.values()], [31, 132, 6])
        self.assertEqual(len(groups['larger'] | groups['contact']), 138)
        changed = {r['scenario'] for r in rows('comparison') if r['added_tiles']}
        self.assertEqual(len(changed), 103)
        self.assertEqual(len(set(r['scenario'] for r in rows('cases')) -
                             changed-groups['larger']-groups['contact']), 96)

    def test_changes_to_the_least_choice(self):
        from tests.test_ring_lag_bias_archive import rows
        comparison = rows('comparison')
        for role, n in (('hidden', 54), ('known', 63), ('signed', 63)):
            diff = {r['scenario'] for r in comparison if r['shared_'+role] and
                    r['shared_'+role] != r['separate_'+role]}
            self.assertEqual(len(diff), n)
        for a, b, n in (('1', '4', 45), ('2', 'fail', 18)):
            changed = {r['scenario'] for r in comparison
                       if (r['shared_signed'], r['separate_signed']) == (a, b)}
            self.assertEqual(len(changed), n)
        same = {r['scenario'] for r in comparison if r['motion'] == 'same' and r['shared_signed']
                and r['shared_signed'] != r['separate_signed']}
        self.assertEqual(same, {'B-shared-down@1/100'})

    def test_new_targets_and_extra_orders(self):
        from tests.test_ring_lag_bias_archive import rows
        comparison = rows('comparison')
        extra = {r['scenario'] for r in comparison if not r['shared_signed'] and r['separate_signed']}
        self.assertEqual(len(extra), 32)
        more = {r['scenario'] for r in comparison if r['same_union'] == '0' and r['shared_signed']}
        self.assertEqual(len(more), 64)
        self.assertEqual(len(more | extra), 96)

    def test_simultaneous_changes_in_any_selection(self):
        from tests.test_ring_lag_bias_archive import rows
        table = {(r['scenario'], r['mode'], r['interval'], r['scope']): r for r in rows('by_map')}
        diff, same, least = set(), set(), set()
        for r in rows('comparison'):
            if not r['shared_signed']:
                continue
            n = r['scenario']
            for scope in rows('scopes'):
                x, y = (table[n, mode, r[mode+'_interval'], scope['scope']] for mode in MODES)
                if x['least'] != y['least']:
                    least.add(n)
                if x['attainable'] != y['attainable']:
                    diff.add(n)
                    if r['same_union'] == '1':
                        same.add(n)
        self.assertEqual((len(diff), len(same), len(least)), (71, 7, 63))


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

    def test_all_published_examples(self):
        self.assertEqual(cli('--list').splitlines(), [s[0] for s in scenarios()])
        for name, _, h, k, r, c, e, t in scenarios():
            result = query(h, k, r, c, t, e)
            self.assertIn('One common correction u', result, name)
            self.assertIn('Separate corrections at measured checks', result, name)

    def test_named_or_fixed_allowance(self):
        direct = cli('--scenario', 'B-middle', '--epsilon', '.01', '--beta', '.015')
        self.assertEqual(cli('--scenario', 'B-middle@1/100', '--beta', '3/200'), direct)
        self.assertIn('Possible u · [-0.01, 0.01]', direct)
        self.assertIn('Equivalent individual allowance 0.025', direct)
        self.assertIn('shared never, separate 0.01375', direct)

    def test_exact_record(self):
        result = cli('--mismatch', '0', '--exact', '0', '--bound', '.2',
                     '--direction', U, '--reading', '0', '--radius', '0', '--rho', '0', '--beta', '0')
        self.assertIn('s in [0, 0]', result)
        self.assertIn('At β = 0 · possible', result)
        self.assertIn('Signed changes · none', result)

    def test_raw_pair_command(self):
        self.assertEqual(cli('--pair', '0 .4 P 0 .4 U 0 .4 .11 .11 -.15 -.07',
            '--pair', '0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19',
            '--mismatch', '0', '--a', '-.001', '--b', '.001', '--bound', '.2',
            '--direction', U, '--reading', '.35', '--radius', '.25',
            '--rho', '.02', '--zeros', '0 0', '--measurement', 'combined', '--counts', 'lower'),
            lines('B-shared', measurement='combined', choice='lower'))

    def test_calibration_only(self):
        text = cli('--scenario', 'B-open-limit', '--epsilon', '.01', '--calibration',
                   '--beta', '.05', '--support')
        self.assertIn('every fit has D < 0.04', text)
        self.assertIn('every fit has D ≤ 0.04', text)
        self.assertIn('within 0.000001 µm of excluded limit', text)
        self.assertNotIn('Target ·', text)
        self.assertNotIn('First match', text)

    def test_quiet_and_extreme_examples(self):
        text = lines('B-middle', epsilon=A, beta=Y/10)
        self.assertIn('D 0 · u 0 · spread 0', text)
        self.assertIn('D 0.02 · u', text)
        self.assertIn('D 0.05 · separate · spread 0.05', text)
        self.assertIn('correction 0.015, residual 0.00875', text)
        self.assertIn('Possible u in this tile', text)

    def test_exact_threshold_and_signed_ids(self):
        text = lines('B-middle', epsilon=A, beta=Y/10, measurement='combined',
                     choice='lower', ids=True, support=True)
        self.assertIn('lower never · two never · all never', text)
        self.assertIn('lower >0.01 · two >0.01 · all never', text)
        self.assertIn('Geometry 1425 · orders 13285 16435 19375', text)
        self.assertIn('union order IDs 13285 16435 19375', text)
        self.assertIn('saved order IDs 13285 16435 19375', text)

    def test_order_selection_and_signed_products(self):
        result = lines('B-pin', order=13285, measurement='combined', choice='none', ids=True, beta=0)
        self.assertIn('eligible orders 1', result)
        self.assertIn('union order IDs 13285', result)
        self.assertIn('saved order IDs 13285', result)
        self.assertEqual(result.count('link 76    product'), 4)

    def test_missing_link_is_distinct_from_separation(self):
        a = lines('B-pin', site=('upper', 0), measurement='combined')
        self.assertIn('no signed circulation link', a)
        self.assertNotIn('separated', a)
        b = lines('B-pin', problem='original', measurement='combined')
        self.assertIn('eligible orders 49', b)
        self.assertIn('separated', b)
        self.assertIn('no signed circulation link', lines('B-pin', order=22, measurement='combined'))

    def test_history_before_target_and_link(self):
        text = lines('B-shared-line', site=('upper', 0), measurement='combined')
        self.assertIn('{0} | impossible target', text)
        self.assertIn('(0, 0.04] | no signed circulation link', text)
        self.assertIn('impossible history', lines('wrong-reading', measurement='combined'))

    def test_disjoint_maxima_and_lists_are_distinct(self):
        text = lines('four-counts', beta=B, choice='all')
        self.assertIn('26/20', text)
        self.assertIn('26/26', text)
        self.assertIn('All lists together · tile none · all maxima together · tile 5', text)
        self.assertIn('All lists together · tile 6 · all maxima together · tile 6', text)

    def test_fixed_edges_and_strict_entry(self):
        text = cli('--scenario', 'half-open', '--beta', '0', '--edges', '0', '0')
        self.assertIn('Known distances m 0, p 0', text)
        self.assertIn('History β >0', text)
        self.assertIn('At β = 0 · impossible history', text)

    def test_disconnected_marginals(self):
        text = cli('--scenario', 'split-middle', '--calibration', '--epsilon', '.15', '--beta', '0', '--support')
        self.assertIn('z1 {-0.1} · z2 [-0.1, -0.05] ∪ [0.05, 0.1] · z3 {0.1}', text)
        self.assertIn('z2−z1 · [0, 0.05] ∪ [0.15, 0.2]', text)

    def test_displaced_and_missing_readings(self):
        self.assertEqual(zeros('0 ? -1/100'), (0, None, -A))
        text = cli('--scenario', 'B-shared', '--zeros', '0 ?', '--beta', '.02')
        self.assertIn('Readings in order · 0 ? · ? means unobserved', text)
        self.assertIn(' · unread', text)
        self.assertEqual(cli('--scenario', 'B-shared', '--unread'), lines('B-shared-unread'))

    def test_exact_fraction_and_tiny_contact(self):
        text = cli('--scenario', 'B-shared', '--epsilon', '1/1000000000000000000',
                   '--beta', '.01', '--counts', 'lower', '--measurement', 'combined')
        self.assertIn('lower >9999999999999999/1000000000000000000', text)
        self.assertIn('4 | match at some settings', text)

    def test_radius_or_mismatch_is_overridden_explicitly(self):
        text = cli('--scenario', 'B-shared', '--rho', '.03', '--mismatch', '.025')
        self.assertIn('ρ = 0.03', text)
        self.assertIn('κ = 0.025', text)
        self.assertIn('β in [0, 0.06]', text)

    def test_invalid_norms_on_cache_hits(self):
        h, k, r, c, t = CASES['B-middle']
        query(h, k, r, c, t, 0, 0)
        for e, b, v in ((0., 0, c), (False, 0, c), (0, False, c), (0, 0., c), (0, 0, [False]*5)):
            with self.assertRaises(ValueError):
                query(h, k, r, v, t, e, b)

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
            calibration([], 0, 0, support=0)

    def test_invalid_zero_inputs(self):
        for flags in (('--zeros', '?'), ('--zeros', ''), ('--zeros', '0 -1/0'),
                      ('--zeros', '0 .021'), ('--zeros', '0 0', '--unread'),
                      ('--beta', '-.001'), ('--beta', '.040001'), ('--epsilon', '-.001'), ('--epsilon', '0.040001')):
            self.assertIn('error:', cli('--scenario', 'B-shared', *flags, invalid=True))

    def test_conflicting_allowances(self):
        self.assertIn('error:', cli('--scenario', 'A-middle@1/100', '--epsilon', '0', invalid=True))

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
