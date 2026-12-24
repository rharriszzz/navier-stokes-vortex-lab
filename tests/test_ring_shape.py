import unittest

import numpy as np

from physics_first import ring_shape as shape
from physics_first.axis_ring import CORE, GAMMA, NU
from physics_first.ring_overlap import directions
from physics_first.ring_shape_check import adjusted, rim
from physics_first.ring_snapshots import SampledSection
from physics_first.ring_spin import Reading


class ShapeChecks(unittest.TestCase):
    def ellipse(self, transform, offset):
        t = np.arange(256)*(2*np.pi/256)
        # Nonuniform labels deliberately differ from both ellipse parameter and polar angle.
        points = directions(t+.13*np.sin(t)) @ transform.T
        center = shape.ORIGIN+offset/1000
        vertices = center+points/1000
        cov = transform @ transform.T/4
        expected = np.r_[np.pi*np.linalg.det(transform), offset, cov[np.triu_indices(2)]]
        primary = shape.green(vertices)
        secondary, _ = shape.polar_check(vertices, center)
        np.testing.assert_allclose(primary, expected, atol=1e-10, rtol=0.)
        np.testing.assert_allclose(secondary, expected, atol=1e-6, rtol=0.)
        return shape.describe(primary, np.full(6, shape.FLOOR))[0]

    def test_translation_rotation_and_wrap(self):
        records = []
        for angle in np.deg2rad([80, 100, 120]):
            matrix = np.array([[np.cos(angle), -np.sin(angle)],
                               [np.sin(angle), np.cos(angle)]])
            records.append(self.ellipse(matrix @ np.diag([1.9, 1.4]), np.array([angle, -3.])))
        last = list(shape.changes(records))[-1]
        self.assertAlmostEqual(last['turn_deg'].value, 40.)
        for name in ('minor', 'major', 'product', 'area'):
            self.assertAlmostEqual(last[name].value, 0.)
        self.assertAlmostEqual(last['turn_deg'].error, np.degrees(
            records[0]['angle'].error+records[-1]['angle'].error))

    def test_affine(self):
        transform = np.array([[1.9, -.24], [.54, 1.3]])
        result = self.ellipse(transform, np.array([2., -.83]))
        np.testing.assert_allclose([result[k].value for k in ('major', 'minor')],
                                   np.linalg.svd(transform, compute_uv=False), atol=1e-10)
        self.assertAlmostEqual(result['product'].value, np.linalg.det(transform))

    def test_gaussian_diffusion(self):
        x = np.arange(-22, 23)*.00025
        center = shape.ORIGIN
        for time in (0., .01, .02):
            scale = CORE**2+4*NU*time
            w = GAMMA/(np.pi*scale)*np.exp(-(x[:, None]**2+x**2)/scale)
            section = SampledSection(center[0]+x, x, w.astype(np.float32), center)
            for f in (.25, .5, .75):
                level = section.solve(f)['level_s']
                points = rim(section, level)
                observed = shape.green(points)
                disk, _ = shape.polar_check(points, center, lambda rays: section.cut(level, rays))
                radius_sq = -1e6*scale*np.log1p(-f)
                expected = [np.pi*radius_sq, 0., 0., radius_sq/4, 0., radius_sq/4]
                for m in (observed, disk):
                    np.testing.assert_allclose(m, expected, atol=1e-6, rtol=0.)
                with self.assertRaisesRegex(ValueError, 'direction'):
                    shape.describe(observed, np.full(6, shape.FLOOR))

    def test_conditioning_and_sampling(self):
        with self.assertRaisesRegex(ValueError, 'direction'):
            shape.describe([3., 0., 0., .2, 0., .2000001], np.full(6, 1e-6))
        for angle in (np.pi/2, np.pi/2-.001):
            with self.assertRaisesRegex(ValueError, 'ambiguous'):
                shape.turn(Reading(0., .001), Reading(angle, .001))
        rows = [self.ellipse(np.diag([1.5, 1.3]), np.zeros(2)) for _ in range(3)]
        for row, a in zip(rows, (0., 1., 2.), strict=True):
            row['angle'] = Reading(a, .001)
        with self.assertRaisesRegex(ValueError, 'undersampling'):
            list(shape.changes(rows))

    def test_reversed_and_unresolved(self):
        t = 2*np.pi*np.arange(256)/256
        for radius, angle in ((1., -t), (1.+.0001*np.sin(100*t), t)):
            with self.assertRaises(ValueError):
                shape.green(.002*directions(angle)*np.broadcast_to(radius, t.shape)[:, None])
        with self.assertRaisesRegex(ValueError, 'marker'):
            shape.marker_strip(.002*directions(t), np.ones(6), 1e-6)

    def test_early_tensor_and_viscosity(self):
        h = .0005
        t = np.arange(13)*h
        series = [Reading(x, 1e-6) for x in .25-3*t+84*t**2-1300*t**3]
        for stride in (1, 2, 4):
            slope = shape.forward(series, stride, h)
            self.assertAlmostEqual(slope.value, -3.)
            self.assertAlmostEqual(slope.error, 40e-6/(6*h*stride))
        ref = {k: Reading(1., 1e-7) for k in ('dxx', 'dxy', 'dyy')}
        self.assertEqual(adjusted(ref, 'marked'), ref)
        adjusted_fixed = adjusted(ref, 'fixed')
        self.assertEqual(adjusted_fixed['dxy'], ref['dxy'])
        for key in ('dxx', 'dyy'):
            self.assertEqual(adjusted_fixed[key].value, NU/1.0034e-6)

    def test_quarter_gate_and_both_ends(self):
        resolved = dict(minor=Reading(-1., .24), major=Reading(1., .24))
        weak = dict(resolved, minor=Reading(-1., .25))
        self.assertIsNone(shape.flattening([resolved, weak, resolved]))
        self.assertEqual(shape.flattening([weak]+3*[resolved]), 1)
        self.assertEqual(shape.decide([resolved, resolved, weak])['minor'], 'unresolved')
        self.assertEqual(shape.decide([resolved, resolved, dict(resolved, minor=Reading(
            1., .01))])['minor'], 'unresolved')
        a = Reading(2., .1)
        b = Reading(3., .2)
        self.assertAlmostEqual((a*b).error, .72)
        self.assertAlmostEqual((b/a).error, .35/1.9)
        self.assertAlmostEqual((b-a).error, .3)
