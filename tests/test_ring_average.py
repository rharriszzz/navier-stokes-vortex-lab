"""Checks for square averages using exact moments and independent integral identities."""
import math
import unittest

import numpy as np
from numpy.polynomial import chebyshev as cheb

from physics_first.ring_average import (HALF, WINDOWS, SquareSource, area, averaging_matrix,
                                         interior_field, leading, line, square_rule)
from physics_first.ring_average_check import manufactured
from physics_first.ring_grid import TrigRim
from physics_first.ring_mixed import WIDTH, Patch


def moment(x, n, width):
    return sum(math.comb(n, k)*x**(n-k)*(width/2)**k/(k+1) for k in range(0, n+1, 2))


class SquareMethods(unittest.TestCase):
    def test_polynomial_average(self):
        center = np.array([1.3, -3.4])
        xz = np.array([[.1, -.15], [-.9, .15], [.02, .71], [.42, .7], [.45, .23]])
        for n in (8, 9, 16, 32):
            for width in WINDOWS:
                change = averaging_matrix(n, width)
                other = averaging_matrix(n, width, True)
                self.assertLess(abs(other-change).max(), 2e-13)
                x = xz[:, 0]
                coefficients = cheb.poly2cheb([0.]*(n-1)+[1.])
                result = cheb.chebval(x, change @ coefficients)
                exact = moment(x*WIDTH/HALF, n-1, width/HALF)
                np.testing.assert_allclose(result, exact, rtol=0., atol=1e-13)
        def field(p, width=0.):
            x, z = ((p-center)/HALF).T
            return np.column_stack((moment(x, 6, width/HALF)*moment(z, 7, width/HALF),
                                    moment(z, 4, width/HALF)*moment(x, 3, width/HALF)))
        source = SquareSource.sample(center, 8, field)
        points = center+xz*WIDTH
        for width in WINDOWS:
            exact = field(points, width)
            for result in (square_rule(points, width, 4, field),
                           source.average(width).evaluate(points),
                           source.average(width, True).evaluate(points)):
                np.testing.assert_allclose(result, exact, rtol=0., atol=1e-13)

    def test_second_order_and_remainder(self):
        center = np.zeros(2)
        source = SquareSource.sample(center, 8, lambda x: x**4)
        xz = np.array([[1.4, -.8], [0., 0.], [.1, 1.2]])
        base = source.average(0.)
        for w in WINDOWS:
            q = leading(base, w).evaluate(xz)
            np.testing.assert_allclose(q, w**2*xz**2/2, rtol=0., atol=1e-13)
            higher = source.average(w).evaluate(xz)-base.evaluate(xz)-q
            np.testing.assert_allclose(higher, w**4/80, rtol=0., atol=1e-13)

    def test_affine_invariance_and_area(self):
        rows = manufactured()
        self.assertEqual(len(rows), 8)
        for r in rows:
            self.assertLess(r['velocity'], 1e-9)
            self.assertLess(r['discrepancy'], 1e-8)
        center = np.array([1.1, -.3])
        a = np.array([[2., -3.], [.5, 1.]])
        raw = SquareSource.sample(center, 10, lambda p: p @ a.T+[27., -12.])
        for s in (1, -1):
            t = np.arange(64)*math.tau/64
            # With amplitude 1/5, r-r" touches zero and the strict gate must reject.
            with self.assertRaisesRegex(ValueError, 'convexity'):
                TrigRim(center+[.1, .2], s, 1+.2*np.cos(2*t))
            amplitude = .15
            radius = 1+amplitude*np.cos(2*t)
            curve = TrigRim(center+[.1, .2], s, radius)
            exact = math.pi*(1+amplitude**2/2)*np.array([3., -3.5*s])
            for width in WINDOWS:
                field = raw.average(width)
                values = line(curve, field, 1024)
                np.testing.assert_allclose([values['net'], values['circulation']], exact, rtol=0., atol=1e-11)
                np.testing.assert_allclose(area(curve, field, 1024), exact, rtol=0., atol=1e-11)

    def test_coverage_and_bandwidth(self):
        center = np.zeros(2)
        curve = TrigRim(center, 1, np.ones(128))
        patch = Patch.sample(center, 32, lambda x: x)
        for method in (line, area):
            with self.assertRaisesRegex(ValueError, 'bandwidth'):
                method(curve, patch, 4095)
        for width in (-.001, .501):
            with self.assertRaisesRegex(ValueError, 'coverage'):
                averaging_matrix(32, width)
        with self.assertRaisesRegex(ValueError, 'normal'):
            interior_field(patch, 0)
