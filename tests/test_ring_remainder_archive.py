"""R393. Audit the second derivative weights, joint costs and finite results from CSV."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
from math import pi
import unittest

from tests.test_ring_agreement_archive import nodal
from tests.test_ring_flight_archive import MODELS, edges
from tests.test_ring_gain_archive import (AXES, DOCS, FLOOR, MID, ORIGINS, PREFIX, ROOT, SIDES,
                                          address, number, table, up)
from tests.test_ring_outline_archive import OFFSETS, ZERO, below, get, velocities, weights
from tests.test_ring_parity_archive import MAPS, key
from tests.test_ring_secant_archive import sign
from tests.test_ring_tangent_archive import (NAMES, TERMS, coefficients, distance, item, norm,
                                            total, vector)

SCALE = F(1, 500000)
PARTS = ('smooth', 'jump')
GEO = 'case side position'
MOVE = 'case width_mm side position'


def data(name):
    return table(name, 393)


def idx(r, fields):
    return tuple(r[k] for k in fields.split())


@cache
def group(name, fields):
    out = defaultdict(list)
    for r in data(name):
        out[idx(r, fields)].append(r)
    return out


def single(name, fields, k):
    row, = group(name, fields)[k]
    return row


@cache
def matrices(k, part, prefix):
    rows = group('weights', GEO+' part')[*k, part]
    return {address(w): tuple(number(w, prefix+c) for c in AXES) for w in rows}


def position(k):
    dx, dz = OFFSETS[int(k[-1])]
    return ('x' if int(dx) else 'z'), F(int(dx)+int(dz), 500)


@cache
def product_at(k, part, prefix):
    case, width, side, pos = k
    v = velocities(case, width)
    w = matrices((case, side, pos), part, prefix)
    return tuple(sum(q[c]*v[a][c] for a, q in w.items()) for c in range(2))


class Inputs(unittest.TestCase):
    def test_hashes(self):
        p = DOCS/'r393'
        for name, h in [('PLAN.md', '8f903133440371b223d55e19c97430b0867064e5a63fd8cfac74a6acd40759ce'),
                        ('inputs.sha256', 'c3872381103cbb28811438dfab69a774390df1c94a5187ca24a0611af51fead3')]:
            self.assertEqual(sha256((p/name).read_bytes()).hexdigest(), h)
        lines = [line.split() for line in (p/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(lines), len(set(name for h, name in lines))), (461, 461))
        for h, name in lines:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), h, name)

    def test_inventory(self):
        sizes = dict(circles=192, identities=832, refinements=1664, moments=384, weight_costs=128,
                     radii=64, weights=7216, forward=8320, changes=640, uncertainty=160, moves=80,
                     even=40, sections=200, assignments=250, comparisons=3000, summary=15)
        self.assertEqual({p.stem: len(data(p.stem)) for p in (DOCS/'r393').glob('*.csv')}, sizes)
        self.assertEqual(sum(sizes.values()), 23185)

    def test_disks(self):
        fields = [('smooth', s) for s in ('0.0', '0.1875', '0.46875', '0.5')]
        fields.extend([('kink_x', ''), ('kink_z', '')])
        expected = set(product(fields, ['1', '-1'], ['angular', 'spline'], '1234', PARTS))
        for r in data('circles'):
            name, m, pos, part = (r[k] for k in ('field', 'method', 'position', 'part'))
            expected.remove(((name, r['width_mm']), r['sign'], m, pos, part))
            goal = float(r['expected'])
            if name == 'smooth':
                self.assertEqual(r['contacts'], '4')
                self.assertEqual(goal, 1.5*pi if part == 'smooth' else 0.)
            elif name[-1] != position((pos,))[0]:
                self.assertEqual(goal, 0.)
            elif part == 'jump':
                # Independent integration on a half strip, with one
                # Simpson panel per 1/256 of the strip and both branches.
                h, radius = .001, .375
                def integrand(s):
                    return (1-s)*s/(radius*radius-h*h*s*s)**.5
                area = sum((4 if k % 2 else 2)*integrand(k/512) for k in range(1, 512))/1536
                self.assertAlmostEqual(goal, float(position((pos,))[1])*5*area/24, places=11)
            for col in ('value', 'alternate', 'forward'):
                self.assertLess(abs(float(r[col])-goal), 1e-8)
            for col in ('error', 'gap', 'divided', 'drift', 'affine'):
                self.assertLess(number(r, col), 1e-8)
        self.assertFalse(expected)


class WeightChecks(unittest.TestCase):
    def test_recover_original_change_and_slope_from_each_node(self):
        keys = set(product({m[0] for m in MAPS}, SIDES, '1234'))
        self.assertEqual(set(group('identities', GEO)), keys)
        for k in keys:
            case, side, pos = k
            axis, t = position(k)
            start = weights(case, side, **ZERO)
            end = weights(case, side, *OFFSETS[int(pos)])
            slope = coefficients((case, side, axis), 'w')
            a, b = [matrices(k, part, 'w') for part in PARTS]
            for w in (slope, end, a, b):
                self.assertEqual(w.keys(), start.keys())
            error = sum(abs(end[i][c]-start[i][c]-t*slope[i][c]-SCALE*(a[i][c]+b[i][c]))
                        for i in start for c in range(2))
            self.assertLess(error, 1e-8)
            rows = group('identities', GEO)[k]
            self.assertEqual({(r['origin'], r['setting']) for r in rows}, set(product(ORIGINS, NAMES)))
            for r in rows:
                self.assertTrue(0 < int(r['crossings']) < int(r['points']))
                self.assertGreaterEqual(number(r, 'amplified')*SCALE, number(r, 'native'))
                for c in ('smooth', 'jump', 'divided', 'native'):
                    self.assertLess(number(r, c), 1e-8)

    def test_node_moments_and_norms(self):
        for r in data('radii'):
            k, part = idx(r, GEO), r['part']
            for (o, n), tag in PREFIX.items():
                w = matrices(k, part, tag)
                self.assertEqual(len(w), len(group('weights', GEO+' part')[*k, part]))
                for c in range(2):
                    self.assertLess(abs(sum(v[c] for v in w.values())), 1e-8)
                    for j in range(2):
                        self.assertLess(abs(sum(i[j]*v[c]/2 for i, v in w.items())), 1e-8)
                ref = single('refinements', GEO+' part origin setting', (*k, part, o, n))
                self.assertEqual(number(ref, 'norm_mm'), up(norm(w)))
                self.assertEqual(number(ref, 'change_mm'), distance(w, matrices(k, part, PREFIX[o, 'fine'])))
            self.assertEqual(norm(matrices(k, part, 'w')), F(r['norm']))

    def test_refinements(self):
        for r in data('weight_costs'):
            k, p, o = idx(r, GEO), r['part'], r['origin']
            changes = {w['setting']: number(w, 'change_mm') for w in
                       group('refinements', GEO+' part origin')[*k, p, o]}
            self.assertEqual(set(changes), set(NAMES))
            self.assertEqual(number(r, 'floor'), FLOOR)
            for c, n in MID.items():
                self.assertEqual(number(r, c), changes[f'{c}_{n}'])
            for c in ('independent', 'relabeled'):
                self.assertEqual(number(r, c), changes[c])
            moments = group('moments', GEO+' part origin')[*k, p, o]
            self.assertEqual({m['setting'] for m in moments}, {'fine', 'independent', 'relabeled'})
            self.assertEqual(number(r, 'drift'), max(number(m, 'drift') for m in moments))
            self.assertTrue(all(number(m, 'affine') < 1e-8 and not number(m, 'target_mm2') for m in moments))
            self.assertEqual(number(r, 'subtotal'), total(r, TERMS))
            delta = distance(matrices(k, p, 'w'), matrices(k, p, 'line_'))
            self.assertEqual(number(r, 'shift'), delta)
            peak = max(number(v, 'subtotal') for v in group('weight_costs', GEO+' part')[*k, p])
            self.assertEqual(number(r, 'total'), up(delta+peak))

    def test_previous_floors_and_full_reconciliation(self):
        for r in data('radii'):
            k = case, side, pos = idx(r, GEO)
            for name, (dx, dz) in [('start', OFFSETS[0]), ('end', OFFSETS[int(pos)])]:
                old = get('weight_costs', case=case, side=side, dx_um=dx, dz_um=dz,
                          form='absolute', origin='peak')
                self.assertEqual(old['total'], r[name])
            self.assertEqual(item('radii', (case, side, position(k)[0]))['radius'], r['slope'])
            self.assertEqual(number(r, 'floor_sum'), total(r, ('start', 'end', 'slope')))
            trials = group('identities', GEO)[k]
            for c in ('amplified', 'divided', 'methods'):
                col = r['part'] if c == 'methods' else c
                self.assertEqual(number(r, c), max(number(v, col) for v in trials))
            self.assertEqual(number(r, 'agreement'), total(r, ('amplified', 'divided')))
            rows = group('weight_costs', GEO+' part')[*k, r['part']]
            self.assertTrue(all(w['total'] == r['refined'] for w in rows))
            self.assertEqual(number(r, 'radius'), up(max(number(r, 'refined'), number(r, 'floor_sum'))
                                                    +number(r, 'methods')))


class Products(unittest.TestCase):
    def test_four_independent_paths(self):
        for r in data('forward'):
            self.assertEqual(number(r, 'error'), up(abs(F(r['product'])-number(r, 'direct'))))
            self.assertLess(number(r, 'error'), 1e-8)
            if r['setting'] in ('fine', 'independent'):
                v = product_at(idx(r, MOVE), r['part'], PREFIX[r['origin'], r['setting']])
                self.assertEqual(v[AXES.index(r['component'])], F(r['product']))
                self.assertLess(number(r, 'drift'), 1e-8)

    def test_forward_costs(self):
        for r in data('changes'):
            fields = MOVE+' part component'
            k, o = idx(r, fields), r['origin']
            group_ = group('forward', fields)[k]
            v = {(w['origin'], w['setting']): number(w, 'direct') for w in group_}
            self.assertEqual(set(v), set(product(ORIGINS, NAMES)))
            self.assertEqual(number(r, 'floor'), FLOOR)
            for c, n in [*((a, f'{a}_{b}') for a, b in MID.items()),
                         ('independent', 'independent'), ('relabeled', 'relabeled')]:
                self.assertEqual(number(r, c), up(abs(v[o, 'fine']-v[o, n])))
            self.assertEqual(number(r, 'drift'), up(max(number(w, 'drift') for w in group_
                             if w['origin'] == o and w['drift'])))
            self.assertEqual(number(r, 'subtotal'), total(r, TERMS))
            shift = up(abs(v['peak', 'fine']-v['line', 'fine']))
            self.assertEqual(number(r, 'shift'), shift)
            self.assertEqual(number(r, 'error'), max(number(w, 'error') for w in group_))
            charge = max(number(w, 'subtotal') for w in group('changes', fields)[k])
            self.assertEqual(number(r, 'cost'), up(shift+charge+number(r, 'node')))

    def test_complete_products(self):
        expected = set(product(MAPS, SIDES, '1234', PARTS))
        for r in data('uncertainty'):
            k = idx(r, MOVE)
            p = r['part']
            expected.remove((key(r), k[2], k[3], p))
            v = product_at(k, p, 'w')
            self.assertEqual(v, (F(r['x']), F(r['z'])))
            self.assertEqual(SCALE*sum(v), F(r['value']))
            earlier = get('uncertainty', case=k[0], width_mm=k[1], side=k[2], **ZERO)
            for c in ('speed', 'velocity_error', 'node'):
                self.assertEqual(r[c], earlier[c])
            w = single('radii', GEO+' part', (*idx(r, GEO), p))
            self.assertEqual((r['norm'], r['radius']), (w['norm'], w['radius']))
            rad, eps, node = [number(r, a) for a in ('radius', 'velocity_error', 'node')]
            self.assertEqual(number(r, 'weight_cost'), up(rad*number(r, 'speed')))
            self.assertEqual(number(r, 'velocity_cost'), up(max(2*node, eps*F(r['norm']))))
            self.assertEqual(number(r, 'cross_cost'), up(rad*eps))
            self.assertEqual(number(r, 'product_cost'), total(r, ['weight_cost', 'velocity_cost', 'cross_cost']))
            rows = group('changes', MOVE+' part origin')[*k, p, 'peak']
            self.assertEqual(len(rows), 2)
            self.assertTrue(all(r['node'] == v['node'] for v in rows))
            for a, b in [('cost', 'forward_cost'), ('error', 'error')]:
                self.assertEqual(number(r, b), up(sum(number(v, a) for v in rows)))
            base = max(number(r, 'product_cost'), number(r, 'forward_cost'))
            self.assertEqual(number(r, 'total'), up(base+number(r, 'error')))
            self.assertEqual(F(r['cost']), SCALE*number(r, 'total'))
            self.assertEqual(r['sign'], sign(F(r['value']), F(r['cost'])))
        self.assertFalse(expected)

    def test_total_on_the_original_nodes(self):
        for r in data('moves'):
            k = idx(r, MOVE)
            a, t = position(k)
            slope = -t*vector(key(r), k[2], a)[0]/2
            observed = nodal(*k[:3], int(k[3]))[0]-nodal(*k[:3], 0)[0]
            remainder = observed-slope
            self.assertEqual((F(r['observed']), F(r['slope']), F(r['remainder'])),
                             (observed, slope, remainder))
            self.assertEqual(F(r['scale']), SCALE)
            analytic = SCALE*sum(sum(product_at(k, p, 'w')) for p in PARTS)
            self.assertEqual(F(r['analytic']), analytic)
            mismatch = up(abs(analytic-remainder))
            self.assertEqual(number(r, 'mismatch'), mismatch)
            self.assertLess(mismatch, 1e-8)
            parts = group('uncertainty', MOVE)[k]
            for p in PARTS:
                self.assertEqual(r['agreement'], single('radii', GEO+' part', (*idx(r, GEO), p))['agreement'])
            speed = sum(number(parts[0], s) for s in ('speed', 'velocity_error'))
            self.assertEqual(number(r, 'identity'), up(speed*number(r, 'agreement')))
            self.assertEqual(F(r['extra']), SCALE*number(r, 'identity')+mismatch)
            self.assertEqual(F(r['cost']), sum(F(a['cost']) for a in parts)+F(r['extra']))
            self.assertEqual(r['sign'], sign(remainder, F(r['cost'])))


@cache
def change(k, side, pos):
    m = *k, side, str(pos)
    r = single('moves', MOVE, m)
    parts = [single('uncertainty', MOVE+' part', (*m, p)) for p in PARTS]
    return [(F(w['value']), F(w['cost'])) for w in parts]+[(F(r['remainder']), F(r['cost']))]


class Comparisons(unittest.TestCase):
    def check_parts(self, r, terms):
        values = []
        for n, part in enumerate((*PARTS, 'remainder')):
            v = sum(mult*x[n][0] for mult, x in terms)
            e = sum(abs(mult)*x[n][1] for mult, x in terms)
            self.assertEqual((F(r[part]), F(r[part+'_cost']), r[part+'_sign']), (v, e, sign(v, e)))
            values.append((v, e))
        (s, es), (j, ej), (w, ew) = values
        self.assertEqual(F(r['extra']), ew-es-ej)
        self.assertEqual(F(r['discrepancy']), abs(s+j-w))
        self.assertGreaterEqual(F(r['extra']), F(r['discrepancy']))
        d = abs(s)-abs(j)
        self.assertEqual(r['larger'], sign(d, es+ej))
        self.assertEqual(number(r, 'part_gap'), below(d-4*(es+ej)))
        self.assertEqual(number(r, 'full_gap'), below(d-4*ew))
        return w, ew

    def test_opposite_averages(self):
        old = {idx(r, 'case width_mm side axis model'): r for r in table('components', 391)
               if r['part'] == 'even'}
        for r in data('even'):
            positions = (1, 2) if r['axis'] == 'x' else (3, 4)
            value, _ = self.check_parts(r, [(F(1, 2), change(key(r), r['side'], n)) for n in positions])
            for m in MODELS:
                v = old[*key(r), r['side'], r['axis'], m]
                self.assertEqual((value, r[m], r[m+'_sign']), (F(v['center']), v['cost'], v['sign']))
        self.assertEqual(Counter(r['remainder_sign'] for r in data('even')),
                         {'positive': 20, 'negative': 17, 'unresolved': 3})

    def test_finite_and_local_changes(self):
        for name in ('sections', 'assignments', 'comparisons'):
            for r, old in zip(data(name), table(name, 392), strict=True):
                for c in ('case', 'width_mm', 'first', 'second', 'side', 'observed', 'residual',
                          'decision', 'band', 'outcomes', 'two_points', 'resolved'):
                    self.assertEqual(r.get('remainder' if c == 'residual' else c), old.get(c))
                terms = []
                actual = 0
                for side, i, j, s in edges(name, r):
                    if i == j:
                        continue
                    actual += s*(nodal(*key(r), side, j)[0]-nodal(*key(r), side, i)[0])
                    for k, mult in [(i, -s), (j, s)]:
                        if k:
                            terms.append((mult, change(key(r), side, k)))
                rem, charge = self.check_parts(r, terms)
                slope, error = actual-rem, F(old['cost'])
                self.assertEqual((F(r['local']), F(r['local_cost'])), (slope, error))
                self.assertEqual((F(old['predicted']), r['local_sign']), (slope, sign(slope, error)))
                e = error+charge
                self.assertEqual(F(r['observed']), actual)
                self.assertEqual(F(r['combined_cost']), e)
                self.assertEqual(r['combined_sign'], sign(actual, e))
                self.assertEqual((number(r, 'low'), number(r, 'high')), (below(actual-4*e), up(actual+4*e)))
                self.assertEqual(r['slope_dominates'], sign(abs(slope)-abs(rem), e))
                self.assertEqual(number(r, 'slope_gap'), below(abs(slope)-abs(rem)-4*e))
                for m in MODELS:
                    for suffix in ('', '_sign', '_residual'):
                        self.assertEqual(r[m+suffix], old[m+suffix])

    def test_summary_and_dominance(self):
        clear = {'positive', 'negative'}
        for r in data('summary'):
            g, m = r['group'], r['model']
            rows = ([v for v in data('sections') if v['first'] == '0'] if g == 'single' else
                    [v for v in data('comparisons') if v['direct_sign'] == 'unresolved'] if g == 'open'
                    else data(g))
            self.assertEqual(int(r['total']), len(rows))
            for n in ('smooth', 'jump', 'remainder'):
                self.assertEqual(int(r[n]), sum(v[n+'_sign'] in clear for v in rows))
            for label, test in [('larger_smooth', 'positive'), ('larger_jump', 'negative')]:
                self.assertEqual(int(r[label]), sum(v['larger'] == test for v in rows))
            fixed = sum(v['combined_sign'] == 'fixed' for v in rows)
            self.assertEqual(int(r['fixed']), fixed)
            self.assertEqual(int(r['slope_larger']), sum(v['slope_dominates'] == 'positive' for v in rows))
            self.assertEqual(int(r['slope_larger'])+fixed, len(rows))
            counts = Counter((v['combined_sign'] in clear, v[m+'_sign'] in clear) for v in rows)
            for label, pair in [('both', (1, 1)), ('combined_only', (1, 0)), ('original_only', (0, 1)),
                                ('neither', (0, 0))]:
                self.assertEqual(int(r[label]), counts[pair])
            self.assertEqual(int(r['opposite']), sum({v['combined_sign'], v[m+'_sign']} == clear for v in rows))
            maximum = max(abs(F(v['remainder']))+4*F(v['remainder_cost']) for v in rows)
            self.assertEqual(number(r, 'max_remainder'), up(maximum))

    def test_previously_unresolved(self):
        earlier = [v for v in data('comparisons') if v['direct_sign'] == 'unresolved']
        self.assertEqual(len(earlier), 40)
        self.assertEqual(sum(r['remainder_sign'] == 'positive' for r in earlier), 20)
        for r in earlier:
            self.assertGreater(number(r, 'slope_gap'), .00004137)
            self.assertEqual(r['local_sign'], r['combined_sign'])
            self.assertIn(r['local_sign'], ['positive', 'negative'])
            self.assertEqual(r['jump_sign'], 'unresolved')
