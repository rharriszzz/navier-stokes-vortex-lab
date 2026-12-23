"""Check the saved overlap against the original paths, fields and both earlier studies."""
import json
from pathlib import Path
import unittest

import numpy as np
from scipy.interpolate import RectBivariateSpline, make_interp_spline

DATA = Path('docs/physics-first')
BASE = DATA/'r343'
SHARES = (.25, .5, .75)
UNITS = ('area', 'volume', 'circulation')
PARTS = ('common', 'material_only', 'fixed_only')


def table(path):
    data = np.genfromtxt(path, names=True, delimiter=',')
    assert len(data) == 123
    return {(int(row['frame']), row['fraction']): row for row in data}


class OverlapArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = table(BASE/'parts.csv')
        cls.checks = table(BASE/'checks.csv')
        cls.series = table(BASE/'series.csv')
        cls.errors = table(BASE/'uncertainty.csv')
        cls.fixed = table(DATA/'r340/checks.csv')
        cls.material = table(DATA/'r342/integrals.csv')
        cls.inherited = table(DATA/'r342/uncertainty.csv')

    def test_intersections(self):
        with np.load(DATA/'r342/paths.npz') as paths:
            loops = paths['loops_m']
            centers = paths['markers_m'][:, 1]
        with np.load(DATA/'ring-evolution/n16_L80_s4_fields.npz') as archive:
            r, z, fields = (archive[k] for k in ('r_m', 'z_m', 'fields'))
        roots = np.genfromtxt(BASE/'crossings.csv', names=True, delimiter=',')
        self.assertEqual(len(roots), 240)
        for j, w in enumerate(fields[:, 2]):
            field = RectBivariateSpline(r, z, w, kx=5, ky=5)
            for i, f in enumerate(SHARES):
                row = self.checks[j, f]
                pair = roots[(roots['frame'] == j) & (roots['fraction'] == f)]
                self.assertEqual(len(pair), row['crossings'])
                self.assertEqual(len(pair), 2 if j else 0)
                if not j:
                    continue
                x, y = pair['r_m'], pair['z_m']
                a, b = pair['label_r_m'], pair['label_z_m']
                self.assertEqual(row['arc_m'], np.sqrt((x-a)**2+(y-b)**2).max())
                self.assertLess(max(row[k] for k in ('arc_m', 'rays_m', 'labels_m')), 2e-7)
                level = self.fixed[j, f]['level_s']
                self.assertLess(max(abs(field.ev(a, b)-level)), 1e-7)
                self.assertLess(max(abs(field.ev(x, y)-level)), 1e-4)
                # Change the center to the original ridge marker and the order to five.
                relative = loops[j, i]-centers[j]
                t = np.unwrap(np.arctan2(relative[:, 1], relative[:, 0]))
                radius = np.linalg.norm(relative, axis=1)
                spline = make_interp_spline(np.r_[t, t[0]+2*np.pi], np.r_[radius, radius[0]],
                                            k=5, bc_type='periodic')
                dx, dy = x-centers[j, 0], y-centers[j, 1]
                self.assertLess(max(abs(np.hypot(dx, dy)-spline(np.arctan2(dy, dx)))), 1e-9)

    def test_partitions(self):
        for (j, f), row in self.parts.items():
            checks = self.checks[j, f]
            fixed = self.fixed[j, f]
            self.assertEqual(row['time_s'], j*.0005)
            target = (fixed['area_mm2']*1e-6, checks['fixed_volume'], fixed['flux'])
            for name, ref in zip(UNITS, target, strict=True):
                scale = self.material[0, f][name]
                other = self.material[j, f][name]
                c, m, a = (row[key+'_'+name] for key in PARTS)
                self.assertGreater(c, 0.)
                if j:
                    self.assertGreater(min(m, a), 0.)
                else:
                    self.assertEqual((m, a), (0., 0.))
                for prefix, delta in (('material_sum', c+m-other), ('fixed_sum', c+a-ref),
                                      ('net', a-m-(ref-other))):
                    self.assertEqual(delta, checks[prefix+'_'+name])
                    self.assertLess(abs(delta/scale), 1e-6)
                arcs = [abs(checks['arc_'+part+'_'+name]) for part in PARTS]
                self.assertLess(max(arcs)/scale, 1e-6)
                self.assertEqual(max(arcs), self.errors[j, f]['green_'+name])

    def test_measurement_envelopes(self):
        old = table(DATA/'r340/series.csv')
        for (j, f), row in self.errors.items():
            for name in UNITS:
                scale = self.material[0, f][name]
                self.assertEqual(row['floor_'+name], scale*1e-6)
                self.assertEqual(row['r342_'+name], self.inherited[j, f][name+'_error'])
                if name == 'area':
                    self.assertEqual(row['r340_area'], scale*old[j, f]['area_error_pp']/100)
                pieces = [row[k] for k in row.dtype.names
                          if k.endswith('_'+name) and not k.startswith('error_')]
                self.assertTrue(np.isfinite(pieces).all())
                self.assertGreaterEqual(min(pieces), 0.)
                self.assertAlmostEqual(sum(pieces)/row['error_'+name], 1., places=13)
            for choice in ('linear', 'steps', 'cadence', 'sampling', 'seed', 'precision', 'cubic'):
                displacement = self.checks[j, f]['path_'+choice+'_m']
                perimeter = self.material[j, f]['perimeter']
                self.assertGreaterEqual(row['path_'+choice+'_area'], displacement*perimeter)

    def test_denominators_and_signs(self):
        for (j, f), row in self.series.items():
            parts, errors = self.parts[j, f], self.errors[j, f]
            start = self.material[0, f]
            initial_error = self.inherited[0, f]

            def check(name, x, e, y, b, offset=0.):
                self.assertAlmostEqual(row[name], 100*(x/y-offset), places=11)
                maximum = (abs(x)+e)/(y-b)
                self.assertAlmostEqual(row[name+'_error'], 100*(maximum-abs(x/y)), places=11)

            c, m, a = [parts[k+'_volume'] for k in PARTS]
            e = errors['error_volume']
            check('retained_change', c, e, start['volume'], initial_error['volume_error'], 1.)
            check('present_change', c, e, c+m, 2*e, 1.)
            check('outside', m, e, start['volume'], initial_error['volume_error'])
            check('other', a, e, c+a, 2*e)
            for name in UNITS:
                m, a = [parts[k+'_'+name] for k in PARTS[1:]]
                for key, value, factor in (('material_only', m, 1), ('fixed_only', a, 1),
                                           ('net', a-m, 2)):
                    check(key+'_'+name, value, factor*errors['error_'+name],
                          start[name], initial_error[name+'_error'])

    def test_three_consecutive_times(self):
        controls = json.loads((BASE/'controls.json').read_text())
        self.assertEqual(controls['gamma'], .0036)
        self.assertEqual(controls['nu'], 1.003395e-6)
        for f in SHARES:
            verdicts = controls['last_three'][str(f)]
            self.assertEqual(len(verdicts), 13)
            for key, verdict in verdicts.items():
                rows = [self.series[j, f] for j in range(38, 41)]
                signs = [np.sign(r[key]) if 4*r[key+'_error'] < abs(r[key]) else 0 for r in rows]
                self.assertEqual(verdict, {3: 'positive', -3: 'negative'}.get(sum(signs), 'unresolved'))
            self.assertEqual(verdicts['net_area'], 'unresolved' if f == .25 else 'positive')
            self.assertEqual(verdicts['retained_change'], 'negative')
            self.assertEqual(verdicts['other'], 'positive')
