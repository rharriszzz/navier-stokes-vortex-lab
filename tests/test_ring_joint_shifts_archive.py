"""Recompute mixed budgets, sector extrema, controls and gates from R369–R372."""
from fractions import Fraction as F
from itertools import product
import json
import math
import operator
import unittest

from tests.test_ring_assumed_width_archive import quadratic, upward
from tests.test_ring_grid_archive import (BASE, ORIGINS, SIDES, bounds, combine, magnitude, outward,
                                          read, times)
from tests.test_ring_offsets_archive import T, plus
from tests.test_ring_width_range_archive import E, K, triple

P = 256


def rows(name, n=372):
    return read(BASE/f'r{n}'/(name+'.csv'))


def key(r):
    return r['side'], r['origin'], int(r['index'])


class JointEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.charges = {key(r): r for r in rows('charges')}
        cls.tails = {key(r): r for r in rows('tails')}
        cls.errors = {key(r): r for r in rows('uncertainty')}
        cls.interactions = rows('interaction')
        cls.limits = rows('bounds')

    def test_partition_of_archived_modes(self):
        radii = {(int(r['endpoint']), int(r['mode'])): float(r['radius']) for r in rows('modes', 369)}
        moments = rows('moments', 369)
        old = {key(r): r for r in rows('budgets', 369) if r['setting'] == 'fine'}
        self.assertEqual(set(self.tails), set(product(SIDES, ORIGINS, range(3))))
        for (s, o, q), r in self.tails.items():
            self.assertEqual(float(r['previous']), float(old[s, o, q]['mixed']))
            self.assertEqual(float(r['spatial']), float(old[s, o, q]['remainder']))
            self.assertEqual(float(r['tail']), upward(float(r['outside'])+float(r['spatial'])))
            self.assertLess(float(r['discrepancy']), 1e-11)
            self.assertAlmostEqual(float(r['block'])+float(r['tail']), float(r['full']), delta=1e-18)
            if o != 'peak':
                continue
            pairs = [(i, j) for i, j in product((0, 1), repeat=2) if i+j == q]
            terms = {'block': [], 'outside': []}
            for a in moments:
                if a['side'] == s:
                    x, z = int(a['x_mode']), int(a['z_mode'])
                    weight = sum(radii[i, x]*radii[j, z] for i, j in pairs)/len(pairs)
                    field = 'block' if 4 <= x <= 8 and 4 <= z <= 8 else 'outside'
                    terms[field].append(math.tau*float(a['rms'])*weight)
            for term, values in terms.items():
                self.assertEqual(len(values), 25 if term == 'block' else 999)
                self.assertAlmostEqual(math.fsum(values), float(r[term]), delta=1e-17)

    def test_analytic_charges_and_probes(self):
        self.assertEqual(len(self.charges), 12)
        for r in self.charges.values():
            jumps = int(r['contacts'])*float(r['speed'])*float(r['jumps'])
            trap = (float(r['smooth'])+jumps)*(math.tau/T)**2/8
            seam = float(r['jumps'])*float(r['measure'])/(4*P)
            self.assertAlmostEqual(float(r['jump_cost']), jumps, delta=1e-15)
            self.assertAlmostEqual(float(r['trapezoid']), trap, delta=1e-22)
            self.assertAlmostEqual(float(r['seam']), seam, delta=1e-20)
            for target, a, b in [('knot', 'trapezoid', 'assignment'),
                                 ('chord', 'assignment', 'seam'), ('total', 'knot', 'chord')]:
                self.assertEqual(float(r[target]), upward(float(r[a])+float(r[b])))
        disk = json.loads((BASE/'r372/controls.json').read_text())['disk']
        self.assertEqual(len(disk), 18)
        for r in disk:
            self.assertLess(r['error'], r['limit'])
            self.assertLess(r['discrepancy'], 1e-10)
            self.assertLess(r['cubic'], 1e-11)
        probes = rows('probes')
        self.assertEqual(len(probes), 168)
        for r in probes:
            c = self.charges[key(r)]
            node = all((float(r['phase_'+k])*P).is_integer() for k in ('x', 'z'))
            self.assertEqual(r['limit'], c['knot' if node else 'total'])
            self.assertEqual(r['outside'], self.tails[key(r)]['outside'])
            self.assertEqual(float(r['omitted']), abs(float(r['full'])-float(r['block'])))
            self.assertEqual(float(r['difference']), abs(float(r['sample'])-float(r['block'])))
            self.assertLess(float(r['omitted']), float(r['outside']))
            self.assertLess(float(r['difference']), float(r['limit']))

    def test_preserved_and_added_sensitivities(self):
        settings = {(*key(r), r['setting']): r for r in rows('budgets')}
        old = {key(r): r for r in rows('uncertainty', 369) if r['term'] == 'mixed'}
        self.assertEqual(len(settings), 192)
        self.assertEqual(len(self.errors), 12)
        for k, v in settings.items():
            self.assertEqual(len(v['digest']), 64)
            self.assertLess(float(v['discarded']), 1e-10)
            self.assertLess(2*int(v['degree']), int(v['angles']))
            tail = abs(float(v['tail'])-float(settings[*k[:3], 'fine']['tail']))
            self.assertEqual(float(v['tail_change']), tail)
            # The archive preserves exact zero for the reference grid.
            total = float(v['grid_change'])+tail
            self.assertEqual(float(v['change']), upward(total) if total else 0.)
        levels = dict(source=256, radial=12, angular=64, digits=9, order=28, angles=T//2, phases=P//2)
        for k, r in self.errors.items():
            self.assertEqual(r['previous'], old[k]['total'])
            self.assertGreaterEqual(float(r['previous']), 2e-5)
            v = {f: float(settings[*k, f'{f}_{m}']['change']) for f, m in levels.items()}
            v['independent'] = float(settings[*k, 'independent']['change'])
            probes = [a for a in rows('probes') if key(a) == k]
            self.assertEqual(len(probes), 14)
            for field in ['split', 'alternate', 'gauss', 'drift']:
                v[field] = max(float(a['difference' if field == 'split' else field]) for a in probes)
            self.assertLess(max(v.values()), 2e-5)
            for field in v:
                self.assertEqual(float(r[field]), v[field])
            self.assertEqual(float(r['subtotal']), upward(math.fsum(v.values())))
            highest = max(float(self.errors[k[0], o, k[2]]['subtotal']) for o in ORIGINS)
            shift = upward(float(r['grid_shift'])+float(r['tail_shift']))
            self.assertEqual(float(r['shift']), shift)
            total = upward(math.fsum([float(r['previous']), shift, highest]))
            self.assertEqual(float(r['total']), total)

    def test_sectors_and_percentage(self):
        self.assertEqual(len(rows('sectors')), 192)
        for q, r in enumerate(self.interactions):
            group = [s for s in rows('sectors') if int(s['index']) == q]
            self.assertEqual({(int(s['x']), int(s['z'])) for s in group},
                             set(product(range(0, 256, 32), repeat=2)))
            for a in group:
                self.assertEqual(int(a['size']), 32)
                self.assertTrue(float(a['minimum']) <= float(a['first']) <= float(a['maximum']))
                for op, axis in product(('min', 'max'), ('x', 'z')):
                    self.assertTrue(0 <= int(a[op+'_'+axis])-int(a[axis]) < 32)
            keys = [(s, 'peak', q) for s in SIDES]
            u = upward(sum(float(self.errors[k]['total']) for k in keys))
            self.assertEqual(float(r['sensitivity']), u)
            for k in keys:
                cost = upward(float(self.charges[k]['total'])+float(self.tails[k]['tail']))
                self.assertEqual(float(r[k[0]]), cost)
            delta = upward(float(r['facing'])+float(r['far']))
            self.assertEqual(float(r['cost']), delta)
            for f, op in [('minimum', min), ('maximum', max)]:
                x = op(float(a[f]) for a in group)
                self.assertEqual(bounds(r, f), outward(x, x-u, x+u))
            x = upward(max(abs(float(r[f])) for f in ('minimum', 'maximum'))+delta)
            a = outward(x, x-u, x+u)
            self.assertEqual(bounds(r, 'absolute'), a)
            p = combine(times((100.,)*3, times(K, a)), magnitude(E), operator.truediv)
            self.assertEqual(p, bounds(r, 'mixed'))
            self.assertEqual(r['sign_mixed'], 'unresolved')
            self.assertLess(p[2], .000407)
            self.assertEqual(bounds(r, 'previous'), bounds(rows('comparison', 369)[q], 'mixed'))

    def test_reconstructed_sites_and_limits(self):
        for q, r in enumerate(self.limits):
            prior = rows('bounds', 371)[q]
            for k in ('base', 'constant', 'low_knots', 'high_knots', 'horizontal', 'vertical'):
                self.assertEqual(bounds(r, k), bounds(prior, k))
            self.assertEqual(bounds(r, 'mixed'), bounds(self.interactions[q], 'mixed'))
            extra = plus(*(bounds(r, k) for k in ('horizontal', 'vertical', 'mixed')))
            self.assertEqual(plus(bounds(r, 'high_knots'), extra), bounds(r, 'upper'))
            self.assertEqual(combine(bounds(r, 'low_knots'), extra), bounds(r, 'lower'))
            self.assertEqual(combine((1.,)*3, bounds(r, 'upper')), bounds(r, 'margin'))
        axes = {(r['site'], r['side'], r['index'], r['axis']): bounds(r, 'estimate')
                for r in rows('axis_checks', 371)}
        earlier = {(r['site'], r['side'], r['index']): r for r in rows('observations', 369)}
        nets = {}
        for r in rows('rims'):
            key = (r['site'], r['side'], r['index'])
            s = earlier[key]
            net = plus(bounds(s, 'base'), bounds(s, 'constant'), axes[*key, 'x'], axes[*key, 'z'],
                       bounds(r, 'mixed'))
            self.assertEqual(net, bounds(r, 'rebuilt'))
            self.assertEqual(bounds(r, 'observed'), bounds(s, 'mixed'))
            self.assertEqual(bounds(r, 'discrepancy'), combine(net, bounds(s, 'direct')))
            self.assertLess(abs(float(r['difference'])), 2e-5)
            nets[key] = net
        self.assertEqual(len(nets), 18)
        for r in rows('checks'):
            m = times(K, combine(*(nets[r['site'], s, r['index']] for s in SIDES)))
            self.assertEqual(m, bounds(r, 'rebuilt'))
            self.assertEqual(bounds(r, 'discrepancy'), combine(m, bounds(r, 'direct')))
        direct = rows('checks')+rows('endpoints')
        self.assertEqual(len(direct), 19)
        for r in direct:
            b = self.limits[int(r['index'])]
            self.assertTrue(float(b['low_lower']) < float(r['low_measured']))
            self.assertTrue(float(b['high_upper']) > float(r['high_measured']))

    def test_gates_from_rational_controls(self):
        values = [tuple(map(F, bounds(r, 'margin'))) for r in self.limits]
        tests = dict(central=[x for x, _, _ in values], pass_low=[x-4*(x-l) for x, l, _ in values],
                     pass_high=[x-4*(h-x) for x, _, h in values])
        for r in rows('crossings'):
            c = tests[r['test']]
            self.assertEqual(c, [F(r['control_'+str(q)]) for q in range(3)])
            self.assertTrue(c[0] < c[1] < c[2])
            lo, hi = (F(float(r[k+'_mm'])) for k in ('lower', 'upper'))
            self.assertTrue(quadratic(c, lo) < 0 < quadratic(c, hi))
            self.assertTrue(0 < hi-lo < F(3, 10**14))
            if r['boundary']:
                self.assertEqual(r['test'], 'pass_low')
                self.assertTrue(.41723 < lo < hi < .41724)
        self.assertEqual(len(rows('decisions')), 501)
        history = zip(rows('decisions'), rows('comparison'), rows('decisions', 371), strict=True)
        for j, (r, s, old) in enumerate(history):
            a = F(j, 1000)
            self.assertEqual(bounds(s, 'old'), bounds(old, 'margin'))
            self.assertEqual(bounds(s, 'new'), bounds(r, 'margin'))
            self.assertEqual(bounds(s, 'difference'), combine(bounds(s, 'new'), bounds(s, 'old')))
            for term in ('lower', 'upper', 'margin'):
                self.assertEqual(bounds(r, term), triple(self.limits, term, a))
            slack = min(quadratic(tests[k], a) for k in ('pass_low', 'pass_high'))
            self.assertEqual(float(r['minimum_slack']), float(slack))
            self.assertEqual(slack > 0, j >= 418)
            self.assertEqual(r['decision'], 'sufficient' if slack > 0 else 'inconclusive')
