"""R409 exact arithmetic, decimal intervals and direct reader behavior."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_clearance import Comparison, bands
from physics_first.ring_components import Axis, Grid
from physics_first.ring_display import (HALF, ONE, ZERO, Span, axes, breakpoints, candidate, display,
                                        divide, format_code, multiply, nearest_even, phase_range,
                                        pieces, rational, reported, sample_phase, slopes, union, unit)
from physics_first.ring_display_query import query, reports
from physics_first.ring_rounding import Length
from physics_first.ring_rounding_query import amount

WIDE = Comparison(13, 17, 23, 12)
FIRST = Length(13, 26, 110)
END = Length(-3, 3, 4)
MIDDLE = Length(3, 6, 22)
LAST = Length(-17, 17, 20)
EPS = ONE/10**22
GRID = Grid(Axis(2, 1), Axis(1, 2))
RATE = slopes(WIDE, GRID)


class Exact(unittest.TestCase):
    def test_products_and_division(self):
        root = Length(0, 1)
        self.assertEqual(multiply(root, root), Length(3))
        for a, b in product((ZERO, ONE, -root, HALF-root, FIRST, EPS), (root, -ONE, LAST, EPS)):
            self.assertEqual(multiply(divide(a, b), b), a)
            self.assertEqual(divide(multiply(a, b), b), a)
        with self.assertRaises(ZeroDivisionError):
            divide(HALF, ZERO)

    def test_signed_half_integers_and_neighbors(self):
        for i in range(-101, 102):
            x = Length(2*i+1)/2
            self.assertEqual(nearest_even(x), i+i%2)
            self.assertEqual(nearest_even(-x), -nearest_even(x))
            self.assertEqual(nearest_even(x+EPS), i+1)
            self.assertEqual(nearest_even(x-EPS), i)

    def test_display_scales(self):
        for places in (1, 2):
            for j in range(-61, 62):
                self.assertEqual(display(unit(places)*j/2, places), round(F(j, 2)))
        self.assertEqual(format_code(-7, 1), '−0.7')
        self.assertEqual(format_code(-1, 2), '−0.01')
        self.assertEqual(format_code(108, 2), '1.08')
        self.assertEqual(format_code(0, 2), '0.00')

    def test_bad_precision(self):
        for n in (0, -1, 3, 1.0, True):
            with self.assertRaises(ValueError):
                unit(n)

    def test_exact_parser(self):
        self.assertEqual(amount(['13', '26', '110']), FIRST)
        self.assertEqual(amount(['0.54']), rational(F(27, 50)))
        with self.assertRaises(ValueError):
            amount(['7', '8'])


class Intervals(unittest.TestCase):
    def test_closed_singleton_and_empty_spans(self):
        self.assertTrue(Span(FIRST, FIRST, True, True).contains(FIRST))
        self.assertFalse(Span(FIRST, END, False, True).contains(FIRST))
        self.assertTrue(Span(FIRST, END, False, True).contains(END))
        for args in [(FIRST, FIRST, True, False), (FIRST, FIRST, False, False),
                     (END, FIRST, True, True)]:
            with self.assertRaises(ValueError):
                Span(*args)

    def test_hole_and_join(self):
        a = Span(ZERO, FIRST, False, False)
        b = Span(FIRST, END, False, True)
        self.assertEqual(union([b, a]), [a, b])
        self.assertEqual(union([a, b, Span(FIRST, FIRST, True, True)]),
                         [Span(ZERO, END, False, True)])
        self.assertEqual(union([a, a, Span(ZERO, HALF, True, True)]),
                         [Span(ZERO, FIRST, True, False)])
        self.assertFalse(union([]))

    def test_intersecting_ranges_keep_endpoint(self):
        a = Span(FIRST, LAST, False, False)
        b = Span(END, LAST, False, True)
        c = Span(MIDDLE, MIDDLE, True, True)
        self.assertEqual(union([a, b, c]), [Span(FIRST, LAST, False, True)])

    def test_pieces_retain_both_endpoints(self):
        interval = Span(ONE/20, ONE*3/20, True, True)
        parts = list(pieces((ONE, ZERO, ZERO, ZERO), interval, 1))
        self.assertEqual([(s.lo == s.hi, r.values[0]) for s, r in parts],
                         [(True, 0), (False, 1), (True, 2)])
        self.assertTrue(parts[0][1].matched)
        self.assertFalse(parts[1][1].matched)
        self.assertEqual(list(breakpoints(ZERO, interval, 2)), [])

    def test_possible_equal_gap(self):
        # A gap of exactly one display step can still fit the bin around zero.
        v = (ONE, ZERO, -ONE, ZERO)
        self.assertTrue(reported(v, ONE/20, 1).matched)
        self.assertFalse(reported(v, ONE/20+EPS, 1).matched)
        self.assertFalse(reported(v, ONE/20, 2).matched)

    def test_exact_first_and_second_windows(self):
        for lo, hi, take, value in ((FIRST, END, False, 7), (MIDDLE, LAST, True, 8)):
            for d in (lo+EPS, (lo+hi)/2, hi-EPS):
                self.assertEqual(reported(RATE, d, 1).values, (-value, value)*2)
            for d in (lo-EPS, hi+EPS):
                self.assertFalse(reported(RATE, d, 1).matched)
            for d in (lo, hi):
                r = reported(RATE, d, 1)
                self.assertEqual(r.matched, take)
                self.assertEqual(r.ties, (2,) if d == lo else (0, 1, 3))

    def test_window_pruning(self):
        band = bands()[290]
        self.assertEqual(band.grid, GRID)
        self.assertEqual(candidate(WIDE, band, 1), Span(HALF, Length(2, 1, 5), False, True))
        self.assertIsNone(candidate(WIDE, band, 2))
        with self.assertRaises(ValueError):
            candidate(Comparison(1, 2, 1, 2), band, 1)


class Phases(unittest.TestCase):
    def test_all_grid_patterns_at_exact_crossings(self):
        for d in (FIRST, END, MIDDLE, LAST, ONE, HALF, ONE*2/3):
            expected = {b.grid for b in bands() if rational(b.lo) < d < rational(b.hi)}
            actual = {Grid(*g) for g in product(axes(d), repeat=2)}
            self.assertEqual(actual, expected)
            for x in axes(d):
                phi = sample_phase(x, d)
                self.assertEqual(axes(d, phi), (x,))

    def test_coordinate_tie_direction(self):
        self.assertEqual(axes(ONE*2/3, ZERO), (Axis(1, 2),))
        self.assertEqual(axes(ONE*2/3+EPS, ZERO), (Axis(1, 1),))
        self.assertEqual(axes(ONE*2/3-EPS, ZERO), (Axis(2, 2),))
        self.assertEqual(axes(EPS), (Axis(10**22, 10**22),))

    def test_fixed_windows(self):
        self.assertEqual(phase_range(GRID.x, FIRST), (ONE-FIRST*3/2, FIRST/2))
        self.assertEqual(phase_range(GRID.z, FIRST), (-FIRST/2, FIRST*3/2-ONE))
        self.assertEqual(axes(FIRST, FIRST/2), (GRID.x,))
        self.assertEqual(axes(FIRST, FIRST/2+EPS), (GRID.z,))

    def test_bad_offsets(self):
        for d, p in ((ZERO, None), (ONE+EPS, None), (ONE, -EPS), (HALF, HALF)):
            with self.assertRaises(ValueError):
                axes(d, p)
        with self.assertRaises(ValueError):
            phase_range(GRID.x, HALF)


class Reader(unittest.TestCase):
    def test_wide_controls(self):
        for d, x, z, n, pair in [('0.501', '0.2495', '0.2515', 1, ('−0.7', '−0.6')),
                                 ('0.54', '0.23', '0.31', 1, ('−0.7', '−0.7')),
                                 ('0.54', '0.23', '0.31', 2, ('−0.74', '−0.67')),
                                 ('0.54', '0', '0', 1, ('−1.5', '−0.4'))]:
            out = query(*(rational(F(v)) for v in (d, x, z)), digits=n, order=22246)
            self.assertIn('13 → 17 ('+pair[0], out[-1])
            self.assertIn('23 → 12 ('+pair[1], out[-1])
            self.assertIn(f'orders {int(pair[0] == pair[1])} of 1', out[1])

    def test_exact_matching_orders(self):
        for d, n in ((FIRST, 0), (FIRST+EPS, 3), (END, 0), (MIDDLE, 3), (LAST, 3)):
            lines = query(d, limit=0)
            self.assertEqual(lines[1], f'Distinct matching orders {n} of 377')

    def test_known_original_and_equal_offsets(self):
        d = ONE*11/30
        lines = query(d, problem='original', measurement='position', limit=0)
        self.assertIn('58 of 1380', lines[1])
        self.assertIn('0 of 49', query(d, problem='original')[1])
        self.assertIn('0 of 377', query(MIDDLE, x=HALF, z=HALF)[1])

    def test_reversal_in_reader(self):
        orders = [('wide', '0', '1', *WIDE), ('wide', '0', '2', 17, 13, 12, 23)]
        for d in (FIRST, MIDDLE, LAST+EPS):
            (_, a, b), (_, c, e) = reports(orders, GRID, d, 1)
            self.assertEqual(a+b, tuple(-x for x in c+e))

    def test_missing_link_and_invalid_selection(self):
        self.assertIn('No signed circulation link', query(HALF, site=('upper', '0'))[-1])
        for kw in (dict(digits=3), dict(order=1), dict(order=22246, problem='original'),
                   dict(limit=-1), dict(site=('missing', '0'))):
            with self.assertRaises(ValueError):
                query(HALF, **kw)


if __name__ == '__main__':
    unittest.main()
