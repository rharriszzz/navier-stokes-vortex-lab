"""Reconstruct the R387 comparisons from signed records using the standard library."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from math import pi
import unittest

from tests.test_ring_gain_archive import (DOCS, METHODS, ORIGINS, ROOT, SIDES, key, number,
                                          one, site, table, up)
from tests.test_ring_loop_archive import lookup as loop_row
from tests.test_ring_outline_archive import (LIMIT, OFFSETS, SIGN, below, get, velocities,
                                            weights)
from tests.test_ring_pairs_archive import MODELS, pair

CROSSINGS = tuple(combinations(range(5), 2))


def data(name):
    return table(name, 387)


@lru_cache(None)
def index(name, fields):
    result = {tuple(r[k] for k in fields): r for r in data(name)}
    if len(result) != len(data(name)):
        raise ValueError('duplicate key')
    return result


def lookup(name, **where):
    return index(name, tuple(where))[tuple(where.values())]


def offset(i):
    x, z = OFFSETS[int(i)]
    return dict(dx_um=x, dz_um=z)


def assign(r, role):
    return lookup('assignments', **site(r), model=r['model'], index=r[role])


def edge(r, side, kind):
    i, j = [assign(r, k)[side] for k in ('first', 'second')]
    if i == j:
        return F(0), F(0), F(0), 'fixed'
    a, b = sorted((i, j))
    rec = lookup('sections', **site(r), side=side, first=a, second=b, quantity=kind)
    s = 1 if i < j else -1
    x, y, radius = s*F(rec['delta']), s*F(rec['common']), number(rec, r['model'])
    return x, y, radius, 'positive' if x > 4*radius else 'negative' if x < -4*radius else 'unresolved'


@lru_cache(None)
def forward():
    result = {}
    for r in table('forward', 385):
        if r['setting'] in METHODS:
            for s, d in zip(SIDES, pair(r), strict=True):
                k = r['case'], r['width_mm'], s, d, r['origin'], r['setting']
                v = number(r, s)
                if result.setdefault(k, v) != v:
                    raise ValueError('changed forward value')
    return result


def endpoints(r, i):
    keys = dict(**key(r), **offset(i), origin=r['origin'], method=r['method'])
    old = get('integrals', **keys)
    if r['quantity'] == 'loop':
        return F(old['exact_loop']), number(loop_row('products', **keys), 'direct')
    address = r['case'], r['width_mm'], r['side'], OFFSETS[int(i)], r['origin'], r['method']
    return F(old['x'])+F(old['z']), forward()[address]


def reads(r):
    return {k: r[k] for k in ('case', 'width_mm', 'side', 'quantity', 'origin', 'method')}


class Controls(unittest.TestCase):
    def test_frozen_inputs_and_plan(self):
        p = DOCS/'r387'
        for name, h in [('inputs.sha256', 'fc5c5582a581ad759ac1cfb34256fb3f65b757cd15d743318f337aa21c0d9d2b'),
                        ('PLAN.md', 'c59c04a82967c0f7abed9ac22c6bf30dcbfdc42572891f52ceecdf47b886e78c')]:
            self.assertEqual(sha256((p/name).read_bytes()).hexdigest(), h)
        rows = [r.split() for r in (p/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows), len({f for h, f in rows})), (328, 328))
        for h, name in rows:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), h, name)

    def test_inventory_and_order(self):
        sizes = dict(assignments=500, projections=1600, triangles=1600, sections=400,
                     scales=10, comparisons=6000, summary=12, circles=320)
        self.assertEqual({p.stem: len(data(p.stem)) for p in (DOCS/'r387').glob('*.csv')}, sizes)
        self.assertEqual(sum(sizes.values()), 10442)
        obs = table('direct_observations', 375)
        self.assertEqual([site(r) for r in data('scales')], [site(r) for r in obs])
        keys = ('case', 'width_mm', 'first', 'second', 'model')
        expected = [(r['case'], r['width_mm'], str(i), str(j), m) for r in obs
                    for i, j in combinations(range(25), 2) for m in MODELS]
        self.assertEqual(list(index('comparisons', keys)), expected)

    def test_assignments_preserve_both_verdicts_at_both_endpoints(self):
        for r, old, ref in zip(data('assignments'), table('summary', 385), table('pairs', 386),
                               strict=True):
            f, g = divmod(int(r['index']), 5)
            self.assertEqual((r['facing'], r['far']), (str(f), str(g)))
            self.assertEqual(pair(r), (OFFSETS[f], OFFSETS[g]))
            self.assertEqual(pair(r), pair(old))
            for k in ('case', 'width_mm', 'model', 'decision', 'pct'):
                self.assertEqual((old[k], ref[k]), (r[k], r[k]))
            self.assertEqual(r['resolved_from_original'], ref['resolved'])
            self.assertEqual(number(r, 'slowing'), -number(old, 'estimate'))

    def test_both_circle_fields(self):
        def values(pos, field, sign):
            x, z = [int(i)/1000 for i in OFFSETS[int(pos)]]
            if field == 'radial':
                return 0, -4*pi*sign*(x*x+z*z)
            return (pi*(2*x+3*x*x-4*z+3*z*z), pi*sign*(4*x+3*x*x+2*z+6*z*z))
        for r in data('circles'):
            a, b = [values(r[k], r['field'], int(r['sign'])) for k in ('first', 'second')]
            for k, x, y in zip(('net', 'loop'), a, b, strict=True):
                self.assertAlmostEqual(float(r[k]), y-x, places=14)
                self.assertLess(number(r, k+'_error'), LIMIT)

    def test_common_native_and_projected_differences(self):
        self.assertEqual(len(forward()), 400)
        for r in data('projections'):
            orig, a = endpoints(r, r['first'])
            now, b = endpoints(r, r['second'])
            self.assertEqual(F(r['value']), now-orig)
            self.assertEqual(float(r['direct']), float(b-a))
            self.assertLess(abs(now-orig-(b-a)), LIMIT)
            self.assertLess(abs(now-orig-number(r, 'common')), LIMIT)
            self.assertLess(abs(now-orig+number(r, 'reverse')), LIMIT)
            for name in ('matched_error', 'drift', 'relabeled'):
                self.assertLess(number(r, name), LIMIT)

    def test_all_three_position_closures(self):
        for r in data('triangles'):
            i, j, h = r['i'], r['j'], r['h']
            self.assertTrue(i < j < h)
            a, b, c = [lookup('projections', **reads(r), first=p, second=q)
                       for p, q in ((i, j), (j, h), (i, h))]
            self.assertEqual(F(a['value'])+F(b['value']), F(c['value']))
            self.assertEqual(F(r['product']), 0)
            self.assertEqual(F(r['direct']), 0)
            gap = number(a, 'common')+number(b, 'common')-number(c, 'common')
            self.assertEqual(up(abs(gap)), number(r, 'common_error'))
            self.assertLess(abs(gap), LIMIT)

    def test_norms_and_products_at_common_addresses(self):
        for r in data('sections'):
            v = velocities(**site(r))
            a, b = (weights(r['case'], r['side'], **offset(r[k])) for k in ('first', 'second'))
            self.assertEqual(a.keys(), b.keys())
            t, u = (F(sum(map(int, OFFSETS[int(r[k])])), 500) for k in ('first', 'second'))
            gap = actual = divided = F(0)
            for p in a:
                x, z = v[p]
                if r['quantity'] == 'loop':
                    s = SIGN[r['side']]
                    x, z = -s*z, s*x
                for axis, component in enumerate((x, z)):
                    delta = b[p][axis]-a[p][axis]
                    q = u*b[p][axis+2]-t*a[p][axis+2]
                    actual += delta*component
                    divided += q*component
                    gap += abs(delta-q)
            self.assertEqual((F(r['delta']), F(r['divided'])), (actual, divided))
            self.assertEqual(up(gap), number(r, 'weight_error'))
            self.assertEqual(up(abs(divided-actual)), number(r, 'divided_error'))
            self.assertLess(max(gap, abs(divided-actual)), LIMIT)


class Costs(unittest.TestCase):
    def test_all_new_residuals_charged(self):
        closure = defaultdict(F)
        for row in data('triangles'):
            for i, j in combinations((row['i'], row['j'], row['h']), 2):
                p = (*key(row).values(), row['quantity'], i, j)
                closure[p] = max(closure[p], number(row, 'common_error'))
        for r in data('sections'):
            fields = ('direct_error', 'common_error', 'reverse_error')
            errors = defaultdict(F)
            for o, m in product(ORIGINS, METHODS):
                item = lookup('projections', **key(r), first=r['first'], second=r['second'],
                              origin=o, method=m, quantity=r['quantity'])
                x, y = (endpoints(item, r[k])[1] for k in ('first', 'second'))
                v, common = F(item['value']), number(item, 'common')
                for name, e in zip(fields, (y-x-v, common-v, common+number(item, 'reverse')), strict=True):
                    errors[name] = max(errors[name], up(abs(e)))
                if o == 'peak' and m == 'fine':
                    self.assertEqual(F(r['common']), common)
            errors['closure_error'] = closure[*key(r).values(), r['quantity'], r['first'], r['second']]
            for k, expected in errors.items():
                self.assertEqual(number(r, k), expected)
            self.assertEqual(number(r, 'extra'), up(sum(errors.values())+number(r, 'divided_error')))

    def test_original_loop_and_net_charges(self):
        for r in data('sections'):
            net = r['quantity'] == 'net'
            source = get if net else loop_row
            a, b = [source('uncertainty', **key(r), **offset(r[k])) for k in ('first', 'second')]
            for model, name in [('paired', 'paired_cost' if net else 'paired'), ('separate', 'endpoint')]:
                cost = up(number(a, name)+number(b, name)+number(r, 'extra'))
                self.assertEqual(cost, number(r, model))
                v = F(r['delta'])
                state = 'positive' if v > 4*cost else 'negative' if v < -4*cost else 'unresolved'
                self.assertEqual(state, r[model+'_sign'])

    def test_original_reference_and_all_scale_corners(self):
        for r in data('scales'):
            old = one('direct_observations', 375, **site(r))
            for name in ('factor', 'effect'):
                for e in ('', 'low_', 'high_'):
                    self.assertEqual(r[e+name], old[e+name])
            self.assertEqual(F(r['scale']), 100*number(r, 'factor')/number(r, 'effect'))
            for k, e in product(('low_', 'high_'), repeat=2):
                v = 100*number(r, k+'factor')/number(r, e+'effect')
                self.assertLessEqual(number(r, 'low_scale'), v)
                self.assertGreaterEqual(number(r, 'high_scale'), v)

    def test_signed_costs_from_section_limits(self):
        for r in data('comparisons'):
            ref = lookup('scales', **site(r))
            x, fx, cx, _ = edge(r, 'facing', 'net')
            y, fy, cy, _ = edge(r, 'far', 'net')
            total = up(cx+cy)
            self.assertEqual(number(r, 'section_cost'), total)
            for k, v, label, sign in [('factor', number(ref, 'factor'), 'slowing', -1),
                                      ('scale', F(ref['scale']), 'pct', 1)]:
                a, b = [number(ref, prefix+k) for prefix in ('low_', 'high_')]
                effect = v*(x-y)
                self.assertEqual(float(r['delta_'+label]), float(sign*effect))
                flow = up(max(abs(a), abs(b))*total)
                scale = up(max(v-a, b-v)*(abs(x)+abs(y)))
                common = up(abs(v*(fx-fy)-effect))
                cost = up(flow+scale+common)
                self.assertEqual(number(r, label+'_cost'), cost)
                if label == 'pct':
                    self.assertEqual(number(r, 'scale_cost'), scale)
                    self.assertEqual(number(r, 'common_residual'), common)

    def test_all_extreme_signed_estimates(self):
        corners = 0
        for r in data('comparisons'):
            ref = lookup('scales', **site(r))
            x, _, cx, _ = edge(r, 'facing', 'net')
            y, _, cy, _ = edge(r, 'far', 'net')
            v = -number(ref, 'factor')*(x-y)
            p = F(ref['scale'])*(x-y)
            for i, j in product((-1, 1), repeat=2):
                contrast = x+i*cx-(y+j*cy)
                for k in ('low_factor', 'high_factor'):
                    shifted = -number(ref, k)*contrast
                    self.assertLessEqual(abs(v-shifted), number(r, 'slowing_cost'))
                    for e in ('low_effect', 'high_effect'):
                        pct = -100*shifted/number(ref, e)
                        self.assertLessEqual(abs(p-pct), number(r, 'pct_cost'))
                        corners += 1
        self.assertEqual(corners, 96000)

    def test_strict_separation_in_both_directions(self):
        for r in data('comparisons'):
            a, b = [edge(r, s, 'net')[0] for s in SIDES]
            delta = abs(F(lookup('scales', **site(r))['scale'])*(a-b))
            m = delta-2
            c = number(r, 'pct_cost')
            low, high = m-c, m+c
            positive = 4*low > 3*m and 5*m > 4*high
            negative = 3*m > 4*high and 4*low > 5*m
            state = 'above' if positive else 'below' if negative else 'unresolved'
            self.assertEqual(state, r['two_points'])
            self.assertEqual(number(r, 'strict_low_abs'), max(0, below(delta-4*c)))
            self.assertEqual(number(r, 'strict_high_abs'), up(delta+4*c))
            if positive:
                self.assertNotEqual(r['outcomes'], 'pass_pass')


class Interpretation(unittest.TestCase):
    def test_assignments_paired_without_counting_order(self):
        seen = Counter()
        for r in data('comparisons'):
            a, b = [assign(r, role) for role in ('first', 'second')]
            self.assertEqual(r['decision_first'], a['decision'])
            self.assertEqual(r['decision_second'], b['decision'])
            both = sorted([a['decision'], b['decision']], key=('pass', 'fail', 'unresolved').index)
            self.assertEqual(r['outcomes'], '_'.join(both))
            for k, col in [('slowing', 'delta_slowing'), ('pct', 'delta_pct')]:
                self.assertLess(abs(number(r, col)-(number(b, k)-number(a, k))), LIMIT)
            seen[r['case'], r['width_mm'], r['model']] += 1
        self.assertEqual((len(seen), set(seen.values())), (20, {300}))

    def test_all_signs_and_identity_counts(self):
        for r in data('comparisons'):
            states = [edge(r, s, 'loop')[3] for s in SIDES]
            self.assertEqual(states, [r['facing_sign'], r['far_sign']])
            self.assertEqual(int(r['fixed']), states.count('fixed'))
            self.assertEqual(int(r['resolved']), sum(s in ('positive', 'negative') for s in states))
            if r['first'] == '0':
                self.assertEqual(r['resolved'], assign(r, 'second')['resolved_from_original'])

    def test_aggregates_and_extrema(self):
        for r in data('summary'):
            group = [n for n in data('comparisons')
                     if n['model'] == r['model'] and n['outcomes'] == r['outcomes']]
            quiet = [n for n in group if n['resolved'] == '0']
            self.assertEqual(len(group), int(r['total']))
            for i, name in enumerate(('neither', 'one', 'both')):
                self.assertEqual(sum(int(n['resolved']) == i for n in group), int(r[name]))
            self.assertEqual(sum(n['fixed'] == '0' for n in quiet), int(r['neither_both_moved']))
            self.assertEqual(sum(n['two_points'] == 'above' for n in group), int(r['above']))
            for k, name in [('above', 'neither_above'), ('unresolved', 'neither_open')]:
                self.assertEqual(sum(n['two_points'] == k for n in quiet), int(r[name]))
            if quiet:
                peak = max(quiet, key=lambda n: abs(number(n, 'delta_pct')))
                self.assertEqual(number(r, 'neither_max_abs'), abs(number(peak, 'delta_pct')))
                for field in ('case', 'width_mm', 'first', 'second'):
                    self.assertEqual(r[field], peak[field])
                for k in ('low', 'high'):
                    self.assertEqual(max(number(n, 'strict_'+k+'_abs') for n in quiet),
                                     number(r, 'max_strict_'+k))
            else:
                self.assertEqual(r['neither_max_abs'], '')

    def test_all_maps_have_a_large_difference_without_warning(self):
        rows = [r for r in data('comparisons') if r['model'] == 'paired']
        big = [r for r in rows if r['two_points'] == 'above']
        self.assertEqual(len(big), 140)
        self.assertTrue(all(r['outcomes'] == 'pass_fail' for r in big))
        hidden = [r for r in big if r['resolved'] == '0']
        self.assertEqual(len(hidden), 85)
        self.assertEqual({r['fixed'] for r in hidden}, {'0'})
        self.assertEqual(len({tuple(site(r).values()) for r in hidden}), 10)
        mixed = [r for r in rows if r['outcomes'] == 'pass_fail']
        self.assertEqual(Counter(r['resolved'] for r in mixed), {'0': 829, '1': 544, '2': 107})

    def test_reversing_the_narrow_vertical_pair(self):
        r = lookup('comparisons', case='narrow', width_mm='0.0', model='paired',
                   first='19', second='23')
        self.assertEqual((r['facing_sign'], r['far_sign']), ('unresolved', 'unresolved'))
        self.assertEqual((r['decision_first'], r['decision_second']), ('fail', 'pass'))
        self.assertGreater(number(r, 'strict_low_abs'), F(2687, 1000))
        self.assertLess(number(r, 'strict_high_abs'), F(2713, 1000))
        self.assertEqual(pair(assign(r, 'first')), (OFFSETS[3], OFFSETS[4]))
        self.assertEqual(pair(assign(r, 'second')), (OFFSETS[4], OFFSETS[3]))
