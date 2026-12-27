"""R421. Boundary checks, constructions and reader. All lengths in exact µm."""
import argparse
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_coupling import SELECTIONS, possible as old, read
from physics_first.ring_signs import Bounds, REPORTS, agrees, branches, possible
from physics_first.ring_signs_query import length, query
from physics_first.ring_signs_regions import (SPACINGS, holds, pieces, profile, reduce_rule,
                                               slice_at, square)
from tests.test_ring_lag import CASES, D

E = F(1, 10**30)
HIGH = F(9, 10)
CLOSE = {177, 1425}
HIDDEN = {481, 1577}
OTHER = {22, 1893, 2205}
REPORT = ('reported', 'reported')
CHANGES = tuple(sorted({d+t for d in SPACINGS for t in (-E, 0, E) if F(2, 3) < d+t < 1}))


def found(d, r, v, kept='both', gaps=True, signs=REPORT, horizontal='hidden'):
    return {g for g, pair in CASES.items() if possible(pair, d, r, v, kept, gaps, horizontal, *signs)}


class Conditions(unittest.TestCase):
    def test_spacing_and_zero(self):
        for d, (k, gaps) in product((E, F(1, 2), F(2, 3)-E, F(2, 3), F(1)), SELECTIONS):
            self.assertFalse(found(d, d/2, d/2, k, gaps))
        for sx, sy in REPORTS:
            if 'zero' in (sx, sy):
                self.assertFalse(found(HIGH, HIGH/2, HIGH/2, signs=(sx, sy)))
        for d in CHANGES:
            self.assertFalse(found(d, 0, d/2))
            self.assertFalse(found(d, d/2, 0))

    def test_signs_are_answers(self):
        for a, b in product((-E, 0, E), repeat=2):
            self.assertTrue(agrees('hidden', a, b))
            self.assertEqual(agrees('reported', a, b), a == b)
            for key, value in (('zero', 0), ('positive', E), ('negative', -E)):
                self.assertEqual(agrees(key, a, b), a == b == value)

    def test_positive_allowances(self):
        for d, kept in product(CHANGES, ('difference', 'both')):
            tiny = min(E, (1-d)/4)
            self.assertEqual(found(d, tiny, tiny, kept, False), CLOSE | HIDDEN)
            self.assertFalse(found(d, tiny, tiny, kept, True))
            self.assertEqual(found(d, tiny, tiny, kept, True, ('hidden', 'hidden')), CLOSE | HIDDEN)
            self.assertFalse(found(d, tiny, tiny, kept, True, ('reported', 'hidden')))
            self.assertEqual(found(d, tiny, tiny, kept, True, ('hidden', 'reported')), HIDDEN)

    def test_spacing_near_one(self):
        # Fixed small allowances can cross the shrinking diagonal before δ reaches one.
        self.assertFalse(found(1-2*E, E, E, 'difference'))
        self.assertEqual(found(1-E, E, E, 'difference'), HIDDEN)
        self.assertFalse(found(1-E, E, E, 'both'))
        self.assertFalse(found(F(1), E, E, 'difference'))

    def test_one_sign_at_a_time(self):
        w = 1-D
        for r, v in product((w, w+E), repeat=2):
            self.assertEqual(found(D, r, v, signs=('reported', 'hidden')),
                             CLOSE | HIDDEN if r > w else set())
            self.assertEqual(found(D, r, v, signs=('hidden', 'reported')),
                             CLOSE | HIDDEN if v > w else HIDDEN)
            self.assertEqual(found(D, r, v), (CLOSE if min(r, v) > w else set())
                             | (HIDDEN if r > w else set()))

    def test_difference_loses_information(self):
        for d in CHANGES:
            r = (1-d)/2
            self.assertFalse(found(d, r, r, 'difference'))
            self.assertEqual(found(d, r, r+E, 'difference'), HIDDEN)
            self.assertFalse(found(d, r, r+E, 'both'))
            self.assertFalse(found(d, r, r+E, 'difference', horizontal='known'))

    def test_both_directions_no_gaps(self):
        for d in CHANGES:
            w = 1-d
            self.assertEqual(found(d, w, d/2, gaps=False), CLOSE | HIDDEN)
            self.assertEqual(found(d, w+E, w, gaps=False), CLOSE | HIDDEN | {2205})
            self.assertEqual(found(d, w+E, w+E, gaps=False), set(CASES))
            self.assertEqual(found(d, w+E, E, gaps=False, signs=('reported', 'hidden')), set(CASES))

    def test_two_step_boundary(self):
        for d in CHANGES:
            t = 2*(1-d)
            self.assertEqual(found(d, d/2, d/2), set(CASES) if d > D else CLOSE | HIDDEN)
            if d > D:
                for r, v in product((t-E, t, t+E, d/2), repeat=2):
                    self.assertEqual(found(d, r, v) & OTHER, OTHER if min(r, v) > t else set())

    def test_reported_answers_select_different_pairs(self):
        for k, other in (('positive', 22), ('negative', 1893)):
            self.assertEqual(found(HIGH, HIGH/2, HIGH/2, signs=(k, 'positive')),
                             CLOSE | HIDDEN | {other})
            self.assertEqual(found(HIGH, HIGH/2, HIGH/2, signs=(k, 'negative')), set(CASES))
        self.assertEqual(found(D, E, E, 'both', False, ('negative', 'positive')), {1425, 1577})

    def test_upper_diagonal(self):
        for d, n, r in ((F(7, 10), 177, F(1, 5)), (HIGH, 22, F(2, 5))):
            contact = d-(1-d)-r
            for diff in (-E, F(0), E):
                result = found(d, r, contact+diff, 'difference', False, ('negative', 'positive'))
                self.assertEqual(n in result, diff > 0)

    def test_hidden_matches_r420(self):
        for d, (k, gaps) in product(CHANGES, SELECTIONS):
            for r, v in ((E, E), (1-d, E), (d/2, d/2)):
                expected = {g for g, pair in CASES.items() if old(pair, d, r, v, k, gaps)}
                self.assertEqual(found(d, r, v, k, gaps, ('hidden', 'hidden')), expected)

    def test_half_step_lag_is_negative(self):
        for d in CHANGES:
            for left, right in ((0, d/2), (d/2, 0)):
                lag = (right-left+d/2) % d-d/2
                self.assertEqual(lag, -d/2)
                self.assertTrue(agrees('negative', lag, -E))
                self.assertFalse(agrees('positive', lag, E))

    def test_actual_readings_at_transitions(self):
        for d, (k, gaps), (sx, sy) in product(CHANGES, SELECTIONS, (REPORT, ('negative', 'positive'))):
            for pair in CASES.values():
                xab = possible(pair, d, d/2, d/2, k, gaps, 'hidden', sx, sy)
                if xab:
                    x, a, b = xab
                    self.assertTrue(agrees(sx, a.shift, b.shift) and agrees(sy, a.lag, b.lag))
                    for t in (a, b):
                        self.assertTrue(-d/2 <= t.lag < d/2 and abs(t.shift) <= d/2)
                        self.assertEqual((t.facing+t.lag) % d, t.far)
                    for reverse in (False, True):
                        self.assertEqual(read(*pair[:2], d, x[0], a).saved(k, gaps, reverse),
                                         read(*pair[2:], d, x[1], b).saved(k, gaps, reverse))

    def test_bounds_and_construction_reject_contact(self):
        b = Bounds(F(0), F(0), F(1, 5))
        self.assertFalse(b.admits(F(1, 10), F(1, 10)))
        self.assertTrue(b.admits(F(1, 10), F(1, 10)+E))
        branch = branches(CASES[1425], D, 'both', True)[0]
        with self.assertRaises(ValueError):
            branch.first.realize(D, 0, 0)

    def test_regions(self):
        labels = set()
        for _, _, d in pieces(SPACINGS):
            for name, (r, v) in square(d).items():
                self.assertEqual(profile(d, r, v), name)
                labels.add(name)
                for a, b, t in slice_at(d, r):
                    self.assertEqual(a+b, 2*t)
                    self.assertEqual(profile(d, r, t), profile(d, r, (a+9*b)/10))
                    self.assertEqual(profile(d, r, t), profile(d, r, (b+9*a)/10))
        labels.remove('off')
        self.assertEqual(len(labels), 17)
        wanted = frozenset(x for x in labels if 'R' in x or 'L' in x or 'T' in x)
        term = reduce_rule(tuple(sorted(labels)), wanted)
        self.assertEqual(term, 'R|L|T')
        self.assertEqual(wanted, {x for x in labels if holds(term, x)})

    def test_validation(self):
        for args in ((.8, 0, 0), (0, 0, 0), (1, True, 0), (D, -E, E), (D, 0, D/2+E),
                     (D, 0, 0, 'raw'), (D, 0, 0, 'both', 1), (D, E, E, 'both', True, 'x')):
            with self.assertRaises(ValueError):
                possible(CASES[22], *args)
        with self.assertRaises(ValueError):
            agrees('unspecified', 1, 1)
        self.assertIsNone(possible((0, 8, 4, 3), D, E, E))


class Reader(unittest.TestCase):
    def test_overview(self):
        lines = query(D, gaps=True, shift_sign='reported', lag_sign='reported')
        self.assertEqual(lines[3:], ['  16 comparisons if ρ > 1/5 and ν > 1/5',
                                     '  20 comparisons if ρ + ν > 1/5'])

    def test_counts(self):
        for x, test, expected in (('known', 'position', 16), ('hidden', 'position', 36),
                                  ('known', 'combined', 3), ('hidden', 'combined', 3)):
            lines = query(D, D/2, D/2, 'both', True, x, *REPORT, measurement=test, limit=0)
            self.assertTrue(lines[-1].endswith(f'orders {expected}    comparisons {expected}'))

    def test_narrow_record(self):
        t = F(201, 1000)
        lines = query(D, t, t, 'both', True, 'known', *REPORT, measurement='combined', order=13285)
        self.assertEqual(lines[5], lines[7])
        self.assertIn('start (-1, 0)    gaps (1, 1, 1, 1)    s negative, λ negative', lines[-1])
        self.assertIn('15 → 23', lines[4])
        self.assertIn('0 → 23', lines[6])

    def test_two_slices(self):
        for axis in ('radius', 'lag'):
            lines = query(D, gaps=True, shift_sign='reported', lag_sign='reported',
                          **{axis: F(101, 1000)})
            self.assertTrue(any('{99/1000}' in line and line.endswith('comparisons 0') for line in lines))
            self.assertTrue(any('(99/1000, 1/5)' in line and line.endswith('comparisons 20')
                                for line in lines))

    def test_missing_link_and_no_conflict(self):
        self.assertEqual(query(D, measurement='combined', site=('upper', '.5'))[-1],
                         'No signed circulation link on this map.')
        for args in ({'shift_sign': 'zero'}, {'problem': 'original'}, {'lag_sign': 'zero'},
                     {'horizontal': 'known', 'order': 481}, {'gaps': True, 'order': 2205}):
            self.assertEqual(query(D, **args)[-1], 'No conflict for any allowed bounds.')
        self.assertTrue(query(1, 0, 0)[-1].endswith('comparisons 0'))

    def test_invalid_query(self):
        for args in ({'order': 0}, {'order': True}, {'limit': -1}, {'limit': False},
                     {'lag_sign': '+'}, {'shift_sign': 's'}, {'site': ('lower',)},
                     {'measurement': 'wrong'}, {'site': ('upper', '.75')}, {'lag': -E}):
            with self.assertRaises(ValueError):
                query(D, **args)
        for bad in ('inf', 'nan', '1/0', '1/'):
            with self.assertRaises(argparse.ArgumentTypeError):
                length(bad)
        self.assertEqual(length('.8'), length('4/5'))


if __name__ == '__main__':
    unittest.main()
