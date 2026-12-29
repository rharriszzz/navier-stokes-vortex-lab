"""R429. Exact inputs, open and closed contacts, observation choices and reader."""
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
import unittest
from unittest.mock import patch

from physics_first import ring_lag_joint as previous
from physics_first.ring_lag_band import (COUNTS, D, DIRECTIONS, H, Interval, category,
                                         onset, portion, possible, routes, wrap)
from physics_first.ring_lag_band_query import main, query
from physics_first.ring_lag_band_regions import band_cuts, first, limits
from tests.test_ring_gaps import E, PAIRS, TINY, W

NARROW = PAIRS[1425]
A, B, V, R = map(F, ('-.35', '-.25', '.25', '.025'))
K = F('.15')


def costs(*args, **kwargs):
    """Value, reading, sign, sign with reading, category, intersection, band, bound."""
    return ''.join(line.split()[-1].replace('fail', 'x')
                   for line in query(*args, mode='compare', **kwargs)[-8:])


class Input(unittest.TestCase):
    def test_exact_lengths(self):
        for invalid, index in product((False, True, 0., '0', None), range(5)):
            p = [0]*5
            p[index] = invalid
            with self.assertRaises(ValueError):
                possible(NARROW, *p)

    def test_domain(self):
        for p in ((-H-TINY, 0, 0, 0, 0), (0, H+TINY, 0, 0, 0), (E, 0, 0, 0, 0)):
            with self.assertRaises(ValueError):
                possible(NARROW, *p)
        for index, t in product(range(2, 5), (-TINY, H+TINY)):
            p = [0]*5
            p[index] = t
            with self.assertRaises(ValueError):
                possible(NARROW, *p)

    def test_options(self):
        for args in (('all', 'intersection'), ('all', 'band', 'both'), ('upper',)):
            with self.assertRaises(ValueError):
                possible(NARROW, A, B, V, E, R, *args)
        with self.assertRaises(ValueError):
            portion((-H, H), H, E, 'zero')
        with self.assertRaises(ValueError):
            limits(1, A, B, V, E)
        limits(1425, 0, 0, 0, 0)
        for t in (False, 0.):
            with self.assertRaises(ValueError):
                limits(1425, 0, 0, 0, t)

    def test_no_eligible_geometry(self):
        for pair, key in product(((0, 23, 23, 0), PAIRS[481], PAIRS[1577]), COUNTS):
            self.assertIsNone(onset(pair, -H, H, H, H, key, 'known'))
            self.assertIsNone(possible(pair, -H, H, H, H, H, key, 'band', 'known'))


class Intervals(unittest.TestCase):
    def test_included_middle(self):
        labels = tuple(category(x, E) for x in (-E-TINY, -E, 0, E, E+TINY))
        self.assertEqual(labels, ('negative', 'unresolved', 'unresolved', 'unresolved', 'positive'))
        self.assertEqual([category(x, 0) for x in (-TINY, 0, TINY)], list(DIRECTIONS))

    def test_singleton_zero(self):
        for v, t in ((0, H), (H, 0), (0, 0)):
            self.assertEqual(portion((-E, E), v, t, 'unresolved'), Interval(0, 0, True, True))
            self.assertIsNone(portion((-E, 0), v, t, 'unresolved'))
            self.assertIsNone(portion((0, E), v, t, 'unresolved'))
        self.assertEqual([k for k, _ in routes((-E, E), (-E, E), H, 0)], list(DIRECTIONS))

    def test_open_contact_at_band_edges(self):
        self.assertIsNone(portion((E, W), H, E, 'unresolved'))
        self.assertIsNone(portion((-W, -E), H, E, 'unresolved'))
        self.assertEqual(portion((-E, E), H, E, 'unresolved'), Interval(-E, E, False, False))
        self.assertEqual(portion((-W, W), H, E, 'unresolved'), Interval(-E, E, True, True))

    def test_directional_intervals(self):
        for lo, hi, side, left, right in ((-V, -E, 'negative', True, False),
                                          (E, V, 'positive', False, True)):
            self.assertEqual(portion((-D, D), V, E, side), Interval(lo, hi, left, right))
            self.assertEqual(portion((lo, hi), V, E, side), Interval(lo, hi, False, False))
            self.assertIsNone(portion((-D, D), E, E, side))
            self.assertIsNone(portion((-D, D), 0, V, side))

    def test_wrap_at_both_half_steps(self):
        self.assertEqual((wrap(-H), wrap(H)), (-H, -H))
        for t in (0, V, H-TINY):
            self.assertEqual(category(wrap(H), t), 'negative')
        self.assertEqual(category(wrap(H), H), 'unresolved')
        self.assertEqual(portion((-D, D), H, H, 'unresolved'), Interval(-H, H, True, False))
        self.assertEqual(portion((-D, D), H, E, 'positive'), Interval(E, H, False, False))
        self.assertEqual(portion((-D, D), H, E, 'negative'), Interval(-H, -E, True, False))

    def test_shorter_path_over_wrap(self):
        for x, y in ((V, -V), (-V, V)):
            a, b = ((W, H), (-H, -W)) if x > 0 else ((-H, -W), (W, H))
            (k, path), = routes(a, b, V, V)
            self.assertEqual(k, 'unresolved')
            self.assertEqual(path.onset, (K, True))
            self.assertEqual(path.choose(K), (x, y))
            self.assertEqual(wrap(x+wrap(y-x)/2), -H)
            with self.assertRaises(ValueError):
                path.choose(K-TINY)

    def test_shorter_path_excluded_at_original_open_end(self):
        (k, path), = routes((W, V), (-V, -W), V, H)
        self.assertEqual((k, path.onset), ('unresolved', (K, False)))
        x, y = path.choose(K+TINY)
        self.assertTrue(W < x < V and -V < y < -W)
        self.assertLessEqual(abs(wrap(x-y)), 2*(K+TINY))

    def test_tied_paths_prefer_an_attained_pair(self):
        # Ordinary separation and the distance across the wrap are
        # both 0.30. Only the two outer contacts at ±0.25 are included.
        (_, path), = routes((-H, -K), (K, H), V, V)
        self.assertEqual(path.onset, (K, True))
        self.assertEqual(path.choose(K), (-V, V))

    def test_no_cross_category_lift(self):
        self.assertEqual(list(routes((-D, -W), (W, D), H, W)), [])
        self.assertEqual(list(routes((-W, -E), (E, W), H, E)), [])
        self.assertEqual(list(routes((-E, 0), (0, E), H, 0)), [])
        (_, route), = routes((-E, 0), (0, E), H, TINY)
        self.assertEqual(route.onset, (0, False))


class Decisions(unittest.TestCase):
    def test_earlier_modes(self):
        for mode, pair in product(previous.MODES, PAIRS.values()):
            self.assertEqual(possible(pair, A, B, V, E, R, 'all', mode),
                             previous.possible(pair, A, B, V, R, 'all', mode))

    def test_zero_and_full_band(self):
        for n, key in product(PAIRS, COUNTS):
            zero = limits(n, A, B, V, 0, key)
            self.assertEqual(zero.band, zero.joint)
            self.assertEqual(onset(PAIRS[n], A, B, V, 0, key), zero.joint)
            for t in (V, V+TINY, H):
                self.assertEqual(onset(PAIRS[n], A, B, V, t, key), zero.reading)

    def test_zero_bound(self):
        for pair, t in product(PAIRS.values(), (0, E, H)):
            self.assertIsNone(possible(pair, -H, H, 0, t, H, 'none'))

    def test_both_reports_on_one_record(self):
        for mode in ('category', 'reading'):
            self.assertIsNotNone(possible(NARROW, A, B, V, 0, R, 'all', mode))
        self.assertIsNone(possible(NARROW, A, B, V, 0, R, 'all'))
        self.assertEqual(onset(NARROW, A, B, V, 0, 'all'), (R, False))
        self.assertIsNotNone(possible(NARROW, A, B, V, 0, R+TINY, 'all'))

    def test_positive_band_and_radius_as_small_as_desired(self):
        for (a, b, v), (t, eta) in product(((A, B, V), (-E, E, W)), ((TINY, E), (E, TINY), (TINY, TINY))):
            self.assertEqual(onset(NARROW, a, b, v, t, 'all'), (0, False))
            self.assertIsNone(possible(NARROW, a, b, v, t, 0, 'all'))
            marks, ell = possible(NARROW, a, b, v, t, eta, 'all')
            self.assertLess(marks.a.lag*marks.b.lag, 0)
            for lag in (marks.a.lag, marks.b.lag):
                self.assertLessEqual(abs(lag), t)
                self.assertLessEqual(abs(wrap(ell-lag)), eta)

    def test_shift_reflection(self):
        for pair, a, b in ((NARROW, A, B), (PAIRS[177], -B, -A)):
            self.assertEqual(onset(pair, a, b, V, 0, 'all'), (R, False))
            self.assertEqual(onset(pair, a, b, V, TINY, 'all'), (0, False))
            self.assertEqual(onset(pair, a, b, V+TINY, TINY, 'all'), (0, True))

    def test_strict_thresholds_without_counts(self):
        for pair, s in ((PAIRS[22], -A), (PAIRS[1893], A)):
            self.assertEqual(band_cuts(s, s, W), (0, K, H))
            for t, eta in product((K-TINY, K, K+TINY), (K/2-TINY, K/2, K/2+TINY)):
                answer = possible(pair, s, s, W, t, eta, 'none')
                self.assertEqual(bool(answer), t > K and eta > K/2)
                self.assertEqual(onset(pair, s, s, W, t, 'none'), (K/2, False) if t > K else None)

    def test_fixed_shift_at_critical_bound(self):
        p = F('.3')
        for v, signed, band in ((p, (F('.05'), False), (0, False)),
                                (p+TINY, (0, False), (0, False))):
            self.assertEqual(onset(NARROW, -p, -p, v, 0, 'all'), signed)
            self.assertEqual(onset(NARROW, -p, -p, v, E, 'all'), band)

    def test_first_and_ties(self):
        self.assertIsNone(first([], A, B, V, E))
        self.assertIsNone(first([22], -A, -A, W, K, 'none'))
        self.assertEqual(first([22], -A, -A, W, K+TINY, 'none'), (K/2, False))
        self.assertEqual(first([1425]*3, A, B, V, E, 'all'), (0, False))
        self.assertEqual(first([1425, 1577], A, B, V, E, 'all'), (0, True))

    def test_category_without_reading(self):
        marks, ell = possible(NARROW, -E, E, W, TINY, 0, 'all', 'category')
        self.assertIsNone(ell)
        self.assertEqual({category(t.lag, TINY) for t in (marks.a, marks.b)}, {'unresolved'})


class Reader(unittest.TestCase):
    def test_valid_cli_views(self):
        for args in ('--a=-.35 --b=-.25 --bound .25 --band .1 --radius .025 --compare',
                     '--a=-.35 --b=-.25 --bound .25 --band .1 --radius .025 --counts all',
                     '--exact=-3/10 --measurement combined --bound 3/10 --radii --band 0',
                     '--a=-1/1000 --b 1/1000 --bounds --band .001 --radius 0',
                     '--exact 0 --bound 0 --band .2 --onsets',
                     '--exact 0 --bound .4 --band .4 --mode category --horizontal known',
                     '--exact 0 --bound .4 --band 0 --radius 0 --map narrow 0 --limit 0',
                     '--exact 0 --bound .4 --radius .2 --bands --order 13285'):
            stream = StringIO()
            with patch('sys.argv', ['reader', *args.split()]), redirect_stdout(stream):
                main()
            self.assertIn('0.8 µm spacing', stream.getvalue())

    def test_required_arguments_and_conflicts(self):
        for args in ('--a 0 --bounds --band 0 --radius 0', '--exact 0 --b 0 --onsets --bound 0 --band 0',
                     '--exact 0 --bound .41 --band 0 --radius 0', '--exact 0 --onsets --bound 0 --band 1/0',
                     '--exact 0 --bound 0 --band -.01 --radius 0', '--exact 0 --bound 0 --band 0 --radii --counts all',
                     '--exact 0 --radii --bands', '--exact 0 --band .5 --radius .4 --bound .4',
                     '--exact 0 --bound 0 --band 0', '--exact 0 --bound 0 --radius 0 --band 0 --mode category',
                     '--exact 0 --bound .3 --radius .1', '--exact 0 --bound .3 --band 0 --bands --radius .2',
                     '--exact 0 --band .2 --radius .1', '--exact 0 --band .1 --bound .1 --radius .1 --onsets'):
            with patch('sys.argv', ['reader', *args.split()]), redirect_stderr(StringIO()), \
                    self.assertRaises(SystemExit) as err:
                main()
            self.assertEqual(err.exception.code, 2)

    def test_bad_selections(self):
        for opts in (dict(site=('', 0)), dict(site=('narrow', .5)), dict(site=('narrow', 1)),
                     dict(site='xx'), dict(limit=-1), dict(limit=True), dict(order=True),
                     dict(order=0), dict(measurement='both'), dict(problem='all'), dict(mode='both'),
                     dict(order=13285, site=('lower', 0))):
            with self.assertRaises(ValueError):
                query(A, B, V, E, R, **opts)

    def test_both_narrow_examples(self):
        for kw in (dict(measurement='combined'), dict(horizontal='known')):
            self.assertEqual(costs(A, B, V, 0, 0, **kw), '44x4x44x')
            self.assertEqual(costs(A, B, V, 0, R, **kw), '4xx4xx4x')
            self.assertEqual(costs(A, B, V, TINY, R, **kw), '4xx4xxxx')
            self.assertEqual(costs(-E, E, W, 0, H, **kw), '2x22222x')
            self.assertEqual(costs(-E, E, W, E, 0, **kw), '2222x22x')
            self.assertEqual(costs(-E, E, W, TINY, TINY, **kw), '2x22xxxx')
        self.assertEqual(costs(A, B, V, 0, 0), 'xxxxxxxx')
        self.assertEqual(costs(-E, E, W, 0, 0), 'xxxxxxxx')

    def test_disjoint_signed_orders(self):
        lines = query(A, B, V, E, E, 'all', measurement='combined', limit=3)
        self.assertIn('A match requires η >0.', lines)
        self.assertIn('band    orders 3    comparisons 3    disjoint 3', lines)
        self.assertEqual(sum('link 76' in s for s in lines), 4)
        self.assertEqual(sum('link 69' in s for s in lines), 2)
        self.assertEqual(sum('saved counts (1, 1, 1, 1)' in s for s in lines), 6)
        self.assertEqual(sum('Common category unresolved' in s for s in lines), 3)

    def test_selected_order_and_map(self):
        for opts in (dict(order=13285), dict(site=['narrow', '0']),
                     dict(site=('narrow', F(3, 16))), dict(site=('narrow', '0.5'))):
            lines = query(A, B, V, E, R, 'all', measurement='combined', limit=0, **opts)
            self.assertIn('band    orders 1    comparisons 1    disjoint 1', lines)
            self.assertFalse(any('Common category' in s for s in lines))

    def test_no_signed_link(self):
        for problem in ('pairs', 'original'):
            lines = query(A, B, V, E, R, mode='compare', problem=problem,
                          site=('upper', '.5'), measurement='combined')
            self.assertEqual(lines[-1], 'No signed circulation link on this map.')
        self.assertEqual(query(A, B, V, E, R, measurement='combined', order=22),
                         ['No signed circulation link for order 22.'])

    def test_screened_orders_and_identified_original(self):
        for opts in (dict(order=1), dict(order=481, horizontal='known'), dict(problem='original')):
            lines = query(-H, H, H, H, H, **opts)
            self.assertIn('No radius admits a match.', lines)
            self.assertIn('Separated for every category and reading.', lines)
        self.assertEqual(costs(-H, H, H, H, H, problem='original', measurement='combined'), '00000000')

    def test_radius_slices(self):
        lines = query(A, B, V, E, mode='radii', measurement='combined')
        self.assertEqual([s for s in lines if s.startswith('η ')],
                         ['η {0}', 'η (0, 0.025]', 'η (0.025, 0.4]'])
        for mode, expected in (('joint', ['4', '4', 'fail']), ('band', ['4', 'fail', 'fail'])):
            self.assertEqual([s.split()[-1] for s in lines if s.startswith(mode+' ')], expected)

    def test_band_slices_and_disjoint_counts(self):
        lines = query(-A, -A, W, eta=K/2+TINY, mode='bands')
        self.assertEqual([s for s in lines if s.startswith('τ ')],
                         ['τ {0}', 'τ (0, 0.15]', 'τ (0.15, 0.4]'])
        self.assertEqual([s.split()[1] for s in lines if s.startswith('band ')],
                         ['46/30', '46/30', '56/30'])

    def test_bound_slices(self):
        lines = query(A, B, tau=E, eta=R, mode='bounds', measurement='combined')
        self.assertEqual([s for s in lines if s.startswith('ν ')],
                         ['ν {0}', 'ν (0, 0.2]', 'ν (0.2, 0.25]', 'ν (0.25, 0.4]'])
        self.assertEqual([s.split()[-1] for s in lines if s.startswith('band ')],
                         ['0', 'fail', 'fail', 'fail'])

    def test_onset_labels(self):
        for t, last in ((0, '>0.025'), (TINY, '>0'), (H, '>0')):
            lines = query(A, B, V, t, mode='onsets', measurement='combined')
            self.assertEqual(lines[5].split(), ['selection', '≥0', '≥0', '≥0', last])
            self.assertEqual(lines[6].split(), ['1425', '×', '3', '≥0', '≥0', '≥0', last])
        self.assertEqual(query(-A, -A, W, K, mode='onsets', order=22)[5].split()[-4], 'never')
        self.assertEqual(query(-A, -A, W, K+TINY, mode='onsets', order=22)[5].split()[-4], '>0.075')
