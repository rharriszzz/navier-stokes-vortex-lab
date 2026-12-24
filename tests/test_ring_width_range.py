"""Independent direct sums for crossed endpoint responses in each coordinate."""
import unittest

import numpy as np

from physics_first.ring_average import SquareSource
from physics_first.ring_grid import TAU, TrigRim
from physics_first.ring_mixed import H
from physics_first.ring_offsets import Spectrum
from physics_first.ring_width_bound import split
from physics_first.ring_width_modes import direct, mode_data
from physics_first.ring_width_range import (charges, interpolation_limit, kernel, responses,
                                            spectra)
from physics_first.ring_mixed_check import cuts
from physics_first.ring_phase import AxisCuts


class SignedAxisTests(unittest.TestCase):
    def test_orientation_and_crossed_products(self):
        # A position at an exact knot and two different constant opposite-axis vectors.
        n = 64
        v = np.array([[0., 0., 1., 2.], [0., 0., -3., 1.]])
        for i in (0, 3, 63):
            data = Spectrum(np.array([i/n-3.]), v[:, :, None], 0, 0, 0.)
            actual = responses(data, angles=16, phases=n)
            arg = ((i-np.arange(n))/n) % 1.
            a, b = (direct(arg, 6)-mode_data(6)['center'][:, None, :])[:, :, 2:]
            expected = np.stack((a @ v[0], (a @ v[1]+b @ v[0])/2, b @ v[1]))
            np.testing.assert_allclose(actual, TAU*expected, rtol=0., atol=5e-14)

    def test_guard_and_point_charge(self):
        with self.assertRaises(ValueError):
            kernel(1)
        t = dict(trapezoid=.2, assignment=.3, total=.75)
        self.assertGreater(interpolation_limit(t, .5), .5)
        self.assertLess(interpolation_limit(t, .5), .51)
        self.assertEqual(interpolation_limit(t, .51), .75)

    def test_direct_signed_measurements(self):
        center = np.array([.143, -.06])
        curve = TrigRim(center, -1, np.full(64, 1.1))
        source = SquareSource.sample(center, 10, lambda p: p**5*p[:, ::-1]**4)
        primary, other = spectra(source, curve), spectra(source, curve, True)
        knots = 1024
        angles = 16384
        for d in (0, 1):
            limits = charges(curve, primary[d], angles, knots)
            a = responses(primary[d], angles, knots)
            b = responses(other[d], angles, knots, True)
            for phase in ((0., .5), (.25, .875), (.30078, .99999)):
                exact = split(source, curve, cuts(curve, phase, AxisCuts()), phase, 12, True)
                i = round(phase[d]*knots) % knots
                for q in range(3):
                    lim = interpolation_limit(limits[q], phase[d], knots)
                    for series in (a, b):
                        self.assertLess(abs(series[q, i]-exact[q, d+1]), lim)
            with self.assertRaises(ValueError):
                charges(curve, primary[d], 10, 2)
