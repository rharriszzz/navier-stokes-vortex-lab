import unittest
from dataclasses import replace
from itertools import product

import numpy as np

from physics_first.ring_far import FarSection, bounds, inputs, references
from physics_first.ring_radius import DRIFT, NORMAL
from physics_first.ring_sensitivity import FacingSection
from physics_first.ring_sides import far_bounds


class FarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = inputs()

    def test_archived_bounds(self):
        self.assertEqual(len(self.cases), 9)
        self.assertEqual(len(references()), 78)
        for case in self.cases.values():
            b = bounds(case)
            self.assertGreater(b['right_min_a'], .015/case.core+1.44)
            self.assertGreater(b['inner_min'], .81)
            self.assertLess(b['outer_max'], .21)
            self.assertGreater(min(b['descent_inner'], b['descent_outer']), .02)
            self.assertGreater(b['min_midplane_mm'], 0.)
        for label in ('nominal', 'gap_high'):
            case = self.cases[label]
            self.assertEqual(bounds(case), far_bounds(case.gap))
        with self.assertRaises(ValueError):
            bounds(replace(self.cases['nominal'], tilt=np.pi/2))

    def test_lab_geometry_and_peaks(self):
        for case, paired, n in product(self.cases.values(), (False, True), (128, 256, 512)):
            far = FarSection(case, paired, n)
            q = far.rotation
            np.testing.assert_allclose(q @ DRIFT, DRIFT)
            np.testing.assert_allclose(np.cross(*far.basis) @ q, -NORMAL, atol=1e-14)
            point = [-case.gap/2-.030*np.cos(case.tilt), 0., .015*np.sin(case.tilt)]
            np.testing.assert_allclose(far.origin @ q, point, atol=1e-15)
            self.assertLess(np.linalg.norm(far.peak-far.origin), .04*case.core)

    def test_vector_fields_and_derivatives_off_plane(self):
        for case, paired in product(self.cases.values(), (False, True)):
            far = FarSection(case, paired)
            lab = FacingSection(case, paired)
            q = far.rotation
            p = far.origin + case.core*np.array([[0., 0., 0.], [.25, .4, -.2], [-.5, 0., .75]])
            u, j, w, lap, grad = lab.state(p @ q)
            self.assertLess(max(w[:, 1]), 0.)
            np.testing.assert_allclose(far.vorticity(p), w @ q.T, atol=1e-11)
            expected = (u @ q.T, q @ j @ q.T, w @ q.T, lap @ q.T, -grad @ q.T)
            for got, want in zip(far.state(p), expected, strict=True):
                np.testing.assert_allclose(got, want, atol=2e-6, rtol=1e-10)
