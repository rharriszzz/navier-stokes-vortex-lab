"""Recompute the square-footprint comparison from area, line and refinement tables."""
import json
import math
import operator
import unittest
from itertools import product

from tests.test_ring_grid_archive import (BASE, GAPS, ORIGINS, SIDES, bounds, classification,
                                          combine, magnitude, outward, read, times)
from tests.test_ring_offsets_archive import plus

FOLDER = BASE/'r360'
WIDTHS = (0., .5, .25, .125)
TERMS = ('net', 'circulation')
MID = dict(source=256, angular=64, digits=9, radial=12, order=28, angles=8192)


def index(r):
    return r['release'], r['side'], float(r['width_mm']), r['model']


class SquareArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read(FOLDER/'comparison.csv')
        cls.table = {(r['release'], float(r['width_mm'])): r for r in cls.data}
        cls.b = {(*index(r), r['origin'], r['setting']): r for r in read(FOLDER/'budgets.csv')}
        cls.u = {(*index(r), r['origin'], r['term']): r for r in read(FOLDER/'uncertainty.csv')}
        cls.sides = {index(r): r for r in read(FOLDER/'rims.csv')}
        cls.controls = json.loads((FOLDER/'controls.json').read_text())
        cls.ideal = {r['release']: r for r in read(BASE/'r353/comparison.csv') if r['fraction'] == '0.5'}

    def test_inventory_and_physical_probes(self):
        self.assertEqual(set(self.table), set(product(GAPS, WIDTHS)))
        expected = set(product(GAPS, SIDES, WIDTHS, ['mean'])) | set(
            product(GAPS, SIDES, [.5], ['leading']))
        self.assertEqual(set(self.sides), expected)
        self.assertEqual((len(self.u), len(self.b)), (120, 780))
        self.assertEqual(len(self.controls['polynomial']), 8)
        self.assertEqual(len(self.controls['direct']), 12)
        self.assertEqual(self.controls['source_half_width'], 3.25)
        self.assertEqual(self.controls['output_half_width'], 3.)
        probes = read(FOLDER/'probes.csv')
        self.assertEqual(len(probes), 48)
        self.assertEqual(sum(int(r['count']) for r in probes), 576)
        for r in probes:
            for key in ('primitive', 'velocity', 'quadrature'):
                self.assertLess(float(r[key]), 1e-8)

    def test_error_accounting(self):
        for r in self.b.values():
            n = int(r['order'])
            self.assertGreater(int(r['angles']), int(r['degree']))
            if r['model'] == 'leading':
                self.assertEqual(float(r['velocity_remainder']), 0.)
            else:
                v = (3600*math.pi*60*math.factorial(n//2)/(4*math.pi**2*(n+1))
                     *2*1.625**n/math.factorial(n)*2*n)
                self.assertGreaterEqual(float(r['velocity_remainder']), v)
                self.assertLess(float(r['velocity_remainder']), v*(1+1e-12))
        for index0, result in self.sides.items():
            for term in TERMS:
                subtotals, values, extra = [], [], []
                for origin in ORIGINS:
                    k = (*index0, origin)
                    u, row = self.u[*k, term], self.b[*k, 'fine']
                    value = float(row[term])
                    values.append(value)
                    extra.append(float(row['integral_remainder']))
                    pieces = dict(drift=float(row['drift_'+term]), area=abs(float(u['surface'])-value),
                                  probe=float(u['probe']),
                                  primitive=abs(float(self.b[*k, 'primitive'][term])-value))
                    for axis, n in MID.items():
                        pieces[axis] = abs(float(self.b[*k, f'{axis}_{n}'][term])-value)
                    for name, change in pieces.items():
                        self.assertLess(change, 2e-5)
                        self.assertEqual(change, float(u[name]))
                    self.assertEqual(float(u['floor']), 2e-5)
                    self.assertAlmostEqual(2e-5+sum(pieces.values()), float(u['subtotal']), delta=1e-17)
                    subtotals.append(float(u['subtotal']))
                shift = abs(values[1]-values[0])
                self.assertLess(shift, 2e-5)
                error = max(subtotals)+shift+max(extra)
                for o in ORIGINS:
                    self.assertEqual(float(self.u[*index0, o, term]['total']), error)
                self.assertEqual(bounds(result, term), outward(values[0], values[0]-error,
                                                               values[0]+error))

    def test_zero_and_changes(self):
        changes = read(FOLDER/'changes.csv')
        self.assertEqual(len(changes), 48)
        for k in GAPS:
            for side in SIDES:
                point = self.sides[k, side, 0., 'mean']
                self.assertLess(abs(float(point['net'])-float(self.ideal[k][side])), 4e-5)
                self.assertLess(abs(float(point['circulation'])-1800.), 4e-5)
        for r in changes:
            k, side, w, term = r['release'], r['side'], float(r['width_mm']), r['term']
            measure = bounds(self.sides[k, side, w, 'mean'], term)
            base = bounds(self.sides[k, side, 0., 'mean'], term)
            q = times(((w/.5)**2,)*3, bounds(self.sides[k, side, .5, 'leading'], term))
            self.assertEqual(bounds(r, 'point'), base)
            self.assertEqual(bounds(r, 'mean'), measure)
            self.assertEqual(bounds(r, 'change'), combine(measure, base))
            self.assertEqual(bounds(r, 'quadratic'), q)
            self.assertEqual(bounds(r, 'higher'), combine(combine(measure, base), q))
            if w and term == 'circulation':
                self.assertEqual(r['sign_change'], 'negative')

    def test_estimate_intervals(self):
        for (k, w), row in self.table.items():
            factor, effect = (bounds(self.ideal[k], t) for t in ('factor', 'effect'))
            def pair(width, model):
                return [bounds(self.sides[k, side, width, model], 'net') for side in SIDES]
            def percent(x):
                return combine(times((100.,)*3, x), effect, operator.truediv)
            front, back = pair(w, 'mean')
            estimate = times(factor, combine(front, back))
            zero = times(factor, combine(*pair(0., 'mean')))
            q = times(factor, combine(*(times(((w/.5)**2,)*3, s) for s in pair(.5, 'leading'))))
            delta = combine(estimate, zero)
            higher = combine(delta, q)
            pct = percent(combine(estimate, effect))
            prediction = plus(zero, q)
            parts = dict(factor=factor, effect=effect, estimate=estimate, zero=zero,
                         averaging=delta, averaging_pct=percent(delta), quadratic=q,
                         quadratic_pct=percent(q), higher=higher, higher_pct=percent(higher),
                         prediction=prediction, prediction_pct=percent(combine(prediction, effect)),
                         pct=pct, abs_pct=magnitude(pct), margin=combine((1.,)*3, magnitude(pct)))
            for term, t in parts.items():
                self.assertEqual(bounds(row, term), t)
                err = max(t[0]-t[1], t[2]-t[0])
                self.assertEqual(float(row['error_'+term]), err)
                self.assertEqual(row['sign_'+term], classification(t[0], err))
            self.assertEqual(row['sign_higher_pct'], 'unresolved')
            self.assertEqual(row['decision'], 'pass')
            self.assertEqual(row['sign_margin'], 'positive')

    def test_summary(self):
        report = (BASE/'RING_AVERAGE.md').read_text()
        for width in WIDTHS:
            vals = [math.ceil(float(self.table[k, width]['high_abs_pct'])*1e5)/1e5 for k in GAPS]
            label = f'{width:g} mm' if width else 'Point'
            self.assertIn(f'| {label} | '+''.join(f'{v:.5f}% | ' for v in vals).rstrip(), report)
        smallest = min(self.data, key=lambda r: float(r['low_margin']))
        self.assertEqual((smallest['release'], smallest['width_mm']), ('gap_low', '0.5'))
        self.assertEqual(sum(r['sign_averaging_pct'] == 'positive' for r in self.data), 5)
