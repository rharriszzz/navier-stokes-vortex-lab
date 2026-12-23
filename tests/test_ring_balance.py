"""Independent sign, unit, geometry and time-integration tests for R341."""
import unittest

import numpy as np

from physics_first.axis_ring import CORE, GAMMA, NU, RADIUS
from physics_first.ring_balance import (
    Patch, boundary, check_components, derivative_weights, heat, integral_budget, interior,
    slope_budget, weights,
)


class RingBalance(unittest.TestCase):
    def test_affine_strain_and_drift(self):
        r = np.linspace(.009, .021, 49)
        z = np.linspace(-.006, .008, 57)
        x, y = np.meshgrid(r, z, indexing='ij')
        w = GAMMA/(np.pi*CORE**2)*np.exp(-((x-RADIUS)**2+y*y)/CORE**2)
        # u_r = b r, u_z = -2 b z. Meridional divergence = -b.
        # Only testing area flux here. This strain alone has no vorticity.
        for b in (-2., 0., 2.):
            frame = (b*x, .18-2*b*y, w, np.full_like(x, b), np.zeros_like(x))
            p = Patch.sampled(r, z, frame, (RADIUS, 0.))
            level = p.section.solve(.5)['level_s']
            disk = interior(p.section, level, p.stretch, p.viscous)
            rim = boundary(p.section, level, p.velocity)
            self.assertAlmostEqual(disk['area_mm2'], 4*np.pi*np.log(2), places=5)
            for rate in (disk['flow'], rim['rim_flow']):
                self.assertAlmostEqual(rate, -b*disk['area_mm2'], places=9)
            self.assertLess(abs(rim['drift']), 1e-8)
            # The extra contribution is +ν∫1/r² dA in a circular section.
            radius2 = disk['area_mm2']*1e-6/np.pi
            expected = NU*1e6*2*np.pi*(RADIUS/np.sqrt(RADIUS**2-radius2)-1)
            self.assertAlmostEqual(rim['cylindrical'], expected, places=7)
            with self.assertRaisesRegex(ValueError, 'saved area'):
                p.reconstruct(.5, level, 9.)
            with self.assertRaisesRegex(ValueError, 'saved flux'):
                p.reconstruct(.25, level, disk['area_mm2'])

    def test_vector_laplacian(self):
        # Five point Laplacian of the local scalar, plus cylindrical terms.
        x, y = np.array([.013, .015, .016]), np.array([.001, -.00025, .0015])
        h = 1e-7
        value, tendency = heat(x, y, CORE**2)
        a, b, c, d = [heat(x+dr, y+dz, CORE**2)[0]
                      for dr, dz in [(h, 0), (-h, 0), (0, h), (0, -h)]]
        lap = (a+b+c+d-4*value)/h**2 + (a-b)/(2*h*x) - value/x**2
        np.testing.assert_allclose(tendency, NU*lap, atol=1e-4, rtol=0)

    def test_independent_terms_cannot_cancel(self):
        for key in ('flow', 'viscous'):
            rim = dict(rim_flow=1., rim_viscous=1., drift=0.)
            rim['rim_'+key] += .02
            with self.assertRaisesRegex(ValueError, key):
                check_components(dict(flow=1., viscous=1.), rim)
        with self.assertRaisesRegex(ValueError, 'translation'):
            check_components({}, dict(drift=1e-8))

    def test_time_integral(self):
        for n in range(41):
            for stride in (1, 2):
                w = weights(n, stride)
                self.assertTrue((w >= 0).all())
                self.assertAlmostEqual(w.sum(), n)
                t = np.arange(n+1)/40
                self.assertAlmostEqual(w @ t/40, (n/40)**2/2)
                if n >= 2*stride and n % stride == 0:
                    self.assertAlmostEqual(w @ t**3/40, (n/40)**4/4)
        budget = integral_budget(np.array([0., 1., 4.]), np.array([1., 2., 3.]), .5)
        self.assertAlmostEqual(budget['area'], 4/3)
        self.assertAlmostEqual(budget['measurement'], 2)
        self.assertAlmostEqual(budget['interval'], 2/3)  # one panel of width 1
        self.assertAlmostEqual(budget['trapezoid'], 1/6)  # two panels of width 0.5

    def test_differencing_and_envelope(self):
        x = np.arange(41)/40
        for j in range(41):
            for stride in (1, 2):
                w = derivative_weights(len(x), j, stride=stride)
                self.assertAlmostEqual(40*(w @ x**4), 4*x[j]**3)
            budget = slope_budget(7-2*x, np.ones(41)*.01, j, .025, .001)
            self.assertAlmostEqual(budget['slope'], -2.)
            self.assertAlmostEqual(budget['scale'], .002)
            self.assertAlmostEqual(budget['order']+budget['interval'], 0.)
            self.assertGreaterEqual(budget['measurement'], .59)
