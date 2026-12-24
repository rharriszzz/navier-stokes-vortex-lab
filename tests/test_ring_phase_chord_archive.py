"""Rebuild the geometry, interpolation and range decisions from archived numbers."""
from fractions import Fraction as F
from itertools import product
import json
import math
import unittest

from tests.test_ring_assumed_width_archive import quadratic, upward
from tests.test_ring_grid_archive import BASE, ORIGINS, SIDES, bounds, combine, magnitude, read, times
from tests.test_ring_offsets_archive import AXES, P, plus
from tests.test_ring_width_range_archive import SCALE, key, triple


def rows(name, folder='r371'):
    return read(BASE/folder/(name+'.csv'))


class ChordEvidence(unittest.TestCase):
    def test_angular_bounds_from_harmonics(self):
        coefficients = rows('harmonics')
        self.assertEqual(len(coefficients), 260)
        geometry = {(s['side'], s['origin']): s for s in rows('geometry')}
        self.assertEqual(set(geometry), set(product(SIDES, ORIGINS)))
        for k, r in geometry.items():
            c = [s for s in coefficients if (s['side'], s['origin']) == k]
            self.assertEqual(list(map(lambda v: int(v['k']), c)), list(range(65)))
            a = [2*(abs(F(float(v['real'])))+abs(F(float(v['imag'])))) for v in c]
            dev = [sum(v*(i+1)**j for i, v in enumerate(a) if i) for j in range(3)]
            for name, v in zip(('offset', 'first', 'second'), dev):
                self.assertEqual(float(r[name]), upward(float(v)))
            for name, v in zip(('speed', 'bend'), dev[1:]):
                self.assertGreater(float(r[name]), 0.)
                self.assertLessEqual(F(float(r[name])), F(7, 10)*a[0]-v)
            n = 1+int(2*(a[0]+dev[0])+F(1, P))
            self.assertEqual(int(r['strips']), n)
            fast, single = (F(float(r[t])) for t in ('fast', 'single'))
            self.assertGreaterEqual(fast*P*F(float(r['speed'])), 2*n)
            self.assertGreaterEqual(single**2*P*F(float(r['bend'])), 2)
            self.assertGreaterEqual(F(float(r['length'])), fast+F(22, 7*P)+4*single)
            self.assertLess(float(r['length']), float(r['coarse']))
        self.assertEqual(len(rows('lengths')), 24)
        for t in rows('lengths'):
            self.assertTrue(0 < float(t['measure']) < float(t['limit']))
            self.assertEqual(t['limit'], geometry[t['side'], t['origin']]['length'])
        circles = json.loads((BASE/'r371/controls.json').read_text())['circles']
        self.assertEqual(len(circles), 24)
        for r in circles:
            self.assertLess(abs(r['analytic']-r['direct']), 1e-9)
            self.assertLess(r['analytic'], r['bound'])

    def test_charges_and_probes(self):
        old = {key(r): r for r in rows('charges', 'r370')}
        costs = {key(r): r for r in rows('charges')}
        self.assertEqual(len(costs), 24)
        for k, r in costs.items():
            for name in ('trapezoid', 'assignment'):
                self.assertEqual(r[name], old[k][name])
            self.assertEqual(r['smooth'], r['assignment'])
            self.assertEqual(r['previous'], old[k]['between'])
            seam = F(float(r['jump']))*F(float(r['angular']))/(4*P)
            self.assertEqual(float(r['seam']), upward(float(seam)))
            self.assertEqual(float(r['between']), upward(float(r['seam'])+float(r['smooth'])))
            v = math.fsum(float(r[x]) for x in ('trapezoid', 'assignment', 'between'))
            self.assertEqual(float(r['total']), upward(v))
            self.assertLess(float(r['total']), float(r['previous_total'])/50)
        self.assertEqual(len(rows('probes')), 264)
        for r in rows('probes'):
            c = costs[key(r)]
            t = float(r['phase'])*P
            self.assertEqual(int(r['left']), int(t) % P)
            w = t-int(t)
            self.assertEqual(float(r['weight']), w)
            pred = (1-w)*float(r['first'])+w*float(r['second'])
            self.assertEqual(pred, float(r['estimate']))
            self.assertEqual(abs(pred-float(r['direct'])), float(r['difference']))
            lim = float(c['total']) if w else upward(float(c['trapezoid'])+float(c['assignment']))
            self.assertEqual(lim, float(r['limit']))
            self.assertLess(float(r['difference']), lim)
            self.assertLess(max(float(r[n]) for n in ('drift', 'alternate', 'gauss')), 2e-5)

    def test_numerical_floor_and_new_contributions(self):
        old = {key(r): r for r in rows('uncertainty', 'r370')}
        new = {key(r): r for r in rows('uncertainty')}
        for k, r in new.items():
            self.assertEqual(r['previous'], old[k]['subtotal'])
            self.assertGreaterEqual(float(r['total']), float(old[k]['total']))
            part = [s for s in rows('probes') if key(s) == k]
            self.assertEqual(len(part), 11)
            for field, v in [('split', 'difference'), ('gauss', 'gauss'), ('drift', 'drift'),
                             ('alternate', 'alternate')]:
                extra = max(0., max(float(s[v]) for s in part)-float(old[k].get(field, '0')))
                self.assertEqual(extra, float(r[field]))
            terms = ('previous', 'split', 'gauss', 'drift', 'alternate')
            self.assertEqual(float(r['subtotal']), upward(math.fsum(float(r[f]) for f in terms)))
            larger = max(float(new[k[0], o, *k[2:]]['subtotal']) for o in ORIGINS)
            self.assertEqual(float(r['total']), upward(larger+float(old[k]['shift'])))

    def test_control_bounds_and_known_observations(self):
        limits = rows('bounds')
        charges = {key(r): r for r in rows('charges')}
        for old, r in zip(rows('ranges', 'r370'), rows('ranges'), strict=True):
            for field in ('minimum', 'maximum', 'trapezoid', 'assignment'):
                self.assertEqual(old[field], r[field])
            keys = [(s, 'peak', r['axis'], int(r['index'])) for s in SIDES]
            q = upward(sum(float(charges[k]['total']) for k in keys))
            self.assertEqual(q, float(r['charge']))
            self.assertEqual(times(magnitude(SCALE), (q,)*3), bounds(r, 'allowance'))
        for old, r in zip(rows('bounds', 'r370'), limits, strict=True):
            for name in ('constant', 'base', 'mixed'):
                self.assertEqual(bounds(old, name), bounds(r, name))
            extras = plus(*(bounds(r, f) for f in ['horizontal', 'vertical', 'mixed']))
            self.assertEqual(bounds(r, 'upper'), plus(bounds(r, 'high_knots'), extras))
            self.assertEqual(bounds(r, 'lower'), combine(bounds(r, 'low_knots'), extras))
            self.assertEqual(bounds(r, 'margin'), combine((1.,)*3, bounds(r, 'upper')))
        for name, n in [('checks', 9), ('endpoints', 10)]:
            self.assertEqual(len(rows(name)), n)
            for r in rows(name):
                b = limits[int(r['index'])]
                self.assertTrue(float(b['low_lower']) <= float(r['low_measured']))
                self.assertTrue(float(b['high_upper']) >= float(r['high_measured']))

    def test_sufficient_range(self):
        limits = rows('bounds')
        m = [tuple(map(F, bounds(r, 'margin'))) for r in limits]
        criteria = {'central': [c for c, _, _ in m], 'pass_low': [c-4*(c-l) for c, l, _ in m],
                    'pass_high': [c-4*(h-c) for c, _, h in m]}
        for r in rows('crossings'):
            c = criteria[r['test']]
            self.assertEqual(c, [F(r['control_'+str(q)]) for q in range(3)])
            self.assertTrue(c[0] < c[1] < c[2])
            lo, hi = (F(float(r[k+'_mm'])) for k in ('lower', 'upper'))
            self.assertTrue(quadratic(c, lo) < 0 < quadratic(c, hi))
            self.assertTrue(0 < hi-lo < F(3, 10**14))
            if r['boundary']:
                self.assertEqual(r['test'], 'pass_low')
                self.assertTrue(.43297 < lo < hi < .43298)
        data = rows('decisions')
        self.assertEqual(len(data), 501)
        for j, (r, s, old) in enumerate(zip(data, rows('comparison'), rows('decisions', 'r370'),
                                            strict=True)):
            a = F(j, 1000)
            self.assertEqual(F(r['assumed_mm']), a)
            self.assertEqual(bounds(s, 'old'), bounds(old, 'margin'))
            self.assertEqual(bounds(s, 'new'), bounds(r, 'margin'))
            self.assertEqual(bounds(s, 'difference'), combine(bounds(s, 'new'), bounds(s, 'old')))
            slack = min(quadratic(criteria[k], a) for k in ['pass_low', 'pass_high'])
            self.assertEqual(float(r['minimum_slack']), float(slack))
            self.assertEqual(slack > 0, j >= 433)
            self.assertEqual(r['decision'], 'sufficient' if slack > 0 else 'inconclusive')
            for term in ['lower', 'upper', 'margin']:
                self.assertEqual(bounds(r, term), triple(limits, term, a))
