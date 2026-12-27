"""R412. Single-count interpretation and the shared-grid reader."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_anchors import (OFFSETS, REFERENCES, REPORTS, SAMPLES, cell, interpret,
                                        maximum, read, reference)
from physics_first.ring_anchors_query import lookup, query
from physics_first.ring_components import Axis, choices

D = F(4, 5)
A, B, C = Axis(1, 1), Axis(1, 2), Axis(2, 1)


class Count(unittest.TestCase):
    def test_shared_value(self):
        m = interpret(D, 2)
        self.assertEqual(m.distances, (1, 2))
        self.assertEqual(dict(m.options), {A: 2, B: 1, C: 1})
        self.assertEqual([m.answer(r) for r in REPORTS], ['uncertain', 'no', 'yes'])

    def test_one_sided_gap(self):
        for ref, other in [('lower', B), ('upper', C)]:
            self.assertEqual(dict(interpret(D, 2, 'pairs', ref, 1).options), {A: 2, other: 1})
            self.assertEqual(interpret(D, 2, 'pairs', ref, 2).distances, (1,))

    def test_empty_reference(self):
        for n, expected in [(0, (0,)), (1, (1,)), (3, (2,))]:
            self.assertEqual(interpret(D, n).distances, expected)

    def test_single_bit(self):
        for equal, truth in [(0, 1), (1, 2)]:
            a = interpret(D, 2, 'pairs', 'equal', equal)
            b = interpret(D, 2, 'pairs', 'span', 3-equal)
            self.assertEqual(a, b)
            self.assertEqual(a.distances, (truth,))

    def test_original(self):
        for n in range(3):
            self.assertEqual(interpret(D, n, 'original').answer(), 'no')
        self.assertEqual(dict(interpret(D, 2, 'original').options), {B: 1, C: 1})
        with self.assertRaises(ValueError):
            interpret(D, 3, 'original')

    def test_exact_boundary(self):
        for d, n, expected in [(F(2, 3), 2, 1), (F(2, 3), 3, 2), (F(1), 2, 2)]:
            self.assertEqual(interpret(d, n).distances, (expected,))
        eps = F(1, 10**60)
        for d in (F(2, 3)+eps, F(3, 4), 1-eps):
            self.assertEqual(interpret(d, 2).answer(), 'uncertain')

    def test_small_spacing(self):
        for d in (F(3, 10**35), F(1, 10**130), F(12, 31)):
            for axis in choices(d):
                for n in (0, axis.negative, axis.positive, axis.negative+axis.positive):
                    self.assertEqual(len(interpret(d, n).distances), 1)

    def test_equal_implies_same_span(self):
        for d in (F(k, 499) for k in range(1, 500)):
            seen = {}
            for axis in choices(d):
                a, b = axis.negative, axis.positive
                self.assertLessEqual(abs(a-b), 1)
                self.assertEqual(seen.setdefault(a==b, a+b), a+b)
                self.assertEqual(reference(axis, 'equal'), int((a+b)%2 == 0))

    def test_impossible_input(self):
        for args in [(D, -1), (D, 2.0), (D, 4), (F(1, 2), 1), (F(0), 1), (F(3, 2), 1),
                     (D, 2, 'bad'), (D, 2, 'pairs', 'bogus', 1), (D, 2, 'pairs', 'none', 1),
                     (D, 2, 'pairs', 'lower'), (D, 2, 'pairs', 'equal', 2),
                     (D, 2, 'pairs', 'equal', True), (D, 3, 'pairs', 'span', 2)]:
            with self.assertRaises(ValueError, msg=str(args)):
                interpret(*args)
        with self.assertRaises(ValueError):
            interpret(D, 1).answer('maybe')


class Saved(unittest.TestCase):
    def test_cells(self):
        for key, (d, z) in SAMPLES.items():
            self.assertEqual(cell(d, choices(d, z)[0]), key)
        for z, t in [(F(1, 5), 'A'), (F(2, 5), 'C'), (F(3, 5), 'B')]:
            self.assertEqual(cell(D, choices(D, z)[0]), t)
        with self.assertRaises(ValueError):
            cell(F(1), C)

    def test_maximum_reversal(self):
        for axis, i, j in product((Axis(4, 5), A, B, C), range(25), range(25)):
            self.assertEqual(maximum(i, j, axis), maximum(j, i, axis))

    def test_narrow(self):
        for key, (n, m) in zip(OFFSETS, [(2, 1), (3, 2), (3, 2)], strict=True):
            d, z = SAMPLES[key]
            axis, = choices(d, z)
            self.assertEqual((maximum(15, 23, axis), maximum(0, 23, axis)), (n, m))
            for ref in REFERENCES:
                a, b = [read(d, axis, i, 23, 'pairs', ref) for i in (15, 0)]
                self.assertNotEqual(a.answer(), b.answer())

    def test_forbid_using_center_from_another_start(self):
        with self.assertRaises(ValueError):
            read(D, B, 15, 23, 'original', 'none')

    def test_truth_at_one(self):
        for i, j in product(range(25), repeat=2):
            truth = maximum(i, j, A)
            self.assertEqual(read(F(1), A, i, j, 'pairs', 'none').distances, (truth,))


class Reader(unittest.TestCase):
    def test_meaning(self):
        result = lookup(D, 2)
        self.assertEqual(result[1], 'Full 2 µm move? uncertain')
        self.assertIn('z [0, 1/5] ∪ (3/5, 4/5) µm', result[3])
        self.assertTrue(result[3].endswith('true maximum 2 µm'))
        self.assertEqual(len(lookup(D, 2, ref='upper', value=1)), 4)

    def test_single_order(self):
        text = '\n'.join(query(D, F(1, 2), report='possible', order=13285))
        self.assertIn('order 13285    match', text)
        self.assertIn('max steps 2    uncertain    kept yes', text)
        text = '\n'.join(query(D, F(1, 2), report='possible', ref='upper', order=13285))
        self.assertIn('order 13285    distinguished', text)

    def test_retaining_uncertain(self):
        self.assertIn('Any phase    matching orders 0', query(D, measurement='position')[-1])
        self.assertIn('matching orders 0 of 49', query(F(1), problem='original')[-1])

    def test_collapsing_uncertain(self):
        for ref, total in [('none', 66), ('lower', 56), ('upper', 56), ('equal', 0), ('span', 0)]:
            lines = query(D, ref=ref, report='possible', measurement='position', limit=0)
            self.assertTrue(lines[-1].endswith(f'distinct comparisons {total}'))

    def test_no_links(self):
        self.assertIn('No signed circulation link', query(D, site=('upper', '0'))[-1])

    def test_invalid_selection(self):
        for kwargs in [dict(order=0), dict(limit=-1), dict(report='all'), dict(z=D),
                       dict(ref='either'), dict(site=('wide', '1/5'))]:
            with self.assertRaises(ValueError):
                query(D, **kwargs)


if __name__ == '__main__':
    unittest.main()
