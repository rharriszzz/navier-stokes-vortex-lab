"""R428. Exact lengths, joint observations, count choices and public reader."""
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
import unittest
from unittest.mock import patch

from physics_first import ring_lag_plan as prior
from physics_first.ring_lag_joint import (COUNTS, D, H, MODES, Interval, onset, portion,
                                         possible, routes, wrap)
from physics_first.ring_lag_joint_query import main, query
from physics_first.ring_lag_joint_regions import first, limits
from tests.test_ring_gaps import E, PAIRS, TINY, W

NARROW = PAIRS[1425]
A, B, V, R = map(F, ('-.35', '-.25', '.25', '.025'))
P = F('.3')


def costs(*args, **kwargs):
    return ''.join(line.split()[-1].replace('fail', 'x')
                   for line in query(*args, mode='compare', **kwargs)[-6:])


class Input(unittest.TestCase):
    def test_exact_lengths(self):
        for invalid, index in product((False, True, 0., '0', None), range(4)):
            report = [0]*4
            report[index] = invalid
            with self.assertRaises(ValueError):
                possible(NARROW, *report)

    def test_domain(self):
        for p in ((-H-TINY, 0, 0, 0), (0, H+TINY, 0, 0), (E, 0, 0, 0),
                  (0, 0, -TINY, 0), (0, 0, H+TINY, 0), (0, 0, 0, -TINY), (0, 0, 0, H+TINY)):
            with self.assertRaises(ValueError):
                possible(NARROW, *p)

    def test_options(self):
        for args in (('all', 'intersection'), ('all', 'joint', 'both'), ('upper',)):
            with self.assertRaises(ValueError):
                possible(NARROW, A, B, V, R, *args)
        with self.assertRaises(ValueError):
            portion((-H, H), H, 'both')
        with self.assertRaises(ValueError):
            limits(1, A, B, V)
        limits(1425, 0, 0, 0)
        for v in (False, 0.):
            with self.assertRaises(ValueError):
                limits(1425, 0, 0, v)

    def test_no_eligible_geometry(self):
        for pair, key in product(((0, 23, 23, 0), PAIRS[481], PAIRS[1577]), COUNTS):
            self.assertIsNone(onset(pair, -H, H, H, key, 'known'))
            self.assertIsNone(possible(pair, -H, H, H, H, key, 'joint', 'known'))


class Intervals(unittest.TestCase):
    def test_zero_is_a_third_report(self):
        crossing = -E, E
        self.assertEqual(portion(crossing, 0, 'zero'), Interval(0, 0, True, True))
        self.assertIsNone(portion((-E, 0), H, 'zero'))
        self.assertIsNone(portion((0, E), H, 'zero'))
        paths = list(routes(crossing, crossing, H))
        self.assertEqual(len(paths), 3)
        self.assertEqual([t.choose(0) for t in paths], [(0, 0), (-E/2, -E/2), (E/2, E/2)])
        only, = routes(crossing, crossing, 0)
        self.assertEqual(only.onset, (0, True))
        self.assertEqual(only.choose(0), (0, 0))

    def test_bound_clips_each_sign(self):
        self.assertEqual(portion((-H, H), V, 'negative'), Interval(-V, 0, True, False))
        self.assertEqual(portion((-H, H), V, 'positive'), Interval(0, V, False, True))
        self.assertIsNone(portion((-H, -V), V, 'negative'))
        self.assertIsNone(portion((V, H), V, 'positive'))
        self.assertEqual(portion((-V, H), V, 'negative'), Interval(-V, 0, False, False))
        self.assertEqual(portion((-H, V), V, 'positive'), Interval(0, V, False, False))

    def test_seam_has_one_representative(self):
        self.assertEqual(portion((-D, D), H, 'negative'), Interval(-H, 0, True, False))
        self.assertEqual(portion((-D, D), H, 'positive'), Interval(0, H, False, False))
        for i in range(-2, 3):
            self.assertEqual(wrap(i*D+H), -H)
            self.assertEqual(wrap(i*D-H), -H)
            self.assertEqual(wrap(i*D+H-TINY), H-TINY)
            self.assertEqual(wrap(i*D-H+TINY), -H+TINY)

    def test_same_sign_required_even_across_the_seam(self):
        for x, y in (((-E, 0), (0, E)), ((-D, -H+E), (H-E, D))):
            self.assertFalse(list(routes(x, y, H)))
            self.assertEqual(prior.nearest(prior.clip(x, H), prior.clip(y, H)).onset.radius, 0)

    def test_gap_and_reversed_construction(self):
        left, right = (-V, -W), (B+W/2, 0)
        for a, b, reverse in ((left, right, False), (right, left, True)):
            path, = routes(a, b, V)
            self.assertEqual(path.onset, (R, False))
            with self.assertRaises(ValueError):
                path.choose(R)
            expected = -W-TINY, B+W/2+TINY
            self.assertEqual(path.choose(R+2*TINY), expected[::-1] if reverse else expected)

    def test_open_touch_and_overlap(self):
        touch, = routes((0, W), (W, H), V)
        self.assertEqual(touch.onset, (0, False))
        self.assertEqual(touch.choose(2*TINY), (W-TINY, W+TINY))
        overlap, = routes((0, W+TINY), (W, H), V)
        self.assertEqual(overlap.onset, (0, True))
        self.assertEqual(overlap.choose(0), (W+TINY/2,)*2)


class Decisions(unittest.TestCase):
    def test_zero_controls(self):
        for pair, key, mode in product(PAIRS.values(), COUNTS, MODES):
            self.assertIsNone(possible(pair, -H, H, 0, H, key, mode))
            self.assertIsNone(possible(pair, 0, 0, H, H, key, mode))

    def test_individual_observations_unchanged(self):
        for n, key, mode in product(PAIRS, COUNTS, prior.MODES):
            for p in ((A, B, V, R), (-E, E, W, H), (-H, H, H, 0)):
                self.assertEqual(possible(PAIRS[n], *p, key, mode), prior.possible(PAIRS[n], *p, key, mode))

    def test_exact_and_sign_limits(self):
        for n, key in product(PAIRS, COUNTS):
            for a, b, v in ((A, B, V), (-E, E, W), (-H, H, H), (-B, -A, V), (-P, -P, H)):
                pair = PAIRS[n]
                exact = bool(prior.possible(pair, a, b, v, 0, key, 'value'))
                sign = bool(prior.possible(pair, a, b, v, 0, key, 'sign'))
                self.assertEqual(bool(possible(pair, a, b, v, 0, key)), exact)
                for eta in (v/2, H):
                    self.assertEqual(bool(possible(pair, a, b, v, eta, key)), sign)

    def test_same_order_different_offsets(self):
        for eta in (TINY, E, R):
            reading = possible(NARROW, A, B, V, eta, 'all', 'reading')
            signed = possible(NARROW, A, B, V, eta, 'all', 'sign')
            self.assertEqual(reading.ell, 0)
            self.assertLess(reading.marks.a.lag*reading.marks.b.lag, 0)
            self.assertGreater(signed.marks.a.lag*signed.marks.b.lag, 0)
            self.assertIsNone(possible(NARROW, A, B, V, eta, 'all'))

    def test_closed_error_at_both_reflections(self):
        for n, a, b in ((1425, A, B), (177, -B, -A)):
            self.assertEqual(onset(PAIRS[n], a, b, V, 'all'), (R, False))
            for eta in (0, R-TINY, R):
                self.assertIsNone(possible(PAIRS[n], a, b, V, eta, 'all'))
                self.assertIsNotNone(possible(PAIRS[n], a, b, V, eta, 'two'))
            for eta in (R+TINY, R+F(1, 10**60), H):
                marks, ell = possible(PAIRS[n], a, b, V, eta, 'all')
                self.assertGreater(marks.a.lag*marks.b.lag, 0)
                self.assertTrue(all(abs(t.lag-ell) <= eta for t in (marks.a, marks.b)))

    def test_bound_and_both_center_ends(self):
        for a, b, v in ((A-TINY, B, V), (A, B+TINY, V), (A, B, V+TINY)):
            self.assertEqual(onset(NARROW, a, b, v, 'all'), (0, True))
        for v in (W+TINY, V):
            self.assertEqual(onset(NARROW, A, B, v, 'all'), (R, False))
        self.assertIsNone(onset(NARROW, A, B, W, 'all'))

    def test_either_direction_can_set_the_limit(self):
        for a, b, direction in (('-.32', '-.24', -1), ('-.36', '-.28', 1)):
            u, v, r = F(a), F(b), F('.02')
            self.assertEqual(onset(NARROW, u, v, F('.23'), 'all'), (r, False))
            marks, ell = possible(NARROW, u, v, F('.23'), r+TINY, 'all')
            self.assertTrue(all(t*direction > 0 for t in (marks.a.lag, marks.b.lag, ell)))

    def test_fixed_shift_contact(self):
        for x in (W+TINY, V, P, -A, H-TINY):
            cap = min(x, 3*W-x)
            self.assertEqual(onset(NARROW, -x, -x, cap, 'all'), ((cap-W)/2, False))
            for v in (cap+TINY, H):
                self.assertEqual(onset(NARROW, -x, -x, v, 'all'), (0, False))
                self.assertIsNone(possible(NARROW, -x, -x, v, 0, 'all'))
                self.assertIsNotNone(possible(NARROW, -x, -x, v, TINY, 'all'))
        for s in (-W, -H):
            self.assertIsNone(onset(NARROW, s, s, H, 'all'))

    def test_crossing_zero(self):
        for eta in (0, TINY, H):
            self.assertIsNotNone(possible(NARROW, -E, E, W, eta, 'lower'))
            self.assertIsNone(possible(NARROW, -E, E, W, eta, 'two'))
            self.assertIsNotNone(possible(NARROW, -E, E, W+TINY, eta, 'all'))

    def test_first_across_orders(self):
        self.assertIsNone(first([], A, B, V, 'all'))
        self.assertEqual(first([1425]*3, A, B, V, 'all'), (R, False))
        self.assertEqual(first([1425, 1577], A, B, V, 'all'), (0, True))
        self.assertEqual(first([1425, 1577], -P, -P, H, 'all'), (0, True))
        self.assertIsNone(first([22], -A, -A, W, 'none'))


class Reader(unittest.TestCase):
    def test_valid_views(self):
        for args in ('--a=-.35 --b=-.25 --bound .25 --radius .025 --compare',
                     '--a=-.35 --b=-.25 --bound .25 --radius .025 --counts all',
                     '--exact=-3/10 --measurement combined --bound 3/10 --radii',
                     '--a=-1/1000 --b 1/1000 --bounds --radius 0',
                     '--exact 0 --bound 0 --onsets', '--exact 0 --bound 0 --radius 0',
                     '--exact 0 --bound .4 --mode value --limit 0',
                     '--exact 0 --bound .4 --mode sign --horizontal known',
                     '--exact 0 --bound .4 --mode reading --radius 0 --map narrow 0',
                     '--exact 0 --bound .4 --mode hidden --order 13285'):
            out = StringIO()
            with patch('sys.argv', ['reader', *args.split()]), redirect_stdout(out):
                main()
            self.assertIn('0.8 µm spacing', out.getvalue())

    def test_required_arguments_and_conflicts(self):
        for args in ('--a 0 --bounds --radius 0', '--exact 0 --b 0 --onsets --bound 0',
                     '--exact 0 --bound .41 --radius 0', '--exact 0 --onsets --bound 1/0',
                     '--exact 0 --bound 0 --radius -.01', '--exact 0 --bound 0 --onsets --counts all',
                     '--exact 0 --radii --bounds', '--exact 0 --radius=.41 --bound .4',
                     '--exact 0 --bound 0', '--exact 0 --bound 0 --radius 0 --mode sign',
                     '--exact 0 --bound 0 --radius 0 --mode intersection', '--exact 0 --radius .1'):
            with patch('sys.argv', ['reader', *args.split()]), redirect_stderr(StringIO()), \
                    self.assertRaises(SystemExit) as err:
                main()
            self.assertEqual(err.exception.code, 2)

    def test_bad_selections(self):
        for option in (dict(site=('', 0)), dict(site=('narrow', .5)), dict(site=('narrow', 1)),
                       dict(site='xx'), dict(limit=-1), dict(limit=True), dict(order=True),
                       dict(order=0), dict(measurement='both'), dict(problem='all'), dict(mode='both'),
                       dict(order=13285, site=('lower', 0))):
            with self.assertRaises(ValueError):
                query(A, B, V, R, **option)

    def test_earlier_readers(self):
        from physics_first.ring_lag_plan_query import query as compare
        for mode in prior.MODES:
            p = A, B, V, R if mode == 'reading' else None, 'all', mode
            self.assertEqual(query(*p), compare(*p))

    def test_two_examples(self):
        # Exact, reading, sign, separate intersection, joint, bound alone.
        for kw in (dict(measurement='combined'), dict(horizontal='known')):
            self.assertEqual(costs(A, B, V, 0, **kw), '44x44x')
            self.assertEqual(costs(A, B, V, R, **kw), '4xxx4x')
            self.assertEqual(costs(A, B, V, R+TINY, **kw), '4xxxxx')
            # A full-circle reading keeps every match. Its intersection
            # with the sign list therefore has the same minimum as sign.
            self.assertEqual(costs(-E, E, W, H, **kw), '2x222x')
            self.assertEqual(costs(-E, E, W+TINY, 0, **kw), 'xxxxxx')
        self.assertEqual(costs(A, B, V, R), 'xxxxxx')
        self.assertEqual(costs(-E, E, W, E), 'xxxxxx')
        self.assertEqual(costs(-H, H, 0, H), '000000')

    def test_disjoint_and_signed_orders(self):
        lines = query(A, B, V, R, 'all', measurement='combined')
        self.assertIn('Separated for every sign and reading.', lines)
        self.assertIn('Extra matches from intersecting the separate lists · 3', lines)
        self.assertIn('A joint match requires η >0.025.', lines)
        lines = query(A, B, V, F('.0255'), 'all', measurement='combined', limit=3)
        self.assertIn('joint    orders 3    comparisons 3    disjoint 3', lines)
        self.assertEqual(lines.count('Common true sign negative · reading ℓ -0.175 µm'), 3)
        self.assertEqual(sum('link 76' in line for line in lines), 4)
        self.assertEqual(sum('link 69' in line for line in lines), 2)
        self.assertEqual(sum('saved counts (1, 1, 1, 1)' in line for line in lines), 6)

    def test_selected_order_or_map(self):
        for extra in (dict(order=13285), dict(site=['narrow', '0']),
                      dict(site=('narrow', F(3, 16))), dict(site=('narrow', '0.5'))):
            lines = query(A, B, V, R+TINY, 'all', measurement='combined', limit=0, **extra)
            self.assertIn('joint    orders 1    comparisons 1    disjoint 1', lines)
            self.assertFalse(any('Common true sign' in s for s in lines))

    def test_missing_links_and_screened_orders(self):
        for problem in ('pairs', 'original'):
            lines = query(A, B, V, R, mode='compare', problem=problem,
                          site=('upper', '.5'), measurement='combined')
            self.assertEqual(lines[-1], 'No signed circulation link on this map.')
        self.assertEqual(query(A, B, V, R, measurement='combined', order=1425),
                         ['No signed circulation link for order 1425.'])
        for opts in (dict(order=1), dict(order=481, horizontal='known'), dict(problem='original')):
            lines = query(-H, H, H, H, **opts)
            self.assertIn('No radius admits a joint match.', lines)
            self.assertIn('Separated for every sign and reading.', lines)
        self.assertEqual(costs(-H, H, H, H, problem='original', measurement='combined'), '000000')

    def test_radius_slices(self):
        lines = query(A, B, V, mode='radii', measurement='combined')
        self.assertEqual([s for s in lines if s.startswith('η ')],
                         ['η {0}', 'η (0, 0.025]', 'η (0.025, 0.4]'])
        for mode, expected in (('reading', ['4', 'fail', 'fail']), ('joint', ['4', '4', 'fail'])):
            self.assertEqual([s.split()[-1] for s in lines if s.startswith(mode+' ')], expected)
        lines = query(-A, -A, W, mode='radii', order=22)
        self.assertEqual([s for s in lines if s.startswith('η ')],
                         ['η {0}', 'η (0, 0.075]', 'η (0.075, 0.4]'])

    def test_bound_slices(self):
        for eta, cost in ((R, '4'), (R+TINY, 'fail')):
            lines = query(A, B, eta=eta, mode='bounds', measurement='combined')
            self.assertEqual([s for s in lines if s.startswith('ν ')],
                             ['ν {0}', 'ν (0, 0.2]', 'ν (0.2, 0.25]', 'ν (0.25, 0.4]'])
            self.assertEqual([s.split()[-1] for s in lines if s.startswith('joint ')],
                             ['0', '4', cost, 'fail'])

    def test_onsets(self):
        for v, last in ((W, 'never'), (V, '>0.025'), (V+TINY, '≥0')):
            lines = query(A, B, v, mode='onsets', measurement='combined')
            self.assertEqual(lines[5].split(), ['selection', '≥0', '≥0', '≥0', last])
            self.assertEqual(lines[6].split(), ['1425', '×', '3', '≥0', '≥0', '≥0', last])
        self.assertEqual(query(-P, -P, H, mode='onsets', order=13285)[5].split()[-1], '>0')
