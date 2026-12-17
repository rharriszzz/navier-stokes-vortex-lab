"""Independent matrix and physical checks for the R298 static experiment."""
import importlib.util
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import disk_kinetic as pair
from physics_first.disk_circulation import Edges


def flatten(e):
    return np.concatenate([v.ravel() for v in e])


class MatrixTest(unittest.TestCase):
    def setUp(self):
        # Explicit incidence matrices, with x edges first and y edges second.
        m, n = self.shape = (7, 8)
        self.h = .13
        size = m*n
        self.rng = np.random.default_rng(2981)
        self.e = Edges(*(self.rng.normal(size=self.shape) for _ in range(2)))
        self.u = flatten(self.e)
        self.G = np.zeros((2*size, size))
        self.C = np.zeros((size, 2*size))
        self.A = np.zeros((2*size, 2*size))
        self.T = np.zeros_like(self.A)
        for j, i in np.ndindex(self.shape):
            k = n*j+i
            right, up = n*j+(i+1)%n, n*((j+1)%m)+i
            left, down = n*j+(i-1)%n, n*((j-1)%m)+i
            self.G[k, [k, right]] = [-1, 1]
            self.G[k+size, [k, up]] = [-1, 1]
            self.C[k, [k, right+size, up, k+size]] = [1, 1, -1, -1]
            self.A[k, [k, up]] = .5
            self.A[k+size, [k+size, right+size]] = .5
            self.T[k, [down, k, up]] = [1, -2, 1]
            self.T[k+size, [left+size, k+size, right+size]] = [1, -2, 1]
        self.L = self.C.T @ self.C
        self.I = np.eye(2*size)
        self.M = self.I + self.L/12 + self.L@self.L/18

    def test_mass_gradient_and_periodic_inverse(self):
        h, e, v = self.h, self.e, self.u
        p = self.rng.normal(size=self.shape)
        g = pair.gradient(p, h)
        np.testing.assert_allclose(flatten(g), (self.G @ p.ravel())/h, atol=1e-14)
        np.testing.assert_allclose(pair.divergence(e, h).ravel(), -self.G.T@v/h, atol=1e-14)
        np.testing.assert_allclose(pair.curl(e, h).ravel(), self.C@v/h, atol=1e-14)
        np.testing.assert_allclose(flatten(pair.mass(e)), self.M@v, atol=3e-15)
        self.assertGreater(np.linalg.eigvalsh(self.M).min(), 1-1e-14)
        np.testing.assert_allclose(self.M@self.G, self.G, atol=1e-15)
        np.testing.assert_allclose(flatten(pair.inverse_mass(g)), flatten(g), atol=1e-14)
        np.testing.assert_allclose(flatten(pair.inverse_mass(e)), np.linalg.solve(self.M, v),
                                   atol=2e-15, rtol=0.)

    def test_local_sharing_and_energy(self):
        m, n = self.shape
        u, v = self.e
        k = np.zeros(self.shape)
        le = (self.L@self.u).reshape(2, m, n)
        # Deposit cell amounts onto four corners and edge amounts onto two ends.
        for j, i in np.ndindex(self.shape):
            y, x = (j+1)%m, (i+1)%n
            du, dv = u[y, i]-u[j, i], v[j, x]-v[j, i]
            for row in (j, y):
                for col in (i, x):
                    k[row, col] += ((dv-du)**2 - du**2 - dv**2)/96
            for axis, (a, b, c, end) in enumerate([
                    (u[j-1, i], u[j, i], u[y, i], (j, x)),
                    (v[j, i-1], v[j, i], v[j, x], (y, i))]):
                w = (a*a + 106*b*b + c*c - 22*b*(a+c) + 8*a*c)/144
                w += (le[axis, j, i]**2 - (a-2*b+c)**2)/36
                k[j, i] += w/2
                k[end] += w/2
        result = pair.kinetic(self.e)
        np.testing.assert_allclose(result, k, rtol=0., atol=4e-15)
        self.assertAlmostEqual(result.sum(), .5*self.u@self.M@self.u, places=12)
        u = np.zeros(self.shape)
        u[0], u[2] = 1, -1
        self.assertAlmostEqual(pair.kinetic(Edges(u, u*0))[1, 0], -1/24)

    def test_filtered_rotation_full_force_and_power(self):
        e, v, h = self.e, self.u, self.h
        B = self.A @ (self.I-self.T/6)
        q = self.C @ (self.I-self.T/12) @ v/h
        U, V = np.split(B@v, 2)
        rot = B.T @ np.r_[q*V, -q*U]
        np.testing.assert_allclose(flatten(pair.rotational(e, h)), rot, atol=2e-14,
                                   rtol=8*np.finfo(float).eps)
        self.assertLess(abs(v@rot)/np.sum(abs(v*rot)), 1e-13)
        p = self.rng.normal(size=self.shape)
        b = (p + pair.kinetic(e)).ravel()
        load = pair.advection(e, h) + pair.gradient(-p, h)
        a = flatten(pair.inverse_mass(load))
        np.testing.assert_allclose(a, np.linalg.solve(self.M, rot-self.G@b/h),
                                   atol=6e-14, rtol=0.)
        self.assertAlmostEqual(h*h*v@self.M@a, -h*b@self.G.T@v, places=13)

    def test_unfiltered_stencil_matches_r297_on_same_periodic_data(self):
        from physics_first import disk_circulation as old
        u, v = self.e
        opened = Edges(np.pad(u, ((1, 2), (1, 1)), mode='wrap'),
                       np.pad(v, ((1, 1), (1, 2)), mode='wrap'))
        _, ref, _ = old.forces(opened, np.zeros((10, 11)), self.h, 0.)
        load = pair.rotational(self.e, self.h, filtered=False)
        load += pair.gradient(-pair.original_kinetic(self.e), self.h)
        np.testing.assert_allclose(load.x, ref.x[1:-2, 1:-1], atol=2e-14, rtol=0.)
        np.testing.assert_allclose(load.y, ref.y[1:-1, 1:-2], atol=2e-14, rtol=0.)


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'driver reuses the R297 water environment')
class ControlTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import disk_kinetic_check
        cls.driver = disk_kinetic_check

    def test_finite_inverse_including_outer_edges(self):
        cells = 5
        d = np.diff(np.eye(cells+1), axis=0)
        C = np.hstack((-np.kron(d, np.eye(cells)), np.kron(np.eye(cells), d)))
        L = C.T@C
        M = np.eye(L.shape[0]) + L/12 + L@L/18
        rng = np.random.default_rng(891)
        f = Edges(rng.normal(size=(6, 5)), rng.normal(size=(5, 6)))
        np.testing.assert_allclose(flatten(self.driver.open_solve(f)),
                                   np.linalg.solve(M, flatten(f)), rtol=0., atol=2e-15)

    def test_exact_controls_and_roundoff(self):
        r = self.driver.controls()
        self.assertTrue(all(r['gates'].values()))
        self.assertEqual(r['interior']['core_cells'], 28968)
        self.assertEqual(r['shear']['exact_vectors']['x']['rejected'], ['0', '-1/3'])
        self.assertEqual(r['shear']['exact_vectors']['y']['rejected'], ['-1/3', '0'])
        self.assertTrue(r['shear']['corrected_zero'])
        self.assertLess(max(r['work']['relative_defects'].values()), 1e-13)

    def test_means_against_direct_face_quadrature(self):
        n = 33
        y, x = np.indices((n, n))/n
        t, weights = np.polynomial.legendre.leggauss(12)
        u, v = self.driver.face_means(n, 3, 4)
        def speed(x, y):
            return np.sin(2*np.pi*(3*x + 4*y))
        u_ref = sum(-.8*w/2*speed(x+.5/n, y+s/(2*n)) for s, w in zip(t, weights))
        v_ref = sum(.6*w/2*speed(x+s/(2*n), y+.5/n) for s, w in zip(t, weights))
        np.testing.assert_allclose(u, u_ref, atol=1e-14, rtol=0.)
        np.testing.assert_allclose(v, v_ref, atol=1e-14, rtol=0.)
        self.assertLess(abs(pair.divergence(Edges(u, v), 1/n)).max(), 1e-12)

    def test_wave_energy_and_double_frequency_curl(self):
        for kx, ky in ((0, 5), (3, 4), (4, -3)):
            self.assertAlmostEqual(self.driver.reference_energy(kx, ky), .25, places=14)
            for n in (32, 64, 128):
                w = self.driver.wave(n, kx, ky, .25)
                x, y = np.pi*np.array([kx, ky])/n
                # Exact face-mean energy ratio. Divergence vanishes, so L is
                # scalar on this mode. Nonlinear curl is at twice the frequency.
                def multiplier(t):
                    lam = 4*(np.sin(t*x)**2 + np.sin(t*y)**2)
                    return 1+lam/12+lam**2/18
                ratio = (np.sin(x)**2+np.sin(y)**2)/(x*x+y*y)
                self.assertAlmostEqual(w['R297_energy_error'], ratio-1, places=14)
                for key in ('energy_error', 'mass_energy_error'):
                    self.assertAlmostEqual(w[key], ratio*multiplier(1)-1, places=14)
                curl_load = w['candidate_load']['curl_rms']
                curl_acc = w['candidate_acceleration']['curl_rms']
                self.assertAlmostEqual(curl_load, multiplier(2)*curl_acc, places=11)
                self.assertAlmostEqual(curl_load, w['rejected']['curl_rms'], places=11)
                if kx == 0:
                    self.assertLess(w['candidate_acceleration']['vector_rms'], 1e-13)
                    self.assertLess(w['local_min'], 0.)

    def test_leading_vector_predicts_oblique_error_without_fit(self):
        for kx, ky in [(3, 4), (-4, 3), (2, 2)]:
            coarse, fine = (self.driver.wave(n, kx, ky, .25) for n in (64, 128))
            self.assertLess(fine['residual_rms'], .05*fine['leading_rms'])
            self.assertGreater(coarse['residual_rms']/fine['residual_rms'], 14.)

    def test_stop_at_failed_prerequisite_and_invalid_control(self):
        with patch.object(self.driver, 'waves') as waves:
            with patch.object(self.driver, 'work', return_value={'relative_defects': {'rotation': 1.}}):
                report = self.driver.run()
                self.assertFalse(report['controls_passed'])
                self.assertNotIn('interior', report)
            with patch.object(self.driver, 'shear', return_value={'reference_ok': False}):
                with self.assertRaisesRegex(RuntimeError, 'Invalid shear control'):
                    self.driver.run()
            waves.assert_not_called()


if __name__ == '__main__':
    unittest.main()
