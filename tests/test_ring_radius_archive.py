"""Independent arithmetic on the saved R338 CSVs. No field evaluation."""
from itertools import product
from pathlib import Path
import csv
import json
import math
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'docs/physics-first'
HERE = ROOT / 'r338'


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


class RadiusArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = {}
        for raw in read(HERE/'budgets.csv'):
            key = (float(raw['gap_mm']), int(raw['paired']), raw['center'], float(raw['fraction']))
            level = raw['level']
            group = cls.groups.setdefault(key, {})
            if level in group:
                raise ValueError('duplicate row')
            group[level] = {k: float(v) for k, v in raw.items() if k not in ('center','level')}
        cls.controls = json.loads((HERE/'controls.json').read_text())

    def test_complete_matrix(self):
        self.assertEqual(set(self.groups), set(product([8,9], [0,1], ['line','peak'], [.25,.5,.75])))
        for group in self.groups.values():
            self.assertEqual(set(group), {'fine', 'source_128', 'source_256', 'angular_24',
                             'angular_48', 'radial_8', 'radial_12', 'divisor_32','divisor_64'})

    def test_budgets_and_conditioning(self):
        for (gap, pair, center, f), group in self.groups.items():
            for level, row in group.items():
                self.assertTrue(all(map(math.isfinite, row.values())))
                r = row['radius_m']
                self.assertTrue(0 < r < -row['x_m'])
                self.assertGreater(r*row['slope']/.0036, .1)
                self.assertAlmostEqual(row['flux']/.0036, f, places=9)
                self.assertAlmostEqual(row['loop']/.0036, f, places=9)
                self.assertAlmostEqual(row['slope'], row['line_slope'], places=9)
                speed = -1000*math.fsum(row[k] for k in ('stretch','motion','advection','diffusion'))/row['slope']
                self.assertAlmostEqual(speed, row['speed_mm_s'], places=11)
                self.assertAlmostEqual(speed, row['fractional_s']*1000*r, places=11)
                predicted = -(row['loop_diffusion'] + row['loop_transport']) / row['line_slope']
                self.assertAlmostEqual(1000*predicted, row['rim_mm_s'], places=11)
                self.assertLess(abs(1000*predicted-speed), 1e-6)
                self.assertLess(row['drift_mm_s'], 1e-9)
                if not pair:
                    self.assertLess(abs(row['transport']), 1e-13)

    def test_comparison_and_uncertainties(self):
        def recover(group, quantity):
            base = group['fine']
            scale = 1 if quantity == 'speed_mm_s' else base['radius_m']*1000
            bound = 1e-6 + base['drift_mm_s']
            for term in ('transport','diffusion'):
                bound += 1000*abs(base[term]/base['slope']-base['loop_'+term]/base['line_slope'])
            bound += abs(base['rim_mm_s']-group['divisor_64']['rim_mm_s'])
            extra = sum(abs(base[quantity]-group[k][quantity])
                        for k in ('source_256', 'angular_48', 'radial_12'))
            return base[quantity], bound/scale + extra

        seen = set()
        for row in read(HERE/'comparison.csv'):
            gap, f = float(row['gap_mm']), float(row['fraction'])
            case, unit = row['case'], row['quantity']
            seen.add((gap, f, case, unit))
            first, second = {'isolated': (1,0), 'pair': (0,1), 'difference': (-1,1)}[case]
            errors = []
            for center in ['line','peak']:
                s, ds = recover(self.groups[gap,0,center,f], unit)
                p, dp = recover(self.groups[gap,1,center,f], unit)
                self.assertAlmostEqual(first*s + second*p, float(row[center]), places=13)
                errors.append(abs(first)*ds + abs(second)*dp)
            change = abs(float(row['line'])-float(row['peak']))
            self.assertAlmostEqual(float(row['center_shift']), change, places=13)
            self.assertAlmostEqual(float(row['numerical']), max(errors), places=13)
            self.assertAlmostEqual(float(row['combined']), change+max(errors), places=13)
            for center in ('line','peak'):
                self.assertLess(change+max(errors), abs(float(row[center]))/4)
                expected = 'positive' if case == 'isolated' or (case == 'pair' and gap == 9) else 'negative'
                self.assertEqual(row[center+'_sign'], expected)
                self.assertEqual('positive' if float(row[center]) > 0 else 'negative', expected)
        self.assertEqual(seen, set(product([8,9], [.25,.5,.75], ['isolated','pair','difference'],
                                         ['speed_mm_s','fractional_s'])))

    def test_early_history(self):
        history = read(ROOT/'r291/sections/n16_L80_s4.csv')
        self.assertEqual(len(self.controls['history']), 3)
        for item in self.controls['history']:
            f = item['fraction']
            values = [float(s['value_SI']) for s in history if s['definition']=='marker'
                      and s['metric']==f'r{int(100*f)}_m']
            row = self.groups[8,0,'line',f]['fine']
            expected = row['speed_mm_s'] + 1000*(1-1.003395/1.0034)*row['diffusion']/row['slope']
            self.assertAlmostEqual(expected, item['archive_nu_speed'], places=12)
            for step in item['estimates']:
                h = step['h_s']
                stride = round(h/.0005)
                cubic = sum(a*values[k*stride] for k,a in enumerate([-11,18,-9,2]))*1000/(6*h)
                self.assertAlmostEqual(step['cubic'], cubic, places=10)
            self.assertLess(abs(cubic/expected-1), .02)
