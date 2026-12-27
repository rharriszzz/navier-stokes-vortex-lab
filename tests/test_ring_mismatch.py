"""R418. Boundary, construction, and isolated-reader tests."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_mismatch import (Corner, bounds, candidate, check, frontier, partition,
                                         regions, threshold, witness)
from physics_first.ring_mismatch_query import query
from physics_first.ring_unequal import Case, cases
from physics_first.ring_unequal import threshold as absolute

D = F(4, 5)
T = F(3, 4)
EPS = F(1, 10**18)
DS = (F(2, 3)+EPS, F(7, 10), T-EPS, T, T+EPS, D-EPS, D, D+EPS, F(9, 10), 1-EPS)
NARROW = Case('AB', -1, 0, 'separate', 'both', True)


def expected(c, d):
    if not F(2, 3) < d < 1:
        return None
    a = absolute(c, d)
    if a is None:
        return None
    w = 1-d
    if not c.gaps:
        return a, 0
    if c.need == 1:
        return a, (2*w if c.mode == 'common' else min(w, 3*d-2))
    return a, (2*w if d > D else 2*d-1)


class JointBounds(unittest.TestCase):
    def test_domain(self):
        for d, r, m in ((0, 0, 0), (D, -EPS, 0), (D, D/2+EPS, 0), (D, 0, D+EPS),
                        (D, 0, -EPS), (D, 0, 0.4), (D, True, 0), (D, 0, True)):
            with self.assertRaises(ValueError):
                check(d, r, m)
        check(1, F(1, 2), 1)

    def test_previous_bound(self):
        for c in cases():
            for d in (F(1, 4), F(2, 3), *DS, 1):
                self.assertEqual(bounds(c, d), expected(c, d))

    def test_no_room_at_ties(self):
        for c in cases():
            for d in DS:
                rule = bounds(c, d)
                if rule is None:
                    self.assertIsNone(witness(c, d, d/2, d))
                    continue
                self.assertIsNone(threshold(c, d, rule.radius))
                self.assertIsNone(witness(c, d, rule.radius, d))
                self.assertIsNone(witness(c, d, d/2, rule.mismatch))

    def test_arbitrarily_close(self):
        for c in cases():
            for d in DS:
                rule = bounds(c, d)
                if rule is None:
                    continue
                r, m = rule.radius + EPS/10, rule.mismatch + EPS/10
                self.assertEqual(threshold(c, d, r), rule.mismatch)
                p, a, b = witness(c, d, r, m)
                for phase, f, t in (a, b):
                    self.assertTrue(0 <= phase < d)
                    self.assertTrue(max(abs(f), abs(t)) <= r and abs(f-t) <= m)
                if c.mode == 'common':
                    self.assertEqual(a[1:], b[1:])

    def test_corner(self):
        for c in cases():
            self.assertEqual(partition(c), tuple(sorted(set(partition(c)))))
            for lo, hi, x in regions(c):
                v = frontier(c, x)
                w = candidate(c, x)
                if v is None:
                    self.assertIsNone(w)
                elif lo == hi:
                    self.assertEqual(tuple(f(x) for f in v[:2]), tuple(f(x) for f in w))
                else:
                    self.assertEqual(v[:2], w)

    def test_signed_result(self):
        self.assertEqual(bounds(NARROW, D), Corner(F(1, 10), F(1, 5)))
        self.assertEqual(bounds(NARROW, T), Corner(F(1, 8), F(1, 4)))
        self.assertEqual(bounds(NARROW, F(9, 10)), Corner(F(1, 20), F(1, 10)))
        for d in DS:
            value = bounds(NARROW, d)
            self.assertLessEqual(value.mismatch, F(1, 4))
            self.assertEqual(value.mismatch == F(1, 4), d == T)

    def test_common_shifts(self):
        c = Case('AB', -1, 0, 'common', 'both', True)
        self.assertIsNone(bounds(c, D))
        self.assertEqual(bounds(c, D+EPS), (1-D-EPS, 2*(1-D-EPS)))
        self.assertEqual(bounds(c, F(9, 10)), (F(1, 10), F(1, 5)))

    def test_twostep(self):
        c = Case('AC', -1, 1, 'separate', 'difference', True)
        self.assertIsNone(bounds(c, D))
        self.assertEqual(bounds(c, D-EPS).mismatch, F(3, 5)-2*EPS)
        self.assertEqual(bounds(c, D+EPS).mismatch, F(2, 5)-2*EPS)
        self.assertEqual(bounds(c, T), (F(1, 4), F(1, 2)))

    def test_signed_unwrapped(self):
        c = Case('AB', -1, 1, 'separate', 'both', True)
        d = F(39, 50)
        # A mismatch greater than half a spacing cannot be replaced by
        # the shorter of the two circular distances between phases.
        self.assertIsNone(witness(c, d, d/2, d/2))
        _, *pair = witness(c, d, d/2, d)
        self.assertGreater(max(abs(f-b) for _, f, b in pair), d/2)

    def test_both_or_difference(self):
        for c in cases():
            if c.kept != 'both':
                continue
            q = Case(c.family, c.df, c.db, c.mode, 'difference', c.gaps)
            for d in DS:
                self.assertEqual(bounds(c, d), bounds(q, d))

    def test_matched_references(self):
        for c, d in product(cases(), DS):
            self.assertIsNone(witness(c, d, d/2, 0))

    def test_no_gaps(self):
        for c in cases():
            if not c.gaps:
                for d in DS:
                    self.assertIn(threshold(c, d, d/2), (0, None))


class Reader(unittest.TestCase):
    def test_narrow(self):
        lines = query(D)
        self.assertIn('3 orders need radius > 1/10 µm and mismatch > 1/5 µm.', lines)
        self.assertIn('[0, 1/5] µm mismatch    0 orders    0 comparisons', lines)
        self.assertIn('(1/5, 4/5] µm mismatch    3 orders    3 comparisons', lines)

    def test_example(self):
        lines = query(D, radius=F(101, 1000), mismatch=F(201, 1000), order=13285, horizontal='known')
        self.assertEqual(lines[-4].split('    x ')[1][0], '0')
        self.assertIn('difference -803/4000', lines[-2])
        self.assertEqual(lines[-3], lines[-1])
        self.assertIn('steps (0, 2, 0, -1)', lines[-1])

    def test_zero(self):
        lines = query(D, gaps=False, measurement='position')
        self.assertIn('{0} µm mismatch    0 orders    0 comparisons', lines)
        self.assertIn('(0, 4/5] µm mismatch    56 orders    56 comparisons', lines)

    def test_slices(self):
        lines = query(F(9, 10), measurement='position')
        self.assertIn('(1/10, 1/5] µm mismatch    36 orders    36 comparisons', lines)
        lines = query(F(7, 10), measurement='position', horizontal='known')
        self.assertIn('(1/10, 2/5] µm mismatch    16 orders    16 comparisons', lines)

    def test_original(self):
        for m in ('position', 'combined'):
            self.assertIn('No conflict', query(D, measurement=m, problem='original')[-1])

    def test_no_link(self):
        self.assertIn('No signed circulation link', query(D, site=('upper', '0.0'))[-1])

    def test_invalid(self):
        for arg in ({'mode': 'fixed'}, {'kept': 'none'}, {'radius': D},
                    {'mismatch': -EPS}, {'gaps': 1}, {'order': 22}, {'limit': -1}):
            with self.assertRaises(ValueError):
                query(D, **arg)


if __name__ == '__main__':
    unittest.main()
