"""Rebuild R364 using the archived sectors, empirical errors and outward interval arithmetic."""
from collections import defaultdict
from itertools import product
import json
import math
import operator
import unittest

from tests import test_ring_offsets_archive as offsets
from tests.test_ring_grid_archive import (BASE, GAPS, ORIGINS, SIDES, bounds, classification,
                                          combine, magnitude, outward, read, times)
from tests.test_ring_offsets_archive import AXES, P, T, index, plus, rounded

FOLDER = BASE/'r364'
INDICES = range(17)


def at(row):
    return row['release'], row['phase_x'], row['phase_z'], row['width_mm']


def key(row):
    return row['release'], row['axis'], int(row['width_index'])


class RangeArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = defaultdict(list)
        for s in read(FOLDER/'sectors.csv'):
            cls.s[key(s)].append(s)
        cls.u = {index(r): r for r in read(FOLDER/'uncertainty.csv')}
        cls.c = {index(r): r for r in read(FOLDER/'charges.csv')}
        cls.r = {key(r): r for r in read(FOLDER/'ranges.csv')}
        cls.w = {(r['release'], int(r['width_index'])): r for r in read(FOLDER/'widths.csv')}
        cls.results = {r['release']: r for r in read(FOLDER/'comparison.csv')}
        cls.b = {(*index(r), r['setting']): r for r in read(FOLDER/'budgets.csv')}
        cls.old = {r['release']: r for r in read(BASE/'r363/comparison.csv')}

    def test_inventory_and_controls(self):
        self.assertEqual(set(self.c), set(product(GAPS, SIDES, AXES, ORIGINS)))
        self.assertEqual(set(self.u), set(self.c))
        self.assertEqual(set(self.r), set(product(GAPS, AXES, INDICES)))
        self.assertEqual(set(self.s), set(self.r))
        self.assertEqual(set(self.w), set(product(GAPS, INDICES)))
        self.assertEqual(set(self.results), set(GAPS))
        self.assertEqual(len(self.b), 384)
        data = json.loads((FOLDER/'controls.json').read_text())
        extra = data.pop('response')
        self.assertEqual(data, json.loads((BASE/'r363/controls.json').read_text()))
        self.assertEqual(len(extra), 4)
        for r in extra:
            self.assertLess(r['zero'], 1e-11)
            self.assertLess(r['discrepancy'], r['total'])

    def test_analytic_charges(self):
        for r in self.c.values():
            self.assertGreater(float(r['jumps']), 0.)
            expected = ((math.tau/T)**2/8)*(float(r['smooth'])+float(r['jumps']))
            self.assertAlmostEqual(float(r['trapezoid']), expected, delta=1e-20)
            self.assertAlmostEqual(float(r['between']), float(r['lipschitz'])/(2*P), delta=1e-18)
            total = sum(float(r[k]) for k in ('trapezoid', 'assignment', 'between'))
            self.assertGreaterEqual(float(r['total']), total)
            self.assertLess(float(r['total']), .000051)
            self.assertNotIn('velocity', r)

    def test_sensitivity(self):
        offsets.OffsetArchive.test_sensitivity(self)

    def test_split_probes(self):
        rows = read(FOLDER/'probes.csv')
        self.assertEqual(len(rows), 192)
        for r in rows:
            phase = float(r['phase'])
            self.assertEqual(phase, float(r['phase_'+r['axis']]))
            self.assertEqual(int(r['node']), round(phase*P) % P)
            diff = abs(float(r['direct'])-float(r['estimate']))
            self.assertEqual(float(r['difference']), diff)
            c = self.c[index(r)]
            allowance = float(c['total'])-(float(c['between']) if (phase*P).is_integer() else 0.)
            self.assertEqual(float(r['limit']), allowance)
            self.assertLess(diff, min(allowance, 2e-5))
            self.assertLess(float(r['drift']), 1e-8)
        for k, u in self.u.items():
            probes = [r for r in rows if index(r) == k]
            self.assertEqual(len(probes), 8)
            for name in ('drift', 'gauss', 'split'):
                field = 'difference' if name == 'split' else name
                self.assertEqual(float(u[name]), max(float(r[field]) for r in probes))

    def test_shared_phase_sectors(self):
        for idx, r in self.r.items():
            sectors = self.s[idx]
            self.assertEqual(len(sectors), 64)
            for i, s in enumerate(sectors):
                self.assertEqual(float(s['start']), i/64)
                self.assertEqual(int(s['count']), P//64)
                self.assertLessEqual(float(s['minimum']), float(s['first']))
                self.assertGreaterEqual(float(s['maximum']), float(s['first']))
                for k in ('argmin', 'argmax'):
                    self.assertEqual(int(s[k])//(P//64), i)
            label, axis, _ = idx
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

    def test_shared_width_and_signed_endpoints(self):
        direct = {r['release']: r for r in read(BASE/'r353/comparison.csv') if r['fraction'] == '0.5'}
        for gap, row in self.results.items():
            c, mixed = [bounds(self.old[gap], k) for k in ('constant', 'mixed')]
            base = bounds(direct[gap], 'pct')
            lows, highs = [], []
            for q in INDICES:
                x, z = [self.r[gap, k, q] for k in AXES]
                lo, hi = [plus(base, c, bounds(x, k), bounds(z, k)) for k in ('low_pct', 'high_pct')]
                allowance = plus(bounds(x, 'allowance'), bounds(z, 'allowance'), mixed)
                a, b = combine(lo, allowance), plus(hi, allowance)
                for name, triple in dict(low_knots=lo, high_knots=hi, allowance=allowance,
                                         lower=a, upper=b).items():
                    self.assertEqual(bounds(self.w[gap, q], name), triple)
                lows.append(a)
                highs.append(b)
            a = tuple(map(min, zip(*lows)))
            b = tuple(map(max, zip(*highs)))
            self.assertEqual((a, b), (lows[-1], highs[-1]))
            worst = tuple(map(max, zip(magnitude(a), magnitude(b))))
            margin = combine((1.,)*3, worst)
            for name, triple in dict(base=base, constant=c, mixed=mixed,
                                     lower=a, upper=b, worst=worst, margin=margin).items():
                self.assertEqual(bounds(row, name), triple)
                error = max(triple[0]-triple[1], triple[2]-triple[0])
                self.assertEqual(float(row['error_'+name]), error)
                self.assertEqual(row['sign_'+name], classification(triple[0], error))
            self.assertEqual(row['sign_margin'], 'positive')
            self.assertEqual(row['decision'], 'sufficient')

    def test_earlier_placements(self):
        old = {at(r): r for r in read(BASE/'r362/comparison.csv')}
        obs = {(*at(r), r['side']): r for r in read(BASE/'r363/observations.csv')}
        rims = {}
        for r in read(FOLDER/'rims.csv'):
            k = (*at(r), r['side'])
            ref = obs.pop(k)
            for name in AXES:
                change = combine(bounds(r, name), bounds(ref, name))
                self.assertEqual(bounds(r, 'difference_'+name), change)
                self.assertLess(abs(change[0]), 2e-5)
            rebuilt = plus(*(bounds(r, n) for n in ('base', 'constant', 'x', 'z', 'mixed')))
            self.assertEqual(bounds(r, 'rebuilt'), rebuilt)
            self.assertLess(abs(float(r['discrepancy'])), 6*2e-5)
            self.assertEqual(r['sign_discrepancy'], 'unresolved')
            rims[k] = rebuilt
        self.assertFalse(obs)
        for r in read(FOLDER/'checks.csv'):
            g = r['release']
            factor = bounds(self.old[g], 'factor')
            prior = old.pop(at(r))
            a, b = [rims.pop((*at(r), side)) for side in SIDES]
            self.assertEqual(bounds(r, 'rebuilt'), times(factor, combine(a, b)))
            self.assertEqual(bounds(r, 'direct'), bounds(prior, 'estimate'))
            self.assertLess(abs(float(r['discrepancy'])), 12*2e-5*factor[2])
            self.assertEqual(r['sign_discrepancy'], 'unresolved')
            self.assertLess(float(self.results[g]['low_lower']), float(prior['low_pct']))
            self.assertGreater(float(self.results[g]['high_upper']), float(prior['high_pct']))
        self.assertFalse(old or rims)

    def test_report(self):
        report = (BASE/'RING_MEAN_RANGE.md').read_text()
        for i, gap in enumerate(GAPS, 7):
            r = self.results[gap]
            low = rounded(r['low_lower'], math.floor)
            high = rounded(r['high_upper'], math.ceil)
            left = math.floor(float(r['low_margin'])*1e5)/1e5
            self.assertIn(f'| {i} mm | {low}% | {high}% | {left:.5f} |', report)
