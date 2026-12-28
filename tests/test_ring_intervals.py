"""R423 endpoint, construction and reader regression tests."""
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import product
import unittest
from unittest.mock import patch

from physics_first.ring_coupling import Layout, read
from physics_first.ring_intervals import COUNTS, branches, compatible, possible, saved
from physics_first.ring_intervals_query import condition, main, query
from physics_first.ring_intervals_regions import RULES, TESTS, holds, profile, reflect, separation, slice_at
from tests.test_ring_gaps import D, E, PAIRS, TINY, W

H = D/2
NARROW = PAIRS[1425]


def matches(a, b, lag=E, choice='two', d=D, horizontal='hidden'):
    return {n for n, pair in PAIRS.items() if possible(pair, d, a, b, lag, choice, horizontal)}


class Construction(unittest.TestCase):
    def test_record_fields_and_reversal(self):
        phase = Layout(F(0), F(0), E, F(0))
        original = read(0, 23, D, 'A', phase)
        other = read(0, 23, D, 'A', Layout(E, 2*E, -E, E))
        self.assertEqual(tuple(COUNTS), ('none', 'lower', 'two', 'all'))
        for key, indices in COUNTS.items():
            self.assertEqual(saved(original, key), saved(other, key))
            self.assertEqual(saved(original, key, True), saved(read(23, 0, D, 'A', phase), key))
            r = original._replace(gaps=(1, 2, 3, 4))
            self.assertEqual(saved(r, key), (r.steps, r.start, tuple(1+i for i in indices)))

    def test_compatible_cells(self):
        # A = (1,1), B = (1,2), C = (2,1)
        self.assertEqual(compatible('AA', 'AA'), tuple(COUNTS))
        self.assertEqual(compatible('AA', 'BC'), ('none', 'lower', 'two'))
        self.assertEqual(compatible('AA', 'AB'), ('none', 'lower'))
        self.assertEqual(compatible('AA', 'CA'), ('none',))

    def test_validate(self):
        for args in ((0, 0, 0, 0), (2, 0, 0, 0), (.8, 0, 0, E),
                     (D, -H-TINY, 0, 0), (D, 0, H+TINY, E), (D, E, 0, E),
                     (D, 0, 0, -E), (D, 0, 0, H+TINY), (D, 0, 0, .01),
                     (D, 0., 0, E), (D, 0, False, E), (D, 0, 0, E, 'far'),
                     (D, 0, 0, E, 'all', 'free')):
            with self.assertRaises(ValueError, msg=args):
                possible(NARROW, *args)

    def test_movements_alone(self):
        for d, key in product((TINY, F(1, 2), F(2, 3), F(1)), COUNTS):
            self.assertFalse(matches(-d/2, d/2, d/2, key, d))
        self.assertIsNone(possible((0, 23, 23, 0), D, -H, H, H))

    def test_zero_bound_or_exact_zero(self):
        for key in COUNTS:
            self.assertFalse(matches(-H, H, 0, key))
            self.assertFalse(matches(0, 0, H, key))

    def test_distinct_shifts_can_be_necessary(self):
        paths = branches(NARROW, D, TINY)['all']
        admitted = [r for r in paths if r.admits(-TINY, TINY)]
        self.assertTrue(admitted)
        for r in admitted:
            self.assertEqual((r.min_b, r.max_a), (0, 0))
            self.assertFalse(r.admits(0, TINY))
            self.assertFalse(r.admits(-TINY, 0))
            with self.assertRaises(ValueError):
                r.first.realize(D, F(0), F(0), TINY)
        item = possible(NARROW, D, -TINY, TINY, TINY, 'all')
        self.assertLess(item.a.shift*item.b.shift, 0)

    def test_dominance_and_order(self):
        for pair, v in product(PAIRS.values(), (E, W, W+TINY, H)):
            for paths in branches(pair, D, v).values():
                for p, q in zip(paths, paths[1:]):
                    self.assertLess(p.min_b, q.min_b)
                    self.assertLess(p.max_a, q.max_a)

    def test_known_horizontal(self):
        unknown = matches(-H, H, H, 'none')
        self.assertEqual(unknown, set(PAIRS))
        self.assertEqual(unknown-matches(-H, H, H, 'none', horizontal='known'), {481, 1577})

    def test_endpoints_included(self):
        for t in (-H, H):
            item = possible(NARROW, D, t, t, TINY)
            self.assertEqual((item.a.shift, item.b.shift), (t, t))
            self.assertFalse(matches(t, t, H, 'all'))
            self.assertTrue(matches(max(-H, t-TINY), min(H, t+TINY), TINY, 'all'))

    def test_asymmetric_choice(self):
        self.assertEqual(matches(-W, 0, E, 'none'), {1425, 1577})
        self.assertFalse(matches(-W, 0, H, 'lower'))
        self.assertEqual(matches(0, W, E, 'lower'), {177, 481})
        self.assertFalse(matches(0, W, H, 'two'))

    def test_arbitrarily_small_crossings(self):
        for d, key in product((F(2, 3)+TINY, D, 1-TINY), COUNTS):
            self.assertEqual(matches(-TINY/2, TINY/3, TINY, key, d), {177, 481, 1425, 1577})
            for endpoint in (d-1, 1-d):
                self.assertFalse(matches(endpoint, endpoint, d/2, 'two', d))
                hits = matches(endpoint-TINY/4, endpoint+TINY/4, TINY, 'all', d)
                self.assertIn(1425 if endpoint > 0 else 177, hits)
                self.assertEqual(1425 in hits, endpoint > 0 or endpoint+TINY/4 > 2-3*d)

    def test_exact_shift(self):
        for d in (F(7, 10), F(3, 4), F(3, 4)+TINY, D, D+TINY, F(9, 10)):
            t, w, h = 3*d-2, 1-d, d/2
            for u, sign in product((w, (t+w)/2, t, 2*w, h), (-1, 1)):
                if u > h:
                    continue
                s = u*sign
                result = matches(s, s, TINY, 'all', d)
                self.assertEqual(bool(result), w < u < t)
                self.assertEqual(1425 in result, -t < s < -w or s > 2*w)

    def test_cross_or_touch_positive_contact(self):
        self.assertEqual(matches(W-E, W+E, E, 'all'), {177, 481, 1425, 1577})
        self.assertEqual(matches(W, W+2*E, E, 'all'), {177, 481})
        self.assertFalse(matches(W-2*E, W, H, 'all'))

    def test_lag_and_spacing_contacts(self):
        for offset in (-TINY, 0, TINY):
            result = matches(F(3, 10), H, W+offset, 'all', F(9, 10))
            self.assertEqual(2205 in result, offset > 0)
            result = matches(0, F(3, 10), F(3, 10), 'two', F(3, 4)+offset)
            self.assertEqual(22 in result, offset > 0)
            result = matches(F(-1, 3), F(-1, 3), F(1, 15)+offset, 'none', F(7, 10))
            self.assertEqual(22 in result, offset > 0)


class Rules(unittest.TestCase):
    def test_widest_separating_interval(self):
        for d, choice, mode in product((F(2, 3)+TINY, F(7, 10), F(3, 4), D, D+TINY, 1-TINY),
                                       COUNTS, ('position', 'combined')):
            spans = separation(d, choice, mode)
            width = 0 if (choice, mode) == ('none', 'position') else 1-d
            self.assertEqual(max(b-a for a, b in spans), width)
            for a, b in spans:
                self.assertTrue(-d/2 <= a <= b <= d/2)
                found = matches(a, b, d/2, choice, d)
                self.assertFalse(found if mode == 'position' else 1425 in found)

    def test_partly_overlapping_ranges(self):
        d = F(7, 10)
        spans = separation(d, 'all', 'combined')
        self.assertEqual(spans[:2], ((-d/2, F(-1, 10)), (F(-3, 10), 0)))
        for a, b in spans[:2]:
            self.assertNotIn(1425, matches(a, b, d/2, 'all', d))
        self.assertIn(1425, matches(-d/2, 0, TINY, 'all', d))

    def test_reflections(self):
        self.assertEqual(len(TESTS), 17)
        self.assertEqual(len(RULES), 28)
        for rule in RULES.values():
            self.assertEqual(reflect(reflect(rule)), rule)
            for a, b in ((-H, -W), (-E, H), (0, W), (W, W+E)):
                self.assertEqual(holds(rule, profile(D, a, b, H)),
                                 holds(reflect(rule), profile(D, -b, -a, H)))

    def test_nonpositive_and_inactive(self):
        for d, v in ((D, 0), (F(2, 3), E), (1, E)):
            self.assertFalse(profile(d, -E, E, v))

    def test_slices_retain_contacts(self):
        self.assertEqual(list(slice_at(D, H, None, E)), [(H, H, H)])
        for args in ((None, H, E), (-H, None, E), (-H, H, None)):
            rows = list(slice_at(D, *args))
            self.assertEqual(rows[-1], (H, H, H))
            self.assertIn((W, W, W), rows)
            for i, (a, b, t) in enumerate(rows):
                self.assertEqual(b, rows[min(i+1, len(rows)-1)][0])
                self.assertEqual(a == b, i % 2 == 0)
                self.assertEqual(t, (a+b)/2)
        for args in ((None, None, E), (-H, H, E)):
            with self.assertRaises(ValueError):
                slice_at(D, *args)

    def test_condition_removes_impossible_terms(self):
        self.assertEqual(condition(RULES[22, 'all'], D), '')
        self.assertEqual(condition(RULES[22, 'two'], F(3, 4)), '')
        self.assertIn('ν > 1/5', condition(RULES[22, 'two'], D))
        self.assertEqual(condition(RULES[1425, 'none'], D), 'a < 0 or b > 1/5')


class Reader(unittest.TestCase):
    def test_complete_ranges_only_for_overall_pairs(self):
        lines = query(D, choice='all')
        self.assertIn('    [-2/5, -2/5]    [-1/5, 0]    [0, 1/5]    [2/5, 2/5]', lines)
        lines = query(D, choice='none', measurement='combined')
        self.assertTrue(lines[3].endswith('fits inside [0, 1/5]'))
        for args in (dict(problem='original'), dict(site=['narrow', 0]), dict(order=13285)):
            self.assertNotIn('fits inside', ' '.join(query(D, **args)))

    def test_compare_choices(self):
        lines = query(D, 0, 2*E, E, 'compare')
        self.assertIn('width 1/500', lines[2])
        self.assertEqual([r.split()[0] for r in lines[3:]], list(COUNTS))
        self.assertEqual([r.split()[-1] for r in lines[3:]], ['16', '16', '0', '0'])

    def test_example_and_signed_assignments(self):
        lines = query(D, -E, E, E, 'all', 'known', measurement='combined',
                      site=['narrow', 0], order=13285)
        self.assertIn('comparisons 1    disjoint 1', lines[3])
        self.assertEqual(lines[6], lines[8])
        self.assertIn('saved counts (2, 1, 2, 1)', lines[6])
        self.assertIn('link 76    product 1/1', lines[-2])
        self.assertIn('link 76    product 1/2', lines[-1])

    def test_known_counts_and_example_limit(self):
        for x, answer in (('hidden', '36    disjoint 30'), ('known', '16    disjoint 10')):
            lines = query(D, -E, E, E, horizontal=x, limit=0)
            self.assertEqual(len(lines), 4)
            self.assertTrue(lines[-1].endswith('comparisons '+answer))
        self.assertEqual(len(query(D, -E, E, E, limit=2)), 14)

    def test_original_and_missing_links(self):
        lines = query(D, -H, H, H, 'none', problem='original')
        self.assertIn('eligible orders 1380', lines[0])
        self.assertIn('comparisons 0', lines[-1])
        lines = query(D, -H, H, H, measurement='combined', site=('upper', '0.5'))
        self.assertEqual(lines[-1], 'No signed circulation link on this map.')
        self.assertEqual(query(D, -H, H, H, measurement='combined', order=1425),
                         ['No signed circulation link for order 1425.'])

    def test_contacts_and_rules(self):
        lines = query(D, -E, None, E, 'all')
        self.assertIn('b {0}    orders 0', lines[6])
        self.assertIn('b (0, 1/5)    orders 36', lines[7])
        self.assertIn('  36 if a < -1/5 or a < 0 and b > 0 or b > 1/5', query(D)[5:])
        self.assertIn('No conflict', query(F(2, 3))[-1])

    def test_invalid_selection(self):
        for args in (dict(limit=-1), dict(limit=True), dict(problem='all'), dict(measurement='any'),
                     dict(order=True), dict(order=0), dict(order=99999), dict(site=('', 0)),
                     dict(site=['narrow']), dict(site=('narrow', .5)), dict(site=('missing', 0)),
                     dict(choice='compare'), dict(a=0), dict(lag=0), dict(b=0)):
            with self.assertRaises(ValueError, msg=args):
                query(D, **args)

    def test_command_line(self):
        out = StringIO()
        with patch('sys.argv', ['reader', '--increment', '.8', '--exact=-3/10', '--lag-bound', '.001',
                                '--counts', 'all', '--measurement', 'combined']), redirect_stdout(out):
            main()
        self.assertIn('width 0    ν 1/1000    orders 3', out.getvalue())
        for flags in (['--exact', '0', '--a', '0'], ['--counts', 'two', '--compare'],
                      ['--b', '1/0'], ['--a', '0', '--b', '-.1'], ['--compare']):
            with patch('sys.argv', ['reader', '--increment', '.8', *flags]), redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as stop:
                    main()
                self.assertEqual(stop.exception.code, 2)
