"""Independent arithmetic, coverage and decision checks for the archived release study."""
import csv
from itertools import product
import json
import math
from pathlib import Path
import unittest


DATA = Path('docs/physics-first')
FRACTIONS = (.25, .5, .75)
MODES = ('isolated', 'pair')
ORIGINS = ('peak', 'line')
LIMITS = dict(area_rate_mm2_s=2e-5, speed_mm_s=2e-6, level_rate_s2=.001,
              flow_mm2_s=2e-5, viscous_mm2_s=2e-5)
ORDERS = dict(source=(128, 256), radial=(8, 12), angular=(32, 64), digits=(5, 9), divisor=(32, 64))


def read(path):
    with (DATA/path).open() as handle:
        return list(csv.DictReader(handle))


def index(name, *keys):
    table = {}
    for record in read(f'r349/{name}.csv'):
        key = (record['release'], float(record['fraction']), record['case'],
               *(record[k] for k in keys))
        if key in table:
            raise ValueError(f'duplicate {key}')
        table[key] = {k: v if k.startswith('sign_') else float(v) for k, v in record.items()
                      if k not in ('release', 'case', 'fraction', *keys)}
    return table


def decision(value, error):
    if abs(value) <= 4*error:
        return 'unresolved'
    return 'negative' if value < 0 else 'positive'


class SensitivityArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = json.loads((DATA/'r349/controls.json').read_text())
        cls.geometry = cls.controls['geometry']
        cls.budgets = index('budgets', 'origin', 'resolution')
        cls.rates = index('rates')
        cls.costs = index('uncertainty', 'origin', 'term')

    def test_exact_releases_and_peaks(self):
        rows = read('ring-experiment/sensitivity.csv')
        self.assertEqual(len(self.geometry), 9)
        for (label, case), saved in zip(self.geometry.items(), rows, strict=True):
            self.assertEqual(label.split('_')[0], saved['varied'])
            for k in ('gap', 'core', 'gamma', 'tilt'):
                self.assertEqual(case[k], float(saved[k]))
            self.assertEqual(case['gap_a'], case['gap']/case['core'])
            self.assertGreater(case['min_midplane_mm'], 0)
            self.assertGreater(case['inner_min'], .81)
            self.assertLess(case['outer_max'], .21)
            self.assertGreater(min(case[k] for k in ('descent_inner', 'descent_outer')), .02)
            for mode in MODES:
                p = self.controls['peaks'][label][mode]
                self.assertLess(math.hypot(*p['offset_a']), .04)
                exact, fd = p['rates_s'][1], p['fd_peak_s']
                self.assertLess(max(abs(x-exact) for x in fd), .02)
                error = 1e-6 + abs(exact-p['source_peak_s'][1])
                if mode == 'pair':
                    self.assertEqual(p['saved_peak_s'], float(saved['peak_net']))
                    error += abs(exact-p['saved_peak_s'])
                    self.assertEqual(p['sign'], decision(p['saved_peak_s'], p['error_s']))
                error += abs(exact-fd[-1]) + abs(fd[-1]-fd[-2])
                self.assertEqual(error, p['error_s'])
                self.assertEqual(p['sign'], decision(exact, error))

    def test_all_quadratures_and_fine_budgets(self):
        settings = ['fine'] + [f'{k}_{v}' for k, values in ORDERS.items() for v in values]
        self.assertEqual(set(self.budgets), set(product(self.geometry, FRACTIONS, MODES, ORIGINS, settings)))
        for (release, f, mode, origin, order), b in self.budgets.items():
            self.assertTrue(all(map(math.isfinite, b.values())))
            self.assertGreater(b['low_residual'], 0)
            self.assertLess(b['high_residual'], 0)
            self.assertGreater(b['condition'], .1)
            self.assertGreater(b['min_descent_scaled'], .02)
            self.assertLessEqual(b['x_max_mm'], -self.geometry[release]['min_midplane_mm'])
            a, radius = b['area_rate_mm2_s'], b['radius_mm']
            self.assertAlmostEqual(math.pi*radius**2, b['area_mm2'], places=12)
            self.assertAlmostEqual(a, b['speed_mm_s']*2*math.pi*radius, places=12)
            self.assertAlmostEqual(a, b['flow_mm2_s']+b['viscous_mm2_s'], places=12)
            for prefix in ('', 'loop_'):
                flow = b['loop_flow'] if prefix else b['stretch']+b['advection']
                self.assertAlmostEqual(b[prefix+'flow_mm2_s'], -1e6*flow/b['level_s'], places=12)
                self.assertAlmostEqual(b[prefix+'viscous_mm2_s'],
                                       -1e6*b[prefix+'diffusion']/b['level_s'], places=12)
            if order == 'fine':
                gamma = self.geometry[release]['gamma']
                for x, y in ((b['flux'], b['loop']), (b['flux'], f*gamma), (b['loop'], f*gamma)):
                    self.assertLess(abs(x-y), 1e-9*gamma)
                self.assertLess(abs(b['area_mm2']-b['loop_area_mm2']), 1e-9)
                for k, tol in dict(rim_error=1e-10, slope_relative=1e-8, edge_error_s=.02,
                                   drift_mm2_s=1e-8, level_drift_s2=1e-6).items():
                    self.assertTrue(0 <= b[k] < tol)
                for k, tol in LIMITS.items():
                    self.assertLess(abs(b[k]-b['loop_'+k]), tol)

    def test_origin_and_refinement_charges(self):
        self.assertEqual(len(self.costs), 918)
        for key in product(self.geometry, FRACTIONS, MODES):
            for k, limit in LIMITS.items():
                values, totals = [], []
                for origin in ORIGINS:
                    idx = (*key, origin)
                    b = self.budgets[idx+('fine',)]
                    values.append(b[k])
                    charges = {t: self.costs[idx+(t,)][k] for t in ('floor', 'drift', 'independent', *ORDERS)}
                    self.assertEqual(charges['floor'], limit)
                    factor = 2*math.pi*b['radius_mm'] if k == 'speed_mm_s' else 1.
                    drift = b['level_drift_s2'] if k == 'level_rate_s2' else b['drift_mm2_s']/factor
                    self.assertEqual(charges['drift'], drift)
                    if k in ('area_rate_mm2_s', 'speed_mm_s'):
                        flow = b['stretch']+b['advection']
                        split = abs(flow-b['loop_flow']) + abs(b['diffusion']-b['loop_diffusion'])
                        independent = split*1e6/b['level_s'] + abs(b['loop_area_rate_mm2_s']
                                      + 1e6*(b['loop_flow']+b['loop_diffusion'])/b['level_s'])
                        independent /= factor
                    else:
                        independent = abs(b[k]-b['loop_'+k])
                    self.assertEqual(charges['independent'], independent)
                    self.assertLess(independent, limit)
                    for axis, (_, mid) in ORDERS.items():
                        other = self.budgets[idx+(f'{axis}_{mid}',)]
                        name = 'loop_'+k if axis == 'divisor' else k
                        self.assertEqual(charges[axis], abs(b[name]-other[name]))
                        self.assertLess(charges[axis], limit)
                    totals.append(math.fsum(charges.values()))
                shift = abs(values[0]-values[1])
                self.assertEqual(shift, self.costs[key+('both', 'origin_shift')][k])
                self.assertLess(shift, limit)
                self.assertEqual(self.rates[key][k], values[0])
                self.assertTrue(math.isclose(self.rates[key]['error_'+k], shift+max(totals), rel_tol=2e-15))

    def test_signs_and_differences(self):
        self.assertEqual(len(self.rates), 81)
        for release, f in product(self.geometry, FRACTIONS):
            single, pair, diff = [self.rates[release, f, m] for m in (*MODES, 'difference')]
            for k in LIMITS:
                self.assertEqual(diff[k], pair[k]-single[k])
                self.assertEqual(diff['error_'+k], pair['error_'+k]+single['error_'+k])
                for row in (single, pair, diff):
                    self.assertEqual(row['sign_'+k], decision(row[k], row['error_'+k]))

    def test_reference_placements_and_gaussian(self):
        self.assertEqual(len(self.controls['references']), 48)
        prior = read('r339/budgets.csv')
        for check in self.controls['references']:
            name, mode, f, origin = (check[k] for k in ('release', 'case', 'fraction', 'origin'))
            row = self.budgets[name, f, mode, origin, 'fine']
            if check['source'] == 'R339':
                gap = self.geometry[name]['gap']*1000
                other, = [r for r in prior if r['resolution'] == 'fine' and float(r['gap_mm']) == gap
                          and int(r['paired']) == (mode == 'pair') and r['origin'] == origin
                          and float(r['fraction']) == f]
            else:
                self.assertEqual(mode, 'isolated')
                other = self.budgets['nominal', f, mode, origin, 'fine']
            for k, tol in dict(LIMITS, area_mm2=1e-9, level_s=1e-8).items():
                self.assertLess(check[k], tol)
                if k in other:
                    self.assertEqual(abs(row[k]-float(other[k])), check[k])
        self.assertEqual(len(self.controls['gaussian']), 15)
        for row in self.controls['gaussian']:
            analytic = -4*1.0034*math.pi*math.log1p(-row['fraction'])
            for k in ('area_rate_mm2_s', 'loop_area_rate_mm2_s'):
                self.assertLess(abs(row[k]-analytic), 2e-5)

    def test_fixed_geometry_circulation_scaling(self):
        self.assertEqual(len(self.controls['scaling']), 24)
        for name, f, mode, origin in product(('gamma_low', 'gamma_high'), FRACTIONS, MODES, ORIGINS):
            base, test = [self.budgets[k, f, mode, origin, 'fine'] for k in ('nominal', name)]
            factor = self.geometry[name]['gamma']/self.geometry['nominal']['gamma']
            for k, power in [('stretch', 2), ('advection', 2), ('loop_flow', 2), ('diffusion', 1),
                             ('loop_diffusion', 1), ('flux', 1), ('loop', 1)]:
                self.assertLess(abs(test[k]-base[k]*factor**power), 1e-11)
            self.assertLess(abs(test['area_mm2']-base['area_mm2']), 1e-9)
            self.assertLess(abs(test['level_s']-factor*base['level_s']), 1e-8)
            self.assertLess(abs(test['flow_mm2_s']-factor*base['flow_mm2_s']), 2e-5)
            self.assertLess(abs(test['viscous_mm2_s']-base['viscous_mm2_s']), 2e-5)

    def test_report_and_peak_agreement(self):
        report = (DATA/'RING_SENSITIVITY.md').read_text()
        rows = [line.strip('|').split('|') for line in report.splitlines() if line.startswith('| ')
                and not line.startswith('| Change from nominal')]
        self.assertEqual(len(rows), 18)
        shrinking = set()
        for i, name in enumerate(self.geometry):
            single, pair, diff = [self.rates[name, .5, m] for m in (*MODES, 'difference')]
            peak = self.controls['peaks'][name]['pair']
            budget = [single['area_rate_mm2_s'], pair['flow_mm2_s'], pair['viscous_mm2_s'],
                      pair['area_rate_mm2_s'], diff['area_rate_mm2_s']]
            paired = [self.rates[name, f, 'pair'] for f in FRACTIONS]
            rates = [row['area_rate_mm2_s'] for row in paired] + [peak['saved_peak_s']]
            for cells, values in ((rows[i], budget), (rows[i+9], rates)):
                self.assertEqual([c.strip() for c in cells[1:]],
                                 [f'{v:+.3f}'.replace('-', '−') for v in values])
            for f, row in zip(FRACTIONS, paired, strict=True):
                self.assertEqual(self.rates[name, f, 'isolated']['sign_area_rate_mm2_s'], 'positive')
                self.assertEqual(self.rates[name, f, 'difference']['sign_area_rate_mm2_s'], 'negative')
                self.assertLess(row['error_area_rate_mm2_s'], .000021)
                self.assertLess(self.rates[name, f, 'difference']['error_area_rate_mm2_s'], .000041)
                if row['sign_area_rate_mm2_s'] == 'negative':
                    shrinking.add(name)
                    self.assertEqual(peak['sign'], 'positive')
                else:
                    self.assertEqual(row['sign_area_rate_mm2_s'], 'positive')
                    self.assertEqual(peak['sign'], 'negative')
        self.assertEqual(set(self.geometry)-shrinking, {'gap_high', 'tilt_low', 'core_low'})
