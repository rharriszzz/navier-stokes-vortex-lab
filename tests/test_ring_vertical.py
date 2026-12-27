"""R411 exact flags, phase boundaries and standard-library reader."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_clearance import Comparison
from physics_first.ring_components import Axis, choices
from physics_first.ring_vertical import (FINE, LAYOUTS, REGIONS, RULES, STATES, TIE, TRUE,
        compatible, flags, initial_limit, large, outcomes, region_index, route, state)
from physics_first.ring_vertical_query import query

NARROW = Comparison(15, 23, 0, 23)


class Positions(unittest.TestCase):
    def test_near_midpoint(self):
        epsilon = F(1, 10**99)
        for rule in RULES:
            self.assertTrue(large(2, rule))
            self.assertFalse(large(1, rule))
            self.assertTrue(large(F(3, 2)+epsilon, rule))
            self.assertFalse(large(F(3, 2)-epsilon, rule))
            self.assertEqual(large(F(3, 2), rule), rule == 'inclusive')

    def test_all_routes(self):
        for i, j in product(range(25), repeat=2):
            self.assertEqual(route(i, j), route(j, i))
            for n, (a, b) in zip(route(i, j), zip(divmod(i, 5), divmod(j, 5)), strict=True):
                self.assertEqual(n == 3, {a, b} == {3, 4})
                self.assertEqual(n == 0, a == b or max(a, b) <= 2)

    def test_narrow_routes(self):
        self.assertEqual(route(15, 23), (3, 1))
        self.assertEqual(route(0, 23), (2, 1))
        self.assertEqual(compatible(NARROW, 'either'), ('000', '011', '101'))
        self.assertEqual(compatible(NARROW, 'separate'), ('000', '011'))

    def test_facing_then_far(self):
        for code in STATES:
            for a, b in product(range(4), repeat=2):
                word = flags((a, b), code, 'separate')
                self.assertEqual(word, flags((b, a), code, 'separate')[::-1])
                self.assertEqual(flags((a, b), code, 'either'), str(int('1' in word)))

    def test_input_errors(self):
        for obj, args in [(route, (0, -1)), (route, (0, 25)), (large, (1, 'gt')),
                          (flags, ((0, 1), '111', 'either')), (flags, ((1, 1), TRUE, 'x')),
                          (state, (Axis(1, 1), FINE, 'strict'))]:
            with self.assertRaises(ValueError):
                obj(*args)


class GridTests(unittest.TestCase):
    def test_partition(self):
        for i, r in enumerate(REGIONS, 1):
            self.assertEqual(region_index(r.sample), i)
            self.assertEqual(r.contains(r.lo), r.left)
            self.assertEqual(r.contains(r.hi), r.right)
        for n in range(1, 501):
            d = F(n, 500)
            self.assertEqual(sum(p.contains(d) for p in REGIONS), 1)
        for d in (F(0), F(-1), F(101, 100)):
            with self.assertRaises(ValueError):
                region_index(d)

    def test_open_and_closed(self):
        self.assertEqual(initial_limit([False]*5), (1, True))
        self.assertEqual(initial_limit([True]*5), (0, False))
        self.assertEqual(initial_limit([False, True, True, True, False]), (FINE, True))
        self.assertEqual(initial_limit([False, False, True, False, False]), (TIE, False))
        self.assertEqual(initial_limit([False, False, False, True, False]), (TIE, True))
        self.assertEqual(initial_limit([False]*4 + [True]), (1, False))
        with self.assertRaises(ValueError):
            initial_limit([])

    def test_tiny(self):
        for d in [F(3, 10**200), F(1, 2), F(100001, 200000), F(13, 20), FINE, F(1)]:
            for rule in RULES:
                self.assertEqual(outcomes(d, rule), (TRUE,))

    def test_extreme_steps(self):
        eps = F(1, 10**50)
        for rule in RULES:
            self.assertEqual(outcomes(FINE+eps, rule), ('000', TRUE))
            self.assertEqual(outcomes(TIE-eps, rule), ('000', TRUE))
            self.assertEqual(outcomes(TIE+eps, rule), (TRUE, '011', '101'))
            self.assertEqual(outcomes(1-eps, rule), (TRUE, '011', '101'))

    def test_midpoint_changes_which_offsets_fail(self):
        self.assertEqual(outcomes(TIE, 'strict'), ('000', TRUE))
        self.assertEqual(outcomes(TIE, 'inclusive'), (TRUE, '011', '101'))
        self.assertEqual(outcomes(TIE, 'strict', F(0)), ('000',))
        self.assertEqual(outcomes(TIE, 'inclusive', F(0)), (TRUE,))

    def test_all_mark_ties(self):
        for d in (F(7, 10), TIE, F(4, 5), F(11, 12), 1-F(1, 10**15)):
            a, b, c = 3*d/2-1, d/2, 1-d/2
            eps = min(a, c-b)/100
            for z, pair in [(F(0), (1, 1)), (a, (1, 1)), (a+eps, (2, 1)), (b, (2, 1)),
                            (b+eps, (1, 2)), (c, (1, 2)), (c+eps, (1, 1))]:
                self.assertEqual(choices(d, z), [Axis(*pair)])

    def test_match_implication(self):
        for a, b in product(range(4), repeat=2):
            for c, e in product(range(4), repeat=2):
                for s in STATES:
                    if flags((a, b), s, 'separate') == flags((c, e), s, 'separate'):
                        self.assertEqual(flags((a, b), s, 'either'), flags((c, e), s, 'either'))


class Reader(unittest.TestCase):
    def test_signed_orders_at_one_spacing(self):
        text = '\n'.join(query(F(4, 5), layout='separate', limit=0))
        self.assertIn('z (2/5, 3/5] µm    matching orders 3 of 377', text)
        self.assertIn('z (1/5, 2/5] µm    matching orders 0 of 377', text)
        self.assertIn('Any phase    matching orders 3    distinct comparisons 3', text)

    def test_signed_order_detail(self):
        d, z = F(4, 5), F(3, 10)
        one = '\n'.join(query(d, z, order=13285))
        two = '\n'.join(query(d, z, layout='separate', order=13285))
        self.assertIn('order 13285    match', one)
        self.assertIn('order 13285    distinguished', two)
        self.assertIn('|Δz| (12/5, 8/5) µm    flag 11', two)
        self.assertIn('|Δz| (4/5, 8/5) µm    flag 01', two)

    def test_fine_positions(self):
        text = '\n'.join(query(F(1, 10**40), measurement='position'))
        self.assertIn('matching orders 0 of 29850', text)

    def test_known_original(self):
        self.assertIn('matching orders 0 of 49', query(TIE, F(0), problem='original')[1])
        self.assertIn('matching orders 49 of 49', query(F(1), keep_signs=False, problem='original')[1])

    def test_upper(self):
        self.assertIn('No signed circulation link', query(F(1), site=('upper', '1/2'))[1])

    def test_unknown_selection(self):
        for kw in [dict(d=0), dict(z=F(1)), dict(layout='both'), dict(rule='larger'),
                   dict(limit=-1), dict(order=0), dict(site=('upper', '3/8'))]:
            with self.assertRaises(ValueError):
                query(**{'d': F(1), **kw})


if __name__ == '__main__':
    unittest.main()
