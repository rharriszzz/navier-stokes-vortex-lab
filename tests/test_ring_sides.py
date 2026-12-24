import unittest
from itertools import product

import numpy as np

from physics_first.ring_radius import A, DRIFT, GAPS, NORMAL
from physics_first.ring_sensitivity import FacingSection
from physics_first.ring_sides import (OrientedSection, Rate, comparison, far_bounds,
                                      percentage, release)
from physics_first.ring_sides_check import inputs


class OrientationTests(unittest.TestCase):
    def test_release_and_bounds(self):
        inputs()
        for gap in GAPS:
            bounds = far_bounds(gap)
            self.assertGreater(bounds['right_min_a'], 7.5+1.44)
            self.assertGreater(bounds['inner_min'], .81)
            self.assertLess(bounds['outer_max'], .21)
            self.assertLess(bounds['partner_ratio_max'], 1e-100)
            self.assertGreater(min(bounds['descent_inner'], bounds['descent_outer']), .02)
            self.assertGreater(bounds['min_midplane_mm'], 27)
        with self.assertRaises(ValueError):
            far_bounds(.007)
        with self.assertRaises(ValueError):
            OrientedSection(.008, True, 'other')

    def test_far_is_a_proper_rotation_at_the_other_crossing(self):
        for gap, paired in product(GAPS, (False, True)):
            section = OrientedSection(gap, paired, 'far')
            q = section.rotation
            self.assertAlmostEqual(np.linalg.det(q), 1.)
            np.testing.assert_allclose(q @ DRIFT, DRIFT)
            np.testing.assert_allclose(np.cross(*section.basis) @ q, -NORMAL, atol=1e-14)
            expected = [-gap/2-.030*np.cos(np.pi/6), 0., .0075]
            np.testing.assert_allclose(section.origin @ q, expected, atol=1e-15)
            self.assertLess(np.linalg.norm(section.peak-section.origin), .04*A)

    def test_off_plane_fields_transform_together(self):
        for gap, paired in product(GAPS, (False, True)):
            section = OrientedSection(gap, paired, 'far')
            lab = FacingSection(release(gap), paired)
            q = section.rotation
            p = section.origin + A*np.array([[0., 0., 0.], [.25, .4, -.2], [-.5, 0., .75]])
            u, j, w, lap, grad = lab.state(p @ q)
            self.assertLess(max(w[:, 1]), 0.)
            np.testing.assert_allclose(section.vorticity(p), w @ q.T, atol=1e-11)
            expected = (u @ q.T, q @ j @ q.T, w @ q.T, lap @ q.T, -grad @ q.T)
            for got, want in zip(section.state(p), expected, strict=True):
                np.testing.assert_allclose(got, want, atol=2e-6, rtol=1e-10)


class ComparisonTests(unittest.TestCase):
    def test_signed_bias_with_unequal_isolated_controls(self):
        result = comparison(Rate(-2, .01), Rate(7, .02), Rate(8, .03), Rate(8.2, .04))
        self.assertEqual(result['effect'], -10)
        self.assertEqual(result['contrast'], -9)
        self.assertEqual(result['bias'], 1)
        self.assertEqual(result['relative_pct'], -10)
        self.assertAlmostEqual(result['error_bias'], .07)
        self.assertAlmostEqual(result['error_direct'], .05)
        self.assertAlmostEqual(result['far_effect'], -1.2)
        self.assertEqual(result['approximate'], 'yes')

    def test_sign_and_denominator_must_be_resolved(self):
        for effect in (Rate(0, 0), Rate(1, .25), Rate(-1, .26)):
            self.assertIsNone(percentage(Rate(.1, .001), effect))
        result = comparison(Rate(1, 0), Rate(2, 0), Rate(0, 0), Rate(0, 0))
        self.assertEqual(result['approximate'], 'no')
        for bad in (float('nan'), float('inf'), -.1):
            with self.assertRaises(ValueError):
                Rate(1., bad)

    def test_strict_tolerance_and_zero_bias(self):
        single = Rate(0, 0)
        for far, expected in [(Rate(1, 0), 'no'), (Rate(.99, .01), 'unresolved'),
                              (Rate(0, .1), 'yes')]:
            row = comparison(Rate(4, 0), far, single, single)
            self.assertEqual(row['approximate'], expected)
        self.assertEqual(row['sign_bias'], 'unresolved')

    def test_ratio_encloses_all_corners_for_either_sign(self):
        for b, e in product((-.3, 0, .3), (-2., 2.)):
            ratio, worst = percentage(Rate(b, .04), Rate(e, .1))
            values = [100*n/d for n, d in product((b-.04, b+.04), (e-.1, e+.1))]
            self.assertAlmostEqual(max(abs(x-100*b/e) for x in values), ratio.error)
            self.assertAlmostEqual(max(map(abs, values)), worst)
