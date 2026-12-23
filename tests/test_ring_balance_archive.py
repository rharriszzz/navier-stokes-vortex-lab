"""Audit the R341 archive using scalar arithmetic, without the measuring code."""
import csv
import json
import math
from pathlib import Path
import unittest

BASE = Path(__file__).resolve().parents[1]/'docs/physics-first'
STEP = .0005
SHARES = (.25, .50, .75)


def table(name):
    with (BASE/name).open() as stream:
        return [{k: float(v) for k, v in item.items() if v not in ('True', 'False')}
                for item in csv.DictReader(stream)]


def integrate(values, step=STEP):
    n = len(values)-1
    if n == 0:
        return 0.
    if n == 1:
        return step*sum(values)/2
    if n % 2:
        a, b, c, d = values[-4:]
        return integrate(values[:-3], step)+3*step*(a+3*b+3*c+d)/8
    return step*(values[0]+values[-1]+4*sum(values[1:-1:2])+2*sum(values[2:-1:2]))/3


class BalanceArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = json.loads((BASE/'r341/controls.json').read_text())
        cls.rates = table('r341/rates.csv')
        cls.balance = table('r341/balance.csv')
        cls.old = table('r340/series.csv')

    def test_heat(self):
        tests = self.controls['heat']
        self.assertEqual(len(tests), 36)
        self.assertEqual({(x['time_s'], x['fraction'], x['half_r'], x['half_z']) for x in tests},
                         {(t, f, i, j) for t in (0, .01, .02) for f in SHARES
                          for i in (0, 1) for j in (0, 1)})
        for x in tests:
            self.assertGreater(x['exact'], 0.)
            for key, bound in [('coarse', 1e-5), ('fine', 1e-5), ('interior', .001), ('rim', .01)]:
                self.assertLess(abs(x[key]-x['exact']), bound)
            self.assertGreater(x['cylindrical'], .01)
            if x['time_s'] == 0:
                ref = self.controls['reference'][str(x['fraction'])]
                self.assertLess(abs(x['exact']-ref['adjusted_mm2_s']), 1e-5)

    def test_integrals_and_errors(self):
        old = {(x['frame'], x['fraction']): x for x in self.old}
        self.assertEqual(len(self.rates), 123)
        self.assertEqual({(x['frame'], x['fraction']) for x in self.rates}, set(old))
        for x in self.rates:
            j, f = x['frame'], x['fraction']
            source = old[j, f]
            self.assertTrue(all(map(math.isfinite, x.values())))
            self.assertEqual(x['level_s'], source['level_s'])
            self.assertLess(abs(x['area_mm2']/source['area_mm2']-1), 1e-9)
            self.assertLess(abs(x['green_mm2']/x['area_mm2']-1), 1e-6)
            self.assertGreater(x['descent'], .05)
            self.assertGreater(x['condition'], .1)
            self.assertGreater(x['central_ratio'], .82)
            self.assertGreater(x['radial_margin'], 1e-6)
            self.assertLess(x['boundary_ratio'], .16)
            self.assertLess(abs(x['drift']), 1e-8)
            self.assertLess(abs(x['flux']/.0036-f), 1e-9)
            self.assertLess(abs(x['green_flux']/.0036-f), 1e-6)
            self.assertLess(abs((x['loop']-x['flux'])/.0036), 5e-5)
            self.assertGreater(x['cylindrical'], .01)
            for key in ('flow', 'viscous'):
                self.assertLess(abs(x[key]-x['rim_'+key]), .01)
                self.assertAlmostEqual(x[key+'_rim'], abs(x[key]-x['rim_'+key]))
                parts = [value for k, value in x.items() if k.startswith(key+'_')
                         and k != key+'_error']
                self.assertEqual(len(parts), 12)
                self.assertGreaterEqual(min(parts), 0.)
                self.assertEqual(x[key+'_floor'], .0001)
                self.assertAlmostEqual(sum(parts), x[key+'_error'], places=13)
            if j == 0:
                ref = self.controls['reference'][str(f)]
                self.assertLess(abs(x['flow']), .001)
                self.assertLess(abs(x['viscous']-ref['adjusted_mm2_s']), .001)

    def test_cumulative_series(self):
        self.assertEqual(len(self.balance), 123)
        for f in SHARES:
            rates = [x for x in self.rates if x['fraction'] == f]
            old = [x for x in self.old if x['fraction'] == f]
            ref = self.controls['reference'][str(f)]
            factor = 100/old[0]['area_mm2']
            eps = abs(ref['area_mm2']/old[0]['area_mm2']-1)+1e-6
            data = [x for x in self.balance if x['fraction'] == f]
            self.assertEqual([x['frame'] for x in data], list(range(41)))
            for j, row in enumerate(data):
                self.assertTrue(all(map(math.isfinite, row.values())))
                self.assertEqual(row['time_s'], j*STEP)
                for key in ('flow', 'viscous'):
                    values = [x[key] for x in rates[:j+1]]
                    integral = integrate(values)
                    alternate = integrate(values[::2], 2*STEP)
                    if j % 2:
                        alternate += STEP*(values[-2]+values[-1])/2
                    linear = STEP*(sum(values)-(values[0]+values[-1])/2)
                    error = integrate([x[key+'_error'] for x in rates[:j+1]])
                    self.assertEqual(row[key+'_rate'], rates[j][key])
                    self.assertEqual(row[key+'_rate_error'], rates[j][key+'_error'])
                    self.assertAlmostEqual(row[key+'_mm2'], integral, places=13)
                    self.assertAlmostEqual(row[key], integral*factor, places=12)
                    for name, expected in [('measurement', error), ('interval', abs(alternate-integral)),
                                           ('trapezoid', abs(linear-integral))]:
                        self.assertAlmostEqual(row[key+'_'+name+'_mm2'], expected, places=13)
                    err = error+abs(alternate-integral)+abs(linear-integral)+abs(integral)*eps
                    self.assertAlmostEqual(row[key+'_error'], factor*err/(1-eps), places=12)
                self.assertEqual(row['observed'], old[j]['area_change_pct'])
                self.assertEqual(row['observed_error'], old[j]['area_error_pp'])
                self.assertEqual(row['initial_rate'], ref['adjusted_mm2_s'])
                self.assertEqual(row['initial_rate_error'], ref['error'])
                self.assertAlmostEqual(row['constant'], factor*row['initial_rate']*j*STEP)
                self.assertAlmostEqual(row['constant_error'],
                                       (j*STEP*factor*ref['error']+eps*row['constant'])/(1-eps))

    def test_independent_slopes(self):
        for f in SHARES:
            old = [x for x in self.old if x['fraction'] == f]
            rows = [x for x in self.balance if x['fraction'] == f]
            eps = self.controls['reference'][str(f)]['release_relative_error']
            # First derivatives on uniform samples using explicit polynomial coefficients.
            for j, row in enumerate(rows):
                estimates = []
                for stride in (1, 2):
                    start = min(max(j-2*stride, j % stride), 40-(40-j) % stride-4*stride)
                    offset = (j-start)//stride
                    weights = [(-25, 48, -36, 16, -3), (-3, -10, 18, -6, 1),
                               (1, -8, 0, 8, -1), (-1, 6, -18, 10, 3), (3, -16, 36, -48, 25)]
                    terms = list(zip(weights[offset], old[start:start+5*stride:stride], strict=True))
                    estimates.append(sum(c*x['area_mm2'] for c, x in terms)/(12*stride*STEP))
                    if stride == 1:
                        err = sum(abs(c)*x['area_error_pp'] for c, x in terms)/(12*STEP)
                        self.assertAlmostEqual(row['slope_measurement'],
                                               err*old[0]['area_mm2']*(1+eps)/100)
                self.assertAlmostEqual(estimates[0], row['slope'], places=9)
                self.assertAlmostEqual(abs(estimates[0]-estimates[1]), row['slope_interval'], places=9)
                k = min(max(0, j-1), 38)
                a, b, c = (x['area_mm2'] for x in old[k:k+3])
                short = [(-3*a+4*b-c), (c-a), (a-4*b+3*c)][j-k]/(2*STEP)
                self.assertAlmostEqual(abs(short-estimates[0]), row['slope_order'], places=9)
                self.assertAlmostEqual(row['slope_scale'], abs(row['slope'])*eps)
                self.assertEqual(row['slope_floor'], .0001)
                self.assertAlmostEqual(row['slope_error'], sum(row['slope_'+name] for name in
                                       ('measurement', 'floor', 'scale', 'order', 'interval')))

    def test_signed_combinations_and_decisions(self):
        combines = [('rate', 'flow_rate', 'viscous_rate', 1), ('total', 'flow', 'viscous', 1),
                    ('rate_delta', 'rate', 'initial_rate', -1),
                    ('viscous_rate_delta', 'viscous_rate', 'initial_rate', -1),
                    ('slope_residual', 'slope', 'rate', -1), ('residual', 'observed', 'total', -1)]
        combines += [(k+'_delta', k, 'constant', -1) for k in ('observed', 'viscous', 'total')]
        for row in self.balance:
            for key, a, b, sign in combines:
                self.assertAlmostEqual(row[key], row[a]+sign*row[b], places=12)
                self.assertAlmostEqual(row[key+'_error'], row[a+'_error']+row[b+'_error'], places=12)
            for key in ('residual', 'slope_residual'):
                self.assertLess(abs(row[key]), row[key+'_error'])
        for f in SHARES:
            last = [x for x in self.balance if x['fraction'] == f][-3:]
            decision = self.controls['reference'][str(f)]['last_three']
            self.assertEqual(len(decision), 17)
            for name, actual in decision.items():
                expected = 'unresolved'
                for sign, word in [(1, 'positive'), (-1, 'negative')]:
                    if all(sign*x[name] > 4*x[name+'_error'] for x in last):
                        expected = word
                self.assertEqual(actual, expected)
            for key in ('viscous', 'viscous_delta', 'observed', 'total'):
                self.assertEqual(decision[key], 'positive')
            for key in ('flow', 'observed_delta', 'total_delta'):
                self.assertEqual(decision[key], 'negative')
            self.assertEqual(decision['residual'], 'unresolved')
        self.assertEqual(self.controls['reference']['0.25']['last_three']['rate'], 'unresolved')
        self.assertEqual(self.controls['reference']['0.5']['last_three']['slope'], 'unresolved')
