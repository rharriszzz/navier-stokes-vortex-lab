"""Rebuild the R347 moments, uncertainties and decisions from persisted numbers."""
import json
import math
import unittest

import numpy as np

from physics_first.ring_contour_check import VARIATIONS, resolved
from physics_first.ring_radius import Section
from physics_first.ring_radius_check import EVIDENCE, read
from physics_first.ring_width import FLOORS, monomials, widths
from physics_first.ring_width_check import SETTINGS, entries, inputs


def index(row):
    return float(row['gap_mm']), row['case'], float(row['fraction'])


def identity(row):
    return *index(row), row['origin']


def array(row, prefix=''):
    values = np.empty((3, 6))
    for i, part, term in entries():
        values[i] = float(row[prefix+part+'_'+term])
    return values


class WidthArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.moments = {(*identity(r), r['resolution']): r for r in read('r347/moments.csv')}
        cls.rates = {(*index(r), r['region']): r for r in read('r347/rates.csv')}
        cls.checks = {identity(r): r for r in read('r347/checks.csv')}
        cls.costs = read('r347/uncertainty.csv')
        cls.budgets, cls.fixed, cls.water, cls.material, cls.profiles = inputs()

    def test_release_matrix(self):
        self.assertEqual(len(self.moments), 264)
        self.assertEqual(len(self.checks), 24)
        for (mm, case, f, origin, label), row in self.moments.items():
            self.assertIn(label, SETTINGS)
            raw, independent = array(row), array(row, 'alt_')
            self.assertTrue(np.isfinite([raw, independent]).all())
            saved = self.budgets[mm, int(case == 'pair'), f, origin, label]
            self.assertAlmostEqual(raw[0, 0], saved['area_mm2'], places=9)
            self.assertAlmostEqual(raw[1, 0], self.material[mm, case, f, origin, label], places=8)
            if label == 'fine':
                self.assertTrue((np.abs(raw-independent) < FLOORS).all())
                checks = self.checks[identity(row)]
                for name in ('flux', 'loop', 'water_residual', 'fixed_residual',
                             'relative_speed', 'water_speed'):
                    self.assertLess(abs(float(checks[name])), 1e-9)

    def test_archived_rim_speeds_give_moments_directly(self):
        for key, profile in self.profiles.items():
            mm, case, f, origin = key
            section = Section(.001*mm, case == 'pair')
            table = np.array(profile)
            plane = (table[:, :2]-1000*section.origin[[0, 2]]) @ section.basis[:, [0, 2]].T
            plane[:, 1] *= -1
            # Periodic sixth-order tangent from positions alone, no w or velocity calls.
            n = len(plane)
            edge = sum(c*(np.roll(plane, -i, 0)-np.roll(plane, i, 0))
                       for i, c in enumerate((0., 45., -9., 1.)))/60
            arc = np.linalg.norm(edge, axis=1)
            self.assertEqual(n, 128)
            direct = table[:, 2:].T @ (arc[:, None]*monomials(plane))
            raw = array(self.moments[*key, 'fine'])
            np.testing.assert_allclose(raw[1:], direct, rtol=0, atol=1e-5)

    def test_propagation(self):
        self.assertEqual(len(self.costs), 24*18)
        totals = {}
        for r in self.costs:
            key = identity(r)
            k = r['part']+'_'+r['moment']
            other = (*key[:3], 'line' if key[3] == 'peak' else 'peak')
            row = self.moments[*key, 'fine']
            terms = ('floor', 'independent', 'archive', 'drift', 'boundary', 'level_rate',
                     *VARIATIONS)
            self.assertTrue(all(float(r[t]) >= 0 for t in terms))
            # The producer adds NumPy arrays sequentially. Python 3.12 scalar
            # sum uses compensation, so check both orders explicitly.
            subtotal = 0.
            for term in terms:
                subtotal += float(r[term])
            self.assertEqual(float(r['subtotal']), subtotal)
            self.assertLessEqual(abs(subtotal-math.fsum(float(r[t]) for t in terms)),
                                 math.ulp(subtotal))
            self.assertEqual(float(r['independent']), abs(float(row[k])-float(row['alt_'+k])))
            self.assertEqual(float(r['shift']),
                             abs(float(row[k])-float(self.moments[*other, 'fine'][k])))
            for axis, (_, mid) in VARIATIONS.items():
                sample = self.moments[*key, f'{axis}_{mid}']
                self.assertEqual(float(r[axis]), sum(abs(float(row[p+k])-float(sample[p+k]))
                                                     for p in ('', 'alt_')))
            totals[*key, k] = float(r['subtotal'])
        for r in self.costs:
            k = r['part']+'_'+r['moment']
            larger = max(totals[*index(r), o, k] for o in ('peak', 'line'))
            self.assertEqual(float(r['total']), larger+float(r['shift']))

    def test_widths_and_comparisons(self):
        self.assertEqual(len(self.rates), 36)
        for (mm, case, f, region), row in self.rates.items():
            if case == 'difference':
                pair, solo = (self.rates[mm, c, f, region] for c in ('pair', 'isolated'))
                for k in row:
                    if k.startswith('error_'):
                        self.assertEqual(float(row[k]), float(pair[k])+float(solo[k]))
                        name = k[6:]
                        self.assertEqual(float(row[name]), float(pair[name])-float(solo[name]))
            else:
                raw = array(self.moments[mm, case, f, 'peak', 'fine'])
                errors = array({r['part']+'_'+r['moment']: r['total'] for r in self.costs
                                if identity(r) == (mm, case, f, 'peak')})
                result = widths(raw, errors, region == 'fixed')
                for k, x in result.items():
                    self.assertEqual(float(row[k]), x.value)
                    self.assertEqual(float(row['error_'+k]), x.error)
                self.assertGreater(float(row['gap']), 4*float(row['error_gap']))
                cov, change = (np.array([[float(row[p+'xx']), float(row[p+'xy'])],
                                         [float(row[p+'xy']), float(row[p+'yy'])]])
                               for p in ('c', 'd'))
                self.assertAlmostEqual(.5*np.trace(np.linalg.solve(cov, change)),
                                       float(row['product']), places=10)
            for k in row:
                if k.startswith('sign_'):
                    name = k[5:]
                    self.assertEqual(row[k], resolved(float(row[name]), float(row['error_'+name])))
            self.assertAlmostEqual(float(row['major_fraction'])+float(row['minor_fraction']),
                                   float(row['product']), places=10)
            self.assertAlmostEqual(float(row['product'])-float(row['area_fraction']),
                                   float(row['excess']), places=10)

    def test_analytic_controls(self):
        controls = json.loads((EVIDENCE/'r347/controls.json').read_text())
        self.assertEqual(len(controls['isolation']), 3)
        for sample in controls['isolation']:
            self.assertTrue((np.array(sample['changes']) < FLOORS).all())
        for sample in controls['gaussian']:
            for axis in ('major', 'minor'):
                self.assertAlmostEqual(sample[axis], sample['radius'])
                self.assertAlmostEqual(sample[axis+'_speed'], sample['speed'])
        self.assertEqual(controls['disk'], [-3., 3.])
