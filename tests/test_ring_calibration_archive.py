"""Independent checks on the measurements and all interval endpoints, without NumPy."""
import csv
import json
import math
import unittest
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

BASE = Path('docs/physics-first/r352')
TOTAL = 'area_rate_mm2_s'
TERMS = (TOTAL, 'flow_mm2_s', 'viscous_mm2_s')
ORIGINS = ('peak', 'line')


def read(name):
    with (BASE/name).open() as handle:
        return list(csv.DictReader(handle))


def key(r):
    return r['release'], float(r['fraction']), r['case']


def sign(value, error):
    if abs(value) <= 4*error:
        return 'unresolved'
    return 'positive' if value > 0 else 'negative'


def ends(r, k):
    x, e = float(r[k]), float(r['error_'+k])
    return x-e, x+e


def span(values):
    values = list(values)
    return min(values), max(values)


def magnitude(bounds):
    lo, hi = span(map(abs, bounds))
    return (0 if bounds[0] <= 0 <= bounds[1] else lo), hi


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.budgets = read('budgets.csv')
        cls.fine = {(*key(r), r['origin']): r for r in cls.budgets if r['resolution'] == 'fine'}
        cls.checks = json.loads((BASE/'controls.json').read_text())
        cls.far = {key(r): r for r in read('far.csv')}
        cls.facing = {key(r): r for r in read('../r349/rates.csv')}
        cls.sides = read('sides.csv')
        cls.rows = read('comparison.csv')

    def test_geometry_controls_and_refinements(self):
        expected = {'fine', 'source_128', 'source_256', 'angular_32', 'angular_64',
                    'radial_8', 'radial_12', 'divisor_32', 'divisor_64', 'digits_5', 'digits_9'}
        groups = defaultdict(set)
        for r in self.budgets:
            groups[(*key(r), r['origin'])].add(r['resolution'])
            self.assertTrue(float(r['low_residual']) > 0 > float(r['high_residual']))
            self.assertGreater(float(r['min_descent_scaled']), .02)
            self.assertGreater(float(r['condition']), .1)
        self.assertEqual((len(self.budgets), len(self.fine), len(self.far)), (1188, 108, 54))
        self.assertTrue(all(group == expected for group in groups.values()))
        self.assertEqual(len(self.checks['gaussian']), 15)
        self.assertEqual(len(self.checks['geometry']), 18)
        for g in self.checks['geometry']:
            self.assertEqual(g['normal'], [0, -1, 0])
            self.assertGreater(g['bounds']['right_min_a'], .015/g['core']+1.44)
            for xy in g['peak_offsets_a'].values():
                self.assertLessEqual(math.hypot(*xy), .04)
        refs = self.checks['references']
        self.assertEqual(Counter(r['source'] for r in refs), dict(r349=54, r351=24))
        self.assertEqual(len(self.checks['scaling']), 24)
        for r in refs+self.checks['scaling']:
            for term in TERMS:
                self.assertLess(r[term], 2e-5)
            self.assertLess(r['area_mm2'], 1e-9)
            self.assertLess(r['level_s'], 1e-8)

    def test_independent_laboratory_rates(self):
        gamma = {r['release']: r['gamma'] for r in self.checks['geometry']}
        self.assertEqual(len(self.checks['laboratory']), 108)
        for lab in self.checks['laboratory']:
            r = self.fine[(*key(lab), lab['origin'])]
            for flux in (lab['lab_flux'], float(r['loop']), float(r['flux'])):
                self.assertAlmostEqual(flux/gamma[r['release']], lab['fraction'], delta=1e-9)
            self.assertLess(lab['lab_x_max_mm'], 0)
            self.assertAlmostEqual(lab['lab_area_mm2'], float(r['area_mm2']), delta=1e-9)
            self.assertAlmostEqual(lab['lab_strain_mm2_s'], float(r['flow_mm2_s']), delta=2e-5)
            for term in TERMS:
                self.assertAlmostEqual(float(r[term]), float(r['loop_'+term]), delta=2e-5)
            for term, limit in [('drift_mm2_s', 1e-8), ('level_drift_s2', 1e-6),
                                ('rim_error', 1e-10), ('edge_error_s', .02), ('slope_relative', 1e-8)]:
                self.assertLess(float(r[term]), limit)

    def test_error_charges(self):
        charges = defaultdict(dict)
        for r in read('uncertainty.csv'):
            charges[(*key(r), r['origin'])][r['term']] = r
        for idx, summary in self.far.items():
            for q in (*TERMS, 'level_rate_s2', 'speed_mm_s'):
                x, y = (float(self.fine[(*idx, o)][q]) for o in ORIGINS)
                self.assertEqual(float(summary[q]), x)
                sums = []
                for origin in ORIGINS:
                    terms = charges[(*idx, origin)]
                    self.assertEqual(set(terms), {'floor', 'drift', 'independent', 'source',
                                                  'angular', 'radial', 'digits', 'divisor'})
                    floor = {'level_rate_s2': 1e-3, 'speed_mm_s': 2e-6}.get(q, 2e-5)
                    self.assertEqual(float(terms['floor'][q]), floor)
                    self.assertTrue(all(0 <= float(r[q]) <= floor for r in terms.values()))
                    sums.append(math.fsum(float(r[q]) for r in terms.values()))
                self.assertEqual(float(charges[(*idx, 'both')]['origin_shift'][q]), abs(x-y))
                self.assertAlmostEqual(float(summary['error_'+q]), max(sums)+abs(x-y), delta=1e-16)

    def test_signed_differences(self):
        self.assertEqual(len(self.sides), 81)
        for r in self.sides:
            q = r['quantity']
            for name, data, case in [('facing', self.facing, 'pair'), ('far', self.far, 'pair'),
                                     ('isolated_facing', self.facing, 'isolated'),
                                     ('isolated_far', self.far, 'isolated')]:
                row = data[r['release'], float(r['fraction']), case]
                self.assertEqual(float(r[name]), float(row[q]))
                self.assertEqual(float(r['error_'+name]), float(row['error_'+q]))
            for name, first, second in [('effect', 'facing', 'isolated_facing'),
                                        ('contrast', 'facing', 'far'), ('bias', 'contrast', 'effect'),
                                        ('far_effect', 'far', 'isolated_far'),
                                        ('direct', 'isolated_facing', 'far')]:
                x = float(r[first])-float(r[second])
                e = float(r['error_'+first])+float(r['error_'+second])
                self.assertEqual(float(r[name]), x)
                self.assertEqual(float(r['error_'+name]), e)
                self.assertEqual(r['sign_'+name], sign(x, e))
            for origin in ORIGINS:
                self.assertAlmostEqual(float(r['loop_bias_'+origin]), float(r['bias']), delta=4e-5)
            self.assertAlmostEqual(float(r['bias']), float(r['direct']), delta=1e-10)

    def test_all_bounds_and_independent_decisions(self):
        ref, = [r for r in read('../r351/comparison.csv') if r['gap_mm'] == '8.0'
                and r['fraction'] == '0.5' and r['quantity'] == TOTAL]
        factor = float(ref['effect'])/float(ref['contrast'])
        min_k, max_k = span(x/y for x, y in product(ends(ref, 'effect'), ends(ref, 'contrast')))
        totals = {(r['release'], r['fraction']): r for r in self.sides if r['quantity'] == TOTAL}
        self.assertEqual(len(self.rows), 27)
        self.assertEqual(Counter(r['role'] for r in self.rows),
                         dict(calibration=1, nominal_control=2, transfer=24))
        self.assertEqual(set(totals), {(r['release'], r['fraction']) for r in self.rows})
        for r in self.rows:
            s = totals[r['release'], r['fraction']]
            e, c = float(s['effect']), float(s['contrast'])
            self.assertLess(e, -4*float(s['error_effect']))
            self.assertLess(c, -4*float(s['error_contrast']))
            self.assertEqual(float(r['factor']), factor)
            self.assertEqual(float(r['unit_boundary']), 1.)
            self.assertEqual(float(r['raw_error']), c-e)
            self.assertEqual(float(r['corrected_error']), factor*c-e)
            self.assertEqual(float(r['gain']), abs(c-e)-abs(factor*c-e))
            # Negative E, C and positive K give these ordered extrema directly.
            el, eh = ends(s, 'effect')
            cl, ch = ends(s, 'contrast')
            raw = cl-eh, ch-el
            corrected = max_k*cl, min_k*ch
            residual = corrected[0]-eh, corrected[1]-el
            u, v = magnitude(raw), magnitude(residual)
            gain = u[0]-v[1], u[1]-v[0]
            intervals = dict(factor=(min_k, max_k), effect=(el, eh), contrast=(cl, ch),
                             raw_error=raw, corrected=corrected, corrected_error=residual,
                             raw_abs=u, corrected_abs=v, gain=gain,
                             other_boundary=(2*eh/cl-1, 2*el/ch-1))
            for name, pair in [('raw_pct', raw), ('corrected_pct', residual)]:
                intervals[name] = span(100*x/y for x, y in product(pair, (el, eh)))
            for name, (lo, hi) in intervals.items():
                self.assertAlmostEqual(float(r['low_'+name]), lo, delta=1e-12)
                self.assertAlmostEqual(float(r['high_'+name]), hi, delta=1e-12)
                value = float(r[name])
                error = max(value-lo, hi-value)
                self.assertAlmostEqual(float(r['error_'+name]), error, delta=1e-12)
                self.assertEqual(r['sign_'+name], sign(value, error))
            decision = dict(positive='improved', negative='degraded', unresolved='unresolved')
            self.assertEqual(r['decision'], decision[r['sign_gain']])
            self.assertEqual(r['role'] == 'transfer', r['release'] != 'nominal')
            if r['role'] == 'calibration':
                self.assertEqual(r['fraction'], '0.5')
                self.assertEqual(r['sign_corrected_error'], 'unresolved')

    def test_primary_report_rows(self):
        report = (BASE.parent/'RING_CALIBRATION.md').read_text()
        names = dict(gamma_low='Circulation −10%', gamma_high='Circulation +10%',
                     core_low='Core 1.8 mm', core_high='Core 2.2 mm', gap_low='Gap 7 mm',
                     gap_high='Gap 9 mm', tilt_low='Tilt 25°', tilt_high='Tilt 35°')
        for r in self.rows:
            if r['fraction'] != '0.5' or r['role'] != 'transfer':
                continue
            row = [names[r['release']]]
            for k in ('effect', 'contrast', 'corrected', 'raw_error', 'corrected_error'):
                row.append('unresolved' if r['sign_'+k] == 'unresolved'
                           else f'{float(r[k]):+.3f}'.replace('-', '−'))
            row.append(f"{float(r['gain']):.3f}")
            self.assertIn('| '+' | '.join(row)+' |', report)
            self.assertIn(f"{float(r['factor']):.9f}", report)

    def test_transfer_counts_and_extremes(self):
        report = (BASE.parent/'RING_CALIBRATION.md').read_text().replace('**', '')
        for fraction in (.25, .5, .75):
            rows = [r for r in self.rows if r['role'] == 'transfer' and float(r['fraction']) == fraction]
            self.assertEqual(Counter(r['decision'] for r in rows), {'improved': 8})
            self.assertGreater(min(float(r['low_gain']) for r in rows), .2003)
            raw = max(abs(float(r['raw_pct'])) for r in rows)
            corrected = max(abs(float(r['corrected_pct'])) for r in rows)
            bound = max(abs(float(r[k])) for r in rows for k in ('low_corrected_pct', 'high_corrected_pct'))
            self.assertLess(bound, 1.)
            limit = math.ceil(1000*bound)/1000
            self.assertIn(f'| {fraction:.0%} | 8 | 0 | 0 | {raw:.3f}% | {corrected:.3f}% | {limit:.3f}% |',
                          report)
