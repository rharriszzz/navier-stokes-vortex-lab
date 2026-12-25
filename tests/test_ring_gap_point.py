"""Point-only kernels, exact cost arithmetic, and strict end-to-end decision gates."""
from fractions import Fraction as F
from math import comb, inf, nextafter
import unittest

import numpy as np

from physics_first import ring_gap_point as point, ring_gap_point_control as control
from physics_first import ring_gap_point_readings as direct
from physics_first.ring_average import SquareSource
from physics_first.ring_calibration import Interval
from physics_first.ring_grid import TrigRim
from physics_first.ring_mean_modes import CELL, REACH, basis
from physics_first.ring_mixed import H
from physics_first.ring_offsets import PHASES, Spectrum
from physics_first.ring_reconstruct import corrected
from physics_first.ring_width_bound import moments
from physics_first.ring_width_modes import catalogue, mode_data, values


def fixed(x):
    return Interval(x, x, x)


class PointArithmetic(unittest.TestCase):
    def test_outward_cost_including_small_terms(self):
        terms = [1., 2.**-53, 2.**-54, 2.**-100]
        self.assertGreater(F(point.cost(*terms)), sum(map(F, terms)))
        self.assertEqual(point.cost(0., 0.), 0.)
        for bad in [(), (1., -1.)]:
            with self.assertRaises(ValueError):
                point.cost(*bad)

    def test_cancellation_and_asymmetric_intervals(self):
        tiny = Interval(2.**-71, 2.**-73, 2.**-70)
        value = point.total(fixed(1.), tiny, subtract=(fixed(1.),))
        self.assertEqual(value.value, tiny.value)
        self.assertLess(value.low, tiny.low)
        self.assertGreater(value.high, tiny.high)
        twice = point.total(tiny, subtract=(tiny,))
        self.assertEqual(twice.value, 0.)
        self.assertLess(twice.low, tiny.low-tiny.high)
        self.assertGreater(twice.high, tiny.high-tiny.low)

    def test_quarter_requires_both_strict_inequalities(self):
        for side, sign in [('lower', -1), ('upper', 1)]:
            value = sign*.75
            for direction in (-1, 1):
                edge = value+direction*.0625
                for endpoint, passed in [(edge, False), (nextafter(edge, value), True),
                                         (nextafter(edge, direction*inf), False)]:
                    limit = Interval(value, min(value, endpoint), max(value, endpoint))
                    test = point.strict_test('synthetic', side, limit)
                    self.assertEqual(test['resolved'], passed)
                    if endpoint == edge:
                        self.assertEqual(test['slack'], 0.)
        with self.assertRaises(ValueError):
            point.strict_test('synthetic', 'other', fixed(0.))

    def test_monotone_transfer_keeps_endpoint_charges(self):
        a = (Interval.around(-.9, .01), fixed(-.6))
        b = (fixed(-.7), Interval.around(-.4, .02))
        result = point.width_limits(a, b, (Interval.around(.125, .01), fixed(.5)))
        self.assertEqual(result, (a[0], b[1]))
        for rates in [(fixed(0.), fixed(.5)), (fixed(-.25), fixed(.5)),
                      (fixed(.5), fixed(.25)), (Interval(.25, .1875, .25), fixed(.5)),
                      (fixed(.25), Interval(.5, .5, .625))]:
            with self.assertRaises(ValueError):
                point.width_limits(a, b, rates)

    def test_archive_serialization_preserves_every_number(self):
        # R375 Gauss variants omit alternate fields. Other coarse rows use None.
        rows = [dict(a=0., b=None), dict(a=1.)]
        old = [dict(a='0.0', b=''), dict(a='1.0', b='')]
        direct.same_rows(rows, old, 'example')
        for altered in [[dict(a=0., b=0.), rows[1]], [rows[0], dict(a=nextafter(1., inf))],
                        [dict(a=0., b=None, c=None), rows[1]], rows[:1]]:
            with self.assertRaises(ValueError):
                direct.same_rows(altered, old, 'example')


class PointKernels(unittest.TestCase):
    def test_inverse_on_point_powers(self):
        t = np.linspace(0., 1., 43)
        u = np.arange(-1, 3)-t[:, None]
        w = corrected(t, 1.)
        for k, target in enumerate((1., 0., -1/12, 0., control.quartic(t))):
            np.testing.assert_allclose(np.sum(w*u**k, axis=1), target, atol=2e-15, rtol=0)
        m = values(t, 7, F(0))[1]
        # The degree-34 binary weights need not sum to exactly one.
        # Check the quadratic product at the original 43 abscissas and
        # separate weight summation from the independent exact identity.
        weights = basis(t, CELL)
        np.testing.assert_allclose(m[:, 2], (-2/75)*weights.sum(axis=1), atol=3e-17, rtol=0)
        expected = 8*control.quartic(t)/float(REACH)**4+8/(12*float(REACH)**2)
        np.testing.assert_allclose(m[:, 4], expected, atol=2e-16, rtol=0)

    def test_quadratic_exact_identity_and_all_phase_knots(self):
        row, = [r for r in catalogue(F(0))[1] if (r['endpoint'], r['mode']) == (1, 2)]
        self.assertEqual([F(int(v), row['denominator']) for v in row['numerators'].split()],
                         [F(-2, 75)]*35)
        for x in np.linspace(0., 1., 43):
            t = F(x)
            # Use exact complements at the original binary64 abscissas.
            value = sum(F(int(v), row['denominator'])*comb(34, i)*t**i*(1-t)**(34-i)
                        for i, v in enumerate(row['numerators'].split()))
            self.assertEqual(value, F(-2, 75))
        report = control.quadratic_roundoff()
        self.assertLess(report['remaining'], 3e-17)
        self.assertEqual([r['count'] for r in report['knots']], [8192, 16384, 32768])
        self.assertLess(max(r['maximum'] for r in report['knots']), 3e-17)

    def test_jump_uses_point_sixth_mode(self):
        curve = TrigRim(np.zeros(2), 1, np.ones(32))
        # A single mode makes both jump costs sensitive to a full-square default.
        modes = np.zeros((2, 5, 2), dtype=complex)
        modes[1, 4, 0] = 1.
        spec = Spectrum(np.zeros(2), modes, 1, 1, 0.)
        row, records = point.charges(curve, spec)
        self.assertEqual(records[-1]['mode'], 6)
        self.assertAlmostEqual(row['jump'], 1792/625, places=13)
        self.assertNotAlmostEqual(row['jump'], mode_data(7, F(1))['jump'][1, 6])
        self.assertGreaterEqual(F(row['contact']), F(row['speed'])*row['contacts']*F(row['jump']))
        self.assertGreaterEqual(F(row['seam']), F(row['jump'])*F(row['length'])/(4*PHASES))
        self.assertLess(point.interpolation_cost(row, 0.), row['total'])
        self.assertEqual(point.interpolation_cost(row, 1-.5/PHASES), row['total'])

    def test_harmonic_constants(self):
        row = np.array([1., 2.+3.j, 0., 4.j])
        for got, expected in zip(point.harmonic_bounds(row), (19, 34, 82), strict=True):
            self.assertGreaterEqual(got, expected)
            self.assertLessEqual(got, nextafter(expected, inf))

    def test_constant_field_has_only_spatial_charge(self):
        curve = TrigRim(np.zeros(2), 1, np.ones(32))
        patch = SquareSource(np.zeros(2), np.zeros((2, 8, 8)), 1e-13)
        exp = moments(patch, curve, 1024)
        bounds = point.moment_bounds(patch, curve, exp)
        self.assertEqual(bounds['constant'], 0.)
        self.assertEqual(bounds['mixed_poly'], 0.)
        self.assertEqual(bounds['mixed'], nextafter(bounds['spatial'], inf))
        self.assertGreaterEqual(F(bounds['spatial']),
                                F(bounds['length'])*(1+F(17, 12)**2)*F(patch.remainder))

    def test_nonpoint_case_rejected(self):
        from physics_first.ring_mean_direct import Reading
        self.assertEqual(H, .5)
        with self.assertRaisesRegex(ValueError, 'nonpoint reading'):
            # Supply only the geometry needed before the wrong-width check.
            class Outline:
                curves = {('peak', 'fine'): TrigRim(np.zeros(2), 1, np.ones(32))}
            direct.measure(Outline(), None, [Reading('bad', 1., (0, 0))], {}, {})
