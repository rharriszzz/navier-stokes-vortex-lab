"""R410 direction subsets, invariant signs, and lookup examples."""
from itertools import combinations, product
import unittest

from physics_first.ring_arrows import (ALL, MASKS, NAMES, Arrows, arrows, fields, label, matching_masks,
                                       minimal, one_less, same_directions, selection, signs)
from physics_first.ring_arrows_query import arrows_text, possible, query
from physics_first.ring_clearance import Comparison
from physics_first.ring_components import Axis, Grid
from physics_first.ring_display import ONE, ZERO, axes

WIDE = Comparison(13, 17, 23, 12)
NARROW = Comparison(15, 23, 0, 23)


class Directions(unittest.TestCase):
    def test_tristate(self):
        self.assertEqual(signs((0, -2, 20, -100)), (0, -1, 1, -1))
        self.assertEqual(signs((0, 0, 0, 0)), (0, 0, 0, 0))
        self.assertEqual(arrows_text((0, 1, 0, -1)), '(still, up)  (still, down)')

    def test_horizontal_facing_only(self):
        v = arrows(WIDE)
        self.assertEqual(v, Arrows((-1, -1, 1, 1), (1, -1, 1, 1), 1))
        self.assertTrue(v.agrees(14))
        self.assertFalse(v.agrees(1))

    def test_all_signs_match(self):
        v = arrows(NARROW)
        self.assertEqual(v.a, (0, 1, 0, -1))
        self.assertEqual(v.a, v.b)
        self.assertTrue(v.agrees(ALL))

    def test_reverse_both(self):
        for p in (WIDE, NARROW, Comparison(0, 3, 0, 14)):
            a = arrows(p)
            b = arrows(Comparison(p.j, p.i, p.l, p.k))
            self.assertEqual(a.different, b.different)
            self.assertEqual(a.a+a.b, tuple(-x for x in b.a+b.b))

    def test_smallest_steps_and_coincident_ties(self):
        for d in (ONE, ONE/2, ONE*2/3, ONE/10**32):
            for x, z in product(axes(d), repeat=2):
                self.assertTrue(same_directions(Grid(x, z)))

    def test_merged_level_outside_domain(self):
        self.assertFalse(same_directions(Grid(Axis(0, 1), Axis(1, 1))))
        self.assertFalse(same_directions(Grid(Axis(1, 1), Axis(1, 0))))

    def test_error_on_bad_trace(self):
        with self.assertRaises(ValueError):
            arrows(Comparison(-1, 2, 0, 1))


class Subsets(unittest.TestCase):
    def test_all_16(self):
        combos = [f for n in range(5) for f in combinations(NAMES, n)]
        self.assertEqual({selection(f) for f in combos}, set(MASKS))
        for s in combos:
            self.assertEqual(fields(selection(reversed(s))), s)
        self.assertEqual(label(0), 'none')
        self.assertEqual(label(5), 'fx bx')

    def test_invalid(self):
        for m in (16, -1, True, 1.0):
            with self.assertRaises(ValueError):
                fields(m)
        for s in [('fx', 'fx'), ('x',)]:
            with self.assertRaises(ValueError):
                selection(s)
        with self.assertRaises(ValueError):
            minimal([16])

    def test_remove_exactly_one(self):
        self.assertEqual(list(one_less(0)), [])
        self.assertEqual(list(one_less(11)), [('fx', 10), ('fz', 9), ('bz', 3)])

    def test_minimal_and_smallest_can_differ(self):
        self.assertEqual(minimal([]), ())
        self.assertEqual(minimal(MASKS), (0,))
        self.assertEqual(minimal([1, 6, 9, 14, 15]), (1, 6))

    def test_all_disagreements(self):
        for n in MASKS:
            equal = matching_masks(n)
            self.assertEqual(len(equal), 2**(4-n.bit_count()))
            self.assertEqual(equal, tuple(m for m in MASKS if set(fields(n)).isdisjoint(fields(m))))


class Reader(unittest.TestCase):
    def test_two_hidden_records(self):
        lines = query(limit=1)
        self.assertIn('3 of 377', lines[1])
        self.assertIn('13285', lines[3])
        self.assertEqual(lines[4].split('    ')[1], lines[5].split('    ')[1])
        self.assertIn('R409 windows 1 2 3 4', query([], 'tenths', limit=1)[3])

    def test_fixed_offsets_on_wide(self):
        d = ONE*27/50
        cfg = dict(readout='tenths', increment=d, site=('wide', '0'))
        for x, z, expected in ((ZERO, ZERO, 0), (ONE*23/100, ONE*31/100, 1)):
            self.assertIn(f'{expected} of 8', query([], x=x, z=z, **cfg)[1])
            self.assertIn('0 of 8', query(['fx'], x=x, z=z, **cfg)[1])

    def test_all_orders_and_reversals(self):
        result = query([], measurement='position', limit=0)
        self.assertIn('29850 of 29850    Distinct comparisons 14925', result[1])
        self.assertIn('66 of 29850', query(NAMES, measurement='position', limit=0)[1])

    def test_drop_far(self):
        self.assertIn('9 of 29850', query(['fx'], 'tenths', measurement='position', limit=0)[1])
        self.assertIn('0 of 29850', query(['fx', 'bx'], 'tenths', measurement='position')[1])

    def test_original(self):
        lines = query(['fx', 'fz', 'bz'], problem='original')
        self.assertIn('0 of 49', lines[1])
        self.assertIn('6 of 49', query(['fz', 'bz'], problem='original')[1])

    def test_no_link_or_no_match(self):
        self.assertIn('No signed circulation link', query(site=('upper', '0'))[1])
        self.assertIn('0 of 377', query([], 'hundredths')[1])
        self.assertIn('0 of 377', query([], 'hundredths', increment=ONE*27/50)[1])

    def test_invalid(self):
        for params in (dict(readout='other'), dict(increment=ONE), dict(limit=-1),
                       dict(readout='tenths', x=ZERO), dict(keep=['fx', 'fx'])):
            with self.assertRaises(ValueError):
                query(**params)
        with self.assertRaises(ValueError):
            possible([], 0, 'tenths', ONE, ONE)


if __name__ == '__main__':
    unittest.main()
