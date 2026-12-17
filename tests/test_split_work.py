"""Independent checks of the static R300 force and work comparison."""
from fractions import Fraction as F
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import disk_kinetic as grid
from physics_first.disk_circulation import Edges
from physics_first.split_work import energy_density, force_potential, kinetic_energy
from physics_first.tilted_shear_check import samples

EVIDENCE = Path(__file__).resolve().parents[1]/'docs/physics-first'


class SplitTest(unittest.TestCase):
    def test_quadratic_shear_coefficients_exactly(self):
        # f(t) = t² at t=1. A symmetric quadratic stencil on these face
        # means gives an even polynomial in h of degree at most four.
        for a, b in [(F(3, 5), F(4, 5)), (F(-12, 13), F(5, 13)), (F(1), F(0))]:
            j, i = np.indices((9, 9)) - 4
            def value(h, potential):
                t = 1 + h*(a*i + b*j)
                u = -b*((t+h*a/2)**2 + (h*b)**2/12)
                v = a*((t+h*b/2)**2 + (h*a)**2/12)
                return potential(Edges(u, v))[4, 4]

            def coefficient(potential):
                full = value(F(1), potential) - F(1, 2)
                half = value(F(1, 2), potential) - F(1, 2)
                return (16*half-full)/3

            self.assertEqual(coefficient(force_potential), -F(6, 24))
            s = (a*b)**2
            self.assertEqual(coefficient(energy_density), (1+4*s)*6/24 + s*4/12)

    def test_energy_scattered_on_rectangular_grid(self):
        m, n = shape = (7, 9)
        rng = np.random.default_rng(300)
        e = Edges(*(rng.normal(size=shape) for _ in range(2)))
        r = rng.uniform(.5, 2., size=shape)
        # Loop around each cell, then return its circulation to each incident edge.
        le = np.zeros((2, m, n))
        expected = np.zeros(shape)
        for j, i in np.ndindex(shape):
            y, x = (j+1)%m, (i+1)%n
            q = e.x[j, i]+e.y[j, x]-e.x[y, i]-e.y[j, i]
            le[0, j, i] += q
            le[1, j, x] += q
            le[0, y, i] -= q
            le[1, j, i] -= q
            for corner in [(j, i), (j, x), (y, i), (y, x)]:
                expected[corner] += q*q/96
        for j, i in np.ndindex(shape):
            for axis, other in enumerate([(j, (i+1)%n), ((j+1)%m, i)]):
                amount = e[axis][j, i]**2/4 + le[axis, j, i]**2/72
                expected[j, i] += amount
                expected[other] += amount
        np.testing.assert_allclose(energy_density(e), expected, atol=3e-15, rtol=0.)
        self.assertAlmostEqual(expected.sum(), e.dot(grid.mass(e))/2, places=12)
        self.assertAlmostEqual(kinetic_energy(r, e, .2), .04*np.sum(expected*r), places=13)

    def test_axial_and_rotated_shears(self):
        for mode in [(5, 0), (0, -5), (-4, 3), (3, 4)]:
            _, _, e = samples(96, mode, 1/3)
            self.assertGreaterEqual(energy_density(e).min(), 0.)
            self.assertAlmostEqual(energy_density(e).sum()/(e.dot(grid.mass(e))/2), 1.)
            if 0 in mode:
                for component in grid.advection(e, 1/96, potential=force_potential):
                    self.assertLess(abs(component).max(), 2e-13)


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ('CoolProp', 'scipy')),
                     'R298 prerequisites require the water environment')
class WorkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from physics_first import split_work_check
        cls.driver = split_work_check

    def test_shear_refinement_and_harmonic_signs(self):
        archived = json.loads((EVIDENCE/'r299/controls.json').read_text())
        for name, amplitude in [('sine', 0.), ('mixture', 1/3)]:
            coarse, fine = [self.driver.shear_level(n, amplitude) for n in (128, 256)]
            self.assertAlmostEqual(fine['R298']['rms'], archived[name]['levels'][2]['original_rms'])
            self.assertLess(fine['acceleration_identity_rms'], 1e-14)
            self.assertGreater(coarse['split']['rms']/fine['split']['rms'], 14.)
            self.assertGreater(coarse['gap_residual_rms']/fine['gap_residual_rms'], 15.)
            self.assertAlmostEqual(fine['split']['curl_rms'], fine['matched']['curl_rms'], places=12)
            # A gradient changes only the sine coefficients, by the exact
            # staggered difference symbol. Curl signs follow from both components.
            for j in range(4):
                sx, sy = 512*np.sin(np.pi*(j+1)*np.array([3, 4])/256)
                gap = fine['K_F']['cos'][j] - fine['K_E']['cos'][j]
                for key, scale in [('x_sin', sx), ('y_sin', sy)]:
                    diff = fine['matched'][key][j] - fine['split'][key][j]
                    self.assertAlmostEqual(diff, -scale*gap, delta=1e-13)
                x, y = fine['split']['x_sin'][j], fine['split']['y_sin'][j]
                self.assertAlmostEqual(fine['split']['curl_cos'][j], sx*y-sy*x, delta=1e-12)

    def test_measured_work_reversal_halving_and_density_scaling(self):
        positive = self.driver.probe(64, 1, rho=2.5)
        negative = self.driver.probe(64, -1)
        self.assertAlmostEqual(positive['predicted_slope'], 2.5*negative['probe']['eta'])
        self.assertLess(positive['probe']['curl_max'], 1e-12)
        for pair, rev in zip(positive['pairs'], negative['pairs']):
            self.assertGreater(pair['plus']['split']['work'], 0.)
            self.assertLess(pair['minus']['split']['work'], 0.)
            for key, opposite in [('plus', 'minus'), ('minus', 'plus')]:
                state = pair[key]
                self.assertGreater(state['density_min'], 0.)
                self.assertAlmostEqual(state['split']['work'],
                                       -2.5*rev[opposite]['split']['work'], delta=1e-14)
                self.assertLess(abs(state['matched']['work']), 1e-13)
                for label in ['split', 'matched']:
                    self.assertAlmostEqual(state[label]['extrapolated_T'],
                                           state[label]['work'], delta=1e-12)
        for coarse, fine in zip(positive['pairs'], positive['pairs'][1:]):
            self.assertAlmostEqual(coarse['relative_error']/fine['relative_error'], 4., delta=1e-6)
            self.assertAlmostEqual(coarse['even']/fine['even'], 4., delta=1e-8)

    def test_work_from_scalar_energy_without_mass_inverse(self):
        # A gradient velocity gives an exactly known M e = e. Use the
        # un-inverted force directly in the integrated kinetic derivative.
        n, h = 11, 1/11
        rng = np.random.default_rng(312)
        e = grid.gradient(rng.normal(size=(n, n))*h*.1, h)
        dr = -grid.divergence(e, h)
        terms = self.driver.work_at(e, 1., h)
        for label, k in [('split', force_potential(e)), ('matched', energy_density(e))]:
            load = grid.rotational(e, h) + grid.gradient(-k, h)
            expected = h*h*(e.dot(load) + np.sum(dr*energy_density(e)))
            self.assertAlmostEqual(terms[label]['extrapolated_T'], expected, delta=1e-13)
        self.assertGreater(abs(terms['split']['work']), 1e-6)

    def test_stops_and_density_guard(self):
        check = self.driver
        one = np.ones((8, 8))
        stats, direction = check.probe_direction(one, one*2, 1/8)
        self.assertFalse(stats['sensitive'])
        self.assertIsNone(direction)
        with self.assertRaisesRegex(ValueError, 'Density'):
            check.differentiate(Edges(one, one), 1., 1/8, -one*64, Edges(one, one))
        with patch.object(check, 'controls', return_value={'gates': {'rigid': False}}), \
                patch.object(check, 'shear_level') as shear:
            self.assertEqual(check.run()['stop'], 'failed prerequisite')
            shear.assert_not_called()
        with patch.object(check, 'LEVELS', (64,)), \
                patch.object(check, 'probe_direction', return_value=(stats, None)), \
                patch.object(check, 'work_at') as work:
            self.assertEqual(check.run()['stop'], 'insensitive probe')
            work.assert_not_called()


if __name__ == '__main__':
    unittest.main()
