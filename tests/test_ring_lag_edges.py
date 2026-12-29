"""R431. Reading ranges, edge conditions, limiting cases and the four reader views."""
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import pairwise, product
import unittest
from unittest.mock import patch

from physics_first.ring_intervals_query import geometry
from physics_first.ring_lag_edges import (COUNTS, DIRECTIONS, H, bands, calibration, category,
                                          offsets, possible, validate, wrap)
from physics_first.ring_lag_edges_inverse import FULL, Box, edge_partition, rules
from physics_first.ring_lag_edges_query import main, query
from physics_first.ring_lag_edges_regions import decisions, partition, union
from physics_first.ring_lag_report import contains
from physics_first import ring_lag_report_regions as symmetric
from physics_first.ring_lag_report_query import IMPOSSIBLE, MISSING, notation, selection
from physics_first.ring_lag_report_regions import minimum, narrow
from tests import ring_lag_edges_cycles as proof
from tests.check_ring_lag_plan import read_marks
from tests.test_ring_components_archive import orders
from tests.test_ring_lag_archive import known
from tests.test_ring_lag_edges_archive import advance, possible_offsets, report, rows, unpack
from tests.test_ring_lag_report import A, B, E, EPS, N, T, U, point, span

P = F('.02')
X, Y = F('.2'), F('.1')
L, R = F('.35'), F('.25')
NEG, _, POS = DIRECTIONS


def cost(case, m, p, ell, eta, d=U):
    masks = decisions(*case, F(m), F(p), d, F(ell), F(eta))
    return None if masks is None else minimum(masks, {1425})


def observed(**options):
    params = dict(edges=(X, Y), direction=U, ell=L, measurement='combined')
    return query(*B, R, **(params | options))


class Calibration(unittest.TestCase):
    def test_two_inclusive_edges(self):
        for m, p in product((0, T, H), (0, P, H)):
            self.assertEqual(category(-m, m, p), U)
            if p < H:
                self.assertEqual(category(p, m, p), U)
                self.assertEqual(category(p+EPS, m, p), POS)
            if m < H:
                self.assertEqual(category(-m-EPS, m, p), NEG)

    def test_bound_clips_each_side(self):
        for x, y in product((0, T, X, H), repeat=2):
            self.assertEqual(calibration(X, x, y, U, 0), (span(-min(x, X), min(y, X)),))
            self.assertEqual(calibration(X, x, y, NEG, 0), (span(-X, -x, True, False),) if x < X else ())
            self.assertEqual(calibration(X, x, y, POS, 0), (span(y, X, False, True),) if y < X else ())

    def test_half_step_is_always_negative_or_unresolved(self):
        self.assertEqual(wrap(H), wrap(-H))
        for m in (H-EPS, H):
            for d in DIRECTIONS:
                answer = (point(-H),) if d == (NEG if m < H else U) else ()
                self.assertEqual(offsets(H, m, 0, d, -H, 0), answer)
        self.assertEqual(offsets(H, H, H-EPS, POS, -H, EPS),
                         (span(H-EPS, H, False, False),))

    def test_exact_and_zero_bounds(self):
        for m, p in product((0, X, H), repeat=2):
            self.assertEqual(offsets(0, m, p, U, 0, 0), (point(0),))
            self.assertEqual(offsets(0, m, p, U, EPS, 0), ())
            self.assertEqual(offsets(0, m, p, U, -H, H), (point(0),))
            for d in (NEG, POS):
                self.assertFalse(calibration(0, m, p, d, H))

    def test_strict_direction_and_closed_arc_can_meet_only_at_excluded_point(self):
        self.assertFalse(offsets(X, T, P, NEG, -E, E))
        self.assertFalse(offsets(X, T, P, POS, P-E, E))
        self.assertEqual(offsets(X, T, P, NEG, -E, E+EPS), (span(-T-EPS, -T, True, False),))
        self.assertEqual(offsets(X, T, P, POS, P-E, E+EPS), (span(P, P+EPS, False, True),))

    def test_wrap_contact_and_both_pieces(self):
        self.assertEqual(offsets(X, X, Y, U, L, R), (point(-X), point(Y)))
        self.assertEqual(offsets(X, X, X, U, L, R), (point(-X), span(Y, X)))
        self.assertEqual(offsets(X, X, Y, U, L, R+EPS),
                         (span(-X, -X+EPS), span(Y-EPS, Y)))

    def test_fixed_offsets_whole_circle(self):
        for x, d in ((-T, U), (P, U), (0, U), (-X, NEG), (X, POS)):
            self.assertEqual(offsets(X, T, P, d, x, 0), (point(x),))
            self.assertEqual(calibration(X, T, P, d, H), (span(-H, H, True, False),))

    def test_every_archived_offset_and_reading(self):
        for r in rows('minimum'):
            _, _, v, m, p, d, ell, eta = report(r)
            parts = offsets(v, m, p, d, ell, eta)
            self.assertEqual(list(parts), possible_offsets(v, m, p, d, ell, eta))
            self.assertEqual(bool(parts), any(contains(t, ell) for t in calibration(v, m, p, d, eta)))

    def test_the_reading_may_have_the_opposite_sign(self):
        self.assertEqual(offsets(X, T, P, POS, F('-.005'), F('.03')),
                         (span(P, E, False, True),))
        self.assertEqual(offsets(X, P, T, NEG, F('.005'), F('.03')),
                         (span(-E, -P, True, False),))

    def test_invalid_distances_and_measurements(self):
        for bad in (-EPS, H+EPS, True, None, .05, '0'):
            for i in (2, 3, 4, 6):
                params = [*A, T, P, U, E]
                params[i] = bad
                self.assertRaises(ValueError, validate, *params)
            self.assertRaises(ValueError, rules(*B, U, L, R).at, bad, X)
            self.assertRaises(ValueError, rules(*B, U, L, R).at, X, bad)
        for args in ((-H-EPS, H, X, T, P, U, E), (X, 0, X, T, P, U, E),
                     (*A, T, P, 'zero', E), (*A, T, P, U, E, 'four'),
                     (*A, T, P, U, E, 'all', 'free')):
            self.assertRaises(ValueError, validate, *args)

    def test_invalid_readings_never_return_a_verdict(self):
        for x in (H, -H-EPS, None, False, .1):
            self.assertRaises(ValueError, rules, *A, U, x, E)
            self.assertRaises(ValueError, offsets, X, T, P, POS, x, E)
            self.assertRaises(ValueError, decisions, *B, T, P, NEG, x, E)
            self.assertRaises(ValueError, possible, N, *B, T, P, U, x, E)


class Inversion(unittest.TestCase):
    def test_unresolved_contact_is_a_union_for_calibration_and_an_intersection_for_two(self):
        r = rules(*B, U, L, R)
        y = Box(FULL, span(Y, H))
        x = Box(span(X, H), FULL)
        self.assertEqual(set(r.calibration), {x, y})
        self.assertEqual(r.for_choice(1425, 'none'), (y,))
        for key in ('lower', 'two'):
            self.assertEqual(r.for_choice(1425, key), (Box(x.minus, y.plus),))
        self.assertFalse(r.for_choice(1425, 'all'))

    def test_negative_direction_depends_only_on_minus(self):
        r = rules(*A, NEG, F('-.175'), F('.0255'))
        self.assertEqual(r.calibration, (Box(span(0, '.2005', True, False), FULL),))
        self.assertEqual(r.for_choice(1425, 'all'), (Box(span(0, '.15', True, False), FULL),))
        for x in (0, T, F('.15'), X, H):
            for p in (0, T, H):
                self.assertEqual(r.at(x, p), r.at(x, 0))

    def test_positive_direction_depends_only_on_plus(self):
        r = rules(*B, POS, P, E)
        self.assertEqual(r.calibration, (Box(FULL, span(0, P+E, True, False)),))
        for p in (0, P, P+E, H):
            self.assertEqual(r.at(H, p), r.at(0, p))
            self.assertEqual(r.at(T, p) is None, p >= P+E)

    def test_strict_on_both_axes_for_fixed_shift(self):
        for shift, n, absent in ((L, 22, 1893), (-L, 1893, 22)):
            r = rules(shift, shift, X, U, F('.075'), F('.0755'))
            self.assertEqual(r.calibration, (Box(FULL, FULL),))
            self.assertEqual(r.for_choice(n, 'none'),
                             (Box(span(0, H, False), span('.15', H, False)),))
            self.assertFalse(r.for_choice(absent, 'none'))
            for m, p in product((0, EPS, T), (F('.15'), F('.15')+EPS, H)):
                bits = proof.answer(shift, shift, X, m, p, U, F('.075'), F('.0755'))
                self.assertEqual(r.at(m, p), unpack(bits))
                self.assertEqual(n in r.at(m, p)[0], m > 0 and p > F('.15'))

    def test_closed_corner_at_half_step(self):
        r = rules(-H, H, H, U, -H, F(0))
        self.assertEqual(r.calibration, (Box(point(H), FULL),))
        self.assertIsNone(r.at(H-EPS, H))
        self.assertEqual(r.at(H, 0), decisions(-H, H, H, H, 0, U, -H, 0))
        self.assertFalse(rules(-H, H, H, POS, -H, F(0)).calibration)

    def test_empty_calibration_and_empty_selection_are_distinct(self):
        for tiles, wanted in ((edge_partition(*B, U, -H, 0), None),
                              (edge_partition(*B, U, 0, 0, ()), ((),)*4)):
            self.assertEqual(tiles, ((Box(FULL, FULL), wanted),))

    def test_single_report_at_every_archived_pair_of_edges(self):
        for r in rows('minimum'):
            a, b, v, m, p, d, ell, eta = data = report(r)
            bits = proof.answer(*data)
            result = None if bits is None else unpack(bits)
            self.assertEqual(decisions(*data), result)
            inverse = rules(a, b, v, d, ell, eta)
            self.assertEqual(inverse.at(m, p), result)
            actual, = [t.masks for t in edge_partition(a, b, v, d, ell, eta) if t.box.admits(m, p)]
            self.assertEqual(actual, result)

    def test_each_edge_moves_in_one_direction_only(self):
        for r in rows('minimum'):
            a, b, v, m, p, d, ell, eta = report(r)
            rule = rules(a, b, v, d, ell, eta)
            sequence = [rule.at(0, 0), rule.at(min(m, p), min(m, p)), rule.at(m, p),
                        rule.at(max(m, p), max(m, p)), rule.at(H, H)]
            for small, large in pairwise(sequence if d == U else reversed(sequence)):
                if small is not None:
                    self.assertIsNotNone(large)
                    self.assertTrue(all(set(x) <= set(y) for x, y in zip(small, large, strict=True)))

    def test_equal_edges_recover_the_entire_reading_axis(self):
        for case, d, t, radius in product((A, B), DIRECTIONS, (0, P, X, H), (0, E, R, H)):
            self.assertEqual(partition(*case, t, t, d, radius),
                             symmetric.partition(*case, t, d, radius))

    def test_known_asymmetry_may_be_immaterial(self):
        for case, d in product((A, B), DIRECTIONS):
            self.assertEqual(partition(*case, H, R, d, E), partition(*case, R, H, d, E))

    def test_increasing_error_preserves_all_feasible_matches(self):
        for r in rows('minimum'):
            data = report(r)
            old = decisions(*data)
            if old is None:
                continue
            new = decisions(*data[:-1], min(H, data[-1]+EPS))
            self.assertIsNotNone(new)
            self.assertTrue(all(set(x) <= set(y) for x, y in zip(old, new, strict=True)))

    def test_every_choice_respects_known_x(self):
        for n, pair in geometry().items():
            hidden = bands(pair, -H, H, H, H, H, U, H, 'none')
            visible = bands(pair, -H, H, H, H, H, U, H, 'none', 'known')
            self.assertTrue(hidden)
            self.assertEqual(visible, hidden if n in known() else ())
            sample = possible(pair, -H, H, H, H, H, U, 0, H, 'none', 'known')
            self.assertEqual(bool(sample), n in known())

    def test_order_union_is_exact_for_all_saved_settings(self):
        for r in rows('minimum'):
            a, b, v, m, p, _, _, eta = report(r)
            setup = a, b, v, m, p, eta
            self.assertEqual(union(*setup), unpack(advance(*setup)[0]))

    def test_profiles_give_bands_at_all_four_choices(self):
        for r in rows('minimum'):
            a, b, v, m, p, d, ell, eta = data = report(r)
            expected = unpack(proof.answer(*data) or 0)
            for key, keep in zip(COUNTS, expected, strict=True):
                for n, pair in geometry().items():
                    ranges = bands(pair, a, b, v, m, p, d, eta, key)
                    self.assertEqual(any(contains(s, ell) for s in ranges), n in keep)


class Narrow(unittest.TestCase):
    def test_negative_changes_at_two_strict_contacts(self):
        for p in (0, P, T, X, H):
            for m, result in ((0, 'fail'), (F('.15')-EPS, 'fail'), (F('.15'), '2'),
                              (F('.2005')-EPS, '2'), (F('.2005'), None), (H, None)):
                self.assertEqual(cost(A, m, p, '-.175', '.0255', NEG), result)

    def test_negative_isolated_one_count(self):
        for x, value in ((F('-.175')-EPS, '2'), (F('-.175'), '1'), (F('-.175')+EPS, '4')):
            self.assertEqual(cost(A, T, P, x, E, NEG), value)

    def test_the_two_points_at_minus_half(self):
        self.assertEqual(offsets(R, R, R, U, -H, F('.15')), (point(-R), point(R)))
        for m, p, value in ((0, 0, None), (R, 0, '2'), (0, R, '4'), (R, R, 'fail')):
            self.assertEqual(cost(A, m, p, -H, '.15'), value)

    def test_two_wrapped_readings_and_both_boundaries(self):
        for side, left, right, last in ((L, X, Y, '4'), (-L, Y, X, '2')):
            for m, p in product((-EPS, 0, EPS), repeat=2):
                expected = ((None, '1'), ('0', last))[m >= 0][p >= 0]
                self.assertEqual(cost(B, left+m, right+p, side, R), expected)

    def test_slightly_larger_error_at_same_edges(self):
        self.assertEqual(cost(B, X, Y, L, R-EPS), None)
        self.assertEqual(cost(B, X, Y, L, R), '4')
        self.assertEqual(cost(B, X, Y, L, R+EPS), 'fail')

    def test_forced_wrap_witness_is_read_back_in_both_orientations(self):
        item = possible(N, *B, X, Y, U, L, R, 'two')
        self.assertEqual({item.marks.a.lag, item.marks.b.lag}, {-X, Y})
        read_marks(1425, *B, R, 'two', 'reading', item)
        self.assertIsNone(possible(N, *B, X, Y, U, L, R, 'all'))
        for m, p in ((X-EPS, Y), (X, Y-EPS)):
            self.assertIsNone(possible(N, *B, m, p, U, L, R, 'two'))

    def test_two_positive_lengths_around_zero(self):
        for case, m, p in product((A, B), (EPS, P, T), (EPS, X, T)):
            for ell in (-E, -E+EPS, 0, E-EPS, E):
                self.assertEqual(cost(case, m, p, ell, E) == 'fail', abs(ell) < E)

    def test_zero_length_is_a_different_limit(self):
        for case, first, second in ((A, '4', '0'), (B, '0', '2')):
            self.assertEqual(cost(case, 0, 0, 0, E), '0')
            self.assertEqual(cost(case, EPS, 0, 0, E), first)
            self.assertEqual(cost(case, 0, EPS, 0, E), second)
            self.assertEqual(cost(case, EPS, EPS, 0, E), 'fail')
            self.assertEqual(cost(case, EPS, EPS, 0, 0), '0')

    def test_short_rules_at_all_archived_contacts(self):
        for r in rows('minimum'):
            a, b, v, m, p, d, ell, eta = data = report(r)
            if data[:3] in (A, B):
                key = 'A' if data[:3] == A else 'B'
                expected = narrow(key, offsets(v, m, p, d, ell, eta))
                actual = decisions(*data)
                self.assertEqual(expected, None if actual is None else tuple(1425 in s for s in actual))

    def test_reading_interval_covers_each_contact_once(self):
        parts = partition(*B, X, Y, U, R, {1425})
        self.assertEqual((parts[0].span.lo, parts[0].span.left), (-H, True))
        self.assertEqual((parts[-1].span.hi, parts[-1].span.right), (H, False))
        for a, b in pairwise(parts):
            self.assertEqual(a.span.hi, b.span.lo)
            self.assertNotEqual(a.span.right, b.span.left)
            self.assertNotEqual(a.masks, b.masks)
        x, = [s for s, _ in parts if contains(s, L)]
        self.assertEqual(notation(x), '{0.35}')


class Reader(unittest.TestCase):
    def test_two_retained_counts_do_not_pay_for_four(self):
        lines = observed(ids=True)
        self.assertIn('0.35 | 3/3 | 3/3 | 3/3 | 0/0 | 4 | match', lines)
        self.assertIn('Possible true offsets in µm  {-0.2} ∪ {0.1}', lines)
        self.assertIn('  saved order IDs 13285 16435 19375', lines)
        self.assertEqual(sum('recorded steps' in s for s in lines), 2)
        four = observed(choice='all', ids=True)
        self.assertIn('0.35 | 3/3 | 3/3 | 3/3 | 0/0 | 4 | separated', four)
        self.assertIn('  saved order IDs none', four)
        self.assertFalse(any('recorded steps' in s for s in four))

    def test_all_links_and_products(self):
        lines = observed(limit=3)
        self.assertEqual(sum('recorded steps' in s for s in lines), 6)
        for key in ('1/1', '1/2'):
            self.assertEqual(sum('product '+key in s for s in lines), 3)
        self.assertEqual(sum('link 69 ' in s for s in lines), 2)
        self.assertEqual(sum('link 76 ' in s for s in lines), 4)
        self.assertFalse(any('product' in s for s in observed(measurement='position', order=13285)))

    def test_impossible_precedes_missing_link(self):
        for opt in (dict(site=('upper', '.5')), dict(order=22)):
            self.assertEqual(observed(edges=(0, 0), **opt)[-1], '0.35 | '+IMPOSSIBLE)
            self.assertIn('0.35 | '+MISSING, observed(**opt))
            self.assertFalse(any('separated' in s for s in observed(**opt)))

    def test_separated_original_and_individual_order(self):
        for opt in (dict(problem='original'), dict(problem='original', order=29851, measurement='position'),
                    dict(order=1, measurement='position')):
            self.assertIn('0.35 | 0/0 | 0/0 | 0/0 | 0/0 | 0 | separated', observed(choice='none', **opt))

    def test_map_and_order(self):
        lines = observed(site=('NARROW', '3/16'), order=16435, ids=True)
        self.assertIn('Narrow 0.1875 mm', lines[0])
        self.assertIn('0.35 | 1/1 | 1/1 | 1/1 | 0/0 | 4 | match', lines)
        self.assertIn('  saved order IDs 16435', lines)
        self.assertRaises(ValueError, observed, order=13285, site=('narrow', '3/16'))

    def test_new_vectors_depend_on_horizontal_alignment(self):
        for n, expected in (('119', 481), ('121', 1577)):
            r, = [r for r in rows('minimum') if r['report'] == 'profile' and r['profile'] == n]
            a, b, v, m, p, d, ell, eta = report(r)
            args = dict(edges=(m, p), direction=d, ell=ell, choice='all', ids=True, limit=0)
            hidden = query(a, b, v, eta, **args)
            visible = query(a, b, v, eta, horizontal='known', **args)
            self.assertTrue(hidden[8].endswith(' | 10/10 | fail | match'))
            self.assertTrue(hidden[9].startswith('  saved order IDs '+str(expected)+' '))
            self.assertTrue(visible[8].endswith(' | 0/0 | 2 | separated'))
            self.assertEqual(visible[9], '  saved order IDs none')

    def test_all_edge_tiles_and_contacts(self):
        lines = query(*B, R, direction=U, ell=L, measurement='combined', view='edges')
        self.assertEqual(lines[8:], [
            '[0, 0.2) | [0, 0.1) | impossible calibration',
            '[0, 0.2) | [0.1, 0.4] | 3/3 | 0/0 | 0/0 | 0/0 | 1 | separated',
            '[0.2, 0.4] | [0, 0.1) | 0/0 | 0/0 | 0/0 | 0/0 | 0 | separated',
            '[0.2, 0.4] | [0.1, 0.4] | 3/3 | 3/3 | 3/3 | 0/0 | 4 | match'])

    def test_print_intervals_and_all_directions(self):
        lines = query(*A, E, edges=(T, P), view='ranges', measurement='combined')
        self.assertEqual([s for s in lines if s in DIRECTIONS], list(DIRECTIONS))
        self.assertIn('{-0.175} | 3/3 | 0/0 | 0/0 | 0/0 | 1 | separated', lines)
        self.assertFalse(any('recorded steps' in s for s in lines))

    def test_advance_total_and_disjoint_differ(self):
        lines = query(-H, -H, F('.3'), 0, edges=(F('.15'), F('.3')), view='advance', choice='none')
        self.assertTrue(lines[8].startswith('union | 66/30 | '))
        self.assertEqual(lines[9], 'Largest single-report total for saved none  46')
        self.assertTrue(lines[10].endswith('46 matches / 30 disjoint'))

    def test_ids_change_when_one_edge_moves(self):
        before = observed(ids=True, limit=0)
        after = observed(edges=(X-EPS, Y), ids=True, limit=0)
        self.assertIn('  saved order IDs 13285 16435 19375', before)
        self.assertIn('  saved order IDs none', after)
        self.assertIn('0.35 | 3/3 | 0/0 | 0/0 | 0/0 | 1 | separated', after)

    def test_scanning_one_unlinked_order_keeps_calibration(self):
        lines = query(*B, R, direction=U, ell=L, measurement='combined', view='edges',
                      order=22, ids=True)
        self.assertEqual(lines[8:], ['[0, 0.2) | [0, 0.1) | '+IMPOSSIBLE,
                                     '[0, 0.2) | [0.1, 0.4] | '+MISSING,
                                     '[0.2, 0.4] | [0, 0.4] | '+MISSING])

    def test_advance_when_no_link_or_no_candidate(self):
        for p, site in (('pairs', ('upper', '.5')), ('original', None)):
            lines = query(*B, R, edges=(X, Y), view='advance', problem=p, site=site, measurement='combined')
            if site:
                self.assertEqual(lines[-1], 'union | '+MISSING)
            else:
                self.assertTrue(lines[-1].endswith('0 matches / 0 disjoint'))

    def test_every_order_and_missing_signed_link(self):
        survivors = {int(i): int(r['geometry']) for r in rows('geometry') for i in r['order_ids'].split()}
        for i, r in orders().items():
            n = survivors.get(i)
            for mode in ('position', 'combined'):
                present = mode == 'position' or bool(r['circulation_link'])
                for h in ('known', 'hidden'):
                    group = selection(r['problem'], mode, h, None, i)
                    self.assertEqual(group.size, int(present))
                    keep = present and n and (h == 'hidden' or n in known())
                    self.assertEqual(group.numbers, (n,) if keep else ())

    def test_invalid_observation_or_view(self):
        for opt in (dict(direction=None), dict(ell=None), dict(ell=H), dict(ell=0.0),
                    dict(direction='zero'), dict(view='ranges'), dict(view='edges'),
                    dict(view='advance', ell=None), dict(edges=None), dict(edges=(0,)),
                    dict(edges=(0, 0.0)), dict(view='unknown'), dict(horizontal='unknown'),
                    dict(limit=-1), dict(limit=True), dict(problem='other'), dict(measurement='velocity'),
                    dict(choice='four'), dict(order=0), dict(order=True), dict(order=F(22)),
                    dict(order=29851), dict(site=('narrow', .5)), dict(site=('upper', '1/0')),
                    dict(site=('unknown', 0)), dict(site='x'), dict(site=('narrow', '2'))):
            self.assertRaises(ValueError, observed, **opt)

    def cli(self, suffix, error=False):
        argv = ['reader', '--bound', '.2', '--radius', '.25', *suffix.split()]
        out, err = StringIO(), StringIO()
        with patch('sys.argv', argv), redirect_stdout(out), redirect_stderr(err):
            if error:
                with self.assertRaises(SystemExit) as result:
                    main()
                self.assertEqual(result.exception.code, 2)
                self.assertIn('error:', err.getvalue())
                self.assertFalse(out.getvalue())
            else:
                main()
                self.assertFalse(err.getvalue())
        return out.getvalue().splitlines()

    def test_decimal_and_fraction_cli(self):
        base = '--a=-1/1000 --b .001 --direction unresolved --reading 7/20 --measurement combined '
        self.assertEqual(self.cli(base+'--edges .2 .1'), observed())
        self.assertEqual(self.cli(base+'--edge-ranges'),
                         query(*B, R, view='edges', direction=U, ell=L, measurement='combined'))
        for name in ('ranges', 'advance'):
            self.assertEqual(self.cli('--exact=-1/4 --edges 1/5 .1 --'+name),
                             query(-R, -R, X, R, edges=(X, Y), view=name))

    def test_cli_errors(self):
        for args in ('--ranges', '--exact 0 --reading 0', '--exact 0 --ranges --reading 0',
                     '--exact 0 --a 0 --ranges', '--exact 0 --ranges --limit 1',
                     '--exact 0 --direction negative --reading .4', '--exact 1/0 --ranges',
                     '--exact 0 --edge-ranges --ranges', '--exact 0 --advance --direction positive'):
            self.cli(args+' --edges 0 .1', error=True)
        self.cli('--exact 0 --edge-ranges --advance', error=True)
        self.cli('--exact 0 --ranges --edges 0', error=True)
        self.cli('--exact 0 --ranges', error=True)


if __name__ == '__main__':
    unittest.main()
