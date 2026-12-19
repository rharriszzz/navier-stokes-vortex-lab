"""R322. Coupled face identities, analytic derivatives and staggered storage."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import isobar_pair_check as check
from physics_first import liquid_imex_2d as solver
from physics_first.disk_circulation import Edges
from physics_first.isobar_curvature import Interval, Series, ZERO, centered, derivatives, enclose
from physics_first.isobar_pair import Pair, Point, assemble, transfer
from physics_first.liquid_helmholtz_check import Helmholtz
from physics_first.pressure_work import State, balance
from physics_first.water_translation import Isobar


def cubic(x):
    return Point(x, x**3, 3*x*x)


class Tangents(unittest.TestCase):
    def test_inputs(self):
        check.inputs()
        with patch.dict(check.INPUTS, {'r321/controls.json': '0'*64}):
            with self.assertRaisesRegex(ValueError, 'controls.json'):
                check.inputs()

    def test_affine_choice(self):
        a, b = (Point(x, 3*x+5, F(3)) for x in (F(3), F(11)))
        self.assertEqual(transfer(a, b), Pair(7, 26))
        # A nonlinear graph can also have coincident tangents. At 1 and 3
        # the graph 7 + (rho-1)^2 (rho-3)^2 has horizontal tangents.
        a, b = (Point(F(x), F(7), F(0)) for x in (1, 3))
        self.assertEqual(transfer(a, b), Pair(2, 7))

    def test_quadratic_product(self):
        for x, y in product([F(1, 3), F(3, 5), F(7)], repeat=2):
            a, b = (Point(r, r*r, 2*r) for r in (x, y))
            self.assertEqual(transfer(a, b), Pair((x+y)/2, x*y))

    def test_cubic_orientation_and_energy_shift(self):
        a, b = cubic(F(1)), cubic(F(4))
        self.assertEqual(check.check_face(a, b, F(-19, 2)), Pair(F(14, 5), F(32, 5)))
        self.assertEqual(transfer(b, b), Pair(4, 64))
        self.assertEqual(check.polynomial(3)[0], ['14/9', '37/3'])

    def test_parallel_lines_and_near_equal_densities(self):
        check.check_degeneracy()
        with self.assertRaisesRegex(ValueError, 'parallel'):
            transfer(Point(F(1), F(7), F(-2)), Point(F(2), F(3), F(-2)))

    def test_invalid_graph_or_precision(self):
        a = cubic(F(2))
        with self.assertRaises(ValueError):
            transfer(a, a._replace(energy=F(10)))
        with self.assertRaises(ValueError):
            transfer(a, cubic(F(0)))
        with self.assertRaises(TypeError):
            transfer(a, cubic(2.))


class Bounds(unittest.TestCase):
    def test_interval_arithmetic(self):
        a, b = Interval(-3, 1), Interval(-4, -2)
        for x, y in product((-3, 0, 1), (-4, -3, -2)):
            for val, bound in ((x*y, a*b), (x+y, a+b), (D(x)/y, a/b)):
                self.assertLessEqual(bound.lo, val)
                self.assertGreaterEqual(bound.hi, val)
        with self.assertRaises(ZeroDivisionError):
            b/a
        with self.assertRaises(ValueError):
            a.ln()
        with self.assertRaises(ValueError):
            a.intersect(Interval(2))

    def test_series_mixed_partials(self):
        x = Series({ZERO: Interval(2), (1, 0): Interval(1)})
        y = Series({ZERO: Interval(3), (0, 1): Interval(1)})
        z = (x**D('0.5'))**2*(y.ln().exp()**3)
        for i, a in enumerate((2, 1)):
            for j, b in enumerate((27, 27, 9, 1)):
                t = z.terms[i, j]
                self.assertLessEqual(t.lo, a*b)
                self.assertGreaterEqual(t.hi, a*b)
                self.assertLess(t.hi-t.lo, D('1e-20'))

    def test_centered_derivatives_contain_interior_and_corners(self):
        with localcontext() as ctx:
            ctx.prec = 36
            eos = Helmholtz()
            box = centered(eos, Interval(998, '998.5'), Interval('293.15', '293.65'))
            for x, y in [('998', '293.65'), ('998.5', '293.15'), ('998.1', '293.4')]:
                values = derivatives(eos, Interval(x), Interval(y))
                self.assertEqual(len(values), 21)
                for index, v in values.items():
                    self.assertLessEqual(box[index].lo, v.lo)
                    self.assertGreaterEqual(box[index].hi, v.hi)

    def test_entire_rectangle(self):
        report = enclose()
        self.assertTrue(report['verified'])
        low, high = map(D, report['pressure_bracket'])
        self.assertLess(low, 101325)
        self.assertGreater(high, 101325)
        self.assertLess(D(report['bounds']['curvature'][1]), 0)
        for key in ('pr_T', 'pt', 'cv'):
            self.assertGreater(D(report['bounds'][key][0]), 0)


class Assembly(unittest.TestCase):
    def setUp(self):
        self.speeds = F(1), F(1, 2)
        self.h = F(1)
        self.grid = check.grid(check.prior.polynomial(3), 'mixed')
        self.result = assemble(self.grid, self.speeds, check.P0, self.h)

    def audit(self):
        return check.audit_grid(self.grid, self.speeds, self.h, self.result)

    def test_all_cases(self):
        for k in (1, 2, 3):
            cases = check.series(check.prior.polynomial(k))
            self.assertEqual(len(cases), 7)
            self.assertEqual(cases['BBB']['old_dual_peak'], 0)
            self.assertEqual(cases['ABC']['old_dual_peak'], F(11, 90) if k == 3 else 0)
            if k == 3:
                self.assertEqual(cases['ABC']['mass'], [F(56, 45), F(-14, 9), F(14, 45)])
                self.assertEqual(cases['ABC']['internal'], [F(112, 15), F(-70, 3), F(238, 15)])

    def test_independent_old_momentum_control(self):
        seam, peak = self.audit()
        self.assertTrue(seam['mass'] and seam['total'])
        a, y = self.grid, self.result
        velocity = Edges(*(np.full_like(a.rho, w) for w in self.speeds))
        b = balance(State(a.rho, a.s, np.full_like(a.rho, F(check.P0)), velocity, self.h))
        self.assertTrue(np.array_equal(y.stored, b.mass))
        self.assertFalse(np.array_equal(y.mass, b.mass))
        actual = max(abs((dm-old)*w/m).max() for dm, old, w, m in
                     zip(y.dm, b.momentum_rate, velocity, y.stored))
        self.assertEqual(peak, actual)
        self.assertGreater(peak, 0)

    def test_either_velocity_can_vanish(self):
        for speeds in ((F(0), F(-1)), (F(2), F(0)), (F(0), F(0))):
            y = assemble(self.grid, speeds, F(101325), F(1, 7))
            check.audit_grid(self.grid, speeds, F(1, 7), y)
            for i, w in enumerate(speeds):
                if not w:
                    self.assertFalse(np.any(y.mass[i]) or np.any(y.dm[i]))

    def test_transpose_and_swap_speeds(self):
        transposed = Isobar(*(a.T for a in self.grid))
        y = assemble(transposed, self.speeds[::-1], check.P0, self.h)
        for field in ('dr', 'dk', 'dh', 'dp'):
            np.testing.assert_array_equal(getattr(y, field).T, getattr(self.result, field))
        for field in ('stored', 'mass', 'dm', 'internal', 'total', 'kinetic'):
            for a, b in zip(getattr(y, field), getattr(self.result, field)[::-1]):
                np.testing.assert_array_equal(a.T, b)

    def test_seam_and_dual_corruption(self):
        for flux in self.result.mass:
            flux[-1, -1] += 1
            with self.assertRaisesRegex(ValueError, 'mass local'):
                self.audit()
            flux[-1, -1] -= 1
        self.result.dual[0].y[-1, -1] += 1
        with self.assertRaisesRegex(ValueError, 'dual'):
            self.audit()

    def test_zero_sum_pressure_corruption(self):
        self.result.dp[0, 0] += 1
        self.result.dp[1, 0] -= 1
        with self.assertRaisesRegex(ValueError, 'pressure'):
            self.audit()

    def test_constant_flux_offset(self):
        # This has zero divergence. The absolute pressure-work test must see it.
        self.result.total.x[:] += F(1)
        with self.assertRaisesRegex(ValueError, 'absolute pressure'):
            self.audit()

    def test_reject_bad_states(self):
        for grid in (self.grid._replace(pe=-self.grid.pe),
                     self.grid._replace(rho=self.grid.rho[:2])):
            with self.assertRaises(ValueError):
                assemble(grid, self.speeds, check.P0, self.h)
        with self.assertRaises(TypeError):
            assemble(self.grid, self.speeds, check.P0, 1.)


class Water(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (check.ROOT/'r320/isobar.csv').open() as f:
            cls.rows = list(csv.DictReader(f))
        cls.data = Isobar(*(np.array([F(row[k]) for row in cls.rows]) for k in Isobar._fields))
        cls.saved = json.loads((check.ROOT/'r322/controls.json').read_text())['water']

    def test_all_masses_independently_from_two_secant_defects(self):
        # Solve using the fraction of the density jump. This uses only
        # the independent T neighbors' slope, with no pressure derivatives.
        with localcontext() as ctx:
            ctx.prec = 60
            points = [(D(row['rho']), D(row['s']), D(row['slope'])) for row in self.rows]
            shifts = []
            for i, (r, s, q) in enumerate(points):
                for R, S, Q in points[i+1:]:
                    secant = (R*S-r*s)/(R-r)
                    self.assertLess(Q, secant)
                    self.assertLess(secant, q)
                    fraction = (secant-Q)/(q-Q)
                    self.assertLess(D('.5'), fraction)
                    self.assertLess(fraction, D('.56'))
                    shifts.append((fraction-D('.5'))*(R-r))
            p = self.saved['pairs']
            self.assertEqual(len(shifts), p['distinct'])
            self.assertEqual(2*len(shifts)+len(points), p['ordered'])
            for name, value in (('min_shift', min(shifts)), ('max_shift', max(shifts))):
                self.assertAlmostEqual(float(value), p['extremes'][name]['value'], delta=1.e-15)

    def test_displacement_resolution(self):
        for i, j, resolved in ((0, 128, True), (0, 1, False), (127, 128, False)):
            a, b = check.point(self.data, i), check.point(self.data, j)
            self.assertEqual(check.perturbation(a, b), resolved)
            direct, centered, jump = check.binary(a, b)
            self.assertGreater(jump, 0)
            self.assertEqual(min(direct, centered) > 0, resolved)

    def test_r294_storage_and_unmodified_momentum_rates(self):
        states = Isobar(*(a[[128, 64, 0]] for a in self.data))
        water = SimpleNamespace(rho=float(states.rho[1]), mu=0., k=0.,
                                thermo=lambda r, e: (np.zeros_like(r), np.zeros_like(r)))
        h = F(1, 30)
        for case in ('ABC', 'mixed'):
            a = check.grid(states, case)
            y = assemble(a, check.prior.SPEEDS, check.P0, h)
            mx, my = (z.astype(float) for z in y.stored)
            rho = a.rho.astype(float)
            r = rho-water.rho
            u, v, kinetic = solver.kinetic(water, (r, mx, my, None))
            for w, target in zip((u, v), check.prior.SPEEDS):
                np.testing.assert_allclose(w, float(target), rtol=1.e-14)
            state = np.stack((r, mx, my, kinetic+rho*a.s.astype(float)))
            slow = solver.slow(water, state, float(h), float(h))
            fx, fy = solver.fluxes(slow, slow.pressure, mx, my)
            np.testing.assert_array_equal(fx[0], mx)
            np.testing.assert_array_equal(fy[0], my)
            self.assertGreater(np.max(abs(fx[0]-y.mass.x.astype(float))), .0029)
            old = -solver.divergence(fx, fy, float(h), float(h))
            peak = max(np.max(abs((old[i+1]-y.dm[i].astype(float))*w/p))
                       for i, (w, p) in enumerate(((u, mx), (v, my))))
            expected = self.saved['cases'][case]['old_dual_peak']
            self.assertAlmostEqual(peak, expected, delta=1.e-15)

    def test_saved_water_case_powers(self):
        grid = check.grid(Isobar(*(a[[128, 64, 0]] for a in self.data)), 'ABC')
        y = assemble(grid, check.prior.SPEEDS, check.P0, F(1, 30))
        powers = (y.dh-y.dk).sum(axis=0)/900
        self.assertEqual(sum(powers), 0)
        self.assertEqual([round(float(p)) for p in powers], [25597, -52216, 26619])
        np.testing.assert_array_equal((y.dh-y.dk)[0].astype(float),
                                      self.saved['cases']['ABC']['internal'])
