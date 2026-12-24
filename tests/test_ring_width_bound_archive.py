"""Independent exact mode integrals and arithmetic checks for R369."""
from fractions import Fraction as F
from itertools import product
import json
import math
import operator
import unittest

from tests.test_ring_assumed_width_archive import quadratic, upward
from tests.test_ring_grid_archive import BASE, ORIGINS, SIDES, bounds, combine, magnitude, outward, read, times
from tests.test_ring_mean_bound_archive import subdivide
from tests.test_ring_offsets_archive import plus

FOLDER = BASE/'r369'
PAIRS = (((0, 0),), ((0, 1), (1, 0)), ((1, 1),))
SITES = ('original', 'lower', 'upper')


def rows(name):
    return read(FOLDER/(name+'.csv'))


def primitive(x):
    """T_k antiderivatives up to constants in the scaled coordinate."""
    c = [F(1), x]
    for k in range(2, 33):
        c.append(2*x*c[-1]-c[-2])
    return [x, x*x/2]+[(c[k+1]/(k+1)-c[k-1]/(k-1))/2 for k in range(2, 32)]


def readings(t):
    edges = [primitive((i-2*t)/5) for i in (-3, -1, 1, 3, 5)]
    return [[F(5, 2)*(b-a) for a, b in zip(x, z)] for x, z in zip(edges, edges[1:])]


class InteractionArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modes = {(int(r['endpoint']), int(r['mode'])): r for r in rows('modes')}
        cls.net = {(int(r['endpoint']), int(r['mode'])): r for r in rows('coefficients')}
        cls.budget = {(r['side'], int(r['index']), r['origin'], r['setting']): r
                      for r in rows('budgets')}
        cls.rims = {(r['side'], int(r['index'])): r for r in rows('rims')}
        cls.controls = rows('comparison')

    def test_rational_identity_at_35_distinct_points(self):
        # Degree <= 34. Evaluate scaled integers on a common grid to avoid rounding.
        self.assertEqual(set(self.net), set(product(range(2), range(32))))
        for i in range(35):
            t = F(i, 34)
            means = readings(t)
            w = [-t*(t-1)*(t-2)/6, (t+1)*(t-1)*(t-2)/2,
                 -(t+1)*t*(t-2)/2, (t+1)*t*(t-1)/6]
            d = [1-t, 3*t-2, 1-3*t, t]
            basis = [math.comb(34, j)*i**j*(34-i)**(34-j) for j in range(35)]
            for (b, k), row in self.net.items():
                expected = sum((w[j]-b*d[j]/24)*means[j][k] for j in range(4))-(1, 0, -1, 0)[k%4]
                actual = F(sum(a*int(v) for a, v in zip(basis, row['numerators'].split())),
                           34**34*int(row['denominator']))
                self.assertEqual(actual, expected)

    def test_subdivision_and_derivatives(self):
        self.assertEqual(set(self.net), set(self.modes))
        for key, row in self.net.items():
            g = [int(x) for x in row['numerators'].split()]
            d = int(row['denominator'])
            m = {k: F(float(x)) for k, x in self.modes[key].items()}
            self.assertEqual(len(g), 35)
            self.assertEqual(g[0], g[-1])
            self.assertGreaterEqual(m['jump'], F(34*abs(g[1]-g[0]-g[-1]+g[-2]), d))
            for half in subdivide(g):
                for segment in subdivide(half):
                    den = d << 68
                    lo, hi = F(min(segment), den), F(max(segment), den)
                    self.assertTrue(m['low'] <= lo <= hi <= m['high'])
                    self.assertGreaterEqual(m['amplitude'], max(abs(lo), abs(hi)))
                    self.assertGreaterEqual(m['radius'], max(hi-m['center'], m['center']-lo))
                    first = [b-a for a, b in zip(segment, segment[1:])]
                    second = [b-a for a, b in zip(first, first[1:])]
                    self.assertGreaterEqual(m['slope'], F(136*max(map(abs, first)), den))
                    self.assertGreaterEqual(m['curvature'], F(16*34*33*max(map(abs, second)), den))

    def test_all_rms_sums_and_constant(self):
        records = rows('moments')
        self.assertEqual(len(records), 2048)
        for s, q in product(SIDES, range(3)):
            data = [r for r in records if r['side'] == s]
            self.assertEqual({(int(r['x_mode']), int(r['z_mode'])) for r in data},
                             set(product(range(32), repeat=2)))
            b = self.budget[s, q, 'peak', 'fine']
            for name, field, item in [('constant', 'mean', 'center'), ('mixed', 'rms', 'radius'),
                                      ('uncentered', 'rms', 'amplitude')]:
                parts = []
                for r in data:
                    i, j = int(r['x_mode']), int(r['z_mode'])
                    self.assertLessEqual(abs(float(r['mean'])), float(r['rms'])+1e-12)
                    for a, z in PAIRS[q]:
                        x = float(self.modes[a, i][item])
                        y = float(self.modes[z, j][item])
                        v = (1, 0, -1, 0)
                        weight = x*y
                        if name == 'constant':
                            weight += v[i%4]*y + v[j%4]*x
                        parts.append(math.tau*float(r[field])*weight/len(PAIRS[q]))
                total = math.fsum(parts)
                if name != 'constant':
                    total += float(b['remainder'])
                self.assertAlmostEqual(total, float(b[name]), delta=1e-13)
                self.assertEqual(b[name], self.rims[s, q][name])

    def test_refinements_and_origins(self):
        self.assertEqual(len(self.budget), 156)
        for r in self.budget.values():
            self.assertGreater(int(r['angles']), 2*int(r['degree']))
            self.assertAlmostEqual(float(r['remainder']), float(r['length'])*float(r['velocity'])*(
                                   1+(17/12)**2), delta=1e-12)
        levels = dict(source=256, radial=12, angular=64, digits=9, order=28, samples=8192)
        u = {(r['side'], int(r['index']), r['term'], r['origin']): r for r in rows('uncertainty')}
        self.assertEqual(len(u), 36)
        for (side, q, k, origin), r in u.items():
            def value(setting):
                return float(self.budget[side, q, origin, setting][k])
            center = value('fine')
            changes = {x: abs(center-value(f'{x}_{n}')) for x, n in levels.items()}
            changes['independent'] = abs(center-value('independent'))
            self.assertEqual(float(r['floor']), 2e-5)
            self.assertLess(max(changes.values()), 2e-5)
            for name, a in changes.items():
                self.assertEqual(float(r[name]), a)
            self.assertEqual(float(r['subtotal']), upward(math.fsum([2e-5, *changes.values()])))
            a, b = [float(self.budget[side, q, o, 'fine'][k]) for o in ORIGINS]
            self.assertLess(abs(a-b), 2e-5)
            total = upward(max(float(u[side, q, k, o]['subtotal']) for o in ORIGINS)+abs(a-b))
            self.assertEqual(total, float(r['total']))
            self.assertEqual(bounds(self.rims[side, q], k), outward(a, a-total, a+total))

    def test_manufactured_and_physical_probes(self):
        data = json.loads((FOLDER/'controls.json').read_text())
        earlier = json.loads((BASE/'r368/controls.json').read_text())
        for k in ['geometry', 'direct']:
            self.assertEqual(data[k], earlier[k])
        self.assertEqual(len(data['disk']), 6)
        self.assertEqual(data['matched_rows'], 32)
        self.assertLess(data['direct_modes'], 1e-12)
        for r in data['disk']:
            self.assertGreater(abs(r['expected']), 1e-6)
            self.assertLess(r['discrepancy'], 1e-9)
            self.assertLess(abs(r['mixed']), r['limit'])
            self.assertLess(r['alternate'], 1e-9)
        for r in data['patches']:
            self.assertEqual(r['count'], 673)
            self.assertGreater(r['clearance'], 0)
            self.assertLess(r['local'], 1e-9)
            self.assertLess(r['velocity'], 1e-8)

    def test_integrated_controls(self):
        signed = {(r.get('site', 'original'), r['side'], r['index']): bounds(r, 'integral')
                  for folder in ('r367', 'r368') for r in read(BASE/folder/'integrals.csv')
                  if r['term'] == 'net' and r['basis'] == 'bernstein'}
        probes = {(r['site'], r['side'], r['index'], r['origin'], r['part']): r for r in rows('probes')}
        self.assertEqual(len(probes), 144)
        observed = {(r['site'], r['side'], r['index']): r for r in rows('observations')}
        self.assertEqual(set(signed), set(observed))
        self.assertEqual(len(observed), 18)
        for k, r in observed.items():
            terms = ('constant', 'x', 'z', 'mixed')
            for term in terms:
                p = [probes[*k, o, term] for o in ORIGINS]
                a, b = [float(z['value']) for z in p]
                self.assertLess(abs(a-b), 2e-5)
                for z in p:
                    self.assertLess(max(float(z[x]) for x in ('gauss', 'independent')), 2e-5)
                    self.assertLess(float(z['drift']), 1e-8)
                err = upward(abs(a-b)+max(2e-5+float(z['gauss'])+float(z['independent'])+
                                          float(z['drift']) for z in p))
                self.assertEqual(bounds(r, term), outward(a, a-err, a+err))
            self.assertEqual(bounds(r, 'direct'), signed[k])
            rebuilt = plus(*(bounds(r, x) for x in ('base', *terms)))
            self.assertEqual(bounds(r, 'rebuilt'), rebuilt)
            self.assertEqual(bounds(r, 'discrepancy'), combine(rebuilt, signed[k]))
            self.assertLess(abs(float(r['discrepancy'])), 6*2e-5)
            self.assertEqual(r['sign_discrepancy'], 'unresolved')
            self.assertLess(abs(float(r['mixed'])), float(self.rims[k[1], int(k[2])]['mixed']))
        self.assertEqual(len(rows('checks')), 9)
        for r in rows('checks'):
            f, b = [bounds(observed[r['site'], s, r['index']], 'rebuilt') for s in SIDES]
            k = bounds(self.controls[int(r['index'])], 'factor')
            m = times(k, combine(f, b))
            self.assertEqual(bounds(r, 'rebuilt'), m)
            self.assertEqual(bounds(r, 'discrepancy'), combine(m, bounds(r, 'direct')))
            self.assertLess(abs(float(r['discrepancy'])), 12*2e-5*k[2])
            self.assertEqual(r['sign_discrepancy'], 'unresolved')

    def test_control_percentages_and_margins(self):
        self.assertEqual(len(self.controls), 3)
        for q, r in enumerate(self.controls):
            for k in ('constant', 'mixed', 'uncentered'):
                a, b = [bounds(self.rims[s, q], k) for s in SIDES]
                value = combine(a, b) if k == 'constant' else plus(a, b)
                e = bounds(r, 'effect')
                top = times((100.,)*3, times(bounds(r, 'factor'), value))
                ratio = combine(top, e if k == 'constant' else magnitude(e), operator.truediv)
                self.assertEqual(bounds(r, k), ratio)
            self.assertEqual(r['sign_gain'], 'positive')
            self.assertEqual(bounds(r, 'gain'), combine(bounds(r, 'uncentered'), bounds(r, 'mixed')))
        maximum = tuple(map(max, zip(*(bounds(r, 'mixed') for r in self.controls))))
        self.assertEqual(bounds(rows('overall')[0], 'mixed'), maximum)
        self.assertLess(maximum[-1], .003259)
        prior = {r['site']: [] for r in rows('room')}
        for folder in ('r367', 'r368'):
            for r in read(BASE/folder/'bernstein.csv'):
                prior[r.get('site', 'original')].append(bounds(r, 'margin'))
        for r in rows('room'):
            a = F(r['assumed_mm'])
            for name, c in [('mixed', [bounds(z, 'mixed') for z in self.controls]),
                            ('observed', prior[r['site']])]:
                actual = outward(*(float(quadratic(list(map(F, x)), a)) for x in zip(*c)))
                self.assertEqual(bounds(r, name), actual)
            self.assertEqual(bounds(r, 'left'), combine(bounds(r, 'observed'), bounds(r, 'mixed')))
            expected = 'positive' if r['site'] == 'lower' or a == F(1, 2) else 'unresolved'
            self.assertEqual(r['sign_left'], expected)
