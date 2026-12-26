"""R391. Finite reversal identities and full numerical charges."""
from fractions import Fraction as F
from itertools import combinations, product
from math import sqrt
import unittest

from physics_first.ring_flight import Observation
from physics_first.ring_outline_geometry import OFFSETS
from physics_first.ring_parity import (AXES, ZERO, Axis, combine, decompose, direction, flags,
                                       project, report, responses, rotate, split, stronger)
from physics_first.ring_parity_check import examples


def obs(v, e=F(1, 100)):
    return Observation(F(v), F(e), 2*F(e), 4*F(e))


def fields():
    return {'facing': (Axis(obs(3), obs(-1)), Axis(obs(-2), obs(5))),
            'far': (Axis(obs(-1), obs(7)), Axis(obs(6), obs(2)))}


class Symmetry(unittest.TestCase):
    def test_polynomial_cases(self):
        rows = list(examples())
        self.assertEqual(len(rows), 27)
        for row in rows:
            self.assertEqual((row['linear'], row['quadratic']), (row['odd'], row['even']))

    def test_position_reversal(self):
        a = split(obs(2), obs(4), obs(2))
        b = split(obs(4), obs(2), obs(-2))
        self.assertEqual(a.odd, b.odd.reverse())
        self.assertEqual(a.even, b.even)
        self.assertEqual(a.response(-1), b.response(1))
        self.assertEqual(a.response(0), ZERO)
        self.assertRaises(ValueError, a.response, 2)

    def test_signed_costs(self):
        a = split(obs(-2, 3), obs(6, 7), obs(8, 2))
        self.assertEqual(a.odd, obs(4, 1))
        self.assertEqual(a.even, obs(2, 5))
        self.assertEqual(a.speed, obs(-4000, 1000))

    def test_bad_subtraction(self):
        self.assertRaises(ValueError, split, obs(3), obs(-4), obs(7))
        self.assertRaises(ValueError, combine)

    def test_indicators(self):
        self.assertEqual(flags(0, 2), (1, 0))
        self.assertEqual(flags(2, 1), (0, 0))
        self.assertEqual(flags(4, 1), (1, -1))
        self.assertEqual(flags(2, 3), (-1, 1))

    def test_equal_and_opposite_inputs(self):
        for x in (-1, 0, 1):
            self.assertEqual(combine((x, obs(1)), (-x, obs(1))).direct, abs(x)*F(2, 100))
        self.assertEqual(direction(obs(0)), 'unresolved')
        self.assertEqual(direction(ZERO), 'fixed')

    def test_reconstruction_for_every_pair(self):
        axes = fields()
        vectors = responses(axes['facing'], axes['far'])

        def manufactured(index):
            a, b = divmod(index, 5)
            x, z = OFFSETS[a]
            u, v = OFFSETS[b]
            return (-u+6*v+7*u*u+2*v*v)-(3*x-2*z-x*x+5*z*z)

        for i, j in combinations(range(25), 2):
            rel, mean, p = decompose(i, j, axes, vectors)
            self.assertEqual(p['total'].value, manufactured(j)-manufactured(i))
            self.assertEqual(p['odd'].value, p['mean'].value+p['relative'].value)
            self.assertEqual(p['total'].direct, p['relative'].direct+p['mean'].direct+
                             p['even'].direct)
            self.assertEqual(p['relative'] == ZERO, rel == (0, 0))
            self.assertEqual(p['mean'] == ZERO, mean == (0, 0))

    def test_zero_and_reversal(self):
        axes = fields()
        vectors = responses(axes['facing'], axes['far'])
        for i in range(25):
            self.assertEqual(decompose(i, i, axes, vectors)[2]['total'], ZERO)
        for i, j in ((0, 18), (18, 24), (3, 19), (7, 15), (19, 23)):
            forward, reverse = [decompose(a, b, axes, vectors)[2] for a, b in ((i, j), (j, i))]
            self.assertTrue(all(forward[k] == reverse[k].reverse() for k in forward))

    def test_opposite_positions(self):
        axes = fields()
        vectors = responses(axes['facing'], axes['far'])
        odd = decompose(19, 23, axes, vectors)[2]
        self.assertEqual(odd['even'], ZERO)
        self.assertEqual(odd['mean'], ZERO)
        self.assertEqual(odd['total'], odd['relative'])

    def test_common_positions(self):
        axes = fields()
        vectors = responses(axes['facing'], axes['far'])
        parts = decompose(0, 24, axes, vectors)[2]
        self.assertEqual(parts['relative'], ZERO)
        self.assertEqual(parts['odd'], parts['mean'])
        self.assertEqual((parts['odd'].value, parts['even'].value), (8, -3))

    def test_unlisted_assignment(self):
        axes = fields()
        self.assertRaises(ValueError, decompose, -1, 2, axes, {})
        self.assertRaises(ValueError, decompose, 3, 25, axes, {})
        self.assertEqual(AXES, ('x', 'z'))


class Bounds(unittest.TestCase):
    def test_rotation(self):
        x, z = obs(-7), obs(9)
        a, b = rotate(x, z)
        self.assertAlmostEqual(float(a.value), (-7+9*sqrt(3))/2, places=13)
        self.assertAlmostEqual(float(b.value), (-7*sqrt(3)-9)/2, places=13)
        self.assertAlmostEqual(float(a.value**2+b.value**2), 130., places=13)

    def test_projection_corners(self):
        for x, z in product((-5, 2), repeat=2):
            u, v = obs(x, 1), obs(z, 2)
            a = project(u, v)
            for c, i, j in zip(a.costs, u.costs, v.costs, strict=True):
                self.assertGreater(c, i/2)
                for f, g in product((-1, 1), repeat=2):
                    value = (x+f*i+sqrt(3)*(z+g*j))/2
                    self.assertLessEqual(abs(value-float(a.value)), float(c)+2e-14)

    def test_strict_dominance(self):
        for k in (-1, 1):
            self.assertEqual(stronger(obs(k*5, 1), obs(1, 1), 'direct'), 'unresolved')
            self.assertEqual(stronger(obs(k*9, 1), obs(1, 1), 'direct'), 'unresolved')
            self.assertEqual(stronger(obs(k*10, 1), obs(1, 1), 'direct'), 'reversing')
            self.assertEqual(stronger(obs(1, 1), obs(k*10, 1), 'direct'), 'unchanged')
        self.assertEqual(stronger(ZERO, ZERO, 'direct'), 'fixed')

    def test_display_enclosure(self):
        x = obs(-1, F(1, 11))
        r = report(x, 'direct')
        self.assertLess(r['low'], x.value-4*x.direct)
        self.assertGreater(r['high'], x.value+4*x.direct)
        self.assertRaises(ValueError, direction, x, 'invalid')
