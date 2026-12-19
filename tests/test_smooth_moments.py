"""R324. Check the reference, finite budgets and reported refinement independently."""
import gzip
import json
import unittest
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from unittest.mock import patch

import numpy as np

from physics_first import smooth_isobar as ref, smooth_moments as grid
from physics_first import smooth_moments_check as study
from physics_first.isobar_pair import assemble
from physics_first.smooth_isobar import DEN, I, P0, ROOT, Sample, midpoint
from physics_first.water_translation import Isobar


class Reference(unittest.TestCase):
    def test_inputs(self):
        ref.inputs()
        with patch.dict(ref.INPUTS, {'r324/PLAN.md': 'wrong'}):
            with self.assertRaisesRegex(ValueError, 'changed input'):
                ref.inputs()

    def test_temperature(self):
        self.assertEqual(midpoint(ref.temperature(0)), D('291.15'))
        self.assertEqual(midpoint(ref.temperature(DEN)), D('295.15'))
        mid = ref.temperature(DEN//2)
        self.assertLessEqual(mid.lo, ref.HOT-4*D(-1).exp())
        self.assertGreaterEqual(mid.hi, ref.HOT-4*D(-1).exp())
        with self.assertRaises(ValueError):
            ref.temperature(-1)

    def test_locations(self):
        for n in ref.GRIDS:
            a = ref.labels(n, 'ellipse')
            np.testing.assert_array_equal(a.T, ref.labels(n, 'exchange'))
            self.assertEqual(a[n//2, n//2], 0)
            self.assertEqual(a[n//2+n//8, n//2], DEN)
            self.assertEqual(a[n//2, n//2+n//4], DEN)
            if n > min(ref.GRIDS):
                np.testing.assert_array_equal(a[::2, ::2], ref.labels(n//2, 'ellipse'))
        with self.assertRaises(ValueError):
            ref.labels(18, 'ellipse')

    def test_implicit_third_derivative(self):
        # f = r*T - T² gives p = r²*T and G = p²/r³ along any isobar.
        r, t = D(2), D(3)
        f = {(i, j): D(0) for i in range(5) for j in range(5-i)}
        f.update({(1, 0): t, (1, 1): D(1), (0, 2): D(-2)})
        self.assertEqual(ref.curve(r, t, f),
                         (-2*t/r, 6*t/r**2, 12*t*t/r, -60*t*t/r**2))

    def test_ambient_root(self):
        with localcontext() as ctx:
            ctx.prec = ref.DIGITS
            r, f = ref.root_box(ref.Helmholtz(), I(ref.AMBIENT))
            self.assertLess(r.hi-r.lo, D('1e-40'))
            self.assertAlmostEqual(float(r.lo), 998.20715046794, places=10)
            p = r*r*f[1, 0]
            self.assertTrue(p.lo <= P0 <= p.hi)

    def test_cubic_interval(self):
        def cubic(x):
            return Sample(I(x), I(x**3), I(3*x**2), I(1), I(1))
        for left, right in ((1, 2), (2, 1)):
            bound = grid.bound_shift(cubic(left), cubic(right))
            self.assertTrue(bound.lo <= D(1)/18 <= bound.hi)

    def test_unknown_sign(self):
        a = Sample(I(1), I(0), I(1, 3), I(1), I(1))
        b = a._replace(rho=I(2))
        box = grid.bound_shift(a, b)
        self.assertTrue(box.lo <= D('-.5') < 0 < D('.5') <= box.hi)
        self.assertIsNone(study.order(1, 1, 1, 0))
        self.assertIsNone(study.order(2, 0, -1, 2))
        self.assertEqual(study.order(-4, 0, -1, 0)['order'], 2)

    def test_reject_bad_quadrature(self):
        with self.assertRaisesRegex(ValueError, 'radial integral'):
            ref.check_quadrature([dict(coefficient=1., by_parts=1.001, mass_per_ab=1.)])


class Balances(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = gzip.decompress((ROOT/'r324/reference.json.gz').read_bytes())
        if sha256(raw).hexdigest() != study.REFERENCE:
            raise ValueError('archived reference')
        cls.data = json.loads(raw)
        cls.report = json.loads((ROOT/'r324/controls.json').read_text())
        with localcontext() as ctx:
            ctx.prec = ref.DIGITS
            cls.table = grid.Table(cls.data['table'])
            cls.keys = ref.labels(24, 'ellipse')
            cls.exterior = cls.table.values[:, DEN]
            cls.states = Isobar(*(c[cls.keys] for c in cls.table.values))
            cls.speeds = (grid.W(1)/16, grid.W(1)/32)
            cls.h = grid.W('.004')
            cuts = [cls.table.cuts(cls.keys, j) for j in range(2)]
            cls.field = grid.coupled(cls.states, cls.speeds, cls.h, cuts)

    def audit(self, field):
        return grid.audit(self.states, field, self.exterior, self.speeds, self.h, True)

    def test_local(self):
        result = self.audit(self.field)
        self.assertLess(result['pressure_peak'], 1.e-5)
        self.assertLess(result['acceleration'], 1.e-13)

    def test_original_rational_assembly(self):
        # Check the full unrounded R322 path independently on a small block.
        ids = self.keys[10:15, 10:15]
        with localcontext() as ctx:
            ctx.prec = ref.DIGITS
            a = Isobar(*(c[ids] for c in self.table.values))
            y = grid.coupled(a, self.speeds, self.h, [self.table.cuts(ids, j) for j in range(2)])
            points = [self.table.points[k] for k in ids.flat]
            r, g, q = (np.array(c).reshape(ids.shape) for c in zip(*points))
            s = g/r
            pe = np.array([F(midpoint(self.table.exact[k].pe)) for k in ids.flat]).reshape(ids.shape)
            exact = assemble(Isobar(r, s, (s-q)*pe/r, pe, q), (F(1, 16), F(1, 32)), P0, F(1, 250))
            for x, z in zip(grid.arrays(y), grid.arrays(exact), strict=True):
                np.testing.assert_allclose(x, z.astype(float), rtol=1.e-12, atol=1.e-7)

    def test_bad_margin(self):
        mass = self.field.mass.x.copy()
        mass[1, 1] += 1
        with self.assertRaisesRegex(ValueError, 'margin'):
            self.audit(self.field._replace(mass=self.field.mass._replace(x=mass)))

    def test_corrupt_momentum(self):
        m = self.field.dm.y.copy()
        m[10, 10:12] += [1, -1]
        with self.assertRaisesRegex(ValueError, 'acceleration'):
            self.audit(self.field._replace(dm=self.field.dm._replace(y=m)))

    def test_corrupt_pressure(self):
        p = self.field.dp.copy()
        p[9:11, 10] += [1, -1]
        with self.assertRaisesRegex(ValueError, 'pressure differential'):
            self.audit(self.field._replace(dp=p))

    def test_invisible_kinetic_circulation(self):
        k = grid.Edges(*(f.copy() for f in self.field.kinetic))
        k.x[11:13, 11] += [1, -1]
        k.y[11, 11:13] += [-1, 1]
        with self.assertRaisesRegex(ValueError, 'kinetic cut'):
            self.audit(self.field._replace(kinetic=k))

    def test_bad_cross_sum(self):
        f = self.field.momentum[1].x.copy()
        f[10, 10] += 1
        wrong = (self.field.momentum[0], self.field.momentum[1]._replace(x=f))
        with self.assertRaisesRegex(ValueError, 'cross cuts'):
            grid.moments(self.states, self.field._replace(momentum=wrong),
                         self.exterior[0], self.speeds, self.h)

    def test_all_shapes(self):
        self.assertEqual(len(self.report['rows']), 12)
        for row in self.report['rows']:
            self.assertLess(abs(row['centered']['torque']), grid.TORQUE_LIMIT)
            self.assertLess(row['coupled']['checks']['pressure_peak'], 1.e-5)
            self.assertGreater(row['centered']['checks']['pressure_peak'], 1)
            if row['shape'] == 'circle':
                self.assertIsNone(row['relative_gap'][2])
                self.assertLess(abs(row['coupled']['torque']), grid.TORQUE_LIMIT)
                self.assertAlmostEqual(*row['coupled']['relative'], places=13)
            else:
                sign = 1 if row['shape'] == 'exchange' else -1
                self.assertGreater(row['coupled']['torque']*sign, row['bounds']['integrated'][2])

    def test_separate_intercept_sum(self):
        # Independent geometry and temperature tail. Use the actual samples
        # down to 10^-18 K instead of rounding at the grid's 10^-15 K.
        with localcontext() as ctx:
            ctx.prec = 70
            states = {}
            for key, entry in self.data['table'].items():
                states[int(key)] = tuple((D(x)+D(y))/2 for x, y in entry[:3])

            @lru_cache(None)
            def shift(i, j):
                if i == j:
                    return D(0)
                r, g, q = states[i]
                s, h, t = states[j]
                return ((g-q*r)-(h-t*s))/(t-q)-(r+s)/2

            for row in self.report['rows']:
                n = row['intervals']
                h = D('.096')/n
                ax, ay = study.SHAPES[row['shape']]
                u, v = map(D, row['speeds'])

                def key(i, j):
                    z = (96*i*(48//ax)//n)**2+(96*j*(48//ay)//n)**2
                    if z >= 2304 or 4*(-D(z)/(2304-z)).exp() < D('1e-18'):
                        return 2304
                    return z

                mass = sx = sy = D(0)
                for i in range(-n//4, n//4+1):
                    for j in range(-n//4, n//4+1):
                        k = key(i, j)
                        mass += states[k][0]-states[2304][0]
                        sx += shift(k, key(i+1, j))
                        sy += shift(k, key(i, j+1))
                result = row['coupled']
                self.assertLess(abs(float(mass*h*h)-result['excess_mass']), 1.e-17)
                for x, y in zip((sx*u*h*h, sy*v*h*h), result['error']):
                    self.assertLess(abs(float(x)-y), 1.e-19)
                self.assertLess(abs(float((sx-sy)*u*v*h*h)-result['torque']), 1.e-20)


if __name__ == '__main__':
    unittest.main()
