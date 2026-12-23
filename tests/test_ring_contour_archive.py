"""Reconstruct R339 decisions from signed tables without evaluating the flow."""
import csv
import json
from itertools import product
from math import isclose, isfinite, pi
from pathlib import Path
import unittest

BASE = Path('docs/physics-first')
AREA, SPEED, LEVEL = 'area_rate_mm2_s', 'speed_mm_s', 'level_rate_s2'
LIMIT = {AREA: 2e-5, SPEED: 2e-6, LEVEL: 1e-3}
MIDDLE = ('source_256', 'radial_12', 'angular_64', 'digits_9', 'divisor_64')
COARSE = ('source_128', 'radial_8', 'angular_32', 'digits_5', 'divisor_32')


def read(name):
    with (BASE/name).open() as f:
        return list(csv.DictReader(f))


def sign(value, error):
    if abs(value) <= 4*error:
        return 'unresolved'
    return 'negative' if value < 0 else 'positive'


class ContourArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = list(product((8., 9.), (.25, .5, .75)))
        cls.rows = read('r339/budgets.csv')
        cls.budgets = {}
        for r in cls.rows:
            key = float(r['gap_mm']), float(r['fraction']), int(r['paired']), r['origin'], r['resolution']
            cls.budgets[key] = {k: float(v) for k, v in r.items() if k not in ('resolution', 'origin')}
        cls.comparison = read('r339/comparison.csv')

    def close(self, x, y):
        self.assertTrue(isclose(x, y, rel_tol=1e-12, abs_tol=2e-13), (x, y))

    def test_matrix_and_physical_checks(self):
        matrix = set(product((8., 9.), (.25, .5, .75), (0, 1), ('line', 'peak'),
                             ('fine', *MIDDLE, *COARSE)))
        self.assertEqual(len(self.rows), len(matrix))
        self.assertEqual(set(self.budgets), matrix)
        for (*_, label), row in self.budgets.items():
            self.assertTrue(all(map(isfinite, row.values())))
            self.assertGreater(row['min_descent_scaled'], .02)
            self.assertGreater(row['condition'], .1)
            self.assertGreater(row['bracket_margin'], 0)
            self.assertLess(row['x_max_mm'], 0)
            self.close(row['area_mm2'], pi*row['radius_mm']**2)
            self.close(row[AREA], 2*pi*row['radius_mm']*row[SPEED])
            self.close(row[AREA], -1e6*(row['stretch']+row['advection']+row['diffusion'])/row['level_s'])
            if label == 'fine':
                for x, y in (('flux', 'loop'), ('loop', 'flux')):
                    self.assertLess(abs(row[x]/.0036-row['fraction']), 1e-9)
                    self.assertLess(abs(row[x]-row[y])/.0036, 1e-9)
                for key, tol in [('rim_error', 1e-10), ('slope_relative', 1e-8), ('edge_error_s', .02),
                                 ('drift_mm2_s', 1e-8), ('level_drift_s2', 1e-6)]:
                    self.assertLess(row[key], tol)
                self.assertLess(abs(row['area_mm2']-row['loop_area_mm2']), 1e-9)
                for key, tol in LIMIT.items():
                    self.assertLess(abs(row[key]-row['loop_'+key]), tol)

    def reconstruct(self, gap, f, paired, key):
        values, errors = [], []
        for origin in ('line', 'peak'):
            prefix = gap, f, paired, origin
            row = self.budgets[*prefix, 'fine']
            values.append(row[key])
            error = LIMIT[key]
            for middle in MIDDLE:
                name = 'loop_'+key if middle.startswith('divisor') else key
                delta = abs(row[name] - self.budgets[*prefix, middle][name])
                self.assertLess(delta, LIMIT[key])
                error += delta
            if key == LEVEL:
                error += row['level_drift_s2'] + abs(row[key]-row['loop_'+key])
            else:
                flow = row['advection']+row['stretch']
                difference = abs(flow-row['loop_flow'])+abs(row['diffusion']-row['loop_diffusion'])
                loop = row['loop_flow'] + row['loop_diffusion']
                area = 1e6*difference/row['level_s'] + row['drift_mm2_s']
                area += abs(row['loop_'+AREA]+1e6*loop/row['level_s'])
                error += area if key == AREA else area/(2*pi*row['radius_mm'])
            errors.append(error)
        shift = abs(values[1]-values[0])
        self.assertLess(shift, LIMIT[key])
        return values[1], max(errors) + shift

    def test_uncertainties_and_markers(self):
        markers = {(float(r['gap_mm']), float(r['fraction']), r['case']): r
                   for r in read('r338/comparison.csv') if r['quantity'] == SPEED}
        self.assertEqual(len(self.comparison), 18)
        self.assertEqual(set(markers), {(float(r['gap_mm']), float(r['fraction']), r['case'])
                                        for r in self.comparison})
        for row in self.comparison:
            gap, f, case = float(row['gap_mm']), float(row['fraction']), row['case']
            for key in LIMIT:
                a, ea = self.reconstruct(gap, f, 0, key)
                b, eb = self.reconstruct(gap, f, 1, key)
                v, e = {'isolated': (a, ea), 'pair': (b, eb), 'difference': (b-a, ea+eb)}[case]
                self.close(v, float(row[key]))
                self.close(e, float(row['error_'+key]))
                self.assertEqual(row['sign_'+key], sign(v, e))
            marker = markers[gap, f, case]
            self.close(float(row['r338_combined_mm_s']), float(marker['combined']))
            bound = float(marker['numerical']) + float(row['error_'+SPEED])
            self.close(bound, float(row['marker_difference_error_mm_s']))
            for name in ('line', 'peak'):
                self.close(float(row[name+'_mm_s']), float(marker[name]))
                delta = float(row[SPEED]) - float(marker[name])
                self.close(delta, float(row['minus_'+name+'_mm_s']))
                self.assertEqual(sign(delta, bound), row['sign_minus_'+name])

    def test_saved_controls(self):
        checks = json.loads((BASE/'r339/controls.json').read_text())
        self.assertEqual([r['fraction'] for r in checks['gaussian']], [.25, .5, .75])
        self.assertEqual(len(checks['isolated_position_errors']), 3)
        for row in checks['isolated_position_errors']:
            for key in LIMIT:
                a, b = (self.budgets[g, row['fraction'], 0, 'peak', 'fine'][key] for g in (8, 9))
                self.close(row[key], abs(b-a))
                self.assertLess(row[key], LIMIT[key])
        for row in checks['gaussian']:
            self.close(row[AREA]/row['area_mm2'], 4*1.0034e-6/.002**2)
