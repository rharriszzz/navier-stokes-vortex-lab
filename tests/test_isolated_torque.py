"""Exact angular momentum and negative controls for the static R304 check."""
from fractions import Fraction as F
import importlib.util
import unittest
from unittest.mock import patch

import numpy as np

from physics_first.disk_circulation import Edges


@unittest.skipUnless(importlib.util.find_spec('CoolProp'), 'requires the R294 environment')
class MomentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import isolated_torque
        cls.op = isolated_torque

    def test_actual_face_moment_and_translation_for_unbalanced_loads(self):
        # A unit shift parallel to a force leaves its moment unchanged.
        mx, my = np.full((2, 5, 7), F(0))
        mx[2, 1], my[1, 5] = F(3), F(-2)
        h = F(2, 3)
        base = self.op.moment(Edges(mx, my), h)
        self.assertEqual(base, h**3*(-2*5-3*2))
        moved = Edges(np.roll(mx, 1, axis=1), np.roll(my, 2, axis=0))
        self.assertEqual(self.op.moment(moved, h), base)
        self.assertEqual(self.op.moment(moved, h, (2, -3)), base+h**2*(4-9))

    def test_sparse_stream_prediction_at_nonunit_scale(self):
        h, rho = F(2, 9), F(5, 3)
        a, b = F(-2, 3), F(7, 5)
        psi = np.full((14, 17), F(0))
        psi[6, 6], psi[7, 8] = a, b
        e = self.op.stream(psi, h)
        for weight in (F(0), F(-1, 6), F(3, 11)):
            row = self.op.budget(e, rho, h, weight)
            self.assertEqual(row['divergence'], 0)
            expected = rho*weight*a*b/4
            for key in ('torque_rates', 'torque_cuts', 'torque_shifted'):
                self.assertEqual(row[key], expected)
            self.assertFalse(any(row['local_errors'].values()))

    def test_general_corner_identity_and_reflection_on_rectangular_grid(self):
        rng = np.random.default_rng(304)
        e = Edges(*np.full((2, 15, 18), F(0)))
        for a in e:
            a[5:-5, 5:-5] = rng.integers(-7, 8, size=(5, 8))*F(1, 5)
        mirror = self.op.reflect_x(e)
        np.testing.assert_array_equal(self.op.reflect_x(mirror), e)
        for w in (F(0), F(-1, 6)):
            first, second = [self.op.budget(v, F(7, 4), F(3, 7), w) for v in (e, mirror)]
            self.assertEqual(first['torque_rates'], -second['torque_rates'])
            for row in (first, second):
                self.assertEqual(row['torque_rates'], row['torque_cuts'])
                self.assertEqual(row['torque_rates'], row['prediction']['torque'])
                self.assertEqual(row['power']['net'], 0)
                self.assertFalse(any(row['local_errors'].values()))
                self.assertEqual(bool(row['torque_rates']), bool(w))
                self.assertEqual(bool(row['torque_by_corner']), bool(w))

    def test_rejects_periodic_seam(self):
        u, v = np.full((2, 13, 15), F(0))
        u[6, -2] = F(1)
        with self.assertRaisesRegex(ValueError, 'zero margin'):
            self.op.budget(Edges(u, v), F(1), F(1), F(-1, 6))


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'requires the water control environment')
class ComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import isolated_torque_check
        cls.driver = isolated_torque_check

    def test_missing_second_cut_hides_torque(self):
        d = self.driver
        row = d.budget(d.examples()['stream'], d.RHO, d.H, d.TWO_INTERVAL)
        self.assertTrue(all(d.checks(row, d.TWO_INTERVAL, True).values()))
        self.assertEqual(row['torque_rates'], F(-1, 12))
        self.assertEqual(row['torque_by_corner'], [[7, 5, F(-1, 24)], [5, 6, F(-1, 24)]])
        yx = row['cuts']['yx']
        self.assertEqual(yx['short']+yx['long_once'], 0)
        yx['total'] += F(1, 12)
        self.assertFalse(d.checks(row, d.TWO_INTERVAL, True)['links'])

    def test_general_input_has_nontrivial_density_work_and_both_cut_sums(self):
        d = self.driver
        row = d.budget(d.examples()['general'], d.RHO, d.H, d.TWO_INTERVAL)
        self.assertTrue(all(d.checks(row, d.TWO_INTERVAL, False).values()))
        self.assertEqual(row['power']['density'], F(1, 2))
        self.assertEqual(row['cuts']['yx']['total'], F(11, 48))
        self.assertEqual(row['cuts']['xy']['total'], F(13, 48))
        self.assertEqual(row['torque_rates'], F(-1, 24))

    def test_prerequisite_or_local_failure_stops_immediately(self):
        d = self.driver
        ok = dict(gates=dict(periodic=True), stop='static comparison complete')
        bad = dict(gates=dict(periodic=False), stop='failed prerequisite')
        with patch.object(d.flux_work_check, 'run', side_effect=[ok, bad]):
            report = d.run()
            self.assertEqual(report['stop'], 'R302 failed')
            self.assertFalse(report['cases'])
        row = d.budget(d.examples()['stream'], d.RHO, d.H, F(0))
        row['local_errors']['work_0'] = F(1, 10000000000000000)
        with patch.object(d.flux_work_check, 'run', return_value=ok), \
                patch.object(d, 'budget', return_value=row) as evaluate:
            self.assertEqual(d.run()['stop'], 'stream original R301 failed control')
            evaluate.assert_called_once()
