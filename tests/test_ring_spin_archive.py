"""Rebuild release comparisons from the R345 archive without rerunning the field."""
import itertools
import json
import math
import unittest

from physics_first.ring_contour_check import VARIATIONS
from physics_first.ring_radius import FRACTIONS, GAMMA
from physics_first.ring_radius_check import EVIDENCE, read
from physics_first.ring_spin import FLOORS
from physics_first.ring_spin_check import SETTINGS


def index(filename, *extra):
    rows = read(filename)
    fields = ('gap_mm', 'case', 'fraction', *extra)
    result = {tuple(r[k] for k in fields):
              {k: (v if k.startswith('sign_') else float(v)) for k, v in r.items()
               if k not in fields} for r in rows}
    if len(result) != len(rows):
        raise ValueError('duplicate archive key')
    return result


class SpinArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.budgets = index('r345/budgets.csv', 'origin', 'resolution')
        cls.errors = index('r345/uncertainty.csv', 'origin', 'quantity')
        cls.rates = index('r345/rates.csv')
        cls.physical = list(itertools.product(('8.0', '9.0'), ('isolated', 'pair'),
                                              map(str, FRACTIONS)))

    def test_matrix_and_loop(self):
        self.assertEqual(len(self.budgets), 264)
        for tag, origin, res in itertools.product(self.physical, ('line', 'peak'), SETTINGS):
            r = self.budgets[*tag, origin, res]
            self.assertTrue(all(math.isfinite(v) for v in r.values()))
            self.assertGreater(r['descent'], .02)
            self.assertGreater(r['condition'], .1)
            self.assertGreater(r['margin'], 0)
            self.assertAlmostEqual(r['loop_rate'], r['euler'] + r['displacement']
                                   + r['element'] + r['loop_viscous'])
            self.assertAlmostEqual(r['interior_mean'],
                (r['stretch'] + r['weight'] + r['flux_rate'])/r['flux']
                - r['interior_area_rate']/r['area'])
            if res != 'fine':
                continue
            self.assertAlmostEqual(r['flux'], float(tag[2])*GAMMA*1e6, places=7)
            self.assertAlmostEqual(r['flux'], r['loop_flux'], places=7)
            self.assertAlmostEqual(r['area'], r['loop_area'], places=9)
            self.assertAlmostEqual(r['stretch'], -r['weight'], places=7)
            self.assertAlmostEqual(r['euler'], -r['displacement'], places=7)
            self.assertAlmostEqual(r['flux_rate'], r['loop_viscous'], delta=.005)
            self.assertAlmostEqual(r['mean'], r['loop_mean'], delta=5e-5)
            self.assertAlmostEqual(r['mean'], r['interior_mean'], delta=5e-5)
            self.assertLess(r['drift_flux_rate'], 1e-6)
            self.assertLess(r['drift_area_rate'], 1e-8)

    def test_error_sums_and_last_changes(self):
        self.assertEqual(len(self.errors), 168)
        for tag, k in itertools.product(self.physical, FLOORS):
            total = []
            values = []
            for origin in ('line', 'peak'):
                main = self.budgets[*tag, origin, 'fine']
                e = self.errors[*tag, origin, k]
                self.assertEqual(e['floor'], FLOORS[k])
                self.assertGreaterEqual(min(e.values()), 0)
                for axis, (_, middle) in VARIATIONS.items():
                    other = self.budgets[*tag, origin, f'{axis}_{middle}']
                    name = k
                    if axis == 'divisor':
                        name = {'peak_rate': 'fd_peak_rate', 'flux_rate': 'loop_viscous'}.get(k, k)
                    self.assertGreaterEqual(e[axis]+1e-12, abs(main[name]-other[name]))
                    self.assertLess(e[axis], e['floor'])
                # The driver adds NumPy scalars left to right. Built-in sum on
                # deserialized Python floats can use compensated summation.
                subtotal = 0.
                for q in ('floor', 'independent', 'drift', 'archive', *VARIATIONS):
                    subtotal += e[q]
                self.assertEqual(e['subtotal'], subtotal)
                total.append(subtotal)
                values.append(main[k])
            self.assertEqual(self.rates[tag][k], values[1])
            self.assertEqual(self.rates[tag]['error_'+k], max(total)+abs(values[1]-values[0]))

    def test_rates_and_prior_measurements(self):
        exchange, fixed = index('r344/rates.csv'), index('r339/comparison.csv')
        peaks = json.loads((EVIDENCE/'r338/controls.json').read_text())['release']
        for key in self.physical:
            r, e, old = self.rates[key], exchange[key], fixed[key]
            net = e['entry']-e['exit']
            self.assertAlmostEqual(r['flux_rate'], -r['level']*net, delta=.005)
            self.assertAlmostEqual(r['area_rate'], e['water'], delta=.0001)
            self.assertAlmostEqual(r['initial'], r['flux']/r['area'])
            self.assertAlmostEqual(r['marked'], r['flux_rate']/r['flux']-r['area_rate']/r['area'])
            self.assertAlmostEqual(r['local'], peaks[key[0][0]][key[1]]['peak_net'])
            self.assertAlmostEqual(r['fixed'], -old['area_rate_mm2_s']/r['area'])
            self.assertAlmostEqual(r['minus_peak'], r['marked']-r['local'])
            self.assertAlmostEqual(r['minus_fixed'], net*(1/r['area']-r['level']/r['flux']))
            self.assertGreater(r['error_inferred_flux'], r['level']*(e['error_entry']+e['error_exit']))
            self.assertGreater(r['error_fixed'], old['error_area_rate_mm2_s']/r['area'])
            self.assertEqual(r['error_minus_fixed'], r['error_marked']+r['error_fixed'])
            self.assertEqual(r['error_minus_peak'], r['error_marked']+r['error_local'])
            for name, num, den in [('squeeze', 'area_rate', 'area'), ('circulation', 'flux_rate', 'flux'),
                                   ('initial', 'flux', 'area'), ('local', 'peak_rate', 'peak')]:
                self.assertAlmostEqual(r['error_'+name]*(r[den]-r['error_'+den]),
                                       r['error_'+num]+abs(r[name])*r['error_'+den], places=12)

    def test_comparisons_and_quarter_rule(self):
        self.assertEqual(len(self.rates), 18)
        for (gap, case, f), row in self.rates.items():
            for key in (q[5:] for q in row if q.startswith('sign_')):
                value, error = row[key], row['error_'+key]
                self.assertTrue(math.isfinite(value) and math.isfinite(error) and error >= 0)
                sign = 'positive' if value > 0 else 'negative'
                self.assertEqual(row['sign_'+key], sign if 4*error < abs(value) else 'unresolved')
                if case == 'difference':
                    pair = self.rates[gap, 'pair', f]
                    single = self.rates[gap, 'isolated', f]
                    self.assertEqual(value, pair[key]-single[key])
                    self.assertEqual(error, pair['error_'+key]+single['error_'+key])
            for k in ('flux', 'area', 'mean'):
                self.assertEqual(row['sign_'+k+'_residual'], 'unresolved')

    def test_known_controls(self):
        data = json.loads((EVIDENCE/'r345/controls.json').read_text())
        self.assertEqual(len(data['columns']), 6)
        for row in data['columns']:
            self.assertAlmostEqual(row['mean'], row['exact_mean'])
            self.assertLess(row['flux_rate'], 0)
        self.assertEqual(len(data['isolated_position_errors']), 3)
        for row in data['isolated_position_errors']:
            for k, limit in FLOORS.items():
                self.assertLess(row[k], limit)
