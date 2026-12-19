"""Preflight for R333. Use manufactured, ambient and individual liquid states only."""
from decimal import Decimal as D, localcontext
import unittest

import numpy as np

from physics_first import water_attribution as op, water_attribution_check as check
from physics_first import water_force, water_midpoint as mid
from physics_first.water_isobar import AMBIENT
from physics_first.water_midpoint_check import STEP


class AttributionTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS

    def test_bindings(self):
        check.inputs()

    def test_manufactured(self):
        cases = check.manufactured()
        self.assertEqual(set(cases), set(op.Split._fields))
        self.assertLess(max(cases.values()), check.BALANCE)

    def test_full_increments_and_cancellation(self):
        a, b = D('.25'), D('1.5')
        eos = check.Polynomial(2, 2, 2)
        ambient = mid.Columns(*map(D, (7, 11, 2, 4)))
        x = op.sample(eos, D(998), D(0), ambient, a, b, STEP)
        self.assertEqual(x.rho, D('998.125'))
        self.assertEqual(x.estimated, AMBIENT+a/2)
        self.assertEqual(x.solved, x.estimated-a*a/8)
        self.assertEqual(x.H, 2*x.slopes.pressure(a/2, b/2))
        self.assertNotEqual(x.half_pressure, x.H)
        self.assertEqual(x.M-x.H, a**3/4)
        self.assertEqual(x.errors(x.M), (a**3/4, -a**3/4))

    def test_density_and_energy_shift(self):
        class Shift(check.Polynomial):
            def pressure_energy(self, r, t):
                p, e = super().pressure_energy(r, t)
                return p, e+65536

        inputs = mid.Columns(*map(D, (7, 11, 2, 4))), D('.25'), D('1.5'), STEP
        normal = op.sample(check.Polynomial(2, 2, 1), D(998), D(0), *inputs)
        shifted = op.sample(Shift(2, 2, 1), D(998), D(65536), *inputs)
        self.assertEqual(normal, shifted)

    def test_helmholtz_partials(self):
        # f = r² T³ gives p = 2 r³ T³ and e = -2 r² T³.
        r, t = D(2), D(3)
        f = {(i, j): a*b for i, a in enumerate((r*r, 2*r, D(2), D(0), D(0)))
             for j, b in enumerate((t**3, 3*t*t, 6*t, D(6), D(0)))}
        p, e = op.partials(r, t, f)
        self.assertEqual(p, (12*r*t**3, 18*r*r*t*t, 12*r**3*t,
                             12*t**3, 36*r*t*t, 36*r*r*t, 12*r**3))
        self.assertEqual(e, (-4*t**3, -12*r*t*t, -12*r*r*t,
                             0, -12*t*t, -24*r*t, -12*r*r))

    def test_pure_temperature_curvature(self):
        # e = T + T²/2, p = 2T + 2T² in local units at T=0.
        # T(s) = sqrt(1+2s)-1, so P'''(0) = -6 and g_T = 2.
        j = mid.Columns(*map(D, (1, 2, 0, 1)))
        p, e = [op.Curvature(*map(D, (0, 0, v, 0, 0, 0, 0))) for v in (4, 1)]
        self.assertEqual(op.cubic(j, p, e, D(0), D(1)), (D('.25'), D('.25')))

    def test_ambient(self):
        args, _ = check.prior.setup()
        self.assertLess(check.uniform(args)['zero'], check.BALANCE)

    def test_independent_water_derivatives(self):
        args, _ = check.prior.setup()
        eos, _, _, r0, e0, ambient, _ = args
        a, b = D('-.1'), D(2200)
        full, temp, _ = check.avg.invert(eos, (r0+a, (r0+a)*b), e0, AMBIENT)
        checks = {}
        x, repeat = check.recover(args, a, b, full, temp, checks)
        self.assertNotEqual(x.estimated, x.solved)
        self.assertLess(abs(x.H-repeat.H), D('1e-12'))
        self.assertLess(checks['native_H'], 1.e-5)
        self.assertLess(abs(sum(x.errors(full))-(x.M-full)), D('1e-18'))
        self.assertNotEqual(x.H, ambient.pressure(a, b))

    def test_nonliquid_and_wrong_endpoint_refused(self):
        args, _ = check.prior.setup()
        with self.assertRaises(ValueError):
            check.recover(args, D(-10), D(0), D(0), AMBIENT, {})
        with self.assertRaises(ValueError):
            check.recover(args, D(0), D(0), D('.01'), AMBIENT, {})

    def test_span(self):
        bound = op.lower_bound(D(0), D(-3))
        self.assertEqual(bound, op.lower_bound(D(5), D(8)))
        self.assertEqual(op.lower_bound(D(4), D(4)), 0)
        self.assertLess(abs(bound*D('99.87')-6*D(5).sqrt()), D('1e-50'))

    def test_opposite_and_unresolved(self):
        x = np.array(list(map(D, (1, -1, 1, 0))))
        y = np.array(list(map(D, (-2, -1, -1, 0))))
        info = check.budget(x, y, x+y, 1.e-7)
        self.assertEqual(info['contributions'], dict(same=1, opposite=2, unresolved=1))
        self.assertEqual(info['temperature_vs_sum']['unresolved'], 2)
        self.assertEqual(info['quadrature_vs_sum']['opposite'], 0)
        self.assertEqual(info['cross'], -1)
        with self.assertRaises(ValueError):
            check.budget(x, y, x+y+D('1e-17'), 1.e-7)

    def test_mechanics_and_bad_seam(self):
        rho = np.array([D(998)+D(k)/10 for k in (2, 1, 0, -1, -2, -1, 0, 1)])
        p = rho-998
        errors = op.Split(p, -2*p)
        total = water_force.measure(rho, -p, check.avg.LENGTH/8)
        saved = {'added_'+k: v for k, v in dict(pressure=-p, **total).items()}
        modes = {name: np.array([[D(998), D(0)], [D('.2'), D(0)]]) for name in check.PARTS}
        saved.update({'limit_'+k: 0*p for k in check.base.FLOORS})
        grid, _ = check.mechanics(rho, errors, errors, saved, modes, {})
        self.assertEqual(grid['budget']['accel_x']['contributions']['opposite'], 8)
        saved['added_accel_y'][-1] += D('1e-12')
        with self.assertRaises(ValueError):
            check.mechanics(rho, errors, errors, saved, modes, {})

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            check.generate(check.ROOT)
