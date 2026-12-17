"""Independent checks for the R296 constrained disk operator."""
import importlib.util
import json
from pathlib import Path
import unittest

import numpy as np

EVIDENCE = Path(__file__).resolve().parents[1]/'docs/physics-first/r296'


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'disk operators require CoolProp and SciPy')
class SpokeTest(unittest.TestCase):
    def setUp(self):
        from physics_first.disk_spokes import Spokes
        from physics_first.disk_staggered import Grid
        from physics_first.rotating_disk import mesh
        self.rng = np.random.default_rng(296)
        self.g = Grid(*mesh(1, True))
        self.c = Spokes(self.g, self.rng.uniform(1., 2., len(self.g.W)))

    def test_reconstruction_and_diagonal_mismatch(self):
        g, c = self.g, self.c
        quad = g.xy[g.quads]
        edges = (quad+np.roll(quad, -1, axis=1))/2
        spokes = (quad+quad.mean(axis=1, keepdims=True))/2
        np.testing.assert_allclose(g.mid[g.corner_spokes], spokes, atol=1e-16)
        np.testing.assert_array_equal(np.sort(g.corner_spokes.ravel()), np.flatnonzero(g.spoke))
        pos = c.T @ g.mid[c.edge]
        np.testing.assert_array_equal(pos[c.edge], g.mid[c.edge])
        avg = (edges+np.roll(edges, 1, axis=1))/2
        np.testing.assert_allclose(pos[g.corner_spokes], avg, atol=1e-16)
        expected = (np.roll(quad, 1, axis=1)+np.roll(quad, -1, axis=1)
                    -quad-np.roll(quad, 2, axis=1))/8
        np.testing.assert_allclose(avg-spokes, expected, atol=3e-17)
        self.assertGreater(abs(expected).max(), 1e-5)

    def test_mass_and_virtual_work(self):
        g, c = self.g, self.c
        trial = self.rng.normal(size=(c.free.sum(), 2))
        v = c.F @ trial
        energy2 = (g.W*c.rho) @ np.sum(v*v, axis=1)
        self.assertAlmostEqual(energy2, np.sum(trial*(c.mass @ trial)), places=14)
        force = self.rng.normal(size=g.mid.shape)
        fit = c.fit(force/c.rho[:, None])
        np.testing.assert_array_equal(fit[g.boundary], 0.)
        defect = (g.W[:, None]*v*(force-c.rho[:, None]*fit)).sum()
        self.assertLess(abs(defect), 2e-16)
        root = np.sqrt(g.W*c.rho)[:, None]
        dense = np.linalg.lstsq(root*c.F.toarray(), root*force/c.rho[:, None], rcond=None)[0]
        np.testing.assert_allclose(fit, c.F@dense, atol=3e-14, rtol=0.)

    def test_projection_against_dense_kernel(self):
        from scipy.linalg import block_diag, null_space
        g, c = self.g, self.c
        v = self.rng.normal(size=(len(c.edge), 2))
        v[~c.free] = 0.
        projected = c.project(v)
        np.testing.assert_array_equal(projected[~c.free], 0.)
        np.testing.assert_allclose(g.div(c.rho[:, None]*(c.T@projected)), 0., atol=1e-8)
        # Direct least squares over the complete divergence-free subspace,
        # including the row omitted for the gauge in the iterative solve.
        F = c.F.toarray()
        kernel = null_space(np.hstack([b.T @ (c.rho[:, None]*F) for b in g.B]))
        A = np.sqrt(c.rho*g.W)[:, None]*F
        K = block_diag(A, A)
        coeff = np.linalg.lstsq(K@kernel, K@v[c.free].T.ravel(), rcond=None)[0]
        np.testing.assert_allclose(projected[c.free].T.ravel(), kernel@coeff, atol=1e-10, rtol=0.)

    def test_wall_reaction_and_offset_moment(self):
        g, c = self.g, self.c
        result = c.wall_balance(self.rng.normal(size=(len(g.V), 3)))
        np.testing.assert_allclose(result['impulse_defect_N_m'], 0., atol=3e-15)
        self.assertGreater(abs(result['wall_torque_N']), 1e-5)
        self.assertGreater(abs(result['torque_defect_N']), 1e-9)
        self.assertAlmostEqual(result['torque_defect_N'], result['offset_moment_N'], places=15)

    def test_square_wave_and_uniform_rotation(self):
        from physics_first.disk_spokes import Spokes
        from physics_first.disk_spokes_check import Screens, rotation
        from physics_first.disk_staggered import Grid
        from physics_first.rotating_disk import mesh
        g = Grid(*mesh(8, True))
        s = Screens(g)
        c = Spokes(g, 1., fixed_wall=False)
        # Use the central patch, several dozen half-cells from the junction.
        idx = g.sides[s.rc < .010]
        i, j = np.rint(g.xy/.00125).astype(int).T
        for axis, (x, y) in enumerate([(i, j), (j, i)]):
            p = (-1.)**x*np.cos(np.pi*y/2)
            grad = g.grad(p)
            delta = np.roll(p[g.quads], -1, axis=1)-p[g.quads]
            scale = np.array([1.25, 1., 1.25, 1.])
            if axis == 1:
                scale = np.roll(scale, 1)
            fitted = np.sum(c.fit(grad)[idx]*s.edge[s.rc < .010], axis=2)
            np.testing.assert_allclose(fitted, scale*delta[s.rc < .010], atol=2e-11, rtol=0)
            np.testing.assert_allclose(abs(fitted.sum(axis=1)), .5, atol=2e-11, rtol=0)
        for omega in (3., -10.):
            r = rotation(g, s, c, omega)
            self.assertGreater(r['raw_radial_rms_m_s2']['all'], 1e-3)
            # Local cancellation is exact in the restricted load. The
            # inverse mass couples this coarse patch to the skew cells
            # only four grid intervals outside the measurement radius.
            x, y = g.xy.T
            tensor = omega**2*np.column_stack((y*y, -x*y, x*x))
            raw = -g.grad(.5*omega**2*(x*x+y*y))-g.tensor_div(tensor)
            load = (c.F.T @ (g.W[:, None]*raw))/(c.F.T @ g.W)[:, None]
            self.assertLess(abs(load[s.face_core[c.edge]]).max(), 1e-10)
            np.testing.assert_allclose(r['max_vector_m_s2'], 4.26662266e-9*omega**2, rtol=1e-6)
            self.assertLess(max(r['radial_rms_m_s2'].values()), .001)

    def test_cell_mean_against_area_quadrature(self):
        from physics_first.cylinder_spreading import INITIAL
        from physics_first.disk_spokes_check import cell_reference
        a2 = INITIAL.gaussian_width_m**2
        nu = 1.e-6
        corners = self.g.xy[self.g.quads[:9]]
        lo, hi = corners.min(axis=1), corners.max(axis=1)
        x, w = np.polynomial.legendre.leggauss(12)
        offsets = np.array(np.meshgrid(x, x)).reshape(2, -1).T
        xy = (lo+hi)[:, None]/2 + (hi-lo)[:, None]*offsets/2
        z = (xy**2).sum(axis=2)/a2
        weight = np.exp(-z)*np.outer(w, w).ravel()
        mean = np.average(4*nu/a2*(z-1), axis=1, weights=weight)
        np.testing.assert_allclose(cell_reference(corners, nu), mean, atol=5e-14, rtol=0)


class EvidenceTest(unittest.TestCase):
    def test_pressure_circulation_stop(self):
        data = json.loads((EVIDENCE/'controls.json').read_text())
        self.assertFalse(data['controls_passed'])
        self.assertEqual([k for k, v in data['gates'].items() if not v], ['pressure_circulation'])
        self.assertLess(data['rotation']['max_vector_m_s2'], 1e-10)
        p = data['pressure']
        self.assertGreater(p['core_gradient_loop_max'], .6)
        self.assertLess(p['wave_raw_loop_max'], 1e-12)
        self.assertLess(p['wave_prediction_error_max'], 1e-12)
        self.assertLess(p['wave_relative_mass_residual'], 1e-12)
        self.assertAlmostEqual(abs(sum(p['example_edge_integrals'])), .5, places=12)
        self.assertLess(data['affine']['core_max_offset_m'], 1e-15)
        self.assertGreater(data['affine']['max_distance_to_parent_line_m'], 4.e-7)
        wall = data['wall']
        self.assertAlmostEqual(wall['offset_moment_N'], wall['torque_defect_N'], places=15)

    def test_same_core_radial_and_signed_rates(self):
        flow = json.loads((EVIDENCE/'controls.json').read_text())['smooth']
        with np.load(EVIDENCE/'core.npz') as f, np.load(EVIDENCE.parent/'r295/core.npz') as old:
            for name in ('point_id', 'xy_m', 'area_m2', 'spoke', 'cell_id', 'reference_s'):
                np.testing.assert_array_equal(f[name], old[name])
            before = np.sqrt(np.average(old['radial_smooth_control']**2, weights=f['area_m2']))
            self.assertAlmostEqual(flow['sampled']['raw_inviscid_rms_m_s2']['all'], before, places=14)
            self.assertTrue(np.all(f['circulation_m2_s'] > 0))
            self.assertEqual(len(f['cell_id']), 3560)
            for name in ('sampled', 'transferred'):
                radial = f[name+'_radial_m_s2']+f['radial_stress_m_s2']
                for region, mask in [('edges', ~f['spoke']), ('spokes', f['spoke'])]:
                    actual = np.sqrt(np.average(radial[mask]**2, weights=f['area_m2'][mask]))
                    self.assertLess(actual, .001)
                    self.assertAlmostEqual(actual, flow[name]['total_rms_m_s2'][region], places=14)
                total = f[name+'_rate_total']
                np.testing.assert_allclose(total, f[name+'_rate_advection']+f['rate_pressure']
                                           +f['rate_stress'], atol=5e-13, rtol=0.)
                ref = f['cell_reference_s']
                self.assertEqual(np.count_nonzero(total*ref < 0), 820)
                self.assertEqual(np.count_nonzero((total>0) & (ref<0)), flow[name]['false_growth_cells'])
                self.assertLess(abs(f['rate_stress']-ref).max(), .00015)
                self.assertGreater(abs(f[name+'_rate_advection']).max(), .072)
                self.assertEqual(f['cell_id'][np.argmax(abs(total-ref))], flow[name]['worst_cell_id'])


if __name__ == '__main__':
    unittest.main()
