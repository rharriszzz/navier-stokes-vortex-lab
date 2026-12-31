"""Ordered calibration from raw linear positions and absolute circular readings."""
import argparse
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
import unittest
from unittest.mock import patch

from physics_first.ring_lag_report import contains
from physics_first.ring_lag_report_query import selection
from physics_first.ring_lag_report_regions import minimum
from physics_first.ring_lag_sequence import calibrate
from physics_first.ring_lag_sequence_audit import analyze, compare
from physics_first.ring_lag_sequence_cases import scenarios
from physics_first.ring_lag_sequence_constraints import (
    M, P as PLUS, Z, Limit, advance, combine, eliminate, live, onset, substitute,
)
from physics_first.ring_lag_sequence_query import calibration, main, pair, query
from physics_first.ring_lag_steps_cases import H, N, P, TINY, U, exact
from physics_first.ring_lag_zero import Pair
from physics_first.ring_lag_zero_audit import compare as endpoints, outcome
from physics_first.ring_lag_zero_cases import anchor, directions, observed
from tests import ring_lag_sequence_oracle as proof
from tests import ring_lag_sequence_regions as regions

CASES = {name: (h, k, r, t) for name, h, k, r, t in scenarios()}
A, B, C, D, X, Y, W = map(F, ('.01', '.02', '.03', '.04', '.1', '.15', '.2'))


def run(name, mode='ordered', **kw):
    return compare(*CASES[name], **kw)[mode]


def at(name, d, mode='ordered', **kw):
    return run(name, mode, **kw).at(d)


def cost(name, d, mode='ordered', **kw):
    result = at(name, d, mode, **kw)
    return result.state if result.union is None else minimum(result.union, {1425})


def stats(name, d, mode='ordered', measurement='position', horizontal='hidden'):
    a = run(name, mode)
    return outcome(selection('pairs', measurement, horizontal, None, None), a.tiles, a.at(d).stage)


def zeros(name, d, n, j):
    check = run(name)
    return check.support([i for i, t in enumerate(check.tiles, 1) if t.masks and n in t.masks[j]], d)


def singleton(value):
    return ((value, value, True, True),)


class Projection(unittest.TestCase):
    def test_normalize_coefficients_and_opposites(self):
        self.assertEqual(combine((Limit(M, M, B, C), Limit(-M, M, 0), Limit(0, M, B))),
                         (Limit(M, 0, B), Limit(M, 0, A, C/2)))
        self.assertIsNone(combine((Limit(M, -M, 0, 0, True),)))
        self.assertIsNone(combine((Limit(M, -M, -TINY),)))
        self.assertEqual(combine((Limit(PLUS, -M, -A, 1),)), (Limit(-M, PLUS, -A, 1),))

    def test_cancelled_terms_can_require_motion(self):
        x = combine((Limit(-Z, M, A), Limit(Z, -M, -A, F(1), True)))
        self.assertEqual(eliminate(x, Z), (Limit(0, 0, 0, 1, True),))
        self.assertEqual(onset(eliminate(x, Z), H), (0, False))
        self.assertIsNone(onset(eliminate(x, Z), 0))

    def test_stronger_only_at_zero(self):
        limits = combine((Limit(M, 0, A), Limit(M, 0, A, 1, True), Limit(M, 0, B, 1),
                          Limit(M, 0, A, 2, True)))
        self.assertEqual(len(limits), 2)
        self.assertTrue(substitute(limits, 0)[0].strict)
        self.assertFalse(substitute(limits, TINY)[0].strict)

    def test_strict_at_the_last_change(self):
        self.assertIsNone(onset((Limit(0, 0, -2*H, 1, True),), 2*H))
        self.assertEqual(onset((Limit(0, 0, -2*H, 1),), 2*H), (2*H, True))

    def test_eliminate_a_doubled_term(self):
        self.assertEqual(eliminate(combine((Limit(-Z, M, A, 1), Limit(M, Z, D, 2, True))), Z),
                         (Limit(M, 0, (A+D)/2, F(3, 2), True),))

    def test_widening_cannot_rescue_an_empty_prefix(self):
        prefix = combine((Limit(-Z, 0, -B), Limit(Z, 0, A, 1)))
        next_step = advance(prefix)
        self.assertIsNone(substitute(next_step, A-TINY))
        self.assertIsNotNone(substitute(next_step, A))
        self.assertIsNone(advance((Limit(Z, 0, 0), Limit(-Z, 0, 0, 0, True))))

    def test_prune_whole_components(self):
        simple = (Limit(-M, 0, 0), Limit(M, 0, H))
        self.assertEqual(live((None, simple, simple, (*simple, Limit(M, 0, A)),
                               (*simple, Limit(0, 0, -2*H, 1, True))), 2*H), (simple,))

    def test_geometric_comparison_can_miss_just_one_point(self):
        square = tuple(Limit(i, 0, H if i > 0 else 0) for i in (-M, M, -PLUS, PLUS))
        split = tuple((*square, Limit(i, 0, A if i > 0 else -A, 0, True))
                      for i in (-M, M, -PLUS, PLUS))
        side = (*square, Limit(0, 0, -A, 1, True))
        # Only nonnegative rates occur in the archive. The complementary
        # half-space here exercises the independent vertex test.
        below = (*square, Limit(0, 0, A, -1, True))
        self.assertFalse(regions.equal((square,), (*split, side, below), B))
        point = (*square, Limit(M, 0, A), Limit(-M, 0, -A),
                 Limit(PLUS, 0, A), Limit(-PLUS, 0, -A),
                 Limit(0, 0, -A, 1), Limit(0, 0, A, -1))
        self.assertTrue(regions.equal((square,), (*split, side, below, point), B))
        self.assertFalse(regions.equal((point,), (), B))

    def test_segment_open_faces_and_zero_domain(self):
        row = (Limit(M, 0, B), Limit(-M, 0, 0), Limit(-PLUS, 0, 0), Limit(PLUS, 0, 0))
        open_left = (*row, Limit(M, 0, A, 0, True))
        open_right = (*row, Limit(-M, 0, -A, 0, True))
        self.assertFalse(regions.equal((row,), (open_left, open_right), 0))
        self.assertTrue(regions.equal((row,), (open_left, open_right, (*row, Limit(M, 0, A))), 0))
        self.assertTrue(regions.equal((), ((*open_left, *open_right),), H))


class History(unittest.TestCase):
    def test_empty(self):
        for k, r in product((0, H), (0, D, H)):
            model = calibrate((), k, r)
            self.assertEqual(model.realize(0, H, r), (0, H, None, ()))
            self.assertEqual(model.sections(2*r), ())
            self.assertEqual(analyze(model).at(0).state, 'possible history')
            self.assertEqual(analyze(model).support([1], 0), ())

    def test_radius_zero_has_one_point(self):
        a = run('pinned-zero')
        stage, = a.stages
        self.assertEqual(stage.span, (0, 0, True, True))
        self.assertEqual(a.model.sections(0), (singleton(0),)*2)
        self.assertEqual(cost('pinned-zero', 0), '1')

    def test_no_transition(self):
        for name, (h, k, r, t) in CASES.items():
            if len(h) <= 1:
                for a in compare(h, k, r, t).values():
                    self.assertEqual(len(a.stages), 1, name)
                    self.assertEqual(a.at(0), a.at(2*r))

    def test_lengths_must_be_exact(self):
        for bad in (0.0, None, False, '0', -TINY, H+TINY):
            with self.assertRaises(ValueError):
                calibrate((), bad, 0)
            with self.assertRaises(ValueError):
                calibrate((), 0, bad)
        h, k, r, _ = CASES['B-shared']
        with self.assertRaises(ValueError):
            calibrate((h[0].step,), k, r)
        for bad in (0.0, None, False, '0', -TINY, D+TINY):
            model = calibrate(h, k, r)
            for fn in (model.at, model.sections, analyze(model).at):
                with self.assertRaises(ValueError):
                    fn(bad)
            with self.assertRaises(ValueError):
                model.realize(X, X, bad)

    def test_known_edges_remain_constraints(self):
        self.assertEqual(cost('B-shared', 0, edges=(W, X)), 'impossible history')
        self.assertEqual(cost('B-shared', TINY, edges=(W, X)), '4')
        self.assertEqual(cost('B-shared', D, edges=(X, X-A)), 'impossible target')
        a = run('B-shared', edges=(W, X))
        with self.assertRaises(ValueError):
            a.model.realize(Y, X, D)
        for bad in ((-TINY, 0), (0, H+TINY), (0.0, 0), (0, False), (), (H,)):
            with self.assertRaises(ValueError):
                run('empty', edges=bad)

    def test_invalid_position_vectors(self):
        model = run('B-shared').model
        for bad in ((A, 0), (0,), (0, 0, 0), (0.0, A), (False, A), (0, B+TINY), ('0', 0)):
            with self.assertRaises(ValueError):
                model.realize(W, X, D, zeros=bad)
        with self.assertRaisesRegex(ValueError, 'too far apart'):
            model.realize(W, X, A, zeros=(0, B))
        with self.assertRaisesRegex(ValueError, 'infeasible'):
            model.realize(W, X, 0)

    def test_invalid_selection(self):
        a = run('B-shared')
        for i in (0, 100, -1, False, 1.0):
            with self.assertRaises(ValueError):
                a.support([i], 0)
        with self.assertRaises(ValueError):
            run('B-shared', 'tight').support([1], 0)
        self.assertIsNone(a.support([], 0))
        with self.assertRaises(ValueError):
            analyze(a.model, 'bad')
        with self.assertRaises(ValueError):
            analyze(a.model, control='separate')

    def test_two_pins_at_the_opposite_extremes(self):
        a = run('full-change')
        self.assertEqual(a.thresholds(())['history'], (2*H, True))
        self.assertIsNone(a.model.sections(2*H-TINY))
        self.assertEqual(a.model.sections(2*H), (singleton(-H), singleton(H)))
        self.assertEqual(a.stages[-1].span, (2*H, 2*H, True, True))

    def test_shared_boundary_and_exact_tiny_separation(self):
        self.assertEqual(run('touch').model.sections(0), (singleton(D),)*2)
        self.assertEqual(run('miss').thresholds(())['history'], (TINY, True))
        self.assertEqual(run('opposite').thresholds(())['history'], (B, True))

    def test_contradictions_survive_or_need_positive_motion(self):
        self.assertEqual(run('conflict').thresholds(())['history'], (0, False))
        self.assertEqual(at('conflict', TINY).state, 'possible')
        for name in ('conflict-equal', 'wrong-reading', 'outside-limit', 'half-impossible'):
            a = run(name)
            self.assertFalse(a.model.regions)
            self.assertIsNone(a.thresholds(())['history'])
            self.assertEqual(a.at(a.model.maximum).state, 'impossible history')

    def test_open_bound_after_a_pin(self):
        self.assertEqual(run('strict-from-zero').thresholds(())['history'], (A/2, False))
        self.assertEqual(at('strict-from-zero', A/2).state, 'impossible history')
        self.assertEqual(at('strict-from-zero', A/2+TINY).state, 'possible')

    def test_exact_zero_and_resolution(self):
        self.assertEqual(run('zero-from-zero').thresholds(())['history'], (C, True))
        self.assertEqual(cost('zero-from-zero', C), '0')
        self.assertEqual(cost('zero-resolved', 0), 'impossible history')
        self.assertEqual(cost('near-zero', 0), 'fail')

    def test_wrap_contacts(self):
        for key, cut in [('forward-half', (B, True)), ('backward-half', (A, True)),
                         ('half-open', (0, False))]:
            self.assertEqual(run(key+'-from-zero').thresholds(())['history'], cut)
        forward = at('forward-half-from-zero', B).pieces[0].witness.steps[-1]
        backward = at('backward-half-from-zero', A).pieces[0].witness.steps[-1]
        self.assertEqual((forward.x, backward.y), (H, H))
        self.assertEqual(cost('half-open-from-zero', 0), 'impossible history')
        self.assertEqual(cost('half-open-from-zero', TINY), '4')

    def test_raw_positions_do_not_wrap(self):
        for z in (-H, H):
            obs = observed(exact(H, N, N), z+H, z-H)
            self.assertEqual(calibrate((obs,), 0, H).sections(0), (singleton(z),))
        self.assertEqual(run('at-radius-limit').model.sections(0), (singleton(H),))

    def test_shortest_path_uses_one_middle_position(self):
        a = run('split-middle')
        self.assertEqual(a.thresholds(())['history'], (Y, True))
        for part in (a.model.pairs[:2], a.model.pairs[1:]):
            self.assertTrue(calibrate(part, H, X).at(X))
        self.assertIsNone(a.model.sections(Y-TINY))
        self.assertEqual(a.model.sections(Y), (singleton(-X), singleton(-X/2)+singleton(X/2), singleton(X)))
        with self.assertRaises(ValueError):
            a.model.realize(H, H, Y, zeros=(-X, 0, X))

    def test_a_repeat_can_cross_a_gap(self):
        model = run('split-repeat').model
        self.assertEqual(analyze(model).cuts, ((X, True),))
        self.assertEqual(model.sections(X), tuple(map(singleton, (-X, -X/2, X/2, X))))
        item = model.realize(H, H, X)
        self.assertEqual(tuple(q.z for q in item.steps), (-X, -X/2, X/2, X))

    def test_individual_coordinates_depend_on_the_same_path(self):
        a = run('B-middle')
        marginals = zeros('B-middle', C/2, 1425, 1)
        self.assertEqual(marginals[1], ((A/2, C/2, False, True),))
        self.assertEqual(marginals[2], ((B, C, False, True),))
        values = (0, A, C, C/2, 0)
        self.assertTrue(all(any(contains(t, v) for t in parts)
                            for parts, v in zip(marginals, values, strict=True)))
        with self.assertRaisesRegex(ValueError, 'too far apart'):
            a.model.realize(W, X, C/2, zeros=values)

    def test_linear_bridge_and_large_history(self):
        pin = exact(0, U, U)
        h = (anchor(pin, -H, -H), *(Pair(pin),)*79, anchor(pin, H, H))
        model = calibrate(h, 0, H)
        self.assertEqual(analyze(model).cuts, ((A, True),))
        self.assertEqual(tuple(q.z for q in model.realize(0, 0, A).steps),
                         tuple(-H+i*A for i in range(81)))


class Reports(unittest.TestCase):
    def test_one_to_four_as_soon_as_motion_is_allowed(self):
        for name in ('B-shared', 'B-relaxed', 'B-repeat', 'B-reversed'):
            self.assertEqual(cost(name, 0), '1')
            self.assertEqual(cost(name, TINY), '4')
            self.assertEqual(cost(name, D), '4')
            self.assertEqual(run(name).thresholds((1425,)),
                dict(history=(0, True), target=(0, True), none=(0, True),
                     lower=(0, False), two=(0, False), all=None))

    def test_sharp_construction_for_each_cap(self):
        h, _, _, t = CASES['B-shared']
        for k, r in product((0, A, H), (A+TINY, B, H)):
            a = analyze(calibrate(h, k, r), t)
            self.assertEqual(a.thresholds((1425,))['lower'], (0, False))
            for d in (TINY, A, 2*r):
                e = min(d/2, r-A, A)
                path = (A-e, A+e)
                # Equal steps give an explicit proof for *every* cap.
                # A positive cap also permits other valid assignments.
                equal = tuple((z, x, x, z+x, z-x)
                              for z, x in zip(path, (X+e, W+e), strict=True))
                proof.validate(h, k, r, d, W, X, equal)
                item = a.model.realize(W, X, d, zeros=path)
                proof.validate(h, k, r, d, W, X, item.steps)
                if not k:
                    self.assertEqual(item.steps, equal)

    def test_radius_can_already_exclude_the_match(self):
        a = run('B-shared-limit')
        self.assertIsNone(a.thresholds((1425,))['lower'])
        self.assertEqual(cost('B-shared-limit', B), '1')
        self.assertEqual(stats('four-counts-limit', B).maximum[-1], 16)

    def test_strict_positive_margin(self):
        self.assertEqual(run('B-margin').thresholds((1425,))['two'], (A, False))
        self.assertEqual(cost('B-margin', A), '1')
        self.assertEqual(cost('B-margin', A+TINY), '4')
        for d in (A+TINY, C, D):
            e = min((d-A)/2, A)
            item = run('B-margin').model.realize(W, X, d, zeros=(-e, A+e))
            self.assertEqual([q.x for q in item.steps], [X+e, W+e])

    def test_edge_intervals_can_add_an_opposite_match(self):
        for name in ('B-shared', 'B-margin', 'B-sum'):
            self.assertEqual(cost(name, 0), '1')
            self.assertEqual(cost(name, 0, 'tight'), '4')
            self.assertEqual(cost(name, 0, 'closed'), '4')
            self.assertTrue(all(p.witness is None for p in at(name, 0, 'tight').pieces))

    def test_closing_can_even_create_the_target(self):
        self.assertEqual(cost('missing-edge', 0), 'impossible target')
        self.assertEqual(cost('missing-edge', 0, 'tight'), 'impossible target')
        self.assertEqual(cost('missing-edge', 0, 'closed'), '1')
        self.assertEqual(cost('B-pin', 0, 'tight'), '1')
        self.assertEqual(cost('B-pin', 0, 'closed'), '4')

    def test_closing_does_not_rescue_an_absent_branch(self):
        for name in ('conflict', 'strict-from-zero', 'half-open-from-zero'):
            self.assertEqual(run(name, 'closed').thresholds(())['history'],
                             run(name).thresholds(())['history'])
            self.assertFalse(at(name, 0, 'closed').pieces)

    def test_original_two_pins(self):
        for case, start, end in (('A', '2', 'fail'), ('B', '1', '4')):
            self.assertEqual(cost(case+'-pin', 0), start)
            self.assertEqual(cost(case+'-pin', TINY), end)
            self.assertEqual(cost(case+'-open', 0), end)

    def test_isolated_contacts_are_included(self):
        for name, start, end, j, order in (('A-isolated', '2', 'fail', 3, (-D, 0)),
                                          ('B-isolated', '1', '4', 1, (0, D))):
            self.assertEqual(cost(name, D-TINY), start)
            self.assertEqual(cost(name, D), end)
            self.assertEqual(zeros(name, D, 1425, j), tuple(map(singleton, order)))

    def test_only_one_change_value_with_one_count(self):
        self.assertEqual(cost('B-singleton', B-TINY), 'impossible history')
        self.assertEqual(cost('B-singleton', B), '1')
        self.assertEqual(cost('B-singleton', B+TINY), '4')
        self.assertEqual(run('B-singleton').stages[1].span, (B, B, True, True))

    def test_positions_alone_can_change_before_combined(self):
        name = 'A-stages-from-zero'
        self.assertEqual(cost(name, A-TINY), 'impossible history')
        self.assertEqual(cost(name, A), 'impossible target')
        self.assertEqual(cost(name, F('.0295')), 'impossible target')
        self.assertEqual(cost(name, F('.0295')+TINY), '2')
        self.assertEqual(run(name).thresholds((177,))['lower'], (C, False))
        self.assertEqual(cost(name, 2*D), '2')
        self.assertEqual(cost(name, 2*D+TINY), 'fail')

    def test_five_checks_same_multiset_same_ends(self):
        for name, before, after in (('A', '2', 'fail'), ('B', '1', '4')):
            near, mid, far = (name+'-'+tag for tag in ('near', 'middle', 'far'))
            a, b, c = (CASES[tag][0] for tag in (near, mid, far))
            self.assertEqual(Counter(a), Counter(b))
            self.assertEqual((a[0], a[-1]), (b[0], b[-1]))
            self.assertEqual(a, c[::-1])
            self.assertEqual(cost(near, C/2), before)
            self.assertEqual(cost(mid, C/2), after)
            self.assertEqual(cost(far, C/2), before)

    def test_distance_to_the_nearest_reference(self):
        for name, key in (('A', 'all'), ('B', 'lower')):
            for where, d in (('near', B), ('middle', A), ('far', B), ('interval-ends', A/2)):
                a = run(name+'-'+where)
                self.assertEqual(a.thresholds((1425,))[key], (d, False))

    def test_repeating_a_loose_observation_adds_one_transition(self):
        first = run('B-once')
        second = run('B-twice')
        self.assertEqual(first.model.pairs[1], second.model.pairs[2])
        self.assertEqual(first.thresholds((1425,))['lower'], (B/2, False))
        self.assertEqual(second.thresholds((1425,))['lower'], (B/3, False))
        self.assertEqual(cost('B-once', A), '1')
        self.assertEqual(cost('B-twice', A), '4')

    def test_one_band_and_one_zero_sequence_witness(self):
        a = run('B-middle')
        values = tuple(map(F, ('0', '.0125', '.025', '.0125', '0')))
        w = a.model.realize(W, X, C/2, zeros=values)
        x = w.steps[2]
        self.assertEqual((x.x, x.y), (F('.155'), F('.205')))
        self.assertEqual(cost('B-middle', C/2, edges=(W, X)), '4')
        proof.validate(a.model.pairs, a.model.kappa, C, C/2, W, X, w.steps)
        with self.assertRaisesRegex(ValueError, 'disconnected'):
            proof.validate(a.model.pairs, a.model.kappa, C, A, W, X, w.steps)


class Attainment(unittest.TestCase):
    def test_twenty_out_of_twenty_six(self):
        result = stats('four-counts', 0)
        self.assertEqual((len(result.lists[-1]), result.disjoint[-1], result.maximum[-1]), (26, 26, 20))
        self.assertIsNone(result.full[-1])
        self.assertEqual(stats('four-counts', 0, 'tight').maximum[-1], 26)
        self.assertEqual(stats('four-counts', 0, horizontal='known').maximum[-1], 6)

    def test_same_union_different_maximum(self):
        for name, cut in (('four-counts', F(0)), ('four-margin', A)):
            a = stats(name, cut)
            b = stats(name, cut+TINY)
            self.assertEqual(a.lists, b.lists)
            self.assertEqual(a.disjoint, b.disjoint)
            self.assertEqual((a.maximum[-1], b.maximum[-1]), (20, 26))
            self.assertIsNone(a.joint)
            self.assertEqual(b.joint, 6)
            self.assertEqual(b.together, 6)

    def test_matching_all_twenty_six_with_arbitrarily_small_motion(self):
        model = run('four-counts').model
        for d in (TINY, A, D):
            e = min(d/2, A)
            w = model.realize(X/2+e/2, W, d, zeros=(A+e, A-e))
            self.assertEqual([q.x for q in w.steps], [X/2+e, W+e])
            self.assertEqual(at('four-counts', d, edges=(w.m, w.p)).union[-1], (177, 481, 1577))

    def test_one_observation_can_keep_the_gap(self):
        result = stats('four-sum', 2*H)
        self.assertEqual((result.disjoint[-1], result.maximum[-1]), (26, 20))
        self.assertIsNone(result.full[-1])

    def test_disjoint_common_zero_support(self):
        for n, wanted in ((177, (-C/2, A, False, False)), (481, (-C/2, B, False, True)),
                          (1577, (A, B, False, True))):
            self.assertEqual(zeros('four-counts', 0, n, 3), ((wanted,),)*2)

    def test_full_lists_and_maxima_are_different_questions(self):
        result = stats('same-maxima', 0)
        self.assertFalse(result.full[1])
        self.assertEqual(result.disjoint[1], result.maximum[1])
        self.assertTrue(result.together)
        self.assertFalse(result.joint)
        for name, jointly in (('different-maxima', False), ('different-lists', True)):
            item = stats(name, 0)
            self.assertTrue(all(item.full))
            self.assertFalse(item.joint)
            self.assertEqual(bool(item.together), jointly)

    def test_all_four_lists_need_not_be_joint(self):
        item = stats('B-shared', 0)
        self.assertFalse(item.joint)
        self.assertFalse(item.together)
        self.assertTrue(all(item.full))
        self.assertEqual(item.disjoint, item.maximum)
        self.assertEqual(item.costs, ('2', 'fail'))
        self.assertTrue(stats('B-shared', TINY).joint)

    def test_signed_lists_are_always_joint(self):
        group = selection('pairs', 'combined', 'hidden', None, None)
        for name in CASES:
            analysis = run(name)
            for stage in analysis.stages:
                if stage.union is not None:
                    result = outcome(group, analysis.tiles, stage)
                    self.assertTrue(result.joint)
                    self.assertTrue(result.together)
                    self.assertEqual(result.disjoint, result.maximum)

    def test_resolved_reports_and_tight_intervals(self):
        for name, (_, _, r, t) in CASES.items():
            checks = compare(*CASES[name])
            cuts = (s.span.lo for a in checks.values() for s in a.stages)
            for d in proof.probes(2*r, cuts):
                actual, tight, closed = (q.at(d) for q in checks.values())
                self.assertEqual(actual.state, tight.state)
                if t.direction != U:
                    self.assertEqual(actual.union, tight.union)
                    self.assertEqual(actual.union, closed.union)
                    self.assertEqual(actual.joint is None, actual.union is None)

    def test_all_three_dimensional_sets_and_fixed_edges(self):
        for h, k, r, _ in CASES.values():
            for pin in (None, (W, X)):
                model = calibrate(h, k, r, edges=pin)
                box = proof.paths.pin(*pin) if pin else proof.SQUARE
                raw = proof.prepare(h, k, r, box)
                self.assertTrue(regions.equal(model.regions, [tuple(p.project()) for p in raw], 2*r))

    def test_both_previous_models_at_endpoints(self):
        for h, k, r, t in CASES.values():
            old = endpoints(h, k, t)
            a = analyze(calibrate(h, k, r), t)
            for mode, d in (('shared', 0), ('separate', 2*r)):
                before, now = old[mode].at(r), a.at(d)
                self.assertEqual(before.union, now.union)
                self.assertTrue(proof.graph.equal(before.bands, now.bands))

    def test_whole_history_reversal(self):
        for h, k, r, t in CASES.values():
            a, b = compare(h, k, r, t), compare(h[::-1], k, r, t)
            for mode, check in a.items():
                self.assertEqual(check.stages, b[mode].stages)
            model, back = a['ordered'].model, b['ordered'].model
            for d in proof.probes(2*r, (q.span.lo for q in a['ordered'].stages)):
                spans = model.sections(d)
                self.assertEqual(spans, back.sections(d)[::-1] if spans is not None else None)
                for p in a['ordered'].at(d).pieces:
                    values = [q.z for q in p.witness.steps]
                    w = back.realize(p.m, p.p, d, zeros=reversed(values))
                    self.assertEqual(p.witness.steps, w.steps[::-1])

    def test_every_entry_and_assignment(self):
        for h, k, r, t in CASES.values():
            parts = proof.prepare(h, k, r)
            for mode, a in compare(h, k, r, t).items():
                for tile, cut in zip(a.tiles, a.cuts, strict=True):
                    self.assertEqual(proof.onset(parts, tile.box, mode), proof.events(cut))
                for d in proof.probes(2*r, (s.span.lo for s in a.stages)):
                    here = a.at(d)
                    self.assertTrue(proof.graph.equal(here.bands, proof.edge_sets(parts, mode, d)))
                    for p in here.pieces:
                        if p.witness:
                            proof.validate(h, k, r, d, p.m, p.p, p.witness.steps)
                            self.assertEqual(a.support([p.tile], d),
                                             proof.sections(parts, len(h), d, a.tiles[p.tile-1].box))
                        else:
                            self.assertIn(mode, ('tight', 'closed'))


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
                     '--direction', U, '--reading', '0', '--radius', '0', '--rho', '0', '--delta', '0')
        self.assertIn('s in [0, 0]', result)
        self.assertIn('At Δ = 0 · possible', result)
        self.assertIn('Signed changes · none', result)

    def test_raw_pair_command(self):
        self.assertEqual(cli('--pair', '0 .4 P 0 .4 U 0 .4 .11 .11 -.15 -.07',
            '--pair', '0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19',
            '--mismatch', '0', '--a', '-.001', '--b', '.001', '--bound', '.2',
            '--direction', U, '--reading', '.35', '--radius', '.25',
            '--rho', '.02', '--compare', '--measurement', 'combined', '--counts', 'lower'),
            lines('B-shared', controls=True, measurement='combined', choice='lower'))

    def test_new_cap_is_explicit(self):
        self.assertEqual(cli('--scenario', 'B-shared', '--mismatch', '2/5'), lines('B-relaxed'))
        self.assertEqual(cli('--scenario', 'B-shared', '--rho', '1/100'), lines('B-shared-limit'))

    def test_calibration_only(self):
        h, k, r, _ = CASES['opposite']
        text = cli('--scenario', 'opposite', '--calibration', '--delta', '.02', '--compare', '--support')
        self.assertEqual(text, '\n'.join(calibration(h, k, r, B, controls=True, support=True)))
        self.assertIn('History Δ ≥0.02', text)
        self.assertIn('At Δ = 0.02 · possible history', text)
        self.assertNotIn('target', text)

    def test_printed_regions_and_raw_endpoints(self):
        text = lines('B-shared', delta=0, choice='all', limit=0)
        self.assertIn('m+p < 0.3', text)
        self.assertIn('r+ [0.11, 0.11], r− [-0.15, -0.07]', text)
        self.assertNotIn('True offsets ', text)
        self.assertIn('Possible true offsets', text)

    def test_order_selection_and_signed_products(self):
        result = lines('B-pin', order=13285, measurement='combined', choice='none', ids=True, delta=0)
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
        a = lines('four-counts', choice='all', delta=0, support=True)
        self.assertIn('26/26/20 | fail | match at some settings', a)
        self.assertIn('All lists together · tile none · all maxima together · tile 5', a)
        self.assertIn('z1 (-0.015, 0.01) · z2 (-0.015, 0.01)', a)
        self.assertIn('z1 (0.01, 0.02] · z2 (0.01, 0.02]', a)
        self.assertNotIn('Geometry 1577', lines('four-counts', horizontal='known', delta=0, support=True))

    def test_known_edges_and_unattained_origin(self):
        text = cli('--scenario', 'half-open-from-zero', '--delta', '0', '--edges', '0', '0')
        self.assertIn('Known distances m 0, p 0', text)
        self.assertIn('History Δ >0', text)
        self.assertIn('At Δ = 0 · impossible history', text)

    def test_programmatic_validation_before_cache(self):
        lines('empty', delta=0, edges=(0, 0))
        for args in (dict(delta=False), dict(edges=(0, .0)), dict(limit=True), dict(limit=-1),
                     dict(order=1.0), dict(problem='wrong'), dict(horizontal='wrong'),
                     dict(choice='wrong'), dict(measurement='wrong'), dict(site=('lower', .0))):
            with self.assertRaises(ValueError):
                lines('empty', **args)
        with self.assertRaises(ValueError):
            query([], False, H, CASES['empty'][3])
        with self.assertRaises(ValueError):
            calibration(['bad'], H, H)
        with self.assertRaises(ValueError):
            calibration([], 0, 0, controls=0)

    def test_disconnected_marginals(self):
        text = cli('--scenario', 'split-middle', '--calibration', '--delta', '.15', '--support')
        self.assertIn('z1 {-0.1} · z2 {-0.05} ∪ {0.05} · z3 {0.1}', text)
        self.assertIn('Signed changes · 0.05 0.15', text)

    def test_open_threshold_and_exact_fraction(self):
        text = cli('--scenario', 'B-twice', '--delta', '1/150', '--measurement', 'combined')
        self.assertIn('lower >1/150 · two >1/150 · all never', text)
        self.assertIn('[0, 1/150] | 3/3/3 | 0/0/0', text)
        self.assertIn('At Δ = 1/150 · possible', text)

    def test_malformed_commands(self):
        for args in ((), ('--mismatch', '0'), ('--scenario', 'bad'), ('--calibration',),
                     ('--scenario', 'touch', '--pair', '0 .4 U 0 .4 N 0 .4'),
                     ('--scenario', 'empty', '--exact', '0'), ('--a', '0', '--exact', '0'),
                     ('--scenario', 'empty', '--rho', '-.1'), ('--scenario', 'empty', '--limit', '-1'),
                     ('--scenario', 'empty', '--mismatch', '.41'), ('--pair', '0 .4 U 0 .4 N 0 .4 0 0'),
                     ('--scenario', 'touch', '--order', '0'), ('--scenario', 'touch', '--map', 'bad', '0'),
                     ('--scenario', 'empty', '--calibration', '--ids'),
                     ('--scenario', 'empty', '--calibration', '--support'),
                     ('--scenario', 'empty', '--support'), ('--scenario', 'empty', '--delta', '.81'),
                     ('--scenario', 'B-shared', '--delta', '.041'), ('--mismatch', '0', '--calibration'),
                     ('--rho', '0', '--calibration'), ('--rho', '0', '--mismatch', '0')):
            self.assertIn('error:', cli(*args, invalid=True))


if __name__ == '__main__':
    unittest.main()
