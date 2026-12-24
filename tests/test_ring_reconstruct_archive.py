"""Recompute the reconstruction gains and verify the original measurements and node bounds."""
import json
import math
import unittest
from collections import Counter
from itertools import product

from tests.test_ring_grid_archive import (BASE, FLOORS, GAPS, PHASE, SIDES, SamplingChecks, bounds,
                                          classification, combine, key, magnitude, outward, read)
from tests.test_ring_windows_archive import WIDTHS, index

FOLDER = BASE/'r362'
PRIOR = BASE/'r361'


def table(name):
    return read(FOLDER/(name+'.csv'))


def positions(folder, name, sides=False):
    return {(*index(r), r['side']) if sides else index(r): r for r in read(folder/(name+'.csv'))}


class MeanArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = positions(FOLDER, 'comparison')
        cls.prior = positions(PRIOR, 'comparison')
        cls.sides = positions(FOLDER, 'charged', True)
        cls.raw = positions(FOLDER, 'rims', True)
        cls.old = positions(PRIOR, 'charged', True)
        cls.gains = positions(FOLDER, 'gains')
        cls.other = positions(FOLDER, 'side_gains', True)
        cls.ideal = {r['release']: r for r in read(BASE/'r353/comparison.csv') if r['fraction'] == '0.5'}

    def test_controls(self):
        self.assertEqual(set(self.results), set(product(GAPS, (.5,), PHASE, PHASE, WIDTHS)))
        self.assertEqual(set(self.results), set(self.prior))
        self.assertEqual(set(self.results), set(self.gains))
        self.assertEqual(set(self.sides), {(*k, s) for k, s in product(self.results, SIDES)})
        self.assertEqual(set(self.sides), set(self.other))
        c = json.loads((FOLDER/'controls.json').read_text())
        self.assertLess(c['max_relative_level'], 1e-10)
        self.assertEqual(len(c['direct']), 12)
        self.assertEqual(len(c['affine']), 4)
        self.assertEqual(len(c['polynomial']), 32)
        for r in c['polynomial']:
            self.assertLess(r['integral'], 2e-5)
            self.assertLess(r['velocity'], 1e-9)

    def test_node_identity(self):
        self.assertEqual((FOLDER/'nodes.csv').read_bytes(), (PRIOR/'nodes.csv').read_bytes())
        nodes = positions(FOLDER, 'nodes', True)
        checked = positions(FOLDER, 'identity', True)
        self.assertEqual(set(self.sides), set(checked))
        for ix, r in checked.items():
            n = nodes[ix]
            for count in ('128', '256', '512'):
                self.assertRegex(r['digest_'+count], r'^[a-f0-9]{64}$')
            for origin, term in product(('peak', 'line'), ('net', 'circulation')):
                self.assertLess(abs(float(r[origin+'_'+term])), 2e-5)
            self.assertLess(float(r['reindex']), 1e-9)
            rho = float(r['width_mm'])/.5
            norm = 1.25+rho**2/6
            self.assertEqual(float(r['ratio']), rho)
            self.assertEqual(float(r['weight']), norm)
            self.assertEqual(float(r['derivative']), 1.75+rho**2/6)
            scale = float(n['length'])*norm**2
            budget = sum(float(n[k]) for k in ('direct', 'refinement', 'primitive', 'order'))
            num = math.nextafter(scale*budget, math.inf)
            tail = math.nextafter(scale*float(n['velocity_remainder']), math.inf)
            allowance = math.nextafter(num+tail, math.inf)
            self.assertEqual(float(r['allowance']), allowance)
            self.assertLess(allowance, 2e-5)
            for k in FLOORS:
                self.assertEqual(bounds(self.sides[ix], k),
                                 combine(bounds(self.raw[ix], k), outward(0., -allowance, allowance)))

    def test_all_integrals(self):
        datasets = [table(k) for k in ('budgets', 'uncertainty')]
        self.assertEqual(tuple(map(len, datasets)), (2112, 768))
        for w in WIDTHS:
            self.c = [r for r in self.results.values() if float(r['width_mm']) == w]
            self.b, self.u = [[r for r in q if float(r['width_mm']) == w] for q in datasets]
            self.budgets = {(*key(r), r['side'], r['origin'], r['setting']): r for r in self.b}
            self.rims = {(*key(r), r['side']): r for r in self.raw.values() if float(r['width_mm']) == w}
            SamplingChecks.test_uncertainty(self)
            SamplingChecks.test_roots_and_drift(self)
            self.r = [r for r in self.sides.values() if float(r['width_mm']) == w]
            self.rims = {(*key(r), r['side']): r for r in self.r}
            SamplingChecks.test_signed_circulation_and_sampling(self)
            SamplingChecks.test_signed_decomposition_and_corners(self)

    def test_zero_width(self):
        for k, row in self.results.items():
            if k[-1]:
                continue
            # The independent moment solve replaces Newton evaluation, so the
            # two numerical error budgets need not be bitwise identical.
            self.assertEqual(row['estimate'], self.prior[k]['estimate'])
            self.assertEqual(self.gains[k]['sign_shift'], 'unresolved')
            for side in SIDES:
                for term in FLOORS:
                    before = bounds(self.old[*k, side], term)
                    after = bounds(self.sides[*k, side], term)
                    self.assertEqual(before[0], after[0])
                    self.assertLess(max(abs(x-y) for x, y in zip(before, after)), 1e-10)

    def test_signed_gains(self):
        changes = [('sampling', 'change_pct'), ('final', 'pct'), ('flux', 'change'),
                   ('circulation', 'loop_pct')]
        classes = dict(positive='improved', negative='degraded', unresolved='unresolved')
        for name, term in changes:
            if term in ('change_pct', 'pct'):
                gains, earlier, current = self.gains, self.prior, self.results
            else:
                gains, earlier, current = self.other, self.old, self.sides
            for k, row in gains.items():
                old, new = bounds(earlier[k], term), bounds(current[k], term)
                self.assertEqual(bounds(row, 'old_'+term), old)
                self.assertEqual(bounds(row, 'new_'+term), new)
                gain = combine(magnitude(old), magnitude(new))
                self.assertEqual(bounds(row, name), gain)
                sign = classification(gain[0], max(gain[0]-gain[1], gain[2]-gain[0]))
                self.assertEqual(row['decision_'+name], classes[sign])

    def test_miss_and_losses(self):
        positive = [r for r in self.gains.values() if float(r['width_mm'])]
        self.assertEqual(len(positive), 36)
        self.assertTrue(all(r['new_decision'] == 'pass' for r in positive))
        miss, = [r for r in positive if r['old_decision'] == 'fail']
        self.assertEqual(index(miss), ('gap_low', .5, 0., .5, .5))
        self.assertLess(float(miss['high_new_pct']), .97503)
        self.assertEqual(miss['decision_final'], 'improved')
        self.assertEqual(Counter(r['decision_final'] for r in positive),
                         dict(improved=10, degraded=6, unresolved=20))
        self.assertEqual(Counter(r['decision_sampling'] for r in positive),
                         dict(improved=9, degraded=2, unresolved=25))
        self.assertEqual(sum(r['decision_sampling'] == 'improved' and r['decision_final'] == 'degraded'
                             for r in positive), 3)
        self.assertEqual(sum(r['decision_circulation'] == 'improved' for r in self.other.values()), 72)

    def test_report(self):
        report = (BASE/'RING_RECONSTRUCT.md').read_text()
        for w in WIDTHS:
            label = f'{w:g} mm' if w else 'Point'
            limits = [max(float(r['high_abs_pct']) for k, r in self.results.items()
                          if k[0] == gap and k[-1] == w) for gap in GAPS]
            self.assertIn(f'| {label} | '+''.join(f'{math.ceil(1e5*v)/1e5:.5f}% | ' for v in limits)
                          +'12/12 |', report)
