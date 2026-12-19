"""R336 preflight on artificial inputs and ambient liquid, without the wave run."""
from decimal import Decimal as D, localcontext
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from physics_first import water_covariance as static, water_covariance_rate as op
from physics_first import water_covariance_rate_check as check
from physics_first.water_midpoint import Columns


ZERO = static.Curvature(*([D(0)]*7))
ORIGIN = (D(0), D(0))


def synthetic(slopes, p=ZERO, e=ZERO):
    return static.LiquidState(D(0), D(0), D(0), Columns(*map(D, slopes)), p, e)


class RateTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS

    def test_inputs(self):
        check.inputs()

    def test_output_guard(self):
        with TemporaryDirectory() as folder:
            with self.assertRaises(FileExistsError):
                check.generate(Path(folder), 64)
            with self.assertRaises(FileNotFoundError):
                check.generate(Path(folder), 128)

    def test_uniform_liquid(self):
        args, _ = check.ref.setup()
        result = check.uniform(args)
        self.assertEqual(result['rate'], 0)
        self.assertEqual(result['estimate'], 0)

    def test_affine_square_with_cubic_pressure(self):
        checks = check.manufactured()
        self.assertEqual(len(checks), 3)
        self.assertLess(max(checks.values()), check.BALANCE)

    def test_both_mixed_thirds(self):
        # e = T, p = R³ (2T + T²) = 2 R² J + R J² at R = 3, T = 2.
        p = static.Curvature(*map(D, (144, 162, 54, 48, 108, 54, 0)))
        d = op.differential((D(3), D(6)), synthetic((216, 162, 0, 1), p))
        for value, exact in zip((*d.slope, *d.matrix, *d.third),
                                (108, 54, 24, 24, 6, 0, 4, 2, 0), strict=True):
            self.assertLess(abs(value-exact), D('1e-40'))

    def test_curved_energy_coordinate(self):
        # e = T², p = RT = sqrt(RJ) at R=4, T=2, J=16.
        state = synthetic((2, 4, 0, 4), ZERO._replace(rt=D(1)), ZERO._replace(tt=D(2)))
        d = op.differential((D(4), D(16)), state)
        self.assertEqual(d.third, (D(3)/64, -D(1)/256, -D(1)/1024, D(3)/4096))

    def test_affine_pressure_in_curved_coordinates(self):
        # At R=3, T=2, e=R²+RT+T². All curvature in p=R+R e must disappear.
        e = static.Curvature(*map(D, (2, 1, 2, 0, 0, 0, 0)))
        p = static.Curvature(*map(D, (22, 10, 6, 6, 2, 2, 0)))
        d = op.differential((D(3), D(57)), synthetic((44, 21, 8, 7), p, e))
        self.assertEqual(d.third, (0, 0, 0, 0))

    def test_gradient_product_rule(self):
        d = op.Differential(ORIGIN, static.Hessian(D(0), D(3), D(0)), op.Third(*[D(0)]*4))
        neighbors = [ORIGIN, (D(2), D(5)), ORIGIN, (D(1), D(3))]
        rates = [ORIGIN, (D(4), D(-2)), (D(1), D(1)), ORIGIN]
        x = op.rate(d, neighbors, ORIGIN, rates, D('.25'))
        self.assertEqual(x.gradient_x, 1)
        self.assertEqual(x.gradient_y, D('-.25'))
        self.assertEqual(x.adjusted, D('.75'))
        self.assertEqual(x, op.rate(d, neighbors, ORIGIN, rates, D(2)))

    def test_changing_hessian_only(self):
        d = op.Differential(ORIGIN, static.Hessian(*[D(0)]*3), op.Third(*map(D, (0, 1, 2, 0))))
        neighbors = [ORIGIN, (D(1), D(4)), ORIGIN, ORIGIN]
        x = op.rate(d, neighbors, (D(1), D(2)), [ORIGIN]*4, D(1))
        # Hdot = [[2,5],[5,2]] in this direction.
        self.assertEqual(x.adjusted, D(74)/96)
        self.assertEqual(x.hessian, x.adjusted)

    def test_invalid_stencil_or_spacing(self):
        for h, count in [(0, 4), (1, 3), (1, 5)]:
            with self.assertRaises(ValueError):
                op.rate(None, [ORIGIN]*count, ORIGIN, [ORIGIN]*4, D(h))

    def test_reject_nonliquid_derivatives(self):
        for values in ((0, 3, 0, 1), (2, 3, 0, -1)):
            with self.assertRaises(ValueError):
                op.differential((D(1), D(2)), synthetic(values))

    def test_square_checks_both_seams(self):
        a = np.array([[D(i+1), D(i*i-5)] for i in range(9)])
        rates = np.array(check.volume.centered(a).rates())
        check.square_checks(a, rates)
        for axis in range(2):
            broken = rates.copy()
            broken[axis, -1, axis] += 1
            with self.assertRaises(ValueError):
                check.square_checks(a, broken)

    def test_independent_complete_reading(self):
        args, _ = check.ref.setup()
        mean = np.array([args[3], D(0)])
        h = D('.001')
        change = np.array([D(1), D('1.2e7')])
        neighbors = np.array([mean+D('.01')*i*change for i in (-1, 1, -2, 2)])
        rates = np.array([change*i for i in (1, 3, -2, 5)])
        checks = {}
        _, d, _, fine = check.local_states(args, mean, checks)
        analytic = op.rate(d, neighbors, change, rates, h)
        with localcontext() as ctx:
            ctx.prec = 72
            actual = check.secant(args, mean, neighbors, change, rates, fine.matrix, h, checks)
        for name, value in actual.items():
            self.assertLess(abs(value-getattr(analytic, name)), D('1e-5'))
        self.assertGreater(abs(analytic.gradient), D('1e-5'))
        self.assertGreater(abs(analytic.hessian), D('1e-5'))

    def test_signed_sums_and_floors(self):
        one = np.array([D(1), D(-2), D('1e-6')])
        two = np.array([D(-1), D(-3), D(1)])
        b = check.budget(one, two, one+two, check.RATE_FLOOR)
        self.assertEqual(b['contributions'], dict(same=1, opposite=1, unresolved=1))
        self.assertEqual(b['first_vs_sum']['unresolved'], 2)
        with self.assertRaises(ValueError):
            check.budget(one, two, one-two, check.RATE_FLOOR)

    def test_decision_requires_both_orders_and_close_prediction(self):
        grids = [dict(n=n, stats={k: dict(order=v) for k, v in check.TARGETS.items()},
                      ratios=dict(exact=1/n), relative=dict(centered_adjusted=.001, transport_adjusted=.002))
                 for n in check.avg.GRIDS]
        with self.assertRaises(ValueError):
            check.decision(grids[:2])
        self.assertTrue(check.decision(grids)['transport_survives'])
        self.assertTrue(check.decision(grids)['averaging_canceled'])
        grids[1]['stats']['exact_adjusted']['order'] = None
        grids[-1]['relative']['transport_adjusted'] = .01
        self.assertFalse(check.decision(grids)['transport_survives'])
        self.assertFalse(check.decision(grids)['averaging_canceled'])
