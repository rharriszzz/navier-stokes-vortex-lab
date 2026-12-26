"""R397. Small exact examples with and without shared numerical terms."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_consistent import NAMES, budget, compare, dot, motion, subtract


def bank(*values):
    return tuple(map(F, values))+(F(0),)*(len(NAMES)-len(values))


class Motions(unittest.TestCase):
    def test_fixed_and_reverse(self):
        for i, j in product(range(5), repeat=2):
            self.assertEqual(motion(i, j), tuple(-x for x in motion(j, i)))
            self.assertEqual(any(motion(i, j)), i != j)
            self.assertEqual(sum(map(abs, motion(i, j)[6:])), int(i != j))

    def test_oblique(self):
        x = motion(2, 3)
        self.assertEqual(x[:6], (-1, -1, 0, -1, 1, 0))
        self.assertEqual(x[NAMES.index('e23')], 1)

    def test_transverse(self):
        self.assertEqual(motion(4, 3)[:6], (0, -2, 0, 0, 1, -1))
        self.assertEqual(motion(1, 2)[:6], (2, 0, -1, 1, 0, 0))

    def test_unlisted(self):
        with self.assertRaises(ValueError):
            motion(-1, 0)
        with self.assertRaises(ValueError):
            subtract((1,), (2,), 0)
        with self.assertRaises(ValueError):
            compare(bank(), bank(), 1, bank(), bank(-1))


class NumericalTerms(unittest.TestCase):
    def test_same_error_cancels(self):
        r = compare(bank(1, 1), bank(1), 1, bank(2, 5), bank(2, 1))
        self.assertEqual((r.difference, r.separate, r.cost, r.saved), (5, 5, 1, (4, 0, 0)))
        self.assertFalse(r.possible)
        self.assertEqual(r.gap, 1)
        self.assertIsNone(r.reading)

    def test_closed_boundary(self):
        r = compare(bank(1, 1), bank(1), 1, bank(2, 4), bank(2, 1))
        self.assertTrue(r.possible)
        self.assertEqual((r.gap, r.multiplier, r.reading), (0, 4, 2))

    def test_proportional_error(self):
        r = compare(bank(2), bank(1), -1, bank(-3), bank(1))
        self.assertEqual((r.cost, r.multiplier, r.reading), (3, 3, 0))

    def test_zero_radius(self):
        r = compare(bank(1), bank(1), 1, bank(8), bank(3))
        self.assertEqual((r.reading, r.cost, r.multiplier), (8, 0, 0))
        q = compare(bank(1), bank(), 1, bank(8), bank())
        self.assertFalse(q.possible)
        self.assertIsNone(q.multiplier)

    def test_reused_edge(self):
        v = motion(3, 1)
        c, q = bank(2, -4), (F(1),)*16
        r = compare(v, motion(1, 3), -1, c, q)
        self.assertEqual((r.cost, r.saved), (0, (4, 4, 2)))
        self.assertEqual(r.reading, dot(v, c))
        self.assertEqual(r.separate, 2*budget(v, q))

    def test_near_boundary(self):
        tiny = F(1, 10**75)
        for delta in (tiny, -tiny):
            r = compare(bank(1), bank(), 1, bank(-4+delta), bank(1))
            self.assertEqual(r.possible, delta > 0)
            self.assertEqual(r.gap, -delta)

    def test_box_corners(self):
        c, q = bank(5, 3, -2), bank(1, F(1, 2), F(1, 5))
        values = [tuple(z+s*4*r for z, s, r in zip(c, signs, q))
                  for signs in product((-1, 1), repeat=3)]
        w = [bank(*x) for x in product((-1, 0, 1), repeat=3)]
        for a, b, k in product(w, w, (-1, 1)):
            r = compare(a, b, k, c, q)
            differences = [sum((x-y*k)*z for x, y, z in zip(a, b, v)) for v in values]
            lo, hi = min(differences), max(differences)
            self.assertEqual((lo, hi), (r.difference-4*r.cost, r.difference+4*r.cost))
            self.assertEqual(r.possible, lo <= 0 <= hi)
