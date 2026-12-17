"""Exact phase algebra and independent R298 stencil checks for scientific R299."""
from collections import defaultdict
from fractions import Fraction as F
import json
from math import comb
from pathlib import Path
import unittest

import numpy as np

from physics_first import disk_kinetic as pair
from physics_first import tilted_shear_check as check

EVIDENCE = Path(__file__).resolve().parents[1]/'docs/physics-first'


def cosine_coefficients(amplitude):
    """Expand f'² − f f'' from the input sine series using product-to-sum."""
    result = defaultdict(F)
    terms = {1: F(1), 2: amplitude}
    for i, ci in terms.items():
        for j, cj in terms.items():
            # i*j*cos(i x)*cos(j x) + j²*sin(i x)*sin(j x)
            result[abs(i-j)] += ci*cj*(i*j+j*j)/2
            result[i+j] += ci*cj*(i*j-j*j)/2
    return {k: v for k, v in result.items() if v}


class TiltedShearTest(unittest.TestCase):
    def test_exact_offset_and_force_harmonics(self):
        s = F(3, 5)**2 * F(4, 5)**2
        self.assertEqual(cosine_coefficients(F(0)), {0: 1})
        self.assertEqual(s/24, F(6, 625))
        w = cosine_coefficients(F(1, 3))
        self.assertEqual(w, {0: F(13, 9), 1: F(3, 2), 3: -F(1, 6)})
        self.assertEqual(s*w[0]/24, F(26, 1875))
        self.assertEqual({k: k*s*v/24 for k, v in w.items() if k},
                         {1: F(9, 625), 3: -F(3, 625)})

    def test_exact_quiet_half_energy_gap(self):
        # f = max(sin ξ, 0)^8. The squared derivative is supported on half a period.
        def moment(j):
            return F(comb(2*j, j), 4**j)
        mean_square = 32*(moment(7)-moment(8))
        self.assertEqual(mean_square, F(429, 1024))
        self.assertEqual(mean_square*F(144, 625)/12, F(1287, 160000))

    def test_face_integrals_and_axial_cancellation(self):
        t, w = np.polynomial.legendre.leggauss(12)
        n = 41
        for mode in [(3, 4), (-4, 3), (0, 5), (5, 0)]:
            mx, my = mode
            _, edge, e = check.samples(n, mode, 1/3)
            for a, x, sign, freq in zip(e, edge, (-my/5, mx/5), (my, mx)):
                sample = sum(weight*(np.sin(x+r*np.pi*freq/n)
                                     + np.sin(2*(x+r*np.pi*freq/n))/3)
                             for r, weight in zip(t, w))
                np.testing.assert_allclose(a, sign*sample/2, rtol=0., atol=2e-15)
            if 0 in mode:
                for component in pair.advection(e, 1/n):
                    self.assertLess(abs(component).max(), 1e-13)

    def test_mass_against_two_independent_fourier_modes(self):
        for mode in [(3, 4), (-4, 3), (2, 2), (0, 5)]:
            n = 96
            r = check.compare(n, mode, 1/3)
            exact = 0.
            for k, amplitude in [(1, 1.), (2, 1/3)]:
                increments = 2*np.pi*k*np.array(mode)/n
                lam = 4*np.sum(np.sin(increments/2)**2)
                exact += amplitude**2*lam*(1+lam/12+lam**2/18)/(4*sum(increments**2))
            self.assertAlmostEqual(r['energy'], exact, places=14)
            self.assertLess(abs(r['global_sum_error']), 3e-16)

    def test_two_profiles_and_replay_of_original_acceleration(self):
        result = check.study()
        old = json.loads((EVIDENCE/'r298/controls.json').read_text())['waves']['oblique']
        original = {v['n']: v['candidate_acceleration']['vector_rms'] for v in old['levels']}
        for row in result['sine']['levels']:
            self.assertAlmostEqual(row['original_rms'], original[row['n']], places=13)
            self.assertAlmostEqual(row['local_rms'], row['global_rms'], places=13)
        for name in ('sine', 'mixture'):
            coarse, fine = result[name]['levels'][-2:]
            self.assertLess(fine['divergence_max'], 1e-12)
            for key in ('global_rms', 'vector_residual_rms', 'local_sum_error'):
                self.assertGreater(abs(coarse[key]/fine[key]), 15.)
        self.assertAlmostEqual(result['sine']['extrapolated']['required_shift_over_z2'],
                               6/625, delta=2e-7)
        mix = result['mixture']['extrapolated']
        self.assertAlmostEqual(mix['required_shift_over_z2'], 26/1875, delta=1e-6)
        self.assertAlmostEqual(mix['first'], 9/625, delta=1e-6)
        self.assertAlmostEqual(mix['third'], -3/625, delta=1e-5)
        mixed = result['mixture']['levels'][-1]
        self.assertGreater(mixed['local_rms'], 9*mixed['global_rms'])


if __name__ == '__main__':
    unittest.main()
