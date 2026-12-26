"""R389. Independent recovery of direct charges and decisions from the archived nodes."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from math import pi
import unittest

from tests.test_ring_agreement_archive import by_ratio, classify, nodal, pair
from tests.test_ring_gain_archive import (DOCS, FLOOR, MID, ROOT, SIDES, address, key, number,
                                          one, site, table, up)
from tests.test_ring_loop_archive import lookup as around
from tests.test_ring_outline_archive import (LIMIT, OFFSETS, SIGN, below, cost, get, velocities,
                                            weights)
from tests.test_ring_retrace_archive import edge, lookup, offset


def data(name):
    return table(name, 389)


@lru_cache(None)
def groups(name, fields):
    result = defaultdict(list)
    for row in data(name):
        result[tuple(row[k] for k in fields)].append(row)
    return result


def matches(name, **where):
    return groups(name, tuple(where))[tuple(where.values())]


def fetch(name, **where):
    r, = matches(name, **where)
    return r


def positions(r):
    return {k: r[k] for k in ('first', 'second')}


def spec(r):
    return dict(case=r['case'], side=r['side'], **positions(r))


@lru_cache(None)
def coefficients(case, side, first, second):
    rows = matches('weights', case=case, side=side, first=first, second=second)
    q = {address(r): (number(r, 'qx'), number(r, 'qz')) for r in rows}
    if len(q) != len(rows):
        raise ValueError('duplicate secant weight')
    return q


def charge(r, s, k):
    """Return signed difference and direct uncertainty for any two assigned positions."""
    row = dict(**r, model='paired')
    value, common, prior, _ = edge(row, s, k)
    axis = SIDES.index(s)
    a, b = sorted(divmod(int(r[v]), 5)[axis] for v in ('first', 'second'))
    if a and b > a:
        record = fetch('sections', **site(r), side=s, quantity=k, first=str(a), second=str(b))
        return value, common, number(record, 'direct'), True
    return value, common, prior, False


def sign(value, e):
    if not e:
        if value:
            raise ValueError('nonzero identity')
        return 'fixed'
    return 'positive' if value > 4*e else 'negative' if value < -4*e else 'unresolved'


class Geometry(unittest.TestCase):
    def test_plan_and_inputs(self):
        root = DOCS/'r389'
        for p, h in [('PLAN.md', '04977efc3519d8974a434a9106045c00703f4926d121ff207bc21bf6c3ef091d'),
                     ('inputs.sha256', '88cc44ea8cd4284c79fbaac376bf1266d8fbefce9b39d4f4e3e9e5fd8fbec422')]:
            self.assertEqual(sha256((root/p).read_bytes()).hexdigest(), h)
        rows = [line.split() for line in (root/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows), len({p for h, p in rows})), (367, 367))
        for h, p in rows:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(), h, p)

    def test_complete_geometry(self):
        for f, count in [('circles', 192), ('radii', 48), ('weights', 5412), ('identities', 1248),
                         ('refinements', 1248), ('weight_costs', 96), ('moments', 288),
                         ('sections', 240), ('comparisons', 3000), ('summary', 18)]:
            self.assertEqual(len(data(f)), count)
        for name, s in product(('lower', 'upper', 'narrow', 'wide'), SIDES):
            pairs = {(int(r['first']), int(r['second'])) for r in matches('radii', case=name, side=s)}
            self.assertEqual(pairs, set(combinations(range(1, 5), 2)))

    def test_analytic_controls(self):
        for r in data('circles'):
            x, z = (int(v) for v in OFFSETS[int(r['first'])])
            a, b = (int(v) for v in OFFSETS[int(r['second'])])
            # On the unit offset cross, squared distances agree exactly.
            if r['field'] == 'mixed':
                net = (2*(a-x)-4*(b-z))*pi/1000
                loop = (4*(a-x)+2*(b-z)+.003*(b*b-z*z))*pi*int(r['sign'])/1000
            else:
                net = loop = 0.
            for k, v in [('net', net), ('loop', loop)]:
                self.assertAlmostEqual(float(r[k]), v, places=14)
                self.assertLess(abs(float(F(r[k+'_value']))-v), 1e-8)
                self.assertEqual(number(r, k+'_error'), up(abs(F(r[k+'_value'])-number(r, k))))
            self.assertLess(max(number(r, k) for k in ('reverse', 'separate')), LIMIT)

    def test_each_nodal_secant(self):
        for r in data('radii'):
            q = coefficients(**spec(r))
            a, b = [weights(r['case'], r['side'], **offset(r[k])) for k in ('first', 'second')]
            self.assertEqual(a.keys(), q.keys())
            self.assertEqual(b.keys(), q.keys())
            first, second = [OFFSETS[int(r[k])] for k in ('first', 'second')]
            dx, dz = [F(int(y)-int(x), 500) for x, y in zip(first, second, strict=True)]
            t = abs(dx)+abs(dz)
            self.assertEqual((dx, dz, t), (F(r['dx_cells']), F(r['dz_cells']), F(r['step'])))
            self.assertEqual(t, F(1, 250))
            self.assertEqual(sum(abs(x) for v in q.values() for x in v), F(r['norm']))
            changes = {(k, c): b[k][c]-a[k][c] for k in q for c in range(2)}
            self.assertEqual(sum(map(abs, changes.values())), F(r['delta_norm']))
            err = sum(abs(w-t*q[k][c]) for (k, c), w in changes.items())
            self.assertEqual(up(err), number(r, 'coefficient_error'))
            self.assertLess(err, LIMIT)

    def test_all_refinements(self):
        for r in data('weight_costs'):
            info = dict(**spec(r), origin=r['origin'])
            trials = {v['setting']: v for v in matches('refinements', **info)}
            self.assertEqual(len(trials), 13)
            for k, n in [*MID.items(), ('independent', None), ('relabeled', None)]:
                name = f'{k}_{n}' if n else k
                self.assertEqual(number(r, k), number(trials[name], 'change_mm'))
                self.assertLess(number(r, k), FLOOR)
            self.assertEqual(number(r, 'floor'), FLOOR)
            moments = matches('moments', **info)
            self.assertEqual(len(moments), 3)
            self.assertEqual(number(r, 'drift'), max(number(t, 'drift') for t in moments))
            for t in moments:
                self.assertEqual(number(t, 'target_mm2'), 0)
                self.assertLess(max(number(t, k) for k in ('drift', 'affine')), LIMIT)
            self.assertEqual(number(r, 'subtotal'),
                             cost(r, 'floor source radial angular digits gauss independent relabeled drift'))
            self.assertLess(number(r, 'shift'), FLOOR)
            self.assertEqual(number(r, 'total'), up(number(r, 'shift')+max(
                number(x, 'subtotal') for x in matches('weight_costs', **spec(r)))))
            if r['origin'] == 'peak':
                self.assertEqual(number(trials['fine'], 'norm_mm'), up(F(fetch('radii', **spec(r))['norm'])))

    def test_full_weight_floors_and_residuals(self):
        for r in data('radii'):
            for k in ('first', 'second'):
                w = get('weight_costs', case=r['case'], side=r['side'], **offset(r[k]),
                        form='absolute', origin='peak')
                self.assertEqual(number(w, 'total'), number(r, k+'_radius'))
            self.assertEqual(cost(r, 'first_radius second_radius'), number(r, 'floor_sum'))
            self.assertGreaterEqual(number(r, 'floor_sum'), 2*FLOOR)
            refined = fetch('weight_costs', **spec(r), origin='peak')
            self.assertEqual(number(r, 'refined'), number(refined, 'total'))
            checks = matches('identities', **spec(r))
            self.assertEqual(len(checks), 26)
            for k, source in [('shared', 'shared'), ('native', 'separate'), ('reversal', 'reverse')]:
                self.assertEqual(number(r, k), max(number(t, source) for t in checks))
            for k in ('shared', 'reverse', 'residual'):
                self.assertLess(max(number(t, k) for t in checks), LIMIT)
            charge = max(number(r, 'floor_sum'), number(r, 'refined'))
            self.assertEqual(number(r, 'radius'),
                             up(charge+sum(number(r, k) for k in ('shared', 'native', 'reversal'))))


class Charges(unittest.TestCase):
    def test_both_exact_products(self):
        for r in data('sections'):
            s = r['side']
            v = velocities(**site(r))
            w = coefficients(**spec(r))
            x = sum(a*v[k][0]+b*v[k][1] for k, (a, b) in w.items())
            y = SIGN[s]*sum(b*v[k][0]-a*v[k][1] for k, (a, b) in w.items())
            idx = int(r['quantity'] == 'loop')
            exact = (x, y)[idx]/250
            first, second = [nodal(r['case'], r['width_mm'], s, int(r[k]))[idx]
                             for k in ('first', 'second')]
            self.assertEqual(exact, F(r['secant']))
            self.assertEqual(second-first, F(r['delta']))
            self.assertEqual(up(abs(second-first-exact)), number(r, 'error'))
            self.assertLess(number(r, 'error'), LIMIT)

    def test_product_terms(self):
        for r in data('sections'):
            row = fetch('radii', **spec(r))
            w, e = F(row['norm']), number(row, 'radius')
            v = velocities(**site(r))
            speed = max(abs(x) for k in coefficients(**spec(r)) for x in v[k])
            node = number(one('direct_nodes', 375, **key(r)), 'full_charge')
            raw = one('nodes', 380, **key(r))
            eta = cost(raw, 'last refinement primitive projected remainder full_reindex')
            self.assertEqual((speed, node, eta), tuple(number(r, k) for k in
                             ('speed', 'node', 'velocity_error')))
            terms = up(speed*e), up(max(w*eta, 2*node)), up(eta*e)
            self.assertEqual(terms, tuple(number(r, k) for k in ('weight_cost', 'velocity_cost',
                                                                  'cross_cost')))
            self.assertEqual(number(r, 'product_cost'), up(sum(terms)))
            self.assertEqual(number(r, 'charge'), up(up(sum(terms))/250))

    def test_full_direct_charges(self):
        for r in data('sections'):
            for k in ('first', 'second'):
                criteria = dict(**key(r), **offset(r[k]))
                if r['quantity'] == 'net':
                    u = number(get('uncertainty', **criteria), 'forward_cost')
                else:
                    u = number(around('uncertainty', **criteria), 'forward')
                self.assertEqual(number(r, k+'_forward'), u)
            old = lookup('sections', **key(r), **positions(r), quantity=r['quantity'])
            for k in ('delta', 'paired', 'separate', 'extra'):
                self.assertEqual(r[k], old[k])
            self.assertEqual(number(r, 'extra'),
                             cost(old, 'divided_error direct_error common_error reverse_error closure_error'))
            e = cost(r, 'first_forward second_forward charge node node error extra')
            self.assertEqual(e, number(r, 'direct'))
            self.assertLess(e, number(r, 'paired'))
            self.assertLess(number(r, 'paired'), number(r, 'separate'))
            self.assertEqual(r['sign'], sign(F(r['delta']), e))
            self.assertEqual(r['previous'], old['paired_sign'])

    def test_new_resolutions(self):
        loops = [r for r in data('sections') if r['quantity'] == 'loop']
        self.assertEqual(len(loops), 120)
        self.assertEqual(sum(r['previous'] == 'unresolved' for r in loops), 86)
        self.assertEqual(sum(r['sign'] == 'unresolved' for r in loops), 65)
        self.assertTrue(all(r['previous'] in (r['sign'], 'unresolved') for r in loops))
        self.assertTrue(all(r['previous'] == r['sign'] != 'unresolved' for r in data('sections')
                            if r['quantity'] == 'net'))


class Decisions(unittest.TestCase):
    def test_all_historical_pairs(self):
        keys = ('case', 'width_mm', 'first', 'second')
        pairs = [tuple(r[k] for k in keys) for r in data('comparisons')]
        self.assertEqual(len(set(pairs)), 3000)
        for old, new in zip((r for r in table('comparisons', 388) if r['model'] == 'paired'),
                            data('comparisons'), strict=True):
            self.assertTrue(all(old[k] == new[k] for k in (*keys, 'outcomes', 'percent')))
            self.assertEqual(old['decision'], new['old_band'])
            self.assertEqual(old['two_points'], new['old_points'])
            self.assertEqual(old['resolved'], new['old_resolved'])
            self.assertEqual(new['old_band'], new['band'])
            self.assertEqual(new['old_points'], new['two_points'])

    def test_signs_and_identity(self):
        for r in data('comparisons'):
            direct = []
            directions = []
            for s in SIDES:
                v, _, e, fresh = charge(r, s, 'loop')
                direct.append(fresh)
                directions.append(sign(v, e))
                self.assertEqual(r[s+'_sign'], directions[-1])
            self.assertEqual(sum(direct), int(r['direct_edges']))
            self.assertEqual(int(r['resolved']), sum(v in ('negative', 'positive') for v in directions))
            self.assertGreaterEqual(int(r['resolved']), int(r['old_resolved']))
        self.assertEqual(Counter(r['direct_edges'] for r in data('comparisons')),
                         {'0': 720, '1': 1560, '2': 720})

    def test_calibrated_uncertainties(self):
        for r in data('comparisons'):
            scale = lookup('scales', **site(r))
            x, a, e, _ = charge(r, 'facing', 'net')
            y, b, f, _ = charge(r, 'far', 'net')
            for label, v, result in [('factor', number(scale, 'factor'), 'slowing'),
                                     ('scale', F(scale['scale']), 'pct')]:
                lo, hi = number(scale, 'low_'+label), number(scale, 'high_'+label)
                sections = up(max(abs(lo), abs(hi))*up(e+f))
                change = up(max(hi-v, v-lo)*(abs(x)+abs(y)))
                residual = up(abs(v*(x-y-a+b)))
                radius = up(sections+change+residual)
                self.assertEqual(number(r, result+'_cost'), radius)
                factor = -v if result == 'slowing' else v
                self.assertEqual(float(r['delta_'+result]), float(factor*(x-y)))
            d = abs(v*(x-y))
            self.assertEqual(number(r, 'strict_low_abs'), max(0, below(d-4*radius)))
            self.assertEqual(number(r, 'strict_high_abs'), up(d+4*radius))
            label = 'above' if d-2 > 4*radius else 'below' if 2-d > 4*radius else 'unresolved'
            self.assertEqual(r['two_points'], label)

    def test_reference_corners(self):
        count = 0
        for r in data('comparisons'):
            scale = lookup('scales', **site(r))
            x, _, e, _ = charge(r, 'facing', 'net')
            y, _, f, _ = charge(r, 'far', 'net')
            for a, b, k in product((-1, 1), (-1, 1), ('low_factor', 'high_factor')):
                v = -number(scale, k)*(x-y+a*e-b*f)
                self.assertLessEqual(abs(v+number(scale, 'factor')*(x-y)), number(r, 'slowing_cost'))
                for t in ('low_effect', 'high_effect'):
                    p = -100*v/number(scale, t)
                    self.assertLessEqual(abs(p-F(scale['scale'])*(x-y)), number(r, 'pct_cost'))
                    count += 1
        self.assertEqual(count, 48000)

    def test_unscaled_corners(self):
        count = 0
        for r in data('comparisons'):
            first, second = pair(r)
            a, b = F(first['value']), F(second['value'])
            d = b-a
            e = sum(charge(r, s, 'net')[2] for s in SIDES)
            f = F(first['radius'])+F(second['radius'])
            self.assertEqual(F(r['margin_cost']), 100*e+f)
            ps = []
            for i, j in product((-4, 4), repeat=2):
                x, y = sorted((a+(i*f-j*e)/2, b+(i*f+j*e)/2))
                self.assertGreater(x, 0)
                ps.append(by_ratio(y, x))
                self.assertEqual(99*y > 101*x, ps[-1] > 1)
                count += 1
            if abs(d) <= 4*e:
                ps.append(F(0))
            self.assertEqual(number(r, 'low_percent'), below(min(ps)))
            self.assertEqual(number(r, 'high_percent'), up(max(ps)))
            self.assertEqual(r['band'], classify(min(ps), max(ps)))
        self.assertEqual(count, 12000)

    def test_transitions(self):
        for s in data('summary'):
            key1 = 'old_points' if s['test'] == 'two_points' else 'old_band'
            g = [r for r in data('comparisons') if r[key1] == s['previous'] and r[s['test']] == s['direct']]
            self.assertEqual(len(g), int(s['total']))
            for p in ('old_', ''):
                for i, k in enumerate(('neither', 'one', 'both')):
                    self.assertEqual(int(s[p+k]), sum(r[p+'resolved'] == str(i) for r in g))
            quiet = [r for r in g if r['resolved'] == '0']
            self.assertEqual(int(s['maps_neither']), len({(r['case'], r['width_mm']) for r in quiet}))
            self.assertEqual(int(s['pass_fail_neither']), sum(r['outcomes'] == 'pass_fail' for r in quiet))

    def test_incompatible_cases(self):
        cases = [r for r in data('comparisons') if r['band'] == 'incompatible']
        quiet = [r for r in cases if r['resolved'] == '0']
        self.assertEqual(len(cases), 145)
        self.assertEqual(sum(r['old_resolved'] == '0' for r in cases), 87)
        self.assertEqual(len(quiet), 30)
        self.assertEqual(Counter(r['case'] for r in quiet), {'lower': 9, 'narrow': 21})
        self.assertEqual(sum(r['two_points'] == 'above' for r in quiet), 28)
        self.assertTrue(all(r['outcomes'] == 'pass_fail' for r in cases))
