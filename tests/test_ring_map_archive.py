"""Reconstruct R353 from the saved measurements using only the standard library."""
import csv
import json
import math
import unittest
from collections import Counter
from itertools import product
from pathlib import Path

BASE = Path('docs/physics-first/r353')
ORIGINS = ('peak', 'line')
SIDES = ('facing', 'far')
FRACTIONS = (.25, .5, .75)


def read(path):
    with (BASE/path).open() as stream:
        return list(csv.DictReader(stream))


def key(row):
    return row['release'], float(row['fraction'])


def bounds(row, term):
    return tuple(float(row[p+term]) for p in ('low_', 'high_'))


def sign(x, e):
    if abs(x) <= 4*e:
        return 'unresolved'
    return 'negative' if x < 0 else 'positive'


def limits(values):
    values = list(values)
    return min(values), max(values)


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = json.loads((BASE/'controls.json').read_text())
        cls.gamma = {r['release']: r['gamma'] for r in cls.controls['geometry']}
        cls.rims = {(*key(r), r['side']): r for r in read('rims.csv')}
        cls.rows = read('comparison.csv')
        cls.budgets = {(*key(r), r['side'], r['origin'], r['resolution']): r
                       for r in read('budgets.csv')}
        cls.old = {key(r): r for r in read('../r352/comparison.csv')}
        cls.sides = {(*key(r), r['quantity']): r for r in read('../r352/sides.csv')}

    def test_outlines_and_circulation(self):
        self.assertEqual(len(self.gamma), 9)
        self.assertEqual(set(self.rims), set(product(self.gamma, FRACTIONS, SIDES)))
        settings = ['fine', 'angular_32', 'angular_64', 'radial_8', 'radial_12',
                    'digits_5', 'digits_9', 'source_128', 'source_256']
        self.assertEqual(set(self.budgets), set(product(self.gamma, FRACTIONS, SIDES,
                                                       ORIGINS, settings)))
        for side, archive in zip(SIDES, ('r349', 'r352'), strict=True):
            for old in read('../'+archive+'/budgets.csv'):
                if old['case'] != 'pair' or old['resolution'] not in settings:
                    continue
                r = self.budgets[*key(old), side, old['origin'], old['resolution']]
                self.assertEqual(r['normal_y'], '1' if side == 'facing' else '-1')
                self.assertEqual(r['level_s'], old['level_s'])
                self.assertLess(float(r['x_max_mm']), 0.)
                self.assertLess(float(r['rim_relative']), 1e-10)
                for area in ('area_mm2', 'oriented_mm2'):
                    self.assertAlmostEqual(float(r[area]), float(old['area_mm2']), delta=1e-9)
                if r['resolution'] != 'fine':
                    continue
                for term in ('circulation', 'interior'):
                    self.assertAlmostEqual(float(r[term])/self.gamma[r['release']],
                                           float(r['fraction']), delta=1e-9)
                for term in ('net', 'alt_net'):
                    self.assertAlmostEqual(float(r[term]), float(old['flow_mm2_s']), delta=2e-5)
                self.assertGreater(float(r['descent_scaled']), .02)
                self.assertGreater(float(r['condition']), .1)
                self.assertLess(float(r['drift']), 1e-8)
                self.assertLess(float(r['root_shift_rad']), 2e-5)

    def test_charges_and_both_origins(self):
        charges = {(*key(r), r['side'], r['term'], r['origin']): r for r in read('uncertainty.csv')}
        self.assertEqual(len(charges), 324)
        for idx, rim in self.rims.items():
            for term, floor in [('net', 2e-5), ('outward', .001), ('inward', .001)]:
                sums, values = [], []
                for origin in ORIGINS:
                    fine = self.budgets[*idx, origin, 'fine']
                    charge = charges[*idx, term, origin]
                    x = float(fine[term])
                    values.append(x)
                    expected = dict(floor=floor, independent=abs(x-float(fine['alt_'+term])),
                                    drift_or_roots=float(fine['drift' if term == 'net' else 'root_charge']))
                    for mid in ('source_256', 'angular_64', 'radial_12', 'digits_9'):
                        expected[mid.split('_')[0]] = abs(x-float(self.budgets[*idx, origin, mid][term]))
                    for name, value in expected.items():
                        self.assertEqual(value, float(charge[name]))
                        self.assertLessEqual(value, floor)
                    sums.append(math.fsum(expected.values()))
                    self.assertAlmostEqual(sums[-1], float(charge['subtotal']), delta=1e-15)
                self.assertEqual(values[0], float(rim[term]))
                error = max(sums)+abs(values[0]-values[1])
                self.assertAlmostEqual(error, float(rim['error_'+term]), delta=2e-13)

    def check_range(self, row, term, values):
        lo, hi = limits(values)
        a, b = bounds(row, term)
        self.assertAlmostEqual(a, lo, delta=2e-10)
        self.assertAlmostEqual(b, hi, delta=2e-10)
        x = float(row[term])
        self.assertTrue(a <= x <= b)
        e = max(x-a, b-x)
        self.assertEqual(e, float(row['error_'+term]))
        self.assertEqual(sign(x, e), row['sign_'+term])

    def test_flow_and_cancellation(self):
        for idx, r in self.rims.items():
            rate = self.sides[*idx[:2], 'flow_mm2_s']
            net = float(r['net'])
            self.assertAlmostEqual(float(r['outward'])-float(r['inward']), net, delta=1e-8)
            self.assertEqual(float(r['flow']), float(rate[idx[2]]))
            self.assertAlmostEqual(net, float(r['flow']), delta=float(r['error_discrepancy']))
            self.assertEqual(r['sign_net'], 'negative')
            gross = [a+b for a, b in product(bounds(r, 'outward'), bounds(r, 'inward'))]
            self.check_range(r, 'gross', gross)
            self.check_range(r, 'gross_to_net', (x/abs(y) for x, y in product(gross, bounds(r, 'net'))))
            self.assertAlmostEqual(float(r['gross_to_net']), float(r['gross'])/abs(net), delta=1e-10)

    def test_signed_identity(self):
        for r in self.rows:
            idx = key(r)
            old = self.old[idx]
            self.assertEqual(r['role'], old['role'])
            for p in ('', 'low_', 'high_'):
                self.assertEqual(r[p+'factor'], old[p+'factor'])
                self.assertEqual(r[p+'calibration_error'], old[p+'corrected_error'])
                for side in SIDES:
                    self.assertEqual(r[p+side], self.rims[*idx, side][p+'net'])
            visc = self.sides[*idx, 'viscous_mm2_s']
            effect = self.sides[*idx, 'area_rate_mm2_s']
            self.assertEqual(float(r['effect']), float(effect['effect']))
            self.assertEqual(float(r['viscous']), float(visc['contrast']))
            self.assertAlmostEqual(float(r['error_viscous']), float(visc['error_contrast']), delta=1e-13)
            self.assertAlmostEqual(float(r['error_effect']), float(effect['error_effect']), delta=1e-13)
            f, b = (float(r[k]) for k in SIDES)
            m = float(old['factor'])*(f-b)
            self.assertEqual(m, float(r['estimate']))
            self.assertEqual(m-float(effect['effect']), float(r['residual']))
            expected = float(old['corrected_error'])-float(old['factor'])*float(visc['contrast'])
            self.assertAlmostEqual(float(r['residual']), expected, delta=1e-11)
            self.assertTrue(float(r['low_closure']) <= 0 <= float(r['high_closure']))

    def test_all_interval_corners(self):
        for r in self.rows:
            for target, a, b in [('contrast', 'facing', 'far'), ('residual', 'estimate', 'effect'),
                                 ('reconstructed', 'calibration_error', 'omitted'),
                                 ('closure', 'residual', 'reconstructed')]:
                self.check_range(r, target, (x-y for x, y in product(bounds(r, a), bounds(r, b))))
            for target, term in [('estimate', 'contrast'), ('omitted', 'viscous')]:
                self.check_range(r, target, (k*x for k, x in product(bounds(r, 'factor'), bounds(r, term))))
            for term, pct, scale in [('residual', 'pct', 100), ('calibration_error', 'calibration_pct', 100),
                                     ('omitted', 'omission_pct', -100)]:
                self.check_range(r, pct, (scale*x/y for x, y in product(bounds(r, term), bounds(r, 'effect'))))
                self.assertAlmostEqual(float(r[pct]), scale*float(r[term])/float(r['effect']), places=12)
            lo, hi = bounds(r, 'pct')
            absolute = [abs(lo), abs(hi)]
            if lo <= 0 <= hi:
                absolute.append(0.)
            self.check_range(r, 'abs_pct', absolute)
            self.check_range(r, 'margin', (1-x for x in absolute))
            self.assertAlmostEqual(float(r['margin']), 1-abs(float(r['pct'])), places=13)
            self.assertEqual(r['decision'], dict(positive='pass', negative='fail',
                                                 unresolved='unresolved')[r['sign_margin']])

    def test_inventory_and_decisions(self):
        self.assertEqual(len(self.rows), 27)
        self.assertEqual({key(r) for r in self.rows}, set(product(self.gamma, FRACTIONS)))
        self.assertEqual(Counter(r['role'] for r in self.rows),
                         dict(transfer=24, nominal_control=2, calibration=1))
        self.assertEqual([key(r) for r in self.rows if r['decision'] != 'pass'], [('gap_low', .75)])
        self.assertEqual([key(r) for r in self.rows if r['sign_residual'] == 'unresolved'],
                         [(k, .5) for k in ('nominal', 'gamma_low', 'gamma_high', 'core_low')])

    def test_reported_rates_and_transfer_counts(self):
        report = (BASE.parent/'RING_MAP.md').read_text()
        labels = ('Nominal', 'Circulation −10%', 'Circulation +10%', 'Core 1.8 mm',
                  'Core 2.2 mm', 'Gap 7 mm', 'Gap 9 mm', 'Tilt 25°', 'Tilt 35°')
        half = [r for r in self.rows if float(r['fraction']) == .5]
        for name, r in zip(labels, half, strict=True):
            rates = [f"{float(r[k]):.4f}".replace('-', '−') for k in (*SIDES, 'estimate', 'effect')]
            upper = math.ceil(1000*float(r['high_abs_pct']))/1000
            self.assertIn('| '+' | '.join([name, *rates, f'{upper:.3f}%'])+' |', report)
        for f in FRACTIONS:
            group = [r for r in self.rows if float(r['fraction']) == f and r['role'] == 'transfer']
            counts = Counter(r['decision'] for r in group)
            top = max(group, key=lambda r: float(r['abs_pct']))
            name = {'gap_low': '7 mm', 'gap_high': '9 mm'}[top['release']]
            self.assertIn(f"| {f:.0%} | {counts['pass']} | {counts['fail']} | {counts['unresolved']} "
                          f"| {float(top['abs_pct']):.3f}% | {name} |", report)
        miss, = [r for r in self.rows if r['decision'] == 'fail']
        self.assertGreater(float(miss['low_abs_pct']), 1.355)
        self.assertLess(max(float(r['high_abs_pct']) for r in half), .940)
        for term in ('residual', 'omitted', 'effect', 'estimate', 'calibration_error'):
            self.assertIn(f"{abs(float(miss[term])):.4f}", report)
