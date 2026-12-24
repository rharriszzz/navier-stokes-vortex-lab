"""Independent polynomial, jump, translated-patch and signed decomposition checks."""
import math
import unittest
from fractions import Fraction as F
from itertools import product

import numpy as np

from physics_first.ring_average import HALF, SquareSource
from physics_first.ring_grid import TAU, TrigRim
from physics_first.ring_mean_bound import densities, enclosure, expand, translate
from physics_first.ring_mean_bound_check import manufactured, quartic
from physics_first.ring_mean_modes import (CELL, DEGREE, LOCAL, REACH, catalogue, gauss_modes,
                                            mode_data, mode_values, powers)
from physics_first.ring_mixed import H, rim_data
from physics_first.ring_reconstruct import reconstruction


def exact_point(t, k):
    expected = -F((1, 0, -1, 0)[k % 4])
    for j in (-1, 0, 1, 2):
        weight = math.prod((t-a)/(j-a) for a in (-1, 0, 1, 2) if a != j)
        x = (j-t)/REACH
        p, q = F(1), x
        for _ in range(k):
            p, q = q, 2*x*q-p
        expected += weight*p
    return expected


class MeanBoundMethods(unittest.TestCase):
    def test_exact_limits(self):
        terms = powers()
        for k, row in enumerate(terms):
            for p in row:
                self.assertEqual(p[0], sum(p))
            for t in (F(0), F(3, 11), F(1, 2), F(1)):
                self.assertEqual(sum(x*t**i for i, x in enumerate(row[0])), exact_point(t, k))
            if k < 4:
                self.assertTrue(all(p == [0] for p in row))
        for x, rho in product(np.linspace(0., 1., 17), (0., .13, .61, 1.)):
            actual = mode_values(np.array([x]), rho)[0, 4]
            self.assertAlmostEqual(actual, 8*quartic(x, rho)/float(REACH)**4, places=14)

    def test_uniform_mode_hulls(self):
        table, _, net = catalogue()
        self.assertEqual(net.shape, (32, DEGREE+1, CELL+1))
        bounds = mode_data()
        for k, r in enumerate(table):
            self.assertGreaterEqual(r['radius'], 0.)
            if k % 2:
                self.assertEqual(r['jump'], 0.)
                self.assertEqual(r['center'], 0.)
        t = np.linspace(0., 1., 201)
        for rho in np.linspace(0., 1., 11):
            direct = gauss_modes(t, rho)
            values = mode_values(t, rho)
            np.testing.assert_allclose(direct, values, atol=1e-13, rtol=0.)
            self.assertTrue(np.all(abs(values-bounds['center']) <= bounds['radius']+1e-13))
            self.assertTrue(np.all(abs(np.diff(values, axis=0)*200) <= bounds['slope']+1e-11))
            self.assertTrue(np.all(abs(np.diff(values, n=2, axis=0)*40000)
                                   <= bounds['curvature']+1e-8))

    def test_transform(self):
        shift = np.linspace(-1.96, 1.96, 19)
        p = np.linspace(-1., 1., 39)
        v = np.polynomial.chebyshev.chebvander(p, 31)
        ref = np.polynomial.chebyshev.chebvander((shift[:, None]+LOCAL*p)/HALF, 31)
        for other in (False, True):
            actual = v @ translate(shift, 32, other)
            np.testing.assert_allclose(actual, ref, atol=3e-13, rtol=0.)

    def test_signed_pointwise_split(self):
        center = np.array([.43, -.22])
        def field(xz):
            x, z = ((xz-center)/HALF).T
            return np.column_stack(((x+z)**7-2*x**4*z**5, (x*z)**6-.3*x**5))
        source = SquareSource.sample(center, 12, field)
        phase = (.073, .891)
        rho = .63
        t = TAU*(np.arange(150)+.27)/150
        curve = TrigRim(center, -1, np.full(32, 1.2))
        xz, n = rim_data(curve, t)
        grid = reconstruction(rho).sample(center, 1.3, (H, *phase), source.average(rho*H).evaluate)
        expected = np.sum((grid.independent(xz)-field(xz))*n, axis=1)
        for other in (False, True):
            parts = densities(source, curve, t, phase, rho, other)
            np.testing.assert_allclose(parts.sum(axis=1), expected, atol=2e-13, rtol=0.)
        with self.assertRaisesRegex(ValueError, 'bandwidth'):
            expand(source, curve, 512)
        result = expand(source, curve, 1024, keep=True)
        self.assertEqual(result.series[0].shape, (1024, 8))
        self.assertLess(enclosure(source, curve, result)['mixed'],
                        enclosure(source, curve, result)['zero'])

    def test_polynomial_integrals(self):
        values = manufactured()
        self.assertEqual(len(values['disk']), 6)
        for r in values['disk']:
            self.assertLess(abs(r['mixed']), r['limit'])
            self.assertLess(r['discrepancy'], 1e-9)
