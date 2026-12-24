"""Rebuild R368 decisions, measurement errors and threshold tests from saved numbers."""
from fractions import Fraction as F
from itertools import product
import json
import math
import operator
import unittest

from tests.test_ring_assumed_width_archive import quadratic, upward
from tests.test_ring_grid_archive import (AXES, BASE, FLOORS, ORIGINS, SIDES, SamplingChecks,
                                          bounds, classification, combine, key, magnitude,
                                          outward, read, times)

FOLDER = BASE/'r368'
WIDTHS = ('0.0', '0.375', '0.38', '0.4', '0.5')
SOURCES = ('direct', 'polynomial')
SITES = ('lower', 'upper')
KNOTS = ((17144, 31758), (956, 15608))


def rows(name):
    return read(FOLDER/(name+'.csv'))


def sample(r):
    return r['site'], r['readings'], r['assumed_mm']


def controls(table, term):
    return [[F(x) for x in col] for col in zip(*(bounds(r, term) for r in table))]


class SiteArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ideal = {r['release']: r for r in read(BASE/'r353/comparison.csv')
                     if r['fraction'] == '0.5'}
        cls.measured = {sample(r): r for r in rows('comparison')}
        cls.charged = {(*sample(r), r['side']): r for r in rows('charged')}
        cls.basis = {name: [r for r in rows('bernstein') if r['site'] == name] for name in SITES}
        cls.basis['original'] = read(BASE/'r367/bernstein.csv')
        cls.integrals = {(r['site'], r['side'], r['basis'], r['term'], int(r['index'])):
                         bounds(r, 'integral') for r in rows('integrals')}
        cls.nodes = {(r['site'], r['side']): r for r in rows('identity')}

    def test_controls_and_sites(self):
        new = json.loads((FOLDER/'controls.json').read_text())
        old = json.loads((BASE/'r367/controls.json').read_text())
        for k in ('geometry', 'direct', 'polynomial', 'coefficients'):
            self.assertEqual(new[k], old[k])
        self.assertLess(new['max_relative_level'], 1e-10)
        self.assertEqual([len(x) for x in new['affine']], [8]*5)
        self.assertEqual(set(self.measured), set(product(SITES, SOURCES, WIDTHS)))
        self.assertEqual(set(self.charged), set(product(SITES, SOURCES, WIDTHS, SIDES)))
        for r in self.measured.values():
            i, j = KNOTS[SITES.index(r['site'])]
            self.assertEqual(key(r), ('gap_low', .5, i/32768, j/32768))
            self.assertEqual(r['width_mm'], '0.5')

    def test_direct_reproduction(self):
        for table in ('nodes', 'charged', 'comparison'):
            old = {(r['case'], r.get('side')): r for r in read(BASE/'r365'/(table+'.csv'))
                   if r['release'] == 'gap_low' and r['case'] in SITES}
            current = [r for r in rows(table) if r.get('readings', 'direct') == 'direct'
                       and r.get('assumed_mm', '0.5') == '0.5']
            self.assertEqual(len(old), len(current))
            for r in current:
                original = old[r['site'], r.get('side')]
                self.assertEqual({k: r[k] for k in original}, original)

    def test_node_charges(self):
        self.assertEqual(sum(int(r['nodes']) for r in rows('nodes')), 440)
        for r in rows('polynomial_nodes'):
            proof = self.nodes[r['site'], r['side']]
            for n in (128, 256, 512):
                self.assertLess(float(proof[f'max_delta_{n}']), 1e-8)
            q = [F(float(r[k])) for k in ('direct', 'refinement', 'primitive', 'order',
                                          'velocity_remainder')]
            self.assertLess(max(q), 1e-8)
            minimum = F(float(r['length']))*F(17, 12)**2*sum(q)
            self.assertGreaterEqual(float(proof['allowance']), minimum)
            self.assertGreaterEqual(float(proof['combined']), minimum+F(float(proof['direct_allowance'])))
            self.assertLess(float(proof['combined']), 2e-5)
        for r in rows('rims'):
            s = self.charged[*sample(r), r['side']]
            node = self.nodes[r['site'], r['side']]
            charge = float(node['direct_allowance' if r['readings'] == 'direct' else 'allowance'])
            self.assertEqual(charge, float(s['allowance']))
            self.assertLess(float(s['reindex']), 1e-9)
            for k in FLOORS:
                self.assertEqual(bounds(s, k), combine(bounds(r, k), outward(0., -charge, charge)))

    def test_reconstructions(self):
        groups = [rows(k) for k in ('budgets', 'uncertainty', 'rims')]
        self.assertEqual(tuple(map(len, groups)), (880, 320, 40))
        for index, row in self.measured.items():
            self.c = [row]
            self.b, self.u, self.r = [[r for r in group if sample(r) == index] for group in groups]
            self.budgets = {(*key(r), r['side'], r['origin'], r['setting']): r for r in self.b}
            self.rims = {(*key(r), r['side']): r for r in self.r}
            self.assertEqual(len(self.budgets), 44)
            SamplingChecks.test_roots_and_drift(self)
            SamplingChecks.test_uncertainty(self)
            self.r = [self.charged[*index, side] for side in SIDES]
            self.rims = {(*key(r), r['side']): r for r in self.r}
            SamplingChecks.test_signed_circulation_and_sampling(self)
            SamplingChecks.test_signed_decomposition_and_corners(self)

    def test_signed_budgets(self):
        settings = {(r['site'], r['side'], r['origin'], r['setting'], r['basis'], int(r['index'])):
                    r for r in rows('settings')}
        self.assertEqual(len(settings), 576)
        for (site, s, o, name, basis, i), r in settings.items():
            for k in ('net', 'circulation'):
                self.assertLess(float(r[k+'_drift']), 1e-8)
                if basis == 'bernstein':
                    a, b, c = [float(settings[site, s, o, name, 'power', j][k]) for j in range(3)]
                    self.assertEqual(float(r[k]), (a, a+b/2, a+b+c)[i])
        subtotals = {}
        for r in rows('sensitivity'):
            site, s, b, k, i = index = r['site'], r['side'], r['basis'], r['term'], int(r['index'])
            o = r['origin']
            def value(setting, term=k):
                return float(settings[site, s, o, setting, b, i][term])
            v = value('fine')
            changes = {axis: abs(v-value(f'{axis}_{mid}')) for axis, (_, mid) in AXES.items()}
            changes['independent'] = abs(v-value('independent'))
            changes['drift'] = max(value(name, k+'_drift') for name in ('fine', 'independent'))
            self.assertLess(max(changes.values()), FLOORS[k])
            for name, delta in changes.items():
                self.assertEqual(float(r[name]), delta)
            subtotal = upward(math.fsum([FLOORS[k], *changes.values()]))
            self.assertEqual(float(r['subtotal']), subtotal)
            subtotals[index, o] = (v, subtotal)
        self.assertEqual(len(subtotals), 96)
        self.assertEqual(len(self.integrals), 48)
        for index, triple in self.integrals.items():
            (v, x), (w, y) = [subtotals[index, o] for o in ORIGINS]
            self.assertLess(abs(v-w), FLOORS[index[3]])
            d = upward(max(x, y)+abs(v-w))
            extra = float(self.nodes[index[:2]]['combined'])
            self.assertEqual(triple, combine(outward(v, v-d, v+d), outward(0., -extra, extra)))

    def test_both_bases(self):
        k, e = [bounds(self.ideal['gap_low'], name) for name in ('factor', 'effect')]
        for site in SITES:
            powers = [r for r in rows('powers') if r['site'] == site]
            for basis, table in [('power', powers), ('bernstein', self.basis[site])]:
                self.assertEqual([int(r['index']) for r in table], [0, 1, 2])
                for i, r in enumerate(table):
                    f, b = [self.integrals[site, s, basis, 'net', i] for s in SIDES]
                    m = times(k, combine(f, b))
                    residual = m if basis == 'power' and i else combine(m, e)
                    pct = combine(times((100.,)*3, residual), e, operator.truediv)
                    self.assertEqual(bounds(r, 'estimate'), m)
                    self.assertEqual(bounds(r, 'pct'), pct)
                    if basis == 'bernstein':
                        self.assertEqual(bounds(r, 'margin'), combine((1.,)*3, magnitude(pct)))
            self.assertEqual([r['sign_pct'] for r in powers], ['positive', 'negative', 'unresolved'])
            self.assertLess(float(powers[1]['high_pct'])+2*float(powers[2]['high_pct']), 0.)
            b = self.basis[site]
            for left, right in zip(b, b[1:]):
                d, lo, hi = combine(bounds(right, 'pct'), bounds(left, 'pct'))
                self.assertEqual(classification(d, max(d-lo, hi-d)), 'negative')
                self.assertGreater(float(right['low_pct']), 0.)

    def test_reconstructed_estimates(self):
        self.assertEqual(len(rows('probes')), 20)
        for r in rows('probes'):
            a = F(float(r['assumed_mm']))
            actual = self.measured[sample(r)]
            self.assertEqual(actual['decision'], r['decision'])
            for k in ('estimate', 'pct', 'change_pct', 'margin'):
                triple = [float(quadratic(c, a)) for c in controls(self.basis[r['site']], k)]
                self.assertEqual(bounds(r, k), outward(*triple))
                if k != 'margin':
                    difference = combine(bounds(r, k), bounds(actual, k))
                    self.assertEqual(bounds(r, 'delta_'+k), difference)
                    self.assertLess(abs(difference[0]), 1e-9)
                    self.assertLessEqual(difference[1], 0.)
                    self.assertGreaterEqual(difference[2], 0.)
        self.assertEqual(len(rows('checks')), 80)
        for r in rows('checks'):
            a = F(float(r['assumed_mm']))
            coeff = [self.integrals[r['site'], r['side'], 'bernstein', r['term'], i]
                     for i in range(3)]
            predicted = outward(*(float(quadratic(list(map(F, x)), a)) for x in zip(*coeff)))
            actual = bounds(self.charged[*sample(r), r['side']], r['term'])
            difference = combine(predicted, actual)
            self.assertEqual(bounds(r, 'predicted'), predicted)
            self.assertEqual(bounds(r, 'discrepancy'), difference)
            self.assertLess(abs(difference[0]), FLOORS[r['term']])
            self.assertLessEqual(difference[1], 0.)
            self.assertGreaterEqual(difference[2], 0.)

    def test_all_roots_and_missing_ones(self):
        self.assertEqual(len(rows('crossings')), 15)
        for site, table in self.basis.items():
            basis = list(zip(*controls(table, 'margin')))
            expected = {'central': [m for m, lo, hi in basis]}
            for k, sign in [('miss', 4), ('pass', -4)]:
                expected[k+'_low'] = [m+sign*(m-lo) for m, lo, hi in basis]
                expected[k+'_high'] = [m+sign*(hi-m) for m, lo, hi in basis]
            records = {r['test']: r for r in rows('crossings') if r['site'] == site}
            self.assertEqual(set(records), set(expected))
            for k, c in expected.items():
                r = records[k]
                self.assertEqual(c, [F(r[f'control_{i}']) for i in range(3)])
                self.assertTrue(c[0] < c[1] < c[2])
                if site == 'lower':
                    self.assertGreater(c[0], 0)
                    self.assertEqual((r['status'], r['lower_mm'], r['upper_mm'], r['boundary']),
                                     ('positive', '', '', ''))
                    continue
                lo, hi = [F(float(r[s+'_mm'])) for s in ('lower', 'upper')]
                self.assertTrue(0 < lo < hi < F(1, 2) and hi-lo < F(3, 10**14))
                self.assertLess(quadratic(c, lo), 0)
                self.assertGreater(quadratic(c, hi), 0)
            if site != 'lower':
                self.assertLess(float(records['miss_low']['upper_mm']), float(records['miss_high']['lower_mm']))
                self.assertGreater(float(records['pass_low']['lower_mm']), float(records['pass_high']['upper_mm']))
                self.assertEqual(records['pass_low']['boundary'], 'pass')
                self.assertEqual(records['miss_low']['boundary'], 'miss')

    def test_intersection_on_continuum_and_decimal_steps(self):
        result, = rows('common')
        self.assertEqual((result['status'], result['limiting_site']), ('open_left', 'upper'))
        original, upper = [r for r in rows('crossings') if r['boundary'] == 'pass']
        self.assertLess(float(original['upper_mm']), float(upper['lower_mm']))
        for k in ('lower_mm', 'upper_mm'):
            self.assertEqual(result[k], upper[k])
        data = rows('decisions')
        self.assertEqual(len(data), 1503)
        thresholds = {'original': (285, 380), 'lower': (-1, 0), 'upper': (287, 382)}
        for site, table in self.basis.items():
            records = [r for r in data if r['site'] == site]
            self.assertEqual(len(records), 501)
            ms = controls(table, 'margin')
            last, first = thresholds[site]
            for j, r in enumerate(records):
                self.assertEqual(F(r['assumed_mm']), F(j, 1000))
                m, lo, hi = [quadratic(c, F(j, 1000)) for c in ms]
                error = max(m-lo, hi-m)
                self.assertEqual(float(r['pass_slack']), float(m-4*error))
                self.assertEqual(float(r['miss_slack']), float(-m-4*error))
                self.assertEqual(r['decision'], 'fail' if j <= last else 'pass' if j >= first
                                 else 'unresolved')
                self.assertEqual(r['decision'], 'pass' if m > 4*error else 'fail'
                                 if m < -4*error else 'unresolved')
