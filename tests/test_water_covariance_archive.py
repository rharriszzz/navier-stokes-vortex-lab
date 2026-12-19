"""Audit R335 from archived decimal tables without loading the numerical code."""
from decimal import Decimal as D, localcontext
import json
from math import fsum, hypot, isclose, log2, sqrt
import unittest

from tests.test_water_attribution_archive import signs
from tests.test_water_midpoint_force_archive import N, ROOT, table

GROUPS = ('full', 'estimate', 'sum')


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT/'r335/controls.json').read_text())
        cls.grids = {g['n']: g for g in cls.data['grids']}
        cls.rows = table('r335')
        cls.means = table('r325')
        cls.base = table('r328')
        cls.cases = {n: [r for r in cls.rows if r['n'] == n] for n in N}

    def setUp(self):
        self.enterContext(localcontext()).prec = 72

    def decimal(self, a, b):
        self.assertLess(abs(a-b), D('1e-39'))

    def close(self, a, b):
        self.assertTrue(isclose(a, b, rel_tol=1.e-13, abs_tol=1.e-28), (a, b))

    def test_inputs(self):
        self.assertEqual(tuple(self.grids), N)
        for rows in (self.rows, self.means, self.base):
            self.assertEqual([(r['n'], r['phase']) for r in rows], [(n, k) for n in N for k in range(n)])
        old = json.loads((ROOT/'r334/controls.json').read_text())
        for key in ('ambient', 'digits', 'floors'):
            self.assertEqual(self.data[key], old[key])
        self.assertEqual([(r['phase'], r['original_change']) for r in table('r331')
                          if abs(r['original_change']) >= D('1e-5')],
                         [(k, D('-1.2390082702040672e-05')) for k in (62, 66)])

    def test_center_matrix_and_inversion(self):
        for n, rows in self.cases.items():
            means = [r for r in self.means if r['n'] == n]
            checks = self.grids[n]['checks']['pressure']
            self.assertEqual(checks['distinct'], len({(m['rho'], m['I']) for m in means}))
            for k in ('rr', 'rj', 'jj'):
                worst = max(abs(r['direct_'+k]/r[k]-1) for r in rows)
                self.assertLess(worst, D('1e-10'))
                self.close(float(worst), checks[k+'_direct'])
            for r, m in zip(rows, means, strict=True):
                self.assertLess(abs(r['temp']-m['T_recovered']), D('1e-18'))
                self.assertLess(abs(r['residual']), D('1e-18'))

    def test_contraction_using_differences_across_two_cells(self):
        for n, rows in self.cases.items():
            means = [r for r in self.means if r['n'] == n]
            for k, r in enumerate(rows):
                # h cancels in h²/24 times each product of two centered gradients.
                totals = [D(0)]*3
                for m, axis in enumerate('xy', 1):
                    left, right = means[k-m], means[(k+m) % n]
                    a, b = right['rho']-left['rho'], right['I']-left['I']
                    terms = [r['rr']*a*a/96, r['rj']*a*b/48, r['jj']*b*b/96]
                    totals = [x+y for x, y in zip(totals, terms, strict=True)]
                    self.decimal(r[axis], sum(terms))
                for key, value in zip(('density', 'mixed', 'energy'), totals, strict=True):
                    self.decimal(r[key], value)
                self.decimal(r['estimate_pressure'], sum(totals))
                if k in (0, n//2):
                    self.decimal(r['estimate_pressure'], 0)

    def test_signed_reference_and_prediction(self):
        for r, mean, old in zip(self.rows, self.means, self.base, strict=True):
            for key in self.data['floors']:
                original = mean['bias'] if key == 'pressure' else old[key]
                leading = mean['leading_bias'] if key == 'pressure' else old['leading_'+key]
                self.assertEqual(r['full_'+key], original)
                self.assertEqual(r['prediction_'+key], -leading)
                self.decimal(r['gap_'+key], r['estimate_'+key]+leading)
                self.decimal(r['sum_'+key], original+r['estimate_'+key])

    def test_mechanics_with_both_seams(self):
        for n, rows in self.cases.items():
            rho = [r['rho'] for r in self.means if r['n'] == n]
            h = D('.1')/n
            for name in GROUPS:
                p = [r[name+'_pressure'] for r in rows]
                for k, row in enumerate(rows):
                    loop = D(0)
                    for u, v in ((0, 1), (1, 3), (3, 2), (2, 0)):
                        i, j = (k+u) % n, (k+v) % n
                        jump = p[i]-p[j]
                        term = 2*jump/(rho[i]+rho[j])
                        loop += term
                        if u == 0 or v == 0:
                            axis, sign = ('x', 1) if u == 0 else ('y', -1)
                            self.decimal(row[name+'_force_'+axis]*h, sign*jump)
                            self.decimal(row[name+'_accel_'+axis]*h, sign*term)
                    self.decimal(row[name+'_force_loop'], 0)
                    self.decimal(row[name+'_circulation'], loop)
                    self.decimal(row[name+'_curl'], loop/h**2)

    def test_signs_and_cross_terms(self):
        for n, rows in self.cases.items():
            grid = self.grids[n]
            for key, floor in self.data['floors'].items():
                a, b, c, d = [[r[group+'_'+key] for r in rows] for group in (*GROUPS, 'prediction')]
                budget = grid['budget'][key]
                cross = (sum(x*x for x in c)-sum(x*x for x in a+b))/n
                self.close(budget['cross'], float(cross))
                for label, left, right in (('contributions', a, b), ('first_vs_sum', a, c),
                                           ('second_vs_sum', b, c)):
                    self.assertEqual(budget[label], signs(list(zip(left, right, strict=True)), floor))
                self.assertEqual(grid['prediction_signs'][key], signs(list(zip(b, d, strict=True)), floor))

    def test_extrema_rms_and_orders(self):
        previous = {}
        for n, grid in self.grids.items():
            for group, fields in grid['stats'].items():
                for key, stats in fields.items():
                    if key in ('force', 'accel'):
                        rms = hypot(*(fields[key+'_'+a]['rms'] for a in 'xy'))
                        floor = self.data['floors'][key+'_x']
                    else:
                        floor = self.data['floors'][key]
                        values = [float(r[group+'_'+key]) for r in self.cases[n]]
                        rms = sqrt(fsum(x*x for x in values)/n)
                        self.assertEqual((stats['minimum'], stats['maximum']), (min(values), max(values)))
                        self.assertEqual(values[stats['argmin']], min(values))
                        self.assertEqual(values[stats['argmax']], max(values))
                        self.assertEqual(stats['positive'], sum(x > floor for x in values))
                        self.assertEqual(stats['negative'], sum(x < -floor for x in values))
                        self.assertEqual(stats['unresolved'], sum(abs(x) <= floor for x in values))
                    self.close(stats['rms'], rms)
                    last = previous.get((group, key), 0)
                    if min(last, rms) > floor:
                        self.assertAlmostEqual(stats['order'], log2(last/rms), places=12)
                    else:
                        self.assertIsNone(stats['order'])
                    previous[group, key] = rms

    def test_decisions(self):
        for key, target in dict(pressure=4, force=4, accel=4, circulation=8, curl=6).items():
            ratios = []
            resolved = True
            for grid in self.grids.values():
                fields = grid['stats']
                ratios.append(fields['sum'][key]['rms']/fields['full'][key]['rms'])
                self.close(grid['ratios'][key], ratios[-1])
                relative = fields['gap'][key]['rms']/fields['estimate'][key]['rms']
                self.close(grid['relative'][key], relative)
                if grid['n'] != N[0]:
                    order = fields['sum'][key]['order']
                    resolved &= order is not None and abs(order-target) <= .25
            result = self.data['decision'][key]
            self.assertEqual(result['predicted_order'], target)
            self.assertEqual(result['supported'], resolved and ratios[2] < ratios[1] < ratios[0])
            self.assertEqual(result['prediction_close'], relative < .01)
