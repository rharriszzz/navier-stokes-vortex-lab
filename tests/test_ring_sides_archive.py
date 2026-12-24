"""Reconstruct the comparison from saved measurements without the field solver."""
import csv
import json
import math
import unittest
from collections import defaultdict
from itertools import product
from pathlib import Path

BASE = Path('docs/physics-first/r351')
TOTAL = 'area_rate_mm2_s'
TERMS = (TOTAL, 'flow_mm2_s', 'viscous_mm2_s')
CASES = {'facing': ('facing', '1'), 'far': ('far', '1'),
         'isolated_facing': ('facing', '0'), 'isolated_far': ('far', '0')}


def read(name):
    with (BASE/name).open() as handle:
        return list(csv.DictReader(handle))


def sign(value, error):
    if 4*error >= abs(value):
        return 'unresolved'
    return 'positive' if value > 0 else 'negative'


def index(row):
    return tuple(row[k] for k in ('gap_mm', 'fraction', 'side', 'paired', 'origin'))


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.budgets = read('budgets.csv')
        cls.fine = {index(r): r for r in cls.budgets if r['resolution'] == 'fine'}
        cls.errors = read('uncertainty.csv')
        cls.rows = read('comparison.csv')
        cls.checks = json.loads((BASE/'controls.json').read_text())

    def test_full_refinements_and_brackets(self):
        expected = {'fine', 'source_128', 'source_256', 'angular_32', 'angular_64',
                    'radial_8', 'radial_12', 'divisor_32', 'divisor_64', 'digits_5', 'digits_9'}
        groups = defaultdict(set)
        for r in self.budgets:
            groups[index(r)].add(r['resolution'])
            self.assertTrue(float(r['low_residual']) > 0 > float(r['high_residual']))
            self.assertGreater(float(r['min_descent_scaled']), .02)
            self.assertGreater(float(r['condition']), .1)
        self.assertEqual(len(self.budgets), 528)
        self.assertEqual(len(self.fine), 48)
        self.assertTrue(all(group == expected for group in groups.values()))

    def test_lab_control_and_independent_rates(self):
        lab = self.checks['laboratory']
        self.assertEqual(len(lab), 48)
        for check in lab:
            key = tuple(str(check[k]) for k in ('gap_mm', 'fraction', 'side', 'paired', 'origin'))
            r = self.fine[key]
            self.assertAlmostEqual(check['lab_flux']/.0036, float(r['fraction']), delta=1e-9)
            self.assertLess(check['lab_x_max_mm'], 0)
            self.assertAlmostEqual(check['lab_area_mm2'], float(r['area_mm2']), delta=1e-9)
            self.assertAlmostEqual(check['lab_strain_mm2_s'], float(r[TERMS[1]]), delta=2e-5)
            for term in TERMS:
                self.assertAlmostEqual(float(r[term]), float(r['loop_'+term]), delta=2e-5)
            for term, limit in [('drift_mm2_s', 1e-8), ('level_drift_s2', 1e-6),
                                ('rim_error', 1e-10), ('edge_error_s', .02), ('slope_relative', 1e-8)]:
                self.assertLess(float(r[term]), limit)

    def test_geometry_and_references(self):
        self.assertEqual(len(self.checks['gaussian']), 3)
        self.assertEqual(len(self.checks['geometry']), 8)
        for g in self.checks['geometry']:
            y = 1 if g['side'] == 'facing' else -1
            self.assertEqual(g['normal'], [0, y, 0])
            for xy in g['peak_offsets_a'].values():
                self.assertLessEqual(math.hypot(*xy), .04)
        references = self.checks['references']
        for ref, count in [('R339', 24), ('placement', 12), ('opposite', 12)]:
            self.assertEqual(sum(r['source'] == ref for r in references), count)
        for r in references:
            self.assertLess(r[TOTAL], 2e-5)

    def test_both_origins_all_charges_and_signs(self):
        self.assertEqual(len(self.errors), 408)
        terms = defaultdict(dict)
        for charge in self.errors:
            terms[index(charge)][charge['term']] = charge
        for r in self.rows:
            q = r['quantity']
            for label, location in CASES.items():
                key = (r['gap_mm'], r['fraction'], *location)
                value = float(self.fine[key+('peak',)][q])
                other = float(self.fine[key+('line',)][q])
                self.assertEqual(float(r[label]), value)
                sums = []
                for origin in ('peak', 'line'):
                    entries = terms[key+(origin,)]
                    self.assertEqual(set(entries), {'floor', 'drift', 'independent', 'source',
                                                    'angular', 'radial', 'digits', 'divisor'})
                    self.assertEqual(float(entries['floor'][q]), 2e-5)
                    self.assertTrue(all(float(e[q]) >= 0 for e in entries.values()))
                    sums.append(math.fsum(float(e[q]) for e in entries.values()))
                shift = float(terms[key+('both',)]['origin_shift'][q])
                self.assertAlmostEqual(shift, abs(value-other), delta=1e-14)
                error = max(sums)+shift
                self.assertAlmostEqual(float(r['error_'+label]), error, delta=1e-16)
                self.assertEqual(r['sign_'+label], sign(value, error))

    def test_signed_contrasts_and_both_bias_estimates(self):
        pairs = [('effect', 'facing', 'isolated_facing'), ('contrast', 'facing', 'far'),
                 ('isolation_delta', 'isolated_facing', 'isolated_far'), ('far_effect', 'far', 'isolated_far'),
                 ('bias', 'contrast', 'effect'), ('direct', 'isolated_facing', 'far')]
        for r in self.rows:
            for name, first, second in pairs:
                value = float(r[first])-float(r[second])
                error = float(r['error_'+first])+float(r['error_'+second])
                self.assertEqual(float(r[name]), value)
                self.assertEqual(float(r['error_'+name]), error)
                self.assertEqual(r['sign_'+name], sign(value, error))
            bias = float(r['bias'])
            self.assertAlmostEqual(bias, float(r['direct']), delta=1e-10)
            self.assertAlmostEqual(bias, float(r['isolation_delta'])-float(r['far_effect']), delta=1e-10)
            for origin in ('peak', 'line'):
                self.assertAlmostEqual(float(r['loop_bias_'+origin]), bias, delta=4e-5)

    def test_denominator_and_percent_bounds(self):
        self.assertEqual(len(self.rows), 18)
        keys = {(float(r['gap_mm']), float(r['fraction']), r['quantity']) for r in self.rows}
        self.assertEqual(keys, set(product((8., 9.), (.25, .5, .75), TERMS)))
        for r in self.rows:
            if r['sign_effect'] == 'unresolved':
                self.assertFalse(r['relative_pct'])
                self.assertFalse(r['worst_abs_pct'])
                continue
            e, b = float(r['effect']), float(r['bias'])
            de, db = float(r['error_effect']), float(r['error_bias'])
            self.assertGreater(abs(e), 4*de)
            worst = 100*(abs(b)+db)/(abs(e)-de)
            self.assertAlmostEqual(float(r['worst_abs_pct']), worst)
            self.assertAlmostEqual(float(r['relative_pct']), 100*b/e)
            self.assertAlmostEqual(float(r['error_relative_pct']), worst-abs(100*b/e))
            if r['quantity'] == TOTAL:
                self.assertLess(worst, 25)
                self.assertEqual(r['sign_contrast'], r['sign_effect'])
                self.assertEqual(r['approximate'], 'yes')

    def test_report_rows_and_captured_shares(self):
        report = (BASE.parent/'RING_SIDES.md').read_text()
        keys = ('isolated_facing', 'facing', 'far', 'effect', 'contrast', 'bias')
        for r in self.rows:
            if r['quantity'] != TOTAL:
                continue
            row = f"| {float(r['gap_mm']):.0f} mm | {float(r['fraction']):.0%} | "
            row += ' | '.join(f'{float(r[k]):+.3f}'.replace('-', '−') for k in keys)
            row += f" | {-float(r['relative_pct']):.2f}% |"
            self.assertIn(row, report)
            self.assertEqual(r['sign_bias'], 'positive')
            self.assertLess(float(r['error_bias']), .000082)
            self.assertLess(float(r['error_relative_pct']), .0025)
            self.assertLess(float(r['worst_abs_pct']), 7.38)
            if float(r['fraction']) == .5:
                self.assertIn(f"{float(r['contrast'])/float(r['effect']):.2%}", report)
