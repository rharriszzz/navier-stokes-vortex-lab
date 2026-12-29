"""R430. Exact intervals, conditional decisions, short Narrow rules and reader."""
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import combinations_with_replacement, product
import unittest
from unittest.mock import patch

from physics_first.ring_intervals_query import geometry
from physics_first.ring_lag_report import (COUNTS, DIRECTIONS, DOMAIN, H, Interval, bands, calibration,
    contains, expand, intersect, merge, offsets, possible, reading, validate, wrap)
from physics_first.ring_lag_report_query import IMPOSSIBLE, MISSING, main, notation, query, selection, tally
from physics_first.ring_lag_report_regions import decisions, minimum, narrow, partition, union
from tests import ring_lag_report_cycles as proof
from tests.check_ring_lag_plan import read_marks
from tests.test_ring_components_archive import orders
from tests.test_ring_lag_archive import known
from tests.test_ring_lag_report_archive import report, rows

U = 'unresolved'
T, E, EPS = F('.05'), F('.025'), F(1, 10**18)
A = F('-.35'), F('-.25'), F('.25')
B = F('-.001'), F('.001'), F('.2')
N = geometry()[1425]


def reports():
    return (report(row) for row in rows('minimum') if row['report'] == 'profile')


def examples():
    return ((row['report'], report(row)) for row in rows('minimum') if row['report'] != 'profile')


def span(a, b, left=True, right=True):
    return Interval(F(a), F(b), left, right)


def point(x):
    return span(x, x)


def single(case, direction, ell, tau=T, eta=E):
    return decisions(*case, tau, direction, F(ell), eta)


def signed(case, direction, tau=T, eta=E):
    return [(notation(t), minimum(m, {1425})) for t, m in
            partition(*case, tau, direction, eta, {1425}) if m is not None]


def observed(case=B, d=U, x=E, **options):
    return query(*case, T, E, d, x, **options)


class Intervals(unittest.TestCase):
    def test_half_open_domain(self):
        self.assertEqual(wrap(-H), wrap(H))
        self.assertEqual(wrap(H), -H)
        self.assertEqual(reading(-H), -H)
        self.assertEqual(reading(H-EPS), H-EPS)
        for x in (H, -H-EPS, True, 0.0, None):
            self.assertRaises(ValueError, reading, x)

    def test_intersection_at_a_single_point(self):
        for left, right in product((False, True), repeat=2):
            x = span(-1, 0, False, right)
            y = span(0, 1, left, False)
            self.assertEqual(intersect(x, y), point(0) if left and right else None)
            self.assertEqual(intersect(y, x), intersect(x, y))

    def test_hole_and_included_point(self):
        first = span(-1, 0, False, False)
        last = span(0, 1, False, False)
        self.assertEqual(merge([last, first]), (first, last))
        self.assertEqual(merge([last, first, point(0)]), (span(-1, 1, False, False),))
        self.assertEqual(merge([last, point(0), point(1), last]), (span(0, 1),))
        self.assertEqual(merge([]), ())

    def test_membership_for_coincident_ends(self):
        for x, y in product((False, True), repeat=2):
            t = span(-T, T, x, y)
            self.assertEqual(contains(t, -T), x)
            self.assertEqual(contains(t, T), y)
            self.assertTrue(contains(t, 0))
            self.assertEqual(intersect(t, DOMAIN), t)
            self.assertFalse(contains(t, T+EPS))

    def test_expand_wraps_and_preserves_the_singleton(self):
        self.assertEqual(expand(point('.25'), F('.15')),
                         (point(-H), span('.1', H, True, False)))
        self.assertEqual(expand(span('.2', '.25', True, False), F('.15')),
                         (span('.05', H, True, False),))
        self.assertEqual(expand(point(-H), 0), (point(-H),))

    def test_an_open_period_can_still_miss_one_point(self):
        t = span('-.15', '.15', False, False)
        self.assertEqual(expand(t, F('.25')), (span(-H, H, False, False),))
        self.assertEqual(expand(t, F('.25')+EPS), (DOMAIN,))
        self.assertEqual(expand(point(0), H), (DOMAIN,))

    def test_invalid_lengths_and_choices(self):
        p = [-H, H, H, T, U, E, 'two', 'known']
        validate(*p)
        for i, bad in enumerate(((-H-EPS, True), (-H-EPS, 0.), (-EPS, H+EPS, None),
                (-EPS, True, H+EPS), ('missing', None), (-EPS, H+EPS, 0.), ('one',), ('both',))):
            for value in bad:
                with self.assertRaises(ValueError, msg=str((i, value))):
                    validate(*p[:i], value, *p[i+1:])
        self.assertRaises(ValueError, validate, E, -E, 0, T, U, E)

    def test_bound_and_closed_edges(self):
        self.assertEqual(calibration(B[2], T, U, E), (span('-.075', '.075'),))
        self.assertEqual(calibration(B[2], T, 'positive', E), (span('.025', '.225', False),))
        self.assertEqual(calibration(B[2], T, 'negative', E), (span('-.225', '-.025', True, False),))
        for s, d in ((1, 'positive'), (-1, 'negative')):
            self.assertEqual(offsets(B[2], T, U, s*T, 0), (point(s*T),))
            self.assertFalse(offsets(B[2], T, d, s*T, 0))
            self.assertEqual(offsets(B[2], T, d, s*(T+EPS), 0), (point(s*(T+EPS)),))

    def test_zero_bound_and_zero_band(self):
        self.assertEqual(offsets(0, 0, U, 0, 0), (point(0),))
        self.assertEqual(offsets(H, 0, U, -H, H), (point(0),))
        self.assertFalse(offsets(0, H, U, EPS, 0))
        self.assertFalse(offsets(H, 0, 'negative', 0, 0))
        self.assertFalse(offsets(H, 0, 'positive', 0, 0))
        self.assertEqual(calibration(0, H, U, H), (DOMAIN,))

    def test_empty_direction_despite_full_error(self):
        for d in ('positive', 'negative'):
            self.assertFalse(calibration(T, T, d, H))
            self.assertFalse(offsets(T, H, d, 0, H))
            self.assertEqual(partition(0, 0, T, T, d, H), ((DOMAIN, None),))

    def test_half_steps_and_seam_signs(self):
        self.assertEqual(offsets(H, H-EPS, 'negative', -H, 0), (point(-H),))
        self.assertEqual(offsets(H, H, U, -H, 0), (point(-H),))
        self.assertFalse(offsets(H, H-EPS, 'positive', -H, 0))
        self.assertEqual(offsets(H, H-EPS, 'positive', -H, EPS),
                         (span(H-EPS, H, False, False),))

    def test_reading_may_exceed_nu_or_reverse_sign(self):
        v = B[2]
        self.assertEqual(offsets(v, T, 'positive', v+E, E), (point(v),))
        self.assertFalse(offsets(v, T, 'positive', v+E+EPS, E))
        self.assertEqual(offsets(v, T, 'positive', -E, T+E+EPS),
                         (span(T, T+EPS, False),))

    def test_calibration_and_true_sets_are_dual(self):
        for v, t, d, r in product((0, T, H), (0, T, H), DIRECTIONS, (0, E, H)):
            sets = calibration(v, t, d, r)
            for ell in (-H, -H+EPS, -T, -E, 0, E, T, H-EPS):
                self.assertEqual(bool(offsets(v, t, d, ell, r)),
                                 any(contains(x, ell) for x in sets))


class Narrow(unittest.TestCase):
    def test_signed_unresolved_ranges(self):
        self.assertEqual(signed(A, U), [('[-0.075, -0.025]', '4'), ('(-0.025, 0.025)', 'fail'),
                                      ('[0.025, 0.075]', '0')])
        self.assertEqual(signed(B, U), [('[-0.075, -0.025]', '0'), ('(-0.025, 0.025)', 'fail'),
                                      ('[0.025, 0.026)', '2'), ('[0.026, 0.075]', '1')])

    def test_signed_resolved_ranges(self):
        self.assertEqual(signed(A, 'negative'), [('[-0.275, -0.175)', '2'), ('{-0.175}', '1'),
                                               ('(-0.175, -0.025)', '4')])
        self.assertEqual(signed(A, 'positive'), [('(0.025, 0.175]', '1'), ('(0.175, 0.275]', '4')])
        self.assertEqual(signed(B, 'negative'), [('[-0.225, -0.025)', '0')])
        self.assertEqual(signed(B, 'positive'), [('(0.025, 0.225]', '1')])

    def test_outer_negative_singleton_disappears_at_larger_error(self):
        ell = F('-.175')
        self.assertEqual(offsets(A[2], T, 'negative', ell, E), (span('-.20', '-.15'),))
        self.assertFalse(possible(N, *A, T, 'negative', ell, E, 'lower'))
        item = possible(N, *A, T, 'negative', ell, E+EPS, 'all')
        self.assertTrue(item)
        self.assertNotEqual(item.marks.a.lag, item.marks.b.lag)
        self.assertLess(max(item.marks.a.lag, item.marks.b.lag), -T)

    def test_signed_zero_and_old_tiny_band(self):
        for case, eps in product((A, B), (EPS, F('.0005'))):
            item = possible(N, *case, eps, U, 0, eps, 'all')
            self.assertLess(item.marks.a.lag*item.marks.b.lag, 0)
            self.assertFalse(possible(N, *case, eps, U, eps, eps, 'all'))
            self.assertFalse(possible(N, *case, eps, U, -eps, eps, 'all'))

    def test_moderate_band_four_count_rule(self):
        for case, t, r in product((A, B), (EPS, E, T, F('.2')), (0, EPS, E, T, F('.15'))):
            expected = (span(-r, r, False, False),) if r else ()
            self.assertEqual(bands(N, *case, t, U, r, 'all'), expected)

    def test_cross_positive_inner_boundary(self):
        for x, least in ((E-EPS, 'fail'), (E, '2'), (F('.026')-EPS, '2'), (F('.026'), '1')):
            self.assertEqual(minimum(single(B, U, x), {1425}), least)
        item = possible(N, *B, T, U, E, E, 'lower')
        self.assertEqual(item.marks.a.lag, item.marks.b.lag)
        self.assertTrue(0 < item.marks.a.lag < B[1])
        self.assertFalse(possible(N, *B, T, U, E, E, 'two'))

    def test_wrap_requires_both_pieces(self):
        v, eta = A[2], F('.15')
        self.assertEqual(offsets(v, v, U, -H, eta), (point(-v), point(v)))
        self.assertEqual(bands(N, *A, v, U, eta, 'all'),
                         (point(-H), span('-.30', '.30', False, False)))
        item = possible(N, *A, v, U, -H, eta, 'all')
        self.assertEqual({item.marks.a.lag, item.marks.b.lag}, {-v, v})
        for ell in (-H+EPS, H-EPS):
            self.assertFalse(possible(N, *A, v, U, ell, eta, 'all'))

    def test_wrap_with_one_excluded_final_count(self):
        v, ell, eta = B[2], F('.35'), F('.25')
        self.assertEqual(offsets(v, v, U, ell, eta), (point(-v), span('.1', v)))
        item = possible(N, *B, v, U, ell, eta, 'two')
        self.assertEqual(min(item.marks.a.lag, item.marks.b.lag), -v)
        self.assertFalse(possible(N, *B, v, U, ell, eta, 'all'))

    def test_only_the_observed_category_changes(self):
        self.assertEqual(minimum(single(A, U, T), {1425}), '0')
        self.assertEqual(minimum(single(A, 'positive', T), {1425}), '1')
        self.assertIsNone(single(A, 'negative', T))

    def test_narrow_rules_on_all_pairs_of_true_cells(self):
        for case, (a, b, v) in (('A', A), ('B', B)):
            unit, atoms = proof.cells(a, b, v, v, U)
            cuts = {F(t, unit) for cell in atoms for t in (cell.lo, cell.hi)}
            limits = ('-.2', '-.15', '0', '.05', '.15', '.2') if case == 'A' else (
                '-.199', '-.001', '0', '.001')
            self.assertLessEqual({-v, v, *map(F, limits)}, cuts)
            for x, y in combinations_with_replacement(atoms, 2):
                allowed = tuple(point(F(t.lo+t.hi, 2*unit)) for t in (x, y))
                bits = proof.graph.pack((x.first | y.first) & (x.second | y.second))
                want = tuple(1425 in proof.graph.unpack(bits, k) for k in COUNTS)
                self.assertEqual(narrow(case, allowed), want, (case, allowed))
        self.assertIsNone(narrow('B', ()))
        self.assertRaises(ValueError, narrow, 'C', (point(0),))


class Construction(unittest.TestCase):
    def test_fixed_shift_strict_gap_in_both_reflections(self):
        for n, s in ((22, F('.35')), (1893, F('-.35'))):
            for t, r in product((F('.15'), F('.1505')), (F('.075'), F('.0755'))):
                item = possible(geometry()[n], s, s, F('.2'), t, U, F('.075'), r, 'none')
                self.assertEqual(bool(item), t > F('.15') and r > F('.075'))
                if item:
                    self.assertEqual(item.marks.a.shift, s)
                    self.assertEqual(item.marks.b.shift, s)

    def test_raw_half_steps_agree_in_a_real_construction(self):
        for t, d in ((H, U), (H-EPS, 'negative')):
            item = possible(N, B[0], B[1], H, t, d, -H, 0, 'all')
            sides = (item.marks.a, item.marks.b)
            self.assertEqual({side.far-side.facing for side in sides}, {-H, H})
            self.assertEqual({side.lag for side in sides}, {-H})
            read_marks(1425, B[0], B[1], H, 0, 'all', 'reading', item)

    def test_direction_and_reading_cannot_use_different_offsets(self):
        # A admits a four-count match somewhere with a negative answer
        # at the same error. A zero reading also allows a four-count
        # match somewhere in the middle. Neither establishes their joint use.
        self.assertTrue(possible(N, *A, T, 'negative', F('-.175'), T+EPS, 'all'))
        self.assertTrue(possible(N, *A, T, U, 0, E, 'all'))
        self.assertTrue(offsets(A[2], T, 'negative', 0, T+EPS))
        self.assertFalse(possible(N, *A, T, 'negative', 0, T+EPS, 'all'))
        self.assertTrue(possible(N, *A, T, U, 0, T+EPS, 'all'))

    def test_known_horizontal_restriction(self):
        for n in (481, 1577):
            self.assertTrue(possible(geometry()[n], *B, T, U, -E, E, 'all'))
            self.assertFalse(possible(geometry()[n], *B, T, U, -E, E, 'all', 'known'))
            self.assertFalse(bands(geometry()[n], *B, T, U, E, 'none', 'known'))
        self.assertTrue(possible(N, *B, T, U, 0, E, 'all', 'known'))

    def test_union_of_order_sets_per_setting(self):
        for a, b, v, t, _, _, eta in reports():
            pieces = [piece for d in DIRECTIONS for piece in partition(a, b, v, t, d, eta)]
            expected = tuple(tuple(sorted({n for _, m in pieces if m is not None for n in m[i]}))
                             for i in range(4))
            self.assertEqual(union(a, b, v, t, eta), expected)

    def test_examples_against_independent_marks(self):
        for name, p in examples():
            a, b, v, t, d, ell, eta = p
            bits = proof.answer(*p)
            self.assertEqual(decisions(*p) is None, bits is None, name)
            for i, (key, n) in enumerate(proof.graph.OPTIONS):
                item = possible(geometry()[n], *p, key)
                self.assertEqual(bool(item), bool((bits or 0) & (1 << i)), (name, key, n))
                if item:
                    read_marks(n, a, b, v, eta, key, 'reading', item)
                    self.assertEqual(item[1], ell)
                    for x in (item.marks.a.lag, item.marks.b.lag):
                        self.assertEqual((x < -t, x > t), (d == 'negative', d == 'positive'))

    def test_exact_reports_cannot_mix_two_true_offsets(self):
        for a, b, v, t, d, ell, _ in reports():
            for n, pair in geometry().items():
                item = possible(pair, a, b, v, t, d, ell, 0, 'none')
                if item:
                    self.assertEqual((item.marks.a.lag, item.marks.b.lag), (ell, ell), n)

    def test_all_rational_ranges_cover_the_half_open_circle(self):
        for a, b, v, t, d, _, eta in reports():
            parts = partition(a, b, v, t, d, eta)
            self.assertEqual((parts[0].span.lo, parts[0].span.left), (-H, True))
            self.assertEqual((parts[-1].span.hi, parts[-1].span.right), (H, False))
            for (x, m), (y, k) in zip(parts, parts[1:]):
                self.assertEqual(x.hi, y.lo)
                self.assertNotEqual(x.right, y.left)
                self.assertNotEqual(m, k)


class Reader(unittest.TestCase):
    def test_saved_choice_and_least_are_distinct(self):
        one = observed(choice='lower', measurement='combined', ids=True)
        self.assertIn('0.025 | 3/3 | 3/3 | 0/0 | 0/0 | 2 | match', one)
        self.assertIn('  saved order IDs 13285 16435 19375', one)
        self.assertIn('Possible true offsets in µm  [0, 0.05]', one)
        self.assertEqual(sum('recorded steps' in s for s in one), 2)
        two = observed(choice='two', measurement='combined', ids=True)
        self.assertIn('0.025 | 3/3 | 3/3 | 0/0 | 0/0 | 2 | separated', two)
        self.assertIn('  saved order IDs none', two)
        self.assertFalse(any('recorded steps' in s for s in two))

    def test_all_products_and_limits(self):
        lines = observed(x=0, choice='all', measurement='combined', limit=3)
        self.assertEqual(sum('recorded steps' in s for s in lines), 6)
        for key in ('1/1', '1/2'):
            self.assertEqual(sum('product '+key in s for s in lines), 3)
        self.assertEqual(sum('link 69 ' in s for s in lines), 2)
        self.assertEqual(sum('link 76 ' in s for s in lines), 4)
        self.assertFalse(any('recorded steps' in s for s in
                             observed(x=0, choice='all', measurement='combined', limit=0)))

    def test_calibration_precedes_missing_link(self):
        for opt in (dict(site=('upper', '.5')), dict(order=22)):
            lines = observed(d='positive', measurement='combined', **opt)
            self.assertEqual(lines[-1], '0.025 | '+IMPOSSIBLE)
            lines = observed(measurement='combined', **opt)
            self.assertIn('0.025 | '+MISSING, lines)
            self.assertFalse(any('separated' in s for s in lines))

    def test_valid_original_and_order_are_separated(self):
        for opt in (dict(problem='original'), dict(problem='original', order=29851),
                    dict(problem='original', measurement='combined'), dict(order=1)):
            lines = observed(x=0, choice='none', **opt)
            self.assertIn('0 | 0/0 | 0/0 | 0/0 | 0/0 | 0 | separated', lines)

    def test_restrict_map_and_order(self):
        lines = observed(choice='lower', measurement='combined', site=('NARROW', '3/16'),
                         order=16435, ids=True)
        self.assertIn('Narrow 0.1875 mm', lines[0])
        self.assertIn('0.025 | 1/1 | 1/1 | 0/0 | 0/0 | 2 | match', lines)
        self.assertIn('  saved order IDs 16435', lines)
        self.assertRaises(ValueError, observed, order=13285, site=('narrow', '3/16'))

    def test_known_horizontal_changes_position_answers(self):
        hidden = observed(x=-E, choice='all', ids=True, limit=0)
        known = observed(x=-E, choice='all', horizontal='known', ids=True)
        self.assertTrue(any(s.endswith('| fail | match') for s in hidden))
        self.assertIn('-0.025 | 0/0 | 0/0 | 0/0 | 0/0 | 0 | separated', known)
        self.assertIn('  saved order IDs none', known)

    def test_singletons_and_wrap_display(self):
        lines = query(*A, A[2], F('.15'), U, ranges=True, measurement='combined', choice='all')
        self.assertIn('{-0.4} | 3/3 | 3/3 | 3/3 | 3/3 | fail | match', lines)
        wrapped = query(*B, B[2], F('.25'), U, F('.35'), measurement='combined')
        self.assertIn('Possible true offsets in µm  {-0.2} ∪ [0.1, 0.2]', wrapped)
        self.assertIn('0.35 | 3/3 | 3/3 | 3/3 | 0/0 | 4 | separated',
                      query(*B, B[2], F('.25'), U, F('.35'), measurement='combined', choice='all'))

    def test_ranges_for_all_three_categories(self):
        lines = query(*A, T, E, ranges=True, ids=True, measurement='combined')
        self.assertEqual([s for s in lines if s in DIRECTIONS], list(DIRECTIONS))
        self.assertIn('{-0.175} | 3/3 | 0/0 | 0/0 | 0/0 | 1 | separated', lines)
        self.assertIn('[0.025, 0.075] | 0/0 | 0/0 | 0/0 | 0/0 | 0 | separated', lines)
        self.assertFalse(any('recorded steps' in s for s in lines))

    def test_positions_only_do_not_print_signed_products(self):
        lines = observed(x=0, choice='all', order=13285)
        self.assertTrue(any('order 13285' in s for s in lines))
        self.assertFalse(any('product' in s for s in lines))

    def test_invalid_selection_and_reading(self):
        for opt in (dict(d=None), dict(x=None), dict(x=H), dict(x=0.0), dict(d='zero'),
                    dict(ranges=True), dict(horizontal='unknown'), dict(limit=-1),
                    dict(limit=True), dict(problem='unknown'), dict(measurement='velocity'),
                    dict(choice='four'), dict(order=0), dict(order=True), dict(order=F(22)),
                    dict(order=29851), dict(site=('narrow', .5)), dict(site=('upper', '1/0')),
                    dict(site=('unknown', 0)), dict(site='x'), dict(site=('narrow', '2'))):
            self.assertRaises(ValueError, observed, **opt)
        self.assertRaises(ValueError, query, *B, T, E)

    def test_every_individual_order_and_missing_link(self):
        survivors = {int(i): int(r['geometry']) for r in rows('geometry')
                     for i in r['order_ids'].split()}
        for i, r in orders().items():
            n = survivors.get(i)
            for measurement in ('position', 'combined'):
                present = measurement == 'position' or bool(r['circulation_link'])
                for alignment in ('known', 'hidden'):
                    group = selection(r['problem'], measurement, alignment, None, i)
                    self.assertEqual(group.size, int(present))
                    keep = present and n and (alignment == 'hidden' or n in known())
                    self.assertEqual(group.numbers, (n,) if keep else ())

    def test_repeated_alert_must_not_use_shortcut(self):
        row = ('narrow', '0', '13285', 15, 23, 0, 23)
        self.assertRaises(ArithmeticError, tally, [row, row])

    def cli(self, suffix, *, error=False):
        argv = ['reader', '--bound', '.2', '--band', '.05', '--radius', '.025', *suffix.split()]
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

    def test_decimal_and_fraction_cli_agree(self):
        args = '--a=-1/1000 --b .001 --direction unresolved --reading 1/40 --limit 0'
        self.assertEqual(self.cli(args), observed(limit=0))
        self.assertEqual(self.cli('--exact=-1/4 --ranges'),
                         query(F('-.25'), F('-.25'), B[2], T, E, ranges=True))

    def test_cli_errors(self):
        for args in ('--ranges', '--exact 0 --reading 0', '--exact 0 --ranges --reading 0',
                     '--exact 0 --a 0 --ranges', '--exact 0 --ranges --limit 1',
                     '--exact 0 --direction negative --reading .4', '--exact 1/0 --ranges'):
            self.cli(args, error=True)


if __name__ == '__main__':
    unittest.main()
