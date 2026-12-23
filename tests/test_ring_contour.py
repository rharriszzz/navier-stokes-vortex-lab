import unittest

import numpy as np

from physics_first.ring_contour import Orders, contour, loop_variation, periodic_derivative
from physics_first.ring_contour_check import (DiffusingColumn, check_inputs, gaussian, resolved,
                                              verify)
from physics_first.ring_radius import A, GAMMA, NORMAL
from physics_first.ring_strain import AXES


class ContourTests(unittest.TestCase):
    def test_inputs(self):
        check_inputs()

    def test_gaussian_and_translation(self):
        for row in gaussian():
            self.assertGreater(row['area_rate_mm2_s'], 0)
            self.assertLess(row['level_rate_s2'], 0)

    def test_split_errors_cannot_compensate(self):
        row = gaussian()[0]
        row['stretch'] += 1e-5
        row['diffusion'] -= 1e-5
        with self.assertRaisesRegex(ValueError, 'split'):
            verify(row)

    def test_no_extrapolation_or_mixed_component(self):
        field = DiffusingColumn()
        scale = GAMMA/(np.pi*A**2)
        for f in (.01, .95):
            with self.assertRaisesRegex(ValueError, 'missing fixed-circulation'):
                contour(field, field.origin, f, scale, Orders())
        with self.assertRaisesRegex(ValueError, 'unbracketed'):
            contour(field, field.origin, .5, 2*scale, Orders())
        with self.assertRaisesRegex(ValueError, 'origin outside'):
            contour(field, field.origin + .05*A*AXES[0], .5, scale, Orders())
        field.paired = True
        with self.assertRaisesRegex(ValueError, 'midpoint'):
            contour(field, field.origin, .5, scale, Orders())

    def test_non_circular_loop_derivative(self):
        # Ellipse in a manufactured rotation, with prescribed area and level rates.
        theta = np.arange(48)*np.pi/24
        p = np.c_[2*np.cos(theta), np.zeros_like(theta), -np.sin(theta)]
        np.testing.assert_allclose(periodic_derivative(p),
                                   np.c_[-2*np.sin(theta), 0*theta, -np.cos(theta)], atol=3e-14)
        r = np.linalg.norm(p, axis=1)
        ray = p/r[:, None]
        vel = np.cross(NORMAL, p)
        jac = np.broadcast_to(np.cross(NORMAL, AXES).T, (len(p), 3, 3))
        # Radial speed 0.3r, descent 1/r and level speed -0.5 give edge rate -0.2.
        area_rate = .6*2*np.pi
        level, area, slope = loop_variation(p, ray, vel, jac, np.full_like(r, -.2),
                                             1/r, -2*area_rate)
        np.testing.assert_allclose([level, area, slope], [-.5, area_rate, -8*np.pi], atol=1e-12)

    def test_quarter_signal_is_strict(self):
        self.assertEqual(resolved(-4, 1), 'unresolved')
        self.assertEqual(resolved(-4, .99), 'negative')
        self.assertEqual(resolved(0, 0), 'unresolved')
        with self.assertRaises(ValueError):
            resolved(np.nan, 1)
