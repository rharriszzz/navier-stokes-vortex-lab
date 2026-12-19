"""R337 preflight on polynomials, harmonics and isolated manufactured data."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from physics_first import water_fourth as op, water_fourth_check as check
from physics_first import water_fourth_moments as isolated
from physics_first.water_covariance import Hessian
from physics_first.water_averages import PI, LENGTH, SPEEDS, cosine, sine, spectrum


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS

    def test_bound_inputs(self):
        check.inputs()

    def test_stages(self):
        with TemporaryDirectory() as name:
            out = Path(name)
            with self.assertRaises(FileExistsError):
                check.generate(out, 'moments')
            with self.assertRaises(FileNotFoundError):
                check.generate(out, '64')
            (out/'controls.json').write_text(json.dumps(dict(moments={}, grids=[])))
            with self.assertRaises(ValueError):
                check.generate(out, '64')

    def test_stencil_moments(self):
        h, w = F(2, 7), F(-5, 3)
        line = np.array([k*h for k in range(-4, 5)])
        for degree in range(6):
            q = line**degree
            result = op.direct(q, w, h, 0)
            cut = op.face(q, 0)
            np.testing.assert_array_equal(result, w*(np.roll(cut, 1)-cut)/h)
            expected = -w if degree == 1 else 4*w*h**4 if degree == 5 else F(0)
            self.assertEqual(result[4], expected)

    def test_impulse_at_both_seams(self):
        q = np.full((7, 11), F(0))
        q[0, 0] = F(12)
        for axis in (0, 1):
            x = op.face(q, axis).swapaxes(0, axis)[:, 0]
            self.assertEqual(list(x[[-2, -1, 0, 1]]), [-1, 7, 7, -1])
            self.assertEqual(x.sum(), 12)

    def test_invalid_stencil(self):
        with self.assertRaises(ValueError):
            op.wave(np.ones((16, 3)))
        with self.assertRaises(ValueError):
            op.direct(np.ones(9), 1, 0, 0)
        with self.assertRaises(ValueError):
            op.face(np.ones(9), 0, 2)
        with self.assertRaises(ValueError):
            op.predictions(5, None, np.ones(32), np.ones(32))

    def test_uniform_wave(self):
        q = np.array([[D('998.02'), D('-2.3e6')]]*32)
        cuts = op.wave(q)
        for cut in cuts[1:]:
            np.testing.assert_array_equal(cut, q)
        for rate in cuts.rates():
            self.assertFalse(np.any(rate))

    def test_mixed_frequency_response(self):
        n = 32
        half = np.array([[3+cosine(D(k)/n), 7-2*cosine(D(3*k)/n)] for k in range(n//2+1)])
        modes = spectrum(half)
        means, _ = check.avg.harmonic_means(modes, n)
        rates, errors = check.transport(means, modes)
        self.assertLess(max(errors.values()), 1.e-12)
        for i, w in enumerate(SPEEDS):
            for j, (m, amp) in enumerate(((1, 1), (3, -2))):
                z = D(m*(i+1))/n
                symbol = sine(z)*(4-cosine(z))/3
                expected = w*n/LENGTH*amp*symbol*check.avg.box_factor(D(m)/n)
                self.assertLess(abs(rates[i, n//4, j]-expected*sine(D(m)/4)), D('1e-40'))
        with self.assertRaises(ValueError):
            check.transport(means, -modes)

    def test_exact_curved_isobar_coefficient(self):
        # p = J - R² with R = 2 + cos(theta). Expand the two sinc filters
        # and the squared centered slopes directly in the second harmonic.
        n = 32
        r = np.array([2+cosine(D(k)/n) for k in range(n//2+1)])
        q = np.column_stack((r, r*r))
        c = np.column_stack((-2*r, r*0+1))
        h = [Hessian(D(-2), D(0), D(0))]*len(q)
        fifth, change, residual = op.point_expansion(q, c, h)
        self.assertLess(abs(residual).max(), D('1e-40'))
        a, b = D(5)/24, D(91)/5760
        # Direct adjusted cos(2 theta) coefficient:
        # [B(2t)-B(t)^2]/2 + B(t)^2 [sin²(t)+sin²(2t)]/24.
        derivative = -2*((14*b-a*a)/2-(D(17)/3+10*a)/24)
        for k in range(n):
            self.assertLess(abs(change[k]-derivative*sine(D(2*k)/n)), D('1e-40'))
            self.assertLess(abs(fifth[k, 0]+sine(D(k)/n)), D('1e-40'))
        scalar, pressure, exact = op.predictions(n, c, fifth, change)
        self.assertLess(abs(scalar[1]-16*scalar[0]).max(), D('1e-40'))
        self.assertLess(abs(pressure[1]-16*pressure[0]).max(), D('1e-40'))
        self.assertLess(scalar[0, n//4, 0], 0)
        self.assertLess(exact[n//8], 0)

    def test_moments_cubic_manufactured(self):
        data = isolated.states.polynomial(3)
        a, w = isolated.cases.pattern(data, (F(1), F(1, 2)), 'horizontal')
        field = isolated.translate(a, w, isolated.P0, F(1))
        isolated.audit(a, field, (data.rho[2], data.s[2]), w, F(1))
        result = isolated.moments.measure(a.rho, field, F(4), w, F(1))
        self.assertEqual(result.first_rate, (F(-5), F(-5, 2)))
        self.assertEqual(result.torque, 0)
        self.assertEqual(result.cross, (F(-5, 2),)*2)
        self.assertTrue(np.any(field.mass.x != field.stored.x))
        self.assertTrue(np.any(field.dk != F(5, 8)*field.dr))

    def test_constant_work_and_uniform_speed(self):
        data = isolated.states.polynomial(2)
        a, w = isolated.cases.pattern(data, (F(1, 3), F(-1)), 'single')
        field = isolated.translate(a, w, isolated.P0, F(1))
        outside = data.rho[2], data.s[2]
        isolated.audit(a, field, outside, w, F(1))
        for column in (field.total.x, field.dm.y, field.internal.x, field.kinetic.y):
            column[6, 7] += 1
            with self.assertRaises(ValueError):
                isolated.audit(a, field, outside, w, F(1))
            column[6, 7] -= 1

    def test_shapes_and_sign_floors(self):
        x = np.array([D('1e-7'), -D('1e-6')])
        self.assertEqual(check.mid.comparison(x, -x, check.floor('added_rho_x'))['opposite'], 2)
        self.assertEqual(check.mid.comparison(x, -x, check.floor('added_x_full'))['unresolved'], 2)
        self.assertEqual(check.floor('leading_added_J_y'), 1.e-5)
        self.assertEqual(check.floor('added_total'), 1.e-5)

    def test_decision_and_unresolved_orders(self):
        grids = [dict(n=n, stats={k: dict(order=v) for k, v in check.TARGETS.items()},
                      relative=dict(added_full=.005), transport_over_averaging=dict(full=.1, adjusted=7))
                 for n in check.avg.GRIDS]
        with self.assertRaises(ValueError):
            check.decision(grids[::-1])
        decision = check.decision(grids)
        self.assertTrue(decision['same_fourth_order'])
        self.assertEqual(decision['larger_rms']['adjusted'], ['transport']*3)
        self.assertEqual(decision['larger_rms']['full'], ['averaging']*3)
        grids[1]['stats']['added_adjusted']['order'] = None
        grids[-1]['relative']['added_full'] = .01
        self.assertFalse(check.decision(grids)['same_fourth_order'])
        self.assertFalse(check.decision(grids)['close']['added_full'])
