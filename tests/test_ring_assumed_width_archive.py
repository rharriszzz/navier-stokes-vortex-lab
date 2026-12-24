"""Independent accounting for the R367 measurements and continuous decisions."""
from fractions import Fraction as F
from itertools import product
import json
import math
import operator
import unittest

from tests.test_ring_grid_archive import (AXES, BASE, FLOORS, ORIGINS, SIDES, SamplingChecks,
                                          bounds, classification, combine, key, magnitude,
                                          outward, read, times)

FOLDER = BASE/'r367'
WIDTHS = (0., .125, .25, .3125, .34375, .375, .4375, .5)
DATA = ('original', 'direct')
TERMS = ('net', 'circulation')
GRID = ('gap_low', .5, 0., .5)


def table(name):
    return read(FOLDER/(name+'.csv'))


def prior(name):
    return [r for r in read(BASE/(name+'.csv')) if key(r) == GRID and r['width_mm'] == '0.5']


def sample(r):
    return r['readings'], float(r['assumed_mm'])


def quadratic(coefficients, width):
    x, y, z = coefficients
    mu = 4*F(width)**2
    return x+mu*(2*(y-x)+mu*(x-2*y+z))


def upward(x):
    return math.nextafter(x, math.inf)


class WidthArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ideal = {r['release']: r for r in read(BASE/'r353/comparison.csv')
                     if r['fraction'] == '0.5'}
        cls.integrals = {(r['side'], r['term'], r['basis'], int(r['index'])):
                         bounds(r, 'integral') for r in table('integrals')}
        cls.bernstein = table('bernstein')
        cls.result = {sample(r): r for r in table('comparison')}
        cls.sides = {(*sample(r), r['side']): r for r in table('charged')}
        cls.nodes = {(d, r['side']): r for d, name in zip(DATA, ('identity', 'direct_nodes'))
                     for r in table(name)}

    def test_identity_and_controls(self):
        c = json.loads((FOLDER/'controls.json').read_text())
        old = json.loads((BASE/'r362/controls.json').read_text())
        self.assertEqual(c['polynomial'], old['polynomial'])
        for k in ('direct', 'geometry'):
            self.assertEqual(c[k], [r for r in old[k] if r['release'] == 'gap_low'])
        self.assertLess(c['max_relative_level'], 1e-10)
        self.assertEqual([len(x) for x in c['affine']], [8]*8)
        self.assertEqual(len(c['coefficients']), 4)
        self.assertEqual(set(self.result), set(product(DATA, WIDTHS)))
        self.assertEqual(set(self.sides), set(product(DATA, WIDTHS, SIDES)))
        self.assertEqual({key(r) for r in self.result.values()}, {GRID})
        self.assertEqual({r['true_mm'] for r in self.result.values()}, {'0.5'})
        self.assertEqual(table('nodes'), prior('r362/nodes'))
        for row in prior('r362/identity'):
            new = self.nodes['original', row['side']]
            self.assertEqual({k: new[k] for k in row}, row)
            for n in (128, 256, 512):
                self.assertLess(float(new[f'max_delta_{n}']), 1e-8)

    def test_direct_nodes_and_charges(self):
        self.assertEqual(sum(int(r['nodes']) for r in table('direct_nodes')), 220)
        for r in table('direct_nodes'):
            self.assertEqual(int(r['order']), 8)
            expected = 4*3600*15*math.factorial(8)*.25**16/(17*math.pi*math.factorial(16))
            self.assertGreater(float(r['remainder']), expected)
            self.assertLess(float(r['remainder']), expected*(1+2e-13))
            self.assertLess(float(r['reindexed']), 1e-9)
            errors = [F(float(r[k])) for k in ('refinement', 'primitive', 'projected', 'remainder')]
            self.assertLess(max(errors), 1e-8)
            minimum = F(float(r['length']))*F(17, 12)**2*sum(errors)
            self.assertGreaterEqual(float(r['allowance']), minimum)
            self.assertLess(float(r['allowance']), 2e-5)
        for raw in table('rims'):
            d, a = sample(raw)
            side = raw['side']
            charged = self.sides[d, a, side]
            allowance = float(self.nodes[d, side]['allowance'])
            self.assertEqual(float(charged['allowance']), allowance)
            self.assertLess(float(charged['reindex']), 1e-9)
            for k in FLOORS:
                self.assertEqual(bounds(charged, k),
                                 combine(bounds(raw, k), outward(0., -allowance, allowance)))

    def test_full_integrals_and_all_interval_corners(self):
        budgets, errors, rims = [table(k) for k in ('budgets', 'uncertainty', 'rims')]
        self.assertEqual((len(budgets), len(errors), len(rims)), (704, 256, 32))
        for index, row in self.result.items():
            self.c = [row]
            self.b, self.u, self.r = [[r for r in group if sample(r) == index]
                                      for group in (budgets, errors, rims)]
            self.budgets = {(*key(r), r['side'], r['origin'], r['setting']): r for r in self.b}
            self.rims = {(*key(r), r['side']): r for r in self.r}
            self.assertEqual(len(self.budgets), 44)
            SamplingChecks.test_roots_and_drift(self)
            SamplingChecks.test_uncertainty(self)
            self.r = [self.sides[*index, side] for side in SIDES]
            self.rims = {(*key(r), r['side']): r for r in self.r}
            SamplingChecks.test_signed_circulation_and_sampling(self)
            SamplingChecks.test_signed_decomposition_and_corners(self)

    def test_signed_settings(self):
        settings = {(r['side'], r['origin'], r['setting'], r['basis'], int(r['index'])): r
                    for r in table('settings')}
        self.assertEqual(len(settings), 288)
        for (s, o, name, basis, i), row in settings.items():
            for k in TERMS:
                self.assertLess(float(row[k+'_drift']), 1e-8)
                if basis == 'bernstein':
                    a, b, c = [float(settings[s, o, name, 'power', j][k]) for j in range(3)]
                    self.assertEqual(float(row[k]), [a, a+b/2, a+b+c][i])
        charges = {}
        for r in table('sensitivity'):
            s, k, b, i = index = r['side'], r['term'], r['basis'], int(r['index'])
            o = r['origin']
            def value(name, term=k):
                return float(settings[s, o, name, b, i][term])
            center = value('fine')
            changes = {axis: abs(center-value(f'{axis}_{mid}')) for axis, (_, mid) in AXES.items()}
            changes['independent'] = abs(center-value('independent'))
            changes['drift'] = max(value(name, k+'_drift') for name in ('fine', 'independent'))
            self.assertLess(max(changes.values()), FLOORS[k])
            for name, v in changes.items():
                self.assertEqual(float(r[name]), v)
            subtotal = upward(math.fsum([FLOORS[k], *changes.values()]))
            self.assertEqual(subtotal, float(r['subtotal']))
            charges[index, o] = (center, subtotal)
        self.assertEqual(len(charges), 48)
        for index, triple in self.integrals.items():
            (v, x), (w, y) = [charges[index, o] for o in ORIGINS]
            self.assertLess(abs(v-w), FLOORS[index[1]])
            total = upward(max(x, y)+abs(v-w))
            extra = upward(sum(float(self.nodes[d, index[0]]['allowance']) for d in DATA))
            self.assertEqual(triple, combine(outward(v, v-total, v+total), outward(0., -extra, extra)))

    def test_powers_and_bernstein(self):
        k, e = [bounds(self.ideal['gap_low'], t) for t in ('factor', 'effect')]
        powers = table('powers')
        for basis, rows in [('power', powers), ('bernstein', self.bernstein)]:
            self.assertEqual([int(r['index']) for r in rows], [0, 1, 2])
            for i, row in enumerate(rows):
                f, b = [self.integrals[side, 'net', basis, i] for side in SIDES]
                estimate = times(k, combine(f, b))
                delta = estimate if basis == 'power' and i else combine(estimate, e)
                pct = combine(times((100.,)*3, delta), e, operator.truediv)
                self.assertEqual(bounds(row, 'estimate'), estimate)
                self.assertEqual(bounds(row, 'pct'), pct)
                if basis == 'bernstein':
                    self.assertEqual(bounds(row, 'margin'), combine((1.,)*3, magnitude(pct)))
        self.assertEqual([r['sign_pct'] for r in powers], ['positive', 'negative', 'unresolved'])
        slope, curvature = [bounds(r, 'pct') for r in powers[1:]]
        self.assertLess(slope[2]+2*max(0., curvature[2]), 0.)
        for a in WIDTHS:
            p = sum(float(r['pct'])*(4*a*a)**i for i, r in enumerate(powers))
            q = quadratic([F(float(r['pct'])) for r in self.bernstein], a)
            self.assertAlmostEqual(p, float(q), delta=1e-12)

    def test_all_probes_and_endpoints(self):
        checks = table('checks')
        self.assertEqual(len(checks), 64)
        for r in checks:
            source, a = sample(r)
            s, k = r['side'], r['term']
            controls = [self.integrals[s, k, 'bernstein', i] for i in range(3)]
            exact = [quadratic(list(map(F, c)), a) for c in zip(*controls)]
            self.assertEqual(bounds(r, 'predicted'), outward(*map(float, exact)))
            self.assertEqual(bounds(r, 'measured'), bounds(self.sides[source, a, s], k))
            diff = combine(bounds(r, 'predicted'), bounds(r, 'measured'))
            self.assertEqual(bounds(r, 'discrepancy'), diff)
            self.assertLess(abs(diff[0]), FLOORS[k])
            self.assertLessEqual(diff[1], 0.)
            self.assertGreaterEqual(diff[2], 0.)
        self.assertEqual(len(table('probes')), 16)
        for r in table('probes'):
            source, a = sample(r)
            actual = self.result[source, a]
            for k in ('estimate', 'pct', 'margin'):
                values = [bounds(b, k) for b in self.bernstein]
                exact = [quadratic(list(map(F, c)), a) for c in zip(*values)]
                self.assertEqual(bounds(r, k), outward(*map(float, exact)))
                if k != 'margin':
                    delta = combine(bounds(r, k), bounds(actual, k))
                    self.assertEqual(bounds(r, 'delta_'+k), delta)
                    self.assertLess(abs(delta[0]), 1e-9)
                    self.assertLessEqual(delta[1], 0.)
                    self.assertGreaterEqual(delta[2], 0.)
            self.assertEqual(r['decision'], actual['decision'])
            if a in (0., .5):
                old, = prior('r361/comparison' if a == 0 else 'r362/comparison')
                self.assertEqual(old['decision'], actual['decision'])
                self.assertAlmostEqual(float(old['pct']), float(actual['pct']), delta=1e-9)

    def test_all_five_crossings_exactly(self):
        controls = [tuple(map(F, bounds(r, 'margin'))) for r in self.bernstein]
        expected = {'central': [m for m, lo, hi in controls]}
        for label, scale in [('miss', 4), ('pass', -4)]:
            expected[label+'_low'] = [m+scale*(m-lo) for m, lo, hi in controls]
            expected[label+'_high'] = [m+scale*(hi-m) for m, lo, hi in controls]
        rows = {r['test']: r for r in table('crossings')}
        self.assertEqual(set(expected), set(rows))
        for name, c in expected.items():
            r = rows[name]
            self.assertEqual([F(r[f'control_{i}']) for i in range(3)], c)
            self.assertTrue(c[0] < c[1] < c[2])
            lo, hi = [F(float(r[x+'_mm'])) for x in ('lower', 'upper')]
            self.assertTrue(0 < lo < hi < F(1, 2) and hi-lo < F(1, 10**12))
            self.assertLess(quadratic(c, lo), 0)
            self.assertGreater(quadratic(c, hi), 0)
        self.assertEqual(rows['miss_low']['boundary'], 'miss')
        self.assertEqual(rows['pass_low']['boundary'], 'pass')
        self.assertLess(float(rows['miss_low']['upper_mm']), float(rows['miss_high']['lower_mm']))
        self.assertGreater(float(rows['pass_low']['lower_mm']), float(rows['pass_high']['upper_mm']))

    def test_strict_decisions_at_rounded_limits(self):
        rows = [tuple(map(F, bounds(r, 'margin'))) for r in self.bernstein]
        for width, expected in [('0', 'negative'), ('.28569844', 'negative'),
                                ('.28569845', 'unresolved'), ('.33584762', 'unresolved'),
                                ('.375', 'unresolved'), ('.37941750', 'unresolved'),
                                ('.37941751', 'positive'), ('.38', 'positive'), ('.5', 'positive')]:
            center, lo, hi = [quadratic(c, F(width)) for c in zip(*rows)]
            self.assertEqual(classification(center, max(center-lo, hi-center)), expected)
        self.assertEqual(classification(F(1, 16), F(1, 64)), 'unresolved')
