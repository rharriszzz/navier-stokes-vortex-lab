"""R328 pressure-only mechanics, independent controls and signed evidence."""
import csv
from decimal import Decimal as D, localcontext
import json
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from physics_first import water_averages as avg, water_force as op, water_force_check as check


class ForceTests(TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS
        self.r = np.array(list(map(D, (1, 2, 3, 4, 5, 6, 7, 8))))
        self.p = np.array(list(map(D, (0, 3, 0, 0, 5, 2, -3, 4))))
        self.h = D('.25')
        self.fields = op.measure(self.r, self.p, self.h)

    def test_input_digests(self):
        check.inputs()
        with patch.dict(check.INPUTS, {'r327/controls.json': 'changed'}):
            with self.assertRaisesRegex(ValueError, 'changed input'):
                check.inputs()

    def test_refuse_invalid_inputs(self):
        for r in (self.r[1:], -self.r, 0*self.r, self.r[:, None]):
            with self.assertRaises(ValueError):
                op.measure(r, self.p, self.h)
        with self.assertRaises(ValueError):
            op.measure(self.r, self.p, D(0))

    def test_signed_force_and_acceleration(self):
        self.assertEqual(self.fields['force_x'][0], -12)
        self.assertEqual(self.fields['rho_x'][0], D('1.5'))
        self.assertEqual(self.fields['accel_x'][0], -8)
        self.assertEqual(self.fields['force_y'][1], 12)
        self.assertEqual(self.fields['accel_y'][1], 4)

    def test_both_seams(self):
        self.assertEqual(self.fields['force_x'][-1], 16)
        self.assertEqual(self.fields['force_y'][-2], -12)
        self.assertEqual(self.fields['force_y'][-1], 4)
        check.square(self.r, self.p, self.h, self.fields)
        for key, k in (('force_x', -1), ('accel_y', -1), ('accel_y', -2), ('curl', -1)):
            bad = {key: self.fields[key].copy()}
            bad[key][k] += 1
            with self.assertRaises(ValueError):
                check.square(self.r, self.p, self.h, self.fields | bad)

    def test_pressure_offset_and_sign(self):
        other = op.measure(self.r, D('1e9')-self.p, self.h)
        for key in check.FLOORS:
            np.testing.assert_array_equal(other[key], -self.fields[key])

    def test_pressure_gradient_loop_is_exact(self):
        self.assertFalse(any(self.fields['force_loop']))
        self.assertEqual(sum(self.fields['force_x']), 0)
        self.assertEqual(sum(self.fields['force_y']), 0)

    def test_constant_pressure_variable_density(self):
        fields = op.measure(self.r, 0*self.p+101325, self.h)
        self.assertFalse(any(any(fields[key]) for key in check.FLOORS))

    def test_constant_density_varying_pressure(self):
        fields = op.measure(0*self.r+4, self.p, self.h)
        self.assertTrue(any(fields['accel_y']))
        self.assertFalse(any(fields['circulation']))

    def test_quadratic_potential(self):
        # Delta(R²) divided by mean R is exactly 2 Delta R.
        fields = op.measure(self.r, 5*self.r**2-9, self.h)
        self.assertTrue(any(fields['accel_x']))
        self.assertFalse(any(fields['circulation']))

    def test_nonzero_clockwise_loop(self):
        self.assertEqual(self.fields['circulation'][0], -1)
        self.assertEqual(self.fields['curl'][0], -16)
        check.gap(self.fields['circulation'], check.recentered_loop(self.r, self.p), 1.e-48)
        check.gap(sum(self.fields['circulation']), D(0), 1.e-48)

    def test_spacing_scaling(self):
        finer = op.measure(self.r, self.p, self.h/2)
        for key, factor in (('force_y', 2), ('accel_x', 2), ('circulation', 1), ('curl', 4)):
            check.gap(finer[key], factor*self.fields[key], 1.e-48)

    def test_wrong_reciprocal_mean_changes_loop(self):
        # Averaging 1/rho instead of dividing by mean density.
        other = [self.fields['force_'+axis]*(1/self.r+1/np.roll(self.r, -m))/2
                 for m, axis in enumerate(('x', 'y'), 1)]
        self.assertEqual(op.loop(*other, self.h)[0], D('-1.125'))

    def test_reflection_and_global_work(self):
        r = np.array([D(5)+avg.cosine(D(k)/16) for k in range(16)])
        p = (r-5)**2
        fields = op.measure(r, p, avg.LENGTH/16)
        report = check.balances(r, p, fields)
        self.assertLess(max(report.values()), check.BALANCE)
        fields['accel_y'][0] += 1
        with self.assertRaises(ValueError):
            check.balances(r, p, fields)

    def test_manufactured(self):
        self.assertLess(max(check.manufactured().values()), 1.e-12)

    def test_phase_derivatives_at_quarter_turn(self):
        modes = np.array([[D(3), D(0)], [D(1), D(0)], [D(0), D(2)]])
        samples = op.phase_derivatives(modes, 16)
        np.testing.assert_array_equal(samples[8], [[3, -2], [-1, 0], [0, 8], [1, 0]])

    def test_independent_loop_asymptotics(self):
        # Use two harmonics so b' r''' and b''' r' do not cancel.
        modes = np.array([[D(3), D(0)], [D(1), D(0)], [D(0), D(2)]])
        errors = []
        for n in (32, 64, 128):
            t = 2*avg.PI/n
            r = np.array([3+avg.cosine(D(k)/n) for k in range(n)])
            p = np.array([2*t**2*avg.cosine(D(2*k)/n) for k in range(n)])
            actual = op.measure(r, p, avg.LENGTH/n)
            leading = op.leading(op.phase_derivatives(modes, n))
            errors.append(max(abs(actual['circulation']-leading['circulation'])))
        for coarse, fine in zip(errors, errors[1:]):
            self.assertTrue(220 < coarse/fine < 300)

    def test_mirror_and_roll_equivariance(self):
        rotated = op.measure(np.roll(self.r, 3), np.roll(self.p, 3), self.h)
        mirror = (-np.arange(len(self.r))) % len(self.r)
        flipped = op.measure(self.r[mirror], self.p[mirror], self.h)
        for key in check.FLOORS:
            np.testing.assert_array_equal(rotated[key], np.roll(self.fields[key], 3))
            offset = 1 if key.endswith('_x') else 2 if key.endswith('_y') else 3
            sign = 1 if offset == 3 else -1
            check.gap(flipped[key], sign*self.fields[key][mirror-offset], 1.e-48)

    def test_rms_over_staggered_components_and_floors(self):
        fields = {key: np.full(4, D(0)) for key in check.FLOORS}
        fields['accel_x'][0] = D(6)
        fields['accel_y'][2] = D(-8)
        leading = {key: -a for key, a in fields.items()}
        stats = check.describe(fields, leading, {})
        self.assertEqual(stats['stats']['accel']['rms'], 5.)
        self.assertEqual(stats['measured_vs_leading']['accel_y']['opposite'], 1)
        self.assertEqual(stats['measured_vs_leading']['curl']['unresolved'], 4)
        self.assertIsNone(stats['relative']['curl'])
        self.assertIsNone(stats['stats']['curl']['order'])


class ArchiveTests(TestCase):
    def setUp(self):
        self.enterContext(localcontext()).prec = check.DIGITS
        root = check.ROOT/'r328'
        self.report = json.loads((root/'controls.json').read_text())
        with (root/'phases.csv').open() as stream:
            self.rows = list(csv.DictReader(stream))

    def test_all_fields_and_indices(self):
        self.assertEqual([(int(x['n']), int(x['phase'])) for x in self.rows],
                         [(n, k) for n in avg.GRIDS for k in range(n)])
        for grid in self.report['grids']:
            rows = [x for x in self.rows if int(x['n']) == grid['n']]
            for key, stats in grid['stats'].items():
                if key in ('accel', 'accel_gap'):
                    continue
                values = np.array([float(x[key]) for x in rows])
                np.testing.assert_allclose([values.min(), values.max(), np.sqrt(np.mean(values**2))],
                                           [stats['minimum'], stats['maximum'], stats['rms']],
                                           rtol=1.e-14, atol=0)

    def test_signed_faces_from_input_and_loops(self):
        for n, ref in check.read_reference(check.ROOT/'r325/phases.csv').items():
            rows = [x for x in self.rows if int(x['n']) == n]
            h = avg.LENGTH/n
            for k, row in enumerate(rows):
                for m, axis in enumerate(('x', 'y'), 1):
                    j = (k+m) % n
                    force = (ref['bias'][k]-ref['bias'][j])/h
                    check.gap(D(row['force_'+axis]), force, check.BALANCE)
                    check.gap(D(row['accel_'+axis])*(ref['rho'][k]+ref['rho'][j]),
                              2*force, check.BALANCE)
                curl = (D(rows[(k+1) % n]['accel_y'])-D(row['accel_y'])
                        -D(rows[(k+2) % n]['accel_x'])+D(row['accel_x']))/h
                check.gap(curl, D(row['curl']), check.BALANCE)
                check.gap(curl*h*h, D(row['circulation']), check.BALANCE)

    def test_signed_gaps_and_sign_counts(self):
        for grid in self.report['grids']:
            rows = [x for x in self.rows if int(x['n']) == grid['n']]
            for key, floor in self.report['floors'].items():
                for row in rows:
                    check.gap(D(row[key])-D(row['leading_'+key]), D(row[key+'_gap']), check.BALANCE)
                values = np.array([float(x[key]) for x in rows])
                stats = grid['stats'][key]
                self.assertEqual(stats['positive'], int(sum(values > floor)))
                self.assertEqual(stats['negative'], int(sum(values < -floor)))
                self.assertEqual(stats['unresolved'], int(sum(abs(values) <= floor)))
