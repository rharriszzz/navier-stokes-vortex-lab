"""Manufactured fields, orientation, strict comparisons and retained residuals for R394."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from math import pi
import unittest

import numpy as np

from physics_first.ring_agreement import Reading, compare
from physics_first.ring_grid import TrigRim
from physics_first.ring_loop import l1, tangent
from physics_first.ring_outline_geometry import OFFSETS, ZERO, prepare
from physics_first.ring_remainder import arc, forward
from physics_first.ring_remainder_measure import scalar
from physics_first.ring_retrace import Difference, EDGES, separation
from physics_first.ring_signal import along, analytic, disks, measure, turned
from physics_first.ring_signal_compare import budget, counts, select_pair
from physics_first.ring_signal_measure import extend, verify
from physics_first.ring_tangent import forward as derivative


def disk(name):
    return next((x, b, g) for field, x, b, w, g in disks() if field == name)


def example_edges():
    return {side: {kind: {(i, j): Difference(F(j-i), F(j-i), F(1, 2), F(3)) for i, j in EDGES}
                   for kind in ('loop', 'net')} for side in ('facing', 'far')}


class Orientation(unittest.TestCase):
    def test_rotation_is_signed_permutation(self):
        _, _, g = disk('smooth')
        for sign in (1, -1):
            a = turned(g, sign)
            self.assertTrue(np.array_equal(turned(a, -sign).u, g.u))
            self.assertTrue(np.array_equal(turned(a, sign).u, -g.u))
            self.assertEqual(abs(a.u).max(), abs(g.u).max())
            self.assertEqual(abs(a.u).sum(), abs(g.u).sum())

    def test_weight_rotation(self):
        vectors = {(3, 7): (F(3, 7), F(-1, 8)), (-4, 6): (F(9, 5), F(3, 11))}
        for sign in (1, -1):
            t = tangent(vectors, sign)
            self.assertEqual(tangent(t, -sign), vectors)
            self.assertEqual(l1(t), l1(vectors))
            self.assertEqual(t[3, 7], (-sign*F(1, 8), -sign*F(3, 7)))

    def test_wrong_direction_rejected(self):
        _, _, g = disk('smooth')
        with self.assertRaises(ValueError):
            turned(g, 0)
        with self.assertRaises(ValueError):
            analytic('other', 0, F(1, 500), 1.)

    def test_local_swirl(self):
        center, b, g = disk('swirl')
        for sign in (1, -1):
            rim = TrigRim(center, sign, np.full(128, b))
            base = prepare(rim, g, ZERO, sign)
            slope, start = along(base, g)
            self.assertAlmostEqual(start, sign*4*pi, places=10)
            np.testing.assert_allclose(slope.sum(axis=1), 0., atol=1e-12)
            for off in OFFSETS[1:]:
                end = prepare(rim, g, off, sign)
                _, final = along(end, g)
                self.assertAlmostEqual(final-start, -sign*4*pi*1e-6, places=10)

    def test_nonuniform_boundary(self):
        x, b, g = disk('smooth')
        for sign in (1, -1):
            rim = prepare(TrigRim(x, sign, np.full(128, b)), g, ZERO, sign)
            value = along(rim, g)[0]
            q, curl, _ = derivative(rim, turned(g, sign))
            np.testing.assert_allclose(value[:, ::-1], q, atol=1e-13)
            for method in (value, q, curl):
                np.testing.assert_allclose(method.sum(axis=1), sign*pi*np.array([2., 1.]), atol=1e-11)

    def test_direct_seam_both_sides(self):
        for name, sign in product(('kink_x', 'kink_z'), (1, -1)):
            center, b, g = disk(name)
            rim = TrigRim(center, sign, np.full(128, b))
            base = prepare(rim, g, ZERO, sign)
            for off in OFFSETS[1:]:
                end = prepare(rim, g, off, sign)
                path = arc(base, end, g)
                dl = measure(base, end, path)
                values = forward(replace(path, measure=dl), g.u)
                check = forward(path, turned(g, sign).u)
                np.testing.assert_allclose(values[:, ::-1], check, atol=1e-14)
                self.assertEqual(bool(abs(sum(values[1])) > 1e-10), bool(off['xz'.index(name[-1])]))

    def test_tangent_reversal_rejected(self):
        center, b, g = disk('swirl')
        rim = TrigRim(center, 1, np.full(128, b))
        x, y = [prepare(rim, g, pos, 1) for pos in OFFSETS[:2]]
        p = arc(x, y, g)
        with self.assertRaises(ValueError):
            measure(x, y, replace(p, measure=-p.measure))

    def test_missing_geometry_rejected(self):
        with self.assertRaises(ValueError):
            list(verify({}, 392))


class Decisions(unittest.TestCase):
    def test_extra_cost_used(self):
        a = scalar(4, 1)
        b = extend(a, F(1, 3))
        self.assertEqual(b.value, a.value)
        self.assertEqual(b.costs, (F(4, 3),)*3)
        d = budget(F(1, 2), F(1, 4), dict(delta='1/2', common='3/8', extra='.125', separate='1'))
        self.assertEqual(d.paired, F(3, 8))

    def test_missing_residual_rejected(self):
        old = dict(delta='1/2', common='3/8', extra='.0625', separate='1')
        for value, cost in [(F(1, 2), F(1)), (F(1), F(1)), (F(1, 2), F(0))]:
            with self.assertRaises(ValueError):
                budget(value, cost, old)

    def test_identity_and_tie(self):
        d = example_edges()
        first, _ = select_pair(d, 0, 0)
        self.assertEqual((first['fixed'], first['resolved']), (2, 0))
        tied, _ = select_pair(d, 0, 2)
        self.assertEqual((tied['facing_sign'], tied['far_sign']), ('fixed', 'unresolved'))
        with self.assertRaises(ValueError):
            select_pair(d, 8, 2)

    def test_order_on_one_side_only(self):
        row, _ = select_pair(example_edges(), 4, 20)
        self.assertEqual((row['facing'], row['far']), (4, -4))
        self.assertEqual((row['facing_sign'], row['far_sign']), ('positive', 'negative'))
        self.assertEqual(row['resolved'], 2)

    def test_gains_and_losses_separate(self):
        records = [dict(case='test', width_mm='0', earlier=i, resolved=j)
                   for i, j in [(1, 2), (0, 2), (1, 0), (0, 0), (2, 1), (0, 1)]]
        row = counts('group', 'kind', records, 'earlier')
        self.assertEqual((row['gained'], row['lost'], row['maps_neither']), (2, 1, 1))

    def test_unknown_reference_strict(self):
        for x, y in ((99, 101), (101, 99)):
            a = compare(Reading(F(x), F(0)), Reading(F(y), F(0)), F(y-x), F(0))
            self.assertEqual(a['decision'], 'open')
            self.assertEqual(a['percent'], 1.)

    def test_two_point_signed_boundary(self):
        for s in (-1, 1):
            for v in (1, 2, 3):
                self.assertEqual(separation(F(s*v), F(1, 4))['two_points'], 'unresolved')

    def test_zero_inside_ratio(self):
        a = compare(Reading(F(100), F(1)), Reading(F(101), F(1)), F(1), F(1, 3))
        self.assertEqual(a['low_percent'], 0.)
        self.assertEqual(a['decision'], 'open')
