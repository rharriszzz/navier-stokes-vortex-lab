"""R425. Boundary regressions and exact-offset reader."""
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
import unittest
from unittest.mock import patch

from physics_first.ring_exact_lag import COUNTS, Placement, branches, possible
from physics_first.ring_exact_lag_query import bounds, main, query
from physics_first.ring_exact_lag_regions import (Band, bands, limits, match, merge, minimum,
                                                  separation)
from tests.test_ring_gaps import D, E, PAIRS, TINY, W

HALF = D/2
NARROW = PAIRS[1425]


def hits(a, b, lag, choice='two', horizontal='hidden', d=D):
    return {n for n, pair in PAIRS.items() if possible(pair, d, a, b, lag, choice, horizontal)}


class PlacementChecks(unittest.TestCase):
    def test_exact_input(self):
        for args in ((0, 0, 0, 0), (2, 0, 0, 0), (.8, 0, 0, E), (D, E, 0, E),
                     (D, -HALF-TINY, 0, 0), (D, 0, HALF+TINY, 0), (D, 0, 0, -HALF-TINY),
                     (D, 0, 0, HALF), (D, 0, 0, .01), (D, 0., 0, E), (D, 0, True, 0),
                     (D, 0, 0, False), (D, 0, 0, E, 'far'), (D, 0, 0, E, 'all', 'both')):
            with self.assertRaises(ValueError, msg=args):
                possible(NARROW, *args)
        match(1425, NARROW, D, 0, 0, 0, 0, 'none')
        for lag, bound in ((False, 0), (0, 0.), (0, False), (E, 0), (-E, -E), (-E, HALF+TINY)):
            with self.assertRaises(ValueError):
                match(1425, NARROW, D, 0, 0, lag, bound, 'none')

    def test_inactive_spacings_and_movements(self):
        for d, key in product((TINY, F(1, 2), F(2, 3), F(1)), COUNTS):
            self.assertFalse(hits(-d/2, d/2, -d/2, key, d=d))
            self.assertEqual(separation(PAIRS.values(), d, -d/2, key), ((-d/2, d/2),))
            self.assertEqual(bands(NARROW, d, -d/2, d/2, key), ())
        self.assertIsNone(possible((0, 23, 23, 0), D, -HALF, HALF, E))

    def test_zero_calibrations(self):
        for d, key in product((F('.7'), D, F('.9'), 1-TINY), COUNTS):
            self.assertFalse(hits(-d/2, d/2, 0, key, d=d))
            self.assertFalse(hits(0, 0, -d/2, key, d=d))
            for n, pair in PAIRS.items():
                self.assertEqual(limits(n, pair, d, -d/2, d/2, key, 'zero'), (d/2, d/2))
                self.assertEqual(bands(pair, d, 0, 0, key), ())

    def test_shift_requires_positive_overlap(self):
        cell = Placement((-E, E), (0, E), E)
        self.assertEqual(cell.shifts, (-E, 2*E))
        for a, b in ((-2*E, -E), (2*E, 3*E)):
            with self.assertRaises(ValueError):
                cell.realize(D, a, b)
        item = cell.realize(D, E, E)
        self.assertEqual((item.shift, item.lag), (E, E))

    def test_center_reports_can_straddle_disjoint_shift_sets(self):
        paths = branches(NARROW, D, W+E/2)['all']
        self.assertTrue(any(path.max_a <= path.min_b and path.admits(-E, E) for path in paths))
        item = possible(NARROW, D, -E, E, W+E/2, 'all')
        self.assertTrue(item.a.shift > 0 > item.b.shift)
        self.assertIsNone(possible(NARROW, D, -E, 0, W+E/2, 'all'))
        self.assertIsNone(possible(NARROW, D, 0, E, W+E/2, 'all'))

    def test_join_only_overlapping_open_bands(self):
        spans = ((-D, -W), (-W, 0), (-E, W), (W, HALF), (HALF, D))
        self.assertEqual(merge(spans, HALF),
                         (Band(-HALF, -W, True), Band(-W, W), Band(W, HALF)))
        hole = 3*W/2
        options = bands(NARROW, D, -W/2, W/2, 'all')
        self.assertEqual(options, (Band(-HALF, -W, True), Band(W, hole), Band(hole, HALF)))
        self.assertFalse(any(t.contains(hole) for t in options))
        for side in (-1, 1):
            self.assertIsNotNone(possible(NARROW, D, -W/2, W/2, hole+side*TINY, 'all'))

    def test_band_sampling(self):
        span = Band(-HALF, -W, True)
        self.assertTrue(span.contains(-HALF))
        self.assertFalse(span.contains(-W))
        self.assertIsNone(span.sample('negative', W))
        self.assertIsNone(span.sample('positive', HALF))
        self.assertTrue(span.contains(span.sample('negative', W+TINY)))
        self.assertEqual(Band(-E, E).sample('zero', 0), 0)
        for fn in (lambda: span.sample('hidden', HALF),
                   lambda: limits(1425, NARROW, D, -E, E, 'two', 'reported')):
            with self.assertRaises(ValueError):
                fn()


class Decisions(unittest.TestCase):
    def test_combined_bands(self):
        for e, key in product((TINY, E), ('two', 'all')):
            self.assertEqual(bands(NARROW, D, -e, e, key), (
                Band(-HALF, -W, True), Band(W, W+e), Band(HALF-e, HALF)))
            for n in (481, 1577):
                self.assertFalse(bands(PAIRS[n], D, -e, e, key, 'known'))
        for lag in (-HALF, -HALF+TINY, -W-TINY, W+TINY, W+E-TINY, HALF-E+TINY, HALF-TINY):
            self.assertEqual(hits(-E, E, lag, 'all'), {177, 481, 1425, 1577})
        for lag in (-W, 0, W, W+E, HALF-E):
            self.assertFalse(hits(-E, E, lag, 'all', 'known'))

    def test_small_negative_offset_with_hidden_x(self):
        for lag in (-E/2, -TINY, E-W-TINY, -W):
            self.assertEqual(hits(-E, E, lag, 'all'), {481, 1577})
        for lag in (-E, E-W, -W/2):
            self.assertEqual(hits(-E, E, lag), {481, 1577})
            self.assertFalse(hits(-E, E, lag, 'all'))
        self.assertEqual(hits(-E, E, E, 'lower'), {1577})
        self.assertFalse(hits(-E, E, E, 'lower', 'known'))

    def test_one_exact_center_and_both_edges(self):
        s = F(3, 10)
        for u, n in ((-s, 1577), (s, 481)):
            self.assertEqual(bands(PAIRS[n], D, u, u, 'all'), (Band(-W/2, 0),))
            self.assertEqual(hits(u, u, -E/2, 'all'), {n})
            self.assertEqual(hits(u, u, -W/2+TINY, 'all'), {n})
            for lag in (-W/2, E, -HALF):
                self.assertFalse(hits(u, u, lag, 'all'))
            self.assertFalse(hits(u, u, -E/2, 'all', 'known'))
        for u in (-W, W, -HALF, HALF):
            self.assertFalse(hits(u, u, -TINY, 'all'))

    def test_spacing_cutoff(self):
        for d in (D-TINY, D, D+TINY, F('.81'), F('.9'), 1-TINY):
            w, h = 1-d, d/2
            for s in (-h, h):
                for lag in (w, h-w):
                    self.assertIsNone(possible(NARROW, d, s, s, lag, 'all'))
                self.assertEqual(bool(possible(NARROW, d, s, s, h/2, 'all')), d > D)

    def test_agreeing_on_sign_is_weaker(self):
        d = F(7, 10)
        for key in ('two', 'all'):
            self.assertEqual(limits(1425, NARROW, d, -E, E, key, 'negative'), (1-d, d/2))
            items = match(1425, NARROW, d, -E, E, -F('.31'), F('.31'), key)
            self.assertIsNone(items['exact'])
            self.assertIsNone(items['union'])
            self.assertNotEqual(items['sign'].a.lag, items['sign'].b.lag)

    def test_a_different_common_value_is_weaker(self):
        for lag in (W+E, HALF-E):
            items = match(1425, NARROW, D, -E, E, lag, lag, 'all')
            self.assertIsNone(items['exact'])
            self.assertEqual(items['union'].a.lag, items['union'].b.lag)
            self.assertTrue(W < items['union'].a.lag < W+E)
            self.assertTrue(items['sign'])

    def test_strict_onsets(self):
        for key, sy in product(COUNTS, ('negative', 'positive')):
            old, common = limits(1425, NARROW, D, -E, E, key, sy)
            self.assertLessEqual(old, common)
            for label, cut in (('sign', old), ('union', common)):
                for v in (cut, cut+TINY):
                    if 0 < v <= HALF:
                        item = match(1425, NARROW, D, -E, E, v/2 if sy == 'positive' else -v/2, v, key)
                        self.assertEqual(bool(item[label]), v > cut)

    def test_least_and_eligible(self):
        masks = {key: hits(-E, E, -E/2, key) for key in COUNTS}
        self.assertIsNone(minimum(set(PAIRS), masks))
        self.assertEqual(minimum({1425}, masks), 0)
        self.assertEqual(minimum(set(), masks), 0)
        masks = {key: hits(-E, E, E, key) for key in COUNTS}
        self.assertEqual(minimum({1425}, masks), 1)
        self.assertEqual(minimum(set(PAIRS), masks), 2)


class Reader(unittest.TestCase):
    def test_compare(self):
        lines = query(D, -E, E, E, mode='compare', measurement='combined')
        self.assertEqual([s.split() for s in lines[-3:]], [
            ['exact', '3/3', '0/0', '0/0', '0/0', '1'],
            ['union', '3/3', '3/3', '0/0', '0/0', '2'],
            ['sign', '3/3', '3/3', '0/0', '0/0', '2']])
        lines = query(D, -E, E, W+E, mode='compare')
        self.assertEqual(lines[-3].split(), ['exact', '36/30', '36/30', '0/0', '0/0', '2'])
        self.assertEqual(lines[-2].split(), ['union']+['36/30']*4+['fail'])
        self.assertEqual(lines[-1].split(), ['sign']+['36/30']*4+['fail'])

    def test_exact_values_include_the_negative_half_step(self):
        for lag in (-HALF, HALF-E/2):
            lines = query(D, -E, E, lag, choice='all', measurement='combined',
                          order=13285, site=['narrow', '0'])
            self.assertIn('comparisons 1    disjoint 1', lines[4])
            self.assertIn('link 76    product 1/1', lines[-2])
            self.assertIn('link 76    product 1/2', lines[-1])
            self.assertEqual(sum(s.endswith(f'λ {lag}') for s in lines), 2)

    def test_order_limits_and_examples(self):
        for mode in ('sign', 'union', 'exact'):
            lines = query(D, -E, E, W+E/2, choice='all', mode=mode, measurement='combined', limit=2)
            self.assertEqual(sum('mm    order' in s for s in lines), 2)
            self.assertTrue(any('order 13285' in s for s in lines))
            self.assertTrue(any('order 16435' in s for s in lines))
        lines = query(D, -E, E, W+E/2, order=19375, measurement='combined')
        self.assertIn('link 69    product 1/2', lines[-1])

    def test_missing_link_is_separate(self):
        lines = query(D, -E, E, W+E/2, measurement='combined', site=('upper', '1/2'))
        self.assertEqual(lines[-1], 'No signed circulation link on this map.')
        self.assertEqual(query(D, -E, E, W+E/2, measurement='combined', order=1425),
                         ['No signed circulation link for order 1425.'])
        lines = query(D, -E, E, W+E, measurement='combined', order=13285)
        self.assertIn('orders 0    comparisons 0    disjoint 0', lines[-1])

    def test_identified_original(self):
        lines = query(D, -HALF, HALF, -HALF, problem='original', choice='none')
        self.assertIn('eligible orders 1380', lines[0])
        self.assertIn('comparisons 0', lines[-1])
        self.assertIn('eligible orders 49', query(
            D, -E, E, E, problem='original', measurement='combined')[0])
        self.assertEqual(query(D, -E, E, problem='original')[-1], 'No match at any lag.')

    def test_bands(self):
        lines = query(D, -E, E, choice='all', measurement='combined')
        self.assertIn('geometry 1425    comparisons 3', lines[-3])
        self.assertIn('[-2/5,-1/5) (1/5,201/1000) (399/1000,2/5)', lines[-3])
        self.assertTrue(all(line.endswith('1/5 / 1/5') for line in lines[-2:]))
        self.assertTrue(any('only zero λ is possible' in line for line in lines))
        self.assertIn('7/20 / 3/10', query(F('.7'), -E, E, choice='all', measurement='combined')[-2])

    def test_safe_ranges(self):
        self.assertEqual(query(D, lag=W)[-1], '[-2/5, 2/5]')
        spans = separation(PAIRS.values(), D, -W, 'lower')
        self.assertEqual(spans, ((-W, 0), (W, W)))
        lines = query(D, lag=-E/2, choice='all')
        self.assertIn('[-1/2000, 1/2000]', lines[-2])
        self.assertIn('Keep the ranges separate', lines[-1])
        self.assertFalse(hits(-E/2, E/2, -E/2, 'all'))
        self.assertTrue(hits(-E/2-TINY, E/2, -E/2, 'all'))

    def test_varying_bound(self):
        self.assertEqual(list(bounds([1425], D, -E, E, E)), [
            ('{1/1000}', E), ('(1/1000, 1/5]', W), ('(1/5, 2/5]', HALF)])
        lines = query(D, -E, E, E, mode='bounds', measurement='combined')
        self.assertEqual([s.split()[-1] for s in lines if s.startswith('sign ')], ['2', '2', 'fail'])
        self.assertEqual([s.split()[-1] for s in lines if s.startswith('exact ')], ['1']*3)
        self.assertEqual(list(bounds([1425], D, -E, E, -HALF)), [('{2/5}', HALF)])

    def test_invalid_inputs(self):
        for args in ((D,), (D, 0), (D, None, 0, E), (D, 0, E, None, E),
                     (D, -E, E, HALF), (D, None, None, E, E),
                     (D, -E, E, E, 0), (D, -E, E, E, E, 'two', 'bounds')):
            with self.assertRaises(ValueError):
                query(*args)
        for kwargs in (dict(mode='other'), dict(order=0), dict(order=True), dict(limit=False),
                       dict(limit=-1), dict(problem='moved'), dict(measurement='both'),
                       dict(site='narrow'), dict(site=('other', 0)), dict(site=('narrow', .5))):
            with self.assertRaises(ValueError):
                query(D, -E, E, E, **kwargs)

    def test_cli(self):
        for args in ('--a=-.001 --b .001 --lag .001 --measurement combined --compare',
                     '--lag=-2/5 --counts all', '--exact=-3/10 --lag=-.0005 --bounds',
                     '--a=0 --b=0 --lag=0 --limit 0', '--exact=0 --counts none'):
            out = StringIO()
            with patch('sys.argv', ['reader', '--increment', '.8', *args.split()]), redirect_stdout(out):
                main()
            self.assertIn('spacing 4/5 µm', out.getvalue())
        for args in ('--lag=.4', '--exact=0 --a=0', '--lag=.2 --compare',
                     '--counts two --bounds', '--exact=0 --lag=0 --lag-bound=.4 --bounds',
                     '--lag=1/0', '--exact=0 --lag=.2 --lag-bound=.1'):
            with patch('sys.argv', ['reader', '--increment', '.8', *args.split()]), \
                    redirect_stderr(StringIO()), self.assertRaises(SystemExit) as exc:
                main()
            self.assertEqual(exc.exception.code, 2)

    def test_choose_counts_before_the_offset_is_known(self):
        for lo, hi in ((F('-.35'), F('-.25')), (F('-.3'), F('-.3'))):
            for measurement, horizontal in (('position', 'known'), ('combined', 'hidden')):
                options = dict(mode='plan', bound=F('.25'), measurement=measurement, horizontal=horizontal)
                lines = query(D, lo, hi, **options)
                self.assertEqual(lines[-2].split()[-1], '4')
                self.assertEqual(lines[-1].split()[-1], 'fail')
            self.assertTrue(all(s.endswith('fail') for s in query(
                D, lo, hi, mode='plan', bound=F('.25'))[-2:]))
        for a, b, v in ((F('-.35')-TINY, F('-.25'), F('.25')),
                        (F('-.35'), F('-.25')+TINY, F('.25')),
                        (F('-.35'), F('-.25'), F('.25')+TINY)):
            self.assertTrue(all(s.endswith('fail') for s in query(
                D, a, b, bound=v, mode='plan', measurement='combined')[-2:]))
        lines = query(D, F('.25'), F('.35'), bound=F('.25'), mode='plan', horizontal='known')
        self.assertEqual([t.split()[-1] for t in lines[-2:]], ['4', 'fail'])

    def test_planning_cli(self):
        out = StringIO()
        args = '--increment .8 --a=-.35 --b=-.25 --lag-bound .25 --plan --measurement combined'
        with patch('sys.argv', ['reader', *args.split()]), redirect_stdout(out):
            main()
        self.assertIn('value      ', out.getvalue())
        self.assertIn('sign       ', out.getvalue())
        for params in (dict(lag=E, bound=E), dict(bound=-E), dict(bound=HALF+E), {}):
            with self.assertRaises(ValueError):
                query(D, -E, E, mode='plan', **params)
