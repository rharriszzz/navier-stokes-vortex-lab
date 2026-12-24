"""R373 rational polynomial identities and all stated transfer inequalities."""
from fractions import Fraction as F
from itertools import product
from math import comb, fsum, inf, lcm, nextafter
import json
import unittest

from tests.test_ring_assumed_width_archive import upward
from tests.test_ring_grid_archive import BASE, ORIGINS, SIDES, bounds, combine, outward, read, times
from tests.test_ring_offsets_archive import plus
from tests.test_ring_width_range_archive import SCALE


def rows(name, n=373):
    return read(BASE/f'r{n}'/(name+'.csv'))


def index(r):
    return r['side'], r['origin'], int(r['index'])


def scaled_chebyshev(j, i):
    """85^k T_k(((34j−i)+17u)/85) with integer coefficients in u."""
    a = 34*j-i
    data = [[1], [a, 17]]
    for k in range(2, 32):
        lower, current = data[-2:]
        data.append([2*a*x+34*y-85**2*z for x, y, z in
                     zip(current+[0], [0]+current, lower+[0, 0], strict=True)])
    return data


def strict_values(c, l, h):
    return 4*l-3*c, 5*c-4*h


def limit_conditions(group, a):
    """Restrict using the blossom at the three endpoint pairs."""
    mu = 4*a*a
    data = {}
    for side in ('upper', 'lower'):
        triple = [r for r in group if r['side'] == side]
        for i, (x, y) in enumerate([(mu, mu), (mu, F(1)), (F(1), F(1))]):
            weights = [(1-x)*(1-y), x+y-2*x*y, x*y]
            def restricted(field):
                return tuple(sum(F(v)*w for v, w in zip(col, weights))
                             for col in zip(*(bounds(r, field) for r in triple)))
            m, d = restricted('base'), restricted('slope')
            for name, c, r in zip(('minus', 'plus'), strict_values(*m), strict_values(*d)):
                data[side, i, name] = (c, r, m[1], d[1])
    return data


class WidthRecord(unittest.TestCase):
    def test_35_positions_all_17_width_coefficients_exactly(self):
        # Average even powers of u directly. A polynomial of degree at most 34
        # in cell position is determined by these 35 distinct rational arguments.
        table = {}
        for r in rows('coefficients'):
            k = tuple(int(r[f]) for f in ('endpoint', 'mode', 'true_index'))
            table[k] = int(r['denominator']), list(map(int, r['numerators'].split()))
        self.assertEqual(set(table), set(product(range(2), range(32), range(17))))
        denom = lcm(*[(2*r+1)*comb(16, r) for r in range(16)])
        convert = [[comb(u, r)*(denom//((2*r+1)*comb(16, r))) for r in range(16)]
                   for u in range(17)]
        for i in range(35):
            m = [scaled_chebyshev(j, i) for j in (-1, 0, 1, 2)]
            t = F(i, 34)
            w = [-t*(t-1)*(t-2)/6, (t+1)*(t-1)*(t-2)/2,
                 -(t+1)*t*(t-2)/2, (t+1)*t*(t-1)/6]
            d = [1-t, 3*t-2, 1-3*t, t]
            bern = [comb(34, p)*i**p*(34-i)**(34-p) for p in range(35)]
            for b in (0, 1):
                c = [x-b*y/24 for x, y in zip(w, d)]
                scale = lcm(*(v.denominator for v in c))
                weights = [int(scale*v) for v in c]
                for k in range(32):
                    power = [sum(u*v[k][2*r] for u, v in zip(weights, m)) for r in range(k//2+1)]
                    denominator = scale*denom*85**k
                    for u, conversion in enumerate(convert):
                        expected = sum(x*y for x, y in zip(conversion, power))
                        den, cells = table[b, k, u]
                        actual = sum(x*y for x, y in zip(bern, cells, strict=True))
                        self.assertEqual(actual*denominator, expected*den*34**34)

    def test_weight_identity_and_mode_hulls(self):
        weights = rows('weights')
        self.assertEqual(len(weights), 272)
        for r in weights:
            i, j = int(r['derivative']), int(r['value'])
            self.assertEqual(int(r['index']), i+j)
            self.assertEqual(int(r['numerator']), comb(15, i)*comb(16, j))
            self.assertEqual(int(r['denominator']), comb(31, i+j))
        for k in range(32):
            self.assertEqual(sum(int(r['numerator']) for r in weights if int(r['index']) == k),
                             comb(31, k))
        modes = rows('modes')
        self.assertEqual(len(modes), 2112)
        for r in modes:
            lo, hi, c, rad = (float(r[k]) for k in ('low', 'high', 'center', 'radius'))
            self.assertTrue(lo <= c <= hi)
            if r['kind'] == 'rate' and int(r['mode']) in (0, 1, 3, 5):
                self.assertEqual((lo, hi, c, rad), (0.,)*4)
            if r['kind'] == 'rate' and int(r['mode']) == 2:
                self.assertEqual(c, 2/75)
                self.assertLess(rad, 1e-16)
        controls = json.loads((BASE/'r373/controls.json').read_text())
        self.assertEqual((len(controls['disk']), len(controls['modes'])), (8, 7))
        for r in controls['modes']:
            self.assertLess(r['rates'], 1e-10)
            self.assertLess(max(r['values'], r['diagonal']), 1e-12)
        for r in controls['disk']:
            self.assertLess(max(r[k] for k in ('value', 'rate', 'center', 'radius')), 1e-9)

    def test_signed_enclosure_and_changes(self):
        prior = {(*index(r), r['setting']): r for r in rows('budgets')}
        self.assertEqual(len(prior), 156)
        c = {(*index(r), int(r['true_index'])): r for r in rows('controls')}
        self.assertEqual(len(c), 384)
        for r in c.values():
            x, y, z = (float(r[m]) for m in ('derivative', 'value', 'product'))
            radius = upward(x+y+z)
            self.assertEqual(radius, float(r['radius']))
            self.assertEqual(float(r['upper']), upward(float(r['center'])+radius))
            self.assertEqual(float(r['lower']), nextafter(float(r['center'])-radius, -inf))
        sensitivity = {index(r): r for r in rows('uncertainty')}
        self.assertEqual(len(sensitivity), 12)
        levels = dict(source=256, radial=12, angular=64, digits=9, order=28, samples=8192)
        for k, r in sensitivity.items():
            s, o, q = k
            changes = {n: float(prior[*k, f'{n}_{v}']['change']) for n, v in levels.items()}
            changes['independent'] = float(prior[*k, 'independent']['change'])
            probes = [a for a in rows('probes') if index(a) == k]
            changes.update({n: max(float(a[n]) for a in probes) for n in ('alternate', 'gauss', 'drift')})
            changes['integral'] = max(float(a['discrepancy']) for a in rows('integrals') if index(a) == k)
            self.assertLess(max(changes.values()), 2e-5)
            for field in changes:
                self.assertEqual(changes[field], float(r[field]))
            self.assertEqual(float(r['floor']), 2e-5)
            self.assertEqual(float(r['subtotal']), upward(fsum([2e-5, *changes.values()])))
            shift = max(abs(float(c[s, 'peak', q, i][a])-float(c[s, 'line', q, i][a]))
                        for i, a in product(range(32), ('lower', 'upper')))
            self.assertEqual(shift, float(r['shift']))
            highest = max(float(sensitivity[s, t, q]['subtotal']) for t in ORIGINS)
            self.assertEqual(float(r['total']), upward(highest+shift))
        signed = rows('signed')
        self.assertEqual(len(signed), 96)
        for r in signed:
            q, i = int(r['index']), int(r['true_index'])
            def endpoint(s, label):
                v = float(c[s, 'peak', q, i][label])
                u = float(sensitivity[s, 'peak', q]['total'])
                return outward(v, v-u, v+u)
            for label, a, b, pct in [('minimum', 'lower', 'upper', 'upper'),
                                     ('maximum', 'upper', 'lower', 'lower')]:
                net = combine(endpoint('facing', a), endpoint('far', b))
                self.assertEqual(net, bounds(r, label))
                self.assertEqual(times(SCALE, net), bounds(r, pct))
        for r in rows('slopes'):
            group = [a for a in signed if a['index'] == r['index']]
            self.assertEqual(len(group), 32)
            for label, op in [('lower', min), ('upper', max)]:
                ref = tuple(map(op, zip(*(bounds(v, label) for v in group))))
                self.assertEqual(ref, bounds(r, label))

    def test_fundamental_theorem_and_validation(self):
        self.assertEqual(len(rows('probes')), 144)
        self.assertEqual(len(rows('integrals')), 36)
        for r in rows('probes'):
            self.assertTrue(float(r['lower']) <= float(r['rate']) <= float(r['upper']))
            self.assertLess(max(float(r[k]) for k in ['drift', 'net_drift']), 1e-8)
        for r in rows('integrals'):
            diff = float(r['square'])-float(r['point'])
            self.assertEqual(diff, float(r['change']))
            self.assertEqual(abs(diff-float(r['integral'])), float(r['discrepancy']))
            self.assertLess(float(r['discrepancy']), 1e-9)
        self.assertEqual(len(rows('checks')), 40)
        for r in rows('checks'):
            self.assertTrue(float(r['low_observed']) <= float(r['measured']) <= float(r['high_observed']))
            self.assertEqual(float(r['difference']), abs(float(r['observed'])-float(r['measured'])))
        for r in rows('validation'):
            def relevant(name):
                return [a for a in rows(name) if a['side'] == r['side'] and a['index'] == r['index']]
            cost = [max(float(a['difference']) for a in relevant('checks'))]
            for k in ('alternate', 'gauss', 'drift'):
                cost.append(max(float(a['net_'+k]) for a in relevant('probes')))
            self.assertEqual(float(r['total']), upward(fsum(cost)))
            total = upward(sum(float(a['total']) for a in rows('validation') if a['index'] == r['index']))
            self.assertEqual(float(r['additional_pct']), upward(abs(SCALE[1])*total))

    def test_both_true_endpoints_and_all_restricted_controls(self):
        slope = rows('slopes')
        marg = rows('margins')
        for r in marg:
            q = int(r['index'])
            v = rows('bounds', 372)[q]
            extra = float(rows('validation')[2*q]['additional_pct'])
            if r['side'] == 'upper':
                b = combine((1.,)*3, bounds(v, 'upper'))
                d = bounds(slope[q], 'lower')
            else:
                b = plus((1.,)*3, bounds(v, 'lower'))
                d = times((-1.,)*3, bounds(slope[q], 'upper'))
            self.assertEqual(bounds(r, 'base'), plus(b, outward(0., -extra, extra)))
            self.assertEqual(bounds(r, 'slope'), d)
        self.assertEqual(len(rows('conditions')), 96)
        self.assertEqual(len(rows('summary')), 8)
        for v in rows('summary'):
            a = F(v['assumed_min_mm'])
            limits = limit_conditions(marg, a)
            saved = [r for r in rows('conditions') if F(r['assumed_min_mm']) == a]
            self.assertEqual(len(saved), 12)
            for r in saved:
                fields = ('intercept', 'slope', 'margin_low', 'rate_low')
                self.assertEqual(tuple(F(r[k]) for k in fields),
                                 limits[r['side'], int(r['control']), r['test']])
            data = {F(r['true_min_mm']): r for r in rows('rectangles') if F(r['assumed_min_mm']) == a}
            passes = []
            for j in range(501):
                w = F(j, 1000)
                vals = [F(0), 1-4*w*w]
                slack = min(x+y*t for x, y, _, _ in limits.values() for t in vals)
                if slack > 0:
                    passes.append(w)
                if w in data:
                    ceiling = max(1-m-r*t for _, _, m, r in limits.values() for t in vals)
                    self.assertEqual(float(data[w]['slack']), float(slack))
                    self.assertEqual(float(data[w]['largest']), upward(float(ceiling)))
                    self.assertEqual(data[w]['decision'], 'sufficient' if slack > 0 else 'inconclusive')
            self.assertEqual(len(passes), int(v['sufficient']))
            if passes:
                self.assertEqual(passes[0], F(v['first_true_mm']))
                self.assertEqual(passes[-1], F(1, 2))
            else:
                self.assertFalse(v['first_true_mm'])
        self.assertEqual(rows('summary')[-1]['first_true_mm'], '0.49')
