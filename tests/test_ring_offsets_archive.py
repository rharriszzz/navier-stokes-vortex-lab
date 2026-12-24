"""Rebuild phase intervals from retained sectors, deterministic charges and sensitivity."""
import json
import math
import operator
from itertools import product
import unittest

from tests.test_ring_grid_archive import (BASE, GAPS, ORIGINS, SIDES, bounds, classification,
                                          combine, magnitude, outward, read, times)

FOLDER = BASE/'r358'
AXES = ('x', 'z')
P = 32768
T = 65536


def plus(*terms):
    a = terms[0]
    for b in terms[1:]:
        a = combine(a, times((-1.,)*3, b))
    return a


def index(r):
    return r['release'], r['side'], r['axis'], r['origin']


def rounded(value, way):
    return f'{way(float(value)*1e5)/1e5:+.5f}'.replace('-', '−')


class OffsetArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = read(FOLDER/'sectors.csv')
        cls.u = {index(r): r for r in read(FOLDER/'uncertainty.csv')}
        cls.c = {index(r): r for r in read(FOLDER/'charges.csv')}
        cls.r = {(r['release'], r['axis']): r for r in read(FOLDER/'ranges.csv')}
        cls.results = {r['release']: r for r in read(FOLDER/'comparison.csv')}
        cls.b = {(*index(r), r['setting']): r for r in read(FOLDER/'budgets.csv')}
        cls.old = {r['release']: r for r in read(BASE/'r357/comparison.csv')}

    def test_inventory_and_controls(self):
        self.assertEqual(set(self.c), set(product(GAPS, SIDES, AXES, ORIGINS)))
        self.assertEqual(set(self.u), set(self.c))
        self.assertEqual(set(self.r), set(product(GAPS, AXES)))
        self.assertEqual(set(self.results), set(GAPS))
        self.assertEqual((len(self.s), len(self.b)), (768, 384))
        data = json.loads((FOLDER/'controls.json').read_text())
        for key in ('direct', 'geometry', 'patches'):
            self.assertEqual(data[key], json.loads((BASE/'r357/controls.json').read_text())[key])
        self.assertEqual(len(data['polynomial']), 4)
        for r in data['polynomial']:
            self.assertLess(r['zero'], 1e-11)
            self.assertLess(r['discrepancy'], r['total'])

    def test_analytic_charges(self):
        for r in self.c.values():
            self.assertGreater(float(r['jumps']), 0.)
            expected = ((math.tau/T)**2/8)*(float(r['smooth'])+float(r['jumps']))
            self.assertAlmostEqual(float(r['trapezoid']), expected, delta=1e-20)
            self.assertAlmostEqual(float(r['between']), float(r['lipschitz'])/(2*P), delta=1e-18)
            total = sum(float(r[k]) for k in ('velocity', 'trapezoid', 'assignment', 'between'))
            self.assertGreaterEqual(float(r['total']), total)
            self.assertLess(float(r['total']), .000043)

    def test_sensitivity(self):
        mid = {'angular': 64, 'digits': 9, 'source': 256, 'radial': 12,
               'order': 28, 'angles': T//2, 'phases': P//2}
        for r in self.b.values():
            self.assertLess(int(r['degree'])*2, int(r['angles']))
            self.assertLess(float(r['discarded']), 1e-10)
            self.assertEqual(len(r['digest']), 64)
        for idx, u in self.u.items():
            for name, n in mid.items():
                self.assertEqual(u[name], self.b[*idx, f'{name}_{n}']['change'])
            self.assertEqual(u['independent'], self.b[*idx, 'independent']['change'])
            keys = ('independent', 'gauss', 'drift', 'split', *mid)
            self.assertLess(max(float(u[name]) for name in keys), 2e-5)
            self.assertLess(float(u['shift']), 2e-5)
            self.assertEqual(float(u['floor']), 2e-5)
            subtotal = 2e-5+sum(float(u[name]) for name in keys)
            self.assertAlmostEqual(float(u['subtotal']), subtotal, delta=1e-17)
            larger = max(float(self.u[*idx[:-1], o]['subtotal']) for o in ORIGINS)
            self.assertEqual(float(u['total']), larger+float(u['shift']))

    def test_split_probes(self):
        rows = read(FOLDER/'probes.csv')
        self.assertEqual(len(rows), 288)
        for r in rows:
            self.assertLess(abs(float(r['fine'])-float(r['earlier'])), 2e-5)
            self.assertLess(abs(float(r['fine'])-float(r['shifted'])), 1e-8)
            self.assertEqual(float(r['error']), abs(float(r['at_node'])-float(r['fine'])))
            self.assertLess(float(r['error']), float(r['limit']))
            self.assertEqual(int(r['node']), round(float(r['phase'])*P) % P)

    def test_shared_phase_sectors(self):
        for idx, r in self.r.items():
            sectors = [s for s in self.s if (s['release'], s['axis']) == idx]
            self.assertEqual(len(sectors), 128)
            for i, s in enumerate(sectors):
                self.assertEqual(float(s['start']), i/128)
                self.assertEqual(int(s['count']), P//128)
                self.assertEqual(float(s['facing'])-float(s['far']), float(s['first']))
                self.assertLessEqual(float(s['minimum']), float(s['first']))
                self.assertGreaterEqual(float(s['maximum']), float(s['first']))
                for k in ('argmin', 'argmax'):
                    self.assertEqual(int(s[k])//(P//128), i)
            label, axis = idx
            charge, error = [sum(float(table[label, side, axis, 'peak']['total']) for side in SIDES)
                             for table in (self.c, self.u)]
            self.assertEqual((float(r['charge']), float(r['uncertainty'])), (charge, error))
            prior = self.old[label]
            scale = combine(times((100.,)*3, bounds(prior, 'factor')), bounds(prior, 'effect'),
                            operator.truediv)
            self.assertLess(scale[2], 0)
            for term, op, side in (('maximum', max, 'low_pct'), ('minimum', min, 'high_pct')):
                x = op(float(s[term]) for s in sectors)
                flux = outward(x, x-error, x+error)
                self.assertEqual(bounds(r, term), flux)
                self.assertEqual(bounds(r, side), times(scale, flux))
            self.assertEqual(bounds(r, 'allowance'), times(magnitude(scale), (charge,)*3))

    def test_signed_endpoints(self):
        direct = {r['release']: r for r in read(BASE/'r353/comparison.csv') if r['fraction'] == '0.5'}
        for gap, row in self.results.items():
            x, z = [self.r[gap, k] for k in AXES]
            mixed = bounds(self.old[gap], 'mixed_pct')
            base = bounds(direct[gap], 'pct')
            lo, hi = [plus(base, bounds(x, k), bounds(z, k)) for k in ('low_pct', 'high_pct')]
            allowance = plus(bounds(x, 'allowance'), bounds(z, 'allowance'), mixed)
            a, b = combine(lo, allowance), plus(hi, allowance)
            worst = tuple(map(max, zip(magnitude(a), magnitude(b))))
            margin = combine((1.,)*3, worst)
            for name, triple in dict(base=base, low_knots=lo, high_knots=hi, mixed=mixed,
                                     allowance=allowance, lower=a, upper=b, worst=worst,
                                     margin=margin).items():
                self.assertEqual(bounds(row, name), triple)
                error = max(triple[0]-triple[1], triple[2]-triple[0])
                self.assertEqual(float(row['error_'+name]), error)
                self.assertEqual(row['sign_'+name], classification(triple[0], error))
            self.assertEqual(row['sign_margin'], 'positive')
            self.assertEqual(row['decision'], 'sufficient')

    def test_finite_placements(self):
        old = {(r['release'], r['phase_x'], r['phase_z']): r for r in read(BASE/'r356/comparison.csv')}
        sides = read(FOLDER/'rims.csv')
        self.assertEqual(len(sides), 384)
        for row in sides:
            rebuilt = plus(*(bounds(row, k) for k in ('base', 'x', 'z', 'joint')))
            self.assertEqual(bounds(row, 'rebuilt'), rebuilt)
            self.assertLess(abs(float(row['discrepancy'])), 5*2e-5)
            self.assertEqual(row['sign_discrepancy'], 'unresolved')
        for row in read(FOLDER/'checks.csv'):
            label = row['release']
            prev = old.pop((label, row['phase_x'], row['phase_z']))
            self.assertEqual(bounds(row, 'direct'), bounds(prev, 'estimate'))
            self.assertLess(abs(float(row['discrepancy'])), 2e-7)
            self.assertEqual(row['sign_discrepancy'], 'unresolved')
            self.assertLess(float(self.results[label]['low_lower']), float(prev['low_pct']))
            self.assertGreater(float(self.results[label]['high_upper']), float(prev['high_pct']))
        self.assertFalse(old)

    def test_report(self):
        report = (BASE/'RING_OFFSETS.md').read_text()
        for i, gap in enumerate(GAPS, 7):
            r = self.results[gap]
            low = rounded(r['low_lower'], math.floor)
            high = rounded(r['high_upper'], math.ceil)
            left = math.floor(float(r['low_margin'])*1e5)/1e5
            self.assertIn(f'| {i} mm | {low}% | {high}% | {left:.5f} |', report)
