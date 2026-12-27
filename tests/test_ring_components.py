"""R407. Check the one-axis intervals, two-axis readings and phase lookup."""
import csv
import unittest
from fractions import Fraction as F
from itertools import pairwise, product
from pathlib import Path

from physics_first.ring_components import (MINIMUM_SEARCH, WIDE, Axis, Grid, Span, allowance,
                                           axes, choices, grids, marks, projected)
from physics_first.ring_components_query import arc, matches, query
from physics_first.ring_rounding import Length
from physics_first.ring_rounding_query import select

SCALE = F(5, 4)
EPS = F(1, 10**30)
SPLIT = Axis(1, 1)
ZERO = Axis(0, 0)
RIGHT = Axis(1, 0)  # +1 shares the center
LEFT = Axis(0, 1)   # −1 shares the center


class OneAxis(unittest.TestCase):
    def test_both_sides_of_a_negative_tie(self):
        self.assertEqual(marks(2, 0), (0, 0, 1))
        self.assertEqual(marks(2, EPS), (-1, 0, 0))
        self.assertEqual(marks(2, 2-EPS), (-1, -1, 0))

    def test_original_at_a_halfway_point(self):
        self.assertEqual(marks(1, F(1, 2)), (-1, 0, 1))
        self.assertEqual(marks(1, F(1, 2)+EPS), (-2, -1, 0))
        self.assertEqual(choices(1), [SPLIT])

    def test_exact_phase_arcs(self):
        self.assertEqual(SPLIT.arc(SCALE), (F(-3, 8), F(3, 8)))
        self.assertEqual(RIGHT.arc(SCALE), (F(3, 8), F(5, 8)))
        self.assertEqual(LEFT.arc(SCALE), (F(-5, 8), F(-3, 8)))
        self.assertEqual(ZERO.arc(3), (F(-1, 2), F(1, 2)))

    def test_wrap_and_single_point(self):
        self.assertEqual(arc(SPLIT, 1), '[0, 1)')
        self.assertEqual(arc(SPLIT, SCALE), '[0, 3/8] ∪ (7/8, 5/4)')
        self.assertEqual(arc(LEFT, SCALE), '(5/8, 7/8]')
        self.assertEqual(arc(RIGHT, SCALE), '(3/8, 5/8]')
        self.assertEqual(arc(LEFT, 2), '{0} ∪ (1, 2)')

    def test_open_spans(self):
        self.assertEqual(SPLIT.span, Span(F(2, 3), F(2)))
        self.assertEqual(RIGHT.span, Span(F(1), None))
        self.assertEqual(LEFT.span, RIGHT.span)
        self.assertEqual(ZERO.span, Span(F(2), None))
        self.assertIsNone(Axis(2, 0).span)
        self.assertIsNone(Axis(0, 2).span)
        self.assertIsNone(Grid(SPLIT, ZERO).span)
        self.assertEqual(Grid(RIGHT, SPLIT).span, Span(F(1), F(2)))

    def test_three_quarters(self):
        self.assertEqual(choices(WIDE), [Axis(1, 2), SPLIT, Axis(2, 1)])
        for phase, expected in [(0, SPLIT), (F(1, 8), SPLIT), (F(1, 8)+EPS, Axis(2, 1)),
                                (F(3, 8), Axis(2, 1)), (F(3, 8)+EPS, Axis(1, 2)),
                                (F(5, 8), Axis(1, 2)), (F(5, 8)+EPS, SPLIT)]:
            self.assertEqual(choices(WIDE, phase), [expected])

    def test_meeting_endpoints_are_excluded(self):
        self.assertEqual(choices(2-EPS), [LEFT, SPLIT, RIGHT])
        self.assertEqual(choices(2), [LEFT, RIGHT])
        self.assertEqual(choices(2+EPS), [LEFT, ZERO, RIGHT])
        self.assertEqual(Axis.at(1, F(1, 2)), SPLIT)
        self.assertEqual(Axis.at(1+EPS, F(1, 2)), RIGHT)

    def test_circle_is_covered_exactly_once(self):
        cuts = {MINIMUM_SEARCH, WIDE, SCALE, F(2), F(3)}
        for axis in axes():
            cuts.add(axis.span.lo)
            if axis.span.hi:
                cuts.add(axis.span.hi)
        for d in {v+e for v in cuts for e in (0, EPS, -EPS)} | {F(1, 10**20), F(10**20)}:
            arcs = [a.arc(d) for a in choices(d)]
            self.assertEqual(arcs[0][0], -d/2)
            self.assertEqual(arcs[-1][1], d/2)
            self.assertTrue(all(a[1] == b[0] for a, b in pairwise(arcs)))
            for axis in choices(d):
                lo, hi = axis.arc(d)
                self.assertLess(lo, hi)
                for phi in (hi % d, axis.sample(d)):
                    self.assertEqual(Axis.at(d, phi), axis)
            if d >= MINIMUM_SEARCH:
                self.assertEqual(set(choices(d)), {a for a in axes() if a.span.contains(d)})

    def test_invalid_measurements(self):
        for d, y in [(0, 0), (-1, 0), (1, -EPS), (1, 1), (1, 0.1), (0.1, 0)]:
            with self.assertRaises(ValueError):
                choices(d, y)
        for k in (-1, 1.5, True):
            with self.assertRaises(ValueError):
                Axis(0, k)
        for a, d in ((SPLIT, 2), (ZERO, 2), (RIGHT, 1), (Axis(2, 0), 1)):
            with self.assertRaises(ValueError):
                a.arc(d)


class TwoAxes(unittest.TestCase):
    def test_inventory_and_crossing_spans(self):
        self.assertEqual(len(set(axes())), 19)
        self.assertEqual(len(set(grids())), 79)
        for d in (MINIMUM_SEARCH, WIDE, F(1), SCALE, F(2), F(3), F(19)):
            self.assertEqual({g for g in grids() if g.span.contains(d)},
                             {Grid(x, z) for x, z in product(choices(d), repeat=2)})

    def test_signed_displacements_and_reversal(self):
        grid = Grid(Axis(2, 1), Axis(1, 2))
        self.assertEqual(grid.movement(13, 17), (-1, -1, 1, 1))
        self.assertEqual(grid.movement(23, 12), (1, -2, 1, 1))
        for i, j in product(range(25), repeat=2):
            u, v = grid.movement(0, i), grid.movement(0, j)
            self.assertEqual(grid.movement(i, j), tuple(b-a for a, b in zip(u, v, strict=True)))

    def test_zero_on_both_axes(self):
        self.assertEqual(marks(3, 0), (0, 0, 0))
        grid = Grid(ZERO, ZERO)
        self.assertEqual(grid.positions, ((0, 0),)*5)
        self.assertEqual({grid.movement(0, i) for i in range(25)}, {(0,)*4})

    def test_r405_allowance(self):
        self.assertEqual(allowance(WIDE), Length(3, 3, 8))
        self.assertLess(allowance(MINIMUM_SEARCH), Length(1, 0, 4))

    def test_projection_preserves_different_integer_steps(self):
        # Includes differences of two movements in the finite search.
        seen = {projected((x, z, 0, 0), WIDE)[0]
                for x, z in product(range(-24, 25), repeat=2)}
        self.assertEqual(len(seen), 49**2)

    def test_wide_before_projection(self):
        grid = Grid(*(Axis.at(WIDE, F(1, 5)) for _ in range(2)))
        self.assertEqual(projected(grid.movement(13, 17), WIDE),
                         (Length(-3, -6, 8), Length(3, 6, 8)))
        self.assertEqual(projected(grid.movement(23, 12), WIDE),
                         (Length(3, -3, 8), Length(3, 6, 8)))

    def test_wide_first_and_later_matches(self):
        for d, expected in [(WIDE, []), (F(1), []), (1+EPS, [Grid(RIGHT, SPLIT)]),
                            (SCALE, [Grid(RIGHT, SPLIT)]), (2-EPS, [Grid(RIGHT, SPLIT)]),
                            (F(2), []), (2+EPS, [Grid(ZERO, ZERO), Grid(RIGHT, ZERO)])]:
            found = [g for g in grids() if g.span.contains(d) and
                     g.movement(13, 17) == g.movement(23, 12)]
            self.assertCountEqual(found, expected)
        grid = Grid(Axis.at(SCALE, F(1, 2)), Axis.at(SCALE, 0))
        self.assertEqual(projected(grid.movement(13, 17), SCALE),
                         (Length(0, -5, 8), Length(0, 5, 8)))

    def test_injective_axes_cannot_hide_a_changed_component(self):
        for axis in axes():
            a, b = axis.negative, axis.positive
            if not a or not b:
                continue
            p = (-a, 0, b)
            original = {}
            for i, j in product(range(3), repeat=2):
                self.assertEqual(original.setdefault(p[j]-p[i], j-i), j-i)

    def test_invalid_index(self):
        for i in (-1, 25, 0.5, False):
            with self.assertRaises(ValueError):
                Grid(LEFT, RIGHT).movement(i, 0)
        with self.assertRaises(ValueError):
            projected((0, 0, 0, 0), 0)


class Reader(unittest.TestCase):
    def test_reader_recovers_each_archived_pattern(self):
        doc = Path(__file__).resolve().parents[1]/'docs/physics-first'

        def rows(study, name):
            with (doc/study/(name+'.csv')).open(newline='') as stream:
                return list(csv.DictReader(stream))

        by_shape = {r['geometry']: set(r['bands'].split()) for r in rows('r407', 'geometry')}
        orders = rows('r405', 'orders')
        for p, mode in product(('pairs', 'original'), ('position', 'combined')):
            selected = select(doc/'r405', p, mode, None)
            wanted = {r['number']: by_shape[r['geometry']] for r in orders
                      if r['problem'] == p and (mode == 'position' or r['circulation_link'])}
            self.assertCountEqual((item[2] for item in selected), wanted.keys())
            for row in rows('r407', 'bands'):
                d = F(row['delta'])
                pattern = Grid(*(Axis.at(d, F(row[k+'_phase'])) for k in ('x', 'z')))
                found = {item[2] for item in matches(selected, pattern)}
                self.assertEqual(found, {n for n, ids in wanted.items() if row['band'] in ids})

    def test_wide_at_three_quarters(self):
        rows = query(WIDE, site=('wide', '0'))
        self.assertEqual(len(rows), 10)
        self.assertTrue(all(r.endswith('matching orders 0') for r in rows[1:]))

    def test_shared_original_and_no_link(self):
        lines = query(3, 0, 0, problem='original', site=('lower', '0'))
        self.assertTrue(lines[1].endswith('matching orders 3'))
        self.assertIn('0 → 4 against 0 → 3', '\n'.join(lines))
        self.assertEqual(query(3, site=('upper', '0'))[-1], 'No signed circulation link on this map.')

    def test_exact_tie_and_fixed_phase(self):
        for d, present in [(F(1), False), (SCALE, True), (F(2), False), (F(3), True)]:
            lines = query(d, F(1, 2), 0, site=('wide', '0'), limit=10)
            self.assertEqual(any('13 → 17 against 23 → 12' in line for line in lines), present)
        result = query(SCALE, F(1, 2), limit=0)
        intervals = [r for r in result if r.startswith('x ')]
        self.assertEqual(len(intervals), 3)
        self.assertTrue(all(r.startswith('x (3/8, 5/8]') for r in intervals))
        totals = [int(r.split()[-1]) for r in intervals]
        self.assertEqual([r for r in result if r.startswith('  ')],
                         [f'  {n} further orders omitted' for n in totals if n])

    def test_all_signed_orders_and_patterns(self):
        folder = Path(__file__).resolve().parents[1]/'docs/physics-first/r405'
        for problem, count in [('pairs', 377), ('original', 49)]:
            orders = select(folder, problem, 'combined', None)
            self.assertEqual(len(orders), count)
            self.assertEqual(len(list(matches(orders, Grid(ZERO, ZERO)))), count)
            self.assertFalse(any(matches(orders, Grid(SPLIT, SPLIT))))

    def test_bad_input(self):
        for options in (dict(x=-EPS), dict(z=1), dict(site=('upper', '1')), dict(limit=-1),
                        dict(problem='unknown'), dict(measurement='speed')):
            with self.assertRaises(ValueError):
                query(F(1), **options)
