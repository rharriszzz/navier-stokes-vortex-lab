"""Check centered transport, signs, and the R326 pressure budget independently."""
import csv
from decimal import Decimal as D, localcontext
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from physics_first import water_averages as avg, water_transport as op
from physics_first import water_transport_check as check


class TransportTests(TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS
        self.means = np.array([(D(k+2), D(k*k-7)) for k in range(16)])

    def test_bound_inputs(self):
        check.inputs()
        with patch.dict(check.INPUTS, {'r325/phases.csv': 'changed'}):
            with self.assertRaisesRegex(ValueError, 'changed input'):
                check.inputs()

    def test_wrong_phase(self):
        with TemporaryDirectory() as root:
            path = Path(root)/'partial.csv'
            path.write_text('n,phase\n64,1\n')
            with self.assertRaisesRegex(ValueError, 'phase order'):
                check.read_reference(path)

    def test_wrong_shape(self):
        with self.assertRaises(ValueError):
            op.centered(self.means[:, 0])

    def test_full_square_including_seams(self):
        a = op.centered(self.means)
        check.audit_faces(a)
        n = len(a.mean)
        j, i = np.indices((n, n))
        index = (i+2*j) % n
        plane = a.mean[index]
        for axis, face, rate, speed in zip((1, 0), a[1:], a.rates(), avg.SPEEDS):
            right = (plane+np.roll(plane, -1, axis=axis))/2
            left = (plane+np.roll(plane, 1, axis=axis))/2
            np.testing.assert_array_equal(right, face[index])
            np.testing.assert_array_equal((left-right)*speed*n/avg.LENGTH, rate[index])

    def test_corrupt_seam(self):
        for axis in (1, 2):
            a = op.centered(self.means)
            a[axis][-1, 1] += D('.001')
            with self.assertRaises(ValueError):
                check.audit_faces(a)

    def test_constant(self):
        a = op.centered(np.tile(self.means[0], (16, 1)))
        self.assertFalse(np.any(a.rates()))

    def test_two_analytic_harmonics(self):
        errors = check.manufactured()
        self.assertEqual(len(errors), 6)
        self.assertLess(max(errors.values()), 1.e-12)

    def test_exact_cancellation(self):
        # p = J/R. Equal fractional changes of R and J leave p unchanged.
        a = np.array([[D(2), D(8)]])
        exact = np.array([[[D(1), D(2)]], [[D(-1), D(2)]]])
        centered = exact+np.array([a, a])
        fields = op.budget(a, exact, centered, D(0), D(1))
        self.assertEqual(fields['reference'][0], 2)
        self.assertEqual(fields['transport'][0], 0)
        self.assertEqual(fields['density'][0], -8)
        self.assertEqual(fields['energy'][0], 8)

    def test_change_of_datum_and_bad_budget(self):
        square = op.centered(self.means)
        rates = np.array(square.rates())
        exact = rates/3
        jets = D(2), D(7)
        fields = op.budget(square.mean, exact, rates, *jets)
        check.audit_budget(square, exact, jets, fields, fields['reference'])
        fields['centered_y'][2] += D('.001')
        with self.assertRaises(ValueError):
            check.audit_budget(square, exact, jets, fields, fields['reference'])

    def test_harmonic_orientation(self):
        modes = np.array([(D(2), D(4)), (D(3), D(-5))])
        means, rates = avg.harmonic_means(modes, 16)
        check.harmonic_checks(means, rates, modes)
        with self.assertRaises(ValueError):
            check.harmonic_checks(means, (-rates[0], rates[1]), modes)

    def test_signed_reflection_before_folding(self):
        means = self.means[[0, 1, 2, 3, 4, 3, 2, 1]]
        rates = np.array(op.centered(means).rates())
        self.assertNotEqual(rates[0, 1, 0], 0)
        indices, _ = check.reflection(means, *means.T, rates, rates)
        np.testing.assert_array_equal(indices, [0, 1, 2, 3, 4, 3, 2, 1])
        for bad in (1, 4, 7):
            broken = rates.copy()
            broken[1, bad, 1] += 1
            with self.assertRaises(ValueError):
                check.reflection(means, *means.T, rates, broken)

    def test_leading_factors(self):
        small = op.leading(np.full(8, D(1)), np.full(8, D(0)))
        large = op.leading(np.full(16, D(1)), np.full(16, D(0)))
        x, y = small['transport_x'][0], small['transport_y'][0]
        self.assertLess(x, 0)
        self.assertLess(abs(y-4*x), D('1e-48'))
        self.assertLess(abs(x-4*large['transport_x'][0]), D('1e-48'))

    def test_third_derivative_of_water(self):
        eos = check.Helmholtz()
        _, datum, _ = check.liquid_point(eos, avg.AMBIENT)
        z, delta = D('.125'), D('1e-5')
        def state(q):
            t = avg.AMBIENT+2*avg.cosine(z+q*delta)
            return np.array(avg.liquid(eos, t, datum))
        a = state(0)
        pr, pe, _ = avg.jet(eos, a[0], avg.AMBIENT+2*avg.cosine(z))
        third = (state(2)-2*state(1)+2*state(-1)-state(-2))/(2*(2*avg.PI*delta)**3)
        oracle = avg.pressure_rate(a, third, pr, pe)
        self.assertLess(abs(op.third_pressure(eos, z, a[0])/oracle-1), D('1e-7'))

    def test_sign_floor(self):
        f = check.RATE_FLOOR
        a, b = np.array([1., -f, 2., 4.]), np.array([f, -1., -2., 2.])
        self.assertEqual(check.alignment(a, b), dict(same=1, opposite=[2], unresolved=[0, 1]))

    def test_destructive_interference(self):
        a = np.array([-1., 0., 1.])
        fields = dict(reference=2*a, transport=-a, centered=a, transport_x=-.5*a,
                      transport_y=-.5*a, leading_transport=-a)
        fields.update({k+'_gap': 0*a for k in list(fields)})
        result = check.describe(fields, {})
        self.assertEqual(result['projected_shares'], dict(reference=2, transport=-1))
        self.assertLess(result['twice_mean_product'], 0)

    def test_nonfinite(self):
        with self.assertRaisesRegex(ValueError, 'nonfinite'):
            check.describe(dict(reference=np.array([np.nan])), {})


class ArchiveTests(TestCase):
    @classmethod
    def setUpClass(cls):
        path = check.ROOT/'r326'
        with (path/'phases.csv').open() as stream:
            cls.rows = list(csv.DictReader(stream))
        cls.report = json.loads((path/'controls.json').read_text())['grids']
        cls.ref = check.read_reference(check.ROOT/'r325/phases.csv')

    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS

    def test_rate_inventory(self):
        self.assertEqual([r['n'] for r in self.report], list(avg.GRIDS))
        self.assertEqual(len(self.rows), sum(avg.GRIDS))
        for n in avg.GRIDS:
            ref = self.ref[n]
            rows = [row for row in self.rows if int(row['n']) == n]
            self.assertEqual([int(row['phase']) for row in rows], list(range(n)))
            for k, row in enumerate(rows):
                self.assertLess(abs(D(row['reference'])-ref['rate'][k]), D('1e-18'))
                for name in ('rho', 'I'):
                    for m, axis in ((1, 'x'), (2, 'y')):
                        left, right = ref[name][k-m], ref[name][(k+m) % n]
                        flux = (left-right)*n/(32*m*avg.LENGTH)
                        self.assertLess(abs(D(row[name+'_rate_'+axis])-flux), D('1e-18'))

    def test_pressure_sums(self):
        for item in self.rows:
            row = {k: D(v) for k, v in item.items()}
            for key in ('transport', 'reference', 'centered'):
                self.assertLess(abs(row[key]-row[key+'_x']-row[key+'_y']), D('1e-18'))
                self.assertLess(abs(row[key]-row['leading_'+key]-row[key+'_gap']), D('1e-18'))
            self.assertLess(abs(row['centered']-row['reference']-row['transport']), D('1e-18'))
            self.assertLess(abs(row['transport']-row['density']-row['energy']), D('1e-18'))

    def test_one_pressure_differential(self):
        for item in self.rows:
            saved = self.ref[int(item['n'])]
            k = int(item['phase'])
            a, b = D(item['p_R']), D(item['p_J'])
            exact = (a*saved['rho_rate'][k]+b*saved['I_rate'][k])/2
            for axis in ('_x', '_y'):
                centered = a*D(item['rho_rate'+axis])+b*D(item['I_rate'+axis])
                self.assertLess(abs(exact-D(item['reference'+axis])), D('1e-18'))
                self.assertLess(abs(centered-D(item['centered'+axis])), D('1e-18'))
                self.assertLess(abs(centered-exact-D(item['transport'+axis])), D('1e-18'))

    def test_stats_and_signs(self):
        for grid in self.report:
            data = [r for r in self.rows if int(r['n']) == grid['n']]
            for name, stats in grid['stats'].items():
                a = np.array([float(r[name]) for r in data])
                self.assertEqual((stats['minimum'], stats['maximum']), (min(a), max(a)))
                self.assertAlmostEqual(stats['rms'], np.linalg.norm(a)/np.sqrt(len(a)), places=9)
                self.assertEqual(stats['unresolved'], int(sum(abs(a) <= check.RATE_FLOOR)))
            opposite = [i for i, row in enumerate(data)
                        if min(abs(float(row[k])) for k in ('reference', 'transport')) > check.RATE_FLOOR
                        and float(row['reference'])*float(row['transport']) < 0]
            self.assertEqual(grid['signs']['reference_transport']['opposite'], opposite)

    def test_cross_term(self):
        for grid in self.report:
            a = grid['stats']
            total = a['reference']['rms']**2+a['transport']['rms']**2+grid['twice_mean_product']
            self.assertAlmostEqual(total/a['centered']['rms']**2, 1.)
            self.assertAlmostEqual(sum(grid['projected_shares'].values()), 1.)
