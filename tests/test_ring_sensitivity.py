import unittest
from dataclasses import replace

import numpy as np

from physics_first.ring_contour import Orders
from physics_first.ring_sensitivity import FacingSection, contour
from physics_first.ring_sensitivity_check import (Column, LIMITS, comparison, gaussian,
                                                  inputs, peak_check, scaling, verify_budget)


class SensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = inputs()

    def test_archived_geometry_and_profiles(self):
        self.assertEqual(len(self.cases), 9)
        for case, saved in self.cases.values():
            bounds = case.bounds()
            self.assertGreaterEqual(bounds['min_midplane_mm'], .62)
            self.assertGreater(min(bounds['descent_inner'], bounds['descent_outer']), .02)
            for paired in (False, True):
                sections = {n: FacingSection(case, paired, n) for n in (128, 256, 512)}
                for section in sections.values():
                    self.assertLess(np.linalg.norm(section.peak-section.origin)/case.core, .04)
                check = peak_check(sections, saved)
                self.assertEqual(check['saved_peak_s'], float(saved['peak_net']) if paired else None)

    def test_off_plane_vorticity_and_gradient(self):
        for case, _ in self.cases.values():
            section = FacingSection(case, True)
            p = section.origin + case.core*np.array([[.3, -.2, .1], [-.6, .4, .8]])
            _, _, omega, _, grad = section.state(p)
            np.testing.assert_allclose(section.vorticity(p), omega, atol=1e-11)
            h = 1e-5*case.core
            fd = np.stack([(section.vorticity(p+d)-section.vorticity(p-d))[:, 1]/(2*h)
                           for d in h*np.eye(3)], axis=1)
            np.testing.assert_allclose(fd, grad, rtol=1e-8, atol=1e-4)

    def test_refuse_lost_geometry_and_level(self):
        case = self.cases['nominal'][0]
        with self.assertRaisesRegex(ValueError, 'separation'):
            replace(case, gap=0.).bounds()
        column = Column(case)
        scale = case.gamma/(np.pi*case.core**2)
        with self.assertRaisesRegex(ValueError, 'outside proof'):
            contour(column, np.array([case.core*.05, 0, 0]), .5, scale, Orders())
        with self.assertRaisesRegex(ValueError, 'missing fixed'):
            contour(column, column.origin, .99, scale, Orders())
        with self.assertRaisesRegex(ValueError, 'unbracketed'):
            contour(column, column.origin, .5, 2*scale, Orders())
        column.paired = True
        with self.assertRaisesRegex(ValueError, 'midpoint'):
            contour(column, column.origin, .5, scale, Orders())

    def test_gaussian_drift_and_strength(self):
        used = set()
        for case, _ in self.cases.values():
            if (case.core, case.gamma) in used:
                continue
            used.add((case.core, case.gamma))
            for row in gaussian(case):
                self.assertAlmostEqual(row['flux'], row['fraction']*case.gamma, places=14)
                self.assertLess(abs(row['flow_mm2_s']), 1e-10)
                self.assertGreater(row['viscous_mm2_s'], 0.)
                self.assertLess(row['level_drift_s2'], 1e-6)
        self.assertEqual(len(used), 5)

    def test_reject_wrong_target_and_canceling_errors(self):
        case = self.cases['gamma_low'][0]
        row = next(gaussian(case))
        with self.assertRaisesRegex(ValueError, 'target'):
            verify_budget(row, .0036)
        row['stretch'] += 1e-5
        row['diffusion'] -= 1e-5
        with self.assertRaisesRegex(ValueError, 'split'):
            verify_budget(row, case.gamma)

    def test_check_scaling_parts_before_total(self):
        base = dict(area_mm2=15., level_s=2., flow_mm2_s=-3., viscous_mm2_s=4.,
                    area_rate_mm2_s=1.)
        scaled = dict(base, level_s=1., flow_mm2_s=-1.5, area_rate_mm2_s=2.5)
        self.assertEqual(max(scaling(scaled, base, .5).values()), 0.)
        with self.assertRaisesRegex(ValueError, 'scaling'):
            scaling(dict(scaled, flow_mm2_s=-1., viscous_mm2_s=3.5), base, .5)

    def test_strict_comparison_includes_both_errors(self):
        first = dict.fromkeys(LIMITS, 8.)
        first.update({'error_'+k: .5 for k in LIMITS})
        second = dict(first, area_rate_mm2_s=4., level_rate_s2=3.99)
        _, _, diff = comparison('control', .5, first, second)
        self.assertEqual(diff['error_area_rate_mm2_s'], 1.)
        self.assertEqual(diff['sign_area_rate_mm2_s'], 'unresolved')
        self.assertEqual(diff['sign_level_rate_s2'], 'negative')
