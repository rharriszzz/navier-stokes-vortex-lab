"""Verify R334 using only signed tables, decimal arithmetic and the standard library."""
from decimal import Decimal as D, localcontext
import json
from math import fsum, hypot, isclose, log2, sqrt
import unittest

from tests.test_water_attribution_archive import signs
from tests.test_water_midpoint_force_archive import N, ROOT, table

GROUPS = ('full', 'one', 'H', 'two', 'G', 'change')


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT/'r334/controls.json').read_text())
        cls.rows = table('r334')
        cls.ref = table('r325')
        cls.grids = {g['n']: g for g in cls.data['grids']}
        cls.cases = {n: [r for r in cls.rows if r['n'] == n] for n in N}

    def setUp(self):
        self.enterContext(localcontext()).prec = 72

    def decimal(self, a, b):
        self.assertLess(abs(a-b), D('1e-39'))

    def close(self, a, b):
        self.assertTrue(isclose(a, b, rel_tol=1.e-13, abs_tol=1.e-28), (a, b))

    def test_inputs_and_phases(self):
        self.assertEqual(tuple(self.grids), N)
        expected = [(n, k) for n in N for k in range(n)]
        for rows in (self.rows, self.ref, table('r328'), table('r333')):
            self.assertEqual([(r['n'], r['phase']) for r in rows], expected)
        old = json.loads((ROOT/'r333/controls.json').read_text())
        for key in ('ambient', 'digits', 'floors'):
            self.assertEqual(self.data[key], old[key])
        self.assertEqual([(r['phase'], r['original_change']) for r in table('r331')
                          if abs(r['original_change']) >= D('1e-5')],
                         [(k, D('-1.2390082702040672e-05')) for k in (62, 66)])

    def test_quadrature_from_columns(self):
        r0 = D(self.data['ambient']['rho0'])
        for r, ref in zip(self.rows, self.ref, strict=True):
            a, b = ref['rho']-r0, ref['I']/ref['rho']
            total = D(0)
            for prefix, sign in (('low_', -1), ('high_', 1)):
                s = (3+sign*D(3).sqrt())/6
                self.decimal(r[prefix+'s'], s)
                self.decimal(r[prefix+'rho'], r0+s*a)
                self.assertLess(abs(r[prefix+'residual']), D('1e-18'))
                self.assertTrue(D('291.14') < r[prefix+'temp'] < D('295.16'))
                pr, pt, er, cv = [r[prefix+k] for k in ('pr_t', 'pt', 'er_t', 'cv')]
                self.assertGreater(min(pr, pt, -er, cv), 0)
                value = (pr-er*pt/cv)*a+pt/cv*b
                self.decimal(value, r[prefix+'differential'])
                total += value/2
            self.decimal(total, r['G_pressure'])

    def test_prior_fields_and_differences(self):
        for r, ref, base, old in zip(self.rows, self.ref, table('r328'), table('r333'), strict=True):
            self.assertEqual(r['full_pressure'], ref['bias'])
            self.assertEqual(r['H_pressure'], old['H'])
            for k in (*self.data['floors'], 'force_loop'):
                if k != 'pressure':
                    self.decimal(r['full_'+k], base[k])
                    if k != 'force_loop':
                        self.decimal(r['two_'+k]-r['limit_'+k], r['gap_'+k])
                self.decimal(r['one_'+k], old['quadrature_'+k])
                self.decimal(r['H_'+k]-r['one_'+k], r['full_'+k])
                self.decimal(r['G_'+k]-r['two_'+k], r['full_'+k])
                self.decimal(r['G_'+k]-r['H_'+k], r['change_'+k])

    def test_periodic_faces_and_loops(self):
        for n, rows in self.cases.items():
            rho = [r['rho'] for r in self.ref if r['n'] == n]
            dx = D('.1')/n
            for name in GROUPS:
                p = [r[name+'_pressure'] for r in rows]
                for k, row in enumerate(rows):
                    loop = D(0)
                    for u, v in ((0, 1), (1, 3), (3, 2), (2, 0)):
                        i, j = (k+u) % n, (k+v) % n
                        jump = p[i]-p[j]
                        dv = 2*jump/(rho[i]+rho[j])
                        loop += dv
                        if u == 0 or v == 0:
                            axis, sign = ('x', 1) if u == 0 else ('y', -1)
                            self.decimal(row[name+'_force_'+axis]*dx, sign*jump)
                            self.decimal(row[name+'_accel_'+axis]*dx, sign*dv)
                    self.decimal(row[name+'_force_loop'], 0)
                    self.decimal(row[name+'_circulation'], loop)
                    self.decimal(row[name+'_curl'], loop/dx**2)

    def test_cross_terms_and_sign_changes(self):
        for n, grid in self.grids.items():
            for first, second, total in (('full', 'one', 'H'), ('full', 'two', 'G'),
                                         ('one', 'change', 'two'), ('H', 'change', 'G')):
                for k, floor in self.data['floors'].items():
                    audit = grid['budget'][first+'+'+second][k]
                    a, b, c = [[r[name+'_'+k] for r in self.cases[n]]
                               for name in (first, second, total)]
                    cross = (sum(x*x for x in c)-sum(x*x for x in a+b))/n
                    self.close(cross, audit['cross'])
                    for key, left, right in (('contributions', a, b), ('first_vs_sum', a, c),
                                             ('second_vs_sum', b, c)):
                        self.assertEqual(audit[key], signs(list(zip(left, right, strict=True)), floor))

    def test_extrema_rms_and_orders(self):
        previous = {}
        for n, grid in self.grids.items():
            for name, group in grid['stats'].items():
                for k, stats in group.items():
                    if k in ('accel', 'force'):
                        rms = hypot(*(group[k+'_'+axis]['rms'] for axis in 'xy'))
                        floor = self.data['floors'][k+'_x']
                    else:
                        floor = self.data['floors'][k]
                        values = [float(r[name+'_'+k]) for r in self.cases[n]]
                        rms = sqrt(fsum(x*x for x in values)/n)
                        self.assertEqual((stats['minimum'], stats['maximum']), (min(values), max(values)))
                        self.assertEqual(values[stats['argmin']], min(values))
                        self.assertEqual(values[stats['argmax']], max(values))
                        self.assertEqual(stats['positive'], sum(x > floor for x in values))
                        self.assertEqual(stats['negative'], sum(x < -floor for x in values))
                        self.assertEqual(stats['unresolved'], sum(abs(x) <= floor for x in values))
                    self.close(stats['rms'], rms)
                    last = previous.get((name, k), 0)
                    if min(last, rms) > floor:
                        self.assertAlmostEqual(stats['order'], log2(last/rms), places=12)
                    else:
                        self.assertIsNone(stats['order'])
                    previous[name, k] = rms

    def test_comparison_on_each_grid(self):
        for n, rows in self.cases.items():
            def square(name):
                return sum(r[name+'_accel_'+axis]**2 for r in rows for axis in 'xy')/n

            for key in ('one', 'two'):
                ratio = (square(key)/square('full')).sqrt()
                recorded = self.grids[n]['comparison'][key]
                self.close(float(ratio), recorded['ratio'])
                self.assertEqual(ratio < 1, recorded['below'])

    def test_point_and_shrinking(self):
        point = self.data['point']
        limit = point['limits']
        self.assertEqual(len(point['pressure']), 129)
        hot, cold = (D(point['pressure'][k]) for k in (0, 128))
        self.close(float(hot-cold), limit['span'])
        self.close(float(abs(hot-cold)*2*D(5).sqrt()/D('99.87')), limit['lower_bound'])
        self.assertEqual(limit['resolved'], abs(hot-cold) > self.data['floors']['pressure'])
        previous = json.loads((ROOT/'r333/controls.json').read_text())['point']['shrinking']
        for k in ('0', '128'):
            item = point['shrinking'][k]
            self.close(item['readings'][0]['two'], float(point['pressure'][int(k)]))
            for row, old in zip(item['readings'], previous[k], strict=True):
                self.close(row['one'], old['quadrature']['measured'])
                self.close(item['cubic']*row['scale']**3, old['quadrature']['leading'])
                self.close(row['two'], row['scaled_two']*row['scale']**5)
                self.close(row['one'], row['scaled_one']*row['scale']**3)
        for key in ('accel', 'curl'):
            stats = self.grids[256]['stats']
            gap = stats['gap'][key]['rms']/stats['two'][key]['rms']
            self.assertEqual(self.data['close'][key], gap < .01)
