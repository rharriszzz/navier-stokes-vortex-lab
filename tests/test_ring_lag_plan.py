"""R427. Exact input, closed clipping, circular witnesses and the public reader."""
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
import unittest
from unittest.mock import patch

from physics_first.ring_exact_lag_regions import plan
from physics_first.ring_intervals import possible as hidden
from physics_first.ring_lag_arc import possible as arc
from physics_first.ring_lag_plan import (COUNTS, D, H, MODES, Interval, Onset, clip, nearest,
                                         onset, possible, wrap)
from physics_first.ring_lag_plan_query import main, query, show
from physics_first.ring_lag_plan_regions import bound_cuts, first, limits
from tests.test_ring_gaps import E, PAIRS, TINY, W

NARROW = PAIRS[1425]
A, B, V = map(F, ('-.35', '-.25', '.25'))
T = F('.075')


def minimum(*report, **kw):
    return tuple(r.split()[-1] for r in query(*report, mode='compare', **kw)[-4:])


class Input(unittest.TestCase):
    def test_exact_lengths(self):
        for invalid, index in product((False, True, 0., '0', None), range(4)):
            point = [0]*4
            point[index] = invalid
            with self.assertRaises(ValueError):
                possible(NARROW, *point)

    def test_wrong_domain(self):
        for report in ((-H-TINY, 0, 0, 0), (E, 0, 0, 0), (0, H+TINY, 0, 0),
                       (0, 0, -TINY, 0), (0, 0, H+TINY, 0), (0, 0, 0, -TINY),
                       (0, 0, 0, H+TINY)):
            with self.assertRaises(ValueError):
                possible(NARROW, *report)

    def test_options(self):
        for args in (('upper',), ('two', 'exact'), ('all', 'reading', 'both')):
            with self.assertRaises(ValueError):
                possible(NARROW, A, B, V, E, *args)
        with self.assertRaises(ValueError):
            limits(1, A, B, V)
        limits(1425, 0, 0, 0)
        for bad in (False, 0.):
            with self.assertRaises(ValueError):
                limits(1425, 0, 0, bad)

    def test_absent_or_hidden(self):
        for pair in ((0, 23, 23, 0), PAIRS[481], PAIRS[1577]):
            for key in COUNTS:
                self.assertIsNone(onset(pair, -H, H, H, key, 'known'))
                for mode in MODES:
                    self.assertIsNone(possible(pair, -H, H, H, H, key, mode, 'known'))


class CircularDistance(unittest.TestCase):
    def test_closed_clip_open_endpoint(self):
        self.assertIsNone(clip((-H, -W), W))
        self.assertIsNone(clip((W, H), W))
        self.assertEqual(clip((-H, W), W), Interval(-W, W, True, False))
        self.assertEqual(clip((-W, H), W), Interval(-W, W, False, True))
        self.assertEqual(clip((-H, H), 0), Interval(0, 0, True, True))

    def test_direct_contact(self):
        path = nearest(clip((-W, F(0)), W), clip((2*T, V), W))
        self.assertEqual(path.onset, (T, False))
        with self.assertRaises(ValueError):
            path.choose(T)
        self.assertEqual(path.choose(T+2*TINY), (-TINY, 2*T+TINY))

    def test_wrap_attains_a_positive_bound_locally(self):
        # Both endpoints belong to the same compatible assignment.
        x, y = clip((-H, -V+E), V), clip((V-E, H), V)
        for left, right, answer in ((x, y, (-V, V)), (y, x, (V, -V))):
            path = nearest(left, right)
            self.assertEqual(path.onset, (H-V, True))
            self.assertEqual(path.choose(H-V), answer)
            self.assertFalse(path.onset.admits(H-V-TINY))
            self.assertEqual(wrap(answer[0]+wrap(answer[1]-answer[0])/2), -H)

    def test_wrap_excludes_an_original_open_end(self):
        x = clip((-V, -V+E), V)
        path = nearest(x, clip((V-E, H), V))
        self.assertEqual(path.onset, (H-V, False))
        with self.assertRaises(ValueError):
            path.choose(H-V)
        p, q = path.choose(H-V+2*TINY)
        self.assertTrue(-V < p < -V+E and V-E < q <= V)
        self.assertLessEqual(abs(wrap(p-q)), 2*(H-V+2*TINY))

    def test_equal_half_step_representatives(self):
        for m in range(-2, 3):
            self.assertEqual(wrap(m*D+H), -H)
            self.assertEqual(wrap(m*D-H), -H)
            self.assertEqual(wrap(m*D-H-TINY), H-TINY)
            self.assertEqual(wrap(m*D+H+TINY), -H+TINY)

    def test_zero_and_contact_differ(self):
        x = clip((-W, E), W)
        near = nearest(x, clip((E, H), W))
        self.assertEqual(near.onset, (0, False))
        self.assertEqual(near.choose(2*TINY), (E-TINY, E+TINY))
        shared = nearest(x, clip((E-TINY, H), W))
        self.assertEqual(shared.onset, (0, True))
        self.assertEqual(shared.choose(0), (E-TINY/2,)*2)


class Decisions(unittest.TestCase):
    def test_either_zero_removes_every_match(self):
        for pair, key, mode in product(PAIRS.values(), COUNTS, MODES):
            self.assertIsNone(possible(pair, -H, H, 0, H, key, mode))
            self.assertIsNone(possible(pair, 0, 0, H, H, key, mode))

    def test_exact_and_sign_against_r425(self):
        for a, b, nu in ((-E, E, W), (A, B, V), (A, B, V+TINY), (-H, H, W),
                         (-H, H, H), (A, A, H), (B, B, H), (-B, -A, V)):
            answers = plan(PAIRS, D, a, b, nu)
            for key, n in product(COUNTS, PAIRS):
                for mode in ('value', 'sign'):
                    result = possible(PAIRS[n], a, b, nu, 0, key, mode)
                    self.assertEqual(bool(result), n in answers[mode][key])
                    if not result:
                        continue
                    x, y = result.marks.a.lag, result.marks.b.lag
                    if mode == 'value':
                        self.assertEqual((x, y), (result.ell, result.ell))
                    else:
                        self.assertIsNone(result.ell)
                        self.assertGreater(x*y, 0)

    def test_hidden_and_full_uncertainty(self):
        for n, key, (a, b) in product(PAIRS, COUNTS, ((-E, E), (A, B), (-H, H), (-A, -A))):
            for v in (0, TINY, W, V, H):
                pair = PAIRS[n]
                old = bool(hidden(pair, D, a, b, v, key))
                self.assertEqual(bool(possible(pair, a, b, v, H, key)), old)
                self.assertEqual(bool(possible(pair, a, b, v, 0, key, 'hidden')), old)
                self.assertEqual(bool(arc(pair, a, b, 0, v, key)), old)
                self.assertEqual(bool(possible(pair, a, b, v, 0, key)),
                                 bool(arc(pair, a, b, 0, v, key, 'union')))

    def test_first_radius_across_a_selection(self):
        self.assertEqual(first([22], -A, -A, W, 'none'), (T, False))
        self.assertEqual(first([2205, 22], -A, -A, W, 'none'), (0, True))
        self.assertEqual(first([177, 481], -A, -A, W, 'all'), (0, True))
        self.assertEqual(first([177], -A, -A, W, 'all'), (0, False))
        self.assertIsNone(first([], -A, -A, W))
        self.assertIsNone(first([22], -A, -A, W, 'lower'))

    def test_exact_value_advantage_at_closed_boundaries(self):
        for n, reflect in ((1425, False), (177, True)):
            def start(a, b, v):
                lo, hi = (-b, -a) if reflect else (a, b)
                return onset(PAIRS[n], lo, hi, v, 'all')
            for v in (W+TINY, V):
                self.assertEqual(start(A, B, v), (0, False))
            for args in ((A-TINY, B, V), (A, B+TINY, V), (A, B, V+TINY)):
                self.assertEqual(start(*args), (0, True))
            for s in (-H+TINY, -W-TINY, A, B):
                self.assertEqual(start(s, s, H), (0, False))
            for s in (-H, -W):
                self.assertIsNone(start(s, s, H))

    def test_opposite_signs_arbitrarily_close(self):
        for r in (E, TINY, F(1, 10**60)):
            for a, b, nu in ((A, B, V), (-E, E, W)):
                self.assertIsNone(possible(NARROW, a, b, nu, 0, 'all'))
                marks, ell = possible(NARROW, a, b, nu, r, 'all')
                self.assertEqual(ell, 0)
                self.assertEqual((marks.a.lag, marks.b.lag), (r/2, -r/2))

    def test_only_the_individual_no_count_threshold_is_positive(self):
        for n, s in ((22, -A), (1893, A)):
            pair = PAIRS[n]
            self.assertIsNone(onset(pair, s, s, 2*T, 'none'))
            for nu in (2*T+TINY, W):
                self.assertEqual(onset(pair, s, s, nu, 'none'), Onset(T, False))
                self.assertIsNone(possible(pair, s, s, nu, T, 'none'))
                self.assertIsNotNone(possible(pair, s, s, nu, T+TINY, 'none'))
            self.assertEqual(onset(pair, s, s, W+TINY, 'none'), (0, True))

    def test_independent_bound_and_radius_cuts(self):
        self.assertIn(V, bound_cuts(A, B))
        self.assertIn(V, bound_cuts(-B, -A))
        for s in (A, -A):
            self.assertIn(2*T, bound_cuts(s, s))
        for v in (0, W, V, H):
            for p in (A, -A, W):
                for n, k in product(PAIRS, COUNTS):
                    self.assertEqual(onset(PAIRS[n], p, p, v, k), limits(n, p, p, v, k).onset)


class Reader(unittest.TestCase):
    def test_lengths(self):
        for value in (-H, -E, T, TINY, -TINY, 0, H, F(1, 9)):
            self.assertEqual(F(show(value)), value)
        self.assertEqual(show(T), '0.075')

    def test_incomplete_or_conflicting_parameters(self):
        for mode, nu, eta in (('radii', 0, 0), ('bounds', 0, 0), ('compare', 0, None),
                              ('reading', None, 0), ('sign', 0, 0), ('onsets', None, None),
                              ('value', None, None), ('hidden', 0, T), ('earlier', W, T)):
            with self.assertRaises(ValueError):
                query(-E, E, nu, eta, mode=mode)
        for option in (dict(site=('', 0)), dict(site=('narrow', .5)), dict(site=('narrow', 1)),
                       dict(site='xx'), dict(limit=-1), dict(limit=True), dict(order=True),
                       dict(order=0), dict(measurement='both'), dict(problem='all')):
            with self.assertRaises(ValueError):
                query(-E, E, V, E, **option)

    def test_three_signed_orders(self):
        lines = query(A, B, V, E, choice='all', measurement='combined', limit=3)
        self.assertIn('reading    orders 3    comparisons 3    disjoint 3', lines)
        self.assertEqual(lines.count('Common reading ℓ 0 µm'), 3)
        self.assertEqual(sum('link 76' in line for line in lines), 4)
        self.assertEqual(sum('link 69' in line for line in lines), 2)
        self.assertEqual(sum('saved counts (1, 1, 1, 1)' in line for line in lines), 6)

    def test_selection_and_limits(self):
        for extra in (dict(order=13285), dict(site=['narrow', '0']),
                      dict(site=('narrow', F(3, 16))), dict(site=('narrow', '0.5'))):
            lines = query(A, B, V, E, 'all', measurement='combined', limit=0, **extra)
            self.assertIn('reading    orders 1    comparisons 1    disjoint 1', lines)
            self.assertFalse(any('Common reading' in line for line in lines))
        with self.assertRaises(ValueError):
            query(A, B, V, E, order=13285, site=('lower', 0))

    def test_missing_link(self):
        for p in ('pairs', 'original'):
            lines = query(A, B, V, E, mode='compare', problem=p,
                          site=('upper', '.5'), measurement='combined')
            self.assertEqual(lines[-1], 'No signed circulation link on this map.')
        self.assertEqual(query(A, B, V, E, measurement='combined', order=1425),
                         ['No signed circulation link for order 1425.'])

    def test_screened_orders_and_originals(self):
        for extra in (dict(order=1), dict(order=481, horizontal='known'), dict(problem='original')):
            lines = query(-H, H, H, H, **extra)
            self.assertIn('Separated for every reading.', lines)
            self.assertIn('No radius admits a match.', lines)
        self.assertEqual(minimum(-H, H, H, H, problem='original', measurement='combined'), ('0',)*4)

    def test_planning_vs_exact_and_sign(self):
        for opts in (dict(measurement='combined'), dict(horizontal='known')):
            self.assertEqual(minimum(A, B, V, 0, **opts), ('4', '4', 'fail', 'fail'))
            self.assertEqual(minimum(A, B, V, TINY, **opts), ('4', 'fail', 'fail', 'fail'))
            self.assertEqual(minimum(-E, E, W, E, **opts), ('2', 'fail', '2', 'fail'))
        self.assertEqual(minimum(-E, E, W, E), ('fail',)*4)
        self.assertEqual(minimum(A, B, 0, H), ('0',)*4)

    def test_all_positive_radii(self):
        for r in (TINY, T, H):
            for v in (TINY, W, W+TINY, H):
                for a, b, positions, signed in ((-W, 0, '1', '1'), (0, W, '2', '0'),
                        (W, H, 'fail', '4'), (-H, -H, '4', '4'), (0, 0, '0', '0')):
                    for x in ('hidden', 'known'):
                        self.assertEqual(minimum(a, b, v, r, horizontal=x)[1], positions)
                        self.assertEqual(minimum(a, b, v, r, horizontal=x,
                                                 measurement='combined')[1], signed)

    def test_radius_pieces(self):
        lines = query(-A, -A, W, mode='radii', order=22)
        self.assertEqual([s for s in lines if s.startswith('η ')],
                         ['η {0}', 'η (0, 0.075]', 'η (0.075, 0.4]'])
        self.assertEqual([s.split()[-1] for s in lines if s.startswith('reading ')], ['0', '0', '1'])
        lines = query(-A, -A, W, mode='radii', measurement='combined')
        self.assertEqual([s for s in lines if s.startswith('η ')], ['η {0}', 'η (0, 0.4]'])

    def test_bound_pieces(self):
        lines = query(A, B, eta=E, mode='bounds', measurement='combined')
        self.assertEqual([s for s in lines if s.startswith('ν ')],
                         ['ν {0}', 'ν (0, 0.2]', 'ν (0.2, 0.25]', 'ν (0.25, 0.4]'])
        for m, costs in zip(MODES, (['0', '4', '4', 'fail'], ['0']+['fail']*3,
                                    ['0', '4', 'fail', 'fail'], ['0']+['fail']*3), strict=True):
            self.assertEqual([s.split()[-1] for s in lines if s.startswith(m+' ')], costs)

    def test_first_match_labels(self):
        lines = query(-A, -A, W, mode='onsets', horizontal='known')
        self.assertEqual(lines[5].split(), ['selection', '≥0', '≥0', '≥0', '>0'])
        self.assertEqual(lines[6].split(), ['22', '×', '10', '>0.075', 'never', 'never', 'never'])
        self.assertEqual(query(-H, H, H, mode='onsets', problem='original')[-1].split(),
                         ['selection']+['never']*4)

    def test_cli(self):
        for args in ('--a=-.001 --b .001 --bound .2 --radius .01 --compare',
                     '--exact=-3/10 --measurement combined --lag-bound 1/4 --radii',
                     '--a=-1/1000 --b 1/1000 --bounds --radius 0',
                     '--exact 0 --bound .4 --mode value --limit 0',
                     '--exact 0 --bound 0 --onsets', '--exact 0 --bound 0 --radius 0'):
            out = StringIO()
            with patch('sys.argv', ['reader', *args.split()]), redirect_stdout(out):
                main()
            self.assertIn('0.8 µm spacing', out.getvalue())
        for args in ('--a 0 --bounds --radius 0', '--exact 0 --b 0 --onsets --bound 0',
                     '--exact 0 --bound .41 --radius 0', '--exact 0 --onsets --bound 1/0',
                     '--exact 0 --bound 0 --radius -.01', '--exact 0 --bound 0 --onsets --counts all',
                     '--exact 0 --radii --bounds', '--exact 0 --radius=.41 --bound .4'):
            with patch('sys.argv', ['reader', *args.split()]), redirect_stderr(StringIO()), \
                    self.assertRaises(SystemExit) as err:
                main()
            self.assertEqual(err.exception.code, 2)
