"""Recompute R370 limits from the saved sectors, budgets and crossed products."""
from fractions import Fraction as F
from itertools import product
import json
import math
import operator
import unittest

from tests.test_ring_grid_archive import BASE, ORIGINS, SIDES, bounds, combine, magnitude, outward, read, times
from tests.test_ring_offsets_archive import AXES, P, T, plus
from tests.test_ring_assumed_width_archive import quadratic, upward

FOLDER = BASE/'r370'
LABEL = 'gap_low'
REF, = [r for r in read(BASE/'r353/comparison.csv') if r['release'] == LABEL and r['fraction'] == '0.5']
K, E = bounds(REF, 'factor'), bounds(REF, 'effect')
SCALE = combine(times((100.,)*3, K), E, operator.truediv)


def rows(name):
    return read(FOLDER/(name+'.csv'))


def key(r):
    return (r['side'], r['origin'], r['axis'], int(r['index']))


def triple(table, term, a):
    b = [bounds(r, term) for r in table]
    return outward(*(float(quadratic(list(map(F, col)), a)) for col in zip(*b)))


class PlacementLimits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.charges = {key(r): r for r in rows('charges')}
        cls.settings = {(*key(r), r['setting']): r for r in rows('budgets')}
        cls.sensitivity = {key(r): r for r in rows('uncertainty')}
        cls.ranges = {(r['axis'], int(r['index'])): r for r in rows('ranges')}
        cls.limits = rows('bounds')
        cls.probes = rows('probes')

    def test_coverage_and_controls(self):
        all_keys = set(product(SIDES, ORIGINS, AXES, range(3)))
        self.assertEqual(set(self.charges), all_keys)
        self.assertEqual(set(self.sensitivity), all_keys)
        self.assertEqual(len(self.settings), 384)
        self.assertEqual(set(self.ranges), set(product(AXES, range(3))))
        c = json.loads((FOLDER/'controls.json').read_text())
        old = json.loads((BASE/'r369/controls.json').read_text())
        for k in ('patches', 'direct', 'geometry'):
            self.assertEqual(c[k], old[k])
        self.assertEqual(len(c['disk']), 12)
        for r in c['disk']:
            self.assertLess(r['cubic'], 1e-11)
            self.assertLess(r['discrepancy'], r['total'])
        for r in self.settings.values():
            self.assertGreater(int(r['angles']), 2*int(r['degree']))
            self.assertLess(float(r['discarded']), 1e-10)
            self.assertEqual(len(r['digest']), 64)
            self.assertIn(int(r['phases']), (P//4, P//2, P))
            self.assertIn(int(r['angles']), (T//4, T//2, T))

    def test_charges_and_direct_probes(self):
        self.assertEqual(len(self.probes), 192)
        for r in self.charges.values():
            self.assertEqual(int(r['contacts']), 14)
            trap = (math.tau/T)**2/8*(float(r['smooth'])+float(r['jumps']))
            self.assertAlmostEqual(float(r['trapezoid']), trap, delta=1e-19)
            self.assertAlmostEqual(float(r['between']), float(r['lipschitz'])/(2*P), delta=1e-18)
            self.assertGreater(float(r['assignment']), 0.)
            total = math.fsum(float(r[k]) for k in ('trapezoid', 'assignment', 'between'))
            self.assertEqual(upward(total), float(r['total']))
        for r in self.probes:
            c = self.charges[key(r)]
            t = float(r['phase'])*P
            self.assertEqual(round(t) % P, int(r['node']))
            limit = (upward(float(c['trapezoid'])+float(c['assignment'])) if t.is_integer()
                     else float(c['total']))
            self.assertEqual(limit, float(r['limit']))
            diff = abs(float(r['estimate'])-float(r['direct']))
            self.assertEqual(float(r['difference']), diff)
            self.assertLess(diff, limit)
            self.assertLess(float(r['drift']), 1e-8)
            self.assertLess(float(r['gauss']), 2e-5)

    def test_refinements(self):
        levels = dict(source=256, radial=12, angular=64, digits=9, order=28, angles=T//2, phases=P//2)
        for k, r in self.sensitivity.items():
            probes = [x for x in self.probes if key(x) == k]
            self.assertEqual(len(probes), 8)
            changes = {name: float(self.settings[*k, f'{name}_{order}']['change'])
                       for name, order in levels.items()}
            changes['independent'] = float(self.settings[*k, 'independent']['change'])
            for name, source in [('split', 'difference'), ('gauss', 'gauss'), ('drift', 'drift')]:
                changes[name] = max(float(x[source]) for x in probes)
            self.assertLess(max(changes.values()), 2e-5)
            for name, x in changes.items():
                self.assertEqual(float(r[name]), x)
            self.assertEqual(float(r['floor']), 2e-5)
            self.assertEqual(float(r['subtotal']), upward(math.fsum([2e-5, *changes.values()])))
            shift = float(r['shift'])
            self.assertLess(shift, 2e-5)
            both = [self.sensitivity[k[0], o, *k[2:]] for o in ORIGINS]
            self.assertEqual(upward(max(float(x['subtotal']) for x in both)+shift), float(r['total']))

    def test_every_sector_and_signed_extrema(self):
        self.assertEqual(len(rows('sectors')), 384)
        for (d, q), r in self.ranges.items():
            group = [x for x in rows('sectors') if x['axis'] == d and int(x['index']) == q]
            self.assertEqual(len(group), 64)
            for j, s in enumerate(group):
                self.assertEqual(int(s['count']), P//64)
                self.assertEqual(float(s['start']), j/64)
                self.assertTrue(float(s['minimum']) <= float(s['first']) <= float(s['maximum']))
                for f in ('argmin', 'argmax'):
                    self.assertEqual(int(s[f])//(P//64), j)
            error = upward(sum(float(self.sensitivity[s, 'peak', d, q]['total']) for s in SIDES))
            self.assertEqual(error, float(r['uncertainty']))
            for name in ('trapezoid', 'assignment', 'between', 'total'):
                u = upward(sum(float(self.charges[s, 'peak', d, q][name]) for s in SIDES))
                self.assertEqual(float(r['charge' if name == 'total' else name]), u)
            self.assertEqual(bounds(r, 'allowance'), times(magnitude(SCALE), (u,)*3))
            for name, op, signed in [('minimum', min, 'high_pct'), ('maximum', max, 'low_pct')]:
                v = op(float(x[name]) for x in group)
                m = outward(v, v-error, v+error)
                self.assertEqual(m, bounds(r, name))
                self.assertEqual(times(SCALE, m), bounds(r, signed))

    def test_complete_controls(self):
        interaction = read(BASE/'r369/comparison.csv')
        self.assertEqual([int(r['index']) for r in self.limits], [0, 1, 2])
        for i, r in enumerate(self.limits):
            axis = [self.ranges[d, i] for d in AXES]
            const, mixed = (bounds(interaction[i], k) for k in ('constant', 'mixed'))
            extra = plus(*(bounds(a, 'allowance') for a in axis), mixed)
            self.assertEqual(bounds(r, 'allowance'), extra)
            for name, end, op in [('low', 'lower', combine), ('high', 'upper', plus)]:
                knots = plus(bounds(REF, 'pct'), const, *(bounds(a, name+'_pct') for a in axis))
                self.assertEqual(bounds(r, name+'_knots'), knots)
                self.assertEqual(bounds(r, end), op(knots, extra))
            self.assertTrue(0 < float(r['low_lower']) < float(r['high_lower']) < float(r['low_upper']))
            self.assertEqual(bounds(r, 'margin'), combine((1.,)*3, bounds(r, 'upper')))

    def test_previous_reconstructions(self):
        signed = {(r['site'], r['side'], int(r['index'])): r for r in read(BASE/'r369/observations.csv')}
        a = {(r['site'], r['side'], int(r['index']), r['axis']): r for r in rows('axis_checks')}
        self.assertEqual(len(a), 36)
        nets = {}
        for r in rows('rims'):
            k = r['site'], r['side'], int(r['index'])
            old = signed[k]
            for axis in AXES:
                z = a[*k, axis]
                self.assertEqual(bounds(z, 'direct'), bounds(old, axis))
                self.assertLess(abs(float(z['discrepancy'])), 2e-5)
                self.assertEqual(z['sign_discrepancy'], 'unresolved')
            net = plus(bounds(old, 'base'), bounds(old, 'constant'),
                       *(bounds(a[*k, d], 'estimate') for d in AXES), bounds(old, 'mixed'))
            self.assertEqual(net, bounds(r, 'rebuilt'))
            self.assertEqual(bounds(r, 'discrepancy'), combine(net, bounds(old, 'direct')))
            self.assertLess(abs(float(r['discrepancy'])), 12e-5)
            self.assertEqual(r['sign_discrepancy'], 'unresolved')
            nets[k] = net
        self.assertEqual(set(nets), set(signed))
        self.assertEqual(len(rows('checks')), 9)
        for r in rows('checks'):
            v = times(K, combine(*(nets[r['site'], s, int(r['index'])] for s in SIDES)))
            self.assertEqual(bounds(r, 'rebuilt'), v)
            self.assertEqual(bounds(r, 'discrepancy'), combine(v, bounds(r, 'direct')))
            self.assertLess(abs(float(r['discrepancy'])), 24e-5*K[2])
            self.assertEqual(r['sign_discrepancy'], 'unresolved')

    def test_direct_containment(self):
        self.assertEqual(len(rows('endpoints')), 10)
        for r in rows('endpoints')+rows('checks'):
            b = self.limits[int(r['index'])]
            self.assertEqual(bounds(r, 'lower'), bounds(b, 'lower'))
            self.assertEqual(bounds(r, 'upper'), bounds(b, 'upper'))
            self.assertLess(float(b['low_lower']), float(r['low_measured']))
            self.assertGreater(float(b['high_upper']), float(r['high_measured']))
        r, = rows('matched')
        old, = [s for s in read(BASE/'r364/comparison.csv') if s['release'] == LABEL]
        for k in ('lower', 'upper'):
            self.assertEqual(bounds(r, 'old_'+k), bounds(old, k))
            self.assertEqual(bounds(r, k), bounds(self.limits[-1], k))
            self.assertEqual(r['sign_'+k+'_change'], 'unresolved')
        self.assertLess(float(r['high_upper']), .98126)
        self.assertGreater(float(r['low_lower']), .89387)

    def test_continuous_gate_and_inconclusive_steps(self):
        data = [tuple(map(F, bounds(r, 'margin'))) for r in self.limits]
        tests = {'central': [m for m, lo, hi in data], 'pass_low': [m-4*(m-lo) for m, lo, hi in data],
                 'pass_high': [m-4*(hi-m) for m, lo, hi in data]}
        crossings = {r['test']: r for r in rows('crossings')}
        self.assertEqual(set(tests), set(crossings))
        for k, c in tests.items():
            r = crossings[k]
            self.assertEqual([F(r[f'control_{q}']) for q in range(3)], c)
            self.assertTrue(c[0] < c[1] < c[2])
            lo, hi = (F(float(r[p+'_mm'])) for p in ('lower', 'upper'))
            self.assertTrue(0 < lo < hi < F(1, 2) and hi-lo < F(3, 10**14))
            self.assertLess(quadratic(c, lo), 0)
            self.assertGreater(quadratic(c, hi), 0)
        self.assertLess(float(crossings['pass_high']['upper_mm']), float(crossings['pass_low']['lower_mm']))
        self.assertEqual(crossings['pass_low']['boundary'], 'sufficient')
        old = read(BASE/'r368/decisions.csv')
        cases = rows('decisions')
        self.assertEqual(len(cases), 501)
        for j, r in enumerate(cases):
            a = F(j, 1000)
            self.assertEqual(a, F(r['assumed_mm']))
            for name in ('lower', 'upper', 'margin'):
                self.assertEqual(triple(self.limits, name, a), bounds(r, name))
            slack = min(quadratic(tests[k], a) for k in ('pass_low', 'pass_high'))
            self.assertEqual(float(r['minimum_slack']), float(slack))
            self.assertEqual(slack > 0, j >= 443)
            self.assertEqual(r['decision'], 'sufficient' if j >= 443 else 'inconclusive')
            observations = [x['decision'] for x in old[3*j:3*j+3]]
            for field, status in [('pass', 'pass'), ('fail', 'fail'), ('undecided', 'unresolved')]:
                self.assertEqual(int(r['known_'+field]), observations.count(status))
            if slack > 0:
                self.assertEqual(observations, ['pass']*3)
