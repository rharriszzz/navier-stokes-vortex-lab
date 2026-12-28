"""R426. Exact decisions, calibration boundaries, constructions and the public reader."""
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
import unittest
from unittest.mock import patch

from physics_first.ring_exact_lag import possible as fixed
from physics_first.ring_exact_lag_regions import Band
from physics_first.ring_intervals import possible as hidden
from physics_first.ring_lag_arc import (COUNTS, D, H, MODES, OffsetPair, Onset, bands, onset,
                                        paths, possible, wrap)
from physics_first.ring_lag_arc_query import main, query
from physics_first.ring_lag_arc_regions import limits, segments
from tests.test_ring_gaps import E, PAIRS, TINY, W

NARROW = PAIRS[1425]
C = F(3, 10)


def narrow(x, r, key='two', mode='arc', a=-E, b=E):
    return possible(NARROW, a, b, x, r, key, mode)


def counts(*p, **options):
    return tuple(line.split()[-1] for line in query(*p, mode='compare', **options)[-3:])


class ExactInput(unittest.TestCase):
    def test_invalid_numbers(self):
        for args in ((E, 0, 0, 0), (-H-TINY, 0, 0, 0), (0, H+TINY, 0, 0),
                     (0, 0, H, 0), (0, 0, -H-TINY, 0), (0, 0, 0, -TINY), (0, 0, 0, H+TINY)):
            with self.assertRaises(ValueError):
                possible(NARROW, *args)
        for invalid, where in product((False, .0, '0', None), range(4)):
            args = [0, 0, 0, 0]
            args[where] = invalid
            with self.assertRaises(ValueError):
                possible(NARROW, *args)

    def test_invalid_settings(self):
        for args in (('facing',), ('all', 'offset'), ('two', 'union', 'both')):
            with self.assertRaises(ValueError):
                narrow(0, E, *args)
        with self.assertRaises(ValueError):
            segments(1, 0, 0, 'all')
        limits(1425, NARROW, 0, 0, 0)
        for invalid in (False, 0.0):
            with self.assertRaises(ValueError):
                limits(1425, NARROW, 0, 0, invalid)

    def test_inactive_orders(self):
        for pair, mode_x in (((0, 23, 23, 0), 'hidden'), (PAIRS[481], 'known'), (PAIRS[1577], 'known')):
            for key in COUNTS:
                self.assertIsNone(onset(pair, -H, H, 0, key, horizontal=mode_x))
                self.assertIsNone(possible(pair, -H, H, 0, H, key, horizontal=mode_x))
                self.assertEqual(bands(pair, -H, H, H, key, horizontal=mode_x), ())

    def test_wrap_both_raw_half_steps(self):
        for k in range(-2, 3):
            self.assertEqual(wrap(k*D), 0)
            self.assertEqual(wrap(k*D+H), -H)
            self.assertEqual(wrap(k*D-H-TINY), H-TINY)
            self.assertEqual(wrap(k*D-H+TINY), -H+TINY)

    def test_closed_arc_open_intervals(self):
        pair = OffsetPair(E, -E, (-W, -E), (E, W))
        self.assertFalse(pair.shared)
        self.assertEqual(pair.score(0), E)
        self.assertEqual(pair.score(E), 2*E)
        with self.assertRaises(ArithmeticError):
            pair.lags(0, E)
        self.assertEqual(pair.lags(0, E+2*TINY), (-E-TINY, E+TINY))
        overlap = OffsetPair(-E, E, (-W, E), (-E, W))
        self.assertTrue(overlap.shared)
        self.assertEqual(overlap.lags(0, 0), (0, 0))
        self.assertEqual(overlap.lags(H, H), (E/2, E/2))

    def test_onset_equality(self):
        for r in (E, 0):
            opening = Onset(r, False)
            self.assertFalse(opening.admits(r))
            self.assertTrue(opening.admits(r+TINY))
            self.assertEqual(str(opening), f'>{r}')
        self.assertTrue(Onset(0, True).admits(0))

    def test_dominance_preserves_order(self):
        for pair, (a, b) in product(PAIRS.values(), ((-H, H), (-E, E), (-C, -C))):
            for entries in paths(pair, a, b).values():
                for first, second in zip(entries, entries[1:]):
                    self.assertLess(first.lower, second.lower)
                    self.assertLess(first.upper, second.upper)
                for t in entries:
                    self.assertLess(t.lower-t.upper, D)


class Decisions(unittest.TestCase):
    def test_exact_offsets_agree_with_fixed_lag(self):
        for pair, key, x in product(PAIRS.values(), COUNTS,
                                    (-H, -W, -E/2, 0, E, W, W+TINY, W+E, C, H-E, H-TINY)):
            expected = bool(fixed(pair, D, -E, E, x, key))
            for mode in MODES:
                item = possible(pair, -E, E, x, 0, key, mode)
                self.assertEqual(bool(item), expected)
                if item:
                    self.assertEqual((item.a.lag, item.b.lag), (x, x))

    def test_full_circle_and_centered_arc(self):
        for pair, key, (a, b) in product(PAIRS.values(), COUNTS, ((-H, H), (-E, E), (-C, -C))):
            for v in (0, E, W, W+TINY, H):
                self.assertEqual(bool(hidden(pair, D, a, b, v, key)),
                                 bool(possible(pair, a, b, 0, v, key)))
            for x in (-H, -TINY, W, H-TINY):
                self.assertEqual(bool(possible(pair, a, b, x, H, key)),
                                 bool(hidden(pair, D, a, b, H, key)))

    def test_no_shift_or_exact_alignment(self):
        for pair, key in product(PAIRS.values(), COUNTS):
            self.assertIsNone(possible(pair, 0, 0, -H, H, key))
            self.assertIsNone(possible(pair, -H, H, 0, 0, key))
            self.assertEqual(bands(pair, 0, 0, H, key), ())

    def test_worked_signed_bands(self):
        for e, key in product((TINY, E, W/2), ('two', 'all')):
            self.assertEqual(bands(NARROW, -e, e, 0, key), (
                Band(-H, -W, True), Band(W, W+e), Band(H-e, H)))
            self.assertEqual(segments(1425, -e, e, key), ((0, 0),))
        self.assertEqual(bands(NARROW, -E, E, E), (
            Band(-H, E-W, True), Band(-E, E), Band(W-E, W+2*E), Band(H-2*E, H)))
        self.assertEqual(bands(NARROW, -E, E, H), (Band(-H, H, True),))

    def test_exact_without_positive_margin(self):
        for x, toward in ((W+E, -1), (H-E, 1)):
            self.assertIsNone(narrow(x, 0))
            self.assertIsNone(narrow(x, H, mode='exact'))
            self.assertEqual(onset(NARROW, -E, E, x), (0, False))
            self.assertEqual(limits(1425, NARROW, -E, E, x).strict(), None)
            for r in (TINY, E):
                item = narrow(x, r, 'all')
                self.assertEqual((item.a.lag, item.b.lag), (x+toward*r/2,)*2)
                self.assertTrue(item.a.shift > 0 > item.b.shift)

    def test_center_of_closed_interval(self):
        r = W/2-E
        for key in ('two', 'all'):
            self.assertEqual(onset(NARROW, -E, E, C, key), (r, False))
            self.assertIsNone(narrow(C, r, key))
            self.assertIsNotNone(narrow(C, r+TINY, key, 'union'))
        for x in (-W/2, W/2):
            self.assertIsNone(narrow(x, W/2))
            self.assertIsNotNone(narrow(x, W/2+TINY, 'all'))

    def test_single_remaining_point(self):
        for key in ('two', 'all'):
            self.assertIsNone(narrow(C, 0, key, a=-W/2, b=W/2))
            for x, r in ((C-TINY, 0), (C+TINY, 0), (C, TINY)):
                self.assertIsNotNone(narrow(x, r, key, a=-W/2, b=W/2))
            self.assertIsNotNone(narrow(C, 0, key, a=-W/2-TINY, b=W/2))

    def test_zero_crossing_is_strict(self):
        for x in (-E, 0, E):
            for key in ('two', 'all'):
                info = limits(1425, NARROW, -E, E, x, key)
                self.assertEqual(info.strict(), (abs(x), W-abs(x)))
                self.assertIsNone(narrow(x, abs(x), key))
                item = narrow(x, abs(x)+TINY, key)
                self.assertTrue(item.a.lag*item.b.lag < 0)
                self.assertIsNone(narrow(x, W-abs(x), key, 'union'))
                self.assertIsNotNone(narrow(x, W-abs(x)+TINY, key, 'union'))

    def test_no_counts_can_still_require_two_offsets(self):
        self.assertEqual(segments(1425, -E, E, 'none'), ((E-W, -E),))
        x, r = -W/2, W/2-E
        self.assertIsNone(narrow(x, r, 'none'))
        self.assertIsNotNone(narrow(x, r+TINY, 'none'))
        self.assertIsNone(narrow(x, W/2, 'none', 'union'))
        self.assertIsNone(narrow(x, W/2, 'lower'))

    def test_both_half_steps(self):
        item = narrow(-H, 0, 'all')
        self.assertEqual((item.a.lag, item.b.lag), (-H, -H))
        self.assertEqual((item.a.far-item.a.facing, item.b.far-item.b.facing), (H, -H))
        self.assertEqual(onset(NARROW, -E, E, -H, 'all'), (0, True))

    def test_no_shared_offset_anywhere(self):
        self.assertEqual(bands(NARROW, -C, -C, H, 'all', 'union'), ())
        self.assertEqual(segments(1425, -C, -C, 'all'),
                         ((-C, -C), (-W, -W/2), (0, 0), (W/2, W), (C, C)))
        info = limits(1425, NARROW, -C, -C, -C, 'all')
        self.assertIsNone(info.union)
        self.assertEqual(info.strict(), (0, H))
        self.assertIsNone(narrow(-C, 0, 'none', a=-C, b=-C))
        for r in (E, TINY):
            item = narrow(-C, r, 'all', a=-C, b=-C)
            self.assertEqual((item.a.shift, item.b.shift), (-C, -C))
            self.assertEqual((item.a.lag, item.b.lag), (-C+r/2, -C-r/2))

    def test_crossing_a_segment_and_a_point(self):
        # Negative arc must cross a nonzero segment. Positive arc must pass +0.3.
        for x in (-F('.15'), F('.25')):
            r = F('.05')
            self.assertEqual(onset(NARROW, -C, -C, x, 'all'), (r, False))
            self.assertIsNone(narrow(x, r, 'all', a=-C, b=-C))
            item = narrow(x, r+TINY, 'all', a=-C, b=-C)
            self.assertNotEqual(item.a.lag, item.b.lag)
            self.assertTrue(item.a.lag*item.b.lag > 0)

    def test_strict_crossing_across_wrap(self):
        self.assertEqual(onset(NARROW, -C, -C, -H, 'all'), (W/2, False))
        self.assertIsNone(narrow(-H, W/2, 'all', a=-C, b=-C))
        item = narrow(-H, W/2+TINY, 'all', a=-C, b=-C)
        self.assertTrue(any(t.lag > 0 for t in (item.a, item.b)))
        self.assertTrue(all(abs(wrap(t.lag+H)) <= W/2+TINY for t in (item.a, item.b)))

    def test_hidden_horizontal_alignment(self):
        for pair in (PAIRS[481], PAIRS[1577]):
            self.assertIsNone(possible(pair, -E, E, -W/2, W/2-E, 'all'))
            self.assertIsNotNone(possible(pair, -E, E, -W/2, W/2-E+TINY, 'all'))
            self.assertIsNone(possible(pair, -E, E, -W/2, H, 'all', horizontal='known'))

    def test_asymmetric_report(self):
        a, b = F('-.02'), F('.04')
        for n, lower, upper in ((1425, W-a, H-b), (177, W+b, H+a)):
            for key in ('two', 'all'):
                self.assertEqual(bands(PAIRS[n], a, b, 0, key), (
                    Band(-H, -W, True), Band(W, lower), Band(upper, H)))
                r = (upper-lower)/2
                self.assertEqual(onset(PAIRS[n], a, b, (lower+upper)/2, key), (r, False))


class Reader(unittest.TestCase):
    def test_omitted_or_inconsistent_arguments(self):
        for options in ({}, {'mode': 'near'}, {'mode': 'segments', 'ell': 0},
                        {'mode': 'onsets'}, {'mode': 'radii', 'ell': 0, 'eta': 0},
                        {'mode': 'bands', 'ell': 0}, {'ell': 0}, {'eta': 0},
                        {'mode': 'segments', 'order': 0}, {'mode': 'segments', 'order': True}):
            with self.assertRaises(ValueError):
                query(-E, E, **options)
        for extra in ({'problem': 'all'}, {'measurement': 'moves'}, {'horizontal': 'x'},
                      {'site': (0, '1')}, {'site': ('lower', 0.)}, {'site': ('lower', 1)},
                      {'site': []}, {'order': '13285'}, {'limit': -1}, {'limit': False}):
            with self.assertRaises(ValueError):
                query(-E, E, 0, E, **extra)

    def test_signed_examples(self):
        lines = query(-C, -C, -C, E, 'all', measurement='combined', limit=3)
        self.assertIn('arc    orders 3    comparisons 3    disjoint 3', lines)
        self.assertEqual(sum('λ -599/2000' in s for s in lines), 3)
        self.assertEqual(sum('λ -601/2000' in s for s in lines), 3)
        self.assertEqual(sum('saved counts (1, 1, 1, 2)' in s for s in lines), 6)
        self.assertEqual(sum('link 76' in s for s in lines), 4)
        self.assertEqual(sum('link 69' in s for s in lines), 2)
        self.assertIn('    link 76    product 1/2    facing -0.000636770025    far -0.000280286887', lines)

    def test_map_and_order(self):
        for args in (dict(order=13285), dict(site=['narrow', '0']), dict(site=('narrow', F(3, 16)))):
            lines = query(-E, E, -H, 0, measurement='combined', **args)
            self.assertIn('arc    orders 1    comparisons 1    disjoint 1', lines)
            self.assertEqual(sum('λ -2/5' in s for s in lines), 2)
        with self.assertRaises(ValueError):
            query(-E, E, 0, 0, order=13285, site=('lower', 0))

    def test_missing_link_and_position_only(self):
        for p in ('pairs', 'original'):
            lines = query(-E, E, 0, E, mode='compare', site=('upper', 0), problem=p, measurement='combined')
            self.assertEqual(lines[-1], 'No signed circulation link on this map.')
        self.assertEqual(query(-E, E, 0, E, measurement='combined', order=1425),
                         ['No signed circulation link for order 1425.'])
        self.assertEqual(query(-E, E, 0, E, order=1425, limit=0)[-1],
                         'arc    orders 1    comparisons 1    disjoint 1')

    def test_excluded_and_original(self):
        for extra in (dict(order=1), dict(order=481, horizontal='known'), dict(problem='original')):
            lines = query(-E, E, -H, H, limit=0, **extra)
            self.assertIn('orders 0    comparisons 0    disjoint 0', lines[-1])
            self.assertEqual(query(-E, E, mode='segments', **extra)[-1],
                             'No match at any offset or radius.')
        self.assertEqual(counts(-H, H, 0, H, problem='original', measurement='combined'), ('0',)*3)

    def test_all_counts(self):
        for p, expected in (
            ((-E, E, W+E, E), ('2', 'fail', 'fail')), ((-E, E, 0, E), ('0', '2', 'fail')),
            ((-E, E, E, E), ('1', '2', '2')), ((-E, E, C, W/2-E), ('2',)*3),
            ((-C, -C, -C, TINY), ('0', '2', 'fail')), ((-C, -C, -H, W/2), ('0', '1', '1')),
            ((-C, -C, W+W/4, W/4+E), ('4', '4', 'fail')),
        ):
            for x in ('known', 'hidden'):
                self.assertEqual(counts(*p, measurement='combined', horizontal=x), expected)
        self.assertEqual(counts(-E, E, -W/2, W/2-E), ('4',)*3)
        self.assertEqual(counts(-E, E, -W/2, W/2-E+TINY, horizontal='known'), ('0', '0', '2'))

    def test_radius_partition(self):
        lines = query(-E, E, 0, mode='radii', measurement='combined')
        self.assertEqual([s for s in lines if s.startswith('η ')], ['η {0}', 'η (0, 1/5]', 'η (1/5, 2/5]'])
        self.assertEqual([s.split()[-1] for s in lines if s.startswith('union ')], ['0', '2', 'fail'])
        self.assertEqual([s.split()[-1] for s in lines if s.startswith('arc ')], ['0', 'fail', 'fail'])

    def test_strict_difference_display(self):
        self.assertEqual(query(-E, E, 0, mode='onsets', measurement='combined')[-1],
                         '  union >1/5    arc >0    arc only (0, 1/5]')
        self.assertEqual(query(-C, -C, -C, mode='onsets', choice='all', order=13285)[-1],
                         '  union never    arc >0    arc only (0, 2/5]')
        self.assertEqual(query(-E, E, -H, mode='onsets', order=13285)[-1],
                         '  union ≥0    arc ≥0    arc only none')

    def test_geometry_displays(self):
        self.assertEqual(query(-E, E, order=13285, mode='segments')[-2:],
                         ['  exact [-2/5,-1/5) (1/5,201/1000) (399/1000,2/5)', '  cross [0,0]'])
        lines = query(-E, E, eta=E, mode='bands', measurement='combined')
        self.assertIn('geometry 1425    comparisons 3', lines)
        self.assertIn('(-1/1000,1/1000)', lines[-1])
        self.assertNotIn('(-1/1000,1/1000)', lines[-2])

    def test_cli(self):
        for args in ('--a=-.001 --b .001 --offset .201 --radius .001 --compare',
                     '--exact=-3/10 --offset=-.3 --measurement combined --radii',
                     '--a=-1/1000 --b 1/1000 --counts all --bands --radius 0',
                     '--exact 0 --offset=-2/5 --radius=.4 --mode union --limit 0',
                     '--exact 0 --offset 0 --onsets', '--exact 0 --segments'):
            out = StringIO()
            with patch('sys.argv', ['reader', *args.split()]), redirect_stdout(out):
                main()
            self.assertIn('spacing 0.8 µm', out.getvalue())
        for args in ('--a=0 --segments', '--exact=0 --b=0 --segments', '--exact 0 --offset=.4 --radius=0',
                     '--exact 0 --onsets --offset=1/0', '--exact=0 --offset=0 --radius=-.01',
                     '--exact=0 --offset=0 --radius=0 --compare --counts all',
                     '--exact=0 --bands --radius=0 --segments', '--exact=0 --offset=0 --radius=.41'):
            with patch('sys.argv', ['reader', *args.split()]), redirect_stderr(StringIO()), \
                    self.assertRaises(SystemExit) as exc:
                main()
            self.assertEqual(exc.exception.code, 2)
