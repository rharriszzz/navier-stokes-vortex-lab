"""Exact disks, signed fields and failure cases for the overlap measurements."""
import unittest

import numpy as np
from scipy.integrate import quad

from physics_first import ring_overlap as overlap
from physics_first.ring_snapshots import Section, spline


class OverlapTests(unittest.TestCase):
    def setUp(self):
        self.center = np.array([.015, 0.])
        self.radius = .0015
        x = np.linspace(-.006, .006, 49)
        w = 100-4e7*(x[:, None]**2+x**2)
        field = spline(x+.015, x, w)
        self.section = Section(field.ev, self.center, 100.)
        self.section.field = field
        self.level = 10.
        self.fixed = overlap.points_on_level(self.section, self.level)
        self.scale = np.pi*self.radius**2*np.array([1., .015, 100.])

    def circle(self, radius, dr=0., dz=0.):
        rays = overlap.directions(np.arange(256)*np.pi/128)
        return self.center+[dr, dz]+radius*rays

    def exact(self, radius, dr=0., dz=0.):
        return np.pi*radius**2*np.array([1., .015+dr, 100-4e7*(dr*dr+dz*dz+radius**2/2)])

    def check(self, rim, expected, count, release=False):
        shape = overlap.intersect(self.section, self.level, rim, release=release)
        values = overlap.integrate(shape, self.section.field)
        green, points = overlap.green(self.section, self.level, rim, self.fixed, release=release)
        self.assertEqual(len(points), count)
        overlap.compare_roots(shape.points(), points)
        for result in (values, green):
            self.assertLess(np.max(abs((result-expected)/self.scale)), 1e-6)
        return values

    def test_coincident_and_contained(self):
        zero = np.zeros(3)
        f = self.exact(self.radius)
        self.check(self.circle(self.radius), [f, zero, zero], 0, release=True)
        for radius in (.001, .002):
            m = self.exact(radius, .0002)
            shared = m if radius < self.radius else f
            self.check(self.circle(radius, .0002), [shared, m-shared, f-shared], 0)
        self.assertAlmostEqual(overlap.fixed_volume(self.fixed, self.center)/f[1], 1.)

    def test_lens_near_cancellation_and_signed_flux(self):
        radius, d = self.radius, .0009
        area = 2*radius**2*np.arccos(d/(2*radius))-.5*d*np.sqrt(4*radius**2-d**2)

        def slices(u):
            x, h = radius*u, radius*np.sqrt(1-u*u)
            return 2*h*radius*(200-4e7*(x**2+(d-x)**2+2*h*h/3))

        flux = quad(slices, d/(2*radius), 1., epsabs=1e-16)[0]
        for dr in (0., 1e-9, d):
            dz = np.sqrt(d*d-dr*dr)
            common = np.array([area, area*(.015+dr/2), flux])
            a = self.exact(radius, dr, dz)-common
            b = self.exact(radius)-common
            parts = self.check(self.circle(radius, dr, dz), [common, a, b], 2)
            self.assertLess(parts[1, 2], 0.)
            if dr < d:
                self.assertGreater(min(parts[1:, 1]), .3*self.scale[1])
                self.assertLess(abs(parts[1, 1]-parts[2, 1]), 1e-6*self.scale[1])

    def test_refuse_tangency_and_bad_components(self):
        for delta in (0., 1e-11, -1e-11):
            with self.assertRaisesRegex(ValueError, 'tangent'):
                overlap.intersect(self.section, self.level, self.circle(.001, .0005+delta))
        for rim in (self.circle(.001)[::-1], self.circle(.001)[::32],
                    self.circle(.001, .002), self.circle(.007)):
            with self.assertRaises(ValueError):
                overlap.intersect(self.section, self.level, rim)
        with self.assertRaisesRegex(ValueError, 'release level'):
            overlap.intersect(self.section, self.level, self.circle(.001), release=True)

    def test_seam_and_multiple_crossings(self):
        angles = np.arange(512)*np.pi/256
        gap = overlap.periodic(angles, .0001*np.sin(3*angles))
        np.testing.assert_allclose(overlap.crossings(gap), np.arange(6)*np.pi/3, atol=1e-9)
        with self.assertRaisesRegex(ValueError, 'unresolved crossings'):
            overlap.crossings(overlap.periodic(angles, .001*(np.cos(angles)-.999995)))

    def test_independent_checks_reject_cancellation(self):
        a = np.array([[0., 1.], [1., 0.]])
        self.assertEqual(overlap.compare_roots(a, a[::-1]), 0.)
        for b in (a[:1], a+1e-6, np.ones_like(a)):
            with self.assertRaises(ValueError):
                overlap.compare_roots(a, b)
        parts = np.ones((3, 3))*self.scale
        bad = parts.copy()
        bad[1:, 0] *= 1.001
        for x, y in ((bad, parts), (parts, bad)):
            with self.assertRaises(ValueError):
                overlap.closure(x, y, self.scale*2, self.scale*2, self.scale)

    def test_overlap_inputs(self):
        from physics_first.ring_overlap_check import inputs, table
        fixed, seeds, source, centers, loops = inputs()
        self.assertEqual(len(fixed), 123)
        self.assertEqual(len(source[2]), len(centers))
        np.testing.assert_array_equal(seeds['primary'], loops[0])
        for name in ('r340/checks', 'r342/integrals', 'r342/uncertainty'):
            self.assertEqual(set(table(name+'.csv')), set(fixed))

    def test_sign_and_normalization(self):
        from physics_first.ring_overlap_check import decisions, summarize
        base = np.ones(3)
        parts = np.array([[.8, .8, .9], [.2, .2, .08], [.3, .3, .1]])
        e = np.full(3, .001)
        row = summarize({}, parts, e, base, e, {'volume': 1.}, {'volume_error': .001})
        self.assertAlmostEqual(row['retained_change'], -20.)
        self.assertAlmostEqual(row['outside'], 20.)
        self.assertAlmostEqual(row['other'], 30/1.1)
        self.assertAlmostEqual(row['net_volume'], 10.)
        self.assertAlmostEqual(row['net_volume_error'], 100*(.102/.999-.1))
        tail = [dict(frame=j, test=4., test_error=.99) for j in (38, 39, 40)]
        self.assertEqual(decisions(tail)['test'], 'positive')
        tail[0]['test_error'] = 1.
        self.assertEqual(decisions(tail)['test'], 'unresolved')
        tail[0]['test'] = -5.
        self.assertEqual(decisions(tail)['test'], 'unresolved')
