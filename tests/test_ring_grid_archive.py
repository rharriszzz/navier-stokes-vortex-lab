"""Rebuild the two-sided sampling comparison using only the standard library."""
import csv
import json
import math
import operator
import unittest
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

BASE = Path('docs/physics-first')
GAPS = ('gap_low', 'nominal', 'gap_high')
PITCH = (.5, .25, .125)
PHASE = (0., .5)
ORIGINS = ('peak', 'line')
SIDES = ('facing', 'far')
AXES = {'source': (128, 256), 'radial': (8, 12), 'angular': (32, 64),
        'digits': (5, 9), 'gauss': (4, 8)}
FLOORS = {'net': 2e-5, 'circulation': 2e-5, 'outward': .001, 'inward': .001}


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def key(row):
    return (row['release'], *(float(row[k]) for k in ('h_mm', 'phase_x', 'phase_z')))


def bounds(row, term):
    return tuple(float(row[p+term]) for p in ('', 'low_', 'high_'))


def outward(center, low, high):
    return center, math.nextafter(low, -math.inf), math.nextafter(high, math.inf)


def combine(a, b, op=operator.sub):
    corner = [op(x, y) for x, y in product(a[1:], b[1:])]
    return outward(op(a[0], b[0]), min(corner), max(corner))


def times(a, b):
    return combine(a, b, operator.mul)


def magnitude(t):
    low = 0. if t[1] <= 0 <= t[2] else min(map(abs, t[1:]))
    return abs(t[0]), low, max(map(abs, t[1:]))


def classification(value, error):
    if abs(value) <= 4*error:
        return 'unresolved'
    return 'positive' if value > 0 else 'negative'


def count_row(h, rows):
    pitch = [r for r in rows if float(r['h_mm']) == h]
    decision = Counter(r['decision'] for r in pitch)
    gaps = [sum(r['decision'] == 'pass' and r['release'] == k for r in pitch) for k in GAPS]
    worst = max(float(r['high_abs_pct']) for r in pitch)
    return (f'| {h:g} | {gaps[0]}/4 | {gaps[1]}/4 | {gaps[2]}/4 | {decision["fail"]} | '
            f'{decision["unresolved"]} | {math.ceil(1e4*worst)/1e4:.4f}% |')


class SamplingChecks:
    """Shared accounting for a velocity interpolant on the R354 grids."""
    @classmethod
    def setUpClass(cls):
        folder = BASE/cls.study
        cls.c = read(folder/'comparison.csv')
        cls.r = read(folder/'rims.csv')
        cls.b = read(folder/'budgets.csv')
        cls.u = read(folder/'uncertainty.csv')
        cls.controls = json.loads((folder/'controls.json').read_text())
        cls.ideal = {r['release']: r for r in read(BASE/'r353/comparison.csv')
                     if float(r['fraction']) == .5}
        cls.rims = {(*key(r), r['side']): r for r in cls.r}
        cls.budgets = {(*key(r), r['side'], r['origin'], r['setting']): r for r in cls.b}

    def test_inventory(self):
        self.assertEqual(tuple(map(len, (self.c, self.r, self.b, self.u))), (36, 72, 1584, 576))
        settings = ['fine']+[f'{k}_{n}' for k, levels in AXES.items() for n in levels]
        axes = (GAPS, PITCH, PHASE, PHASE)
        self.assertEqual(set(map(key, self.c)), set(product(*axes)))
        self.assertEqual(set(self.rims), set(product(*axes, SIDES)))
        self.assertEqual(set(self.budgets), set(product(*axes, SIDES, ORIGINS, settings)))
        self.assertEqual({(*key(r), r['side'], r['origin'], r['term']) for r in self.u},
                         set(product(*axes, SIDES, ORIGINS, FLOORS)))

    def test_geometry(self):
        self.assertEqual(len(self.controls['direct']), 12)
        for row in self.controls['direct']:
            self.assertGreater(row['convexity_mm'], 0.)
            self.assertGreater(row['condition'], .1)
            self.assertGreater(row['descent_scaled'], .02)
            self.assertLess(row['x_max_mm'], 0.)
            self.assertLess(row['rim_relative'], 1e-10)
            self.assertLess(abs(row['circulation']/.0036-.5), 1e-9)
            self.assertLess(abs(row['interior']/.0036-.5), 1e-9)
            self.assertLess(abs(row['net']-float(self.ideal[row['release']][row['side']])), 2e-5)
        self.assertLess(self.controls['max_relative_level'], 1e-10)
        self.assertEqual(len(self.controls['grid_linear']), 8)
        for row in self.controls['grid_linear']:
            for term in ('net', 'circulation'):
                for p in ('', 'alt_'):
                    self.assertLess(abs(row[p+term]-row['expected_'+term]), 2e-5)

    def test_roots_and_drift(self):
        for r in self.b:
            self.assertGreaterEqual(int(r['edges']), 24)
            self.assertEqual(int(r['crossings']), 2)
            self.assertLess(float(r['closure']), 1e-8)
            if r['setting'] == 'fine':
                for term in ('drift', 'alt_drift'):
                    self.assertLess(float(r[term]), 1e-8)
                self.assertLess(abs(float(r['area_mm2'])-float(r['alt_area'])), 1e-8)
                for term in ('root_change', 'edge_shift', 'root_shift'):
                    self.assertLess(float(r[term]), 2e-5)
                delta = max(float(r['root_change']), float(r['root_shift']))+1e-12
                self.assertAlmostEqual(float(r['root_charge']), float(r['derivative_bound'])*delta**2,
                                       delta=1e-16)

    def test_uncertainty(self):
        parts = {}
        for row in self.u:
            index = (*key(row), row['side'])
            name = row['term']
            group = (*index, row['origin'])
            fine = self.budgets[*group, 'fine']
            central = float(fine[name])
            self.assertEqual(float(row['floor']), FLOORS[name])
            checks = {'independent': abs(central-float(fine['alt_'+name]))}
            for axis, (_, mid) in AXES.items():
                checks[axis] = abs(central-float(self.budgets[*group, f'{axis}_{mid}'][name]))
            for k, change in checks.items():
                self.assertLess(change, FLOORS[name])
                self.assertEqual(change, float(row[k]))
            extra = (float(fine['root_charge']) if name in ('outward', 'inward') else
                     max(float(fine[k]) for k in ('drift', 'alt_drift')))
            self.assertEqual(float(row['drift_or_roots']), extra)
            total = FLOORS[name]+sum(checks.values())+extra
            self.assertAlmostEqual(total, float(row['subtotal']), delta=1e-17)
            parts[group, name] = central, float(row['subtotal']), float(row['total'])
        for index, row in self.rims.items():
            for term, floor in FLOORS.items():
                peak, line = [parts[(*index, origin), term] for origin in ORIGINS]
                shift = abs(peak[0]-line[0])
                self.assertLess(shift, floor)
                total = shift+max(peak[1], line[1])
                self.assertEqual((peak[2], line[2]), (total, total))
                self.assertEqual(bounds(row, term), outward(peak[0], peak[0]-total, peak[0]+total))

    def test_signed_circulation_and_sampling(self):
        for r in self.r:
            target = (1800.,)*3
            delta = combine(bounds(r, 'circulation'), target)
            self.assertEqual(bounds(r, 'loop_change'), delta)
            self.assertEqual(bounds(r, 'loop_pct'), combine(times((100.,)*3, delta), target,
                                                            operator.truediv))
            actual = bounds(self.ideal[r['release']], r['side'])
            self.assertEqual(bounds(r, 'exact'), actual)
            self.assertEqual(bounds(r, 'change'), combine(bounds(r, 'net'), actual))
            self.assertAlmostEqual(float(r['net']), float(r['outward'])-float(r['inward']), places=9)

    def test_signed_decomposition_and_corners(self):
        for r in self.c:
            ideal = self.ideal[r['release']]
            f, b = [bounds(self.rims[*key(r), side], 'net') for side in SIDES]
            k, e = [bounds(ideal, t) for t in ('factor', 'effect')]
            self.assertLess(e[2], 0)
            estimate = times(k, combine(f, b))
            residual = combine(estimate, e)
            front = times(k, combine(f, bounds(ideal, 'facing')))
            back = times(times((-1.,)*3, k), combine(b, bounds(ideal, 'far')))
            # Check containment independently using exact rational arithmetic.
            for x, y, z in product(k[1:], b[1:], bounds(ideal, 'far')[1:]):
                value = -Fraction(x)*(Fraction(y)-Fraction(z))
                self.assertLessEqual(back[1], value)
                self.assertGreaterEqual(back[2], value)
            base = bounds(ideal, 'residual')
            change = combine(estimate, bounds(ideal, 'estimate'))
            terms = dict(facing=f, far=b, factor=k, effect=e, estimate=estimate, residual=residual,
                         base=base, front=front, back=back, change=change,
                         closure=combine(combine(combine(residual, base), front), back))
            for name in ('front', 'back', 'base', 'change', 'residual'):
                key_pct = name+'_pct' if name != 'residual' else 'pct'
                terms[key_pct] = combine(times((100.,)*3, terms[name]), e, operator.truediv)
            terms['abs_pct'] = magnitude(terms['pct'])
            terms['margin'] = combine((1.,)*3, terms['abs_pct'])
            for name, triple in terms.items():
                self.assertEqual(bounds(r, name), triple)
                error = max(triple[0]-triple[1], triple[2]-triple[0])
                self.assertEqual(float(r['error_'+name]), error)
                self.assertEqual(r['sign_'+name], classification(triple[0], error))
            self.assertLess(abs(float(r['closure'])), 1e-11)
            decision = {'positive': 'pass', 'negative': 'fail', 'unresolved': 'unresolved'}
            self.assertEqual(r['decision'], decision[r['sign_margin']])


class GridArchive(SamplingChecks, unittest.TestCase):
    study = 'r354'

    def test_table_and_edge_cases(self):
        report = (BASE/'RING_GRID.md').read_text()
        for h in PITCH:
            self.assertIn(count_row(h, self.c), report)
        self.assertEqual(Counter(r['decision'] for r in self.c), {'pass': 32, 'fail': 3,
                                                                    'unresolved': 1})
        self.assertEqual([key(r) for r in self.c if r['decision'] == 'unresolved'],
                         [('gap_high', .5, 0., .5)])
        self.assertTrue(all(float(r['high_loop_pct']) < 0. for r in self.r))
        self.assertTrue(all(r['release'] == 'gap_low' for r in self.c if r['decision'] == 'fail'))
