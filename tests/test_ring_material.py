"""Independent geometry, path, sign and refusal controls for the material loops."""
import unittest

import numpy as np

from physics_first.axis_ring import NU
from physics_first.ring_material import (
    check_integrals, geometry, measure, ratio, track,
)
from physics_first.ring_snapshots import quadrature, spline


class MaterialTests(unittest.TestCase):
    def setUp(self):
        self.r = np.linspace(.009, .021, 49)
        self.z = np.linspace(-.006, .008, 57)
        self.x, self.y = np.meshgrid(self.r, self.z, indexing='ij')
        self.center = np.array([.015, 0.])
        self.rays = quadrature(1, 256)[0].T
        self.rim = self.center+self.rays*[.002, .001]

    def test_translation_and_strain(self):
        t = np.arange(41)*.0005
        for b in (-4., 0., 4.):
            velocity = np.stack((b*self.x, .13-2*b*self.y))
            path = np.array(list(track(self.r, self.z, np.repeat(velocity[None], len(t), 0),
                                       self.rim[::32], .0005)))
            z = self.rim[::32, 1]
            exact_z = (z+.13*t[:, None] if not b else
                       z*np.exp(-2*b*t[:, None])-.13*np.expm1(-2*b*t[:, None])/(2*b))
            exact_r = self.rim[::32, 0]*np.exp(b*t[:, None])
            np.testing.assert_allclose(path, np.stack([exact_r, exact_z], -1), rtol=0, atol=1e-10)

    def test_time_interpolation(self):
        times = np.arange(9)/8
        data = np.zeros((9, 2, len(self.r), len(self.z)))
        data[:, 1] = (.1*times**3)[:, None, None]
        for stride in (1, 2):
            path = list(track(self.r, self.z, data, self.center[None], .001, stride=stride))
            self.assertAlmostEqual(path[-1][0, 1], .008*.1/4, places=14)

    def test_variable_rim_and_refusals(self):
        # w = a r³, div(grad w + e_r w/r) = 8 a r. The cylinder supplies 1/4.
        a, b = 5e7, -2.
        fields = [spline(self.r, self.z, values) for values in (
            b*self.x, -2*b*self.y-a*self.x**4/4, a*self.x**3,
            b*np.ones_like(self.x), 8*NU*a*self.x)]
        result = measure(self.rim, self.center, fields)
        check_integrals(result, result)
        area = np.pi*.002*.001
        r = self.center[0]
        for key, expected in dict(area=area, volume=r*area, flow=-b*area,
                                  circulation=a*area*(r**3+3*r*.002**2/4),
                                  cylinder=2*NU*a*r*area, viscous=8*NU*a*r*area).items():
            self.assertAlmostEqual(result[key]/expected, 1., places=10)
        for key in ('disk_flow', 'loop', 'disk_viscous', 'green_area', 'green_volume'):
            with self.assertRaises(ValueError):
                check_integrals({**result, key: -result[key]}, result)
        with self.assertRaisesRegex(ValueError, 'volume drift'):
            check_integrals(result, dict(volume=1.001*result['volume']))

    def test_orientation_and_nesting(self):
        small = self.center+.0008*self.rays
        geometry(np.stack([small, self.rim]), self.center)
        for bad in (small[::-1], np.roll(small, 1, axis=0)[np.arange(256)*2 % 256],
                    small+[0, .0004], self.rim):
            with self.assertRaises(ValueError):
                geometry(np.stack([bad, self.rim]), self.center)
        rough = self.rim.copy()
        rough[::2, 0] += 1e-6
        with self.assertRaisesRegex(ValueError, 'rim modes'):
            measure(rough, self.center, (None,)*5)

    def test_extrapolation(self):
        velocities = np.ones((3, 2, len(self.r), len(self.z)))
        with self.assertRaisesRegex(ValueError, 'outside patch'):
            list(track(self.r, self.z, velocities, self.rim, .02, steps=1))

    def test_ratio(self):
        value, error = ratio(-2., .2, 4., .1)
        self.assertEqual(value, -.5)
        self.assertAlmostEqual(error, 2.2/3.9-.5)
        with self.assertRaises(ValueError):
            ratio(1, .2, 2, 2)

    def test_release_inputs(self):
        from physics_first.ring_material_check import FRACTIONS, load, verify_release

        fixed, controls, seeds, (r, z, frames, markers) = load()
        self.assertEqual(markers.shape, (41, 6, 2))
        self.assertEqual(frames.shape, (41, 5, 49, 57))
        for seed in seeds.values():
            self.assertEqual(seed.shape, (3, 256, 2))
            geometry(seed, markers[0, 1])
        fields = [spline(r, z, data) for data in frames[0]]
        for f, loop in zip(FRACTIONS, seeds['primary'], strict=True):
            result = measure(loop, markers[0, 1], fields)
            check_integrals(result, result)
            verify_release(dict(fraction=f, **result), fixed, controls['reference'])
