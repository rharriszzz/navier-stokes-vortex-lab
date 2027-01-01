"""R438 boundary tests. All lengths in µm. All comparisons exact."""
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from functools import cache
from io import StringIO
from itertools import pairwise, product
import unittest
from unittest.mock import patch

from physics_first.ring_lag_arc import Onset
from physics_first.ring_lag_bias import calibrate as zero_readings
from physics_first.ring_lag_readings_bounds import profile
from physics_first.ring_lag_reference import MODES, Pair, analyze, calibrate, compare
from physics_first.ring_lag_reference_cases import CONTROLS, scenarios
from physics_first.ring_lag_reference_paths import exclusive, first
from physics_first.ring_lag_reference_query import calibration, main, pair, query, zeros
from physics_first.ring_lag_report import contains
from physics_first.ring_lag_report_query import selection
from physics_first.ring_lag_report_regions import minimum
from physics_first.ring_lag_steps_cases import H, N, P, TINY, U, exact
from physics_first.ring_lag_zero_audit import outcome
from physics_first.ring_lag_zero_cases import anchor, directions, observed
from tests import ring_lag_reference_oracle as proof
from tests.test_ring_lag_reference_archive import archived, at_band, rows

CASES = {n: (h, k, r, c, e, t) for n, _, h, k, r, c, e, t in scenarios()}
A, B, C, D, X, Y, WIDE = map(F, ('.01', '.02', '.03', '.04', '.1', '.15', '.2'))
START, NEXT = Onset(F(0), True), Onset(F(0), False)
NARROW = (('A', '2', 'fail'), ('B', '1', '4'))
ORIGIN = exact(0, U, U)
FREE = anchor(ORIGIN, -3*H, 3*H)


@cache
def run(name, mode='fixed', e=None, **kw):
    h, k, r, c, base, t = CASES[name]
    return analyze(calibrate(h, k, r, c, base if e is None else e, mode=mode, **kw), t)


def cost(name, b, mode='fixed', e=None, **kw):
    result = run(name, mode, e, **kw).at(b)
    return result.state if result.union is None else minimum(result.union, {1425})


def stats(name, b, mode='fixed', e=None, measurement='position', horizontal='hidden'):
    a = run(name, mode, e)
    return outcome(selection('pairs', measurement, horizontal, None, None), a.tiles, a.at(b).stage)


def pin(x):
    return anchor(ORIGIN, x, x)


def exact_set(value):
    return ((value, value, True, True),)


def closed(a, b):
    return ((a, b, True, True),)


def motion(w):
    return max((abs(t.z-s.z) for s, t in pairwise(w.steps)), default=F(0))


def translate(h, c, delta):
    return (tuple(Pair(q.step, *(tuple(x+delta for x in t) for t in (q.plus, q.minus))) for q in h),
            tuple(None if x is None else x+delta for x in c))


class Scales(unittest.TestCase):
    def test_exact_zeros_pin_the_indicated_positions(self):
        m = calibrate((FREE, FREE), 0, C, (A, -A), mode='scale')
        self.assertEqual(m.relative(D), (exact_set(A), exact_set(-A)))
        self.assertEqual(m.sections(D), (closed(-A, C), closed(-C, A)))
        self.assertEqual(m.changes(D), (exact_set(-B),))
        self.assertEqual(m.offsets(D), closed(-B, B))
        self.assertEqual(m.window((A, -A)), (-B, B, True, True))
        self.assertIsNone(m.window((0, 0)))

    def test_position_readings_apply_to_z_minus_u(self):
        h, c = (FREE, FREE), (0, -B)
        for mode in MODES:
            q = calibrate(h, H, C, c, A, mode=mode)
            w = q.realize(X, Y, B, zeros=(C, 0), correction=B)
            self.assertEqual(tuple(i.z for i in w.steps), (C, 0))
            self.assertEqual(tuple(i.w for i in w.indicated), (C, 0) if mode == 'fixed' else (A, -B))
            self.assertEqual(proof.validate(h, H, C, c, A, B, mode, w)[0], C)

    def test_scale_difference_erases_a_common_translation(self):
        m = run('B-shared@1/200', 'scale').model
        a, b = (m.realize(Y, A, A, correction=u, zeros=(u-A/2, u+A/2)) for u in (-A, A))
        self.assertEqual(a.indicated, b.indicated)
        for x, y in zip(a.steps, b.steps, strict=True):
            self.assertEqual(y, (x.z+B, x.x, x.y, x.r_plus+B, x.r_minus+B))
        self.assertEqual(motion(a), motion(b))

    def test_missing_reading_keeps_both_endpoint_corrections(self):
        for mode in MODES:
            q = calibrate((pin(A),), 0, B, mode=mode)
            z = A if mode == 'fixed' else B
            v = q.realize(0, 0, A, zeros=[z], correction=A)
            self.assertEqual(v.steps[0], (z, 0, 0, z, z))
            self.assertEqual(v.indicated[0], (A, A, A))
            self.assertEqual(q.offsets(D), closed(-D, D) if mode == 'fixed' else closed(-C, A))

    def test_unread_endpoint_can_determine_u(self):
        q = calibrate([pin(A)], 0, B, mode='scale')
        self.assertEqual(q.realize(0, 0, B, zeros=[-A]).correction, -B)
        with self.assertRaises(ValueError):
            q.realize(0, 0, B, zeros=[-A], correction=0)

    def test_no_measured_zero_still_restricts_u(self):
        q = calibrate([pin(C), pin(-A)], 0, B, mode='scale')
        self.assertEqual(q.first(), (A, True))
        self.assertEqual(q.offsets(D), exact_set(-A))
        self.assertEqual(q.window((C, -A)), (-A, -A, True, True))
        self.assertIsNone(q.window((C, -A), A-TINY))
        self.assertIsNone(q.window((C, -A-TINY)))

    def test_two_unread_positions_cannot_use_different_shifts(self):
        h = pin(B+TINY), pin(-B)
        for q in h:
            self.assertIsNotNone(calibrate([q], 0, B, mode='scale').first())
        self.assertIsNone(calibrate(h, H, B, mode='scale').first())

    def test_displaced_zero_reading_can_rule_out_the_same_scale(self):
        h = [pin(C)]
        self.assertEqual(calibrate(h, 0, D, [A]).first(), (B, True))
        self.assertIsNone(calibrate(h, 0, D, [A], B-TINY, mode='scale').first())
        self.assertEqual(calibrate(h, 0, D, [A], B, mode='scale').first(), START)

    def test_radius_extreme_and_linear_positions_outside_the_grid(self):
        for sign in (-1, 1):
            h, c = (pin(sign*3*H),), (sign*H,)
            self.assertIsNone(calibrate(h, 0, H, c, 2*H).first())
            q = calibrate(h, 0, H, c, 2*H, mode='scale')
            self.assertEqual(q.first(), (2*H, True))
            self.assertEqual(q.offsets(2*H), exact_set(-sign*2*H))
            self.assertEqual(q.sections(2*H), (exact_set(sign*H),))
            self.assertEqual(q.relative(2*H), (exact_set(sign*3*H),))
            self.assertIsNone(q.sections(2*H-TINY))
            self.assertEqual(q.realize(0, 0, 2*H).steps[0].z, sign*H)
            self.assertIsNone(calibrate([pin(sign*(3*H+TINY))], 0, H, mode='scale').first())

    def test_full_allowance_still_enforces_indication(self):
        q = calibrate([pin(3*H)], H, H, [H-TINY], 2*H, mode='scale')
        self.assertIsNone(q.first())
        self.assertEqual(calibrate([pin(3*H)], H, H, mode='scale').first(), (2*H, True))

    def test_radius_zero(self):
        for mode in MODES:
            q = run('pinned-zero', mode).model
            self.assertEqual(q.maximum, 0)
            self.assertEqual(q.sections(0), (exact_set(0),)*2)
            self.assertEqual(q.upper(0)[:2], (0, True))
            self.assertEqual(q.window((0, 0)), (0, 0, True, True))
            self.assertEqual(exclusive(q), ())

    def test_empty_has_all_corrections_and_zero_motion(self):
        for mode in MODES:
            q = calibrate([], H, H, mode=mode)
            self.assertEqual(q.offsets(2*H), closed(-2*H, 2*H))
            self.assertEqual(q.fit(0, 0).steps, ())
            self.assertEqual(q.extreme(2*H).indicated, ())
            self.assertEqual(q.lower(0), START)
            self.assertEqual(q.upper(0), (0, True, 0, 0))
            self.assertEqual(q.changes(0), ())

    def test_single_feasible_occurrence(self):
        for mode in MODES:
            q = calibrate([FREE], H, H, [H], H, mode=mode)
            self.assertEqual(q.upper(2*H), (0, True, 0, 0))
            self.assertEqual(q.changes(H), ())
            self.assertEqual(motion(q.extreme(H)), 0)

    def test_repeated_checks_need_distinct_positions(self):
        for mode in MODES:
            q = calibrate([FREE]*3, H, B, [A, -A, B], mode=mode)
            self.assertEqual(q.changes(B), (exact_set(-B), exact_set(C)))
            self.assertEqual(q.lower(B), (C, True))
            self.assertEqual(q.upper(B)[:2], (C, True))
            self.assertEqual(motion(q.fit(B, C)), C)

    def test_contradictory_raw_data(self):
        for mode in MODES:
            for name in ('conflict-equal', 'wrong-reading', 'zero-resolved', 'half-impossible'):
                q = run(name, mode).model
                self.assertIsNone(q.first())
                self.assertIsNone(q.fit(q.maximum, q.maximum))
                self.assertIsNone(q.extreme(q.maximum))
                self.assertEqual(q.offsets(q.maximum), ())

    def test_long_repeated_history(self):
        h, c = (FREE,)*80, (0, None, B, -A)*20
        for mode in MODES:
            q = calibrate(iter(h), 0, C, iter(c), mode=mode)
            self.assertEqual(q.upper(0)[:2], (C+B, True))
            self.assertEqual(q.lower(0), (C, True))
            self.assertEqual(motion(q.fit(0, C)), C)
            self.assertEqual(len(q.extreme(0).steps), len(h))


class Origin(unittest.TestCase):
    def test_translate_every_linear_input_and_allowed_interval(self):
        for name, d in product(('B-radius', 'A-radius-missing', 'four-counts@1/200',
                                'B-open-limit@3/100', 'half-open'), (F(7, 13), -3*H)):
            h, k, r, c, e, t = CASES[name]
            shifted, observed_c = translate(h, c, d)
            moved = compare(shifted, k, r, observed_c, e, t, origin=d)
            for mode in MODES:
                q, a = run(name, mode), moved[mode]
                self.assertEqual(a.stages, q.stages)
                self.assertEqual(a.model.limits, q.model.limits)
                self.assertEqual(exclusive(a.model), exclusive(q.model))
                for b in (0, r, 2*r):
                    self.assertEqual(q.model.changes(b), a.model.changes(b))
                    self.assertEqual(q.model.offsets(b), a.model.offsets(b))
                    for piece in q.at(b).pieces:
                        old = piece.witness
                        fit = a.model.realize(old.m, old.p, b, zeros=[s.z+d for s in old.steps],
                                              correction=old.correction)
                        self.assertEqual(tuple(tuple(x+d for x in item) for item in old.indicated),
                                         fit.indicated)
                        proof.validate(shifted, k, r, observed_c, e, b, mode, fit, origin=d)

    def test_translating_only_endpoints_is_a_different_experiment(self):
        h, c = (pin(B),), (B,)
        for mode in MODES:
            q = calibrate(h, 0, B, c, mode=mode)
            self.assertEqual(q.first(), START)
            other = calibrate([pin(C)], 0, B, c, mode=mode)
            self.assertIsNone(other.first())

    def test_anchored_and_translated_intervals(self):
        x = calibrate((pin(B), pin(-B)), 0, B, mode='scale')
        y = calibrate((pin(C), pin(-A)), 0, B, mode='scale')
        z = calibrate((pin(C), pin(-A)), 0, B, origin=A, mode='scale')
        self.assertEqual([q.offsets(D) for q in (x, y, z)], [exact_set(0), exact_set(-A), exact_set(0)])
        self.assertEqual([q.changes(D) for q in (x, y, z)], [(exact_set(-D),)]*3)

    def test_half_grid_is_a_phase_boundary_only(self):
        for mode in MODES:
            obs = observed(exact(H, N, N), 2*H, 0)
            q = calibrate([obs], 0, H, [H], mode=mode)
            self.assertEqual(q.realize(0, 0, 0).steps[0], (H, H, H, 2*H, 0))
            with self.assertRaises(ValueError):
                q.realize(H, 0, H)

    def test_zero_step_has_no_resolved_direction(self):
        for mode in MODES:
            for directions_ in ((P, U), (U, N), (N, N)):
                bad = observed(directions(*directions_), 0, 0)
                self.assertIsNone(calibrate([bad], H, H, mode=mode).first())


class StrictCorner(unittest.TestCase):
    def test_the_four_tiles(self):
        a = run('B-shared', 'scale')
        self.assertEqual([None if q.masks is None else minimum(q.masks, {1425}) for q in a.tiles],
                         [None, '1', '0', '4'])

    def test_same_physical_paths_can_require_fewer_counts(self):
        name = 'B-shared@1/200'
        self.assertEqual([cost(name, A, mode) for mode in MODES], ['4', '1'])
        for mode in MODES:
            q = run(name, mode).model
            self.assertEqual(exclusive(q), ())
            self.assertEqual(q.lower(A), START)
            self.assertEqual(q.changes(A), (closed(-A, A),))
            self.assertEqual(q.sections(A), (closed(-C/2, C/2),)*2)
            self.assertEqual(q.relative(A), (closed(-A/2, A/2),)*2 if mode == 'scale' else q.sections(A))

    def test_fixed_crossing_witness(self):
        name, z = 'B-shared@1/200', (A/2, C/2)
        a, b = (run(name, mode).model for mode in MODES)
        v = a.realize(WIDE, X, A, zeros=z, correction=A)
        self.assertEqual(tuple(q.w for q in v.indicated), z)
        self.assertEqual(motion(v), A)
        with self.assertRaises(ValueError):
            b.realize(WIDE, X, A, zeros=z, correction=A)
        v = b.realize(Y, X, A, zeros=z, correction=A)
        self.assertEqual(tuple(q.w for q in v.indicated), (-A/2, A/2))
        self.assertEqual(motion(v), A)

    def test_same_physical_paths_can_require_more_counts(self):
        name = 'B-radius'
        self.assertEqual([cost(name, A/2, mode) for mode in MODES], ['1', '4'])
        for mode in MODES:
            q = run(name, mode).model
            self.assertEqual(exclusive(q), ())
            self.assertEqual(q.changes(A/2), (closed(-B, B),))
            self.assertEqual(q.sections(A/2), (closed(-A, A),)*2)
            self.assertEqual(q.offsets(A/2), closed(-A/2, A/2))
            self.assertEqual(q.lower(A/2), START)

    def test_scale_crossing_witness(self):
        z, u = (0, A), -A/2
        a, b = (run('B-radius', mode).model for mode in MODES)
        v = b.realize(WIDE, X, A/2, zeros=z, correction=u)
        self.assertEqual(tuple(q.w for q in v.indicated), (A/2, C/2))
        self.assertEqual(motion(v), A)
        self.assertEqual(v.indicated[0].a_plus, X+A)
        self.assertEqual(v.steps[0].r_plus, X+A/2)
        with self.assertRaises(ValueError):
            a.realize(WIDE, X, A/2, zeros=z, correction=u)
        self.assertEqual(motion(a.realize(Y, X, A/2, zeros=z, correction=u)), A)

    def test_exact_zero_readings(self):
        for mode in MODES:
            a = run('B-shared', mode)
            self.assertIsNone(a.cuts[3])
            self.assertEqual(a.model.changes(D), (exact_set(0),))
            self.assertEqual(cost('B-shared', D, mode), '1')
            self.assertEqual(a.model.relative(D), (exact_set(0),)*2 if mode == 'scale'
                             else (closed(-B, B),)*2)

    def test_the_corner_as_a_function_of_radius_and_individual_error(self):
        # In both records the last tile requires a strict crossing,
        # with the two checks in opposite order.
        for name in ('B-shared', 'four-counts'):
            h, k, _, c, _, t = CASES[name]
            for r in (0, A/2, A-TINY, A, A+TINY, C, H):
                for e in {v for v in (0, TINY, A/2, A-TINY, A, A+TINY, 2*r) if v <= 2*r}:
                    v = compare(h, k, r, c, e, t)
                    for b in {q for q in (0, TINY, A/2, A, r, 2*r) if q <= 2*r}:
                        fixed = v['fixed'].cuts[-1]
                        scale = v['scale'].cuts[-1]
                        self.assertEqual(bool(fixed and fixed.admits(b)), r > A and e > 0 and e+b > A)
                        self.assertEqual(bool(scale and scale.admits(b)), e > A and r+b > A)

    def test_no_closed_replacement_of_a_strict_contact(self):
        self.assertEqual(run('B-shared', e=A/2).cuts[3], (A/2, False))
        self.assertIsNone(run('B-shared', 'scale', A).cuts[3])
        self.assertEqual(run('B-shared', 'scale', A+TINY).cuts[3], START)
        self.assertEqual(run('B-radius', 'scale').cuts[3], NEXT)
        self.assertIsNone(run('B-radius').cuts[3])
        self.assertEqual(cost('B-radius', 0, 'scale'), '1')
        self.assertEqual(cost('B-radius', TINY, 'scale'), '4')

    def test_corrections_conditioned_on_crossing(self):
        fixed, scale = run('B-shared@1/200'), run('B-radius', 'scale')
        box = fixed.tiles[-1].box
        self.assertEqual(fixed.model.offsets(A/2, box), ())
        self.assertEqual(fixed.model.offsets(A, box), ((A/2, A, False, True),))
        self.assertEqual(fixed.model.offsets(D, box), ((A/2, C/2, False, False),))
        self.assertEqual(scale.model.offsets(A/2, box), ((-A/2, 0, True, False),))
        self.assertEqual(scale.model.offsets(B, box), ((-B, 0, False, False),))

    def test_equal_indications_on_the_threshold(self):
        name = 'B-shared-line'
        for mode in MODES:
            self.assertEqual(cost(name, 0, mode), 'impossible target')
            self.assertEqual(cost(name, TINY, mode), '1' if mode == 'fixed' else 'impossible target')
            self.assertEqual(cost(name, 0, mode, TINY), '4')
            self.assertEqual(run(name, mode).model.upper(D)[:2], (0, True))

    def test_all_high_indications(self):
        self.assertEqual([cost('B-shared-high', A, x) for x in MODES], ['0', '0'])
        self.assertEqual([cost('B-shared-high', A+TINY, x) for x in MODES], ['1', '0'])
        self.assertEqual([cost('B-shared-high', TINY, x, A) for x in MODES], ['4', '0'])

    def test_same_absolute_motion_opposite_signed_intervals(self):
        for mode in MODES:
            up, down = (run('B-shared-'+x, mode, A).model for x in ('up', 'down'))
            for b in (0, TINY, A/2, A, B, D):
                extent = min(D, C+b) if mode == 'fixed' else C
                self.assertEqual(up.changes(b), (closed(0, extent),))
                self.assertEqual(down.changes(b), (closed(-extent, 0),))
                self.assertEqual(up.upper(b)[:2], down.upper(b)[:2])
                self.assertEqual(up.lower(b), down.lower(b))
                self.assertEqual(cost('B-shared-up', b, mode, A), '4')
                wanted = '1' if b and mode == 'fixed' else 'impossible target'
                self.assertEqual(cost('B-shared-down', b, mode, A), wanted)

    def test_opposite_corrections_for_two_separate_tiles(self):
        a = run('B-shared-down', e=A)
        self.assertEqual(a.model.offsets(A/2, a.tiles[1].box), ((-A/2, 0, True, False),))
        self.assertEqual(a.model.offsets(A/2, a.tiles[2].box), ((0, A/2, False, True),))
        self.assertEqual(a.model.offsets(A/2, a.tiles[3].box), ())
        self.assertIsNone(a.at(A/2).joint)

    def test_both_horizontal_assumptions(self):
        for name, b, left, right in (('B-shared@1/200', A, ('fail', '4', '4'), ('2', '1', '1')),
                                     ('B-radius', A/2, ('2', '1', '1'), ('fail', '4', '4'))):
            for mode, wanted in zip(MODES, (left, right), strict=True):
                values = [stats(name, b, mode, measurement=v, horizontal=q).least for v, q in
                          (('position', 'hidden'), ('position', 'known'), ('combined', 'known'))]
                self.assertEqual(tuple(values), wanted)
                self.assertEqual(stats(name, b, mode, measurement='combined').least, values[-1])

    def test_interpretations_of_an_unread_record(self):
        for mode in MODES:
            q = run('B-shared-unread', mode)
            self.assertEqual(q.model.upper(0)[:2], (D, True))
            self.assertEqual(q.model.upper(D)[:2], (D, True))
            self.assertEqual(q.cuts[3], START)
            self.assertEqual(q.model.offsets(D), closed(-D, D))


class Narrow(unittest.TestCase):
    def test_five_readings_as_error_varies(self):
        for name, cheap, expensive in NARROW:
            for e in (0, A-TINY, A, A+TINY, C/2, B, B+TINY, C, 2*C):
                for b in (0, TINY, A/2, A/2+TINY, A, A+TINY, B, B+TINY, 2*C):
                    self.assertEqual(cost(name+'-middle', b, e=e), expensive if e+min(e, b) > B else cheap)
                    self.assertEqual(cost(name+'-middle', b, 'scale', e), expensive if e > B else cheap)

    def test_all_32_subsets_separately_for_each_record(self):
        for name, cheap, expensive in NARROW:
            h, k, r, _, _, t = CASES[name+'-middle']
            for c in product((0, None), repeat=5):
                for mode, check in compare(h, k, r, c, A, t).items():
                    middle = c[2] == 0
                    end = c[0] == 0 or c[4] == 0
                    for b in (0, TINY, A, A+TINY, C/2, 2*r):
                        protected = middle and (mode == 'scale' or end or b <= A)
                        self.assertEqual(minimum(check.at(b).union, {1425}),
                                         cheap if protected else expensive, (name, c, b, mode))

    def test_middle_only_and_middle_missing(self):
        for name, cheap, expensive in NARROW:
            key = name+'-middle-only'
            self.assertEqual(cost(key, A, e=A), cheap)
            self.assertEqual(cost(key, A+TINY, e=A), expensive)
            self.assertEqual(cost(key, 2*C, 'scale', A), cheap)
            for mode in MODES:
                self.assertEqual(cost(name+'-middle-missing', 0, mode), expensive)

    def test_exact_endpoints_and_interval_endpoints(self):
        for name, cheap, expensive in NARROW:
            for mode in MODES:
                for label in ('middle', 'interval-ends'):
                    key = name+'-'+label
                    self.assertEqual(run(key, mode, A).model.upper(C/2)[:2], (B, True))
                    wanted = expensive if label == 'interval-ends' and mode == 'fixed' else cheap
                    self.assertEqual(cost(key, C/2, mode, A), wanted)

    def test_a_positive_interval_at_the_anchors(self):
        for name, cheap, expensive in NARROW:
            h, k, r, c, _, t = CASES[name+'-middle']
            end = anchor(h[0].step, -TINY, TINY)
            for mode, check in compare((end, *h[1:-1], end), k, r, c, A, t).items():
                self.assertEqual(minimum(check.at(A).union, {1425}), cheap)
                self.assertEqual(minimum(check.at(A+TINY).union, {1425}),
                                 expensive if mode == 'fixed' else cheap)

    def test_measured_position_is_independent_of_u_only_in_w(self):
        m = run('B-middle@1/100', 'scale').model
        self.assertEqual(m.relative(C/2)[2], closed(-A, A))
        self.assertEqual(m.sections(C/2)[2], closed(-C/2-A, C/2+A))
        self.assertEqual(m.relative(C/2)[0], exact_set(0))
        self.assertEqual(m.sections(C/2)[0], closed(-C/2, C/2))

    def test_possible_motion_at_the_anchored_ends(self):
        for name, _, _ in NARROW:
            a, d = (run(name+'-middle', mode, A).model for mode in MODES)
            self.assertEqual(a.changes(C/2), (closed(-B, B),)*4)
            self.assertEqual(d.changes(C/2), (closed(-A, A), closed(-B, B), closed(-B, B), closed(-A, A)))
            self.assertEqual(a.offsets(C/2), closed(-A, A))
            self.assertEqual(d.offsets(C/2), closed(-C/2, C/2))

    def test_displaced_indication_must_cross_the_correct_side(self):
        for name, cheap, expensive in NARROW:
            sign = 'minus' if name == 'A' else 'plus'
            for direction in ('minus', 'plus'):
                key = name+'-middle-'+direction
                self.assertEqual(cost(key, 0, e=A), cheap)
                self.assertEqual(cost(key, TINY, e=A), expensive if direction == sign else cheap)
                self.assertEqual(cost(key, 2*C, 'scale', A), cheap)
                wanted = expensive if direction == sign else cheap
                self.assertEqual(cost(key, 0, 'scale', A+TINY), wanted)

    def test_unread_middle_with_a_tighter_radius(self):
        for name, cheap, expensive in NARROW:
            key = name+'-radius-missing'
            self.assertEqual(cost(key, D), cheap)
            self.assertEqual(cost(key, 0, 'scale'), cheap)
            self.assertEqual(cost(key, TINY, 'scale'), expensive)
            self.assertEqual(run(key).model.upper(D)[:2], (B, True))
            q = run(key, 'scale').model
            self.assertEqual(q.upper(A/2)[:2], (B+A/2, True))
            self.assertEqual(q.upper(A)[:2], (C, name == 'B'))
            self.assertEqual(q.upper(D)[:2], (C, name == 'B'))

    def test_middle_crossing_needs_a_signed_translation(self):
        for name, _, _ in NARROW:
            model = run(name+'-radius-missing', 'scale')
            tile = model.tiles[0 if name == 'A' else 3].box
            value = model.model.offsets(A/2, tile)
            self.assertEqual(value, ((0, A/2, False, True),) if name == 'A' else ((-A/2, 0, True, False),))

    def test_signed_orders_survive_together(self):
        group = selection('pairs', 'combined', 'hidden', None, None)
        for name, mode in product(CASES, MODES):
            a = run(name, mode)
            for stage in a.stages:
                result = outcome(group, a.tiles, stage)
                if result:
                    self.assertTrue(result.joint and result.together)
                    for matches in result.lists:
                        self.assertIn(tuple(matches), ((), (13285, 16435, 19375)))


class Limits(unittest.TestCase):
    def test_quiet_fit_is_not_a_guarantee(self):
        for mode in MODES:
            q = run('B-middle', mode, A).model
            self.assertEqual(q.lower(C/2), START)
            self.assertEqual(q.upper(C/2)[:2], (B, True))
            self.assertEqual(motion(q.fit(C/2, 0)), 0)
            self.assertEqual(motion(q.extreme(C/2)), B)

    def test_disconnected_middle_one_position_at_both_joins(self):
        for mode in MODES:
            q = run('split-middle', mode, X).model
            self.assertEqual(q.sections(0)[1], ((-X, -X/2, True, True), (X/2, X, True, True)))
            self.assertEqual(q.lower(0), (Y, True))
            self.assertEqual(q.upper(0)[:2], (WIDE, True))
            self.assertEqual(q.changes(0), (((0, X/2, True, True), (Y, WIDE, True, True)),)*2)
            self.assertIsNone(q.fit(0, Y-TINY))
            self.assertEqual(motion(q.fit(0, Y)), Y)

    def test_an_excluded_small_change(self):
        for mode in MODES:
            q = run('conflict', mode, A).model
            self.assertEqual(q.lower(B), NEXT)
            self.assertIsNone(q.fit(B, 0))
            self.assertTrue(0 < motion(q.fit(B, TINY)) <= TINY)

    def test_known_band_is_an_additional_constraint(self):
        for mode in MODES:
            q = run('B-shared', mode, A/2, edges=(WIDE, X))
            self.assertEqual(q.model.first(), (A/2, False) if mode == 'fixed' else None)
            self.assertEqual(q.at(A).state, 'possible' if mode == 'fixed' else 'impossible history')

    def test_open_motion_limit(self):
        for key in ('B-open-limit', 'B-open-reverse'):
            x, y = (run(key, mode, A).model for mode in MODES)
            for b in (0, A-TINY, A, C, 2*D):
                self.assertEqual(x.upper(b)[:2], (min(C+b, D), b < A))
                self.assertEqual(y.upper(b)[:2], (C, True))
                self.assertEqual(x.lower(b), (max(0, A-b), True))
                self.assertEqual(y.lower(b), (A, True))

    def test_reach_an_isolated_point_from_the_other_side(self):
        key = 'B-open-limit'
        x, y = (run(key, mode, C).model for mode in MODES)
        self.assertEqual(x.upper(C-TINY)[:2], (D, False))
        self.assertEqual(x.upper(C)[:2], (D, True))
        self.assertEqual(x.changes(C), (((-D, 0, False, True), (D, D, True, True)),))
        self.assertEqual(y.changes(2*D), (((-D, 0, False, True),),))
        self.assertEqual(cost(key, C, e=C), '4')
        self.assertEqual(cost(key, C, 'scale', C), '1')
        self.assertEqual(cost(key, 0, 'scale', 2*C), '4')

    def test_approach_without_rounding_an_excluded_end(self):
        for mode in MODES:
            q = run('B-open-limit', mode, B).model
            self.assertEqual(q.upper(D)[:2], (D, False))
            for tol in (A, TINY, F(1, 10**50)):
                self.assertTrue(D-tol < motion(q.extreme(D, tolerance=tol)) < D)
            with self.assertRaises(ValueError):
                q.realize(Y, Y, D, zeros=(0, -D))

    def test_strict_and_singleton_history_thresholds(self):
        self.assertEqual(run('half-open').model.first(), NEXT)
        self.assertIsNone(run('half-open', 'scale').model.first())
        self.assertEqual(run('strict').model.first(), (A, False))
        self.assertIsNone(run('strict', 'scale').model.first())
        key = 'B-singleton@3/200'
        self.assertEqual(cost(key, A/2-TINY), 'impossible history')
        self.assertEqual(cost(key, A/2), '1')
        self.assertEqual(cost(key, A/2+TINY), '4')
        self.assertEqual(cost(key, 2*C, 'scale'), 'impossible history')

    def test_isolated_match(self):
        for name, cheap, expensive in NARROW:
            key = name+'-isolated'
            self.assertEqual(cost(key, B-TINY, e=B), cheap)
            self.assertEqual(cost(key, B, e=B), expensive)
            self.assertEqual(cost(key, 2*D, 'scale', B), cheap)
            self.assertEqual(cost(key, 0, 'scale', D), expensive)

    def test_one_full_grid_change(self):
        for mode in MODES:
            q = run('full-change-swap', mode, 2*H).model
            self.assertEqual(q.changes(0), (exact_set(2*H),))
            self.assertEqual(q.lower(0), (2*H, True))
            self.assertEqual(motion(q.extreme(0)), 2*H)

    def test_pinning_a_path_cannot_erase_a_change(self):
        for mode in MODES:
            q = calibrate((FREE, FREE), 0, B, mode=mode)
            w = q.realize(0, 0, B, zeros=(-B, B), cap=D)
            self.assertEqual(motion(w), D)
            with self.assertRaises(ValueError):
                q.realize(0, 0, B, zeros=(-B, B), cap=D-TINY)


class WholeHistories(unittest.TestCase):
    def test_radius_proof_cannot_drop_a_sum_of_two_positions(self):
        # With these wide but finite intervals, the first magnitude must
        # be below the second. At w1=w2=.6 they meet at .2 instead.
        h = CASES['unrestricted'][0]
        fixed, scale = (calibrate(h, 0, H, mode=mode) for mode in MODES)
        self.assertEqual(exclusive(fixed), ((-2*H, -WIDE, True, True), (WIDE, 2*H, True, True)))
        self.assertEqual(first(exclusive(fixed)), (WIDE, True))
        self.assertEqual(exclusive(scale), ())
        with self.assertRaises(ValueError):
            scale.realize(WIDE, X, WIDE, zeros=[H, H], correction=-WIDE)
        w = scale.realize(WIDE, X, WIDE, zeros=[H, H], correction=-WIDE+TINY)
        self.assertEqual(tuple(q.w for q in w.indicated), (H+WIDE-TINY,)*2)

    def test_both_differences_can_be_nonempty(self):
        name = 'B-middle@1/100'
        a, b = (exclusive(run(name, mode).model) for mode in MODES)
        self.assertEqual(first(a), NEXT)
        self.assertEqual(first(b), NEXT)
        self.assertEqual(a, ((-A, 0, True, False), (0, A, False, True)))
        self.assertEqual(b, ((-C, 0, True, False), (0, C, False, True)))

    def test_isolated_signed_correction(self):
        self.assertEqual(exclusive(run('B-open', 'scale').model), ((-C, -B, True, False),))
        self.assertIn((-C, -C, True, True), exclusive(run('A-open', 'scale').model))

    def test_scale_intersection_can_fail_because_of_the_diameter(self):
        q = calibrate((FREE, FREE, FREE), 0, B, mode='scale')
        self.assertEqual(q.window((C, 0, -A)), (-A, -A, True, True))
        self.assertIsNone(q.window((C, 0, -A-TINY)))
        self.assertTrue(all(q.window(v) for v in ((C, 0, 0), (0, 0, -A-TINY))))

    def test_fixed_reading_spread_checks_nonadjacent_readings(self):
        q = calibrate((FREE,)*3, 0, B, [0, None, 0], A)
        self.assertEqual(q.window((A, B, -A)), (0, 0, True, True))
        self.assertIsNone(q.window((A, 0, -A-TINY)))
        self.assertIsNone(q.window((A, B+TINY, 0)))

    def test_unconstrained_zero_changes_and_tightly_coupled_differences(self):
        for mode in MODES:
            q = calibrate((FREE, FREE), H, C, [0, 0], A, mode=mode)
            self.assertEqual(q.sections(B), (closed(-C, C),)*2)
            self.assertEqual(q.changes(B), (closed(-B, B),))
            self.assertEqual(q.upper(B)[:2], (B, True))
            with self.assertRaises(ValueError):
                q.realize(0, 0, B, zeros=(-C, C))

    def test_given_indicated_path_has_a_signed_correction_interval(self):
        a = run('B-radius', 'scale')
        w = a.model.realize(WIDE, X, A/2, zeros=(0, A), correction=-A/2)
        self.assertEqual(a.model.window(s.w for s in w.indicated), (-C/2, -A/2, True, True))
        self.assertEqual(a.model.window((A/2, C/2), A/2), (-A/2, -A/2, True, True))

    def test_proof_rejects_an_invented_correction_at_a_missing_check(self):
        h, k, r, c, e, _ = CASES['A-radius-missing']
        q = run('A-radius-missing', 'scale').at(A/2)
        w = q.pieces[0].witness
        self.assertNotEqual(w.correction, 0)
        mixed = list(w.indicated)
        mixed[2] = mixed[2]._replace(a_plus=w.steps[2].r_plus)
        with self.assertRaises(ValueError):
            proof.validate(h, k, r, c, e, A/2, 'scale', w._replace(indicated=tuple(mixed)))

    def test_proof_checks_both_endpoint_signs(self):
        h, k, r, c, e, _ = CASES['B-radius']
        w = run('B-radius', 'scale').model.realize(WIDE, X, A/2, zeros=(0, A), correction=-A/2)
        for replacement in (w._replace(correction=A/2), w._replace(indicated=w.indicated[::-1]),
                            w._replace(steps=(w.steps[0]._replace(r_minus=w.steps[0].r_minus+TINY),
                                              w.steps[1]))):
            with self.assertRaises(ValueError):
                proof.validate(h, k, r, c, e, A/2, 'scale', replacement)

    def test_proof_rejects_a_closed_substitute_for_an_open_peak(self):
        h, k, r, c, e, _ = CASES['B-open-limit@3/100']
        q = run('B-open-limit@3/100', 'scale').model
        curve, = profile(q.limits, q.maximum)
        oracle = proof.prepare(h, k, r, c, e, 'scale')
        proof.check_profile(oracle, [curve])
        with self.assertRaises(AssertionError):
            proof.check_profile(oracle, [curve._replace(line=curve.line._replace(strict=False))])


class OneSetting(unittest.TestCase):
    def test_sixteen_twenty_and_twenty_six(self):
        for key, b, expected in (
                ('four-counts', A, ((16, 16), (16, 16))),
                ('four-counts', A+TINY, ((26, 20), (16, 16))),
                ('four-counts@1/200', A/2, ((16, 16), (16, 16))),
                ('four-counts@1/200', A/2+TINY, ((26, 26), (16, 16))),
                ('four-radius', TINY, ((16, 16), (26, 26)))):
            for mode, wanted in zip(MODES, expected, strict=True):
                v = stats(key, b, mode)
                self.assertEqual((v.disjoint[-1], v.maximum[-1]), wanted)
                self.assertEqual(bool(v.full[-1]), wanted[0] == wanted[1])
                self.assertEqual(exclusive(run(key, mode).model), ())

    def test_a_joint_maximum_can_miss_the_full_list(self):
        v = stats('four-counts', B)
        self.assertIsNone(v.joint)
        self.assertEqual(v.together, 5)
        self.assertEqual(v.best[-1], 5)
        self.assertFalse(v.full[-1])
        self.assertEqual(stats('four-counts', B, 'scale').joint, 4)

    def test_one_actual_band_across_maps(self):
        for name, mode, z, u in (('four-counts@1/200', 'fixed', (C/2, A/2), A),
                                 ('four-radius', 'scale', (A, 0), -A/2)):
            q = run(name, mode)
            m, p = F('.0525'), WIDE
            w = q.model.realize(m, p, abs(u), zeros=z, correction=u)
            self.assertEqual(tuple(i.w for i in w.indicated), (C/2, A/2))
            self.assertEqual(q.tiles[5].masks[-1], (177, 481, 1577))
            self.assertTrue(contains(q.tiles[5].box.minus, m) and contains(q.tiles[5].box.plus, p))
            self.assertEqual(stats(name, abs(u), mode).joint, 6)

    def test_fixed_band_can_preclude_the_target(self):
        for mode in MODES:
            q = run('B-shared', mode, edges=(Y, 0))
            self.assertEqual(q.at(D).state, 'impossible target')
            self.assertEqual(q.thresholds((1425,))['history'], START)

    def test_reversal_negates_and_reorders_signed_support(self):
        for name in ('B-shared-up@1/100', 'B-open-limit@3/100', 'four-radius', 'A-radius-missing'):
            h, k, r, c, e, t = CASES[name]
            checks = compare(h[::-1], k, r, c[::-1], e, t)
            for mode in MODES:
                a, d = run(name, mode), checks[mode]
                self.assertEqual(a.stages, d.stages)
                for b in (0, r, 2*r):
                    self.assertEqual(a.model.sections(b), d.model.sections(b)[::-1])
                    desired = tuple(tuple((-y, -x, v, u) for x, y, u, v in spans[::-1])
                                    for spans in d.model.changes(b)[::-1])
                    self.assertEqual(a.model.changes(b), desired)

    def test_repeated_informative_steps_have_distinct_unknowns(self):
        for mode in MODES:
            a = run('B-repeat', mode, A+TINY)
            w = a.model.realize(WIDE, X, 0, zeros=(0, A+TINY, -A, A+TINY))
            self.assertNotEqual(w.indicated[0], w.indicated[2])
            self.assertEqual(a.stages, run('B-shared', mode, A+TINY).stages)


class Totals(unittest.TestCase):
    def test_exact_comparison_counts(self):
        earlier = [r for r in rows('comparison') if r['scenario'] not in CONTROLS]
        self.assertEqual(len(earlier), 1135)
        changed = defaultdict(set)
        for r in earlier:
            n = r['scenario']
            self.assertFalse(r['only_scale'])
            if r['only_fixed']:
                changed['tiles'].add(n)
            if r['same_union'] == '0':
                changed['union'].add(n)
            if r['motion'] not in ('neither', 'same'):
                changed[r['motion']].add(n)
                changed['motion'].add(n)
            for p in ('hidden', 'known', 'signed'):
                x, y = r['fixed_'+p], r['scale_'+p]
                if x and y and x != y:
                    changed[p].add(n)
        self.assertEqual({k: len(s) for k, s in changed.items()},
            {'tiles': 107, 'union': 102, 'motion': 61, 'only fixed': 22, 'fixed higher': 34,
             'fixed contact': 2, 'scale contact': 3, 'signed': 43, 'known': 51, 'hidden': 46})

    def test_exclusive_physical_paths(self):
        choices = {name: set() for name in CASES}
        for r in rows('exclusive'):
            choices[r['scenario']].add(r['mode'])
        totals = Counter(tuple(sorted(value)) for key, value in choices.items() if key not in CONTROLS)
        self.assertEqual(totals, {(): 104, ('fixed',): 41, ('scale',): 52, MODES: 70})
        self.assertEqual([choices[k] for k in CONTROLS], [set(), set(), {'scale'}, {'scale'}])

    def test_states_and_simultaneous_choices(self):
        stage = {(r['scenario'], r['mode'], r['interval']): r['state'] for r in rows('ranges')}
        maps = {(r['scenario'], r['mode'], r['interval'], r['scope']): r for r in rows('by_map')}
        seen = defaultdict(set)
        for r in rows('comparison'):
            n = r['scenario']
            if n in CONTROLS:
                continue
            keys = [(n, mode, r[mode+'_interval']) for mode in MODES]
            s, t = (stage[key] for key in keys)
            if s != t:
                seen['state'].add(n)
            if s != 'possible' or t != 'possible':
                continue
            for site in rows('scopes'):
                a, b = (maps[*key, site['scope']] for key in keys)
                for item in ('orders', 'attainable', 'least'):
                    if a[item] != b[item]:
                        seen[item].add(n)
                for item in ('joint_lists', 'joint_maxima'):
                    if bool(a[item]) != bool(b[item]):
                        seen[item].add(n)
                if a['least'] != b['least']:
                    self.assertGreater(a['least'], b['least'])
                    if r['motion'] == 'same':
                        seen['equal peak'].add(n)
                    if r['exclusive'] == 'neither':
                        seen['equal paths'].add(n)
        self.assertEqual({k: len(v) for k, v in seen.items()}, dict(
            state=27, orders=75, attainable=69, least=60, joint_lists=23, joint_maxima=10,
            **{'equal peak': 50, 'equal paths': 28}))

    def test_controls_change_in_the_opposite_direction(self):
        extra = [r for r in rows('comparison') if r['scenario'] in CONTROLS]
        self.assertEqual(len(extra), 16)
        self.assertFalse(any(r['only_fixed'] for r in extra))
        self.assertEqual({r['scenario'] for r in extra if r['only_scale']}, set(CONTROLS))
        self.assertEqual({r['scenario'] for r in extra if r['scale_signed'] > r['fixed_signed']},
                         set(CONTROLS)-{'four-radius'})

    def test_fixed_reference_recovers_all_previous_common_corrections(self):
        for name, (h, k, r, c, e, t) in CASES.items():
            a, b = run(name).model, zero_readings(h, k, r, c, e)
            self.assertEqual(a.joint, b.joint)
            self.assertEqual(a.limits, b.limits)
            self.assertEqual(a.regions, b.regions)

    def test_fully_measured_paths_inside_the_radius(self):
        count = 0
        for name, (h, k, r, c, e, t) in CASES.items():
            if not h or not all(q is not None and abs(q)+e <= r for q in c):
                continue
            scale = run(name, 'scale')
            model = scale.model
            self.assertEqual(model.relative(2*r), model.relative(0))
            self.assertEqual(model.changes(2*r), model.changes(0))
            self.assertEqual(model.lower(2*r), model.lower(0))
            self.assertTrue(proof.graph.equal(model.at(2*r), model.at(0)))
            self.assertEqual(len(scale.stages), 1)
            count += 1
        self.assertGreater(count, 100)


class Validation(unittest.TestCase):
    def test_unknown_model(self):
        for mode in ('shared', 'separate', True, 0, None, 'moving'):
            with self.assertRaises(ValueError):
                calibrate((), 0, 0, mode=mode)

    def test_history_and_circular_data(self):
        with self.assertRaises(ValueError):
            calibrate([ORIGIN], H, H)
        for vals in ((1, 0), [H], [False, H], [0., H]):
            with self.assertRaises(ValueError):
                Pair(ORIGIN, vals)

    def test_unusable_edges(self):
        for edges in (1, [0], (False, 0), (0, H+TINY), (-TINY, H), (H, H, H)):
            with self.assertRaises(ValueError):
                calibrate([], H, H, edges=edges)

    def test_invalid_indications(self):
        for c in ([], (0, 0), (False,), (0.,), (D+TINY,), (-D-TINY,), ('?',)):
            with self.assertRaises(ValueError):
                calibrate([FREE], H, D, c, mode='scale')

    def test_exact_lengths_and_translated_interval(self):
        for x in (-TINY, H+TINY, False, 0., None):
            with self.assertRaises(ValueError):
                calibrate([], x, H)
            with self.assertRaises(ValueError):
                calibrate([], 0, x)
        for origin in (0., False, None):
            with self.assertRaises(ValueError):
                calibrate([], 0, 0, origin=origin)
        with self.assertRaises(ValueError):
            calibrate([FREE], 0, B, [0], origin=C)

    def test_invalid_allowance(self):
        for x in (-TINY, D+TINY, False, 0., None):
            with self.assertRaises(ValueError):
                calibrate([FREE], 0, B, [0], x)

    def test_wrong_beta_even_on_cache_hits(self):
        a = run('B-radius', 'scale')
        for call in (a.model.sections, a.model.relative, a.model.at, a.model.lower,
                     a.model.upper, a.model.extreme, a.model.changes, a.model.offsets, a.at):
            call(0)
            for v in (False, 0., None, -TINY, B+TINY):
                with self.assertRaises(ValueError):
                    call(v)

    def test_physical_path_input(self):
        q = run('B-radius', 'scale').model
        for path in ((), [0], [0, False], [0, A+TINY], [0., A], [A, -A, A]):
            with self.assertRaises(ValueError):
                q.realize(Y, 0, A, zeros=path)

    def test_correction_input(self):
        q = run('B-radius', 'scale').model
        for u in (-A-TINY, A+TINY, 0., True, [0, 0]):
            with self.assertRaises(ValueError):
                q.realize(Y, 0, A, correction=u)

    def test_correction_window_input(self):
        q = run('B-radius', 'scale').model
        for w in ([], [0], [0, False], [0., A], [A, -A, A]):
            with self.assertRaises(ValueError):
                q.window(w)
        with self.assertRaises(ValueError):
            q.window((0, 0), B+TINY)

    def test_change_limits_and_approach_distance(self):
        q = run('B-radius', 'scale').model
        for cap in (-TINY, B+TINY, 0., False):
            with self.assertRaises(ValueError):
                q.fit(0, cap)
            with self.assertRaises(ValueError):
                q.realize(Y, 0, A, cap=cap)
        for tolerance in (0, -TINY, .1, False):
            with self.assertRaises(ValueError):
                q.extreme(B, tolerance=tolerance)

    def test_target_or_tile(self):
        a = run('B-radius', 'scale')
        for index in (0, False, 5, -1, 1.):
            with self.assertRaises(ValueError):
                a.support([index], A)
        with self.assertRaises(ValueError):
            analyze(a.model, ())

    def test_single_use_iterators(self):
        h, k, r, c, e, t = CASES['B-radius']
        self.assertEqual(compare(iter(h), k, r, iter(c), e, t), compare(h, k, r, c, e, t))


def lines(name, **kw):
    h, k, r, c, e, t = CASES[name]
    return '\n'.join(query(h, k, r, c, t, kw.pop('epsilon', e), **kw))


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
        self.assertEqual(pair(text), Pair(directions(P, U), (-3*H, 4*H), (-4*H, 3*H)))
        self.assertEqual(pair(text+' .11 .11 -.15 -.07'), CASES['B-shared'][0][0])
        for name, (h, k, *_) in CASES.items():
            for generated, saved in zip(h, archived()[name][0], strict=True):
                for m, p in ((0, 0), (WIDE, X), (H, H)):
                    self.assertEqual(at_band(generated, k, m, p), at_band(saved, k, m, p))
        for extra in (' 1', ' 1 2', ' 2 1 3 4', ' x y 1 2', ' 1 2 3 1/0'):
            with self.assertRaises(argparse.ArgumentTypeError):
                pair(text+extra)

    def test_all_published_examples(self):
        self.assertEqual(cli('--list').splitlines(), [s[0] for s in scenarios()])
        for name, _, h, k, r, c, e, t in scenarios():
            result = query(h, k, r, c, t, e)
            self.assertIn('Fixed endpoints · r± = a±, w = z', result, name)
            self.assertIn('Same scale · r± = a± + u, w = z − u', result, name)

    def test_named_or_fixed_allowance(self):
        direct = cli('--scenario', 'B-middle', '--epsilon', '.01', '--beta', '.015')
        self.assertEqual(cli('--scenario', 'B-middle@1/100', '--beta', '3/200'), direct)
        self.assertIn('Possible u · [-0.01, 0.01]', direct)
        self.assertIn('Possible u · [-0.015, 0.015]', direct)
        self.assertIn('keeping w fixed across the sweep', direct)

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
        self.assertIn('every fit has D ≤ 0.03', text)
        self.assertIn('within 0.000001 µm of excluded limit', text)
        self.assertNotIn('Target ·', text)
        self.assertNotIn('First match', text)

    def test_quiet_and_extreme_examples(self):
        text = lines('B-middle', epsilon=A, beta=Y/10)
        self.assertIn('D 0 · u', text)
        self.assertIn('D 0.02 · u', text)
        self.assertIn('Physical', lines('B-middle', epsilon=A, beta=C/2, support=True))
        self.assertIn('residual', text)
        self.assertIn('Possible u in this tile', text)

    def test_exact_threshold_and_signed_ids(self):
        text = lines('B-radius', beta=A/2, measurement='combined',
                     choice='lower', ids=True, support=True)
        self.assertIn('lower never · two never · all never', text)
        self.assertIn('lower >0 · two >0 · all never', text)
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
        self.assertIn('16/16', text)
        text2 = lines('four-radius', beta=B, choice='all')
        self.assertIn('26/26', text2)
        self.assertIn('All lists together · tile none · all maxima together · tile 5', text)
        self.assertIn('All lists together · tile 6 · all maxima together · tile 6', text2)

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
        h, k, r, c, _, t = CASES['B-middle']
        query(h, k, r, c, t, 0, 0)
        for e, b, v in ((0., 0, c), (False, 0, c), (0, False, c), (0, 0., c), (0, 0, [False]*5)):
            with self.assertRaises(ValueError):
                query(h, k, r, v, t, e, b)

    def test_programmatic_validation_before_cache(self):
        lines('empty', epsilon=0, edges=(0, 0))
        for args in (dict(epsilon=False), dict(paths=0), dict(edges=(0, .0)), dict(limit=True), dict(limit=-1),
                     dict(order=1.0), dict(problem='wrong'), dict(horizontal='wrong'),
                     dict(choice='wrong'), dict(measurement='wrong'), dict(site=('lower', .0))):
            with self.assertRaises(ValueError):
                lines('empty', **args)
        with self.assertRaises(ValueError):
            query([], False, H, (), CASES['empty'][5])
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

    def test_signed_exclusive_path_windows(self):
        equal = lines('B-radius', paths=True)
        self.assertEqual(equal.count('only here before target · β never · u in empty'), 2)
        text = lines('B-middle', epsilon=A, paths=True, beta=A)
        self.assertIn('only here before target · β >0 · u in [-0.03, 0) ∪ (0, 0.03]', text)

    def test_relative_and_physical_ranges(self):
        text = cli('--scenario', 'B-radius', '--beta', '.005', '--calibration', '--support')
        self.assertIn('Physical z ranges, dependent · z1 [-0.01, 0.01]', text)
        self.assertIn('Indicated w ranges, dependent · w1 [-0.015, 0.015]', text)
        self.assertIn('a+ [0.11, 0.11], a− [-0.15, -0.07]', text)

    def test_default_endpoint_windows_allow_the_unwrapped_extremes(self):
        obs = pair('0 0 U 0 0 U 0 0')
        q = calibrate([obs], 0, H, mode='scale')
        self.assertEqual(q.relative(2*H), (closed(-3*H, 3*H),))
        self.assertEqual(q.sections(2*H), (closed(-H, H),))
        self.assertEqual(q.realize(0, 0, 2*H, zeros=[H], correction=-2*H).indicated[0].w, 3*H)

    def test_example_verifier_detects_changed_endpoints_and_limits(self):
        from tests.check_ring_lag_reference_examples import PREFIX, inspect
        flags = '--scenario B-radius --beta .005 --paths --support --limit 0'
        text = cli(*flags.split())
        cmd = PREFIX.strip()+' '+flags
        counts = Counter()
        inspect(cmd, text, counts)
        self.assertEqual(counts['commands'], 1)
        for a, d in (('a+ 0.11,', 'a+ 0.12,'), ('r+ 0.11,', 'r+ 0.12,'),
                     ('D ≤ 0.02', 'D < 0.02'), ('only here before target · β never',
                      'only here before target · β >0'), ('residual 0', 'residual 3')):
            self.assertIn(a, text)
            with self.assertRaises((ValueError, AssertionError)):
                inspect(cmd, text.replace(a, d, 1), Counter())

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
