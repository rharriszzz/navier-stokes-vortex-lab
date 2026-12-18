"""Independent geometry, pressure and reference checks for R310."""
from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import pressure_circulation as op
from physics_first import pressure_circulation_check as driver
from physics_first.disk_circulation import Edges, curl, gradient


class DiagnosticTest(unittest.TestCase):
    def test_all_moments_and_opposite_quartics(self):
        result = driver.moments()
        table = {(r['component'], r['i'], r['j']): Fraction(r['true'])
                 for r in result['moments']}
        self.assertEqual(len(table), 30)
        self.assertEqual({k: v for k, v in table.items() if v},
                         {('u', 0, 1): -1, ('u', 0, 3): Fraction(-1, 4),
                          ('u', 2, 1): Fraction(-1, 12), ('v', 1, 0): 1,
                          ('v', 3, 0): Fraction(1, 4), ('v', 1, 2): Fraction(1, 12)})
        self.assertEqual([r['B_G'] for r in result['pressure']], ['-1/2', '1/2', '-1/8', '1/8'])

    def test_pressure_formula_arbitrary_finite_lattice(self):
        p = np.random.default_rng(329).integers(-100, 100, (10, 13))
        h = Fraction(1, 7)
        grid = gradient(p.astype(object), h)
        self.assertTrue((curl(grid, h) == 0).all())
        mixed = np.diff(np.diff(p.astype(object), axis=0), axis=1)/h**2
        predicted = (np.diff(mixed, 2, axis=0)[:, 1:-1]-np.diff(mixed, 2, axis=1)[1:-1])/12
        self.assertTrue((predicted != 0).any())
        np.testing.assert_array_equal(op.reconstructed(grid, h), predicted)

    def test_translated_mixed_quartic_all_interior_cells(self):
        # v = x²y², u = y³. Integrate the curl 2xy² - 3y² on each square.
        h = .125
        t = np.arange(-1., .75, h)
        m = (t[1:]+t[:-1])/2
        e = Edges((t**3+t*h*h/4)[:, None]*np.ones_like(m),
                  np.outer(m**2, t**2+h*h/12))
        expected = np.outer(m**2+h*h/12, 2*m-3)
        np.testing.assert_allclose(op.reconstructed(e, h), expected[1:-1, 1:-1], atol=1e-14, rtol=0)

    def test_shapes_and_margin(self):
        e = Edges(np.zeros((4, 3)), np.zeros((3, 4)))
        self.assertEqual(op.reconstructed(e, 1.).shape, (1, 1))
        for edges, h in [(e, 0), (Edges(e.x, e.x), 1), (Edges(e.x[1:], e.y[1:]), 1)]:
            with self.assertRaises(ValueError):
                op.reconstructed(edges, h)

    def test_independent_gauss_integrals(self):
        wave = driver.Wave(32, driver.OBLIQUE)
        f = wave.faces(True)
        # Stored transverse segment, then the four tangential segments.
        nodes, weights = np.polynomial.legendre.leggauss(12)
        x, y = wave.m[7], wave.m[10]

        def mean(x, y, dx, dy):
            a = 2*np.pi*(2*(x+dx*nodes/64)+(y+dy*nodes/64))+.37
            return np.sin(a) @ weights/(2*np.sqrt(5))

        self.assertAlmostEqual(f.x[10, 7], -mean(x, wave.t[10], 0, 1))
        self.assertAlmostEqual(f.y[10, 7], 2*mean(wave.t[7], y, 1, 0))
        true = 32*(2*(mean(x+1/64, y, 0, 1)-mean(x-1/64, y, 0, 1))
                   + mean(x, y+1/64, 1, 0)-mean(x, y-1/64, 1, 0))
        self.assertAlmostEqual(wave.perimeter(True)[8, 5], true, places=11)

    def test_perturbed_reference_and_nonfinite_refused(self):
        with patch.object(driver.Wave, 'area', return_value=1.):
            with self.assertRaisesRegex(ValueError, 'area'):
                driver.compatibility()
        with self.assertRaises(ValueError):
            driver.check('reference', np.array([np.nan]))

    def test_exact_separation_and_mismatched_pressure(self):
        h = Fraction(1, 4)
        t = np.array([Fraction(i, 8) for i in (-3, -1, 1, 3)])
        g = gradient(10000*np.outer(t, t**3), h)
        # Rigid rotation with circulation rate per area -2.
        r = Edges(np.tile(t[:, None], (1, 3)), -np.tile(t, (3, 1)))
        self.assertEqual(op.separated(g+r, g, h).item(), -2)
        self.assertEqual(op.reconstructed(g+r, h).item(), -2-5000*h*h)
        with self.assertRaisesRegex(ValueError, 'same edges'):
            op.separated(g+r, Edges(g.x[:1], g.y), h)

    def test_separation_retains_original_pressure_loop(self):
        # The operation must not silently discard a non-telescoping contribution.
        t = np.arange(4.)
        g = Edges(np.zeros((4, 3)), np.tile(t**3, (3, 1)))
        self.assertEqual(op.separated(g, g, 1.).item(), 7.)
        self.assertNotEqual(op.reconstructed(g, 1.).item(), 7.)

    def test_both_reversals_resolution_and_false_signal(self):
        d = driver.SIGN_LIMIT
        truth = np.array([1, -1, 1, 0, -1, d])
        estimates = np.array([-2, 1, -d, -1, -4, 0])
        self.assertEqual(driver.sign_counts(truth, estimates),
                         dict(wrong=2, false_positive=1, false_negative=1, unresolved=3,
                              false_signal=1))

    def test_no_mixtures_after_failed_control(self):
        with TemporaryDirectory() as tmp, patch.object(driver, 'mixtures') as second, \
                patch.object(driver, 'compatibility', side_effect=ValueError('bad moment')):
            out = Path(tmp)/'evidence'
            with self.assertRaisesRegex(ValueError, 'bad moment'):
                driver.main(out)
            second.assert_not_called()
            self.assertFalse((out/'mixtures.json').exists())

    def test_first_milestone_survives_a_failed_second_control(self):
        with TemporaryDirectory() as tmp, patch.object(driver, 'compatibility', return_value={}), \
                patch.object(driver, 'mixtures', side_effect=ValueError('bad wave')):
            out = Path(tmp)/'evidence'
            with self.assertRaisesRegex(ValueError, 'bad wave'):
                driver.main(out)
            self.assertTrue((out/'compatibility.json').is_file())
            self.assertFalse((out/'signs.npz').exists())
            with self.assertRaises(FileExistsError):
                driver.main(out)


def independent_fields(n):
    """Integrate transverse faces from stream endpoints, then correct cell differences."""
    t = np.arange(-2, n+3)/n
    m = (t[1:]+t[:-1])/2
    x, y = np.meshgrid(m, m)
    omega = np.zeros_like(x)
    psi = np.zeros_like(x)
    for i, j, phase, amplitude in [(1, 2, .23, 2), (4, -1, 1.17, 1)]:
        k = 2*np.pi*np.hypot(i, j)
        value = amplitude/np.sqrt(5)*np.cos(2*np.pi*(i*x+j*y)+phase)
        psi -= value/k
        omega += k*np.sinc(i/n)*np.sinc(j/n)*value

    # u = -psi_y, v = psi_x on the two transverse segments.
    dx = n*n*np.diff(psi, 2, axis=1)[1:-1, :]
    dy = n*n*np.diff(psi, 2, axis=0)[:, 1:-1]
    original = dx+dy
    correction = (np.diff(dx-dy, 2, axis=0)[:, 1:-1]-np.diff(dx-dy, 2, axis=1)[1:-1])/24
    t = t[1:-1]
    g = -np.cos(2*np.pi*(3*t[None, :]-t[:, None])-.41)/(2*np.pi*np.sqrt(10))
    mixed = np.diff(np.diff(g, axis=1), axis=0)*n*n
    leak = (np.diff(mixed, 2, axis=0)[:, 1:-1]-np.diff(mixed, 2, axis=1)[1:-1])/12
    core = original[1:-1, 1:-1]
    return omega[2:-2, 2:-2], core, core+correction, leak


class EvidenceTest(unittest.TestCase):
    def test_reconstruct_archived_signs_norms_and_examples(self):
        source = Path(__file__).resolve().parents[1]/'docs/physics-first/r310'
        report = json.loads((source/'mixtures.json').read_text())
        self.assertEqual([grid['n'] for grid in report['grids']], [32, 64, 128, 256])
        with np.load(source/'signs.npz') as maps:
            for grid in report['grids']:
                n = grid['n']
                true, original, improved, leak = independent_fields(n)
                self.assertEqual(len(grid['cases']), 11)
                for row in grid['cases']:
                    ratio, sign = row['ratio'], row['sign']
                    reference = sign*true
                    fields = dict(original=sign*original, reconstructed=sign*improved+ratio*leak,
                                  separated=sign*improved)
                    if [n, ratio, sign] == report['map_case']:
                        for name, a in dict(true=reference, **fields).items():
                            np.testing.assert_array_equal(maps[name], np.sign(a))
                    for name, a in fields.items():
                        saved = row['methods'][name]
                        resolved = np.minimum(abs(reference), abs(a)) > 1e-6
                        wrong = resolved & (reference*a < 0)
                        self.assertEqual(saved['wrong'], wrong.sum())
                        self.assertEqual(saved['unresolved'], (~resolved).sum())
                        self.assertEqual(saved['false_signal'], ((abs(reference) <= 1e-6)
                                                               & (abs(a) > 1e-6)).sum())
                        self.assertEqual(saved['pressure_sensitive'], name == 'reconstructed' and ratio > 0)
                        tol = 2e-11*max(1, ratio)
                        self.assertAlmostEqual(saved['rms'], np.mean((a-reference)**2)**.5, delta=tol)
                        self.assertAlmostEqual(saved['max_abs'], abs(a-reference).max(), delta=tol)
                        if wrong.any():
                            point = saved['example']
                            pos = point['j'], point['i']
                            self.assertTrue(wrong[pos])
                            self.assertAlmostEqual(abs(point['true']), abs(reference[wrong]).max(), delta=tol)
                            for key, values in dict(true=reference, **fields).items():
                                self.assertAlmostEqual(point[key], values[pos], delta=tol)
                        else:
                            self.assertIsNone(saved['example'])
