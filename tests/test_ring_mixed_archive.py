"""Reconstruct the two uniform bounds and fixed-placement comparisons from R357."""
import json
import math
import operator
import unittest
from itertools import product

from tests.test_ring_grid_archive import (BASE, GAPS, ORIGINS, SIDES, bounds, classification,
                                          combine, magnitude, outward, read, times)

FOLDER = BASE/'r357'
TERMS = ('mixed', 'interaction')


def phase(r):
    return float(r['phase_x']), float(r['phase_z'])


def difference(values, x, z):
    return combine(combine(values[x, z], values[x, 0.]), combine(values[0., z], values[0., 0.]))


class MixedArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rims = {(r['release'], r['side']): r for r in read(FOLDER/'rims.csv')}
        cls.b = {(r['release'], r['side'], r['origin'], r['setting']): r
                 for r in read(FOLDER/'budgets.csv')}
        cls.checks = json.loads((FOLDER/'controls.json').read_text())
        cls.direct = read(BASE/'r356/comparison.csv')
        cls.rows = read(FOLDER/'comparison.csv')

    def test_control_and_counts(self):
        self.assertEqual(set(self.rims), set(product(GAPS, SIDES)))
        self.assertEqual(len(self.b), 156)
        self.assertEqual(len(self.checks['direct']), 12)
        self.assertEqual(len(self.checks['polynomial']), 2)
        for x in self.checks['polynomial']:
            self.assertGreater(abs(x['reference']), 1e-7)
            self.assertLess(abs(x['primary']-x['reference']), 1e-11)
            self.assertLess(abs(x['other']-x['reference']), 1e-11)
        for x in self.checks['patches']:
            self.assertEqual(x['samples'], 673)
            self.assertLess(x['velocity_mm_s'], 1e-8)
            self.assertLess(x['local_coefficient'], 1e-9)

    def test_remainders_and_frequency(self):
        terms = {'mixed': 9/4, 'interaction': 5/2}
        for r in self.b.values():
            n = int(r['order'])
            self.assertGreater(int(r['angular_count']), 2*int(r['bandwidth']))
            bound = (3600*60*math.pi/(4*math.pi**2*(n+1))*math.factorial(n//2)
                     *2*1.5**n/math.factorial(n)*2*n)
            self.assertGreaterEqual(float(r['velocity_remainder']), bound)
            self.assertLess(float(r['velocity_remainder']), bound*1.000000000001)
            for name, multiplier in terms.items():
                tail = float(r['max_length_mm'])*multiplier**2*float(r['velocity_remainder'])
                self.assertAlmostEqual(float(r[name+'_tail']), tail, delta=1e-17)
                self.assertGreaterEqual(float(r[name]), float(r[name+'_poly'])+tail)

    def test_all_terms(self):
        modes = read(FOLDER/'modes.csv')
        self.assertEqual([int(row['mode']) for row in modes], list(range(32)))
        for row in modes[:4]:
            self.assertEqual(float(row['amplitude']), 0.)
        pieces = read(FOLDER/'terms.csv')
        self.assertEqual(len(pieces), 4704)
        for key in self.rims:
            rows = [r for r in pieces if (r['release'], r['side']) == key]
            ij = {(int(r['x_mode']), int(r['z_mode'])) for r in rows}
            self.assertEqual(ij, set(product(range(4, 32), repeat=2)))
            for name, k in (('mixed', 'amplitude'), ('interaction', 'span')):
                for r in rows:
                    coeff = math.tau*float(r['rms'])
                    for axis in ('x_mode', 'z_mode'):
                        coeff *= float(modes[int(r[axis])][k])
                    self.assertEqual(float(r[name]), coeff)
                fine = self.b[*key, 'peak', 'fine']
                total = math.fsum(float(r[name]) for r in rows)
                self.assertAlmostEqual(total, float(fine[name+'_poly']), delta=1e-16)

    def test_charges(self):
        charges = read(FOLDER/'uncertainty.csv')
        self.assertEqual(len(charges), 24)
        axes = dict(source=256, radial=12, angular=64, digits=9, order=28, samples=8192)
        for key, r in self.rims.items():
            for name, floor in [('mixed', .00002), ('interaction', .00008)]:
                parts = []
                values = []
                for o in ORIGINS:
                    info, = [a for a in charges if (a['release'], a['side'], a['term'], a['origin'])
                             == (*key, name, o)]
                    b = lambda setting: float(self.b[*key, o, setting][name])
                    values.append(b('fine'))
                    changes = {k: abs(values[-1]-b(f'{k}_{n}')) for k, n in axes.items()}
                    changes['independent'] = abs(values[-1]-b('independent'))
                    self.assertLess(max(changes.values()), .00002)
                    self.assertEqual(float(info['floor']), floor)
                    self.assertTrue(all(float(info[k]) == v for k, v in changes.items()))
                    parts.append(float(info['subtotal']))
                    self.assertAlmostEqual(parts[-1], floor+sum(changes.values()), delta=1e-18)
                shift = abs(values[0]-values[1])
                self.assertLess(shift, .00002)
                total = max(parts)+shift
                self.assertEqual(bounds(r, name), outward(values[0], values[0]-total, values[0]+total))

    def test_reconstruction(self):
        old = read(BASE/'r356/rims.csv')
        new = read(FOLDER/'observations.csv')
        checks = read(FOLDER/'checks.csv')
        actual = read(FOLDER/'interactions.csv')
        self.assertEqual(tuple(map(len, (new, checks, actual))), (384, 384, 192))
        for key in self.rims:
            def side(data):
                return {phase(r): r for r in data if (r['release'], r['side']) == key}
            nets = {k: bounds(r, 'net') for k, r in side(old).items()}
            mixed = {k: bounds(r, 'mixed') for k, r in side(new).items()}
            self.assertEqual(set(mixed), set(nets))
            self.assertEqual(len(mixed), 64)
            for p, c in side(checks).items():
                self.assertEqual(bounds(c, 'direct'), difference(nets, *p))
                self.assertEqual(bounds(c, 'rebuilt'), difference(mixed, *p))
                self.assertLess(abs(float(c['discrepancy'])), 8e-5)
                self.assertLess(abs(mixed[p][0]), float(self.rims[key]['mixed']))
                self.assertLess(abs(float(c['rebuilt'])), float(self.rims[key]['interaction']))
        earlier = {(r['release'], phase(r)): r for r in self.direct}
        for row in actual:
            prior = earlier.pop((row['release'], phase(row)))
            self.assertEqual(bounds(row, 'direct'), bounds(prior, 'interaction'))
            self.assertEqual(row['sign_pct'], 'unresolved')
            self.assertLess(abs(float(row['discrepancy'])), 1e-10)
        self.assertFalse(earlier)

    def test_summary(self):
        for r in self.rows:
            label = r['release']
            earlier = [a for a in self.direct if a['release'] == label]
            k = bounds(earlier[0], 'factor')
            effect = bounds(earlier[0], 'effect')
            margin = tuple(map(min, zip(*(bounds(x, 'margin') for x in earlier))))
            self.assertEqual(bounds(r, 'observed'), margin)
            for name in TERMS:
                a, b = [bounds(self.rims[label, side], name) for side in SIDES]
                total = combine(a, times((-1.,)*3, b))
                pct = combine(times((100.,)*3, times(k, total)), magnitude(effect), operator.truediv)
                self.assertEqual(bounds(r, name+'_pct'), pct)
                left = combine(margin, pct)
                self.assertEqual(bounds(r, name+'_left'), left)
                error = max(left[0]-left[1], left[2]-left[0])
                self.assertEqual(classification(left[0], error), 'positive')
                self.assertEqual(r[name+'_decision'], 'room')

    def test_report(self):
        report = (BASE/'RING_MIXED.md').read_text()
        for gap, row in enumerate(self.rows, 7):
            fields = ['low_observed', 'high_mixed_pct', 'high_interaction_pct', 'low_interaction_left']
            rounding = (math.floor, math.ceil, math.ceil, math.floor)
            cells = [f'{rnd(float(row[k])*1e5)/1e5:.5f}' for k, rnd in zip(fields, rounding, strict=True)]
            self.assertIn(f'| {gap} mm | '+' | '.join(cells)+' |', report)
