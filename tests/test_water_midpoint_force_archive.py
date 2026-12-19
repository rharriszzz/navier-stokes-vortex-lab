"""Independent checks of R332's signed data, using only the standard library."""
import csv
from decimal import Decimal as D, localcontext
import json
from math import fsum, hypot, isclose, log2, sqrt
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'
N = (64, 128, 256)
NAMES = ('full', 'added', 'midpoint')


def table(name):
    with (ROOT/name/'phases.csv').open() as stream:
        return [{k: D(v) for k, v in row.items()} for row in csv.DictReader(stream)]


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT/'r332/controls.json').read_text())
        cls.rows = table('r332')
        cls.ref = table('r325')
        cls.grids = {g['n']: g for g in cls.data['grids']}

    def setUp(self):
        self.enterContext(localcontext()).prec = 72

    def close(self, a, b):
        self.assertTrue(isclose(a, b, rel_tol=1.e-13, abs_tol=1.e-28), (a, b))

    def test_order_and_reference(self):
        self.assertEqual(list(self.grids), list(N))
        expected = [(n, k) for n in N for k in range(n)]
        for table_rows in (self.rows, self.ref):
            self.assertEqual([(r['n'], r['phase']) for r in table_rows], expected)
        for r, ref, old in zip(self.rows, self.ref, table('r328'), strict=True):
            self.assertEqual(r['full_pressure'], ref['bias'])
            for key in self.data['floors'].keys()-{'pressure'}:
                self.assertEqual(r['full_'+key], old[key])

    def test_offline_pressure(self):
        old = table('r331')
        self.assertEqual([k for k, row in enumerate(old) if abs(row['original_change']) >= D('1e-5')],
                         [62, 66])
        for n, grid in self.grids.items():
            values = [r for r in self.rows if r['n'] == n]
            checks = grid['checks']['pressure']
            self.assertTrue(checks['passed'])
            for k, r in enumerate(values):
                p, a, b = (r[key] for key in ('midpoint_pressure', 'offline_direct', 'offline_packed'))
                self.assertLess(abs(b-a-r['repacking']), D('1e-45'))
                self.assertLess(abs(a-p-r['conversion']-r['backend']), D('1e-45'))
                self.assertLess(max(abs(a-p), abs(b-p), abs(b-a)), D('1e-5'))
                if n == 128:
                    self.assertEqual([float(p), float(a), float(b)],
                                     [float(old[k][key]) for key in
                                      ('unrounded', 'direct_pressure', 'packed_pressure')])
            changes = [float(r['repacking']) for r in values]
            worst = checks['worst_Pa']['change']
            self.assertEqual([k for k, v in enumerate(changes) if abs(v) == max(map(abs, changes))],
                             worst['phases'])
            self.assertEqual([changes[k] for k in worst['phases']], worst['signed'])

    def test_all_oriented_edges(self):
        for n in N:
            rows = [r for r in self.rows if r['n'] == n]
            rho = [r['rho'] for r in self.ref if r['n'] == n]
            h = D('.1')/n
            for name in NAMES:
                p = [r[name+'_pressure'] for r in rows]
                for i, r in enumerate(rows):
                    loop = D(0)
                    for u, v in ((0, 1), (1, 3), (3, 2), (2, 0)):
                        j, k = (i+u) % n, (i+v) % n
                        jump = p[j]-p[k]
                        contribution = 2*jump/(rho[j]+rho[k])
                        loop += contribution
                        if u == 0 or v == 0:
                            axis, direction = ('x', 1) if u == 0 else ('y', -1)
                            self.assertLess(abs(jump/h-direction*r[name+'_force_'+axis]), D('1e-40'))
                            self.assertLess(abs(contribution/h-direction*r[name+'_accel_'+axis]), D('1e-40'))
                    self.assertLess(abs(r[name+'_force_loop']), D('1e-40'))
                    self.assertLess(abs(loop-r[name+'_circulation']), D('1e-40'))
                    self.assertLess(abs(loop/h**2-r[name+'_curl']), D('1e-40'))

    def test_signs_cross_terms_and_gaps(self):
        for n, grid in self.grids.items():
            rows = [r for r in self.rows if r['n'] == n]
            for key, floor in self.data['floors'].items():
                stats = grid['budget'][key]
                products, opposite, reverse = [], 0, 0
                for r in rows:
                    a, b, c = (r[name+'_'+key] for name in NAMES)
                    self.assertLess(abs(a+b-c), D('1e-40'))
                    products.append(2*a*b)
                    opposite += min(abs(a), abs(b)) > floor and a*b < 0
                    reverse += min(abs(a), abs(c)) > floor and a*c < 0
                    if key != 'pressure':
                        for name in ('midpoint', 'added'):
                            delta = r[name+'_'+key]-r['limit_'+key]
                            self.assertLess(abs(delta-r[name+'_gap_'+key]), D('1e-40'))
                self.assertEqual(opposite, stats['full_vs_added']['opposite'])
                self.assertEqual(reverse, stats['full_vs_midpoint']['opposite'])
                self.close(sum(products)/n, stats['cross'])

    def test_rms_extrema_and_orders(self):
        previous = {}
        for n, grid in self.grids.items():
            rows = [r for r in self.rows if r['n'] == n]
            for name, group in grid['stats'].items():
                for key, stats in group.items():
                    if key in ('force', 'accel'):
                        rms = hypot(*(group[key+'_'+axis]['rms'] for axis in 'xy'))
                    else:
                        values = [float(r[name+'_'+key]) for r in rows]
                        self.assertEqual((min(values), max(values)),
                                         (stats['minimum'], stats['maximum']))
                        rms = sqrt(fsum(v*v for v in values)/n)
                    self.close(rms, stats['rms'])
                    if stats['order'] is not None:
                        self.assertAlmostEqual(log2(previous[name, key]/rms), stats['order'], places=12)
                    previous[name, key] = rms

    def test_limit_and_resolution(self):
        point = self.data['point']
        lower = 2*sqrt(5)*point['endpoint_span']/99.87
        self.close(lower, point['limiting_accel_lower_bound'])
        for grid in self.grids.values():
            self.assertGreater(grid['stats']['limit']['accel']['rms'], lower)
        fine = self.grids[256]['stats']
        for key in ('accel', 'curl'):
            gap = fine['added_gap'][key]['rms']/fine['added'][key]['rms']
            self.assertEqual(self.data['close'][key], gap < .01)
