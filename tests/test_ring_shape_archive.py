"""Reconstruct shape, errors and decisions independently of the R348 driver."""
from collections import defaultdict
import json
import math
import unittest

import numpy as np

from physics_first.ring_overlap_check import table
from physics_first.ring_shape import TERMS
from physics_first.ring_shape_check import FRACTIONS, REGIONS, STEP, verify
from physics_first.ring_snapshots_check import DATA, rows


def read(name):
    return [dict((k, v if k in ('region', 'source', 'entry') else float(v))
                 for k, v in r.items()) for r in rows(DATA/f'r348/{name}.csv')]


def key(row):
    return int(row['frame']), row['fraction'], row['region']


class ShapeArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = verify()
        cls.moments = {key(row): row for row in read('moments')}
        cls.series = {key(row): row for row in read('series')}
        cls.decisions = json.loads((DATA/'r348/controls.json').read_text())['decisions']

    def test_coverage_areas_and_disk(self):
        self.assertEqual(len(self.moments), 246)
        self.assertEqual(len(self.series), 369)
        fixed = table('r340/checks.csv')
        marked = table('r342/integrals.csv')
        for (j, f, region), m in self.moments.items():
            self.assertEqual(m['time_s'], j*STEP)
            area = fixed[j, f]['area_mm2'] if region == 'fixed' else 1e6*marked[j, f]['area']
            self.assertLess(abs(m['area']/area-1), 1e-8)
            self.assertEqual(m['area']-area, m['area_residual'])
            for term in TERMS:
                self.assertLess(abs(m[term]-m['disk_'+term]), 1e-6)
            if j == 0:
                for term in TERMS:
                    ref = self.reference[f, region][term]
                    self.assertLessEqual(abs(m[term]-ref.value)+ref.error, m['error_'+term])

    def test_totals_and_eigensystem(self):
        costs = defaultdict(dict)
        for row in read('uncertainty'):
            group = costs[key(row)]
            self.assertNotIn(row['source'], group)
            group[row['source']] = [row[k] for k in TERMS]
        self.assertEqual(costs.keys(), self.moments.keys())
        for index, m in self.moments.items():
            group = costs[index]
            self.assertTrue({'floor', 'independent', 'archive', 'angles', 'radial',
                             'cubic', 'seed', 'sampling', 'precision', 'labels'} <= group.keys())
            if index[2] == 'marked':
                self.assertTrue({'linear', 'steps', 'cadence', 'marker', 'initial_sampling',
                                 'initial_cubic', 'initial_precision'} <= group.keys())
            self.assertTrue(np.min(list(group.values())) >= 0)
            for i, term in enumerate(TERMS):
                self.assertTrue(math.isclose(math.fsum(v[i] for v in group.values()),
                                             m['error_'+term], rel_tol=2e-15))
            eps = math.hypot(m['error_cxx'], m['error_cyy'], math.sqrt(2)*m['error_cxy'])
            self.assertAlmostEqual(eps, m['epsilon'])
            gap = math.hypot(m['cxx']-m['cyy'], 2*m['cxy'])
            self.assertGreater(gap, 8*eps)
            self.assertAlmostEqual(m['gap'], gap)
            self.assertAlmostEqual(m['error_angle'], math.asin(eps/(gap-eps)))
            self.assertAlmostEqual(m['angle'], .5*math.atan2(2*m['cxy'], m['cxx']-m['cyy']))
            for axis, side in [('minor', -1), ('major', 1)]:
                variance = .5*(m['cxx']+m['cyy']+side*gap)
                self.assertAlmostEqual(m[axis], 2*math.sqrt(variance))
                self.assertAlmostEqual(m['error_'+axis], m[axis]-2*math.sqrt(variance-eps))
            self.assertAlmostEqual(m['product'], m['minor']*m['major'])
            self.assertAlmostEqual(m['error_product'], (m['minor']+m['error_minor'])*(
                m['major']+m['error_major'])-m['product'])

    def test_relative_changes_and_differences(self):
        for f in FRACTIONS:
            for region in REGIONS:
                start = self.moments[0, f, region]
                angles = np.array([self.moments[j, f, region]['angle'] for j in range(41)])
                turns = np.rad2deg(np.unwrap(angles, period=np.pi)-angles[0])
                for j in range(41):
                    m = self.moments[j, f, region]
                    row = self.series[j, f, region]
                    self.assertEqual(row['time_s'], j*STEP)
                    self.assertAlmostEqual(row['turn_deg'], turns[j])
                    self.assertAlmostEqual(row['error_turn_deg'], math.degrees(
                        m['error_angle']+start['error_angle']))
                    for name in ('minor', 'major', 'product', 'area'):
                        ratio = m[name]/start[name]
                        high = (m[name]+m['error_'+name])/(start[name]-start['error_'+name])
                        self.assertAlmostEqual(row[name], 100*(ratio-1))
                        self.assertAlmostEqual(row['error_'+name], 100*(high-ratio))
                    self.assertAlmostEqual(row['excess'], row['product']-row['area'])
                    self.assertAlmostEqual(row['error_excess'], row['error_product']+row['error_area'])
            for j in range(41):
                a, b, diff = (self.series[j, f, k] for k in (*REGIONS, 'marked_minus_fixed'))
                for name in ('minor', 'major', 'product', 'area', 'excess', 'turn_deg'):
                    self.assertEqual(diff[name], a[name]-b[name])
                    self.assertEqual(diff['error_'+name], a['error_'+name]+b['error_'+name])

    def test_three_output_decisions(self):
        for f in FRACTIONS:
            for region, result in self.decisions[str(f)].items():
                history = [self.series[j, f, region] for j in range(41)]
                for name, decision in result['last_three'].items():
                    last = history[-3:]
                    positive = all(r[name] > 4*r['error_'+name] for r in last)
                    negative = all(r[name] < -4*r['error_'+name] for r in last)
                    self.assertEqual(decision, 'positive' if positive else
                                     'negative' if negative else 'unresolved')
                if region in REGIONS:
                    self.assertEqual(result['first_flattening_frame'], 1)
                    for row in history[1:]:
                        self.assertLess(row['minor'], -4*row['error_minor'])
                        self.assertGreater(row['major'], 4*row['error_major'])
                    self.assertEqual(result['last_three']['product'], 'positive')
                    self.assertEqual(result['last_three']['area'], 'positive')
                    self.assertEqual(result['last_three']['excess'], 'unresolved')

    def test_cubic_tensor_rates(self):
        rates = read('rates')
        self.assertEqual(len(rates), 18)
        for row in rates:
            f, region, k = row['fraction'], row['region'], row['entry']
            for stride, label in ((1, 'fine'), (2, 'middle'), (4, 'coarse')):
                points = [self.moments[stride*i, f, region] for i in range(4)]
                # Differentiate the fitted cubic in output index.
                coeff = np.polynomial.polynomial.polyfit(range(4), [m['c'+k] for m in points], 3)
                self.assertAlmostEqual(row[label], coeff[1]/(stride*STEP), places=9)
                cost = sum(weight*p['error_c'+k] for p, weight in zip(
                    points, (11, 18, 9, 2), strict=True))/(stride*STEP*6)
                self.assertAlmostEqual(row['error_'+label], cost)
            scale = 1.003395/1.0034 if region == 'fixed' and k != 'xy' else 1.
            self.assertAlmostEqual(row['adjusted'], scale*self.reference[f, region]['d'+k].value)
            self.assertAlmostEqual(row['residual'], row['fine']-row['adjusted'])
            self.assertAlmostEqual(row['error_residual'], row['error_fine']+row['error_adjusted']
                                   +abs(row['middle']-row['fine']))
            self.assertLess(abs(row['residual']), row['error_residual'])
            self.assertEqual(row['sign'], 0)

    def test_first_interval(self):
        rates = read('rates')
        first = read('first')
        self.assertEqual(len(first), 6)
        for row in first:
            f, region = row['fraction'], row['region']
            ref = self.reference[f, region]
            d = {r['entry']: r['adjusted'] for r in rates
                 if r['fraction'] == f and r['region'] == region}
            a, b, c = [ref['c'+k].value+STEP*d[k] for k in ('xx', 'xy', 'yy')]
            span = math.hypot(a-c, 2*b)
            expected = dict(minor=math.sqrt(2*(a+c-span)), major=math.sqrt(2*(a+c+span)),
                            angle=.5*math.atan2(2*b, a-c))
            self.assertAlmostEqual(row['ratio'], STEP*d['xy']/ref['gap'].value)
            for name, estimate in expected.items():
                self.assertAlmostEqual(row[name+'_linear'], estimate-ref[name].value)
                initial, later = [self.moments[j, f, region] for j in (0, 1)]
                self.assertAlmostEqual(row[name+'_observed'], later[name]-initial[name])
                self.assertAlmostEqual(row[name+'_residual'], row[name+'_observed']
                                       -row[name+'_linear'])
                self.assertAlmostEqual(row['error_'+name+'_residual'], row['error_'+name+'_linear']
                                       +later['error_'+name]+initial['error_'+name])
                self.assertLess(abs(row[name+'_residual']), 4*row['error_'+name+'_residual'])
