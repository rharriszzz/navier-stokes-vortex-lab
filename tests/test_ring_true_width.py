"""Point and full means, differentiated controls and exact width restriction."""
from fractions import Fraction as F
import unittest

import numpy as np

from physics_first import ring_true_width as w
from physics_first.ring_assumed_width import exact_value
from physics_first.ring_grid import TAU
from physics_first.ring_mean_modes import basis
from physics_first.ring_true_width_check import assess, restricted
from physics_first.ring_width_bound import Moments


class TrueSquareTests(unittest.TestCase):
    def test_modes_on_both_edges_and_inside(self):
        t = np.linspace(0., 1., 37)
        for lam in (0., .00001, .314, .987, 1.):
            y, dy = w.evaluate(t, lam)
            alternate, other = w.direct(t, lam)
            np.testing.assert_allclose(y, alternate, atol=2e-14, rtol=0.)
            np.testing.assert_allclose(dy, other, atol=1e-11, rtol=0.)
            for b in (0, 1):
                np.testing.assert_allclose(y[b, :, 2], -1+(lam-b)*2/75, atol=2e-14, rtol=0.)
                np.testing.assert_allclose(dy[b, :, 2], 2/75, atol=2e-14, rtol=0.)
                np.testing.assert_array_equal(dy[b, :, [0, 1, 3, 5]], 0.)

    def test_control_symmetry_on_unequal_modes(self):
        # Check the symmetrized contractions against differentiating both axes directly.
        m = np.arange(16, dtype=float).reshape(4, 4)
        c = w.control_fields(Moments(m, abs(m), 0))
        for lam in [0., .37, 1.]:
            val, deriv = w.evaluate(np.array([.59]), lam, 4)
            weights = basis(lam, w.RATE)
            for mu in [0., .236, 1.]:
                v = np.array([1-mu, mu]) @ val[:, 0]
                d = np.array([1-mu, mu]) @ deriv[:, 0]
                exact = TAU*(d @ m @ v + v @ m @ d)
                test = basis(mu, 2) @ c['center'] @ weights
                self.assertAlmostEqual(exact, test, delta=3e-14)
                self.assertLess(c['radius'].max(), 1e-13)

    def test_product_on_shared_width(self):
        a = np.linspace(-1., 2., 16)**3
        b = np.cos(np.arange(17))
        coeff = np.einsum('qij,i,j->q', w.product_matrix()[0], a, b)
        for t in np.linspace(0, 1, 53):
            expected = (basis(t, 15) @ a)*(basis(t, 16) @ b)
            self.assertAlmostEqual(basis(t, 31) @ coeff, expected, delta=4e-15)

    def test_endpoint_restriction_and_strict_inequality(self):
        values = [F(-5, 3), F(2, 7), F(33, 5)]
        for t in (F(0), F(5, 11), F(1)):
            result = restricted(values, t)
            for u in [F(0), F(1, 5), F(1)]:
                self.assertEqual(exact_value(result, u), exact_value(values, t+(1-t)*u))
        row = dict(side='upper', control=0, test='minus', intercept=F(3, 4), slope=F(-1),
                   margin_low=F(4, 5), rate_low=F(-1))
        self.assertEqual(assess([row], F(1, 4))['decision'], 'inconclusive')
        self.assertEqual(assess([row], F(251, 1000))['decision'], 'sufficient')
        self.assertEqual(assess([row], F(249, 1000))['decision'], 'inconclusive')

    def test_inputs(self):
        for t, lam in [([-.1], .5), ([.2], -.01), ([1.1], 0.), ([.1], 1.2)]:
            with self.assertRaises(ValueError):
                w.evaluate(t, lam)
        with self.assertRaises(ValueError):
            w.powers(2)
