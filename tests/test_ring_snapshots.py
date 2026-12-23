import unittest

import numpy as np

from physics_first.ring_snapshots import GAMMA, SampledSection, spline


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.r = np.linspace(.009, .021, 49)
        self.z = np.linspace(-.006, .008, 57)
        self.center = np.array([.01495, .0002])
        a, b = .00185, .00215
        x, y = self.r[:, None]-self.center[0], self.z[None, :]-self.center[1]
        q = (x/a)**2+(y/b)**2
        self.area = np.pi*a*b
        self.w = GAMMA/self.area*np.exp(-q)
        speed = -GAMMA/(2*self.area)*np.expm1(-q)/q
        self.velocity = tuple(spline(self.r, self.z, v)
                              for v in (y*speed+.12, -x*speed-.03))

    def section(self, w):
        return SampledSection(self.r, self.z, w, self.center)

    def test_translated_ellipse(self):
        section = self.section(self.w)
        for f in (.25, .5, .75):
            row = section.solve(f)
            check = section.independent(row, self.velocity, f)
            exact = -self.area*np.log1p(-f)*1e6
            self.assertLess(abs(row['area_mm2']/exact-1), 1e-6)
            self.assertLess(abs(check['loop']/GAMMA-f), 1e-6)
            self.assertLess(abs(check['green_mm2']/exact-1), 1e-6)
            self.assertLess(abs(check['condition']-(1-f)), 1e-5)

    def test_bad_orientation(self):
        section = self.section(self.w)
        wrong = tuple(spline(self.r, self.z, -v(self.r, self.z)) for v in self.velocity)
        with self.assertRaisesRegex(ValueError, 'clockwise'):
            section.independent(section.solve(.5), wrong, .5)

    def test_rejects_second_peak(self):
        other = self.w.copy()
        other[37, 24] = .9*self.w.max()
        with self.assertRaisesRegex(ValueError, 'nonmonotone'):
            self.section(other)

    def test_rejects_boundary_contact(self):
        other = self.w.copy()
        other[0, 21] = .7*self.w.max()
        with self.assertRaisesRegex(ValueError, 'patch edge'):
            self.section(other)

    def test_refuses_extrapolation_and_missing_flux(self):
        with self.assertRaisesRegex(ValueError, 'extrapolate'):
            SampledSection(self.r[8:], self.z, self.w[8:], self.center)
        with self.assertRaisesRegex(ValueError, 'unbracketed'):
            self.section(self.w).solve(.99)

    def test_strict_quarter_signal(self):
        from physics_first.ring_snapshots_check import passed
        self.assertTrue(passed(-.316, .07899))
        for change, error in [(0., 0.), (.114, .0285), (1., np.nan), (1., -.1)]:
            self.assertFalse(passed(change, error))

    def test_radial_polynomial_uses_both_coordinates(self):
        from physics_first.ring_snapshots import bernstein_cells, radial_term
        from scipy.special import comb
        r, z = self.r[::4], self.z[::4]
        f = spline(r, z, self.w[::4, ::4])
        x, y, coeff = bernstein_cells(f)
        p = radial_term(coeff, x, self.center[0])
        p += radial_term(coeff.transpose(1, 0, 3, 2), y, self.center[1]).transpose(1, 0, 3, 2)

        def basis(t):
            i = np.arange(6)
            return comb(5, i)*t**i*(1-t)**(5-i)

        a, b = .312, .830
        rx, zy = x[:-1]+a*np.diff(x), y[:-1]+b*np.diff(y)
        exact = ((rx[:, None]-self.center[0])*f(rx, zy, dx=1) +
                 (zy[None, :]-self.center[1])*f(rx, zy, dy=1))
        np.testing.assert_allclose(basis(a) @ p @ basis(b), exact, atol=1e-8, rtol=0)
