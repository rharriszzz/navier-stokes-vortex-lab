"""R399. Independent small minima, exact ties and coverage at every event."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations, product
import unittest

from physics_first.ring_allowance import Limit, active, check, largest, minimum, single, sweep
from physics_first.ring_coexist_inputs import Link
from physics_first.ring_coexist_check import certificate
from physics_first.ring_consistent import dot


def direct(rows, center, cost):
    """In two dimensions the solution is the plane, a line, or the origin."""
    a, b = center
    u, v = cost
    if any(i*y != j*x for (i, j), (x, y) in combinations(rows, 2)):
        if (a and not u) or (b and not v):
            return None
        return max(F(abs(a), u) if u else 0, F(abs(b), v) if v else 0)
    i, j = next((r for r in rows if any(r)), (0, 0))
    distance, allowance = abs(i*a+j*b), abs(i)*u+abs(j)*v
    return F(distance, allowance) if allowance else None if distance else F(0)


class ExactMinima(unittest.TestCase):
    def test_rectangles(self):
        vectors = list(product(range(-1, 2), repeat=2))
        for rows, h, q in product(product(vectors, repeat=2), ((0,0), (4,2), (-2,3), (5,-5)),
                                  ((1,1), (2,1), (0,1), (1,0), (0,0))):
            target = direct(rows, h, q)
            if target is None:
                with self.assertRaisesRegex(ValueError, 'no finite multiplier'):
                    minimum(rows, h, q)
            else:
                result = minimum(rows, h, q)
                self.assertEqual(result.factor, target)
                check(rows, h, q, result)

    def test_empty(self):
        self.assertEqual(minimum([], (2, 3), (1, 0)), Limit(0, (2, 3), ()))
        self.assertEqual(single((0,), (1,), (0,)), 0)
        with self.assertRaisesRegex(ValueError, 'fixed'):
            single((1,), (1,), (0,))

    def test_residual_is_indispensable(self):
        row = (1, 0, 0, 0, 0, 0, -1)
        h, q = (1, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, F(1, 3))
        r = minimum([row], h, q)
        self.assertEqual((r.factor, r.values[-1]), (3, 1))
        self.assertEqual(r.factor, single(row, h, q))

    def test_small_residual_affects_exact_endpoint(self):
        e = F(1, 10**75)
        r = minimum([(1, -1)], (4+e, 0), (1, e))
        self.assertEqual(r.factor, (4+e)/(1+e))
        self.assertLess(r.factor, 4)
        self.assertEqual(r.values[0], e*r.factor)
        self.assertGreater(minimum([(1, -1)], (4+e, 0), (1, 0)).factor, 4)

    def test_joint_minimum_above_individual(self):
        a, b = (1, 1), (1, -1)
        self.assertEqual([single(row, (4,0), (1,1)) for row in (a,b)], [2, 2])
        r = minimum((a, b), (4,0), (1,1))
        self.assertEqual((r.factor, r.weights), (4, (1, 1)))

    def test_zero_cost_and_redundant_equations(self):
        rows = [(1, 2, 0), (0, 0, 0), (2, 4, 0), (-1, -2, 0)]
        r = minimum(rows, (-5, 1, 6), (0, 1, 1))
        self.assertEqual(r.factor, F(3, 2))
        self.assertEqual(r.values, (-5, F(5, 2), 6))
        self.assertEqual(minimum(reversed(rows), (-5, 1, 6), (0, 1, 1)).factor, r.factor)

    def test_three_needed(self):
        rows = [(1, 0, 0), (0, 1, 0), (1, 1, -1)]
        h, q = (0, 0, 3), (2, 2, 1)
        self.assertTrue(all(minimum(pair, h, q).factor <= 1 for pair in combinations(rows, 2)))
        r = minimum(rows, h, q)
        self.assertEqual(r.factor, 3)
        self.assertTrue(all(r.weights))

    def test_corrupt_certificates(self):
        rows, h, q = [(1, 1), (1, -1)], (3, 0), (1, 1)
        r = minimum(rows, h, q)
        for invalid in (replace(r, values=(0, 1)), replace(r, factor=2), replace(r, factor=4),
                        replace(r, weights=(1, 0)), replace(r, weights=(0, 0)),
                        replace(r, weights=(-1, -1))):
            with self.assertRaises(ValueError):
                check(rows, h, q, invalid)

    def test_bad_input(self):
        with self.assertRaisesRegex(ValueError, 'negative cost'):
            single((1,), (1,), (-1,))
        for args in (([], (1,), (-1,)), ([(1, 2)], (1,), (0,)), ([(1,)], (1,), (0, 1))):
            with self.assertRaises(ValueError):
                minimum(*args)


class Sweep(unittest.TestCase):
    def test_every_subset_at_and_between_contacts(self):
        forms = dict(enumerate([(1, 0), (0, 1), (1, 1), (1, -1), (2, 3), (0, 0)], 1))
        full = [frozenset(forms)]
        for h, q in product(((0, 0), (4, 3), (-2, 3), (1, 1)), ((1, 1), (2, 1))):
            subsets = {frozenset(g):direct([forms[i] for i in g], h, q)
                       for k in range(7) for g in combinations(forms, k)}
            proofs = sweep(forms, full, h, q)
            for p in proofs:
                self.assertEqual(p.limit.factor, subsets[p.equations])
                self.assertEqual(p.limit.factor, subsets[p.support])
            points = sorted(set(subsets.values()) | {0, 1, 2, 3, 4})
            for t in points + [F(a+b, 2) for a, b in zip(points, points[1:])]:
                feasible = {g for g, v in subsets.items() if v <= t}
                expected = {g for g in feasible if not any(g < v for v in feasible)}
                actual = [proofs[i-1] for i in active(proofs, t)]
                self.assertEqual({p.equations for p in actual}, expected)
                for p in actual:
                    self.assertEqual(p.equations, {i for i, r in forms.items() if not dot(r, p.limit.values)})

    def test_prior_exclusion(self):
        forms = {1:(1, 1), 2:(1, -1)}
        sections = [frozenset([1]), frozenset([2])]
        h, q = (5, 0), (1, 1)
        proofs = sweep(forms, sections, h, q)
        self.assertEqual([len(active(proofs, t)) for t in (0, 2, F(5, 2), 4)], [1, 1, 2, 2])
        with self.assertRaisesRegex(ValueError, 'larger multiplier'):
            sweep(forms, [frozenset(forms)], h, q)
        with self.assertRaisesRegex(ValueError, 'starting cover'):
            sweep(forms, sections[:1], h, q)

    def test_no_links(self):
        empty = frozenset()
        self.assertEqual(largest([empty, empty]), [empty])
        self.assertEqual(active(sweep({}, [empty], (2,), (0,)), 0), [1])

    def test_shared_equation_reverses_both_changes(self):
        link = Link(5, 9, 'both', ((1,), (-2,)), ((-1,), (2,)), ((0,), (0,)))
        self.assertEqual(link.read('facing', (3,)), (3, 3))
        self.assertEqual(link.read('far', (3,)), (-6, -6))
        normal = replace(link, orientation='same')
        self.assertEqual(normal.read('far', (3,)), (-6, 6))

    def test_disjoint_objective(self):
        data = [(1, 5), (1, 6), (1, 7), (2, 6), (3, 7)]
        links = {i: Link(a, b, 'same', (), (), ()) for i, (a,b) in enumerate(data)}
        r = certificate(links, [0, 1, 2, 3])
        s = certificate(links, [0, 3, 4])
        self.assertEqual((r['count'], r['disjoint']), (4, 2))
        self.assertEqual((s['count'], s['disjoint']), (3, 3))
