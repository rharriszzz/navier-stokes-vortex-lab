"""Preflight R334 with polynomials, uniform water and individual liquid states."""
from decimal import Decimal as D, localcontext
import unittest

import numpy as np

from physics_first import water_gauss as op, water_gauss_check as check
from physics_first import water_attribution as one, water_force as force
from physics_first.water_isobar import AMBIENT
from physics_first.water_midpoint import Columns


class GaussTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS

    def test_input_chain(self):
        check.inputs()

    def test_exact_moments_and_first_miss(self):
        left, right = op.nodes()
        self.assertTrue(0 < left < D('.5') < right < 1)
        self.assertEqual(left+right, 1)
        for k in range(5):
            observed = (left**k+right**k)/2-D(1)/(k+1)
            expected = -D(1)/180 if k == 4 else D(0)
            self.assertLess(abs(observed-expected), D('1e-53'))

    def test_polynomials_on_curved_path(self):
        audit = check.manufactured()
        self.assertEqual(len(audit), 16)
        self.assertLess(max(audit.values()), check.BALANCE)

    def test_differential_uses_whole_segment(self):
        j = Columns(*map(D, (7, 11, 2, 4)))
        a, b = D('-.25'), D('-1.5')
        for s in op.nodes():
            x = op.sample(check.Polynomial(5), D(998), D(0), j, a, b, s, check.reference.STEP)
            u = s*a
            self.assertEqual(x.rho, 998+u)
            self.assertLess(abs(x.differential-a*(7+11*(1-u)+5*u**4)), D('1e-18'))
            self.assertNotEqual(x.differential, x.slopes.pressure(s*a, s*b))
            self.assertNotEqual(x.bias, x.differential)

    def test_interior_only(self):
        for s in (-1, 0, 1, 2):
            with self.assertRaises(ValueError):
                op.sample(None, D(998), D(0), None, D(1), D(1), D(s), check.reference.STEP)

    def test_series_nonlinear_energy(self):
        # e = y+y²/2, p = y, b = 1 gives y = sqrt(1+2ε)−1.
        p = {(0, 1): D(1)}
        e = {(0, 1): D(1), (0, 2): D('.5')}
        self.assertEqual(op.leading(p, e, D(0), D(1)), (-D(1)/8, -D(7)/288))

    def test_series_mixed_and_signed(self):
        # e = 2x+4y+2x², b = 6a, p = 3xy²+5x⁵. y = x−x²/2.
        p = {(1, 2): D(3), (5, 0): D(5)}
        e = {(1, 0): D(2), (0, 1): D(4), (2, 0): D(2)}
        for a in (D(1), D(-1), D('0.25')):
            self.assertEqual(op.leading(p, e, a, 6*a), (-3*a**3/4, -23*a**5/144))

    def test_ambient_series_vs_analytic(self):
        args, _ = check.reference.setup()
        eos, r0, ambient = args[0], args[3], args[5]
        p, e = op.ambient_series(eos, r0)
        for f in (p, e):
            self.assertEqual(set(f), {(i, j) for i in range(6) for j in range(6-i)})
        for i, a in enumerate((D('-.1'), D('.1'))):
            b = D(2200)*(1-2*i)
            c, f = op.leading(p, e, a, b)
            self.assertLess(abs(c-one.cubic(ambient, *one.ambient_terms(eos, r0), a, b).quadrature),
                            D('1e-12'))
            self.assertNotEqual(f, 0)

    def test_uniform(self):
        args, _ = check.reference.setup()
        self.assertLess(check.uniform(args)['zero'], check.BALANCE)

    def test_liquid_nodes_and_shift(self):
        args, _ = check.reference.setup()
        eos, _, _, r0, e0, j, _ = args
        a, b = D('-.1'), D(2200)
        f, t, _ = check.avg.invert(eos, (r0+a, (r0+a)*b), e0, AMBIENT)
        audit = {}
        g, repeat, nodes = check.recover(args, a, b, f, t, audit)
        self.assertLess(abs(g-repeat), D('1e-12'))
        self.assertLess(nodes[0].temp, nodes[1].temp)
        self.assertLess(nodes[1].temp, t)
        for key, x in zip(check.LABELS, nodes, strict=True):
            self.assertLess(audit[key]['native'], 1.e-5)
            self.assertLess(audit[key]['integral'], .003)
            _, shifted, _ = check.avg.invert(eos, (x.rho, x.rho*(x.s*b+65536)),
                                             e0-65536, AMBIENT+j.temperature(x.s*a, x.s*b))
            self.assertLess(abs(x.temp-shifted), D('1e-18'))

    def test_wrong_endpoint_refused(self):
        args, _ = check.reference.setup()
        with self.assertRaises(ValueError):
            check.recover(args, D(0), D(0), D('-.01'), AMBIENT, {})

    def test_nonliquid_refused(self):
        args, _ = check.reference.setup()
        with self.assertRaises(ValueError):
            check.recover(args, D(-10), D(0), D(0), AMBIENT, {})

    def test_budget_and_floor(self):
        a = np.array(list(map(D, (1, -1, 1, 0))))
        b = np.array(list(map(D, (-2, -1, 1, 0))))
        result = check.budget(a, b, a+b, 1.e-7)
        self.assertEqual(result['first_vs_sum'], dict(same=2, opposite=1, unresolved=1))
        self.assertEqual(result['cross'], 0.)
        with self.assertRaises(ValueError):
            check.budget(a, b, a+b+D('1e-17'), 1.e-7)

    def test_mechanics_with_seam_corruption(self):
        rho = np.array([D(998)+D(k)/10 for k in (2, 1, 0, -1, -2, -1, 0, 1)])
        p = rho-998
        dx = check.avg.LENGTH/8
        saved = force.measure(rho, p, dx)
        perturbation = dict(pressure=-2*p, **force.measure(rho, -2*p, dx))
        old = {'quadrature_'+k: v for k, v in perturbation.items()}
        old['H'] = -p
        modes = np.array([[D(998), D(0)], [D('.2'), D(0)]])
        args = dict(rho=rho, bias=p), saved, old, p, (-p, p), modes, {}
        grid, _ = check.mechanics(*args)
        self.assertTrue(grid['comparison']['two']['below'])
        self.assertFalse(grid['comparison']['one']['below'])
        self.assertEqual(grid['budget']['H+change']['accel_x']['first_vs_sum']['opposite'], 8)
        saved['accel_y'][-1] += D('1e-12')
        with self.assertRaises(ValueError):
            check.mechanics(*args)

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            check.generate(check.ROOT)
