"""R335 preflight. No wave measurements, only analytic cases and liquid controls."""
from decimal import Decimal as D, localcontext
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from physics_first import water_covariance as op, water_covariance_check as check
from physics_first import water_force as force, water_midpoint as mid
from physics_first.water_isobar import AMBIENT, liquid_point


class CovarianceTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS

    def test_input_chain(self):
        check.inputs()

    def test_existing_directory_refused(self):
        with TemporaryDirectory() as directory:
            with self.assertRaises(FileExistsError):
                check.generate(Path(directory))

    def test_uniform(self):
        args, _ = check.ref.setup()
        checks = check.uniform(args)
        self.assertEqual(checks['estimate'], 0)
        self.assertLess(checks['rj_direct'], 1.e-10)

    def test_two_liquid_temperatures(self):
        args, _ = check.ref.setup()
        for delta in (-2, 2):
            r, e, _ = liquid_point(args[0], AMBIENT+delta)
            audit = {}
            state, h, _, _, direct, _ = check.verify_state(args, (r, r*(e-args[4])), audit)
            self.assertLess(abs(state.temperature-AMBIENT-delta), D('1e-18'))
            for v, w in zip(h, direct, strict=True):
                self.assertLess(abs(v/w-1), D('1e-10'))

    def test_bad_state(self):
        with self.assertRaises(ValueError):
            op.liquid_state(None, (D(0), D(1)), D(0))
        for j in (mid.Columns(0, 1, 0, 1), mid.Columns(1, 1, 0, -1)):
            with self.assertRaises(ValueError):
                op.transform((D(2), D(1)), j, None, None)
        with self.assertRaises(ValueError):
            op.estimate(None, None, None, None, None, D(0))

    def test_quadratic_and_units(self):
        checks = check.manufactured()
        self.assertEqual(len(checks), 9)
        self.assertLess(max(checks.values()), check.BALANCE)

    def test_mixed_sign_and_factor_two(self):
        # p = R J. East/west gradients have opposite signs, north/south agree.
        h = D('.5')
        a, b, c = (D(1), D(0)), (D(3), D(-6)), (D(4), D(8))
        value = op.estimate(op.Hessian(D(0), D(1), D(0)), a, b, a, c, h)
        self.assertEqual(value.x, D('-.25'))
        self.assertEqual(value.y, D('.5'))
        self.assertEqual(value.mixed, value.pressure)
        self.assertEqual(value.pressure, D('.25'))

    def test_uniform_neighbors_and_axis_swap(self):
        a, b, c = (D(1), D(0)), (D(3), D(-6)), (D(4), D(8))
        matrix = op.Hessian(D(1), D(-2), D(4))
        self.assertEqual(op.estimate(matrix, a, a, b, b, D(2)).pressure, 0)
        x = op.estimate(matrix, a, b, a, c, D(2))
        y = op.estimate(matrix, c, a, b, a, D(2))
        self.assertEqual((x.x, x.y, x.pressure), (y.y, y.x, y.pressure))

    def test_curved_energy_coordinate(self):
        # J = R T², p = R T, so p = sqrt(R J). At R=4, J=16 the
        # second derivatives are -1/8, 1/32 and -1/128.
        zero = op.Curvature(*([D(0)]*7))
        matrix = op.transform((D(4), D(16)), mid.Columns(*map(D, (2, 4, 0, 4))),
                              zero._replace(rt=D(1)), zero._replace(tt=D(2)))
        self.assertEqual(matrix, (-D(1)/8, D(1)/32, -D(1)/128))

    def test_nonlinear_energy_density_and_temperature(self):
        # p = R + J = R + R e with datum zero, e = R² + R T + T².
        # At R=3, T=2, e=19, e_R=8 and e_T=7. All curvature must cancel.
        e = op.Curvature(*map(D, (2, 1, 2, 0, 0, 0, 0)))
        p = op.Curvature(*map(D, (22, 10, 6, 0, 0, 0, 0)))
        matrix = op.transform((D(3), D(57)), mid.Columns(*map(D, (44, 21, 8, 7))), p, e)
        self.assertEqual(matrix, (0, 0, 0))

    def test_addition_and_reversal(self):
        a = np.array([D(3), D(-1), D(0)])
        b = np.array([D(-1), D(2), D(0)])
        item = check.prior.budget(a, b, a+b, 1.e-7)
        self.assertEqual(item['contributions']['opposite'], 2)
        self.assertEqual(item['first_vs_sum']['opposite'], 1)
        self.assertEqual(item['first_vs_sum']['unresolved'], 1)
        self.assertAlmostEqual(item['cross'], -10/3)
        with self.assertRaises(ValueError):
            check.prior.budget(a, b, a-b, 1.e-7)

    def test_clockwise_loop_and_seams(self):
        rho = np.array(list(map(D, (1, 2, 3, 4))))
        p = np.array(list(map(D, (0, 3, 0, 0))))
        h = D('.125')
        values = force.measure(rho, p, h)
        self.assertEqual(values['circulation'][0], -1)
        check.base.square(rho, p, h, values)
        for axis in ('x', 'y'):
            key = 'accel_'+axis
            values[key][-1] += 1
            with self.assertRaises(ValueError):
                check.base.square(rho, p, h, values)
            values[key][-1] -= 1

    def test_orders_require_all_grids_and_resolved_rms(self):
        grids = [dict(n=n, stats={'sum': {k: dict(order=v) for k, v in check.ORDERS.items()}},
                      ratios=dict.fromkeys(check.ORDERS, 1/n), relative=dict.fromkeys(check.ORDERS, .02))
                 for n in check.avg.GRIDS]
        with self.assertRaises(ValueError):
            check.decision(grids[1:])
        self.assertTrue(check.decision(grids)['accel']['supported'])
        self.assertFalse(check.decision(grids)['accel']['prediction_close'])
        grids[1]['stats']['sum']['curl']['order'] = None
        grids[2]['ratios']['accel'] = 1.
        grids[2]['stats']['sum']['pressure']['order'] = 3.74
        for key in ('accel', 'curl', 'pressure'):
            self.assertFalse(check.decision(grids)[key]['supported'])

    def test_three_fields_and_signed_prediction(self):
        rho = np.array(list(map(D, (998, 999, 999, 998, 997, 998, 999, 999))))
        bias = np.array(list(map(D, (-1, -2, -5, -6, -3, -6, -5, -2))))
        h = check.avg.LENGTH/len(rho)
        source = dict(rho=rho, bias=bias, leading_bias=bias)
        saved = force.measure(rho, bias, h)
        saved.update({'leading_'+k: saved[k] for k in check.base.FLOORS})
        estimate = -bias*D('.75')
        grid, fields = check.mechanics(source, saved, estimate, (bias, estimate), {})
        for key in check.ORDERS:
            self.assertAlmostEqual(grid['relative'][key], 1/3)
            self.assertAlmostEqual(grid['ratios'][key], .25)
        self.assertEqual(grid['budget']['accel_x']['contributions']['opposite'], 8)
        self.assertTrue(np.all(fields['sum']['pressure'] == bias/4))
        saved['force_y'][-1] += 1
        with self.assertRaises(ValueError):
            check.mechanics(source, saved, estimate, (bias, estimate), {})

    def test_shifted_mean_and_estimator(self):
        # A change of energy zero shears both the coordinates and the Hessian.
        a, b, c = (D(1), D(2)), (D(3), D(-6)), (D(4), D(8))
        zero = op.Curvature(*([D(0)]*7))
        p = zero._replace(rr=D(-7), rt=D(2), tt=D(5))
        e = zero._replace(rr=D(1), rt=D(-1), tt=D(4))
        j = mid.Columns(*map(D, (2, 3, 0, 1)))
        raw = op.transform(a, j, p, e)
        offset = op.transform(check.shifted(a), j, p, e)
        self.assertNotEqual(raw.rj, offset.rj)
        x = op.estimate(raw, a, b, c, a, D(1))
        y = op.estimate(offset, *map(check.shifted, (a, b, c, a)), D(1))
        self.assertLess(abs(x.pressure-y.pressure), D('1e-18'))
        self.assertGreater(abs(x.mixed-y.mixed), 1)
