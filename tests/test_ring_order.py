"""Exact interval orders and independent brute-force checks on all 3-by-3 graphs."""
from fractions import Fraction as F
from itertools import combinations, product
import unittest

from physics_first.ring_order import Magnitude, matching, reason, relation, validate
from physics_first.ring_order_inputs import classify


def change(x, a=0, b=1, cost=1, k='A', side='facing'):
    return Magnitude.measured((k, '0.0'), side, a, b, F(x), F(cost))


class Orders(unittest.TestCase):
    def test_absolute_range(self):
        for x in range(-6, 7):
            a = change(x)
            self.assertEqual((a.value, a.low, a.high), (abs(x), max(0, abs(x)-4), abs(x)+4))
            self.assertEqual(a, change(-x, 1, 0))

    def test_known_zero(self):
        zero = change(0, 1, 1, 0)
        self.assertEqual(reason(zero, change(-1)), 'zero')
        self.assertEqual(reason(zero, zero), 'zero')
        self.assertEqual(reason(change(1), zero), 'possible')
        self.assertEqual(reason(change(5), zero), 'excluded')

    def test_edge_reversal_and_nonreuse(self):
        a = change(9)
        self.assertEqual(reason(a, change(-9, 1, 0)), 'shared')
        self.assertEqual(reason(a, change(-9, 1, 0, k='B')), 'central')
        self.assertEqual(reason(a, change(-9, 1, 0, side='far')), 'central')
        with self.assertRaises(ValueError):
            reason(a, change(10))

    def test_boundaries(self):
        a = change(12)
        cases = [(3, 'excluded'), (4, 'possible'), (11, 'possible'),
                 (12, 'central'), (20, 'central'), (21, 'strict')]
        for x, goal in cases:
            self.assertEqual(reason(a, change(-x, b=3)), goal)

    def test_two_coordinates(self):
        a = change(-12)
        for x, y, level in [(25, 35, 3), (12, 35, 2), (25, 8, 1), (12, 3, 0)]:
            v = change(x, b=3), change(y, b=4)
            self.assertEqual(relation((a, a), v)[0], level)
            self.assertEqual(relation((a, a), v[::-1])[0], level)

    def test_invalid_edges(self):
        for args in [(1, 0, 0, 0), (0, 0, 0, 1), (1, 0, 2, 0), (1, -1, 4, 1), (0, 0, 5, 1)]:
            with self.assertRaises(ValueError):
                change(*args)

    def test_fixed_and_open_groups(self):
        self.assertEqual(classify('original', {'index': '0', 'decision': 'pass'}), 'unchanged')
        self.assertEqual(classify('original', {'index': '1', 'decision': 'unresolved'}), 'open')
        self.assertEqual(classify('pairs', {'band': 'open', 'outcomes': 'pass_fail'}), 'other')
        with self.assertRaises(ValueError):
            classify('pairs', {'band': 'incompatible', 'outcomes': 'pass_pass'})


class Certificates(unittest.TestCase):
    def test_all_three_by_three_graphs(self):
        universe = list(product(range(3), repeat=2))
        for mask in range(512):
            links = [(a, b) for k, (a, b) in enumerate(universe) if mask & (1 << k)]
            graph = {i: [j for a, j in links if a == i] for i in range(3)}
            match, (left, right) = matching(graph)
            maximum = max(n for n in range(4) for subset in combinations(links, n)
                          if len({a for a, _ in subset}) == len({b for _, b in subset}) == n)
            self.assertEqual(len(match), maximum)
            self.assertEqual(len(left)+len(right), maximum)
            self.assertTrue(all(i in left or j in right for i, j in links))

    def test_augmenting_path(self):
        m, cover = matching({1: [1, 2], 2: [1]})
        self.assertEqual(m, {1: 2, 2: 1})
        self.assertEqual(cover, ({1, 2}, set()))

    def test_both_sides_of_cover(self):
        g = {1: [7], 2: [7], 3: [8, 9]}
        self.assertEqual(matching(g)[1], ({3}, {7}))

    def test_invalid_certificates(self):
        g = {1: [1], 2: [1, 2]}
        for m, c in [({1: 1, 2: 1}, ({1, 2}, set())), ({1: 1}, (set(), {1})),
                     ({1: 2}, (set(), {1, 2})), ({1: 1}, (set(), {1, 2}))]:
            with self.assertRaises(ValueError):
                validate(g, m, c)

    def test_empty(self):
        self.assertEqual(matching({}), ({}, (set(), set())))
        self.assertEqual(matching({0: [], 1: []}), ({}, (set(), set())))
