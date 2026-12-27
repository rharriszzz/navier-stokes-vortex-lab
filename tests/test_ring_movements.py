"""Sharp movement bounds, shared origins, slack and simultaneous equations."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
import unittest

from physics_first.ring_contact import Record, scaled
from physics_first.ring_movements import Assignment, POSITIONS, combine, contact
from physics_first.ring_movements_check import Link, at_corner, bounds
from physics_first.ring_movements_joint import Exclusion, cover, interpolate, solve
from physics_first.ring_reuse import contact as spacing
from physics_first.ring_separation import Projection as P, ZERO
from tests.test_ring_reuse import record


class TwoReadings(unittest.TestCase):
    def test_independent_offsets_and_spacing_identity(self):
        for u, v in product((P(1, 3), P(-4, -1), ZERO), repeat=2):
            point = Assignment((u,)*5 + (v,)*5)
            point.check('pairs', P(12, 0))
            for i, j in product(range(25), repeat=2):
                f, b = point.read(record(i, j))
                self.assertEqual(f, scaled(POSITIONS[j//5]-POSITIONS[i//5], 24))
                self.assertEqual(b, scaled(POSITIONS[j%5]-POSITIONS[i%5], 24))
                self.assertEqual(f-b, scaled(record(i, j).change, 24))

    def test_shared_end_and_slack_far_side(self):
        a, b = record(17, 21), record(0, 23)
        c = contact('pairs', a, b, 'same')
        self.assertEqual(spacing('pairs', a, b, 'same').h12, P(8, 0))
        self.assertEqual((c.facing.gap, c.far.gap), (P(0, 1), P(-2, 1)))
        self.assertEqual((c.facing.weight, c.far.weight), (2, 4))
        self.assertEqual((c.h12, c.far.h12, c.binding), (P(0, 12), P(12, -6), 'facing'))
        self.assertFalse(at_corner('pairs', c))
        self.assertEqual(c.common(a, b, c.point), (P(0, 36), P(-24, -12)))
        with self.assertRaises(ValueError):
            c.point.check('pairs', P(8, 0))

    def test_reversal_and_cancellation(self):
        a, b = record(3, 19), record(23, 24)
        c = contact('pairs', a, b, 'same')
        self.assertEqual((c.far.weight, c.far.gap, c.h12), (0, ZERO, P(0, 12)))
        self.assertEqual(contact('pairs', a, record(24, 23), 'both').point, c.point)
        self.assertEqual(contact('pairs', record(19, 3), record(24, 23), 'same').point,
                         c.point)
        # Matching each section with its own preferred order is inadmissible.
        a, b = record(0, 6), record(1, 5)
        same, reverse = [contact('pairs', a, b, o) for o in ('same', 'both')]
        self.assertEqual((same.facing.h12, reverse.far.h12), (ZERO, ZERO))
        self.assertEqual(same.h12, reverse.h12)
        self.assertGreater(same.h12, ZERO)

    def test_zero_and_reinforced_terms(self):
        a = record(0, 6)
        for b, order in ((a, 'same'), (record(6, 0), 'both')):
            c = contact('pairs', a, b, order)
            self.assertEqual(c.h12, ZERO)
            self.assertTrue(at_corner('pairs', c))
        c = contact('pairs', a, a, 'both')
        self.assertEqual((c.facing.weight, c.far.weight, c.h12), (4, 4, P(12, 0)))
        self.assertEqual(c.common(a, a, c.point), (ZERO, ZERO))

    def test_original_is_one_unknown_shared_by_the_sections(self):
        a, b = record(0, 1), record(0, 10)
        c = contact('original', a, b, 'same')
        # Both movements must vanish. The required recorded position must
        # reach the centers at -1/2, 0 and +1/2 from one common midpoint.
        self.assertEqual((c.binding, c.h12), ('origin', P(24, 0)))
        self.assertEqual((c.facing.h12, c.far.h12), (P(12, 0),)*2)
        self.assertFalse(at_corner('original', c))
        self.assertEqual(contact('pairs', a, b, 'same').h12, P(12, 0))
        d = contact('original', record(0, 1), record(0, 5), 'same')
        self.assertEqual(d.h12, P(12, 0))
        self.assertEqual(d.point.errors[0], d.point.errors[5])
        self.assertNotEqual(d.point.errors[0], ZERO)
        self.assertTrue(at_corner('original', d))

    def test_every_original_end_combination(self):
        for i, j in product(range(25), repeat=2):
            a, b = record(0, i), record(0, j)
            c = contact('original', a, b, 'same')
            # Only a comparison through position zero can join the sections.
            f, v = (set(pair) for pair in zip(divmod(i, 5), divmod(j, 5)))
            groups = [f | v] if 0 in f & v else [f, v]
            width = max(abs(POSITIONS[u]-POSITIONS[w]) for g in groups
                        for u, w in product(g, repeat=2))
            self.assertEqual(c.h12, scaled(width, 12))
            self.assertGreaterEqual(c.h12, spacing('original', a, b, 'same').h12)

    def test_all_four_positions_on_a_section(self):
        # The other section is stationary. Try 625 endpoint lists and
        # both orders, including repetitions. Evaluate all 32 corners.
        signs = list(product((-1, 1), repeat=5))
        for i, j, k, l in product(range(5), repeat=4):
            a, b = record(i, j), record(k, l)
            for o, s in [('same', 1), ('both', -1)]:
                c = contact('pairs', a, b, o)
                changes = [v[j]-v[i]-s*(v[l]-v[k]) for v in signs]
                self.assertEqual((min(changes), max(changes)), (-c.far.weight, c.far.weight))
                self.assertEqual(scaled(c.h12, max(changes)), scaled(abs(c.far.gap), 24))
                self.assertEqual(c.facing.h12, ZERO)
                self.assertTrue(at_corner('pairs', c))

    def test_invalid_inputs(self):
        a, b = record(1, 2), record(0, 1)
        for problem, order in [('original', 'same'), ('original', 'both'), ('pairs', 'far'),
                               ('other', 'same')]:
            with self.assertRaises(ValueError):
                contact(problem, a, b, order)
        with self.assertRaises(ValueError):
            contact('pairs', a, Record(0, 1, ZERO), 'same')
        with self.assertRaises(ValueError):
            Assignment((ZERO,)*9)
        with self.assertRaises(ValueError):
            Assignment((ZERO,)*10, 0)
        with self.assertRaises(ValueError):
            Assignment((P(1, 0),)+(ZERO,)*9).check('original', P(1, 0))
        with self.assertRaises(ValueError):
            contact('pairs', a, b, 'same').common(a, b, Assignment((ZERO,)*10))


class JointAssignments(unittest.TestCase):
    def setUp(self):
        # The facing side fixes h=1. Far positions down, left, center
        # and right make a chain whose full span exceeds one micrometre.
        self.height = P(24, 0)
        self.first = {}
        self.second = {}
        self.chain = {}
        for i, (j, k) in enumerate(((3, 1), (1, 0), (0, 2)), 1):
            a = self.first[i] = record(0, 5+j)
            b = self.second[10+i] = record(0, 10+k)
            self.chain[i] = contact('pairs', a, b, 'same')

    def test_conflict_needs_three_contacts(self):
        self.assertEqual({c.h12 for c in self.chain.values()}, {self.height})
        hits, cuts = cover('pairs', self.chain, self.height)
        self.assertEqual(set(hits), {frozenset(pair) for pair in combinations(self.chain, 2)})
        cut, = cuts.values()
        self.assertEqual(cut.support(self.chain), frozenset(self.chain))
        rows = [r for c in self.chain.values() for r in c.equations('pairs')]
        dual = [sum(x*y for x, y in zip(cut.weights, col)) for col in zip(*rows)]
        self.assertEqual(cut.gap24, scaled(combine(dual), 24) -
                         scaled(self.height, sum(map(abs, dual))))
        self.assertGreater(cut.gap24, ZERO)
        for g, point in hits.items():
            for i in g:
                self.chain[i].common(self.first[i], self.second[i+10], point)

    def test_solve_below_at_and_above_threshold(self):
        rows = [r for c in self.chain.values() for r in c.equations('pairs')]
        for h in [P(23, 0), self.height, P(12, 12), P(34, 0)]:
            answer = solve('pairs', rows, h)
            self.assertEqual(isinstance(answer, Exclusion), h < P(12, 12))
        self.assertEqual(cover('pairs', {}, None),
                         ({frozenset(): Assignment((ZERO,)*10)}, {}))
        with self.assertRaises(ValueError):
            cover('pairs', self.chain, ZERO)
        with self.assertRaises(ValueError):
            solve('original', [(1,)*10], self.height)

    def test_interior_rational_interpolation(self):
        a = interpolate('pairs', [(F(1), [F(2, 3)]*10), (F(2), [F(5, 6)]*10)])
        self.assertEqual(a, Assignment((P(3, 1),)*10, 6))

    def test_limits_from_different_circulation_products(self):
        info = dict(problem='pairs', measurement='combined')
        records = dict(alert=self.first, accurate=self.second)
        links = {i:Link(i, i+10, i, (c,)) for i, c in self.chain.items()}
        for banks, expected in [([(1,1,{1,2,3})], 2), ([(1,i,{i}) for i in self.chain], 1)]:
            proof = bounds(info, records, links, banks, self.height, defaultdict(list))
            self.assertEqual((proof['individual'], proof['separate']), (3, 3))
            self.assertEqual((proof['joint_links'], proof['joint_disjoint']), (expected,)*2)
        with self.assertRaises(ValueError):
            bounds(info, records, links, [(1,1,{1})], self.height, defaultdict(list))

    def test_two_orders_count_once(self):
        a, b = record(0, 1), record(0, 10)
        choices = tuple(contact('pairs', a, b, o) for o in ('same', 'both'))
        tables = defaultdict(list)
        answer = bounds(dict(problem='pairs', measurement='position'),
                        dict(alert={1:a}, accurate={2:b}), {1:Link(1, 2, None, choices)},
                        [], P(12, 0), tables)
        self.assertEqual(len(tables['contacts']), 2)
        self.assertEqual((answer['individual'], answer['joint_links']), (1, 1))
