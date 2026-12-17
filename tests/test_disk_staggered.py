"""Independent operator checks and regression for the R295 release stop."""
import importlib.util
import json
from pathlib import Path
import unittest

import numpy as np

EVIDENCE = Path(__file__).resolve().parents[1]/'docs/physics-first/r295'


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'disk operators require CoolProp and SciPy')
class DiskTest(unittest.TestCase):
    def setUp(self):
        from physics_first.disk_staggered import Grid
        from physics_first.rotating_disk import mesh
        self.g = Grid(*mesh(2, True))
        self.rng = np.random.default_rng(295)

    def test_skew_mesh_and_boundary(self):
        from physics_first.rotating_disk import dual_geometry
        g = self.g
        old, _ = dual_geometry(g.xy, g.quads, g.wall)
        values = self.rng.normal(size=(len(g.xy), 4))
        values[:, 0] = 7.
        mapped = g.remap(values)
        np.testing.assert_array_equal(mapped[:, 0], 7.)
        np.testing.assert_allclose(g.V@mapped, old@values, atol=2e-16)
        np.testing.assert_allclose(g.J@g.xy, g.mid, atol=2e-16)
        linear = g.xy@[.3, -.8]+1.
        np.testing.assert_allclose(g.grad(linear), np.tile([.3, -.8], (len(g.W), 1)), atol=2e-12)
        # Two independent Gauss points per wall segment integrate a linear
        # trace times its linear test function exactly.
        A = np.array([[2., 1.], [-.5, 3.]])
        integrated = g.div(g.mid@A)*g.V
        j = np.roll(g.wall, -1)
        for t in .5+np.array([-1, 1])/np.sqrt(12):
            pos = (1-t)*g.xy[g.wall]+t*g.xy[j]
            flux = np.sum((pos@A)*g.normal, axis=1)/2
            integrated[g.wall] += (1-t)*flux
            integrated[j] += t*flux
        np.testing.assert_allclose(integrated/g.V, np.trace(A), atol=1e-11)

    def test_adjoint_and_closed_pressure_loops(self):
        g = self.g
        p = self.rng.normal(size=len(g.V))
        m = self.rng.normal(size=g.mid.shape)
        m[~g.free] = 0
        grad = g.grad(p)
        self.assertAlmostEqual((g.V*p)@g.div(m), -g.W@np.sum(grad*m, axis=1), places=13)
        xy = g.xy[g.quads]
        step = np.roll(xy, -1, axis=1)-xy
        dp = np.sum(grad[g.sides]*step, axis=2)
        np.testing.assert_allclose(dp, np.roll(p[g.quads], -1, axis=1)-p[g.quads], atol=2e-14)
        np.testing.assert_allclose(dp.sum(axis=1), 0., atol=2e-14)

    def test_projection_minimum_and_wall(self):
        g = self.g
        rho = self.rng.uniform(1., 2., len(g.W))
        m = self.rng.normal(size=g.mid.shape)
        m[~g.free] = 0
        projected = g.project(m, rho)
        np.testing.assert_array_equal(projected[~g.free], 0.)
        np.testing.assert_allclose(g.div(projected), 0., atol=2e-9)
        # The correction is orthogonal to a separate solenoidal perturbation.
        trial = self.rng.normal(size=m.shape)
        trial[~g.free] = 0
        v = g.project(trial, rho)
        self.assertAlmostEqual((g.W/rho) @ np.sum(v*(m-projected), axis=1), 0., places=13)

    def test_wall_reaction_and_angular_momentum(self):
        g = self.g
        tensor = self.rng.normal(size=(len(g.V), 3))
        rate = -g.tensor_div(tensor)
        force, torque = g.wall_load(tensor, rate)
        rate[~g.free] = 0.
        np.testing.assert_allclose(g.W@rate, force.sum(axis=0), atol=2e-15)
        actual = g.W@(g.mid[:, 0]*rate[:, 1]-g.mid[:, 1]*rate[:, 0])
        self.assertGreater(abs(actual), 1.e-6)
        self.assertAlmostEqual(actual, torque.sum(), places=14)

    def test_viscous_work(self):
        g = self.g
        u = self.rng.normal(size=g.mid.shape)
        u[~g.free] = 0
        tau, power = g.stress(u, .001)
        self.assertGreater(power, 0.)
        self.assertAlmostEqual(power, -g.W@np.sum(u*g.tensor_div(tau), axis=1), places=13)

    def test_rigid_rotation_and_spatial_scaling(self):
        from physics_first.disk_staggered import Grid
        from physics_first.disk_staggered_check import Screens, rigid_rotation
        from physics_first.rotating_disk import mesh
        for n in (2, 4, 8):
            g = Grid(*mesh(n, True))
            for omega in (3., -10.):
                control = rigid_rotation(g, Screens(g), omega)
                self.assertLess(control['max_spoke_vector_error_m_s2'], 1e-12)
                self.assertLess(control['max_edge_norm_m_s2'], 1e-12)
                self.assertLess(control['radial_rms_m_s2'], 1e-12)
                self.assertAlmostEqual(control['predicted_spoke_norm_m_s2'],
                                       (.01/n)*omega**2/np.sqrt(8), places=14)


class EvidenceTest(unittest.TestCase):
    def test_failed_native_gate_and_force_closure(self):
        report = json.loads((EVIDENCE/'release.json').read_text())
        self.assertFalse(report['passed'])
        result = report['release']
        self.assertEqual([k for k, ok in result['gates'].items() if not ok], ['midpoint_radial'])
        self.assertLess(result['radial_rms_m_s2'], .001)
        with np.load(EVIDENCE/'core.npz') as f:
            x, y = f['xy_m'].T
            a, b = f['acceleration_m_s2'].T
            radial = (x*a+y*b)/np.hypot(x, y)
            terms = ['pressure', 'advection', 'stress', 'compression']
            np.testing.assert_allclose(radial, sum(f['radial_'+k] for k in terms), atol=5e-14)
            np.testing.assert_allclose(f['rate_total'], sum(f['rate_'+k] for k in terms), atol=1e-10)
            weighted = f['area_m2']*radial**2
            rms = np.sqrt(weighted.sum()/f['area_m2'].sum())
            self.assertAlmostEqual(result['midpoint_radial_rms_m_s2'], rms, places=14)
            self.assertGreater(rms, .005)
            self.assertGreater(weighted[f['spoke']].sum()/weighted.sum(), .99)
            self.assertLess(np.max(abs(f['rate_pressure'])), 1e-9)


if __name__ == '__main__':
    unittest.main()
