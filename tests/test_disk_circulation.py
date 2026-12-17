"""Independent Cartesian identities and archived smooth vortex checks for R297."""
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from physics_first.disk_circulation import (Edges, curl, divergence, forces, gradient,
                                            kinetic, rotational, stress, transverse)


EVIDENCE = Path(__file__).resolve().parents[1]/'docs/physics-first/r297'


class CartesianTest(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(310)
        self.e = self.random_velocity()
        self.h = .13

    def random_velocity(self):
        return Edges(self.rng.normal(size=(10, 12)), self.rng.normal(size=(9, 13)))

    def test_pressure_integrals_and_adjoint_including_outer_edges(self):
        p = self.rng.normal(size=(10, 13))
        e, h = self.e, self.h
        g = gradient(p, h)
        perimeter = g.x[:-1]+g.y[:, 1:]-g.x[1:]-g.y[:, :-1]
        np.testing.assert_allclose(h*perimeter, 0., atol=2e-15)
        np.testing.assert_allclose(h*curl(g, h), 0., atol=2e-14)
        self.assertAlmostEqual(e.dot(g)*h, -np.sum(p*divergence(e, h))*h, places=13)
        self.assertAlmostEqual(kinetic(e).sum(), .5*e.dot(e), places=13)

    def test_skew_and_local_curl_budget(self):
        e, v, h = self.e, self.random_velocity(), self.h
        q = self.rng.normal(size=(9, 12))
        a = rotational(e, q)
        self.assertAlmostEqual(v.dot(a), -e.dot(rotational(v, q)), places=13)
        self.assertAlmostEqual(e.dot(a), 0., places=13)
        # Compare against the centered divergence of two cell fluxes.
        fx, fy = q*(e.x[1:]+e.x[:-1])/2, q*(e.y[:, 1:]+e.y[:, :-1])/2
        d = (fx[1:-1, 2:]-fx[1:-1, :-2]+fy[2:, 1:-1]-fy[:-2, 1:-1])/(2*h)
        np.testing.assert_allclose(curl(a, h)[1:-1, 1:-1], -d, atol=1e-14, rtol=0.)

    def test_affine_advection_and_transverse_interpolation(self):
        h = self.h
        y, x = np.indices((10, 13))*h
        # Include shear, rotation, expansion and an offset.
        def velocity(x, y):
            return 2*x-3*y+.7, 4*x+5*y-.3
        u, v = velocity(x[:, :-1]+h/2, y[:, :-1])
        w, z = velocity(x[:-1], y[:-1]+h/2)
        e = Edges(u, z)
        other = transverse(e)
        np.testing.assert_allclose(other.x[1:-1], v[1:-1], atol=5e-15)
        np.testing.assert_allclose(other.y[:, 1:-1], w[:, 1:-1], atol=5e-15)
        _, adv, visc = forces(e, x*0, h, .1)
        interior = np.s_[1:-1, 1:-1]
        np.testing.assert_allclose(adv.x[interior], (-2*u+3*v)[interior], atol=2e-13, rtol=0.)
        np.testing.assert_allclose(adv.y[interior], (-4*w-5*z)[interior], atol=2e-13, rtol=0.)
        for a in visc:
            np.testing.assert_allclose(a[interior], 0., atol=1e-13)

    def test_viscous_laplacian_and_power(self):
        e, h, nu = self.e, self.h, .07
        visc = stress(e, h, nu)
        d = divergence(e, h)
        target = -nu*(4/3*np.sum(d*d)+np.sum(curl(e, h)**2))
        np.testing.assert_allclose(visc.dot(e), target, rtol=1e-15)
        for a, u, gd in zip(visc, e, gradient(d, h)):
            lap = (np.diff(u, n=2, axis=0)[:, 1:-1]+np.diff(u, n=2, axis=1)[1:-1])/h**2
            np.testing.assert_allclose(a[1:-1, 1:-1], nu*(lap+gd[1:-1, 1:-1]/3),
                                       rtol=0., atol=3.e-14)

    @unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                         'driver uses the water environment')
    def test_stop_before_smooth_on_control_failure(self):
        from physics_first import disk_circulation_check as driver
        with TemporaryDirectory() as d, patch('sys.argv', ['check', d]), patch('builtins.print'), \
                patch.object(driver, 'prerequisites', return_value={'gates': {'work': False}}), \
                patch.object(driver, 'smooth') as run, self.assertRaises(SystemExit) as status:
            driver.main()
        self.assertEqual(status.exception.code, 1)
        run.assert_not_called()


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        self.report = json.loads((EVIDENCE/'controls.json').read_text())
        self.flow = self.report['smooth']

    def test_masks_and_radial_reduction(self):
        self.assertTrue(self.report['controls_passed'])
        self.assertTrue(all(self.report['gates'].values()))
        self.assertEqual(self.report['core_cells'], 28968)
        self.assertLess(max(self.report['loop_max'].values()), 1e-14)
        self.assertLess(max(self.report['relative_work_defects'].values()), 1e-13)
        self.assertLess(max(self.report['rigid_max_component_m_s2'].values()), 1.e-10)
        with np.load(EVIDENCE/'core.npz') as f, np.load(EVIDENCE.parent/'r296/core.npz') as old:
            for key in ('cell_id', 'center_m', 'cell_reference_s'):
                np.testing.assert_array_equal(f[key], old[key])
            np.testing.assert_allclose(f['circulation_m2_s'], old['circulation_m2_s'], rtol=1e-12)
            xy, axis = f['xy_m'], f['edge_axis']
            self.assertEqual(len(xy), 57896)
            self.assertEqual(set(map(tuple, xy)), set(map(tuple, old['xy_m'][~old['spoke']])))
            # In half-spacing units only the coordinate along the edge is odd.
            coords = np.rint(xy*2/self.report['spacing_m']).astype(int)
            np.testing.assert_array_equal(coords % 2, np.eye(2)[axis])
            for name in ('inviscid', 'total'):
                a = f[name+'_radial_m_s2']
                rms = np.linalg.norm(a)/np.sqrt(len(xy))
                self.assertAlmostEqual(self.flow['radial'][name]['radial_rms_m_s2'], rms)
                self.assertLess(rms, .001)
                self.assertGreater(np.max(abs(a)), .001)

    def test_signed_terms_and_corrected_cells(self):
        with np.load(EVIDENCE/'core.npz') as f, np.load(EVIDENCE.parent/'r296/core.npz') as old:
            p, adv, s, now = (f['rate_'+key] for key in ('pressure', 'advection', 'stress', 'total'))
            ref = f['cell_reference_s']
            self.assertEqual(len(ref), 3560)
            np.testing.assert_allclose(now, p+adv+s, atol=2e-13, rtol=0.)
            np.testing.assert_allclose(adv, f['rate_kinetic']+f['rate_rotation'], atol=2e-13, rtol=0.)
            self.assertLess(max(abs(p).max(), abs(f['rate_kinetic']).max()), 5e-13)
            self.assertLess(abs(s-ref).max(), .000035)
            self.assertTrue(np.all(s*ref > 0))
            before = old['sampled_rate_total']*ref < 0
            wrong = now*ref < 0
            self.assertEqual((before & ~wrong).sum(), 344)
            self.assertFalse((wrong & ~before).any())
            self.assertEqual((wrong & (now > 0)).sum(), 176)
            self.assertEqual((wrong & (now < 0)).sum(), 300)
            self.assertEqual((abs(now-ref) > .02).sum(), 24)
            self.assertAlmostEqual(self.flow['current']['max_error_s'], abs(now-ref).max())
            self.assertAlmostEqual(now[f['cell_id'] == 27695].item(), -.00193302025)

    def test_independent_leading_term_and_sign_map(self):
        from physics_first.water_scales import scales
        profile = scales(.01, .1)
        a2 = profile.gaussian_width_m**2
        F = profile.circulation_m2_s/(2*np.pi*a2)
        with np.load(EVIDENCE/'core.npz') as f:
            x, y = f['center_m'].T
            z = (x*x+y*y)/a2
            # Use the Taylor series of (1 - exp(-z))/z and differentiate
            # with respect to r², independent of the quadrature implementation.
            coeff = [1.]
            for k in range(1, 26):
                coeff.append(-coeff[-1]/(k+1))
            series = np.polynomial.Polynomial(coeff)
            v, v1, v2, v3 = (F*series.deriv(n)(z)/a2**n for n in range(4))
            g = 2*F*np.exp(-z)
            third = g*(v3-3*v2/a2+3*v1/a2**2-v/a2**3)
            h = self.report['spacing_m']
            rate = h*h*x*y*(x*x-y*y)*(4/3*v*v3-g*(v3-v2/a2)+4/3*third)/g
            np.testing.assert_allclose(rate, f['leading_advection_s'], rtol=0., atol=1e-15)
            self.assertLess(abs(rate-f['rate_advection']).max(), 4e-5)
            np.testing.assert_array_equal(np.sign(rate+f['cell_reference_s']), np.sign(f['rate_total']))


if __name__ == '__main__':
    unittest.main()
