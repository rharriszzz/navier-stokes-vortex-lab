"""Direct checks independent of the summation order used in the derivative envelopes."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from types import SimpleNamespace
import unittest

import numpy as np

from physics_first import ring_slope_axes as axis, ring_true_width as true
from physics_first.ring_average import HALF, SquareSource
from physics_first.ring_grid import TAU, TrigRim
from physics_first.ring_mean_modes import basis
from physics_first.ring_mixed_check import cuts
from physics_first.ring_offsets import Spectrum
from physics_first.ring_phase import AxisCuts
from physics_first.ring_phase_chord import interpolate
from physics_first.ring_slope_control import PRECISION, cubic_identity, gauss, normal_moments
from physics_first.ring_slope_verify import PHASES, fixture, fixture_checks
from physics_first.ring_width_bound import moments


class ReferenceSlopeTests(unittest.TestCase):
    def test_reference_radii_and_mode_order(self):
        expected = true.catalogue()[2]
        for n in (10, 24, 32):
            actual = axis.constants(n)
            for name in actual:
                for b in (0, 1):
                    data = [r[name] for kind in ('value', 'rate') for r in expected
                            if r['endpoint'] == b and r['kind'] == kind and
                            r['true_index'] == 0 and 2 <= r['mode'] < n]
                    np.testing.assert_array_equal(actual[name][b], data)
        with self.assertRaisesRegex(ValueError, 'short'):
            axis.kernel(5)

    def test_shift_orientation_and_endpoint_orders(self):
        n = 10
        q = 64
        factors = np.zeros((2, 2*(n-2)))
        factors[:, [2, n-2+4]] = [[1., -.5], [.6, 1.2]]
        t = ((11-np.arange(q))/q) % 1.
        x, dx = true.direct(t, 0., n)-axis.reference(n)[:, :, None, :]
        cells = np.concatenate([x[..., 2:], dx[..., 2:]], axis=-1)
        data = Spectrum(np.array([11/q-2]), factors[..., None], 0, 0, 0.)
        actual = axis.response(data, angles=32, phases=q)
        expected = TAU*np.stack([cells[0] @ factors[0],
            (cells[0] @ factors[1]+cells[1] @ factors[0])/2, cells[1] @ factors[1]])
        np.testing.assert_allclose(actual, expected, atol=1e-13, rtol=0.)

    def test_non_circular_two_direction_terms_and_complete_derivative(self):
        center = np.array([.13, -.04])
        curve = TrigRim(center, -1, 1.1+.01*np.sin(3*np.arange(64)*TAU/64))
        source = SquareSource.sample(center, 12, lambda p: (p[:, ::-1]+.3)**3*p**7)
        signals = axis.spectra(source, curve)
        grids = [axis.response(v, 16384, 512) for v in signals]
        limits = [axis.charges(curve, v, 16384, 512) for v in signals]
        data = axis.remainder(moments(source, curve, 2048))
        points = {phase: cuts(curve, phase, AxisCuts()) for phase in PHASES}
        zero, integrations = fixture_checks(source, curve, data, points)
        self.assertEqual(len(integrations), 36)
        for phase, arcs in points.items():
            direct = axis.split(source, curve, arcs, phase)
            for d in (0, 1):
                sample = interpolate(grids[d], phase[d])
                for q in range(3):
                    self.assertLess(abs(sample[q]-direct[d, q]), limits[d][q]['total'])
            # The strict λ=0 test uses the same radius about the area integral.
            # Compare actual full − x − z to it at high precision. Also test both
            # binary64 implementations without subtracting order-one integrals.
            with localcontext() as ctx:
                ctx.prec = PRECISION
                group = [r for r in zero if (r['phase_x'], r['phase_z']) == phase]
                self.assertEqual([r['index'] for r in group], [0, 1, 2])
                for q, r in enumerate(group):
                    radius = D(float(data['radius'][q, 0]))
                    value = r['full']-r['x']-r['z']
                    self.assertLess(abs(value-r['center'])+r['allowance'], radius)
                    self.assertLess(abs(r['mixed'])+r['allowance'], radius)
            for lam in (.43, 1.):
                full = true.split(source, curve, arcs, phase, lam, independent=True)[1]
                residual = full-direct.sum(axis=0)
                lo, hi = [data[k] @ basis(lam, true.RATE) for k in ('lower', 'upper')]
                self.assertTrue(np.all((lo < residual) & (residual < hi)))

    def test_nonzero_interaction_including_point_width(self):
        source, curve = fixture(power=4)
        data = axis.remainder(moments(source, curve, 2048))
        for phase in PHASES:
            arcs = cuts(curve, phase, AxisCuts())
            direct = axis.split(source, curve, arcs, phase)
            for lam in (0., .43, 1.):
                full = true.split(source, curve, arcs, phase, lam, independent=True)[1]
                residual = full-direct.sum(axis=0)
                lo, hi = [data[k] @ basis(lam, true.RATE) for k in ('lower', 'upper')]
                self.assertTrue(np.all((lo < residual) & (residual < hi)))
                if not lam:
                    self.assertTrue(np.all(abs(residual-data['center'][:, 0]) > 1e-10))

    def test_area_moments_and_orientation(self):
        # r = 1 + sin(theta)/4. The area is 33π/32. Its z moment changes sign.
        for sign in (-1, 1):
            rim = SimpleNamespace(sign=sign, c=np.array([1., -.25j]))
            x, z = normal_moments(rim, 4)
            self.assertEqual(x[0, 0], z[0, 0])
            self.assertEqual(x[0, 0], 0)
            self.assertEqual(x[1, 0], F(33, 32)/F(HALF))
            self.assertEqual(z[0, 1], x[1, 0])
            self.assertEqual(x[2, 0], 0)
            self.assertEqual(z[0, 2], -sign*F(65, 128)/F(HALF)**2)
            self.assertEqual(x[1, 1]*2, z[0, 2])

    def test_cubic_invariance_and_independent_quadrature(self):
        cubic_identity()
        with localcontext() as ctx:
            ctx.prec = PRECISION
            for n in (16, 24):
                rule = tuple(gauss(n))
                for k in range(2*n):
                    expected = D(0) if k % 2 else D(2)/(k+1)
                    self.assertLess(abs(sum(w*t**k for t, w in rule)-expected), D('1e-51'))
