"""R424. Regression tests for signed alignment, threshold contacts and the public reader."""
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
import unittest
from unittest.mock import patch

from physics_first import ring_intervals as prior
from physics_first.ring_coupling import read
from physics_first.ring_lag_sign import ANSWERS, COUNTS, SIGNS, branches, placements, possible
from physics_first.ring_lag_sign_query import condition, main, query
from physics_first.ring_lag_sign_regions import (RULES, TESTS, minimum, profile, reflect,
                                                 separation, slice_at)
from physics_first.ring_signs import sign
from tests.test_ring_gaps import D, E, PAIRS, TINY, W

H = D/2
NARROW = PAIRS[1425]
ALL = tuple(PAIRS)
KNOWN = (22, 177, 1425, 1893, 2205)
SIGNED = (1425,)


def hits(a, b, lag=E, choice='two', sy='reported', d=D, horizontal='hidden'):
    return {n for n, pair in PAIRS.items() if possible(pair, d, a, b, lag, choice, horizontal, sy)}


class Construction(unittest.TestCase):
    def test_validation(self):
        for args in ((0, 0, 0, 0), (2, 0, 0, 0), (.8, 0, 0, E), (D, E, 0, E),
                     (D, -H-TINY, 0, 0), (D, 0, H+TINY, E), (D, 0, 0, -E),
                     (D, 0, 0, H+TINY), (D, 0, 0, .01), (D, 0., 0, E),
                     (D, 0, False, E), (D, 0, 0, E, 'upper'), (D, 0, 0, E, 'all', 'other'),
                     (D, 0, 0, 0, 'all', 'hidden', 'either')):
            with self.assertRaises(ValueError, msg=args):
                possible(NARROW, *args)

    def test_inactive_spacings_and_movements(self):
        for d, key, sy in product((TINY, F(1,2), F(2,3), F(1)), COUNTS, SIGNS):
            self.assertFalse(hits(-d/2, d/2, d/2, key, sy, d))
        self.assertIsNone(possible((0, 23, 23, 0), D, -H, H, H))

    def test_zero_band_and_exact_centers(self):
        for key, sy in product(COUNTS, SIGNS):
            self.assertFalse(hits(-H, H, 0, key, sy))
            self.assertFalse(hits(0, 0, H, key, sy))
            self.assertFalse(hits(-H, H, H, key, 'zero'))
        for sy in ('negative', 'positive'):
            self.assertFalse(placements(D, F(0), 'AA', sy))
        self.assertTrue(placements(D, F(0), 'AA', 'zero'))

    def test_hidden_matches_r423(self):
        for a, b, v in ((-E, E, E), (W-E, W+E, E), (-H, H, H), (W, H, W), (-H, -H, W)):
            for pair, key in product(PAIRS.values(), COUNTS):
                self.assertEqual(possible(pair, D, a, b, v, key, lag_sign='hidden'),
                                 prior.possible(pair, D, a, b, v, key))

    def test_upper_bounds_use_correct_end_of_lag_band(self):
        # At a fixed negative shift a q-p lower bound restricts t-i-s.
        # Interchanging the two band ends would reject this hidden construction.
        s = F(-3,10)
        self.assertEqual(hits(s, s, E, 'all', 'hidden'), {1425, 1577})
        self.assertEqual(hits(s, s, E, 'all', 'negative'), {1577})
        self.assertFalse(hits(s, s, E, 'all', 'positive'))
        self.assertEqual(hits(-E, E, E, 'all', 'hidden'), {177, 481, 1425, 1577})

    def test_no_union_before_matching_signs(self):
        item = possible(NARROW, D, -E, E, E, 'all', lag_sign='hidden')
        self.assertNotEqual(sign(item.a.lag), sign(item.b.lag))
        for sy in (*ANSWERS, 'reported'):
            self.assertIsNone(possible(NARROW, D, -E, E, E, 'all', lag_sign=sy))

    def test_relative_direction_is_not_a_fixed_value(self):
        item = possible(NARROW, D, -E, E, E, 'lower', lag_sign='positive')
        self.assertTrue(0 < item.a.lag <= E and 0 < item.b.lag <= E)
        self.assertNotEqual(item.a.lag, item.b.lag)
        self.assertTrue(item.a.shift > 0 > item.b.shift)
        self.assertIsNone(possible(NARROW, D, -E, E, E, 'two', lag_sign='positive'))

    def test_saved_counts_and_reversal(self):
        for sy in ('negative', 'positive'):
            cells, a, b = possible(NARROW, D, -E, E, W+E, 'all', lag_sign=sy)
            observations = []
            for cell, layout, (i, j) in zip(cells, (a, b), ((15, 23), (0, 23)), strict=True):
                self.assertEqual(sign(layout.lag), sy)
                self.assertEqual((layout.far-layout.facing+H) % D-H, layout.lag)
                r = read(i, j, D, cell, layout)
                self.assertEqual(prior.saved(r, 'all', True), prior.saved(read(j, i, D, cell, layout), 'all'))
                observations.append(prior.saved(r, 'all'))
            self.assertEqual(observations[0], observations[1])
            self.assertEqual(observations[0][:2], ((0, 2, 0, -1), (-1, 0)))

    def test_one_count_can_hide_a_difference(self):
        cells, a, b = possible(NARROW, D, -E, E, E, 'lower', lag_sign='positive')
        r, s = read(15, 23, D, cells[0], a), read(0, 23, D, cells[1], b)
        self.assertEqual(prior.saved(r, 'lower'), prior.saved(s, 'lower'))
        self.assertEqual((r.gaps[0], s.gaps[0]), (2, 2))
        self.assertEqual((r.gaps[3], s.gaps[3]), (1, 2))

    def test_order_and_dominance(self):
        for pair, sy in product(PAIRS.values(), ('hidden', *ANSWERS)):
            for options in branches(pair, D, W+E, sy).values():
                for i, earlier in enumerate(options):
                    for later in options[i+1:]:
                        self.assertLess(earlier.min_b, later.min_b)
                        self.assertLess(earlier.max_a, later.max_a)
        paths = branches(NARROW, D, E, 'positive')['lower']
        active = [p for p in paths if p.admits(-E, E)]
        self.assertTrue(active)
        for path in active:
            self.assertGreaterEqual(path.min_b, path.max_a)
            with self.assertRaises(ValueError):
                path.first.realize(D, F(0), F(0))

    def test_arbitrarily_small_crossings(self):
        for d in (F(2,3)+TINY, F(7,10), D, F(1)-TINY):
            w, e = 1-d, TINY/10
            self.assertEqual(hits(-e, e, e, 'lower', 'positive', d), {177, 481, 1425, 1577})
            self.assertEqual(hits(-e, e, w, 'two', 'reported', d), {481, 1577})
            for sy in ('negative', 'positive'):
                self.assertIn(1425, hits(-e, e, w+e, 'all', sy, d))

    def test_exact_and_near_half_steps(self):
        for s in (-H, H):
            self.assertFalse(hits(s, s, H, 'all'))
        self.assertEqual(hits(-H, -H+TINY, E, 'all'), {1577})
        self.assertEqual(hits(H-TINY, H, E, 'all'), {481})

    def test_cross_or_touch_three_cuts(self):
        for t in (-W, 0, W):
            self.assertIn(1425, hits(t-E, t+E, W+E, 'all'))
            self.assertNotIn(1425, hits(t-E, t+E, W, 'all'))
        for a, b in ((-E, 0), (0, E), (-W, 0), (0, W)):
            self.assertFalse(hits(a, b, H))
        self.assertFalse(hits(W, W+E, H, 'all', horizontal='known') & {1425})

    def test_both_directions_and_horizontal_alignment(self):
        self.assertEqual(hits(-E, E), {481, 1577})
        self.assertFalse(hits(-E, E, horizontal='known'))
        self.assertEqual(hits(-E, E, W+E, horizontal='known'), {177, 1425})
        self.assertFalse(hits(-E, E, E, 'two', 'positive'))
        self.assertEqual(hits(-E, E, E, 'all', 'negative'), {481, 1577})


class Rules(unittest.TestCase):
    def test_extra_planes_symmetric(self):
        self.assertEqual((len(RULES), len(TESTS)), (140, 21))
        for rule in RULES.values():
            self.assertEqual(reflect(reflect(rule)), rule)
        self.assertEqual(reflect((('ν > a', 'b+ν > w'),)), (('b > -ν', 'ν-a > w'),))

    def test_contacts_of_new_tests(self):
        e = W/4
        self.assertFalse(hits(-e, e, W-e, 'none', 'negative', horizontal='known'))
        self.assertEqual(hits(-e, e, W-e+TINY, 'none', 'negative', horizontal='known'), {177, 1425})
        d, a, b = F(9,10), F(3,10), F(7,20)
        for lo, hi, n in ((a, b, 22), (-b, -a, 1893)):
            self.assertNotIn(n, hits(lo, hi, a, 'all', 'positive', d))
            self.assertIn(n, hits(lo, hi, a+TINY, 'all', 'positive', d))

    def test_all_counts_limit_under_either_answer(self):
        for group in (SIGNED, KNOWN):
            self.assertEqual(separation(D, W, group, 'all', 'reported'), ((-H, H),))
            self.assertEqual(separation(D, W, group, 'two', 'reported'), ((-W, W),))
            for key in COUNTS:
                self.assertEqual(separation(D, W+TINY, group, key, 'reported'),
                                 separation(D, W+TINY, group, key, 'hidden'))

    def test_ranges_preserve_overlaps_and_singletons(self):
        self.assertEqual(separation(D, E, ALL, 'all', 'reported'),
                         ((-H, -H), (-W, 0), (0, W), (H, H)))
        d = F(7,10)
        self.assertEqual(separation(d, d/2, SIGNED, 'all', 'reported'),
                         ((-d/2, F(-1,10)), (F(-3,10), 0), (0, F(3,10)), (F(3,10), d/2)))
        self.assertEqual(separation(D, E, ALL, 'none', 'reported'), ((0,0),))

    def test_reported_versus_actual_direction(self):
        for numbers, minimums in ((ALL, (None, None, None, 0, 2)),
                                  (KNOWN, (None, 2, 0, 0, 2)), (SIGNED, (None, 2, 0, 0, 2))):
            self.assertEqual(tuple(minimum(numbers, profile(D, -E, E, E), s) for s in SIGNS), minimums)
        short = profile(F(7,10), F(1,5), F(1,4), E)
        self.assertEqual(minimum(ALL, short, 'negative'), 1)
        self.assertEqual(minimum(ALL, short, 'reported'), 2)

    def test_inactive_and_zero(self):
        for d, v in ((F(1,2), E), (D, F(0)), (F(1), F(1,2))):
            for key, sy in product(COUNTS, SIGNS):
                self.assertEqual(separation(d, v, ALL, key, sy), ((-d/2, d/2),))
        self.assertEqual(separation(D, H, ALL, 'none', 'zero'), ((-H, H),))

    def test_slices_keep_both_contacts(self):
        cuts = {lo for lo, hi, _ in slice_at(D, -E, E, None) if lo == hi}
        self.assertTrue({F(0), W-E, W, H} <= cuts)
        with self.assertRaises(ValueError):
            slice_at(D, None, None, E)
        with self.assertRaises(ValueError):
            slice_at(D, -E, E, E)

    def test_numeric_rule_simplification(self):
        self.assertEqual(condition(RULES[1425, 'two', 'zero'], D), '')
        self.assertIn('ν-a > 1/5', condition(RULES[1425, 'none', 'negative'], D))
        self.assertIn('b+ν > 1/5', condition(RULES[177, 'none', 'negative'], D))
        self.assertEqual(condition(RULES[22, 'all', 'positive'], D), '')


class Reader(unittest.TestCase):
    def test_compare_union_and_disjoint(self):
        lines = query(D, -E, E, E, 'compare')
        expected = {'negative': ['20/20']*4+['fail'], 'positive': ['36/30']*2+['0/0']*2+['2'],
                    'reported': ['36/30']*2+['20/20']*2+['fail'], 'zero': ['0/0']*4+['0'],
                    'hidden': ['36/30']*4+['fail']}
        self.assertEqual({r.split()[0]: r.split()[1:] for r in lines[7:-1]}, expected)

    def test_ranges_for_fixed_bound(self):
        self.assertIn('[-1/5, 1/5]', query(D, lag=W, horizontal='known'))
        self.assertIn('[-2/5, 2/5]', query(D, lag=W, choice='all', measurement='combined'))
        self.assertIn('Keep the ranges separate', query(D, lag=E, choice='all')[-1])

    def test_consistent_known_sign(self):
        lines = query(D, -E, E, W+E, 'all', 'positive', site=('narrow', '0'), order=13285,
                      measurement='combined')
        self.assertIn('comparisons 1', lines[3])
        self.assertEqual(lines[6], lines[8])
        self.assertIn('product 1/1', lines[-2])
        self.assertIn('product 1/2', lines[-1])
        self.assertIn('Common answer · negative', query(D, -E, E, W+E, 'all', order=13285))

    def test_original_and_missing_links(self):
        self.assertIn('orders 0    comparisons 0', query(D, -H, H, H, problem='original')[-1])
        self.assertEqual(query(D, -E, E, E, order=22, measurement='combined'),
                         ['No signed circulation link for order 22.'])
        self.assertIn('No signed circulation link on this map.',
                      query(D, -E, E, E, measurement='combined', site=('upper', '.5')))

    def test_explicit_zero_and_impossible_sign(self):
        self.assertIn('impossible', query(D, -E, E, 0, lag_sign='negative')[-1])
        self.assertIn('orders 0', query(D, -E, E, H, lag_sign='zero')[-1])
        lines = query(D, -E, E, lag_sign='positive')
        self.assertIn('ν {0}    impossible with this sign', lines)
        self.assertIn('ν {1/5}    orders 0    comparisons 0    disjoint 0', lines)

    def test_no_examples(self):
        self.assertEqual(len(query(D, -E, E, E, limit=0)), 4)
        self.assertIn('No conflict', query(D, lag_sign='zero')[-1])
        self.assertIn('ν > 1/5', '\n'.join(query(D, measurement='combined')))

    def test_invalid_selection(self):
        for kwargs in ({'a': 0}, {'b': 0}, {'choice': 'compare'}, {'limit': -1},
                       {'site': 'upper'}, {'site': ('narrow', .5)}, {'site': ('absent', 0)},
                       {'order': -1}, {'order': True}, {'measurement': 'circulation'},
                       {'problem': 'other'}, {'lag_sign': 'any'}, {'lag': H+E}):
            with self.assertRaises(ValueError, msg=kwargs):
                query(D, **kwargs)

    def test_cli_exact_shift(self):
        args = ['query', '--increment', '.8', '--lag-bound', '.001', '--exact=-3/10', '--compare',
                '--measurement', 'combined']
        result = StringIO()
        with patch('sys.argv', args), redirect_stdout(result):
            main()
        row, = [r for r in result.getvalue().splitlines() if r.startswith('reported')]
        self.assertEqual(row.split()[1:], ['3/3', '3/3', '3/3', '0/0', '4'])

    def test_cli_rejects_contradictory_requests(self):
        for opts in (['--compare', '--lag-sign', 'positive'], ['--a', '0', '--exact', '0'],
                     ['--exact', '1/0'], ['--a', '.1'], ['--lag-sign', 'both']):
            with patch('sys.argv', ['query', '--increment', '.8', *opts]), redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as exc:
                    main()
                self.assertEqual(exc.exception.code, 2)
