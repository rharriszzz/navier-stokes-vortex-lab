"""R419. Test the analytic cases, sharp endpoints and reader using exact arithmetic."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_components import Axis
from physics_first.ring_lag import (FINE, MODES, PATTERNS, SELECTIONS, local, onset, parts,
                                    patterns, possible, supports)
from physics_first.ring_lag_query import query

A = F(3, 4)
D = F(4, 5)
E = F(1, 10**18)
SPACINGS = (FINE+E, F(7, 10), A-E, A, A+E, F(39, 50), D-E, D, D+E, F(9, 10), 1-E)
CASES = {22: (3, 19, 23, 0), 177: (4, 23, 0, 23), 481: (9, 13, 0, 13),
         1425: (15, 23, 0, 23), 1577: (17, 21, 0, 21), 1893: (19, 20, 0, 23),
         2205: (19, 23, 0, 23)}


def expected(d, lag, ref):
    if ref == 'both' or not FINE < d < 1:
        return set()
    w, span = 1-d, 3*d-2
    p = lag % d
    regular = (p != d-w and (p != span or d > A))
    if ref == 'none':
        found = {22, 481, 1577, 1893}
        if regular:
            found.update((177, 1425))
        if p > max(span, 2*w):
            found.add(2205)
        return found
    if not p or (p == span and A <= d <= D):
        return set()
    if ref == 'facing':
        found = {22, 177, 481}
        if not regular:
            found.remove(177)
        if p == w and d < A:
            found.remove(22)
    else:
        found = {1425, 1577, 1893}
        if not regular:
            found.remove(1425)
        if p == w and d < A:
            found.remove(1893)
    return found


def active(d, mode, q, kept='none', ref='none', h='hidden'):
    return {n for n, pair in CASES.items() if possible(pair, d, mode, q, kept, ref, h)}


class Phase(unittest.TestCase):
    def test_exact_conditions(self):
        for d in SPACINGS:
            for lo, hi, mid in parts(d, 'fixed'):
                for q in {mid, (lo+7*hi)/8, (hi+7*lo)/8}:
                    for ref in ('none', 'facing', 'far', 'both'):
                        self.assertEqual(active(d, 'fixed', q, ref=ref), expected(d, q, ref))
                        self.assertEqual(active(d, 'fixed', q, ref=ref, h='known'),
                                         expected(d, q, ref)-{481, 1577})

    def test_any_positive(self):
        for d, mode in product(SPACINGS, MODES[1:]):
            for radius in (E/100, d/4, d/2):
                for ref, found in (('none', set(CASES)), ('facing', {22, 177, 481}),
                                   ('far', {1425, 1577, 1893}), ('both', set())):
                    self.assertEqual(active(d, mode, radius, ref=ref), found)

    def test_common_alignment(self):
        for d, mode in product(SPACINGS, MODES):
            self.assertEqual(active(d, mode, F(0)), set(CASES)-{2205})
            for kept, ref in SELECTIONS:
                if (kept, ref) != ('none', 'none'):
                    self.assertFalse(active(d, mode, F(0), kept, ref))

    def test_exterior(self):
        for d, mode in product((F(1, 10**18), F(1, 2), FINE, 1), MODES):
            for _, _, q in parts(d, mode):
                self.assertFalse(supports(d, mode, q))
                self.assertFalse(active(d, mode, q))

    def test_shift_values(self):
        for d in SPACINGS:
            for _, _, q in parts(d, 'fixed'):
                for z, p in local(d, q).items():
                    self.assertEqual((p.facing+q) % d, p.far)
                    self.assertEqual(p.lag, q)
                    for name, v in zip(z, p[:2], strict=True):
                        self.assertEqual(PATTERNS[name], Axis.at(d, v))

    def test_lag_sign(self):
        self.assertEqual(patterns(CASES[2205]), ('AABC',))
        for d in SPACINGS:
            delta = min(3*d-2, 2-2*d)
            self.assertIn(2205, active(d, 'fixed', -delta+E/100))
            self.assertNotIn(2205, active(d, 'fixed', -delta))
            self.assertNotIn(2205, active(d, 'fixed', E))

    def test_half_mark(self):
        for d in SPACINGS:
            self.assertEqual(set(local(d, -d/2)), set(local(d, d/2)))
            for side in ('facing', 'far'):
                self.assertEqual(bool(active(d, 'fixed', d/2, ref=side)), d != D)

    def test_infima(self):
        for mode in MODES[1:]:
            for k in CASES:
                self.assertEqual(onset(CASES[k], D, mode), (0, k != 2205))
                self.assertEqual(onset(CASES[k], D, mode, ref='far'),
                                 (0, False) if k in (1425, 1577, 1893) else None)

    def test_starting_heights(self):
        for pair, kept in product(CASES.values(), ('difference', 'both')):
            self.assertFalse(patterns(pair, kept))

    def test_no_signed_gap_failure_facing(self):
        self.assertFalse(patterns(CASES[1425], ref='facing'))
        self.assertTrue(patterns(CASES[1425], ref='far'))

    def test_invalid(self):
        for mode, q in (('common', -E), ('fixed', -D), ('fixed', 0.1), ('other', 0)):
            with self.assertRaises(ValueError):
                possible(CASES[22], D, mode, q)
        with self.assertRaises(ValueError):
            onset(CASES[22], D, 'fixed')
        with self.assertRaises(ValueError):
            possible(CASES[22], D, 'fixed', 0, horizontal='different')


class Reader(unittest.TestCase):
    def test_ranges(self):
        lines = query(D)
        self.assertIn('(-2/5, -1/5)    orders 66    comparisons 66', lines)
        self.assertIn('{-1/5}    orders 50    comparisons 50', lines)
        self.assertIn('{0}    orders 56    comparisons 56', lines)
        self.assertIn('{2/5}    orders 56    comparisons 56', lines)

    def test_new_match(self):
        lines = query(D, amount=-E, order=2205)
        self.assertIn('z cells AABC', lines[3])
        self.assertIn('start (-1, 1)', lines[4])
        self.assertIn('start (0, 0)', lines[6])
        self.assertEqual(lines[5], lines[7])
        self.assertIn('comparisons 0', query(D, amount=E, order=2205)[-1])

    def test_narrow(self):
        lines = query(D, amount=-F(1, 1000), measurement='combined', ref='far', order=13285)
        self.assertIn('equal (0,)    steps (0, 2, 0, -1)', lines[-1])
        self.assertEqual(lines[-1], lines[-3])
        self.assertIn('No conflict', query(D, mode='common', measurement='combined', ref='facing')[-1])

    def test_allowance(self):
        self.assertIn('bound > 0', query(D, mode='common', ref='far')[-1])
        self.assertIn('bound ≥ 0', query(A, mode='separate')[-1])

    def test_no_link(self):
        self.assertIn('No signed circulation link', query(D, measurement='combined', site=('upper', '0.0'))[-1])

    def test_original(self):
        for m in ('position', 'combined'):
            self.assertIn('No conflict', query(D, mode='separate', problem='original', measurement=m)[-1])

    def test_invalid(self):
        for arg in ({'kept': 'one'}, {'ref': 'all'}, {'mode': 'common', 'amount': -E},
                    {'horizontal': 'bound'}, {'limit': -1}, {'order': 2205, 'measurement': 'combined'}):
            with self.assertRaises(ValueError):
                query(D, **arg)


if __name__ == '__main__':
    unittest.main()
