"""R434. Sharp contacts, physical reconstruction and limits of edge summaries."""
import argparse
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
import unittest
from unittest.mock import patch

from physics_first.ring_lag_mismatch_audit import compare as earlier
from physics_first.ring_lag_report import Interval, contains
from physics_first.ring_lag_report_query import selection
from physics_first.ring_lag_report_regions import minimum
from physics_first.ring_lag_steps_cases import N, P, U, TINY, exact
from physics_first.ring_lag_zero import FULL, H, ZERO_RANGE, Pair, calibrate
from physics_first.ring_lag_zero_audit import analyze, compare, earliest, outcome
from physics_first.ring_lag_zero_cases import directions, observed, scenarios
from physics_first.ring_lag_zero_constraints import M, X, Y, Row, collect, drop
from physics_first.ring_lag_zero_query import calibration, main, pair, query
from tests import ring_lag_zero_oracle as proof

CASES = {name: (h, k, t) for name, h, k, t in scenarios()}
A, B, C, D, X0, Y0, Z0 = map(F, ('.01', '.02', '.03', '.04', '.1', '.15', '.2'))


def run(name, mode='shared', **kw):
    return compare(*CASES[name], **kw)[mode]


def at(name, rho, mode='shared', **kw):
    return run(name, mode, **kw).at(rho)


def cost(name, rho, mode='shared', **kw):
    result = at(name, rho, mode, **kw)
    return result.state if result.union is None else minimum(result.union, {1425})


def stats(name, rho=H, mode='shared', measurement='position', horizontal='hidden'):
    a = run(name, mode)
    s, = (s for s in a.stages if contains(s.span, rho))
    return outcome(selection('pairs', measurement, horizontal, None, None), a.tiles, s)


def check_regions(history, k, edges=None):
    base = proof.SQUARE if edges is None else proof.old.pin(*edges)
    for separate in (False, True):
        model = calibrate(history, k, edges=edges, separate=separate)
        raw = proof.prepare(history, k, separate, base)

        def index(i):
            # The independent graph uses ±3 for either the zero or the radius.
            return i//2 if abs(i) == 6 else i

        written = [tuple((index(i), index(j), c, s) for i, j, c, s in rows) for rows in model.regions]
        if not proof.equal(written, proof.projected(raw, separate)):
            raise ValueError('wrong full region', history, k, edges, separate)
        if not separate and model.ranges() != proof.ranges(raw):
            raise ValueError('wrong zero set', history, k, edges)


class Regions(unittest.TestCase):
    def test_signed_rows_reduce_to_two_terms(self):
        self.assertEqual(collect((Row(X, X, A), Row(-X, X, 0), Row(0, X, A))),
                         (Row(X, 0, A/2),))
        self.assertIsNone(collect((Row(X, -X, 0, True),)))
        self.assertIsNone(collect((Row(X, -X, -TINY),)))
        self.assertEqual(drop(collect((Row(Y, M, B), Row(-Y, M, C, True))), Y),
                         (Row(M, 0, (B+C)/2, True),))

    def test_independent_inclusion_tests_open_faces(self):
        left = ((1, 0, A, True),)
        face = ((1, 0, A, False), (-1, 0, -A, False))
        right = ((-1, 0, -A, True),)
        self.assertTrue(proof.equal(((),), (left, face, right)))
        self.assertFalse(proof.equal(((),), (left, right)))
        self.assertTrue(proof.equal((), (left+face, right+face)))
        self.assertTrue(proof.equal((((1, 1, B, False),),), (((1, 0, A, False),),)))
        self.assertFalse(proof.equal((((1, 1, B, False),),), (left,)))

    def test_overlapping_regions_missing_exactly_one_point(self):
        # All three sums vanish only at the origin. Every other point
        # belongs to one or more of the six strict half spaces.
        cube = tuple((i, 0, H, False) for i in (-3, -2, -1, 1, 2, 3))
        origin = tuple((i, j, F(0), False) for i, j, _, _ in cube)
        pieces = tuple(cube+((s*i, s*j, F(0), True),)
                       for i, j in ((1, 2), (2, 3), (1, 3)) for s in (1, -1))
        self.assertFalse(proof.equal((cube,), pieces))
        self.assertTrue(proof.equal((cube,), pieces+(origin,)))
        self.assertTrue(proof.equal((origin, *reversed(pieces), *pieces), (cube,)))
        self.assertFalse(proof.equal((cube,), pieces[1:]+(origin,)))

    def test_earliest_nearest_limit(self):
        self.assertIsNone(earliest(()))
        self.assertEqual(earliest((Interval(-B, 0, True, False),)), (0, False))
        self.assertEqual(earliest((Interval(-C, -A, True, True),
                                   Interval(A, B, False, True))), (A, True))
        self.assertEqual(earliest((ZERO_RANGE,)), (0, True))

    def test_empty_calibration(self):
        for k in (0, A, H):
            model = calibrate([], k)
            self.assertEqual(model.ranges(), (ZERO_RANGE,))
            self.assertEqual(model.realize(H, 0, H), (H, 0, 0, ()))
            self.assertEqual(model.realize(H, 0, H, zero=-H), (H, 0, -H, ()))
            self.assertEqual(analyze(model).at(H).state, 'possible history')
            other = calibrate([], k, separate=True)
            self.assertEqual(other.ranges(), (FULL,))
            self.assertEqual(other.realize(0, 0, 0), (0, 0, None, ()))

    def test_raw_intervals_are_linear(self):
        step = exact(H, N, N)
        self.assertEqual(calibrate([observed(step, 2*H, 0)], 0).ranges(),
                         ((H, H, True, True),))
        self.assertEqual(calibrate([observed(step, 0, -2*H)], 0).ranges(),
                         ((-H, -H, True, True),))
        self.assertFalse(calibrate([observed(step, 3*H, H)], 0).regions)

    def test_invalid_input(self):
        for bad in ('0', 0.0, True, None, H+TINY, -TINY):
            with self.assertRaises(ValueError):
                calibrate([], bad)
            with self.assertRaises(ValueError):
                run('empty').at(bad)
            with self.assertRaises(ValueError):
                run('empty').model.zeros(bad, 0)
        for bad in (1, 0, 'shared'):
            with self.assertRaises(ValueError):
                calibrate([], H, separate=bad)
        with self.assertRaises(ValueError):
            calibrate((Pair(exact(0, N, N)), 'bad'), H)
        with self.assertRaises(ValueError):
            analyze(calibrate((), H), 'bad')
        with self.assertRaises(ValueError):
            analyze(calibrate((), H, separate=True), control='tight')

    def test_raw_endpoint_validation(self):
        s = directions(P, N)
        for bad in (0, (0,), (A, 0), (A, B, C), (0, False), (0, .1), ('1', '2')):
            with self.assertRaises(ValueError):
                Pair(s, plus=bad)
            with self.assertRaises(ValueError):
                Pair(s, minus=bad)
        self.assertEqual(Pair(s, [0, 2*H]), Pair(s, (F(0), 2*H)))
        with self.assertRaises(ValueError):
            Pair('wrong')

    def test_bad_positions_or_edges(self):
        for edges in ((), (H,), (True, 0), (0.0, H), (0, H+TINY), (-TINY, H)):
            with self.assertRaises(ValueError):
                run('empty', edges=edges)
        model = run('empty').model
        for z in (True, 0.0, '0', A+TINY, -A-TINY):
            with self.assertRaises(ValueError):
                model.realize(0, 0, A, zero=z)
        separate = run('empty', 'separate')
        with self.assertRaises(ValueError):
            separate.model.realize(0, 0, H, zero=0)
        with self.assertRaises(ValueError):
            separate.model.zeros(0, 0)
        with self.assertRaises(ValueError):
            separate.support([1])
        for i in (True, 0, 100, -1):
            with self.assertRaises(ValueError):
                run('empty').support([i])

    def test_known_band_is_additional(self):
        self.assertEqual(cost('B-shared', A, edges=(X0, X0-A)), 'impossible target')
        self.assertEqual(cost('B-shared', A-TINY, edges=(X0, X0-A)), 'impossible history')
        self.assertEqual(cost('B-shared', B, edges=(Z0, X0)), 'impossible history')
        self.assertEqual(cost('B-shared', B, 'separate', edges=(Z0, X0)), '4')
        for mode in ('shared', 'separate'):
            with self.assertRaises(ValueError):
                run('B-shared', mode).model.realize(0, H, H)

    def test_exact_endpoints_fix_midpoint_for_equal_steps(self):
        obs = observed(directions(P, N), '.24', '-.16')
        model = calibrate([obs], 0)
        self.assertEqual(model.ranges(), ((D, D, True, True),))
        self.assertEqual(model.realize(0, 0, D).steps, ((D, Z0, Z0, Z0+D, D-Z0),))

    def test_both_magnitudes_change_with_the_zero(self):
        obs = observed(directions(P, N), '.24', '-.16')
        self.assertEqual(calibrate([obs], D).ranges(), ((B, D+B, True, True),))
        for z in (B, D, D+B):
            q = calibrate([obs], D).realize(0, 0, H, zero=z).steps[0]
            self.assertEqual(q.x-q.y, 2*(D-z))

    def test_shared_interval_endpoint(self):
        self.assertEqual(run('touch').model.ranges(), ((D, D, True, True),))
        self.assertEqual(cost('touch', D-TINY), 'impossible history')
        self.assertEqual(cost('touch', D), '4')
        self.assertEqual(cost('miss', H), 'impossible history')
        self.assertEqual(cost('miss', D, 'separate'), 'impossible history')
        self.assertEqual(cost('miss', D+TINY, 'separate'), '4')

    def test_two_anchors_with_opposite_signs(self):
        self.assertFalse(run('opposite').model.regions)
        r = run('opposite', 'separate')
        self.assertEqual(r.thresholds(())['history'], (A, True))
        self.assertEqual([u.z for u in r.model.realize(X0, X0, A).steps], [A, -A])

    def test_open_distance(self):
        self.assertEqual(run('strict').model.ranges(), ((A, D, False, True),))
        self.assertEqual(cost('strict', A), 'impossible history')
        self.assertEqual(cost('strict', A+TINY), '1')

    def test_two_disjoint_zero_intervals(self):
        q = X0/2
        self.assertEqual(run('gap').model.ranges(), ((-Z0, -q, True, True), (q, Z0, True, True)))
        self.assertEqual(run('gap').thresholds(())['history'], (q, True))
        self.assertFalse(at('gap', q-TINY).bands)

    def test_contradictory_mixed_repeats(self):
        self.assertFalse(run('conflict').model.ranges())
        self.assertEqual(cost('conflict', 0, 'separate'), 'impossible history')
        self.assertEqual(cost('conflict', TINY, 'separate'), '1')
        self.assertFalse(run('conflict-equal', 'separate').model.ranges())

    def test_wrong_reading(self):
        for mode in ('shared', 'separate', 'tight', 'closed'):
            self.assertFalse(at('wrong-reading', H, mode).bands)

    def test_zero_is_unresolved(self):
        for u, v in product((N, U, P), repeat=2):
            item = observed(directions(u, v), C, C)
            self.assertEqual(bool(calibrate([item], H).regions), (u, v) == (U, U))
        self.assertEqual(cost('zero', C), '0')
        self.assertEqual(cost('near-zero', C), 'fail')
        self.assertFalse(run('zero-resolved').model.regions)

    def test_both_half_steps_use_m(self):
        for u, v in product((N, U, P), repeat=2):
            item = observed(exact(H, u, v), H, -H)
            for m in (0, H-TINY, H):
                for p in (0, H):
                    d = U if m == H else N
                    self.assertEqual(bool(calibrate([item], 0, edges=(m, p)).regions), (u, v) == (d, d))

    def test_radius_limit(self):
        self.assertEqual(cost('at-radius-limit', H-TINY), 'impossible history')
        self.assertEqual(cost('at-radius-limit', H), 'fail')
        self.assertEqual(cost('outside-limit', H), 'impossible history')

    def test_forward_half_alone(self):
        w = run('forward-half').model.realize(Z0+X0, 0, B)
        self.assertEqual(w.steps[0][:3], (B, H, H-Y0))
        self.assertFalse(run('forward-half', edges=(H, H)).model.ranges())

    def test_backward_half_alone(self):
        w = run('backward-half').model.realize(0, 0, A)
        self.assertEqual(w.steps[0][:3], (-A, H-Y0, H))
        self.assertEqual(run('backward-half').thresholds(())['history'], (A, True))

    def test_forward_wrap_is_isolated_from_positive(self):
        self.assertEqual(run('half-open').thresholds(())['history'], (0, False))
        self.assertEqual(run('half-unresolved').thresholds(())['history'], (0, True))
        self.assertEqual(run('half-unresolved').model.zeros(H, 0), ((0, 0, True, True),))
        self.assertFalse(run('half-impossible').model.ranges())

    def test_half_and_ordinary_solutions(self):
        model = run('half-or-ordinary').model
        self.assertEqual(model.realize(H, 0, B, zero=-B).steps[0].x, H)
        self.assertEqual(model.realize(Z0, H, 0).steps[0].x, H-B)
        self.assertEqual(model.ranges(), ((-B, C, True, True),))


class Records(unittest.TestCase):
    def test_two_narrow_pins(self):
        for n, small, large in (('A', '2', 'fail'), ('B', '1', '4')):
            self.assertEqual(cost(n+'-pin', H), small)
            self.assertEqual(cost(n+'-pin', B, 'separate'), small)
            self.assertEqual(cost(n+'-pin', B+TINY, 'separate'), large)
            self.assertEqual(cost(n+'-open', B), small)
            self.assertEqual(cost(n+'-open', B+TINY), large)

    def test_isolated_contact_changes_each_decision(self):
        for n, z, small, large in (('A-contact', -D, '2', 'fail'), ('B-contact', D, '1', '4')):
            self.assertIn((z, z, True, True), run(n).model.ranges())
            self.assertEqual(cost(n, D-TINY), small)
            self.assertEqual(cost(n, D), large)

    def test_history_then_target_then_matching(self):
        starts = run('A-stages').thresholds((1425,))
        self.assertEqual(starts, dict(history=(A, True), target=(F('.0295'), False),
            none=(F('.0295'), False), lower=(F('.0295'), False),
            two=(2*D, False), all=(2*D, False)))
        self.assertEqual(cost('A-stages', A-TINY), 'impossible history')
        self.assertEqual(cost('A-stages', F('.0295')), 'impossible target')
        self.assertEqual(cost('A-stages', F('.0295')+TINY), '2')
        self.assertEqual(cost('A-stages', 2*D), '2')
        self.assertEqual(cost('A-stages', 2*D+TINY), 'fail')

    def test_shared_zero_excludes_crossing_a_sum(self):
        model = run('B-shared').model
        self.assertEqual(model.ranges(), ((-B, B, True, True),))
        self.assertEqual(model.realize(X0+A, X0, 0).zero, 0)
        self.assertEqual(model.realize(Z0, X0-B, B, zero=B).zero, B)
        self.assertFalse(model.zeros(Z0, X0))
        for z in (-B, -A, 0, A, B):
            good = model.realize(X0+A-z, X0+A-z-TINY, B, zero=z)
            self.assertEqual([w.x for w in good.steps], [X0+A-z, Z0-A+z])
            with self.assertRaises(ValueError):
                model.realize(Z0-A+z, 0, B, zero=z)

    def test_tight_intervals_can_change_minimum_even_at_equal_steps(self):
        self.assertEqual(cost('B-shared', H), '1')
        for mode in ('tight', 'separate'):
            self.assertEqual(cost('B-shared', A, mode), '1')
            self.assertEqual(cost('B-shared', A+TINY, mode), '4')
        self.assertEqual(cost('B-shared', A-TINY, 'closed'), '1')
        self.assertEqual(cost('B-shared', A, 'closed'), '4')

    def test_sum_survives_relaxing_the_mismatch(self):
        for k in (0, A, X0, H):
            h, _, t = CASES['B-shared']
            a = compare(h, k, t)
            self.assertIsNone(a['shared'].thresholds({1425})['lower'])
            self.assertEqual(a['separate'].thresholds({1425})['lower'], (A, False))
            self.assertEqual(a['tight'].thresholds({1425})['lower'], (A, False))

    def test_one_pair_still_can_exclude_the_corner(self):
        self.assertEqual(cost('B-sum', H, 'separate'), '1')
        self.assertEqual(cost('B-sum', X0/2, 'tight'), '1')
        self.assertEqual(cost('B-sum', X0/2+TINY, 'tight'), '4')

    def test_repeats_and_reordering(self):
        base = compare(*CASES['B-shared'])
        for n in ('B-reversed', 'B-repeat'):
            for mode, check in compare(*CASES[n]).items():
                self.assertEqual(check.stages, base[mode].stages)
                self.assertEqual(len(check.model.realize(Y0, 0, B).steps), len(CASES[n][0]))

    def test_single_geometry_still_attained(self):
        for name in CASES:
            a = run(name)
            if a.at(H).union is not None:
                q = stats(name, measurement='combined')
                self.assertTrue(q.joint)
                self.assertTrue(q.together)

    def test_resolved_targets(self):
        for name in ('B-positive', 'B-negative', 'A-open', 'A-interval', 'A-stages'):
            for r in (0, B, H):
                actual = at(name, r)
                self.assertEqual(actual.union, at(name, r, 'tight').union)
                self.assertEqual(actual.union, at(name, r, 'closed').union)
                self.assertEqual(actual.joint is None, actual.union is None)

    def test_all_four_lists_need_not_be_joint(self):
        self.assertTrue(stats('B-shared', A).joint)
        result = stats('B-shared', A+TINY)
        self.assertFalse(result.joint)
        self.assertFalse(result.together)
        self.assertTrue(all(result.full))
        self.assertEqual(result.disjoint, result.maximum)
        self.assertEqual(result.costs, ('2', 'fail'))

    def test_four_count_gap(self):
        self.assertEqual(stats('four-counts', A).maximum[-1], 16)
        result = stats('four-counts', A+TINY)
        self.assertEqual((len(result.lists[-1]), result.disjoint[-1], result.maximum[-1]), (26, 26, 20))
        self.assertIsNone(result.full[-1])
        self.assertTrue(result.together)
        self.assertEqual(stats('four-counts', H, 'separate').maximum[-1], 26)
        self.assertEqual(stats('four-counts', H, 'tight').maximum[-1], 26)
        self.assertEqual(stats('four-counts', horizontal='known').maximum[-1], 6)

    def test_four_count_zero_sets(self):
        a = run('four-counts')
        for n, wanted in ((177, (-C/2, A, False, False)), (481, (-C/2, B, False, True)),
                          (1577, (A, B, False, True))):
            which = [j for j, t in enumerate(a.tiles, 1) if t.masks and n in t.masks[-1]]
            self.assertEqual(a.support(which), (wanted,))
            if n == 1577:
                self.assertFalse(a.support(which, A))

    def test_full_list_vs_maximum(self):
        item = stats('same-maxima')
        self.assertFalse(item.full[1])
        self.assertEqual(item.disjoint[1], item.maximum[1])
        self.assertTrue(item.together)
        self.assertFalse(item.joint)

    def test_may_attain_every_list_separately(self):
        for name, jointly in (('different-maxima', False), ('different-lists', True)):
            result = stats(name)
            self.assertTrue(all(result.full))
            self.assertFalse(result.joint)
            self.assertEqual(bool(result.together), jointly)

    def test_bands_without_endpoint_restrictions(self):
        for history, _, t in CASES.values():
            steps = tuple(s.step for s in history)
            for k in (0, B, H):
                previous = earlier(steps, t, k)
                models = compare(tuple(map(Pair, steps)), k, t)
                for mode, check in models.items():
                    self.assertEqual(len(check.stages), 1)
                    old = previous[{'tight': 'bounds', 'closed': 'closed'}.get(mode, 'actual')]
                    self.assertEqual(old.union, check.stages[0].union)
                    self.assertEqual(old.state, check.at(0).state)

    def test_all_three_dimensional_sets(self):
        for history, k, _ in CASES.values():
            check_regions(history, k)
            check_regions(history, k, (Y0, X0))

    def test_independent_thresholds_and_actual_witnesses(self):
        for name, (pairs, k, t) in CASES.items():
            for mode, a in compare(pairs, k, t).items():
                parts = proof.prepare(pairs, k, mode == 'separate')
                for i, (tile, cut) in enumerate(zip(a.tiles, a.cuts, strict=True), 1):
                    if mode == 'shared':
                        self.assertEqual(a.support([i]), proof.ranges(parts, tile.box))
                    self.assertEqual(proof.onset(parts, tile.box, mode),
                                     (cut.radius, not cut.attained) if cut else proof.NEVER)
                first = proof.starts(parts, t, mode)
                for s in a.stages:
                    rho = proof.old.mid(s.span)
                    result = a.at(rho)
                    values = proof.old.possible(first, rho)
                    self.assertEqual({p.masks for p in result.pieces},
                                     {proof.raw.decode(b) for b in values}, (name, mode, rho))
                    self.assertTrue(proof.equal(result.bands, proof.edge_sets(parts, mode, rho)))
                    for p in result.pieces:
                        if p.witness:
                            proof.validate(pairs, k, rho, p.witness, mode == 'separate')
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
                     '--direction', U, '--reading', '0', '--radius', '0', '--rho', '0')
        self.assertIn('s in [0, 0]', result)
        self.assertIn('At ρ = 0 · possible', result)
        self.assertIn('  z 0', result)

    def test_raw_pair_command(self):
        self.assertEqual(cli('--pair', '0 .4 P 0 .4 U 0 .4 .11 .11 -.15 -.07',
            '--pair', '0 .4 P 0 .4 N 0 .4 .15 .23 -.19 -.19',
            '--mismatch', '0', '--a', '-.001', '--b', '.001', '--bound', '.2',
            '--direction', U, '--reading', '.35', '--radius', '.25',
            '--rho', '.02', '--compare', '--measurement', 'combined', '--counts', 'lower'),
            lines('B-shared', rho=B, controls=True, measurement='combined', choice='lower'))

    def test_new_cap_is_explicit(self):
        self.assertEqual(cli('--scenario', 'B-shared', '--mismatch', '2/5'), lines('B-relaxed'))

    def test_calibration_only(self):
        h, k, _ = CASES['touch']
        text = cli('--scenario', 'touch', '--calibration', '--rho', '.04', '--compare')
        self.assertEqual(text, '\n'.join(calibration(h, k, D, controls=True)))
        self.assertIn('History ρ ≥0.04', text)
        self.assertIn('At ρ = 0.04 · possible history', text)
        self.assertNotIn('target', text)

    def test_printed_regions_and_raw_endpoints(self):
        text = lines('B-shared', rho=B, choice='all', limit=0)
        self.assertIn('m+p < 0.3', text)
        self.assertIn('r+ 0.11, r− -0.11', text)
        self.assertNotIn('True offsets ', text)
        self.assertIn('Possible true offsets', text)

    def test_order_selection_and_signed_products(self):
        result = lines('B-pin', order=13285, measurement='combined', choice='none', ids=True, rho=0)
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
        a = lines('A-stages', site=('upper', 0), measurement='combined')
        self.assertIn('[0, 0.01) | impossible history', a)
        self.assertIn('[0.01, 0.0295] | impossible target', a)
        self.assertIn('(0.0295, 0.03] | no signed circulation link', a)

    def test_joint_list_and_maximum_are_labeled(self):
        a = lines('four-counts', choice='all', support=True)
        self.assertIn('26/26/20 | fail | match at some settings', a)
        self.assertIn('All lists together · tile none · all maxima together · tile 5', a)
        self.assertIn('Geometry 177 · (-0.015, 0.01)', a)
        self.assertIn('Geometry 1577 · (0.01, 0.02]', a)
        self.assertNotIn('Geometry 1577', lines('four-counts', horizontal='known', support=True))

    def test_known_edges_and_unattained_origin(self):
        text = cli('--scenario', 'half-open', '--rho', '0', '--edges', '0', '0')
        self.assertIn('Known distances m 0, p 0', text)
        self.assertIn('History ρ >0', text)
        self.assertIn('At ρ = 0 · impossible history', text)

    def test_programmatic_validation_before_cache(self):
        lines('empty', rho=0, edges=(0, 0))
        for args in (dict(rho=False), dict(edges=(0, .0)), dict(limit=True), dict(limit=-1),
                     dict(order=1.0), dict(problem='wrong'), dict(horizontal='wrong'),
                     dict(choice='wrong'), dict(measurement='wrong'), dict(site=('lower', .0))):
            with self.assertRaises(ValueError):
                lines('empty', **args)
        with self.assertRaises(ValueError):
            query([], False, CASES['empty'][2])
        with self.assertRaises(ValueError):
            calibration(['bad'], H)
        with self.assertRaises(ValueError):
            calibration([], 0, controls=0)

    def test_malformed_commands(self):
        for args in ((), ('--mismatch', '0'), ('--scenario', 'bad'), ('--calibration',),
                     ('--scenario', 'touch', '--pair', '0 .4 U 0 .4 N 0 .4'),
                     ('--scenario', 'empty', '--exact', '0'), ('--a', '0', '--exact', '0'),
                     ('--scenario', 'empty', '--rho', '-.1'), ('--scenario', 'empty', '--limit', '-1'),
                     ('--scenario', 'empty', '--mismatch', '.41'), ('--pair', '0 .4 U 0 .4 N 0 .4 0 0'),
                     ('--scenario', 'touch', '--order', '0'), ('--scenario', 'touch', '--map', 'bad', '0'),
                     ('--scenario', 'empty', '--calibration', '--ids'),
                     ('--scenario', 'empty', '--calibration', '--support')):
            self.assertIn('error:', cli(*args, invalid=True))


if __name__ == '__main__':
    unittest.main()
