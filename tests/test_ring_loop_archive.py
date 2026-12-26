"""R386 independent checks from the records, with no numerical imports."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import pi
import unittest

from tests.test_ring_gain_archive import (DOCS, FLOOR, METHODS, MID, ORIGINS, ROOT, SIDES,
                                          key, number, one, site, table, up)
from tests.test_ring_outline_archive import (LIMIT, OFFSETS, SIGN, ZERO, below, get, matches,
                                            patch, position, section, velocities, weights)
from tests.test_ring_pairs_archive import MODELS, pair


def data(name):
    return table(name, 386)


@lru_cache(None)
def indexed(name, fields):
    result = {}
    for r in data(name):
        k = tuple(r[f] for f in fields)
        if k in result:
            raise ValueError('duplicate record')
        result[k] = r
    return result


def lookup(name, **where):
    return indexed(name, tuple(where))[tuple(where.values())]


def fine(r, baseline=False):
    return lookup('products', **key(r), **(ZERO if baseline else position(r)),
                  origin='peak', method='fine')


class Inputs(unittest.TestCase):
    def test_frozen_inputs_and_plan(self):
        path = DOCS/'r386/inputs.sha256'
        for p, expected in [(path, '3e5df76c0fe06f4cbb5164ef2ef399d3b6ff4194150b283371d6420728587524'),
                            (path.parent/'PLAN.md', 'd422ff19fe3a77aec869a01d8a27b6f5d51f409e4bfe026ecf9cd1cc31a6a66b')]:
            self.assertEqual(sha256(p.read_bytes()).hexdigest(), expected)
        inputs = [line.split() for line in path.read_text().splitlines()]
        self.assertEqual((len(inputs), len({p for h, p in inputs})), (302, 302))
        for h, p in inputs:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(), h, p)

    def test_full_cartesian_inventory(self):
        sizes = dict(circles=160, reference=8, forward=2400, products=400, changes=600,
                     divided=100, uncertainty=100, loops=100, conditions=300, pairs=500, summary=6)
        self.assertEqual({p.stem: len(data(p.stem)) for p in (DOCS/'r386').glob('*.csv')}, sizes)
        self.assertEqual(sum(sizes.values()), 4674)
        obs = table('direct_observations', 375)
        self.assertEqual([r for r in obs if r['width_mm'] == '0.0'], table('direct_observations', 376))
        ordered = [(r['case'], r['width_mm'], s, *d) for r in obs
                   for s, d in product(SIDES, OFFSETS)]
        for name in ('divided', 'uncertainty', 'loops'):
            self.assertEqual([tuple(section(r).values()) for r in data(name)], ordered)

    def test_two_traversals_and_closed_normal(self):
        seen = set()
        for r in data('reference'):
            side, o = r['side'], r['origin']
            seen.add((side, o, r['method']))
            old = one('budgets', 351, gap_mm='9.0', paired='1', side=side, origin=o,
                      resolution='fine', fraction='0.5')
            self.assertEqual(int(r['target_clockwise']), SIGN[side]*1800)
            self.assertEqual(r['level_s'], old['level_s'])
            self.assertGreater(float(old['min_descent_scaled']), 0)
            self.assertLess(abs(number(r, 'signed_area_mm2')+SIGN[side]*number(old, 'area_mm2')), LIMIT)
            for name in ('loop', 'flux'):
                self.assertLess(abs(number(old, name)*10**6-1800), LIMIT)
                self.assertLess(abs(number(r, name)-1800), LIMIT)
            for axis in 'xz':
                v = number(r, 'normal_'+axis+'_mm')*number(r, 'level_s')
                self.assertEqual(float(v), float(r['gradient_'+axis+'_mm_s']))
                self.assertLess(abs(v), LIMIT)
        self.assertEqual(seen, set(product(SIDES, ORIGINS, METHODS)))

    def test_stationary_and_asymmetric_examples(self):
        groups = set()
        for r in data('circles'):
            groups.add(tuple(r[k] for k in ('field', 'method', 'width_mm', 'sign', 'dx_um', 'dz_um')))
            x, z = (int(r[k])/1000 for k in ('dx_um', 'dz_um'))
            w, s = float(r['width_mm']), int(r['sign'])
            q = (w*w-.25)/12
            if r['field'] == 'radial':
                origin, change = 8-8*q, -4*(x*x+z*z)
            else:
                origin, change = 11+9*(.25+q), x*(4+3*x)+z*(2+6*z)
            for k in ('expected', 'direct', 'product'):
                self.assertAlmostEqual(float(r[k]), s*pi*(origin+change), delta=1e-8)
            for k in ('change', 'common', 'divided'):
                self.assertAlmostEqual(float(r[k]), s*pi*change, delta=1e-8)
            self.assertEqual(int(r['tangencies']), 2 if x or z else 4)
            for k in ('error', 'delta_error', 'mean_error', 'matched_error', 'drift', 'relabeled'):
                self.assertLess(number(r, k), LIMIT)
        self.assertEqual(len(groups), 160)


class Circulation(unittest.TestCase):
    def test_signed_products_and_divided_basis_at_every_address(self):
        for r in data('divided'):
            u = velocities(**site(r))
            w = weights(**patch(r))
            old = weights(r['case'], r['side'], **ZERO)
            self.assertEqual(w.keys(), old.keys())
            sign = SIGN[r['side']]
            t = F(sum(map(int, position(r).values())), 500)
            self.assertEqual(t, F(r['step_cells']))
            p = fine(r)
            x = sign*sum(w[k][1]*u[k][0] for k in w)
            z = -sign*sum(w[k][0]*u[k][1] for k in w)
            self.assertEqual((x, z), (F(p['x']), F(p['z'])))
            q = t*sign*sum(w[k][3]*u[k][0]-w[k][2]*u[k][1] for k in w)
            delta = x+z-F(fine(r, True)['loop'])
            self.assertEqual((F(r['divided']), F(r['delta'])), (q, delta))
            self.assertEqual(up(abs(q-delta)), number(r, 'divided_error'))
            self.assertEqual(F(r['divided_norm']), sum(abs(v) for a in w.values() for v in a[2:]))
            gap = sum(abs(w[k][i]-old[k][i]-t*w[k][i+2]) for i in (0, 1) for k in w)
            self.assertEqual(up(gap), number(r, 'weight_error'))
            self.assertLess(max(gap, abs(q-delta)), LIMIT)

    def test_origins_components_shared_and_subtracted_arcs(self):
        for r in data('products'):
            parts = dict(origin=r['origin'], method=r['method'])
            prior = get('integrals', **section(r), **parts)
            base = get('integrals', **key(r), **ZERO, **parts)
            loop, original = F(prior['exact_loop']), F(base['exact_loop'])
            self.assertEqual(loop, F(r['x'])+F(r['z']))
            self.assertEqual(F(r['loop']), loop)
            self.assertEqual(F(r['clockwise']), SIGN[r['side']]*loop)
            self.assertEqual(F(r['delta']), loop-original)
            self.assertLess(abs(number(r, 'matched')-original), LIMIT)
            d = lookup('forward', **section(r), origin=r['origin'], setting=r['method'])
            fixed = lookup('forward', **key(r), **ZERO, origin=r['origin'], setting=r['method'])
            self.assertEqual(F(r['separate']), number(d, 'loop')-number(fixed, 'loop'))
            for k in ('x', 'z', 'loop'):
                self.assertEqual(number(r, k+'_error'), up(abs(F(r[k])-number(d, k))))
            for k, val in [('common', number(r, 'common')), ('separate', F(r['separate']))]:
                self.assertEqual(number(r, k+'_error'), up(abs(val-(loop-original))))
            for k in r:
                if k.endswith(('_error', '_drift', '_relabeled')):
                    self.assertLess(abs(number(r, k)), LIMIT)
            if position(r) == ZERO:
                for axis, k in [('x', 'z'), ('z', 'x')]:
                    turned = one('products', 381, **key(r), **parts, axis=axis)
                    self.assertEqual(SIGN[r['side']]*F(r[k]), F(turned['crossed']))

    def test_previous_native_refinements(self):
        for r in data('forward'):
            prior = get('forward', **section(r), origin=r['origin'], setting=r['setting'])
            self.assertEqual(r['prior'], prior['loop'])
            self.assertEqual(up(abs(number(r, 'loop')-number(prior, 'loop'))), number(r, 'error'))
            self.assertLess(number(r, 'error'), LIMIT)
            self.assertLess(abs(number(r, 'x')+number(r, 'z')-number(r, 'loop')), LIMIT)

    def test_component_and_whole_forward_costs(self):
        for row in data('changes'):
            k = row['part']
            def f(o, setting='fine'):
                return number(lookup('forward', **section(row), origin=o, setting=setting), k)
            subtotals = []
            for o in ORIGINS:
                r = lookup('changes', **section(row), part=k, origin=o)
                values = [FLOOR]
                self.assertEqual(number(r, 'floor'), FLOOR)
                for name, setting in [(a, f'{a}_{v}') for a, v in MID.items()]+[('independent',)*2]:
                    change = up(abs(f(o)-f(o, setting)))
                    self.assertEqual(change, number(r, name))
                    values.append(change)
                for control in ('drift', 'relabeled'):
                    cost = max(number(lookup('products', **section(r), origin=o, method=m),
                                      k+'_'+control) for m in METHODS)
                    self.assertEqual(number(r, control), cost)
                    values.append(cost)
                subtotals.append(up(sum(values)))
                self.assertEqual(number(r, 'subtotal'), subtotals[-1])
            shift = up(abs(f('peak')-f('line')))
            residual = up(abs(F(fine(row)[k])-f('peak')))
            node = number(one('direct_nodes', 375, **key(row)), 'full_charge')
            for column, v in [('shift', shift), ('residual', residual), ('node', node)]:
                self.assertEqual(number(row, column), v)
            self.assertEqual(number(row, 'total'), up(max(subtotals)+shift+residual+node))


class Budgets(unittest.TestCase):
    def test_weight_radii_and_independent_comparison_charge(self):
        for r in data('uncertainty'):
            fixed = position(r) == ZERO
            w = weights(**patch(r))
            v = velocities(**site(r))
            self.assertEqual(number(r, 'speed'), max(abs(x) for k in w for x in v[k]))
            self.assertEqual(number(r, 'velocity_error'), number(one('nodes', 380, **key(r)), 'radius'))
            self.assertEqual(number(r, 'node'), number(one('direct_nodes', 375, **key(r)), 'full_charge'))
            for start, p in ((0, ''), (2, 'divided_')):
                norm = sum(abs(a[i]) for a in w.values() for i in (start, start+1))
                self.assertEqual(norm, F(r[p+'norm']))
                if start and fixed:
                    self.assertEqual((norm, number(r, p+'radius')), (0, 0))
                    continue
                charge = number(get('weight_costs', **patch(r), origin='peak',
                                    form='divided' if start else 'absolute'), 'total')
                if start:
                    base = get('uncertainty', **key(r), **ZERO)
                    minimum = up(number(base, 'radius')+number(r, 'radius'))
                    terms = matches('identities', **patch(r))
                    self.assertEqual(len(terms), 26)
                    worst = max(number(a, k) for a in terms
                                for k in ('quotient_error_mm', 'separate_quotient_error_mm'))
                    charge = up(max(charge, minimum)+worst)
                self.assertEqual(charge, number(r, p+'radius'))
                self.assertGreaterEqual(charge, (2 if start else 1)*FLOOR)

    def test_both_product_budgets_without_cancellation(self):
        for r in data('uncertainty'):
            for prefix in ('', 'divided_'):
                radius = number(r, prefix+'radius')
                norm = F(r[prefix+'norm'])
                error = number(r, 'velocity_error')
                node = number(r, 'node') if radius else 0
                terms = [up(radius*number(r, 'speed')), up(max(norm*error, 2*node)),
                         up(radius*error)]
                for k, v in zip(('weight_cost', 'velocity_cost', 'cross_cost', 'product_cost'),
                                [*terms, up(sum(terms))], strict=True):
                    self.assertEqual(v, number(r, prefix+k))

    def test_original_loop_and_component_charges_retained(self):
        for r in data('uncertainty'):
            old = one('uncertainty', 381, **key(r))
            raw = one('direct_charged', 375, **key(r), assumed_mm='0.5')
            value = F(fine(r, True)['loop'])
            direct = up(max(value-number(raw, 'low_circulation'), number(raw, 'high_circulation')-value))
            self.assertEqual(number(r, 'direct_cost'), direct)
            self.assertEqual(direct, number(old, 'direct_cost'))
            costs = {k: number(lookup('changes', **section(r), part=k, origin='peak'), 'total')
                     for k in ('x', 'z', 'loop')}
            components = up(costs['x']+costs['z'])
            self.assertEqual(components, number(r, 'components'))
            forward = max(components, costs['loop'], direct, number(old, 'forward_cost'))
            self.assertEqual(forward, number(r, 'forward'))
            endpoint = max(forward, number(r, 'product_cost'), number(old, 'total'))
            self.assertEqual(endpoint, number(r, 'endpoint'))

    def test_both_endpoint_models_and_residuals(self):
        for r in data('uncertainty'):
            if position(r) == ZERO:
                self.assertEqual((number(r, 'paired'), number(r, 'separate')), (0, 0))
                continue
            baseline = lookup('uncertainty', **key(r), **ZERO)
            separate = up(number(baseline, 'endpoint')+number(r, 'endpoint'))
            basis = up(number(r, 'divided_product_cost')/500)
            q = number(lookup('divided', **section(r)), 'divided_error')
            common = max(number(fine(r), field) for field in ('common_error', 'separate_error'))
            paired = up(number(baseline, 'forward')+number(r, 'forward')+basis+
                        2*number(r, 'node')+common+q)
            for name, value in [('paired', paired), ('separate', separate), ('paired_product', basis),
                                ('divided_error', q), ('common_error', common)]:
                self.assertEqual(number(r, name), value)
            self.assertGreater(separate, paired)

    def test_two_strict_tests_and_their_reverses(self):
        for r in data('conditions'):
            test = r['comparison']
            c = F(fine(r)['loop'])
            m = c-(1800 if test == 'target' else F(fine(r, True)['loop']))
            column = 'endpoint' if test == 'target' else test
            radius = number(lookup('uncertainty', **section(r)), column)
            self.assertEqual(number(r, 'cost'), radius)
            self.assertEqual((F(r['center']), F(r['low']), F(r['high'])), (m, m-radius, m+radius))
            for field in ('minus', 'plus', 'reverse_minus', 'reverse_plus'):
                self.assertEqual(F(r[field]), (-m if field.startswith('reverse') else m)-4*radius)
            state = ('fixed' if not radius else 'positive' if m > 4*radius else
                     'negative' if -m > 4*radius else 'unresolved')
            self.assertEqual(r['sign'], state)
            self.assertEqual(number(r, 'strict_gap'), below(abs(m)-4*radius))

    def test_bias_and_change_in_both_conventions(self):
        for r in data('loops'):
            s = SIGN[r['side']]
            baseline = F(fine(r, True)['loop'])
            loop = F(fine(r)['loop'])
            for name, value in [('local_target', 1800), ('clockwise_target', s*1800),
                                ('original', baseline), ('local', loop), ('clockwise', s*loop),
                                ('original_bias', baseline-1800), ('target_error', loop-1800),
                                ('change', loop-baseline), ('clockwise_change', s*(loop-baseline))]:
                self.assertEqual(float(r[name]), float(value))
            for model in ('target', *MODELS):
                test = lookup('conditions', **section(r), comparison=model)
                for k in ('sign', 'cost') if model == 'target' else ('sign', 'cost', 'strict_gap'):
                    self.assertEqual(r[model+'_'+k], test[k])
            self.assertGreater(abs(baseline-1800), F(153, 1000))
            self.assertLess(abs(loop-baseline), F(1248, 10**6))
            self.assertEqual(r['target_sign'],
                             lookup('loops', **key(r), **ZERO)['target_sign'])


class Outcomes(unittest.TestCase):
    def test_pair_decisions_and_both_open_readings(self):
        for r, old in zip(data('pairs'), table('summary', 385), strict=True):
            self.assertEqual({k: v for k, v in r.items() if k in old},
                             {k: old[k] for k in r if k in old})
            states = []
            for s, (x, z) in zip(SIDES, pair(r), strict=True):
                loop = lookup('loops', **site(r), side=s, dx_um=x, dz_um=z)
                states.append(loop[r['model']+'_sign'])
                self.assertEqual((r[s+'_sign'], r[s+'_change']), (states[-1], loop['change']))
            self.assertEqual(int(r['resolved']), sum(x in ('negative', 'positive') for x in states))
            for state in ('fixed', 'unresolved'):
                self.assertEqual(int(r[state]), states.count(state))
        opened = [r for r in data('pairs') if r['model'] == 'paired' and r['decision'] == 'unresolved']
        self.assertEqual([(r['case'], r['width_mm'], *pair(r), r['resolved']) for r in opened],
                         [('lower', '0.0', OFFSETS[i], OFFSETS[i], n) for i, n in ((1, '2'), (3, '0'))])

    def test_every_summary_cell(self):
        counts = defaultdict(Counter)
        for r in data('pairs'):
            key = r['model'], r['decision']
            counts[key][int(r['resolved'])] += 1
            counts[key]['fixed'] += int(r['fixed'] == '2')
        self.assertEqual(len(counts), 6)
        for r in data('summary'):
            c = counts.pop((r['model'], r['decision']))
            for field, value in [('neither', c[0]), ('one', c[1]), ('both', c[2]),
                                 ('either', c[1]+c[2]), ('both_fixed', c['fixed']),
                                 ('moved_neither', c[0]-c['fixed']), ('total', c[0]+c[1]+c[2])]:
                self.assertEqual(int(r[field]), value)
        self.assertFalse(counts)

    def test_counts_by_side_and_example(self):
        data_rows = data('loops')
        self.assertEqual(Counter(r['paired_sign'] for r in data_rows),
                         dict(positive=4, negative=23, unresolved=53, fixed=20))
        self.assertEqual(Counter(r['separate_sign'] for r in data_rows), dict(unresolved=80, fixed=20))
        expected = {('paired', 'pass'): (148, 54), ('paired', 'fail'): (100, 64),
                    ('paired', 'unresolved'): (2, 1), ('separate', 'pass'): (41, 0),
                    ('separate', 'fail'): (35, 0), ('separate', 'unresolved'): (174, 0)}
        self.assertEqual({(r['model'], r['decision']): (int(r['total']), int(r['either']))
                          for r in data('summary')}, expected)
        only = [r for r in data('pairs') if r['model'] == 'paired' and r['group'].endswith('_only')]
        self.assertEqual(Counter((r['decision'], r['resolved']) for r in only),
                         {('pass', '1'): 7, ('pass', '0'): 33, ('fail', '1'): 20, ('fail', '0'): 20})
