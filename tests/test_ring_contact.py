"""First contact for exact orders, shared tracings and concurrent errors."""
from collections import defaultdict
from decimal import Decimal, localcontext
from itertools import product
from types import SimpleNamespace
import unittest

from physics_first.ring_contact import (Record, contact, earliest, micrometres,
                                        scaled, simultaneous)
from physics_first.ring_contact_check import analyze, bounds, Link, thresholds, totals
from physics_first.ring_separation import Projection as P, ZERO


def orders(a, b):
    return [contact('pairs', a, b, order) for order in ('same', 'both')]


def tied(a, b):
    return tuple(earliest(orders(a, b)))


class Endpoints(unittest.TestCase):
    def test_rounding_and_order_of_eighths(self):
        with localcontext() as ctx:
            ctx.prec = 70
            root = Decimal(3).sqrt()
            values = {P(x, z): (x + root*z)/8 for x, z in product(range(-32, 33), repeat=2)}
            self.assertEqual(sorted(values), sorted(values, key=values.get))
            for value, n in values.items():
                self.assertEqual(micrometres(value), f'{n:.9f}')

    def test_rounding_never_decides_a_tie(self):
        x, z = 1, 0
        for _ in range(80):
            x, z = 2*x+3*z, x+2*z
        a, b = Record(0, 1, P(x, -z)), Record(2, 3, P(1, 0))
        same, reverse = orders(a, b)
        self.assertEqual(micrometres(same.h4), micrometres(reverse.h4))
        self.assertLess(same.h4, reverse.h4)
        self.assertEqual(earliest([reverse, same]), [same])

    def test_no_error_or_one_common_offset(self):
        for i, j in product(range(25), repeat=2):
            r = Record(i, j, P(j-i, i-j))
            self.assertEqual(r.reported4(ZERO, {i: 1}), scaled(r.change, 4))
            for s in (-1, 1):
                self.assertEqual(r.reported4(P(1, 3), {i:s, j:s}), scaled(r.change, 4))

    def test_repeated_and_reversed_records(self):
        a, b = Record(5, 7, P(0, 1)), Record(7, 5, P(0, -1))
        for u, v in (orders(a, a), list(reversed(orders(a, b)))):
            self.assertEqual((u.weight, u.h4, u.signs), (0, ZERO, ()))
            self.assertEqual((v.weight, v.h4), (4, P(0, 2)))
            self.assertEqual(v.common4(a, a if u.orientation == 'same' else b, dict(v.signs)), ZERO)

    def test_shared_last_tracing_cancels_or_reinforces(self):
        a, b = Record(9, 13, P(2, 2)), Record(6, 13, P(1, 1))
        same, reverse = orders(a, b)
        self.assertEqual((same.weight, same.h4, same.signs), (2, P(2, 2), ((6,-1), (9,1))))
        self.assertEqual((reverse.weight, reverse.h4), (4, P(3, 3)))
        self.assertEqual(dict(reverse.signs)[13], -1)
        # e13 cancels in the difference, but translates the common reading.
        for s, expected in [(-1, P(4, 4)), (0, P(6, 6)), (1, P(8, 8))]:
            signs = {6:-1, 9:1, 13:s}
            self.assertEqual(a.reported4(same.h4, signs), expected)
            self.assertEqual(b.reported4(same.h4, signs), expected)
            self.assertEqual(same.common4(a, b, signs), expected)

    def test_larger_gap_can_touch_first(self):
        a, b = Record(0, 1, P(6, 0)), Record(0, 2, P(1, 0))
        same, reverse = orders(a, b)
        self.assertLess(abs(same.difference), abs(reverse.difference))
        self.assertEqual((same.h4, reverse.h4), (P(10, 0), P(7, 0)))
        self.assertEqual(tied(a, b), (reverse,))
        self.assertIn((0, 1), reverse.signs)
        self.assertEqual(contact('original', a, b, 'same'), same)

    def test_known_original_never_moves(self):
        for i, j in product(range(5), repeat=2):
            c = contact('original', Record(0, i, P(i, 0)), Record(0, j, P(j, 0)), 'same')
            self.assertNotIn(0, dict(c.signs))
            self.assertEqual(c.weight, 0 if i == j else 1 if not i*j else 2)

    def test_every_order_of_four_endpoints(self):
        # Enumerate actual error corners independently of the coefficient sum.
        locations = (ZERO, P(1, 0), P(0, 1), P(-1, 1))
        for i, j, k, m in product(range(4), repeat=4):
            a, b = Record(i, j, locations[j]-locations[i]), Record(k, m, locations[m]-locations[k])
            for s, c in zip((1, -1), orders(a, b), strict=True):
                offsets = [e[j]-e[i]-s*(e[m]-e[k]) for e in product((-1,1), repeat=4)]
                self.assertEqual((min(offsets), max(offsets)), (-c.weight, c.weight))
                self.assertEqual(scaled(c.h4, c.weight), scaled(abs(c.difference), 4))
                signs = dict(c.signs)
                c.common4(a, b, signs)
                for t in signs:
                    with self.assertRaises(ValueError):
                        c.common4(a, b, {**signs, t:0})

    def test_invalid_tracings_orders_and_bounds(self):
        for i in (-1, 25, True, 1.0):
            with self.assertRaises(ValueError):
                Record(i, 0, ZERO)
        with self.assertRaises(ValueError):
            Record(3, 3, P(1, 0))
        a = Record(1, 2, P(1, 0))
        for problem, order in [('original','same'), ('pairs','far'), ('original','both'), ('','same')]:
            with self.assertRaises(ValueError):
                contact(problem, a, a, order)
        with self.assertRaises(ValueError):
            contact('pairs', a, Record(1, 2, P(0, 1)), 'same')
        with self.assertRaises(ValueError):
            a.reported4(P(1, -1), {})
        with self.assertRaises(ValueError):
            a.reported4(P(1, 0), {1:2})


class Together(unittest.TestCase):
    def setUp(self):
        self.meta = dict(problem='pairs', case='demo', width_mm='0.5')
        self.a = Record(0, 1, P(2, 0))
        self.b = Record(2, 3, ZERO)
        self.records = {'alert':{1:self.a}, 'accurate':{2:self.b}}

    def test_no_circulation_link(self):
        tables = defaultdict(list)
        pos, both = list(analyze(self.meta, self.records, {}, [(1, 1, set())], tables))
        self.assertEqual(pos[1], P(2, 0))
        self.assertEqual((both[1], both[2]['individual'], both[2]['joint_links']), (None, 0, 0))
        self.assertIsNone(tables['thresholds'][0]['combined_um'])
        self.assertFalse(earliest([]))
        self.assertEqual(list(simultaneous({})), [(frozenset(), {})])

    def test_order_ties_count_once(self):
        tables = defaultdict(list)
        pool = thresholds(self.meta, self.records, {}, tables)['position']
        self.assertEqual([c.orientation for c in pool[0].choices], ['same', 'both'])
        score = bounds(dict(**self.meta, measurement='position'), self.records, {1:pool[0]}, [], tables)
        self.assertEqual(set(score.values()), {1})
        self.assertEqual(len(tables['contacts']), 2)
        self.assertEqual(len(tables['bounds']), 3)

    def test_circulation_can_force_the_later_order(self):
        self.records['accurate'][2] = Record(0, 3, P(1, 0))
        bank = {1:SimpleNamespace(alert=1, accurate=2, orientation='both')}
        data = thresholds(self.meta, self.records, bank, defaultdict(list))
        self.assertEqual(data['position'][0].h4, P(2, 0))
        self.assertEqual(data['combined'][0].h4, P(3, 0))

    def test_mixing_bounds_is_invalid(self):
        one, two = orders(self.a, Record(0, 3, P(1, 0)))
        with self.assertRaises(ValueError):
            list(simultaneous({1:one, 2:two}))

    def test_maximal_groups_against_all_endpoint_assignments(self):
        readings = [Record(i, j, P(j-i, 0)) for i, j in product(range(4), repeat=2)]
        by_bound = defaultdict(dict)
        for k, (a, b) in enumerate(product(readings, repeat=2)):
            for c in orders(a, b):
                if c.weight and c.h4 != ZERO:
                    by_bound[c.h4][k, c.orientation] = c
        for h4, choices in by_bound.items():
            sets = set()
            for signs in product((-1, 1), repeat=4):
                values = [r.reported4(h4, dict(enumerate(signs))) for r in readings]
                nonempty = frozenset((k, s) for k, s in choices
                    if values[k//16] == scaled(values[k%16], 1 if s == 'same' else -1))
                sets.add(nonempty)
            expected = {s for s in sets if not any(s < t for t in sets)}
            found = list(simultaneous(choices))
            self.assertEqual({s for s, signs in found}, expected)
            self.assertEqual(len(found), len(expected))

    def test_all_maps_without_a_link(self):
        empty = list(analyze(self.meta, self.records, {}, [(1, 1, set())], defaultdict(list)))[1]
        row = totals(dict(problem='pairs', measurement='combined'), [empty[1:]]*10)
        self.assertIsNone(row['h_x'])
        self.assertEqual(row['first_maps'], 0)
        self.assertEqual(row['own_joint_links'], 0)

    def test_most_links_and_most_disjoint_can_disagree(self):
        # Three sharing one alert require e1 = -h. Two disjoint ones need +h.
        alerts = {1:self.a, 5:Record(1, 6, P(2, 0)), 7:Record(1, 7, P(2, 0))}
        accurate = {j:Record(j+8, 20, ZERO) for j in (2, 3, 4, 6, 8)}
        links = {}
        for k, (i, j) in enumerate([(1,2), (1,3), (1,4), (5,6), (7,8)], 1):
            links[k] = Link(i, j, k, (contact('pairs', alerts[i], accurate[j], 'same'),))
        info = dict(**self.meta, measurement='combined')
        data = dict(alert=alerts, accurate=accurate)
        scores = bounds(info, data, links, [(1, 1, set(links))], defaultdict(list))
        self.assertEqual(scores, dict(individual=5, separate=3, joint_links=3, joint_disjoint=2,
                                     disjoint_at_max_links=1, links_at_max_disjoint=2))
        banks = [(1, 1, {1,2,4}), (1, 2, {3,5})]
        scores = bounds(info, data, links, banks, defaultdict(list))
        self.assertEqual((scores['joint_links'], scores['joint_disjoint']), (2, 1))
        with self.assertRaises(ValueError):
            bounds(info, data, links, banks[:1], defaultdict(list))
