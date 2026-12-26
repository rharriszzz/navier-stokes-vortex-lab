"""R391. Audit the two signed components against prior nodes and direct costs."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import unittest

from tests.test_ring_agreement_archive import nodal
from tests.test_ring_flight_archive import MODELS, ROOT3, costs
from tests.test_ring_gain_archive import (AXES, DOCS, METHODS, ORIGINS, ROOT, SIDES,
                                          number, table, up)
from tests.test_ring_outline_archive import OFFSETS, below, get
from tests.test_ring_secant_archive import sign

POS = [tuple(map(int, d)) for d in OFFSETS]
MAPS = [(r['case'], r['width_mm']) for r in table('scales', 387)]
L = F(int(ROOT3*10**24), 10**24)
H = L+F(1, 10**24)


def data(name):
    return table(name, 391)


def key(r):
    return r['case'], r['width_mm']


@cache
def half(k, s, axis, m):
    a, b = (1, 2) if axis == 'x' else (3, 4)
    n, u, v = (nodal(*k, s, i)[0] for i in (0, a, b))

    def charge(i, j):
        return costs(dict(case=k[0], width_mm=k[1]), s, i, j)[MODELS.index(m)]

    return (v-u)/2, charge(a, b)/2, (v+u)/2-n, (charge(0, a)+charge(0, b))/2


@cache
def velocity(k, src, axis, m):
    # First take the weighted difference of the raw positive and negative fluxes.
    mult = {'facing': (-500, 0), 'far': (0, -500), 'relative': (-250, -250),
            'mean': (-500, 500)}[src]
    a, b = (1, 2) if axis == 'x' else (3, 4)
    value = error = 0
    for side, c in zip(SIDES, mult, strict=True):
        value += c*(nodal(*k, side, b)[0]-nodal(*k, side, a)[0])
        error += 2*abs(c)*half(k, side, axis, m)[1]
    return value, error


def calc(k, i, j, m):
    x = {s: F(0) for s in ['relative', 'mean', 'odd', 'even']}
    cost = dict(x)
    for t, axis in enumerate(AXES):
        shifts = []
        for side, c, a, b in [('facing', -1, i//5, j//5), ('far', 1, i%5, j%5)]:
            u, v = POS[a][t], POS[b][t]
            shifts.append(v-u)
            o, eo, e, ee = half(k, side, axis, m)
            x['odd'] += c*(v-u)*o
            x['even'] += c*(v*v-u*u)*e
            cost['odd'] += abs(v-u)*eo
            cost['even'] += abs(v*v-u*u)*ee
        f, b = shifts
        for src, dx in [('relative', f-b), ('mean', F(f+b, 2))]:
            v, e = velocity(k, src, axis, m)
            x[src] += dx*v/1000
            cost[src] += abs(dx)*e/1000
    x['total'] = x['odd']+x['even']
    cost['total'] = cost['relative']+cost['mean']+cost['even']
    return x, cost


class Inputs(unittest.TestCase):
    def test_manifest(self):
        folder = DOCS/'r391'
        for name, h in [('PLAN.md', '6a305156d4a25227d978baa0020645c25543a63dd64d5c6d54a0736d74e49831'),
                        ('inputs.sha256', 'c60b93779f948c9329851d23f514d6430d3b39063fc6ecd814ae484e3b1dd8ae')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), h)
        rows = [line.split() for line in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows), len(set(p for h, p in rows))), (412, 412))
        for h, p in rows:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(), h, p)

    def test_tables(self):
        sizes = dict(examples=27, components=240, paths=160, vectors=480, assignments=250,
                     comparisons=3000, common=540, summary=9)
        self.assertEqual({p.stem: len(data(p.stem)) for p in (DOCS/'r391').glob('*.csv')}, sizes)
        self.assertEqual(sum(sizes.values()), 4706)

    def test_analytic_controls(self):
        expected = set(product((-7, 0, 7), (-3, 0, 3), (-500, 0, 300)))
        for r in data('examples'):
            a, b, c = [int(r[n]) for n in ['linear', 'quadratic', 'base']]
            expected.remove((a, b, c))
            self.assertEqual((int(r['odd']), int(r['even'])), (a, b))
            self.assertEqual((r['odd_sign'], r['even_sign']), (sign(a, F('5e-9')), sign(b, F('1e-8'))))
            self.assertEqual(r['larger'], 'reversing' if a else 'unchanged' if b else 'unresolved')
        self.assertFalse(expected)


class Components(unittest.TestCase):
    def check_range(self, r, value, cost):
        self.assertEqual((F(r['center']), F(r['cost'])), (value, cost))
        self.assertEqual(number(r, 'low'), below(value-4*cost))
        self.assertEqual(number(r, 'high'), up(value+4*cost))
        self.assertEqual(r['sign'], sign(value, cost))

    def test_both_sections_from_nodes(self):
        expected = set(product(MAPS, SIDES, AXES, MODELS, ('odd', 'even')))
        for r in data('components'):
            idx = (key(r), r['side'], r['axis'], r['model'])
            expected.remove((*idx, r['part']))
            o, eo, e, ee = half(*idx)
            self.check_range(r, *((o, eo) if r['part'] == 'odd' else (e, ee)))
        self.assertFalse(expected)

    def test_both_origins_and_quadratures(self):
        expected = set(product(MAPS, SIDES, AXES, ORIGINS, METHODS))
        for r in data('paths'):
            idx = key(r), r['side'], r['axis']
            expected.remove((*idx, r['origin'], r['method']))
            active = (0, 1, 2) if r['axis'] == 'x' else (0, 3, 4)
            raw = []
            for a in active:
                q = get('integrals', case=r['case'], width_mm=r['width_mm'], side=r['side'],
                        dx_um=OFFSETS[a][0], dz_um=OFFSETS[a][1], origin=r['origin'], method=r['method'])
                raw.append((F(q['x'])+F(q['z']), number(q, 'net')))
            o, _, e, _ = half(*idx, 'direct')
            for n, center, c in [('odd', o, (0, -1, 1)), ('even', e, (-2, 1, 1))]:
                x, y = [sum(a*v for a, v in zip(c, col, strict=True))/2 for col in zip(*raw, strict=True)]
                self.assertEqual(F(r[n]), x)
                self.assertEqual(number(r, n+'_error'), up(abs(x-y)))
                self.assertEqual(number(r, n+'_change'), up(abs(x-center)))
                self.assertLess(max(abs(x-y), abs(x-center)), F('3e-12'))
        self.assertFalse(expected)

    def test_speeds_and_radical_corners(self):
        expected = set(product(MAPS, (*SIDES, 'relative', 'mean'), (*AXES, 'flight', 'perpendicular'), MODELS))
        self.assertLess(L**2, 3)
        self.assertGreater(H**2, 3)
        for r in data('vectors'):
            k, src, d, m = key(r), r['source'], r['axis'], r['model']
            expected.remove((k, src, d, m))
            if d in AXES:
                value, cost = velocity(k, src, d, m)
            else:
                b, eb = velocity(k, src, 'z' if d == 'flight' else 'x', m)
                a, ea = velocity(k, src, 'x' if d == 'flight' else 'z', m)
                if d == 'perpendicular':
                    a *= -1
                value = (2*a+b*(L+H))/4
                cost = (2*ea+2*H*eb+(H-L)*abs(b))/4
                for s, t, h in product([-1, 1], [-1, 1], [L, ROOT3, H]):
                    self.assertLessEqual(abs((a+s*ea+h*(b+t*eb))/2-value), cost)
            self.check_range(r, value, cost)
            target = 60 if src != 'mean' and d == 'flight' else 0
            self.assertEqual((int(r['target']), r['against_target']), (target, sign(value-target, cost)))
        self.assertFalse(expected)


class Differences(unittest.TestCase):
    def test_assignments_and_pair_labels(self):
        for name, flags in [('assignments', ['decision']),
                            ('comparisons', ['band', 'outcomes', 'two_points', 'resolved'])]:
            for r, old in zip(data(name), table(name, 390), strict=True):
                for field in ['case', 'width_mm', 'first', 'second', 'observed', *flags]:
                    self.assertEqual(r[field], old[field])
                i, j = int(r['first']), int(r['second'])
                for n, axis in enumerate(AXES):
                    f = POS[j//5][n]-POS[i//5][n]
                    b = POS[j%5][n]-POS[i%5][n]
                    self.assertEqual(int(r['relative_'+axis]), f-b)
                    self.assertEqual(F(r['mean_'+axis]), F(f+b, 2))
                for m in MODELS:
                    self.assertEqual(r[m+'_observed'], old[m+'_sign'])

    def test_all_changes_and_costs(self):
        for name in ['assignments', 'comparisons']:
            for r in data(name):
                i, j = int(r['first']), int(r['second'])
                reading = lambda t: nodal(*key(r), 'far', t%5)[0]-nodal(*key(r), 'facing', t//5)[0]
                self.assertEqual(F(r['observed']), reading(j)-reading(i))
                for m in MODELS:
                    vals, charges = calc(key(r), i, j, m)
                    self.assertEqual(vals['total'], F(r['observed']))
                    self.assertEqual(vals['relative']+vals['mean'], vals['odd'])
                    self.assertLessEqual(charges['odd'], charges['relative']+charges['mean'])
                    self.assertEqual(r[m+'_restored'], sign(vals['total'], charges['total']))
                    if m == 'direct':
                        for n, v in vals.items():
                            if n != 'total':
                                self.assertEqual(F(r[n]), v)
                            self.assertEqual(F(r[n+'_cost']), charges[n])
                            self.assertEqual(r[n+'_sign'], sign(v, charges[n]))

    def test_all_common_changes(self):
        pairs = {(key(r), r['first'], r['second'], m): r for r in data('comparisons')
                 for m in MODELS if int(r['relative_x']) == int(r['relative_z']) == 0}
        for r in data('common'):
            m = r['model']
            p = pairs.pop((key(r), r['first'], r['second'], m))
            self.assertEqual((r['x'], r['z']), (p['mean_x'], p['mean_z']))
            self.assertEqual((r['observed'], r['restored']), (p[m+'_observed'], p[m+'_restored']))
            vals, e = calc(key(r), int(r['first']), int(r['second']), m)
            self.assertEqual((vals['relative'], e['relative']), (0, 0))
            self.assertEqual((vals['mean'], e['mean']), (vals['odd'], e['odd']))
            for n in ('odd', 'even'):
                self.assertEqual((F(r[n]), F(r[n+'_cost']), r[n+'_sign']),
                                 (vals[n], e[n], sign(vals[n], e[n])))
            d = abs(vals['odd'])-abs(vals['even'])
            radius = 4*(e['odd']+e['even'])
            self.assertEqual((number(r, 'low_gap'), number(r, 'high_gap')),
                             (below(d-radius), up(d+radius)))
            self.assertEqual(r['larger'], 'reversing' if d > radius else
                             'unchanged' if d < -radius else 'unresolved')
        self.assertFalse(pairs)

    def test_cancellations(self):
        rows = [r for r in data('common') if r['model'] == 'direct']
        self.assertEqual(Counter(r['even_sign'] for r in rows), {'fixed': 20, 'unresolved': 160})
        for r in rows:
            opposed = int(r['x'])*int(r['z']) < 0
            self.assertEqual(r['larger'], 'unresolved' if opposed else 'reversing')
            self.assertEqual(r['odd_sign'], r['observed'])
            self.assertEqual(r['observed'] == 'unresolved', opposed)
        self.assertEqual(sum(r['larger'] == 'reversing' for r in rows), 140)

    def test_summary(self):
        expected = set(product(MODELS, ['all', 'relative', 'common']))
        for r in data('summary'):
            m, group = r['model'], r['group']
            expected.remove((m, group))
            def clear(x, n):
                return x[m+'_'+n] in ('positive', 'negative')
            g = [x for x in data('comparisons') if group == 'all' or
                 (group == 'relative') == bool(int(x['relative_x']) or int(x['relative_z']))]
            counts = Counter((clear(x, 'observed'), clear(x, 'restored')) for x in g)
            self.assertEqual(int(r['total']), len(g))
            for n, idx in [('both', (1, 1)), ('observed_only', (1, 0)), ('restored_only', (0, 1)),
                           ('neither', (0, 0))]:
                self.assertEqual(int(r[n]), counts[idx])
        self.assertFalse(expected)
