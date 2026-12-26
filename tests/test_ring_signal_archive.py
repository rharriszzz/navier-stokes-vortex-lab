"""R394. Recover translated circulation products, budgets and comparisons without NumPy."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from math import pi
import unittest

from tests.test_ring_agreement_archive import nodal
from tests.test_ring_gain_archive import (AXES, DOCS, FLOOR, MID, ORIGINS, PREFIX, ROOT, SIDES,
                                         number, table, up)
from tests.test_ring_outline_archive import OFFSETS, SIGN, ZERO, below, get, velocities
from tests.test_ring_parity_archive import MAPS, key
from tests.test_ring_remainder_archive import PARTS, SCALE, idx, matrices, position, single
from tests.test_ring_secant_archive import sign
from tests.test_ring_tangent_archive import NAMES, TERMS, coefficients, item, total

SITE = 'case width_mm'
SIDE = SITE+' side'
MOVE = SIDE+' position'
PAIR = SITE+' first second'
EDGE = SIDE+' first second'
PURPOSES = [('slope_', SIDE+' axis', 'normal', ('gap', 'residual')),
            ('', MOVE+' part', 'direct', ('error',))]


def data(name):
    return table(name, 394)


@cache
def group(name, fields, stage=394):
    out = defaultdict(list)
    for r in table(name, stage):
        out[idx(r, fields)].append(r)
    return out


def one(name, fields, k, stage=394):
    record, = group(name, fields, stage)[k]
    return record


@cache
def products(k, prefix):
    case, width, side, *rest = k
    w = (coefficients((case, side, *rest), prefix) if len(rest) == 1 else
         matrices((case, side, rest[0]), rest[1], prefix))
    v = velocities(case, width)
    # Calculate both moments of dl with the original velocity components.
    return (-SIGN[side]*sum(a*v[j][1] for j, (a, b) in w.items()),
             SIGN[side]*sum(b*v[j][0] for j, (a, b) in w.items()))


def linear(site, side, i, j):
    change = cost = F(0)
    for axis, a, b in zip(AXES, OFFSETS[i], OFFSETS[j], strict=True):
        k = *site, side, axis
        d = F(int(b)-int(a), 1000)
        change += 2*sum(products(k, 'w'))*d
        cost += abs(d)*F(one('slope_uncertainty', SIDE+' axis', k)['full_cost'])
    return change, cost


class Inputs(unittest.TestCase):
    def test_inputs(self):
        p = DOCS/'r394'
        for name, h in [('PLAN.md', '643892c7e7c836ff0aa80ccf58adf8d8181186e29dcbeb0252ca7d5ec3aed78a'),
                        ('inputs.sha256', '82ed44ca7276ffbed232c2d264119d4ad51c23ec93aa1267a680bfa771bd59a9')]:
            self.assertEqual(sha256((p/name).read_bytes()).hexdigest(), h)
        lines = [ln.split() for ln in (p/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(lines), len({k for h, k in lines})), (493, 493))
        for h, name in lines:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), h, name)

    def test_inventory(self):
        counts = dict(circles=336, geometry=12, slope_forward=2080, slope_changes=160,
                      slope_uncertainty=40, forward=8320, changes=640, uncertainty=160,
                      moves=80, sections=200, assignments=250, comparisons=3000,
                      summary=16, transitions=54)
        self.assertEqual({p.stem: len(data(p.stem)) for p in (DOCS/'r394').glob('*.csv')}, counts)
        self.assertEqual(sum(counts.values()), 15348)
        stages = set(product(['392', '393'],
            ['weights', 'radii', 'identities', 'refinements', 'moments', 'weight_costs']))
        for r in data('geometry'):
            stages.remove((r['stage'], r['table']))
            self.assertEqual(int(r['checked']), len(table(r['table'], int(r['stage']))))
        self.assertFalse(stages)

    def test_manufactured_fields(self):
        expected = [('smooth', w) for w in ('0.0', '0.1875', '0.46875', '0.5')]
        expected += [('swirl', '0.5'), ('kink_x', ''), ('kink_z', '')]
        cases = set(product(expected, ['1', '-1'], ['angular', 'spline'], '1234', ['slope', *PARTS]))
        for r in data('circles'):
            field, pos, part = r['field'], r['position'], r['part']
            cases.remove(((field, r['width_mm']), r['sign'], r['method'], pos, part))
            goal = float(r['expected'])*int(r['sign'])
            axis, _ = position((pos,))
            if field == 'smooth':
                base = dict(slope=pi*(2 if axis == 'x' else 1),
                            smooth=pi*(1.5 if axis == 'x' else 3.), jump=0.)
                self.assertEqual(goal, base[part])
            elif field == 'swirl':
                self.assertEqual(goal, -2*pi if part == 'smooth' else 0.)
                self.assertAlmostEqual(float(r['change'])*int(r['sign']), -4*pi*1e-6, places=10)
            elif field[-1] != axis:
                self.assertEqual(goal, 0.)
            elif part == 'slope':
                self.assertEqual(goal, -1/64)
            else:
                ref = single('circles', 'field sign method position part',
                             (field, '1', r['method'], pos, part))
                self.assertEqual(goal, float(ref['expected']))
            values = [float(r[a]) for a in ['tangent', 'normal', 'node', 'other']]
            err = max(abs(v-float(r['expected'])) for v in values)
            self.assertEqual(err, float(r['error']))
            self.assertLess(err, 1e-8)
            self.assertEqual(float(r['discrepancy']), abs(float(r['change'])-float(r['target'])))
            self.assertLess(float(r['discrepancy']), 1e-8)
        self.assertFalse(cases)


class Calculations(unittest.TestCase):
    def test_signed_endpoint_components(self):
        for prefix, fields, direct, terms in PURPOSES:
            count = Counter()
            for r in data(prefix+'forward'):
                k = idx(r, fields)
                o, n, c = r['origin'], r['setting'], r['component']
                count[k, o, n, c] += 1
                i = AXES.index(c)
                self.assertEqual(r['original'], AXES[1-i])
                if (o, n) in PREFIX:
                    self.assertEqual(F(r['product']), products(k, PREFIX[o, n])[i])
                principal = number(r, direct)
                self.assertEqual(number(r, terms[-1]), up(abs(F(r['product'])-principal)))
                self.assertLess(number(r, terms[-1]), 1e-8)
                self.assertEqual(number(r, 'difference'), up(abs(principal-number(r, 'tangent'))))
                self.assertLess(number(r, 'difference'), 1e-8)
                if prefix:
                    self.assertEqual(number(r, 'gap'), up(abs(principal-number(r, 'divergence'))))
                    self.assertLess(number(r, 'velocity_check'), 1e-8)
                if r['drift']:
                    self.assertLess(number(r, 'drift'), 1e-8)
            keys = {idx(r, fields) for r in data(prefix+'uncertainty')}
            self.assertEqual(count, Counter(product(keys, ORIGINS, NAMES, AXES)))

    def test_forward_budgets(self):
        for prefix, fields, direct, terms in PURPOSES:
            cols = fields+' component'
            for r in data(prefix+'changes'):
                k, o = idx(r, cols), r['origin']
                source = group(prefix+'forward', cols)[k]
                values = {(x['origin'], x['setting']): number(x, direct) for x in source}
                self.assertEqual(set(values), set(product(ORIGINS, NAMES)))
                self.assertEqual(number(r, 'floor'), FLOOR)
                for c, n in [*((a, f'{a}_{b}') for a, b in MID.items()),
                             ('independent', 'independent'), ('relabeled', 'relabeled')]:
                    self.assertEqual(number(r, c), up(abs(values[o, n]-values[o, 'fine'])))
                drift = [number(x, 'drift') for x in source if x['origin'] == o and x['drift']]
                self.assertEqual((len(drift), number(r, 'drift')), (2, up(max(drift))))
                self.assertEqual(number(r, 'subtotal'), total(r, TERMS))
                shift = up(abs(values['peak', 'fine']-values['line', 'fine']))
                self.assertEqual(number(r, 'shift'), shift)
                for field in terms:
                    self.assertEqual(number(r, field), max(number(x, field) for x in source))
                limit = max(number(x, 'subtotal') for x in group(prefix+'changes', cols)[k])
                self.assertEqual(number(r, 'cost'), up(shift+limit+number(r, 'node')))

    def test_full_costs(self):
        for prefix, fields, _, terms in PURPOSES:
            for r in data(prefix+'uncertainty'):
                k = idx(r, fields)
                self.assertEqual((F(r['x']), F(r['z'])), products(k, 'w'))
                geo = k[:1]+k[2:]
                previous = item('radii', geo) if prefix else single('radii', 'case side position part', geo)
                for field in ('norm', 'radius'):
                    self.assertEqual(r[field], previous[field])
                original = get('uncertainty', case=k[0], width_mm=k[1], side=k[2], **ZERO)
                for field in ('speed', 'node', 'velocity_error'):
                    self.assertEqual(r[field], original[field])
                speed, node, eps, rad = [number(r, a) for a in ('speed', 'node', 'velocity_error', 'radius')]
                self.assertEqual(number(r, 'weight_cost'), up(speed*rad))
                self.assertEqual(number(r, 'velocity_cost'), up(max(2*node, F(r['norm'])*eps)))
                self.assertEqual(number(r, 'cross_cost'), up(rad*eps))
                self.assertEqual(number(r, 'product_cost'), total(r, ['weight_cost', 'velocity_cost', 'cross_cost']))
                components = group(prefix+'changes', fields+' origin')[*k, 'peak']
                self.assertEqual(len(components), 2)
                for a in ('cost', *terms):
                    self.assertEqual(number(r, 'forward_cost' if a == 'cost' else a),
                                     up(sum(number(x, a) for x in components)))
                value = max(number(r, 'product_cost'), number(r, 'forward_cost'))
                charge = up(value+sum(number(r, a) for a in terms))
                self.assertEqual(number(r, 'total'), charge)
                source = group(prefix+'forward', fields)[k]
                extra = up(sum(max(number(w, 'difference') for w in source if w['component'] == c)
                               for c in AXES))
                self.assertEqual(number(r, 'tangent'), extra)
                factor = -2 if prefix else SCALE
                expected = factor*sum(products(k, 'w'))
                self.assertEqual(F(r['response' if prefix else 'value']), expected)
                self.assertEqual(F(r['cost']), abs(factor)*charge)
                self.assertEqual(F(r['full_cost']), abs(factor)*(charge+extra))

    def test_original_changes(self):
        for r in data('moves'):
            k = idx(r, MOVE)
            pos = int(k[3])
            y = nodal(*k[:3], pos)[1]-nodal(*k[:3], 0)[1]
            predicted = linear(k[:2], k[2], 0, pos)[0]
            actual = y-predicted
            parts = group('uncertainty', MOVE)[k]
            expected = SCALE*sum(sum(products((*k, p), 'w')) for p in PARTS)
            self.assertEqual((F(r['observed']), F(r['slope']), F(r['remainder']), F(r['analytic'])),
                             (y, predicted, actual, expected))
            diff = up(abs(expected-actual))
            self.assertEqual(number(r, 'mismatch'), diff)
            self.assertLess(diff, 1e-8)
            prior = single('radii', 'case side position part', (*k[:1], *k[2:], 'smooth'))
            self.assertEqual(r['agreement'], prior['agreement'])
            multiplier = number(parts[0], 'speed')+number(parts[0], 'velocity_error')
            identity = up(number(r, 'agreement')*multiplier)
            self.assertEqual(number(r, 'identity'), identity)
            self.assertEqual(F(r['extra']), SCALE*identity+diff)
            for field in ('cost', 'full_cost'):
                self.assertEqual(F(r[field]), sum(F(x[field]) for x in parts)+F(r['extra']))
            self.assertEqual(r['sign'], sign(actual, F(r['cost'])))


@cache
def pair_fields(k, i, j):
    result, budgets = {}, []
    for s, a, b in zip(SIDES, divmod(i, 5), divmod(j, 5), strict=True):
        n, c = nodal(*k, s, a)
        q, d = nodal(*k, s, b)
        common, error, cost = F(0), F(0), F(0)
        if a != b:
            edge = *k, s, str(min(a, b)), str(max(a, b))
            data_ = one('sections', EDGE, edge)
            ref = one('sections', EDGE+' quantity', (*edge, 'net'), 387)
            cost, error = F(data_['cost']), F(data_['net_cost'])
            common = F(ref['common'])*(1 if a < b else -1)
        result[s] = d-c
        result[s+'_cost'] = cost
        result[s+'_sign'] = sign(d-c, cost)
        budgets.append((q-n, error, common))
    result['fixed'] = sum(result[s+'_sign'] == 'fixed' for s in SIDES)
    result['resolved'] = sum(result[s+'_sign'] in ('positive', 'negative') for s in SIDES)
    return result, budgets


class Comparisons(unittest.TestCase):
    def test_section_edges(self):
        remaining = set(product(MAPS, SIDES, combinations(range(5), 2)))
        for r in data('sections'):
            k, side = key(r), r['side']
            i, j = int(r['first']), int(r['second'])
            remaining.remove((k, side, (i, j)))
            n, a = nodal(*k, side, i)
            m, b = nodal(*k, side, j)
            d = b-a
            self.assertEqual((F(r['net']), F(r['observed'])), (m-n, d))
            v, e = linear(k, side, i, j)
            self.assertEqual((F(r['local']), F(r['local_cost']), r['local_sign']), (v, e, sign(v, e)))
            for field in (*PARTS, 'remainder'):
                comp = []
                for pos, mult in ((i, -1), (j, 1)):
                    if pos:
                        name = *k, side, str(pos)
                        if field == 'remainder':
                            source = one('moves', MOVE, name)
                            x = F(source[field])
                        else:
                            source = one('uncertainty', MOVE+' part', (*name, field))
                            x = F(source['value'])
                        comp.append((mult*x, F(source['full_cost'])))
                value, err = [sum(w) for w in zip(*comp, strict=True)]
                self.assertEqual((F(r[field]), F(r[field+'_cost']), r[field+'_sign']),
                                 (value, err, sign(value, err)))
            self.assertEqual(v+F(r['remainder']), d)
            self.assertEqual(F(r['extra']), F(r['remainder_cost'])-sum(F(r[p+'_cost']) for p in PARTS))
            self.assertGreaterEqual(F(r['extra']), abs(sum(F(r[p]) for p in PARTS)-F(r['remainder'])))
            self.assertEqual(float(r['ppm']), float(abs(d)*10**6/1800))
            edge = idx(r, EDGE)
            old, net = [one('sections', EDGE+' quantity', (*edge, field), 387) for field in ('loop', 'net')]
            self.assertEqual(F(r['residual']), number(old, 'extra'))
            self.assertEqual(F(r['net_residual']), number(net, 'extra'))
            self.assertEqual(F(r['net_cost']), F(one('sections', EDGE, edge, 393)['combined_cost'])
                             +number(net, 'extra'))
            cost = e+F(r['remainder_cost'])+number(old, 'extra')
            self.assertEqual((F(r['cost']), r['sign']), (cost, sign(d, cost)))
            self.assertEqual(number(r, 'gap'), below(abs(d)-4*cost))
            self.assertEqual((number(r, 'low'), number(r, 'high')), (below(d-4*cost), up(d+4*cost)))
            for model in ('paired', 'separate', 'direct'):
                source = one('sections', EDGE+' quantity', (*edge, 'loop'), 389) if i and model == 'direct' else old
                prev = number(source, model if model in source else 'paired')
                self.assertEqual((F(r[model]), r[model+'_sign']), (prev, sign(d, prev)))
        self.assertFalse(remaining)

    def check_loop(self, row, i, j):
        expected, flow = pair_fields(key(row), i, j)
        for field, v in expected.items():
            self.assertEqual(row[field] if isinstance(v, str) else F(row[field]), v)
        return flow

    def test_original_assignments(self):
        remaining = set(product(MAPS, range(25)))
        for r in data('assignments'):
            j = int(r['index'])
            remaining.remove((key(r), j))
            self.check_loop(r, 0, j)
            for m, field, old in [('paired', 'decision', 'previous'), ('separate', 'separate_decision', 'separate')]:
                s = one('assignments', SITE+' index model', (*key(r), r['index'], m), 387)
                self.assertEqual((r[field], r[old], r['pct']), (s['decision'], s['resolved_from_original'], s['pct']))
        self.assertFalse(remaining)

    def test_full_pairs_and_prior_decisions(self):
        remaining = set(product(MAPS, combinations(range(25), 2)))
        for r in data('comparisons'):
            i, j = int(r['first']), int(r['second'])
            remaining.remove((key(r), (i, j)))
            (f, ef, _), (b, eb, _) = self.check_loop(r, i, j)
            self.assertEqual((F(r['change']), F(r['change_cost'])), (b-f, ef+eb))
            self.assertGreaterEqual(ef+eb, F(one('comparisons', PAIR, idx(r, PAIR), 393)['combined_cost']))
            for m in ('paired', 'separate', 'direct'):
                if m == 'direct':
                    a = b = one('comparisons', PAIR, idx(r, PAIR), 389)
                else:
                    a, b = [one('comparisons', PAIR+' model', (*idx(r, PAIR), m), stage)
                            for stage in (387, 388)]
                self.assertEqual((r[m+'_resolved'], r[m+'_points'], r[m+'_band']),
                                 (a['resolved'], a['two_points'], b['band' if m == 'direct' else 'decision']))
                column = 'separate_outcomes' if m == 'separate' else 'outcomes'
                self.assertEqual(r[column], a['outcomes'])
                label = 'separate_decision' if m == 'separate' else 'decision'
                a, b = [one('assignments', SITE+' index', (*key(r), r[z]))[label] for z in ('first', 'second')]
                self.assertEqual(Counter(r[column].split('_')), Counter((a, b)))
            self.assertFalse(r['outcomes'] == 'pass_pass' and
                             (r['two_points'] == 'above' or r['band'] == 'incompatible'))
        self.assertFalse(remaining)

    def test_calibration_and_48000_corners(self):
        checked = 0
        for r in data('comparisons'):
            k = key(r)
            s = one('scales', SITE, k, 387)
            (f, ef, cf), (b, eb, cb) = pair_fields(k, int(r['first']), int(r['second']))[1]
            section = up(ef+eb)
            self.assertEqual(number(r, 'section_cost'), section)
            def scaled(field, center):
                lo, hi = number(s, 'low_'+field), number(s, 'high_'+field)
                charge = up(section*max(abs(lo), abs(hi)))
                conversion = up(max(center-lo, hi-center)*(abs(f)+abs(b)))
                diff = up(abs(center*(f-b-cf+cb)))
                if field == 'scale':
                    self.assertEqual((number(r, 'scale_cost'), number(r, 'common_residual')), (conversion, diff))
                return up(charge+conversion+diff), (lo, hi)
            scale, factor = F(s['scale']), number(s, 'factor')
            pct_cost, scales = scaled('scale', scale)
            e, factors = scaled('factor', factor)
            y, p = factor*(b-f), scale*(f-b)
            self.assertEqual((F(r['delta_slowing']), F(r['slowing_cost']), F(r['delta_pct']), F(r['pct_cost'])),
                             (y, e, p, pct_cost))
            lo, hi = abs(p)-4*pct_cost, abs(p)+4*pct_cost
            self.assertEqual((number(r, 'strict_low_abs'), number(r, 'strict_high_abs')),
                             (max(0, below(lo)), up(hi)))
            self.assertEqual(r['two_points'], 'above' if lo > 2 else 'below' if hi < 2 else 'unresolved')
            for tx, tz, a, u in product([-1, 1], [-1, 1], factors, scales):
                contrast = b+tz*eb-f-tx*ef
                self.assertLessEqual(abs(a*contrast-y), e)
                self.assertLessEqual(abs(-u*contrast-p), pct_cost)
                checked += 1
        self.assertEqual(checked, 48000)

    def test_ratio_and_12000_corners(self):
        checked = 0
        for r in data('comparisons'):
            a, b = [one('readings', SITE+' index', (*key(r), r[k]), 388) for k in ('first', 'second')]
            x, y = F(a['value']), F(b['value'])
            ds, dt = F(a['radius'])+F(b['radius']), F(r['change_cost'])
            self.assertEqual(F(r['sum_cost']), ds)
            self.assertEqual(F(r['margin_cost']), ds+100*dt)
            self.assertEqual(F(r['change']), y-x)
            self.assertEqual(float(r['percent']), float(100*abs(y-x)/(x+y)))
            low, high = 100, 0
            for i, j in product((-4, 4), repeat=2):
                total_, change = x+y+i*ds, y-x+j*dt
                a, b = sorted(((total_-change)/2, (total_+change)/2))
                self.assertGreater(a, 0)
                p = 100*(1-a/b)/(1+a/b)
                self.assertEqual(p > 1, b/101 > a/99)
                low = min(low, p)
                high = max(high, p)
                checked += 1
            if abs(y-x) <= 4*dt:
                low = 0
            self.assertEqual((number(r, 'low_percent'), number(r, 'high_percent')), (below(low), up(high)))
            self.assertEqual(r['band'], 'incompatible' if low > 1 else 'compatible' if high < 1 else 'open')
        self.assertEqual(checked, 12000)

    def test_transitions_and_summary(self):
        for r in data('summary')+data('transitions'):
            name = r['group']
            rows = data('assignments' if name == 'original' else 'comparisons')
            old = 'previous' if name == 'original' else r.get('model', 'direct')+'_resolved'
            if name != 'comparisons':
                rows = [a for a in rows if a['decision' if name == 'original' else name] == r['label']]
            if 'model' in r:
                prev = r['model']+('_band' if name == 'band' else '_points')
                rows = [a for a in rows if a[prev] == r['previous']]
            self.assertEqual(int(r['total']), len(rows))
            for field, prefix in ((old, 'old_'), ('resolved', '')):
                totals = Counter(int(a[field]) for a in rows)
                self.assertEqual([int(r[prefix+v]) for v in ('neither', 'one', 'both')], [totals[i] for i in range(3)])
            self.assertEqual(int(r['gained']), sum(a[old] == '0' and a['resolved'] != '0' for a in rows))
            self.assertEqual(int(r['lost']), sum(a[old] != '0' and a['resolved'] == '0' for a in rows))
            self.assertEqual(int(r['maps_neither']), len({key(a) for a in rows if a['resolved'] == '0'}))
