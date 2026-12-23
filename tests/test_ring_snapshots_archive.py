"""Reconstruct R340 decisions from public tables without measuring a field again."""
import csv
import json
from math import isfinite, pi, sqrt
from pathlib import Path
import unittest

BASE = Path(__file__).resolve().parents[1]/'docs/physics-first'
FRACTIONS = (.25, .5, .75)
GAMMA = .0036


def records(name):
    with (BASE/name).open() as stream:
        return list(csv.DictReader(stream))


def numeric(row):
    return {k: float(v) for k, v in row.items() if k != 'metric'}


class SnapshotArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = json.loads((BASE/'r340/controls.json').read_text())
        cls.series = records('r340/series.csv')
        cls.checks = records('r340/checks.csv')
        cls.errors = records('r340/uncertainty.csv')
        cls.saved = {(float(row['fraction']), int(row['frame'])): numeric(row)
                     for row in cls.checks}

    def test_identity_and_integrals(self):
        expected = {(f, j) for f in FRACTIONS for j in range(41)}
        self.assertEqual(set(self.saved), expected)
        self.assertEqual(len(self.checks), 123)
        for (f, _), row in self.saved.items():
            self.assertTrue(all(map(isfinite, row.values())))
            self.assertGreater(row['central_ratio'], .82)
            self.assertLess(row['boundary_ratio'], .16)
            self.assertGreater(row['radial_margin'], 1e-6)
            self.assertGreater(row['descent'], .05)
            self.assertGreater(row['condition'], .1)
            self.assertLess(row['rim_error'], 1e-9)
            self.assertLess(abs(row['flux']/GAMMA-f), 1e-9)
            self.assertLess(abs(row['green_flux']/GAMMA-f), 1e-6)
            self.assertLess(abs(row['green_mm2']/row['area_mm2']-1), 1e-6)
            self.assertLess(abs((row['loop']-row['flux'])/GAMMA), 5e-5)

    def test_history_and_circles(self):
        old = {(int(x['frame']), x['definition'], x['metric']): float(x['value_SI'])
               for x in records('r291/sections/n16_L80_s4.csv')}
        summary = json.loads((BASE/'r291/ring_summary.json').read_text())
        self.assertEqual(len(self.series), 123)
        self.assertEqual([(float(x['fraction']), int(x['frame'])) for x in self.series],
                         [(f, j) for f in FRACTIONS for j in range(41)])
        for row in self.series:
            f, j = float(row['fraction']), int(row['frame'])
            item = self.saved[f, j]
            self.assertEqual(float(row['time_s']), j*.0005)
            self.assertEqual(float(row['area_mm2']), item['area_mm2'])
            self.assertEqual(float(row['level_s']), item['level_s'])
            self.assertAlmostEqual(float(row['radius_mm'])**2*pi, item['area_mm2'])
            radius = f'r{int(100*f)}_m'
            for label, source, metric in [('effective', 'whole', 'aeff_m2'),
                                          ('ridge', 'whole', radius), ('marker', 'marker', radius),
                                          ('centroid', 'centroid', radius),
                                          ('sampled', 'archived_field', radius)]:
                change = 100*(old[j, source, metric]/old[0, source, metric]-1)
                self.assertAlmostEqual(float(row[label+'_pct']), change, places=11)
            if j >= 38:
                self.assertFalse(summary[radius]['last_three_quarter_signal'])
                self.assertTrue(summary['aeff_m2']['last_three_quarter_signal'])
                self.assertAlmostEqual(float(row['effective_pct']),
                                       summary['aeff_m2']['last_three_changes_pct'][j-38])

    def test_error_components_and_decisions(self):
        results = {(float(x['fraction']), int(x['frame'])): x for x in self.series}
        self.assertEqual(len(self.errors), 246)
        self.assertEqual(len({(x['fraction'], x['frame'], x['metric']) for x in self.errors}), 246)
        for row in self.errors:
            metric = row['metric']
            f, j = float(row['fraction']), int(row['frame'])
            data = results[f, j]
            a, b = self.saved[f, 0], self.saved[f, j]
            convert = sqrt if metric == 'radius' else float
            ratio = convert(b['area_mm2']/a['area_mm2'])
            change = 100*(ratio-1)

            def distance(*keys):
                return max(abs(100*(convert(b[k]/a[k])-ratio)) for k in keys)

            def propagate(relative_area):
                first, second = [convert(1-relative_area(x)) for x in (a, b)]
                return 100*ratio*((2-second)/first-1)

            def flux_part(key):
                def relative(x):
                    target = x['flux'] if key != 'flux' else f*GAMMA
                    return abs(x[key]-target)*1e6/(x['area_mm2']*x['level_s'])
                return propagate(relative)

            components = {k: distance(k) for k in ('origin', 'radial', 'angular', 'level', 'cubic')}
            gaussian = max(abs(q['relative']) for q in self.controls['diffusion']
                           if q['fraction'] == f)
            components.update(
                subsampling=distance('coarse00', 'coarse01', 'coarse10', 'coarse11'),
                precision=distance('up', 'down'), floor=.00005 if metric == 'radius' else .0001,
                green_area=propagate(lambda x: abs(x['green_mm2']/x['area_mm2']-1)),
                gaussian=propagate(lambda x: gaussian), root=flux_part('flux'),
                green_flux=flux_part('green_flux'), velocity=flux_part('loop'))
            for key, value in components.items():
                self.assertAlmostEqual(value, float(row[key]), places=10)
            error = sum(components.values())
            for key, expected in [('change_pct', change), ('error_pp', error)]:
                self.assertAlmostEqual(float(row[key]), expected, places=10)
                self.assertEqual(data[metric+'_'+key], row[key])
            self.assertEqual(row['resolved'], str(4*error < abs(change)))
            self.assertEqual(data[metric+'_resolved'], row['resolved'])
            if j >= 38:
                self.assertLess(4*error, change)
                self.assertTrue(self.controls['reference'][str(f)][metric+'_last_three'])
        for scale in (.316, .114):
            self.assertTrue(self.controls['conditional'][str(scale)])
            for j in (38, 39, 40):
                self.assertLess(4*float(results[.5, j]['area_error_pp']), scale)

    def test_diffusion_and_slopes(self):
        tests = self.controls['diffusion']
        self.assertEqual(len(tests), 36)
        self.assertEqual({(x['fraction'], x['time_s'], x['half_r'], x['half_z']) for x in tests},
                         {(f, t, i, j) for f in FRACTIONS for t in (0., .01, .02)
                          for i in (0, 1) for j in (0, 1)})
        for row in tests:
            self.assertLess(abs(row['relative']), 1e-5)
            self.assertAlmostEqual(row['relative'], row['sampled_mm2']/row['exact_mm2']-1)
        isolation = {float(x['fraction']): x for x in records('r339/comparison.csv')
                     if x['case'] == 'isolated' and float(x['gap_mm']) == 8}
        for f in FRACTIONS:
            ref = self.controls['reference'][str(f)]
            self.assertAlmostEqual(ref['area_mm2'], float(isolation[f]['area_mm2']))
            self.assertAlmostEqual(ref['rate_mm2_s'], float(isolation[f]['area_rate_mm2_s']))
            # At isolated release the flow term vanishes by symmetry.
            self.assertAlmostEqual(ref['adjusted_mm2_s'], ref['rate_mm2_s']*1.003395/1.0034)
            for entry, step in zip(ref['slopes'], (4, 2, 1), strict=True):
                h = .0005*step
                self.assertEqual(entry['interval_ms'], h*1000)
                a, b, c, d = [self.saved[f, step*i]['area_mm2'] for i in range(4)]
                self.assertAlmostEqual(entry['linear'], (b-a)/h)
                self.assertAlmostEqual(entry['quadratic'], (-3*a+4*b-c)/(2*h))
                self.assertAlmostEqual(entry['cubic'], (-11*a+18*b-9*c+2*d)/(6*h))
            self.assertLess(abs(ref['slopes'][-1]['cubic']/ref['adjusted_mm2_s']-1), .01)
