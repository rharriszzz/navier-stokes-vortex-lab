"""R396. Manufactured interval geometry with ties and known orientation."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_ambiguity import (BOTH, NEGATE, ORIENTATIONS, Span, allowed, centers,
                                          coordinate, integer_units, meet, orientations, shared, witness)


class Geometry(unittest.TestCase):
    def test_magnitude_zero(self):
        self.assertEqual(Span(-2, 5).absolute(), (0, 7))
        self.assertEqual(Span(2, 2).absolute(), (0, 4))
        self.assertEqual(Span(-3, 1).absolute(), (2, 4))
        self.assertEqual(Span(0, 0).absolute(), (0, 0))

    def test_touching(self):
        self.assertEqual(meet((-7, -2), (-2, 12)), (-2, -2))
        self.assertIsNone(meet((-7, -2), (-1, 3)))
        self.assertEqual(coordinate(Span(-6, 3), Span(5, 2)), {-1: (-7, -3)})

    def test_small_integer_grid(self):
        candidates = [Span(x, e) for x, e in product(range(-5, 6), range(4))]
        for a, b in product(candidates, repeat=2):
            x = set(range(a.center-a.radius, a.center+a.radius+1))
            y = set(range(b.center-b.radius, b.center+b.radius+1))
            result = coordinate(a, b)
            for s in (-1, 1):
                common = x & {s*z for z in y}
                self.assertEqual(result.get(s), (min(common), max(common)) if common else None)
            self.assertEqual(bool(result), bool(set(map(abs, x)) & set(map(abs, y))))

    def test_scale_round_trip(self):
        data = {1: dict(facing='-2/13', facing_cost='1/32', far='2/19', far_cost='1/17'),
                2: dict(facing='-5/7', facing_cost='1/36', far='0', far_cost='0.0')}
        unit, boxes = integer_units(data)
        for i, (a, b) in boxes.items():
            self.assertEqual(F(a.center, unit), F(data[i]['facing']))
            self.assertEqual(F(b.radius, 4*unit), F(data[i]['far_cost']))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Span(0, -1)
        with self.assertRaises(ValueError):
            Span(0, 1).limits(0)
        with self.assertRaises(ValueError):
            allowed('unlisted')

    def test_shared_side_ignores_order(self):
        a = dict(case='A', width_mm='0.5', first='6', second='12')
        b = dict(case='A', width_mm='0.5', first='7', second='11')
        self.assertEqual(shared(a, b), 2)
        self.assertEqual(shared(a, {**b, 'width_mm':'0.0'}), 0)
        self.assertEqual(shared(a, {**b, 'second':'10'}), 1)
        self.assertEqual(shared(a, {**b, 'first':'10', 'second':'10'}), 0)


class Orientations(unittest.TestCase):
    def example(self, problem, a, g):
        result = orientations(a, g)
        return witness(problem, a, g, result, 1)

    def test_known_reference(self):
        a = (Span(9, 2), Span(-5, 1))
        g = tuple(x.reverse() for x in a)
        self.assertEqual(set(orientations(a, g)), {NEGATE})
        self.assertEqual(self.example('original', a, g)['signed'], 0)
        self.assertEqual(self.example('pairs', a, g)['signed'], 1)
        self.assertEqual(self.example('pairs', a, g)['signed_center'], 1)

    def test_one_reversal_forbidden(self):
        a = (Span(9, 2), Span(-5, 1))
        g = (Span(-9, 2), Span(-5, 1))
        result = self.example('pairs', a, g)
        self.assertEqual(result['signed'], 0)
        self.assertEqual(result['absolute_center'], 1)
        self.assertEqual(result['chosen'], 'facing')

    def test_point_of_contact(self):
        a = (Span(4, 2), Span(-4, 1))
        b = (Span(8, 2), Span(-2, 1))
        result = self.example('pairs', a, b)
        self.assertEqual((result['facing'], result['far'], result['width']), (6, -3, 0))
        self.assertEqual(result['signed'], 1)
        self.assertEqual(result['signed_center'], 0)

    def test_all_zero(self):
        a = (Span(0, 0), Span(0, 0))
        self.assertEqual(centers(a, a), set(ORIENTATIONS))
        self.assertEqual(set(orientations(a, a)), set(ORIENTATIONS))
        self.assertEqual(self.example('original', a, a)['signed_center'], 1)

    def test_reversing_alert(self):
        for x, y in product(range(-3, 4), repeat=2):
            a, g = (Span(x, 1), Span(y, 1)), (Span(3, 2), Span(-4, 3))
            old = orientations(a, g)
            new = orientations(tuple(q.reverse() for q in a), g)
            self.assertEqual({(-x, -y) for x, y in old}, set(new))
            self.assertEqual(bool(old.keys() & {BOTH, NEGATE}), bool(new.keys() & {BOTH, NEGATE}))

    def test_midpoint_fraction(self):
        a = (Span(4, 3), Span(3, 1))
        b = (Span(7, 3), Span(2, 1))
        result = self.example('original', a, b)
        self.assertEqual((result['facing'],result['far']), (F(11,2), F(5,2)))
        self.assertEqual(result['width'], 1)
