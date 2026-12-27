"""R406. Exact arithmetic, common rounding, endpoints and controls."""
from itertools import pairwise
import unittest

from physics_first.ring_rounding_query import amount, arc, query, show
from physics_first.ring_rounding import (A, HALF, Q, START, STOP, ZERO, Band, Length, band,
                                         bands, canonical, divisions, movement, record, relative)


class Exact(unittest.TestCase):
    def test_reduced_lengths(self):
        self.assertEqual(Length(6, -3, 12), Length(2, -1, 4))
        self.assertEqual({Length(0, 0, 12), ZERO}, {ZERO})
        self.assertEqual(((A-HALF)*6 + Length(3))/3, Length(0, 1))
        for triple in [(1, 2, -3), (1, 2, 0), (True, 0, 1), (0, .5, 1)]:
            with self.assertRaises(ValueError):
                Length(*triple)

    def test_compare_near_root(self):
        # These are indistinguishable at ordinary plotting precision.
        low = Length(17320508075688772935, 0, 10**19)
        high = low + Length(1, 0, 10**19)
        self.assertLess(low, A*2)
        self.assertLess(A*2, high)
        self.assertLess(-high, -A*2)
        self.assertLess(-A*2, -low)
        self.assertEqual((A*2).steps(low), 1)
        self.assertEqual((A*2).steps(high), 0)

    def test_floor_on_both_sides_of_zero(self):
        self.assertEqual([q.floor() for q in Q], [0, -1, 0, -1, 0])
        self.assertEqual((-A*2).floor(), -2)
        self.assertEqual(Length(-2).floor(), -2)
        self.assertEqual((A*2).decimal, '1.732050808')
        self.assertEqual((-A).decimal, '-0.866025404')
        self.assertEqual(Length(-1, 0, 2*10**9).decimal, '0.000000000')
        self.assertEqual(Length(1, 0, 2*10**9).decimal, '0.000000001')

    def test_rationalization_for_both_norm_signs(self):
        for d in (HALF, A, A-HALF, Length(2, -1), Length(1, 1, 4)):
            for n in range(-6, 7):
                self.assertEqual((d*n).steps(d), n)
                self.assertEqual((d*n - d/1000).steps(d), n-1)
                self.assertEqual((d*n + d/1000).steps(d), n)

    def test_invalid_ruler(self):
        for d, phi in [(ZERO, ZERO), (-A, ZERO), (HALF, HALF), (A, -HALF)]:
            with self.assertRaises(ValueError):
                record(d, phi)
        for i, j in ((-1, 1), (2, 25)):
            with self.assertRaises(ValueError):
                movement((0,)*5, i, j)
        with self.assertRaises(ValueError):
            HALF.steps(ZERO)
        with self.assertRaises(ValueError):
            canonical(-START, HALF)


class Ruler(unittest.TestCase):
    def test_one_rule_for_positive_and_negative_ties(self):
        self.assertEqual(record(Length(1), ZERO), (0, 0, 1, -1, 1))
        self.assertEqual(record(A*2, ZERO), (0, 0, 0, 0, 1))
        self.assertEqual(record(STOP, ZERO), (0,)*5)
        self.assertEqual(record(HALF, START)[0], 0)
        self.assertEqual(record(HALF, START + HALF/1000)[0], -1)

    def test_phase_wrap_and_known_original(self):
        b = band((0, -1, 1, -2, 2))
        width = A - HALF - START
        self.assertEqual(b.phase(HALF), (-width, width))
        self.assertEqual(canonical(-width, HALF), HALF-width)
        self.assertEqual(canonical(ZERO, HALF), ZERO)
        for phase in (HALF-width/2, ZERO, width):
            marks = record(HALF, phase)
            self.assertEqual(relative(marks), b.marks)
            self.assertEqual(movement(marks, 0, 19), (-2, 2))

    def test_wide_half_step_every_boundary(self):
        t = A - HALF - START
        e = HALF/10000
        for y, down, up in [(-START+e, -1, 2), (-t, -1, 2), (-t+e, -2, 2),
                            (ZERO, -2, 2), (t, -2, 2), (t+e, -2, 1), (START, -2, 1)]:
            marks = relative(record(HALF, canonical(y, HALF)))
            self.assertEqual(marks, (0, -1, 1, down, up))
            a, b = movement(marks, 13, 17), movement(marks, 23, 12)
            self.assertEqual(a[1], b[1])
            self.assertLess(a[0], b[0])

    def test_reverse_both_movements(self):
        m = record(HALF, ZERO)
        for i in range(25):
            for j in range(25):
                self.assertEqual(movement(m, i, j), tuple(-x for x in movement(m, j, i)))

    def test_same_coordinate_on_both_outlines(self):
        m = record(A, HALF)
        for t in range(25):
            a, b = movement(m, 0, t)
            self.assertEqual(movement(m, 0, 5*(t%5)+t//5), (b, a))
            self.assertEqual(movement(m, t, t), (0, 0))

    def test_open_lower_limit_on_wide(self):
        # Right at the center, down and up one mark on either side.
        m = (0, -1, 0, -1, 1)
        b = band(m)
        low = (HALF+A)/2
        self.assertEqual(b.lo, low)
        y = HALF-low/2
        self.assertNotEqual(relative(record(low, y)), m)
        with self.assertRaises(ValueError):
            b.phase(low)
        for d in (low + HALF/10**20, HALF + START):
            left, right = b.phase(d)
            self.assertEqual((left, right), (HALF-d/2, d+d/2-A))
            self.assertEqual(relative(record(d, right)), m)
            self.assertNotEqual(relative(record(d, left)), m)
            self.assertEqual(movement(m, 13, 17), (-1, 1))
            self.assertEqual(movement(m, 23, 12), (-1, 1))

    def test_infeasible_and_corrupted_marks(self):
        self.assertIsNone(band((0, 1, 0, 0, 0)))     # left above center
        self.assertIsNone(band((0, -1, 1, 0, 0)))    # farther displacements closer
        for bad in [(0, 1), (1, 0, 0, 0, 0), (0, 0, .5, 0, 0)]:
            with self.assertRaises(ValueError):
                band(bad)
        with self.assertRaises(ValueError):
            Band((0,)*5, ZERO, None).phase(HALF)

    def test_span_and_tail(self):
        b = band((0,)*5)
        self.assertEqual((b.lo, b.hi), (A*2, None))
        self.assertFalse(b.contains(A*2))
        self.assertTrue(b.contains(STOP))
        self.assertEqual(b.phase(STOP), (A-Length(1), Length(1)-A))

    def test_open_ends_and_every_witness(self):
        for b in bands():
            self.assertFalse(b.contains(b.lo))
            if b.hi is not None:
                self.assertFalse(b.contains(b.hi))
            cuts = divisions(b)
            self.assertEqual(cuts[0], max(START, b.lo))
            self.assertEqual(cuts[-1], min(STOP, b.hi or STOP))
            for a, c in pairwise(cuts):
                self.assertLess(a, c)
                for d in (a, (a+c)/2, c):
                    if not b.contains(d):
                        continue
                    l, u = b.phase(d)
                    self.assertLess(l, u)
                    for y in ((l+u)/2, u):
                        self.assertEqual(relative(record(d, canonical(y, d))), b.marks)
                    # The left endpoint is excluded, including at the cut of the circle.
                    phi = l if l >= ZERO else l+d
                    self.assertNotEqual(relative(record(d, phi)), b.marks)

    def test_exact_phase_partition(self):
        pool = bands()
        for d in {x for b in pool for x in divisions(b)}:
            intervals = sorted(b.phase(d) for b in pool if b.contains(d))
            self.assertEqual(intervals[0][0], -d/2)
            self.assertEqual(intervals[-1][1], d/2)
            for (_, end), (start, _) in pairwise(intervals):
                self.assertEqual(end, start)


class Reader(unittest.TestCase):
    def test_exact_and_decimal_queries(self):
        self.assertEqual(amount(['0.50']), HALF)
        self.assertEqual(amount(['3/4']), HALF+START)
        self.assertEqual(amount(['-1', '1', '2']), A-HALF)
        self.assertEqual(show(A-HALF), '(-1+√3)/2')
        self.assertEqual(show(-A), '−√3/2')
        self.assertEqual(show(ZERO), '0')
        self.assertEqual(show(Length(1, -2, 5)), '(1−2√3)/5')

    def test_phase_cut(self):
        d = Length(1)
        self.assertEqual(arc(-START, ZERO, d), '{0} ∪ (3/4, 1)')
        self.assertEqual(arc(-HALF, START, d), '[0, 1/4] ∪ (1/2, 1)')
        self.assertEqual(arc(-HALF, -START, d), '(1/2, 3/4]')
        self.assertEqual(arc(ZERO, HALF, d), '(0, 1/2]')

    def test_no_link_distinct_from_phase_exclusion(self):
        upper = query(HALF, site=('upper', '0'))
        self.assertIn('No signed circulation link', upper[-1])
        wide = query(HALF, site=('wide', '1/2'))
        self.assertEqual(len(wide), 4)
        self.assertTrue(all(x.endswith('matching orders 0') for x in wide[1:]))
        self.assertIn('Below every', query(HALF/3)[-1])

    def test_phase_specific_wide(self):
        witness = query(HALF+START, START, site=('wide', '0'))
        self.assertTrue(any('13 → 17 against 23 → 12    (-1, 1) steps' in x for x in witness))
        omitted = query(HALF+START, START, site=('wide', '0'), limit=0)
        self.assertIn('omitted', omitted[-1])
        self.assertNotIn('13 → 17', ' '.join(query(HALF+START, START/2, site=('wide', '0'))))

    def test_original_position_and_bad_inputs(self):
        original = query(STOP, ZERO, problem='original', measurement='position', limit=1)
        self.assertIn('matching orders 1380', original[1])
        self.assertIn('0 → ', original[2])
        for args in ({'site': ('upper', '.75')}, {'phase': HALF}, {'limit': -1},
                     {'measurement': 'unknown'}, {'problem': 'other'}):
            with self.assertRaises(ValueError):
                query(HALF, **args)
        with self.assertRaises(ValueError):
            amount(['2', '3'])
        for d in (ZERO, -HALF, STOP+HALF):
            with self.assertRaises(ValueError):
                query(d)

    def test_limit_and_rounded_decimal_differ(self):
        exact = query((HALF+A)/2)
        self.assertTrue(all(line.endswith('matching orders 0') for line in exact[1:]))
        above = query(amount(['0.683013']))
        self.assertEqual(sum('13 → 17 against 23 → 12' in line for line in above), 3)

    def test_wide_order_disappears_at_the_span(self):
        # The same comparison works just below and above √3, at phase zero.
        for d in (A*2-HALF/100, A*2+HALF/100):
            m = record(d, ZERO)
            self.assertEqual(movement(m, 13, 17), movement(m, 23, 12))
        for b in bands():
            if b.contains(A*2):
                self.assertEqual(b.marks[4]-b.marks[3], 1)
                self.assertNotEqual(movement(b.marks, 13, 17), movement(b.marks, 23, 12))

    def test_movement_only_control_from_r405(self):
        # Matching 11 → 19 against 23 → 0 forces left and right to coincide.
        possible = [b for b in bands()
                    if movement(b.marks, 11, 19) == movement(b.marks, 23, 0)]
        self.assertTrue(all(b.marks[1] == b.marks[2] == 0 for b in possible))
        self.assertEqual(min(b.lo for b in possible), Length(1))
