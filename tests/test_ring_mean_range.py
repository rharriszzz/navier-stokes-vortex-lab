"""Check the signed correlation, common width and decision independent of the archive."""
import unittest

import numpy as np

from physics_first.ring_average import SquareSource
from physics_first.ring_grid import TAU, TrigRim
from physics_first.ring_mean_modes import gauss_modes
from physics_first.ring_mean_range import COUNT, charges, kernel, responses, spectra, value
from physics_first.ring_mean_range_check import Response, enclose, minimum, point_limit
from physics_first.ring_offsets import PHASES, assign, periodic_samples
from physics_first.ring_offsets_check import fixed


class MeanRangeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        center = np.array([-.17, .226])
        source = SquareSource.sample(center, 10, lambda p: np.exp(p*.2)+p[:, ::-1]**4+p**5)
        cls.curve = TrigRim(center, -1, np.full(32, 1.19))
        cls.s = spectra(source, cls.curve)
        cls.alt = spectra(source, cls.curve, True)

    def test_direct_mode_integrals_and_periodic_sum(self):
        n, t = 512, 4096
        for s in self.s:
            response = responses(s, angles=t, phases=n)
            f = periodic_samples(s.modes, t)
            position = periodic_samples(s.position, t)
            binned = assign(position, f, n)
            self.assertGreater(np.ptp(response), 1e-4)
            for j, ratio in ((0, 0.), (9, 1.), (219, .37), (n-1, .867)):
                modes = gauss_modes(((np.arange(n)-j) % n)/n, ratio, 10)[:, 4:].T
                expected = TAU/t*np.sum(binned*modes)
                self.assertAlmostEqual(value(response, j/n, ratio), expected, delta=1e-12)
                self.assertAlmostEqual(value(response, 1+j/n, ratio), expected, delta=1e-12)

    def test_full_support_and_shift(self):
        for s, alt in zip(self.s, self.alt, strict=True):
            np.testing.assert_allclose(s.position, alt.position, atol=1e-13, rtol=0.)
            np.testing.assert_allclose(s.modes, alt.modes, atol=1e-13, rtol=0.)
            with self.assertRaisesRegex(ValueError, 'undersampled'):
                responses(s, angles=s.degree*2, phases=512)

    def test_width_basis(self):
        n = 16
        data = np.arange(n*COUNT).reshape(COUNT, n)
        for ratio in (0., .0125, .4, .8, 1.):
            self.assertAlmostEqual(value(data, -.125, ratio), n*16*ratio**2+14)
        with self.assertRaisesRegex(ValueError, 'width'):
            value(data, .8, 1.01)
        with self.assertRaisesRegex(ValueError, 'width'):
            value(data[:-1], .8, .5)
        with self.assertRaisesRegex(ValueError, 'knots'):
            kernel(4)

    def test_between_knot_allowance(self):
        b = charges(self.curve, self.s[0])
        self.assertAlmostEqual(point_limit(b, 1.), b['trapezoid']+b['assignment'])
        self.assertEqual(point_limit(b, .5/PHASES), b['total'])
        self.assertGreater(b['between'], 0.)
        with self.assertRaisesRegex(ValueError, 'off knot'):
            Response(np.zeros((COUNT, 16)), b, 1e-5).at(.5/PHASES, .125)

    def test_common_width_and_signed_decision(self):
        def decide(base, error, swap):
            ideal = fixed(base).columns('pct')
            old = {**fixed(.0).columns('constant'), **fixed(.01).columns('mixed')}
            def axes(direction):
                return [(fixed(v), fixed(v), fixed(error)) for v in direction*np.linspace(-.15, .15, 17)]
            tables = dict(widths=[], comparison=[])
            return enclose('mock', ideal, old, [axes(1), axes(swap)], tables)
        for v in (.9, -.9):
            self.assertEqual(decide(v, .01, -1)['decision'], 'sufficient')
            self.assertEqual(decide(v, .01, 1)['decision'], 'inconclusive')
            self.assertEqual(decide(v, .05, -1)['decision'], 'inconclusive')
        self.assertEqual(minimum([fixed(.5), fixed(-1.)]), fixed(-1.))
