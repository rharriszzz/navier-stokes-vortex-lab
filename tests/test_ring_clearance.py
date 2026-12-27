"""Exact R408 comparisons, coverage controls and the fixed-increment reader."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_clearance import (CUTOFF, ERROR, UNIT, Band, Best, Comparison, bands, best,
                                           closest, cut_is_safe, magnitude, rate, rates, scaled, slices)
from physics_first.ring_clearance_query import minima, query
from physics_first.ring_components import Axis, Grid, choices, projected
from physics_first.ring_rounding import HALF, Length, ZERO

WIDE = Comparison(13, 17, 23, 12)
GRID = Grid(Axis(2, 1), Axis(1, 2))
SLOPE = Length(2, -1, 2)


class Projection(unittest.TestCase):
    def test_both_sides_signed(self):
        self.assertEqual(WIDE.difference(GRID), (-2, 1, 0, 0))
        self.assertEqual(rate(WIDE.difference(GRID)), SLOPE)
        self.assertEqual(rate((-2, 1, 0, 1)), Length(0, 1, 2))
        self.assertEqual(rate((2, -1, 0, 0)), SLOPE)
        self.assertEqual(rate((0, 0, 0, 0)), ZERO)
        self.assertEqual(rate(WIDE.difference(UNIT)), Length(1))
        self.assertEqual(rate(Comparison(13, 17, 12, 23).difference(GRID)), ERROR)

    def test_extreme_magnitudes(self):
        self.assertEqual(magnitude(-96, 96), Length(-48, 48))
        self.assertEqual(magnitude(97, -56), Length(97, -56, 2))
        self.assertEqual(magnitude(-26, 15), Length(26, -15, 2))

    def test_uniform_rescaling(self):
        for d in (F(2, 3)+F(1, 10**9), F(3, 4), F(1)):
            self.assertEqual(choices(d, F(0)), [UNIT.x])
            for i, j in product(range(25), repeat=2):
                m = UNIT.movement(i, j)
                self.assertEqual(projected(m, d), tuple(scaled(u, d) for u in projected(m, 1)))
        self.assertNotIn(UNIT.x, choices(F(2, 3)))

    def test_precomputed_rates(self):
        pairs = [Comparison(i, j, 23, 12) for i, j in product(range(25), repeat=2)]
        for grid in (UNIT, GRID, bands()[0].grid):
            self.assertEqual(rates(pairs, grid), [rate(p.difference(grid)) for p in pairs])

    def test_enough_tail_margin(self):
        self.assertEqual(CUTOFF, F(1, 24))
        self.assertTrue(cut_is_safe(Length(-1, 1, 2)))
        self.assertFalse(cut_is_safe(ERROR/8))
        self.assertFalse(cut_is_safe(ZERO))
        self.assertTrue(cut_is_safe(ERROR/8+Length(1, 0, 10**19)))

    def test_reject_invalid_drawing(self):
        with self.assertRaises(ValueError):
            Comparison(1, 2, 3, 25).difference(GRID)


class Patterns(unittest.TestCase):
    def test_clipping_and_excluded_bounds(self):
        self.assertEqual(len(bands()), 300)
        self.assertEqual(bands()[0].lo, F(2, 49))
        for b in bands():
            self.assertFalse(b.contains(b.lo) or b.contains(b.hi))
            self.assertTrue(b.contains(b.example))
            self.assertTrue(CUTOFF < b.example < 1)
        self.assertIn(Band(GRID, F(1, 2), F(1)), bands())

    def test_active_grids(self):
        for a, b in slices(dict(enumerate(bands()))):
            d = (a+b)/2
            actual = {Grid(x, z) for x, z in product(choices(d), repeat=2)}
            self.assertEqual(actual, {p.grid for p in bands() if p.contains(d)})

    def test_each_cut_and_interior(self):
        parts = list(slices(dict(enumerate(bands()))))
        self.assertEqual(len(parts), 95)
        self.assertEqual(parts[::2], [(d, d) for d in sorted({F(2, k) for k in range(2, 49)} | {F(3, 4)})])
        self.assertEqual(parts[1::2], [(x[0], y[0]) for x, y in zip(parts[::2], parts[2::2])])

    def test_tied_values_preserve_all_keys(self):
        self.assertEqual(best([(HALF, 2), (ZERO, 9), (HALF, 3), (ZERO, 1)]), Best(ZERO, (9, 1)))

    def test_wide_minimum_and_infimum(self):
        book = dict(enumerate(bands(), 1))
        c = {k: rate(WIDE.difference(b.grid)) for k, b in book.items()}
        self.assertEqual(closest(book, c, 'unit'), Best(Length(1), (296,)))
        self.assertEqual(closest(book, c, 'three_quarters'), Best(SLOPE*3/4, (291, 297)))
        self.assertEqual(closest(book, c, 'infimum'), Best(SLOPE/2, (291,)))
        self.assertFalse(book[291].contains(F(1, 2)))

    def test_wide_just_above_half(self):
        for eps in (F(1, 10**15), F(1, 1000), F(1, 6)):
            d = F(1, 2)+eps
            lo_x, hi_x = GRID.x.arc(d)
            lo_z, hi_z = GRID.z.arc(d)
            self.assertEqual((lo_x, hi_x), (1-3*d/2, d/2))
            self.assertEqual((lo_z, hi_z), (-d/2, 3*d/2-1))
            self.assertEqual(hi_x-lo_x, hi_z-lo_z)
            self.assertEqual(hi_z-lo_z, 2*eps)
        self.assertEqual(choices(F(1, 2)), [Axis(2, 2)])


class Reader(unittest.TestCase):
    def test_empty(self):
        self.assertFalse(minima([], [GRID]))
        lines = query(F(1), site=('upper', '0.5'))
        self.assertIn('No signed circulation link', lines[-1])

    def test_lower_bound_at_exactly_half(self):
        lines = query(F(1, 2), limit=0)
        self.assertIn('√3/2', lines[1])
        self.assertIn('Closest orders 11', lines[2])
        self.assertIn('[0, 1/2)', lines[3])

    def test_wide_fixed_offsets_and_widths(self):
        kwargs = dict(delta=F('0.501'), x=F('0.2495'), z=F('0.2515'), site=('wide', '0'))
        for q, verdict in [('0.033', 'excluded'), ('0.034', 'possible')]:
            lines = query(**kwargs, half_width=F(q))
            self.assertIn('0.067121273', lines[1])
            self.assertIn(verdict, lines[2])
            self.assertIn('13 → 17', lines[-1])
            self.assertIn('23 → 12', lines[-1])
            self.assertIn('order 22246', lines[-1])

    def test_closed_intervals_touch(self):
        for w, verdict in [(F(1, 4), 'possible'), (F(1, 4)-F(1, 10**30), 'excluded')]:
            lines = query(F(1), measurement='position', half_width=w, limit=0)
            self.assertIn('1/2', lines[1])
            self.assertIn(verdict, lines[2])

    def test_original(self):
        lines = query(F(3, 4), problem='original', limit=0)
        self.assertIn('3√3/8', lines[1])
        self.assertIn('Closest orders 9', lines[2])

    def test_very_small_steps(self):
        lines = query(F(1, 10**20), problem='original', x=F(0), limit=0)
        self.assertIn('√3/2', lines[1])

    def test_invalid(self):
        for args in [dict(delta=0), dict(delta=F(101, 100)), dict(x=-1), dict(z=1), dict(limit=-1),
                     dict(half_width=-1), dict(measurement='both'), dict(problem='other'),
                     dict(site=('missing', '1'))]:
            with self.assertRaises(ValueError):
                query(**{'delta': F(1), **args})


if __name__ == '__main__':
    unittest.main()
