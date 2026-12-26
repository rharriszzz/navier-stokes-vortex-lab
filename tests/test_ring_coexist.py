"""R398. Verify conditional intervals, separation and compatibility enumeration."""
from fractions import Fraction as F
from itertools import combinations, product
import unittest

from physics_first.ring_coexist import endpoint, inside, maximal, primitive, separation, together
from physics_first.ring_consistent import dot


def sections(a, b, h, costs):
    # A vertex of a planar rectangle cut by one line is on an edge.
    result = []
    for i in range(2):
        j = 1-i
        for s in (-1, 1):
            x = list(h)
            x[i] += s*4*costs[i]
            if a[j]:
                x[j] = -F(a[i]*x[i], a[j])
                if inside(x, h, costs):
                    result.append(dot(x, b))
            elif not a[i]*x[i]:
                result.extend(b[i]*x[i]+b[j]*(h[j]+t*4*costs[j]) for t in (-1, 1))
    return result


class ExactRanges(unittest.TestCase):
    def test_scaling(self):
        self.assertEqual(primitive((0, -6, 4)), (0, 3, -2))
        self.assertEqual(primitive((0, 0)), (0, 0))

    def test_all_rectangles(self):
        for a, b, h, costs in product(product(range(-1, 2), repeat=2), product(range(-1, 2), repeat=2),
                                      ((0, 0), (4, 2), (-2, 3), (5, -5)), ((1, 1), (0, 1), (1, 0))):
            points = sections(a, b, h, costs)
            if not points:
                self.assertIsNotNone(separation(a, b, h, costs))
                continue
            r = together(a, b, h, costs)
            self.assertEqual((r.low, r.high), (min(points), max(points)))
            possible = min(points) <= 0 <= max(points)
            self.assertEqual(r.solution is not None, possible)
            self.assertEqual(r.exclusion is not None, not possible)

    def test_proportional(self):
        r = together((2, -4), (-3, 6), (7, 4), (1, 1))
        self.assertEqual((r.low, r.high), (0, 0))
        self.assertEqual(r.solution[0], 2*r.solution[1])

    def test_flat(self):
        r = together((0, 0), (0, 0), (1, 2), (0, 1))
        self.assertEqual(r.solution, (1, 2))

    def test_touch(self):
        r = together((1, 1), (1, -1), (4, 2), (1, 1))
        self.assertEqual(r.solution, (0, 0))
        self.assertEqual(r.low, 0)

    def test_almost_touching(self):
        e = F(1, 10**80)
        r = together((1, 1), (1, -1), (4+e, 2), (1, 1))
        self.assertIsNone(r.solution)
        self.assertEqual(r.low, 2*e)
        self.assertEqual(r.exclusion, (2*e, 1, 1))

    def test_distinct_individually(self):
        a, b, h, q = (1, 1), (1, -1), (5, 0), (1, 1)
        for i, j, s in product((1, -1), (1, -1), (0, 1)):
            u, v = tuple(i*x for x in a), tuple(j*x for x in b)
            r = together(u, v, h, q) if not s else together(v, u, h, q)
            self.assertIsNone(r.solution)
            self.assertEqual(r.exclusion[0], 2)

    def test_three_terms(self):
        a, b, h, q = (1, 2, 1), (2, 1, -1), (2, -1, 2), (1, 1, 1)
        r = together(a, b, h, q)
        self.assertTrue(r.low < 0 < r.high)
        self.assertEqual((dot(a, r.solution), dot(b, r.solution)), (0, 0))

    def test_inconsistent_triangle(self):
        # Three constraints t=0, u=0, t+u=v at v=1 meet in pairs only.
        rows = ((1, 0, 0), (0, 1, 0), (1, 1, -1))
        for a, b in combinations(rows, 2):
            r = together(a, b, (0, 0, 1), (1, 1, 0))
            self.assertIsNotNone(r.solution)
            self.assertEqual(sum(dot(v, r.solution)==0 for v in rows), 2)

    def test_bad_inputs(self):
        for args in [((1,), (2,), (8,), (1,), 1), ((1,), (1,), (0,), (-1,), 1),
                     ((1,), (1,), (0,), (1,), 0)]:
            with self.assertRaises(ValueError):
                endpoint(*args)


class Enumeration(unittest.TestCase):
    def test_all_graphs_of_five(self):
        edges = list(combinations(range(5), 2))
        sets = [frozenset(x) for k in range(1, 6) for x in combinations(range(5), k)]
        for mask in range(1 << len(edges)):
            graph = {i: set() for i in range(5)}
            for bit, (i, j) in enumerate(edges):
                if mask & (1 << bit):
                    graph[i].add(j)
                    graph[j].add(i)
            candidates = [s for s in sets if all(s-{i} <= graph[i] for i in s)]
            expected = {s for s in candidates if not any(s < y for y in candidates)}
            result = list(maximal(graph))
            self.assertEqual(len(result), len(expected))
            self.assertEqual(set(result), expected)


class Constructions(unittest.TestCase):
    def test_three_way_exclusion_keeps_residual_cost(self):
        from physics_first.ring_coexist_sets import families
        # Pairs intersect, but x=0, y=0, x+y=z+e have no joint solution.
        forms = {1:(1,0,0,0,0,0,0), 2:(0,1,0,0,0,0,0), 3:(1,1,-1,0,0,0,-1)}
        graph = {i:set(forms)-{i} for i in forms}
        h, q = (0,0,1,0,0,0,0), (1,1,0,0,0,0,F(1,8))
        cand, cuts, solutions = families(forms, graph, h, q)
        self.assertEqual(cand, [set(forms)])
        self.assertEqual(cuts[(1,2,3)][1], F(1,2))
        self.assertEqual(set(solutions), {frozenset(g) for g in combinations(forms,2)})
        for ids, x in solutions.items():
            self.assertTrue(inside(x, h, q))
            self.assertEqual({i for i, v in forms.items() if not dot(v, x)}, ids)

    def test_missing_certificate_is_not_a_rejection(self):
        from physics_first.ring_coexist_sets import families
        forms = {1:(1,0,0,0,0,0,1)}
        # Only the residual can move.
        with self.assertRaisesRegex(ValueError, 'no certificate'):
            families(forms, {1:set()}, (1,0,0,0,0,0,0), (0,0,0,0,0,0,1))

    def test_change_pivots(self):
        from physics_first.ring_coexist_sets import construct
        x = construct([(1,1,0,0,0,0)], (2,1,0,0,0,0), (0,1,0,0,0,0))
        self.assertEqual(x[:2], (2,-2))

    def test_empty_and_identity(self):
        from physics_first.ring_coexist_sets import families
        h, q = (1,2,3,4,5,6), (1,1,1,1,1,1)
        for forms, graph in [({}, {}), ({1:(0,)*6}, {1:set()})]:
            cand, cuts, solved = families(forms, graph, h, q)
            self.assertEqual(cand, [set(forms)])
            self.assertFalse(cuts)
            self.assertEqual(solved, {frozenset(forms):h})
