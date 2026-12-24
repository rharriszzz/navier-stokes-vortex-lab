"""Independently rebuild grid uncertainties, interactions and the counterexample."""
import json
import math
import operator
import unittest
from collections import Counter
from itertools import product

from tests.test_ring_grid_archive import (BASE, FLOORS, GAPS, PHASE, SIDES, SamplingChecks, bounds,
                                          classification, combine, key, outward, read, times)
from tests.test_ring_offsets_archive import plus

FOLDER = BASE/'r361'
WIDTHS = (0., .5, .25, .125)


def rows(name):
    return read(FOLDER/(name+'.csv'))


def index(r):
    return (*key(r), float(r['width_mm']))


class WindowArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.allrows = rows('comparison')
        cls.table = {index(r): r for r in cls.allrows}
        cls.controls = json.loads((FOLDER/'controls.json').read_text())
        cls.raw = {(*index(r), r['side']): r for r in rows('rims')}
        cls.full = {(*index(r), r['side']): r for r in rows('charged')}
        cls.nodes = {(*index(r), r['side']): r for r in rows('nodes')}
        cls.ideal = {r['release']: r for r in read(BASE/'r353/comparison.csv') if r['fraction'] == '0.5'}
        cls.means = {(r['release'], float(r['width_mm'])): r for r in read(BASE/'r360/comparison.csv')}
        cls.changes = {(*index(r), r['quantity']): r for r in rows('changes')}

    def test_grid_inventory(self):
        self.assertEqual(set(self.table), set(product(GAPS, (.5,), PHASE, PHASE, WIDTHS)))
        self.assertEqual(set(self.full), {(*k, s) for k, s in product(self.table, SIDES)})
        self.assertEqual(set(self.nodes), set(self.full))
        self.assertEqual(set(self.raw), set(self.full))
        self.assertEqual(len(self.controls['averages']), 32)
        self.assertLess(self.controls['max_relative_level'], 1e-10)
        self.assertEqual(len(self.changes), 144)

    def test_original_controls_and_decisions(self):
        sets = [rows(k) for k in ('budgets', 'uncertainty')]
        self.assertEqual(tuple(map(len, sets)), (2112, 768))
        for w in WIDTHS:
            self.c = [r for r in self.allrows if float(r['width_mm']) == w]
            self.b, self.u = [[r for r in q if float(r['width_mm']) == w] for q in sets]
            self.budgets = {(*key(r), r['side'], r['origin'], r['setting']): r for r in self.b}
            self.rims = {(*key(r), r['side']): r for r in self.raw.values() if float(r['width_mm']) == w}
            SamplingChecks.test_uncertainty(self)
            SamplingChecks.test_roots_and_drift(self)
            self.r = [r for r in self.full.values() if float(r['width_mm']) == w]
            self.rims = {(*key(r), r['side']): r for r in self.r}
            SamplingChecks.test_signed_circulation_and_sampling(self)
            SamplingChecks.test_signed_decomposition_and_corners(self)

    def test_velocity_allowances(self):
        self.assertEqual(sum(int(r['count']) for r in self.nodes.values()), 10836)
        for ix, r in self.nodes.items():
            self.assertGreater(float(r['clearance']), 0.)
            self.assertEqual(float(r['weight']), 25/16)
            self.assertLess(float(r['reindexed']), 1e-9)
            terms = [float(r[k]) for k in ('direct', 'refinement', 'primitive', 'order')]
            self.assertLess(max(terms), 1e-8)
            scale = float(r['length'])*25/16
            numerical = math.nextafter(scale*sum(terms), math.inf)
            bound = math.nextafter(scale*float(r['velocity_remainder']), math.inf)
            charge = math.nextafter(numerical+bound, math.inf)
            self.assertEqual(numerical, float(r['numerical']))
            self.assertEqual(bound, float(r['remainder']))
            self.assertEqual(charge, float(r['allowance']))
            self.assertLess(charge, 2e-5)
            for k in FLOORS:
                actual = bounds(self.full[ix], k)
                expected = combine(bounds(self.raw[ix], k), outward(0., -charge, charge))
                self.assertEqual(actual, expected)
            self.assertEqual(self.full[ix]['sign_loop_pct'], 'negative')

    def test_repeats(self):
        previous = {(*key(r), r['side']): r for r in read(BASE/'r355/rims.csv') if r['h_mm'] == '0.5'}
        for r in rows('repeats'):
            old = previous.pop((*key(r), r['side']))
            measured = self.full[*index(r), r['side']]
            for term, floor in FLOORS.items():
                self.assertEqual(bounds(r, term), combine(bounds(measured, term), bounds(old, term)))
                self.assertLess(abs(float(r[term])), floor)
                self.assertEqual(r['sign_'+term], 'unresolved')
        self.assertFalse(previous)
        previous = {key(r): r for r in read(BASE/'r355/comparison.csv') if r['h_mm'] == '0.5'}
        for r in self.allrows:
            delta = combine(bounds(self.table[*key(r), 0.], 'estimate'), bounds(previous[key(r)], 'estimate'))
            self.assertEqual(bounds(r, 'point_check'), delta)
            self.assertLess(abs(delta[0]), 2*2e-5*float(r['high_factor']))

    def test_four_term_change(self):
        for k, row in self.table.items():
            label, *_, w = k
            for term in (*SIDES, 'estimate'):
                current = bounds(row, term)
                point = bounds(self.table[*k[:-1], 0.], term)
                mean = bounds(self.means[label, w], term)
                raw = bounds(self.means[label, 0.], term)
                grid = combine(point, raw)
                average = combine(mean, raw)
                joint = combine(combine(current, point), average)
                built = plus(raw, grid, average, joint)
                check = self.changes[*k, term]
                for name, val in dict(combined=current, point=point, mean=mean, raw=raw, grid=grid,
                                      averaging=average, interaction=joint, rebuilt=built,
                                      discrepancy=combine(built, current)).items():
                    self.assertEqual(bounds(check, name), val)
                self.assertEqual(check['sign_discrepancy'], 'unresolved')

    def test_signed_contributions(self):
        for r in rows('effects'):
            ref = self.table[index(r)]
            changes = self.changes[*index(r), 'estimate']
            effect = bounds(ref, 'effect')
            def pct(v):
                return combine(times((100.,)*3, v), effect, operator.truediv)
            bias = pct(combine(bounds(changes, 'raw'), effect))
            g, a, j = (pct(bounds(changes, term)) for term in ('grid', 'averaging', 'interaction'))
            separate = plus(bias, g, a)
            combined = bounds(ref, 'pct')
            for name, val in dict(bias=bias, grid=g, averaging=a, interaction=j, separate=separate,
                                  combined=combined, closure=combine(plus(separate, j), combined)).items():
                self.assertEqual(bounds(r, name), val)
                err = max(val[0]-val[1], val[2]-val[0])
                self.assertEqual(r['sign_'+name], classification(val[0], err))
            self.assertEqual(r['sign_interaction'], 'unresolved')

    def test_counterexample(self):
        trials = [r for r in self.allrows if float(r['width_mm'])]
        self.assertEqual(Counter(r['decision'] for r in trials), {'pass': 35, 'fail': 1})
        miss, = [r for r in trials if r['decision'] == 'fail']
        self.assertEqual(index(miss), ('gap_low', .5, 0., .5, .5))
        self.assertGreater(float(miss['low_pct']), 1.02025)
        self.assertLess(float(miss['high_pct']), 1.02326)
        report = (BASE/'RING_WINDOWS.md').read_text()
        for w in WIDTHS:
            group = [r for r in self.allrows if float(r['width_mm']) == w]
            vals = [math.ceil(1e5*max(float(r['high_abs_pct']) for r in group if r['release'] == label))
                    /1e5 for label in GAPS]
            label = f'{w:g} mm' if w else 'Point'
            n = sum(r['decision'] == 'pass' for r in group)
            self.assertIn(f'| {label} | '+''.join(f'{v:.5f}% | ' for v in vals)+f'{n}/12 |', report)
