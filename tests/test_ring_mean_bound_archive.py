"""Independent integer subdivision, RMS sums, side accounting and all R362 repeats."""
import json
import math
import operator
import unittest
from fractions import Fraction as F
from itertools import product

from tests.test_ring_grid_archive import (BASE, GAPS, ORIGINS, PHASE, SIDES, bounds,
                                          combine, magnitude, outward, read, times)
from tests.test_ring_offsets_archive import plus
from tests.test_ring_windows_archive import WIDTHS, index

FOLDER = BASE/'r363'


def rows(name):
    return read(FOLDER/(name+'.csv'))


def subdivide(a):
    # Direct Bernstein restriction to each half by binomial sums.
    n = len(a)-1
    def left(v):
        return [sum(math.comb(i, k)*v[k] for k in range(i+1)) << (n-i) for i in range(n+1)]
    return left(a), left(a[::-1])[::-1]


class BoundArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modes = rows('modes')
        cls.rows = {r['release']: r for r in rows('comparison')}
        cls.b = {(r['release'], r['side'], r['origin'], r['setting']): r for r in rows('budgets')}
        cls.limits = {(r['release'], r['side']): r for r in rows('rims')}
        cls.observed = {(*index(r), r['side']): r for r in rows('observations')}
        cls.old = {index(r): r for r in read(BASE/'r362/comparison.csv')}

    def test_exact_bernstein_hulls(self):
        values = rows('coefficients')
        self.assertEqual(len(values), 544)
        self.assertEqual(len(self.modes), 32)
        for r in values:
            k = int(r['mode'])
            b = self.modes[k]
            p = [int(t) for t in r['numerators'].split()]
            d = int(r['denominator'])
            self.assertEqual(len(p), 35)
            self.assertEqual(p[0], p[-1])
            if int(r['width_index']) == 0:
                self.assertEqual(p[0], 0)
            self.assertLessEqual(F(34*abs(p[1]-p[0]-p[-1]+p[-2]), d), F(float(b['jump'])))
            if k < 4:
                self.assertFalse(any(p))
            for half in subdivide(p):
                for segment in subdivide(half):
                    denom = d << 68
                    lo, hi = F(min(segment), denom), F(max(segment), denom)
                    center = F(float(b['center']))
                    self.assertLessEqual(F(float(b['low'])), lo)
                    self.assertGreaterEqual(F(float(b['high'])), hi)
                    self.assertGreaterEqual(F(float(b['radius'])), max(hi-center, center-lo))
                    first = [b0-a for a, b0 in zip(segment, segment[1:])]
                    second = [b0-a for a, b0 in zip(first, first[1:])]
                    self.assertLessEqual(F(34*4*max(map(abs, first)), denom), F(float(b['slope'])))
                    self.assertLessEqual(F(34*33*16*max(map(abs, second)), denom),
                                         F(float(b['curvature'])))

    def test_terms_and_allowances(self):
        terms = rows('terms')
        self.assertEqual(len(terms), 4704)
        self.assertEqual(set(self.limits), set(product(GAPS, SIDES)))
        self.assertEqual(len(self.b), 156)
        for r in self.b.values():
            self.assertGreater(int(r['angles']), 2*int(r['degree']))
            remainder = float(r['length'])*(1+(17/12)**2)*float(r['velocity'])
            self.assertAlmostEqual(remainder, float(r['remainder']), delta=1e-13)
        for k in self.limits:
            group = [r for r in terms if (r['release'], r['side']) == k]
            self.assertEqual(len(group), 784)
            ref = self.b[*k, 'peak', 'fine']
            for name, term, scale in (('mixed', 'rms', 'radius'), ('zero', 'rms', 'amplitude'),
                                      ('constant', 'mean', 'center')):
                for r in group:
                    x, z = [float(self.modes[int(r[axis+'_mode'])][scale]) for axis in ('x', 'z')]
                    expected = math.tau*float(r[term])*(x*z)
                    if name == 'constant':
                        expected *= -1
                    self.assertEqual(expected, float(r[name]))
                total = math.fsum(float(r[name]) for r in group)
                if name != 'constant':
                    total += float(ref['remainder'])
                self.assertAlmostEqual(total, float(ref[name]), delta=1e-16)
                self.assertEqual(ref[name], self.limits[k][name])

    def test_numerical_controls(self):
        controls = json.loads((FOLDER/'controls.json').read_text())
        self.assertEqual(len(controls['disk']), 6)
        for r in controls['patches']:
            self.assertEqual(r['count'], 673)
            self.assertGreater(r['clearance'], 0.)
            self.assertLess(r['velocity'], 1e-8)
            self.assertLess(r['local'], 1e-9)
        u = {(r['release'], r['side'], r['term'], r['origin']): r for r in rows('uncertainty')}
        self.assertEqual(len(u), 36)
        for k, r in u.items():
            names = ['source', 'radial', 'angular', 'digits', 'order', 'samples', 'independent']
            self.assertLess(max(float(r[name]) for name in [*names, 'shift']), 2e-5)
            self.assertEqual(float(r['floor']), 2e-5)
            self.assertAlmostEqual(float(r['subtotal']), 2e-5+sum(float(r[n]) for n in names),
                                   delta=1e-17)
            delta = max(float(u[*k[:-1], o]['subtotal']) for o in ORIGINS)+float(r['shift'])
            central = float(self.limits[k[:2]][k[2]])
            self.assertEqual(bounds(self.limits[k[:2]], k[2]),
                             outward(central, central-delta, central+delta))

    def test_reconstruction(self):
        prior = {(*index(r), r['side']): r for r in read(BASE/'r362/charged.csv')}
        probes = {(*index(r), r['side'], r['origin'], r['term']): r for r in rows('probes')}
        self.assertEqual(len(probes), 768)
        self.assertEqual(set(prior), set(self.observed))
        for k, r in self.observed.items():
            terms = ['constant', 'x', 'z', 'mixed']
            for name in terms:
                a, b = [probes[*k, o, name] for o in ORIGINS]
                v = float(a['value'])
                shift = abs(v-float(b['value']))
                self.assertLess(shift, 2e-5)
                last = max(float(s['last'])+float(s['independent']) for s in (a, b))
                error = last+shift+2e-5
                self.assertEqual(bounds(r, name), outward(v, v-error, v+error))
            self.assertEqual(bounds(r, 'direct'), bounds(prior[k], 'net'))
            expected = plus(*(bounds(r, t) for t in ['base', *terms]))
            self.assertEqual(bounds(r, 'rebuilt'), expected)
            self.assertEqual(bounds(r, 'discrepancy'), combine(expected, bounds(r, 'direct')))
            self.assertLess(abs(float(r['discrepancy'])), 1.2e-4)
            self.assertEqual(r['sign_discrepancy'], 'unresolved')
        checks = rows('checks')
        self.assertEqual(len(checks), 48)
        for r in checks:
            k = index(r)
            net = [bounds(self.observed[*k, side], 'rebuilt') for side in SIDES]
            val = times(bounds(self.old[k], 'factor'), combine(*net))
            self.assertEqual(bounds(r, 'rebuilt'), val)
            self.assertEqual(bounds(r, 'discrepancy'), combine(val, bounds(self.old[k], 'estimate')))
            self.assertEqual(r['sign_discrepancy'], 'unresolved')

    def test_summary(self):
        report = (BASE/'RING_MEAN_BOUND.md').read_text()
        self.assertEqual(set(self.old), set(product(GAPS, (.5,), PHASE, PHASE, WIDTHS)))
        for i, label in enumerate(GAPS, 7):
            r = self.rows[label]
            prev = [bounds(val, 'margin') for k, val in self.old.items() if k[0] == label]
            margin = tuple(map(min, zip(*prev)))
            self.assertEqual(bounds(r, 'observed'), margin)
            for term in ('zero', 'mixed', 'constant'):
                a, b = [bounds(self.limits[label, side], term) for side in SIDES]
                scalar = term == 'constant'
                value = combine(a, b) if scalar else plus(a, b)
                top = times((100.,)*3, times(bounds(r, 'factor'), value))
                den = bounds(r, 'effect')
                result = combine(top, den if scalar else magnitude(den), operator.truediv)
                self.assertEqual(bounds(r, term), result)
            self.assertEqual(bounds(r, 'left'), combine(margin, bounds(r, 'mixed')))
            self.assertEqual(bounds(r, 'gain'), combine(bounds(r, 'zero'), bounds(r, 'mixed')))
            self.assertEqual(r['sign_gain'], 'positive')
            self.assertEqual(r['decision'], 'room')
            fields = ('low_observed', 'high_zero', 'high_mixed', 'low_left')
            values = [(math.floor if k.startswith('low') else math.ceil)(float(r[k])*1e5)/1e5
                      for k in fields]
            self.assertIn(f'| {i} mm | '+' | '.join(f'{v:.5f}' for v in values)+' |', report)
