"""Rebuild R336 signed rates from the four archives, standard library only."""
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
import math
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'
GRIDS = (64, 128, 256)
RULES = ('exact', 'centered', 'transport')
PARTS = ('full', 'hessian', 'gradient', 'estimate', 'adjusted')
FLOOR = D('1e-5')


def read(stage):
    with (ROOT/stage/'phases.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if [(int(r['n']), int(r['phase'])) for r in rows] != [(n, k) for n in GRIDS for k in range(n)]:
        raise ValueError('incomplete phase join')
    return {n: [{k: D(v) for k, v in r.items()} for r in rows if int(r['n']) == n] for n in GRIDS}


def compare(x, y):
    resolved = [a*b for a, b in zip(x, y, strict=True) if min(abs(a), abs(b)) > FLOOR]
    return dict(same=sum(v > 0 for v in resolved), opposite=sum(v < 0 for v in resolved),
                unresolved=len(x)-len(resolved))


def inputs(mean, flux, rule):
    exact = mean['rho_rate'], mean['I_rate']
    centered = flux['rho_rate_x']+flux['rho_rate_y'], flux['I_rate_x']+flux['I_rate_y']
    if rule == 'transport':
        return centered[0]-exact[0], centered[1]-exact[1]
    return exact if rule == 'exact' else centered


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT/'r336/controls.json').read_text())
        cls.means, cls.flux, cls.static, cls.rows = map(read, ('r325', 'r326', 'r335', 'r336'))

    def setUp(self):
        self.enterContext(localcontext()).prec = 64

    def close(self, actual, expected):
        self.assertTrue(math.isclose(actual, float(expected), rel_tol=1.e-12, abs_tol=1.e-18),
                        (actual, expected))

    def test_integrity(self):
        digest = sha256((ROOT/'r336/phases.csv').read_bytes()).hexdigest()
        self.assertEqual(digest, self.data['phases_sha256'])
        self.assertEqual([g['n'] for g in self.data['grids']], list(GRIDS))
        self.assertEqual(self.data['digits'], [56, 72])
        self.assertEqual(self.data['rate_floor'], 1.e-5)
        self.assertEqual(self.data['pressure_floor'], 1.e-7)
        for g in self.data['grids']:
            means = {(x['rho'], x['I']) for x in self.means[g['n']]}
            self.assertEqual(len(means), g['distinct'])

    def test_stencil_from_four_tables(self):
        for n in GRIDS:
            means = self.means[n]
            for rule in RULES:
                rates = [inputs(m, f, rule) for m, f in zip(means, self.flux[n], strict=True)]
                for k, row in enumerate(self.rows[n]):
                    h, f = self.static[n][k], self.flux[n][k]
                    r, j = rates[k]
                    self.assertLess(abs(row[rule+'_full']-f['p_R']*r-f['p_J']*j), D('1e-18'))
                    for step, axis in [(1, 'x'), (2, 'y')]:
                        minus, plus = (k-step) % n, (k+step) % n
                        a, b = (means[plus][key]-means[minus][key] for key in ('rho', 'I'))
                        c, d = (rates[plus][i]-rates[minus][i] for i in (0, 1))
                        # Expand the cubic explicitly. The two spatial denominators cancel h².
                        changing = (r*(row['rrr']*a*a+2*row['rrj']*a*b+row['rjj']*b*b)
                                    +j*(row['rrj']*a*a+2*row['rjj']*a*b+row['jjj']*b*b))/96
                        gradient = (h['rr']*a*c+h['rj']*(a*d+b*c)+h['jj']*b*d)/48
                        for name, value in [('hessian', changing), ('gradient', gradient)]:
                            self.assertLess(abs(row[f'{rule}_{name}_{axis}']-value), D('1e-18'))

    def test_full_and_directional_differences(self):
        for n in GRIDS:
            for k, row in enumerate(self.rows[n]):
                self.assertLess(abs(row['exact_full']-self.means[n][k]['rate']), FLOOR)
                for rule, old in zip(RULES, ('reference', 'centered', 'transport'), strict=True):
                    self.assertLess(abs(row[rule+'_full']-self.flux[n][k][old]), FLOOR)
                    for part in PARTS:
                        x = row[rule+'_'+part]
                        self.assertLess(abs(x-row[rule+'_secant_'+part]), FLOOR)
                        self.assertLess(abs(x+self.rows[n][-k][rule+'_'+part]), D('1e-18'))

    def test_all_signed_budgets(self):
        for g in self.data['grids']:
            rows = self.rows[g['n']]

            def audit(key, left, right, total):
                b = g['budgets'][key]
                x, y, z = ([row[k] for row in rows] for k in (left, right, total))
                self.assertLess(max(abs(a+c-v) for a, c, v in zip(x, y, z)), D('1e-18'))
                cross = 2*sum(a*c for a, c in zip(x, y))/len(x)
                self.close(b['cross'], cross)
                self.assertLess(abs(sum(v*v-a*a-c*c for a, c, v in zip(x, y, z))/len(x)-cross),
                                D('1e-18'))
                self.assertEqual(b['contributions'], compare(x, y))
                self.assertEqual(b['first_vs_sum'], compare(x, z))
                self.assertEqual(b['second_vs_sum'], compare(y, z))

            parts = list(PARTS)
            for rule in RULES:
                p = rule+'_'
                for key in ('gradient', 'hessian'):
                    audit(p+key, p+key+'_x', p+key+'_y', p+key)
                audit(p+'estimate', p+'hessian', p+'gradient', p+'estimate')
                audit(p+'adjusted', p+'full', p+'estimate', p+'adjusted')
            for part in parts+['gradient_x', 'gradient_y', 'hessian_x', 'hessian_y']:
                audit('centered_from_'+part, 'exact_'+part, 'transport_'+part, 'centered_'+part)

    def test_predictions(self):
        for g in self.data['grids']:
            n = g['n']
            for k, row in enumerate(self.rows[n]):
                for rule in ('exact', 'centered'):
                    lead = 'leading_'+rule+'_'
                    self.assertEqual(row[lead+'estimate'], -self.means[n][k]['leading_rate'])
                    self.assertLess(abs(row[lead+'hessian']+row[lead+'gradient']-row[lead+'estimate']), FLOOR)
                for rule in ('transport', 'centered'):
                    self.assertEqual(row['leading_'+rule+'_adjusted'], self.flux[n][k]['leading_transport'])
            for key, value in g['relative'].items():
                x, y, z = ([row[col] for row in self.rows[n]]
                           for col in (key, 'leading_'+key, 'gap_'+key))
                self.assertLess(max(abs(a-b-c) for a, b, c in zip(x, y, z)), D('1e-18'))
                self.close(value, (sum(a*a for a in z)/sum(a*a for a in x)).sqrt())
                self.assertEqual(compare(x, y), g['prediction_signs'][key])

    def test_summary_and_orders(self):
        previous = {}
        for g in self.data['grids']:
            n = g['n']
            for key, stats in g['stats'].items():
                x = [r[key] for r in self.rows[n]]
                rms = (sum(a*a for a in x)/n).sqrt()
                self.close(stats['rms'], rms)
                self.close(stats['minimum'], min(x))
                self.close(stats['maximum'], max(x))
                self.close(stats['minimum'], x[stats['argmin']])
                self.close(stats['maximum'], x[stats['argmax']])
                self.assertEqual(stats['positive'], sum(a > FLOOR for a in x))
                self.assertEqual(stats['negative'], sum(a < -FLOOR for a in x))
                self.assertEqual(stats['unresolved'], sum(abs(a) <= FLOOR for a in x))
                if min(previous.get(key, D(0)), rms) > FLOOR:
                    self.close(stats['order'], math.log2(previous[key]/rms))
                else:
                    self.assertIsNone(stats['order'])
                previous[key] = rms
            for rule, ratio in g['ratios'].items():
                self.close(ratio, previous[rule+'_adjusted']/previous[rule+'_full'])

    def test_decision(self):
        grids = self.data['grids']
        decision = self.data['decision']
        close = {key: v < .01 for key, v in grids[-1]['relative'].items()}
        self.assertEqual(decision['close'], close)
        targets = dict(exact_adjusted=4, transport_estimate=4, centered_adjusted=2, transport_adjusted=2)
        for key, target in targets.items():
            orders = [g['stats'][key]['order'] for g in grids[1:]]
            self.assertEqual(decision['orders'][key],
                             all(x is not None and abs(x-target) <= .25 for x in orders))
        a, b, c = [g['ratios']['exact'] for g in grids]
        self.assertEqual(decision['averaging_canceled'], a > b > c and decision['orders']['exact_adjusted'])
        self.assertEqual(decision['transport_survives'], all(close[k] and decision['orders'][k]
                         for k in ('transport_adjusted', 'centered_adjusted')))
