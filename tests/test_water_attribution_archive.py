"""Audit R333 from decimal tables without the water library or driver."""
from decimal import Decimal as D, localcontext
import json
from math import fsum, hypot, isclose, log2, sqrt
import unittest

from tests.test_water_midpoint_force_archive import N, ROOT, table

PARTS = ('temperature', 'quadrature')


def signs(values, floor):
    a = [abs(x) > floor and abs(y) > floor for x, y in values]
    same = sum(resolved and x*y > 0 for resolved, (x, y) in zip(a, values, strict=True))
    return dict(same=same, opposite=sum(a)-same, unresolved=len(a)-sum(a))


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT/'r333/controls.json').read_text())
        cls.archive = table('r333')
        cls.old = table('r332')
        cls.ref = table('r325')
        cls.grids = {g['n']: g for g in cls.data['grids']}
        cls.rows = {n: [r for r in cls.archive if r['n'] == n] for n in N}

    def setUp(self):
        self.enterContext(localcontext()).prec = 72

    def close(self, a, b):
        self.assertTrue(isclose(a, b, rel_tol=1.e-13, abs_tol=1.e-28), (a, b))

    def check_decimal(self, a, b):
        self.assertLess(abs(a-b), D('1e-40'))

    def test_keys_and_control(self):
        self.assertEqual(tuple(self.grids), N)
        for data in (self.archive, self.old, self.ref):
            self.assertEqual([(r['n'], r['phase']) for r in data],
                             [(n, k) for n in N for k in range(n)])
        failure = [(r['phase'], r['original_change']) for r in table('r331')
                   if abs(r['original_change']) >= D('1e-5')]
        self.assertEqual(failure, [(k, D('-1.2390082702040672e-05')) for k in (62, 66)])
        old = json.loads((ROOT/'r332/controls.json').read_text())
        for key in ('floors', 'digits', 'ambient'):
            self.assertEqual(self.data[key], old[key])

    def test_full_differential_at_half_coordinates(self):
        r0 = D(self.data['ambient']['rho0'])
        for r, old, ref in zip(self.archive, self.old, self.ref, strict=True):
            a, b = ref['rho']-r0, ref['I']/ref['rho']
            self.check_decimal(r['rho_half'], (ref['rho']+r0)/2)
            self.check_decimal(r['delta_T'], r['tangent_T']-r['solved_T'])
            self.assertGreater(min(r['pr_t'], r['pt'], r['cv'], -r['er_t']), 0)
            pe = r['pt']/r['cv']
            self.check_decimal(r['H'], (r['pr_t']-pe*r['er_t'])*a+pe*b)
            self.check_decimal(r['temperature_pressure'], old['midpoint_pressure']-r['H'])
            self.check_decimal(r['quadrature_pressure'], r['H']-ref['bias'])

    def test_sum_and_limit(self):
        for r, old in zip(self.archive, self.old, strict=True):
            for key in (*self.data['floors'], 'force_loop'):
                self.check_decimal(sum(r[name+'_'+key] for name in PARTS), old['added_'+key])
                self.check_decimal(r['added_'+key], old['added_'+key])
                if key in ('pressure', 'force_loop'):
                    continue
                self.check_decimal(sum(r[name+'_limit_'+key] for name in PARTS), old['limit_'+key])
                for name in PARTS:
                    self.check_decimal(r[name+'_'+key]-r[name+'_limit_'+key], r[name+'_gap_'+key])

    def test_oriented_edges(self):
        for n, rows in self.rows.items():
            h = D('.10')/n
            rho = [r['rho'] for r in self.ref if r['n'] == n]
            for name in PARTS:
                p = [row[name+'_pressure'] for row in rows]
                for k, row in enumerate(rows):
                    loop = D(0)
                    for u, v in ((0, 1), (1, 3), (3, 2), (2, 0)):
                        i, j = (k+u) % n, (k+v) % n
                        jump = p[i]-p[j]
                        edge = 2*jump/(rho[i]+rho[j])
                        loop += edge
                        if u == 0 or v == 0:
                            axis, sign = ('x', 1) if u == 0 else ('y', -1)
                            self.check_decimal(row[name+'_force_'+axis], sign*jump/h)
                            self.check_decimal(row[name+'_accel_'+axis], sign*edge/h)
                    self.check_decimal(row[name+'_force_loop'], 0)
                    self.check_decimal(row[name+'_circulation'], loop)
                    self.check_decimal(row[name+'_curl'], loop/h**2)

    def test_signs_and_mean_squares(self):
        for n, grid in self.grids.items():
            for k, floor in self.data['floors'].items():
                budget = grid['budget'][k]
                data = [[row[name+'_'+k] for row in self.rows[n]] for name in (*PARTS, 'added')]
                for label, i, j in (('contributions', 0, 1), ('temperature_vs_sum', 0, 2),
                                    ('quadrature_vs_sum', 1, 2)):
                    self.assertEqual(signs(list(zip(data[i], data[j], strict=True)), floor), budget[label])
                a, b, c = data
                cross = (sum(x*x for x in c)-sum(x*x for x in a+b))/n
                self.close(cross, budget['cross'])

    def test_statistics(self):
        previous = {}
        for n, grid in self.grids.items():
            for name, group in grid['stats'].items():
                for k, record in group.items():
                    if k in ('force', 'accel'):
                        rms = hypot(*(group[k+'_'+a]['rms'] for a in 'xy'))
                    else:
                        values = [float(row[name+'_'+k]) for row in self.rows[n]]
                        rms = sqrt(fsum(x*x for x in values)/n)
                        self.assertEqual((record['minimum'], record['maximum']), (min(values), max(values)))
                        self.assertEqual(values[record['argmin']], min(values))
                        self.assertEqual(values[record['argmax']], max(values))
                    self.close(rms, record['rms'])
                    if record['order'] is not None:
                        self.assertAlmostEqual(record['order'], log2(previous[name, k]/rms), places=12)
                    previous[name, k] = rms

    def test_point_bounds_and_cubic_scaling(self):
        point = self.data['point']
        old = json.loads((ROOT/'r332/controls.json').read_text())['point']
        self.close(sum(d['span'] for d in point['limits'].values()), old['endpoint_span'])
        for name, d in point['limits'].items():
            self.close(d['hot']-d['cold'], d['span'])
            self.close(2*sqrt(5)*abs(d['span'])/99.87, d['lower_bound'])
            self.assertEqual(d['resolved'], abs(d['span']) > self.data['floors']['pressure'])
            for values in point['shrinking'].values():
                for row in values:
                    self.close(row[name]['leading'], values[0][name]['leading']*row['scale']**3)
            fine = self.grids[256]['stats']
            self.assertGreater(fine[name+'_limit']['accel']['rms'], d['lower_bound'])
            for key in ('accel', 'curl'):
                discrepancy = fine[name+'_gap'][key]['rms']/fine[name][key]['rms']
                self.assertEqual(discrepancy < .01, self.data['close'][name][key])
