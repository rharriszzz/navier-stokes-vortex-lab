"""Audit direct Gaussian measurements, operator charges and independent comparisons."""
from fractions import Fraction
from itertools import product
import json
import math
import operator
import unittest

from tests.test_ring_grid_archive import (BASE, FLOORS, GAPS, SIDES, SamplingChecks, bounds,
                                          combine, key, outward, read, times)
from tests.test_ring_offsets_archive import plus

FOLDER = BASE/'r365'
NAMES = ('lower', 'upper', 'narrow', 'wide')
TERMS = ('constant', 'x', 'z', 'mixed')


def case(r):
    return r['release'], r['case']


def side(r):
    return (*case(r), r['side'])


def table(name):
    return read(FOLDER/(name+'.csv'))


class DirectArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = table('comparison')
        cls.r = table('rims')
        cls.b = table('budgets')
        cls.u = table('uncertainty')
        cls.rims = {(*key(r), r['side']): r for r in cls.r}
        cls.budgets = {(*key(r), r['side'], r['origin'], r['setting']): r for r in cls.b}
        cls.ideal = {r['release']: r for r in read(BASE/'r353/comparison.csv') if r['fraction'] == '0.5'}
        cls.result = {case(r): r for r in cls.c}
        cls.charged = {side(r): r for r in table('charged')}
        cls.split = {side(r): r for r in table('sides')}
        cls.checks = {case(r): r for r in table('checks')}
        cls.limits = {r['release']: r for r in read(BASE/'r364/comparison.csv')}

    def test_inventory_and_controls(self):
        self.assertEqual(set(self.result), set(product(GAPS, NAMES)))
        self.assertEqual(set(self.rims), {(*key(r), s) for r in self.c for s in SIDES})
        self.assertEqual(set(self.charged), set(product(GAPS, NAMES, SIDES)))
        self.assertEqual(set(self.charged), set(self.split))
        self.assertEqual(set(self.checks), set(self.result))
        self.assertEqual(tuple(map(len, (self.c, self.r, self.b, self.u))), (12, 24, 528, 192))
        data = json.loads((FOLDER/'controls.json').read_text())
        ref = json.loads((BASE/'r362/controls.json').read_text())
        for k in ('geometry', 'direct', 'polynomial'):
            self.assertEqual(data[k], ref[k])
        self.assertEqual(len(data['affine']), 3)
        self.assertLess(data['max_relative_level'], 1e-10)
        for r in self.c:
            self.assertEqual(float(r['h_mm']), .5)
            self.assertEqual(float(r['width_mm']), (.5, .5, .1875, .46875)[NAMES.index(r['case'])])
            for d in ('x', 'z'):
                self.assertEqual((float(r['phase_'+d])*32768).is_integer(), r['case'] in NAMES[:2])

    def test_integral_checks(self):
        SamplingChecks.test_uncertainty(self)
        SamplingChecks.test_roots_and_drift(self)
        self.r = list(self.charged.values())
        self.rims = {(*key(r), r['side']): r for r in self.r}
        SamplingChecks.test_signed_circulation_and_sampling(self)
        SamplingChecks.test_signed_decomposition_and_corners(self)

    def test_node_charge(self):
        nodes = table('nodes')
        self.assertEqual(sum(int(r['nodes']) for r in nodes), 2706)
        for r in nodes:
            raw = self.rims[*key(r), r['side']]
            charged = self.charged[side(r)]
            self.assertEqual(int(r['order']), 8)
            for n in (128, 256, 512):
                self.assertRegex(r[f'digest_{n}'], r'^[a-f0-9]{64}$')
            w = float(r['width_mm'])
            norm = 1.25+(w/.5)**2/6
            self.assertEqual(float(r['weight']), norm)
            expected = 4*3600*15*math.factorial(8)*(w/2)**16/(17*math.pi*math.factorial(16))
            self.assertLess(expected, float(r['remainder']))
            self.assertLess(float(r['remainder']), expected*(1+2e-13))
            self.assertLess(float(r['reindexed']), 1e-9)
            err = [float(r[k]) for k in ('refinement', 'primitive', 'projected')]
            self.assertLess(max(err), 1e-8)
            scale = float(r['length'])*norm*norm
            tail = math.nextafter(scale*float(r['remainder']), math.inf)
            # The stored calculation adds NumPy scalars left to right.
            # Python 3.12 sum on native floats may instead compensate.
            numerical = math.nextafter(scale*(err[0]+err[1]+err[2]), math.inf)
            charge = math.nextafter(tail+numerical, math.inf)
            self.assertEqual((float(r['tail']), float(r['numerical']), float(r['allowance'])),
                             (tail, numerical, charge))
            exact = Fraction(float(r['length']))*Fraction(norm)**2*sum(
                map(Fraction, [*err, float(r['remainder'])]))
            self.assertGreaterEqual(Fraction(charge), exact)
            self.assertLess(charge, 2e-5)
            for k in FLOORS:
                self.assertEqual(bounds(charged, k), combine(bounds(raw, k), outward(0., -charge, charge)))

    def test_independent_sides(self):
        terms = {(*side(r), r['term'], r['origin']): r for r in table('terms')}
        self.assertEqual(len(terms), 192)
        for k, row in self.split.items():
            for name in TERMS:
                a, b = [terms[*k, name, origin] for origin in ('peak', 'line')]
                for v in (a, b):
                    x, y = float(v['refinement']), float(v['alternate'])
                    self.assertLess(max(x, y), 2e-5)
                    self.assertEqual(float(v['subtotal']), 2e-5+x+y)
                value = float(a['value'])
                change = abs(value-float(b['value']))
                self.assertLess(change, 2e-5)
                err = max(float(a['subtotal']), float(b['subtotal']))+change
                self.assertEqual(bounds(row, name), outward(value, value-err, value+err))
            rebuilt = plus(*(bounds(row, n) for n in ('base', *TERMS)))
            self.assertEqual(bounds(row, 'rebuilt'), rebuilt)
            self.assertEqual(bounds(row, 'discrepancy'), combine(rebuilt, bounds(self.charged[k], 'net')))
            self.assertLess(abs(float(row['discrepancy'])), 6*2e-5)
            self.assertEqual(row['sign_discrepancy'], 'unresolved')

    def test_direct_and_rebuilt(self):
        for k, r in self.checks.items():
            f, b = [self.split[*k, s] for s in SIDES]
            row = self.result[k]
            factor = bounds(row, 'factor')
            scale = combine(times((100.,)*3, factor), bounds(row, 'effect'), operator.truediv)
            self.assertEqual(bounds(r, 'rebuilt'), times(factor, combine(bounds(f, 'rebuilt'),
                                                                         bounds(b, 'rebuilt'))))
            for name in TERMS:
                self.assertEqual(bounds(r, name), times(scale, combine(bounds(f, name), bounds(b, name))))
            self.assertEqual(bounds(r, 'rebuilt_pct'), plus(bounds(row, 'base_pct'),
                                                            *(bounds(r, n) for n in TERMS)))
            self.assertLess(abs(float(r['discrepancy'])), 12*2e-5*factor[2])
            for field in ('discrepancy', 'closure', 'mixed'):
                self.assertEqual(r['sign_'+field], 'unresolved')

    def test_positions_and_predictions(self):
        sectors = read(BASE/'r364/sectors.csv')
        extrema = table('extrema')
        self.assertEqual(len(extrema), 12)
        for r in extrema:
            rows = [s for s in sectors if s['release'] == r['release'] and s['axis'] == r['axis']
                    and s['width_index'] == '16']
            op, field = (max, 'max') if r['case'] == 'lower' else (min, 'min')
            best = op(rows, key=lambda s: float(s[field+'imum']))
            self.assertEqual(float(best[field+'imum']), float(r['knot']))
            self.assertEqual(float(r['phase_'+r['axis']]), int(best['arg'+field])/32768)
            self.assertLess(abs(float(r['discrepancy'])), float(r['allowance']))
            self.assertEqual(r['sign_discrepancy'], 'unresolved')
        pred = table('predicted')
        self.assertEqual(len(pred), 6)
        for r in pred:
            self.assertEqual(bounds(r, 'combined'), plus(bounds(r, 'prediction'), bounds(r, 'mixed')))
            self.assertEqual(bounds(r, 'observed'), bounds(self.result[case(r)], 'pct'))
            self.assertEqual(r['sign_closure'], 'unresolved')

    def test_full_containment(self):
        for k, r in self.result.items():
            ref = self.limits[k[0]]
            row = self.checks[k]
            self.assertEqual(r['decision'], 'pass')
            self.assertEqual(float(row['clearance_low']), float(r['low_pct'])-float(ref['low_lower']))
            self.assertEqual(float(row['clearance_high']), float(ref['high_upper'])-float(r['high_pct']))
            self.assertGreater(min(float(row[t]) for t in ('clearance_low', 'clearance_high')), .00682)

    def test_report(self):
        doc = (BASE/'RING_MEAN_DIRECT.md').read_text()
        for n, g in enumerate(GAPS, 7):
            rows = [self.result[g, name] for name in NAMES]
            signed = ' | '.join(f"{float(r['pct']):+.5f}%".replace('-', '−') for r in rows)
            high = math.ceil(max(float(r['high_abs_pct']) for r in rows)*1e5)/1e5
            self.assertIn(f'| {n} mm | {signed} | {high:.5f}% |', doc)
