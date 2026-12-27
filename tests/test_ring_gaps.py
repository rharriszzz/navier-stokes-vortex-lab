"""R422 method, sharp boundary and public reader regression tests."""
import argparse
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first import ring_signs as previous
from physics_first.ring_coupling import Layout, read
from physics_first.ring_gaps import (CHOICES, MODES, SELECTIONS, SIGNS, answer, compatible,
                                     cost, possible, saved)
from physics_first.ring_gaps_query import condition, length, query
from physics_first.ring_gaps_regions import expression, profile, slice_at, square
from physics_first.ring_signs_regions import SPACINGS, holds

D = F(4, 5)
W = 1-D
E = F(1, 1000)
TINY = F(1, 10**30)
MINIMUM = ('lower', 'upper')
FULL = ('both', 'both')
PAIRS = {22: (3, 19, 23, 0), 177: (4, 23, 0, 23), 481: (9, 13, 0, 13),
         1425: (15, 23, 0, 23), 1577: (17, 21, 0, 21),
         1893: (19, 20, 0, 23), 2205: (19, 23, 0, 23)}


def matches(n, r, v, modes=MINIMUM, sx='reported', d=D, h='hidden'):
    return possible(PAIRS[n], d, r, v, *modes, sx, h)


class Readings(unittest.TestCase):
    def test_all_answer_types(self):
        self.assertEqual([answer((1, 2), m) for m in MODES], ['', '1', '2', 'no', '1 2'])
        self.assertEqual([answer((2, 1), m) for m in MODES], ['', '2', '1', 'no', '2 1'])
        self.assertEqual(answer((1, 1), 'equal'), 'yes')
        self.assertEqual(cost(*FULL), (4, 0))
        self.assertEqual(cost('equal', 'both'), (2, 1))
        self.assertEqual(cost('none', 'equal'), (0, 1))
        self.assertEqual(len(CHOICES), 25)
        self.assertEqual(len(SELECTIONS), 100)

    def test_only_saved_answers_matter(self):
        self.assertEqual(set(compatible('AB', 'BC')),
                         set(product(('none', 'lower'), ('none', 'equal'))))
        self.assertEqual(set(compatible('CA', 'AB')),
                         set(product(('none', 'upper'), ('none', 'lower'))))
        for a in previous.TARGETS:
            self.assertEqual(compatible(a, a), CHOICES)

    def test_no_hidden_offset_in_saved_record(self):
        a = Layout(F(0), F(0), E, F(0))
        b = Layout(E, 2*E, 3*E, E)
        ra, rb = read(0, 23, D, 'A', a), read(0, 23, D, 'A', b)
        for modes in CHOICES:
            self.assertEqual(saved(ra, a, *modes), saved(rb, b, *modes))
            self.assertEqual(saved(ra, a, *modes, reverse=True),
                             saved(read(23, 0, D, 'A', a), a, *modes))
        self.assertEqual(len({saved(ra, a._replace(shift=q), *FULL) for q in (-E, 0, E)}), 3)

    def test_equality_can_miss_a_swap(self):
        for n, modes, side in ((1425, ('equal', 'both'), 0), (177, ('both', 'equal'), 2)):
            cells, a, b = matches(n, TINY, TINY, modes)
            i, j, k, l = PAIRS[n]
            first, last = read(i, j, D, cells[0], a), read(k, l, D, cells[1], b)
            self.assertEqual(saved(first, a, *modes), saved(last, b, *modes))
            self.assertEqual({t.gaps[side:side+2] for t in (first, last)}, {(1, 2), (2, 1)})
            self.assertNotEqual(saved(first, a, *MINIMUM), saved(last, b, *MINIMUM))

    def test_ties_on_all_three_reference_levels(self):
        for d in (F(7, 10), F(3, 4), D, F(9, 10)):
            h = d/2
            for s, t in product((-h, 0, h), (-1, 0, 1)):
                p = (t-s+h) % d
                q = (p+h) % d
                layout = Layout(p, q, F(s), -h)
                raw = read(0, 23, d, 'A', layout)
                marks = [min(range(-5, 6), key=lambda k: (abs(v-s-p-k*d), -k)) for v in (-1, 0, 1)]
                self.assertEqual(raw.gaps[:2], (marks[1]-marks[0], marks[2]-marks[1]))
                self.assertEqual(raw.start[0], (h-p)//d-marks[1])
                self.assertEqual(t-s-p-marks[t+1]*d, -h)

    def test_invalid_selections(self):
        for args in ((D, -E, E), (D, E, D/2+E), (D, D/2+E, 0), (D, 0., E), (.8, E, E),
                     (0, 0, 0), (2, E, E), (D, E, E, 'span'), (D, E, E, 'none', True),
                     (D, E, E, *FULL, 'hidden'), (D, E, E, *FULL, 'negative', 'different')):
            with self.assertRaises(ValueError):
                possible(PAIRS[22], *args)
        with self.assertRaises(ValueError):
            cost('both', 'one')
        with self.assertRaises(ValueError):
            answer((1, 2), 'span')


class Boundaries(unittest.TestCase):
    def test_exact_spacing_and_zero_controls(self):
        for n, modes in product(PAIRS, CHOICES):
            for d in (TINY, F(1, 2), F(2, 3), F(1)):
                self.assertIsNone(matches(n, d/2, d/2, modes, d=d))
            self.assertIsNone(matches(n, 0, D/2, modes))
            self.assertIsNone(matches(n, D/2, 0, modes))
            self.assertIsNone(matches(n, D/2, D/2, modes, 'zero'))

    def test_arbitrarily_small_offsets_near_both_ends(self):
        for d in (F(2, 3)+TINY, 1-TINY):
            w = 1-d
            excess = min(w, d/2-w)/100
            for n in (177, 481, 1425, 1577):
                self.assertTrue(matches(n, excess, excess, ('none', 'none'), d=d))
                self.assertIsNone(matches(n, w, d/2, d=d))
                self.assertTrue(matches(n, w+excess, excess, FULL, d=d))

    def test_specific_center_directions(self):
        for n, modes in product(PAIRS, CHOICES):
            neg = matches(n, W, D/2, modes, 'negative')
            pos = matches(n, W, D/2, modes, 'positive')
            self.assertEqual(bool(neg), n in (1425, 1577) and modes[0] not in ('lower', 'both'))
            self.assertEqual(bool(pos), n in (177, 481) and modes[1] not in ('upper', 'both'))
            self.assertEqual(bool(matches(n, W, D/2, modes)), bool(neg or pos))

    def test_positive_excess_and_lag_contact(self):
        for n in PAIRS:
            self.assertIsNone(matches(n, W, D/2))
            self.assertEqual(bool(matches(n, W+TINY, W)), n not in (22, 1893))
            self.assertTrue(matches(n, W+TINY, W+TINY))
            self.assertEqual(bool(matches(n, D/2, D/2, FULL)), n in (177, 481, 1425, 1577))

    def test_three_quarters_is_strict(self):
        for n, delta in product((22, 1893), (-TINY, 0, TINY)):
            d = F(3, 4)+delta
            self.assertEqual(bool(matches(n, F(3, 10), F(3, 10), d=d)), delta > 0)

    def test_extra_radius_cut(self):
        d = F(31, 40)
        for diff in (-TINY, 0, TINY):
            self.assertEqual(bool(matches(22, 3*d-2+diff, F(1, 4), ('upper', 'equal'),
                                          'negative', d)), diff > 0)

    def test_diagonal_contact(self):
        for diff in (-TINY, 0, TINY):
            self.assertEqual(bool(matches(22, F(1, 3), F(1, 15)+diff, ('none', 'equal'),
                                          'negative', F(7, 10))), diff > 0)

    def test_both_double_thresholds(self):
        d = F(9, 10)
        w2 = 2*(1-d)
        for n, r, v in product((22, 1893, 2205), (w2, w2+TINY, d/2), (w2, w2+TINY, d/2)):
            self.assertEqual(bool(matches(n, r, v, FULL, d=d)), r > w2 and v > w2)

    def test_horizontal_choice(self):
        for n in PAIRS:
            self.assertEqual(bool(matches(n, D/2, D/2, h='known')), n not in (481, 1577))

    def test_control_constructions(self):
        for n, mode, sx, d in product(PAIRS, ('none', 'both'), SIGNS, (F(7, 10), D, F(9, 10))):
            for r, v in ((E, E), (1-d, d/2), (d/2, E), (d/2, d/2)):
                before = previous.possible(PAIRS[n], d, r, v, 'both', mode == 'both',
                                           'hidden', sx, 'hidden')
                self.assertEqual(bool(matches(n, r, v, (mode, mode), sx, d)), bool(before))

    def test_profiles_and_slices(self):
        self.assertIn((F(13, 40),)*3, tuple(slice_at(F(31, 40), F(1, 4), 'radius')))
        self.assertIn((W,)*3, tuple(slice_at(D, W+E, 'lag')))
        self.assertNotIn('Q', profile(F(3, 4), W, W))
        self.assertIn('Q', profile(F(3, 4)+TINY, W, W))
        with self.assertRaises(ValueError):
            slice_at(D, W, 'unknown')

    def test_reduction(self):
        labels = tuple(sorted(set().union(*(square(d) for d in SPACINGS)) - {'off'}))
        for rule in ('always', 'never', 'RLQ', 'UV|LPQ', 'LU|RTP', 'RL|RT'):
            active = frozenset(c for c in labels if holds(rule, c))
            reduced = expression(labels, active)
            self.assertEqual(active, {c for c in labels if holds(reduced, c)})
        with self.assertRaises(ValueError):
            expression(('R', 'RL'), frozenset(('R',)))


class Reader(unittest.TestCase):
    def test_fixed_choice(self):
        lines = query(D, facing='lower', far='upper')
        self.assertIn('  46 comparisons if ρ > 1/5', lines)
        self.assertIn('  20 comparisons if ρ > 1/5 and ν > 1/5', lines)
        self.assertIsNone(condition('UV', D))
        self.assertEqual(condition('RLQ', D), 'if ρ > 1/5 and ν > 1/5')
        self.assertIsNone(condition('RLQ', F(3, 4)))

    def test_matrix(self):
        self.assertEqual(query(D, W, D/2, matrix=True)[-1],
                         '  facing lower    far upper    counts 2    equality answers 0')
        self.assertIn('No choice separates', query(D, W+E, E, matrix=True)[-1])
        self.assertIn('facing lower    far none', query(D, W, E, matrix=True, measurement='combined')[-1])
        self.assertIn('facing none    far none', query(D, 0, E, matrix=True)[-1])

    def test_narrow_example(self):
        lines = query(D, E, E, 'equal', 'both', measurement='combined', site=('narrow', '0'),
                      order=13285)
        self.assertIn('Narrow 0 mm', lines[0])
        self.assertEqual(lines[5], lines[7])
        self.assertIn('s negative    facing equal no    far both 1 2', lines[5])
        self.assertIn('link 76    product 1/1', lines[-2])
        self.assertIn('link 76    product 1/2', lines[-1])
        self.assertIn('comparisons 0', query(D, W, E, 'lower', measurement='combined')[-1])
        self.assertIn('comparisons 3', query(D, W+E, E, *FULL, measurement='combined', limit=0)[-1])

    def test_missing_and_separated(self):
        self.assertIn('No signed circulation link', query(D, W, E, site=('upper', '.5'),
                                                         measurement='combined')[-1])
        self.assertIn('No conflict', query(D, problem='original')[-1])
        self.assertIn('No conflict', query(D, shift_sign='zero')[-1])
        self.assertIn('No conflict', query(D, order=481, horizontal='known')[-1])
        self.assertIn('No conflict', query(1)[-1])
        self.assertIn('comparisons 0', query(D, E, E, order=1)[-1])

    def test_slices(self):
        lines = query(D, lag=E, facing='lower', far='upper')
        self.assertTrue(any('ρ {1/5}' in r and r.endswith('comparisons 0') for r in lines))
        self.assertTrue(any('ρ (1/5, 2/5)' in r and r.endswith('comparisons 46') for r in lines))
        lines = query(D, radius=W+E, facing='lower', far='upper')
        self.assertTrue(any('ν {1/5}' in r and r.endswith('comparisons 46') for r in lines))
        self.assertTrue(lines[-1].endswith('comparisons 66'))

    def test_invalid_queries(self):
        for opts in (dict(site=('wide', '0.125')), dict(site=('narrow',)), dict(site=('wide', .5)),
                     dict(order=0), dict(order=1, measurement='combined'), dict(problem='new'),
                     dict(measurement='circulation'), dict(shift_sign='hidden'), dict(limit=-1),
                     dict(limit=True), dict(radius=.2), dict(lag=1), dict(matrix=True),
                     dict(matrix=True, radius=W, lag=W, facing='equal')):
            with self.assertRaises(ValueError):
                query(D, **opts)
        for s in ('nan', '1/0', '1/2/3'):
            with self.assertRaises(argparse.ArgumentTypeError):
                length(s)
        self.assertEqual(length('4/5'), length('0.8'))


if __name__ == '__main__':
    unittest.main()
