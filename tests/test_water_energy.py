"""Independent flux, pressure and archive checks for R327."""
import csv
from decimal import Decimal as D, localcontext
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from physics_first import water_averages as avg, water_transport as volume
from physics_first import water_energy as op, water_energy_check as check


class EnergyTests(TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS
        self.means = np.array([(D(k+2), D(k*k-7)) for k in range(16)])

    def test_input_digests(self):
        check.inputs()
        with patch.dict(check.INPUTS, {'r326/phases.csv': 'changed'}):
            with self.assertRaisesRegex(ValueError, 'changed input'):
                check.inputs()

    def test_incomplete_baseline(self):
        with TemporaryDirectory() as root:
            path = Path(root)/'rates.csv'
            path.write_text('n,phase\n64,0\n')
            with self.assertRaisesRegex(ValueError, 'phase order'):
                check.read_baseline(path)

    def test_invalid_density_or_shape(self):
        for bad in (self.means[:, 0], self.means[:, :1], -self.means, self.means*0):
            with self.assertRaises(ValueError):
                op.specific(bad)

    def test_two_unequal_states(self):
        pair = np.array([(D(2), D(6)), (D(4), D(4))]*3)
        a = op.specific(pair)
        self.assertEqual(tuple(a.right[0]), (3, 6))
        self.assertEqual(tuple(a.right[1]), (3, 6))
        self.assertEqual(tuple(a.top[0]), (2, 6))
        self.assertEqual(a.right[0, 1]-volume.centered(pair).right[0, 1], 1)

    def test_full_square_both_periodic_seams(self):
        n = len(self.means)
        j, i = np.indices((n, n))
        index = (i+2*j) % n
        r, energy = self.means.T
        square = op.specific(self.means)
        for axis, speed, rate in zip((1, 0), avg.SPEEDS, square.rates()):
            # Build each face once on the full plane using the expanded product.
            left = index
            right = np.roll(left, -1, axis=axis)
            mass = speed*(r[left]+r[right])/2
            cross = r[right]*energy[left]/r[left]+r[left]*energy[right]/r[right]
            power = speed*(energy[left]+energy[right]+cross)/4
            for flux, value in zip((mass, power), rate.T):
                check.gap((np.roll(flux, 1, axis=axis)-flux)*n/avg.LENGTH, value[index], 1.e-40)

    def test_bad_wrap_receipt(self):
        base = volume.centered(self.means)
        for axis, k in ((1, -1), (2, -1), (2, -2)):
            carried = op.specific(self.means)
            carried[axis][k, 1] += D('.001')
            with self.assertRaises(ValueError):
                check.audit_faces(base, carried)

    def test_uniform(self):
        uniform = np.tile(self.means[0], (8, 1))
        self.assertFalse(np.any(op.specific(uniform).rates()))

    def test_constant_shifted_specific_energy(self):
        self.means[:, 1] = -7*self.means[:, 0]
        self.assertFalse(np.any(np.array(op.specific(self.means).rates())
                                -np.array(volume.centered(self.means).rates())))

    def test_analytic_means(self):
        checks = check.manufactured()
        self.assertEqual(len(checks), 8)
        self.assertLess(max(checks.values()), 1.e-12)

    def test_affine_intercept_breaks_pressure_balance(self):
        # J = 3R + 5, p = J - 3R. Volume transports the constant exactly.
        r = self.means[:, 0]
        self.means[:, 1] = 3*r+5
        plain, carried = volume.centered(self.means), op.specific(self.means)
        delta = np.array(carried.rates())-np.array(plain.rates())
        for m, w in enumerate(avg.SPEEDS, 1):
            other = np.roll(r, -m)
            defect = 5*w*(other-r)**2/(4*r*other)
            expected = (np.roll(defect, m)-defect)*len(r)/avg.LENGTH
            self.assertGreater(max(abs(expected)), 1)
            check.gap(delta[m-1, :, 1], expected, 1.e-40)

    def test_pressure_budget_reversal_and_shift(self):
        a = op.specific(self.means)
        rates = np.array(a.rates())
        exact = rates/3
        fields = op.errors(self.means, exact, rates, D(2), D(7))
        check.audit_errors(a, exact, D(2), D(7), fields, op.specific)
        fields['pressure'][1, 2] += 1
        with self.assertRaises(ValueError):
            check.audit_errors(a, exact, D(2), D(7), fields, op.specific)

    def test_independent_quotient(self):
        # At R = 2 and J = 6, errors (1,5) give a specific error of 1.
        pair = np.array([[D(2), D(6)]])
        e = np.array([[[D(1), D(5)]], [[D(-1), D(-5)]]])
        fields = op.errors(pair, e*0, e, -3, 1)
        np.testing.assert_array_equal(fields['per_kg'][:, 0], [1, -1])
        np.testing.assert_array_equal(fields['pressure'][:, 0], [2, -2])

    def test_leading_change_sign_and_scale(self):
        # r=3+cos, s=2-cos gives (r' s')' = -sin(2θ). Use θ = π/4.
        small, large = (op.leading(n, np.array([[D(1), D(2)]]), np.array([D(-1)]),
                                   D(-4), D(2)) for n in (64, 128))
        self.assertLess(small['change_power'][0, 0], 0)
        self.assertLess(small['volume_power'][0, 0], 0)
        check.gap(small['change_power']*2, small['change_pressure'], 1.e-40)
        check.gap(small['volume_pressure'], 0, 1.e-40)
        for key in small:
            check.gap(small[key][1], 4*small[key][0], 1.e-40)
            check.gap(small[key], 4*large[key], 1.e-40)

    def test_change_matches_independent_smooth_wave(self):
        # For r=3+cos θ, s=2−cos θ the exact jump product is −(Δ cos θ)².
        # Its rate difference at θ=π/4 is −w sin²(α/2) sin α / h.
        for n in (32, 64):
            wave = np.array([avg.cosine(D(k)/n) for k in range(n)])
            pair = np.column_stack((3+wave, (3+wave)*(2-wave)))
            change = np.array(op.specific(pair).rates())-np.array(volume.centered(pair).rates())
            for m, w in enumerate(avg.SPEEDS, 1):
                expected = -w*avg.sine(D(m)/(2*n))**2*avg.sine(D(m)/n)*n/avg.LENGTH
                check.gap(change[m-1, n//8, 1], expected, 1.e-40)

    def test_bad_density_flux(self):
        a = op.specific(self.means)
        a.right[:, 0] += 1  # Constant flux error is invisible to a divergence.
        with self.assertRaises(ValueError):
            check.audit_faces(volume.centered(self.means), a)

    def test_pressure_can_improve_while_energy_worsens(self):
        a = np.array([D(1), D(-1)])
        self.assertEqual(op.cancellation(-10*a, 7*a, 8*a),
                         dict(energy=15, cross=-20, total=-5))

    def test_local_sign_and_size_floors(self):
        f = check.RATE_FLOOR
        rows = check.comparison(np.array([f, 2., 1., 2.]), np.array([0., -1., 2., 2.]), f)
        self.assertEqual(rows, dict(smaller=1, larger=1, tied=2, same=2, opposite=1, unresolved=1))

    def test_nonfinite(self):
        with self.assertRaisesRegex(ValueError, 'nonfinite'):
            check.describe(dict(volume_power=np.array([np.inf])), {})


class ArchiveTests(TestCase):
    @classmethod
    def setUpClass(cls):
        path = check.ROOT/'r327'
        with (path/'phases.csv').open() as stream:
            cls.rows = list(csv.DictReader(stream))
        cls.results = json.loads((path/'controls.json').read_text())['grids']
        cls.ref = check.baseline.read_reference(check.ROOT/'r325/phases.csv')
        cls.saved = check.read_baseline(check.ROOT/'r326/phases.csv')

    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS

    def test_archive_faces_and_signed_rates(self):
        self.assertEqual([(int(x['n']), int(x['phase'])) for x in self.rows],
                         [(n, k) for n in avg.GRIDS for k in range(n)])
        for row in self.rows:
            k, n = int(row['phase']), int(row['n'])
            r, energy = self.ref[n]['rho'], self.ref[n]['I']
            base = self.saved[n]
            for axis, step, w in (('_x', 1, D(1)/16), ('_y', 2, D(1)/32)):
                def flux(i, j):
                    return w*(r[i]+r[j])*(energy[i]/r[i]+energy[j]/r[j])/4
                back, ahead = k-step, (k+step) % n
                added = flux(k, ahead)-w*(energy[k]+energy[ahead])/2
                power = (flux(back, k)-flux(k, ahead))*n/avg.LENGTH
                err = power-self.ref[n]['I_rate'][k]/2
                dr = base['rho_rate'+axis][k]-self.ref[n]['rho_rate'][k]/2
                pressure = base['p_R'][k]*dr+base['p_J'][k]*err
                for key, expected in (('flux_change', added), ('specific_rate', power),
                                      ('specific_power', err), ('mass_error', dr),
                                      ('specific_pressure', pressure),
                                      ('specific_per_kg', (err-energy[k]/r[k]*dr)/r[k]),
                                      ('volume_pressure', base['transport'+axis][k])):
                    self.assertLess(abs(D(row[key+axis])-expected), D('1e-18'))

    def test_sum_and_difference_fields(self):
        for x in self.rows:
            row = {key: D(v) for key, v in x.items()}
            for name in check.FLOORS:
                for axis in check.AXES:
                    self.assertLess(abs(row['specific_'+name+axis]-row['volume_'+name+axis]
                                        -row['change_'+name+axis]), D('1e-18'))
                for prefix in ('specific_', 'volume_', 'change_'):
                    field = prefix+name
                    self.assertLess(abs(row[field]-row[field+'_x']-row[field+'_y']), D('1e-18'))
                    if name != 'per_kg':
                        for axis in check.AXES:
                            k = field+axis
                            self.assertLess(abs(row[k]-row['leading_'+k]-row[k+'_gap']), D('1e-18'))

    def test_stats_and_orders(self):
        self.assertEqual([g['n'] for g in self.results], list(avg.GRIDS))
        previous = {}
        for grid in self.results:
            rows = [x for x in self.rows if int(x['n']) == grid['n']]
            for key, record in grid['stats'].items():
                values = np.array([float(row[key]) for row in rows])
                self.assertAlmostEqual(record['rms'], np.linalg.norm(values)/len(values)**.5, places=9)
                self.assertEqual((record['minimum'], record['maximum']), (min(values), max(values)))
                floor = 1.e-8 if 'per_kg' in key else 1.e-5
                self.assertEqual(record['positive'], int(sum(values > floor)))
                self.assertEqual(record['negative'], int(sum(values < -floor)))
                if record['order'] is not None:
                    self.assertAlmostEqual(record['order'], np.log2(previous[key]/record['rms']))
                previous[key] = record['rms']

    def test_cancellation(self):
        for grid in self.results:
            s = grid['stats']
            effects = grid['pressure_ms']
            for key, part in [('total', 'pressure'), ('energy', 'energy_term')]:
                difference = s['specific_'+part]['rms']**2-s['volume_'+part]['rms']**2
                self.assertAlmostEqual(difference/effects[key], 1., places=9)
            self.assertAlmostEqual((effects['energy']+effects['cross'])/effects['total'], 1.)

    def test_local_comparisons(self):
        for grid in self.results:
            rows = [x for x in self.rows if int(x['n']) == grid['n']]
            for name, floor in check.FLOORS.items():
                smaller = sum(abs(float(x['volume_'+name]))-abs(float(x['specific_'+name])) > floor
                              for x in rows)
                self.assertEqual(grid['comparisons'][name]['smaller'], smaller)
