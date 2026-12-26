"""Reconstruct R383 with exact rationals from the archives and the standard library."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import inf, nextafter, pi
import unittest

from tests.test_ring_gain_archive import (DOCS, FLOOR, METHODS, MID, ORIGINS, ROOT, SIDES,
                                          address, direct_margins, key, number, one, rows, site,
                                          table, up)

OFFSETS = (('0', '0'), ('-1', '0'), ('1', '0'), ('0', '-1'), ('0', '1'))
ZERO = dict(dx_um='0', dz_um='0')
MODELS = ('paired', 'separate', 'shared')
SIGN = {'facing': 1, 'far': -1}
LIMIT = F(1e-8)


def position(row):
    return {k: row[k] for k in ('dx_um', 'dz_um')}


def patch(row):
    return dict(case=row['case'], side=row['side'], **position(row))


def section(row):
    return {**key(row), **position(row)}


def reading(row):
    return {**site(row), **position(row), 'model': row['model']}


@lru_cache(None)
def by(name, keys):
    result = defaultdict(list)
    for r in table(name, 383):
        result[tuple(r[k] for k in keys)].append(r)
    return result


def matches(name, **where):
    return by(name, tuple(where))[tuple(where.values())]


def get(name, **where):
    row, = matches(name, **where)
    return row


def below(x):
    return F(nextafter(float(x), -inf)) if x else F(0)


def cost(row, names):
    return up(sum(number(row, k) for k in names.split()))


class InputsAndGeometry(unittest.TestCase):
    def test_frozen_manifest(self):
        path = DOCS/'r383/inputs.sha256'
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),
                         'c4bff224b1a2aa9f7178a5c385c0f660a32145c30fc3d2eb3da8a9f9cfe9629d')
        entries = [line.split() for line in path.read_text().splitlines()]
        self.assertEqual((len(entries), len({p for h, p in entries})), (218, 218))
        self.assertIn('docs/physics-first/r383/PLAN.md', {p for h, p in entries})
        for digest, name in entries:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), digest, name)

    def test_complete_inventory(self):
        sizes = dict(circles=160, support=960, shared_weights=160, refinements=1872,
                     moments=432, weight_costs=144, weights=4510, identities=832, windows=100,
                     forward=2400, integrals=400, changes=200, uncertainty=100, projections=200,
                     conditions=300, response=150, summary=150)
        self.assertEqual({p.stem: len(table(p.stem, 383)) for p in (DOCS/'r383').glob('*.csv')},
                         sizes)
        self.assertEqual(sum(sizes.values()), 13070)
        expected = [(r['case'], r['width_mm'], dx, dz, model)
                    for r in table('direct_observations', 375)
                    for dx, dz in OFFSETS for model in MODELS]
        for name in ('summary', 'response'):
            self.assertEqual([(r['case'], r['width_mm'], r['dx_um'], r['dz_um'], r['model'])
                              for r in table(name, 383)], expected)

    def test_prior_decisions_and_original_limits(self):
        original = table('direct_observations', 375)
        self.assertEqual([r for r in original if r['width_mm'] == '0.0'],
                         table('direct_observations', 376))
        for old in original:
            for n in (379, 380, 381, 382):
                earlier = rows('summary', n, **site(old))
                self.assertEqual(len(earlier), 2 if n == 380 else 1)
                for r in earlier:
                    self.assertEqual(r['outcome'], 'sufficient')
                    for k in ['low_pct', 'pct', 'high_pct', 'phase_x', 'phase_z', 'assumed_mm']:
                        self.assertEqual(old[k], r[k])
            for r in matches('summary', **site(old)):
                self.assertEqual((r['h_mm'], r['assumed_mm']), ('0.5', '0.5'))
                self.assertEqual(r['baseline'], old['pct'])
                for k in ('phase_x', 'phase_z'):
                    self.assertEqual(r[k], old[k])
                if position(r) == ZERO or r['model'] == 'shared':
                    for k in ('pct', 'low_pct', 'high_pct', 'estimate', 'low_estimate',
                              'high_estimate', 'decision'):
                        self.assertEqual(r[k], old[k])
                    self.assertEqual(number(r, 'delta_pct'), 0)
                    self.assertEqual(number(r, 'delta_contrast'), 0)

    def test_extent_orientation_and_cells(self):
        for r in table('support', 383):
            self.assertGreater(float(r['clearance_mm']), .0126)
            self.assertEqual(int(r['sign']), SIGN[r['side']])
            self.assertGreater(float(r['outward']), 0)
            self.assertLess(float(r['edge_error_mm']), 1.e-11)
            self.assertLess(float(r['split_gap_rad']), 2.e-5)
            self.assertEqual(int(r['tangencies']), 0)
            self.assertGreaterEqual(int(r['arcs']), int(r['edges']))
            if r['setting'] in METHODS:
                old = rows('products', 382, case=r['case'], side=r['side'], origin=r['origin'],
                           method=r['setting'])[0]
                self.assertLess(abs(number(r, 'area_mm2')-number(old, 'area')), LIMIT)
            if r['model'] == 'shared':
                prior = get('support', **ZERO, case=r['case'], side=r['side'], origin=r['origin'],
                            setting=r['setting'], model='outline')
                self.assertEqual((r['edges'], r['arcs']), (prior['edges'], prior['arcs']))
        for name, fields in [('shared_weights', ('error_mm', 'coordinate_error')),
                             ('windows', ('position_error_mm', 'area_error_mm2')),
                             ('moments', ('affine', 'drift'))]:
            for r in table(name, 383):
                for k in fields:
                    self.assertLess(abs(number(r, k)), LIMIT)

    def test_manufactured_translated_circles(self):
        data = table('circles', 383)
        cases = {(r['sign'], r['width_mm'], r['method'], r['model'], r['dx_um'], r['dz_um'])
                 for r in data}
        self.assertEqual(len(cases), 160)
        for r in data:
            x, z = (float(r[k])/1000 for k in ('dx_um', 'dz_um'))
            if r['model'] == 'shared':
                x = z = 0.
            # Mean square radius in each direction = 1/4. Invert h² and apply w².
            mismatch = (float(r['width_mm'])**2-.25)/4
            change = pi*(2*x-4*z+3*(x*x+z*z))
            total = pi*(6.5+2*mismatch)+change
            swirl = pi*(13.25+3*mismatch+2*z+4*x+6*z*z+3*x*x)
            for k, expected in [('net', total), ('loop', swirl), ('direct', change),
                                ('signed', change), ('expected_net', total), ('expected_loop', swirl)]:
                self.assertAlmostEqual(float(r[k]), expected, delta=1e-8)
            self.assertEqual(int(r['tangencies']), 4 if x == z == 0. else 2)
            for k in ('means_error', 'drift', 'relabeled', 'net_error', 'loop_error', 'delta_error'):
                self.assertLess(number(r, k), LIMIT)


@lru_cache(None)
def weights(case, side, dx_um, dz_um):
    raw = matches('weights', case=case, side=side, dx_um=dx_um, dz_um=dz_um)
    result = {address(r): tuple(number(r, k) for k in ('wx', 'wz', 'qx', 'qz')) for r in raw}
    if not raw or len(raw) != len(result):
        raise ValueError('missing or repeated node')
    return result


@lru_cache(None)
def velocities(case, width_mm):
    return {address(r): (number(r, 'ux_mm_s'), number(r, 'uz_mm_s'))
            for r in rows('velocities', 379, case=case, width_mm=width_mm)}


class SignedProducts(unittest.TestCase):
    def test_each_original_node_and_exact_secant(self):
        for case in ('lower', 'upper', 'narrow', 'wide'):
            for side in SIDES:
                w = weights(case, side, **ZERO)
                old = {address(r): r for r in rows('weights', 379, case=case) if r[side] == 'True'}
                self.assertEqual(w.keys(), old.keys())
                for k, a in w.items():
                    self.assertEqual(a, (number(old[k], side+'_x'), number(old[k], side+'_z'), 0, 0))
                for dx, dz in OFFSETS[1:]:
                    t = F(int(dx)+int(dz), 500)
                    v = weights(case, side, dx, dz)
                    self.assertEqual(w.keys(), v.keys())
                    error = sum(abs(v[k][i]-w[k][i]-t*v[k][i+2]) for k in v for i in (0, 1))
                    self.assertLess(error, F(1e-12))

    def test_all_section_products_with_archived_velocity_pairs(self):
        for r in matches('integrals', origin='peak', method='fine'):
            v = velocities(**site(r))
            w = weights(**patch(r))
            old = weights(r['case'], r['side'], **ZERO)
            x, z = [sum(w[k][i]*v[k][i] for k in w) for i in (0, 1)]
            self.assertEqual((F(r['x']), F(r['z'])), (x, z))
            loop = SIGN[r['side']]*sum((w[k][1]*v[k][0]-w[k][0]*v[k][1]) for k in w)
            self.assertEqual(F(r['exact_loop']), loop)
            delta = sum((w[k][i]-old[k][i])*v[k][i] for k in w for i in (0, 1))
            self.assertEqual(F(r['delta']), delta)
            t = F(int(r['dx_um'])+int(r['dz_um']), 500)
            signed = t*sum(w[k][i+2]*v[k][i] for k in w for i in (0, 1))
            self.assertEqual(number(get('uncertainty', **section(r)), 'divided_error'),
                             up(abs(signed-delta)))

    def test_direct_shared_and_original_integrals(self):
        for r in table('integrals', 383):
            old = one('products', 382, **key(r), origin=r['origin'], method=r['method'])
            net = F(r['x'])+F(r['z'])
            previous = F(old['x'])+F(old['z'])
            self.assertEqual(int(r['sign']), SIGN[r['side']])
            self.assertEqual(net-previous, F(r['delta']))
            for k, expected in [('net', net), ('loop', F(r['exact_loop'])),
                                ('shared_net', previous), ('shared_loop', number(old, 'loop')),
                                ('common', net-previous), ('separate', net-previous)]:
                self.assertLess(abs(number(r, k)-expected), LIMIT)
            if position(r) == ZERO:
                self.assertEqual((r['x'], r['z']), (old['x'], old['z']))
            for k in ('drift', 'relabeled', 'shared_drift', 'shared_relabel', 'product_error',
                      'loop_error', 'shared_net_error', 'shared_loop_error', 'common_error',
                      'separate_error'):
                self.assertLess(number(r, k), LIMIT)

    def test_all_four_projections_and_contrasts(self):
        for r in table('projections', 383):
            reference = one('direct_observations', 375, **site(r))
            s = 100*number(reference, 'factor')/number(reference, 'effect')
            a, b = [get('integrals', **site(r), **position(r), side=side, origin=r['origin'],
                        method=r['method']) for side in SIDES]
            shared = number(a, 'shared_net')-number(b, 'shared_net')
            self.assertEqual(float(shared), float(r['shared_contrast']))
            self.assertEqual(F(r['net']), sum(F(a[k])-F(b[k]) for k in ('x', 'z')))
            self.assertEqual(F(r['delta']), F(a['delta'])-F(b['delta']))
            self.assertEqual(int(r['nodes']), len(velocities(**site(r))))
            self.assertEqual(up(abs(s*(shared-F(r['net'])+F(r['delta'])))),
                             number(r, 'shared_error_points'))
            for k in ('net_error', 'delta_error', 'shared_error_points'):
                self.assertLess(number(r, k), LIMIT)


class NumericalCosts(unittest.TestCase):
    def test_each_weight_refinement_and_cost(self):
        for r in table('weight_costs', 383):
            spec = dict(**patch(r), form=r['form'])
            records = {row['setting']: row for row in matches('refinements', **spec,
                                                              origin=r['origin'])}
            self.assertEqual(len(records), 13)
            self.assertEqual(number(r, 'floor'), FLOOR)
            for item, setting in {**{k: f'{k}_{n}' for k, n in MID.items()},
                                  'independent': 'independent', 'relabeled': 'relabeled'}.items():
                self.assertEqual(number(r, item), number(records[setting], 'change_mm'))
                self.assertLess(number(r, item), FLOOR)
            checks = matches('moments', **spec, origin=r['origin'])
            self.assertEqual(len(checks), 3)
            self.assertEqual(number(r, 'drift'), max(number(a, 'drift') for a in checks))
            self.assertEqual(number(r, 'subtotal'),
                             cost(r, 'floor source radial angular digits gauss independent relabeled drift'))
            shift = number(r, 'shift')
            self.assertLess(shift, FLOOR)
            self.assertEqual(number(r, 'total'),
                             up(shift+max(number(v, 'subtotal') for v in matches('weight_costs', **spec))))
            if r['origin'] == 'peak':
                w = weights(**patch(r))
                axes = (0, 1) if r['form'] == 'absolute' else (2, 3)
                self.assertEqual(number(records['fine'], 'norm_mm'),
                                 up(sum(abs(pair[i]) for pair in w.values() for i in axes)))

    def test_signed_differences_and_distinct_quadratures(self):
        for r in table('identities', 383):
            self.assertLess(number(r, 'quotient_error_mm'), LIMIT)
            self.assertLess(number(r, 'separate_error_mm'), LIMIT)
            if r['setting'] != 'gauss_4':
                self.assertLess(number(r, 'separate_quotient_error_mm'), LIMIT)
        first = get('identities', case='lower', side='facing', origin='peak',
                    setting='gauss_4', dx_um='-1', dz_um='0')
        self.assertGreater(number(first, 'separate_quotient_error_mm'), LIMIT)
        self.assertLess(number(first, 'quotient_error_mm'), F(1e-10))

    def test_forward_flux_budgets(self):
        for r in table('changes', 383):
            spec = dict(**section(r), origin=r['origin'])
            data = {a['setting']: a for a in matches('forward', **spec)}
            self.assertEqual(len(data), 12)
            for name, a in data.items():
                self.assertEqual(number(a, 'error'), up(abs(number(a, 'net')-number(a, 'weighted'))))
                self.assertLess(number(a, 'error'), LIMIT)
                if position(a) == ZERO:
                    self.assertLess(number(a, 'original_error'), LIMIT)
            self.assertEqual(number(r, 'floor'), FLOOR)
            for axis, name in {**{k: f'{k}_{n}' for k, n in MID.items()},
                               'independent': 'independent'}.items():
                self.assertEqual(number(r, axis),
                                 up(abs(number(data[name], 'net')-number(data['fine'], 'net'))))
                self.assertLess(number(r, axis), FLOOR)
            for k in ('drift', 'relabeled'):
                self.assertEqual(number(r, k), max(number(a, k) for a in matches('integrals', **spec)))
            self.assertEqual(number(r, 'subtotal'),
                             cost(r, 'floor source radial angular digits gauss independent relabeled drift'))
            primary = [get('integrals', **section(r), origin=o, method='fine') for o in ORIGINS]
            self.assertEqual(number(r, 'shift'), up(abs(number(primary[0], 'net')-number(primary[1], 'net'))))
            self.assertEqual(number(r, 'residual'), number(primary[0], 'product_error'))
            other = max(number(v, 'subtotal') for v in matches('changes', **section(r)))
            self.assertEqual(number(r, 'total'),
                             up(other+sum(number(r, k) for k in ('shift', 'residual', 'node'))))

    def test_data_radius_and_both_product_costs(self):
        for r in table('uncertainty', 383):
            w = weights(**patch(r))
            node = one('nodes', 380, **key(r))
            original = one('direct_nodes', 375, **key(r))
            v = velocities(**site(r))
            self.assertEqual(number(r, 'node'), number(original, 'full_charge'))
            self.assertEqual(number(r, 'speed'), max(abs(x) for k in w for x in v[k]))
            self.assertEqual(number(r, 'velocity_error'),
                             cost(node, 'last refinement primitive projected remainder full_reindex'))
            self.assertEqual(number(r, 'radius'),
                             number(get('weight_costs', **patch(r), form='absolute',
                                        origin='peak'), 'total'))
            for prefix, axes in [('', (0, 1)), ('divided_', (2, 3))]:
                total = sum(abs(pair[i]) for pair in w.values() for i in axes)
                self.assertEqual(F(r[prefix+'norm']), total)
                radius = number(r, prefix+'radius')
                speed, error = number(r, 'speed'), number(r, 'velocity_error')
                full = number(r, 'node') if total else 0
                costs = [up(radius*speed), up(max(total*error, 2*full)), up(radius*error)]
                self.assertEqual(costs, [number(r, prefix+k+'_cost') for k in ('weight', 'velocity', 'cross')])
                self.assertEqual(up(sum(costs)), number(r, prefix+'product_cost'))

    def test_full_costs_including_old_limits_and_all_quotient_errors(self):
        for r in table('uncertainty', 383):
            prev = one('direct_observations', 375, **site(r))
            face = r['side']
            old = number(prev, face)
            absorbed = up(max(old-number(prev, 'low_'+face), number(prev, 'high_'+face)-old))
            self.assertEqual(number(r, 'original_cost'), absorbed)
            base = get('uncertainty', **key(r), **ZERO)
            charge = number(get('changes', **section(r), origin='peak'), 'total')
            self.assertEqual(number(r, 'forward_cost'), max(charge, absorbed))
            prior = number(one('uncertainty', 380, **key(r)), 'total')
            self.assertEqual(number(r, 'prior'), prior)
            self.assertEqual(number(r, 'endpoint'), max(prior, charge, absorbed, number(r, 'product_cost')))
            if position(r) == ZERO:
                for k in ('paired_cost', 'separate_cost', 'divided_radius'):
                    self.assertEqual(number(r, k), 0)
                continue
            radius = number(get('weight_costs', **patch(r), form='divided', origin='peak'), 'total')
            identities = matches('identities', **patch(r))
            self.assertEqual(len(identities), 26)
            extra = max(number(a, k) for a in identities for k in
                        ('quotient_error_mm', 'separate_quotient_error_mm'))
            both = up(number(base, 'radius')+number(r, 'radius'))
            self.assertEqual(number(r, 'divided_radius'), up(max(radius, both)+extra))
            self.assertEqual(number(r, 'paired_product'), up(number(r, 'divided_product_cost')/500))
            self.assertEqual(number(r, 'paired_cost'),
                             up(number(base, 'forward_cost')+number(r, 'forward_cost')+
                                number(r, 'paired_product')+2*number(r, 'node')+
                                number(r, 'divided_error')+number(r, 'common_error')))
            self.assertEqual(number(r, 'separate_cost'), up(number(base, 'endpoint')+number(r, 'endpoint')))


class StrictBounds(unittest.TestCase):
    def test_sign_and_normalization_from_first_principles(self):
        for r in table('response', 383):
            old = one('direct_observations', 375, **site(r))
            k, e = number(old, 'factor'), number(old, 'effect')
            self.assertLess(e, 0)
            self.assertGreater(k, 0)
            scale = 100*k/e
            self.assertEqual(scale, F(r['scale']))
            where = ZERO if r['model'] == 'shared' else position(r)
            sides = [get('integrals', **site(r), **where, side=side, origin='peak', method='fine')
                     for side in SIDES]
            changes = [F(a['delta']) for a in sides]
            self.assertEqual(changes, [F(r['delta_'+side]) for side in SIDES])
            direct = number(sides[0], 'common')-number(sides[1], 'common')
            self.assertEqual(F(r['direct']), direct)
            diff = changes[0]-changes[1]
            self.assertEqual(F(r['delta_estimate']), k*diff)
            self.assertEqual(F(r['delta_pct']), scale*diff)
            if where != ZERO:
                self.assertEqual(diff > 0, int(r['dx_um'])+int(r['dz_um']) < 0)
            for side in SIDES:
                v = get('uncertainty', **site(r), **where, side=side)
                expected = 0 if where == ZERO else number(v, r['model']+'_cost')
                self.assertEqual(number(r, side+'_cost'), expected)
            self.assertEqual(number(r, 'section_cost'), cost(r, 'facing_cost far_cost'))
            for name, center, bounds in [('cost', scale, r), ('estimate_cost', k, old)]:
                term = 'scale' if name == 'cost' else 'factor'
                lo, hi = (number(bounds, key+'_'+term) for key in ('low', 'high'))
                flux = up(max(abs(lo), abs(hi))*number(r, 'section_cost'))
                normal = up(max(center-lo, hi-center)*sum(map(abs, changes)))
                gap = up(abs(center*(direct-diff)))
                if name == 'cost':
                    self.assertEqual((flux, normal, gap),
                                     tuple(number(r, a) for a in ('scaled_cost', 'scale_cost', 'residual')))
                self.assertEqual(number(r, name), up(flux+normal+gap))

    def test_all_scale_and_flow_corners_stay_inside_outward_limits(self):
        for r in table('summary', 383):
            raw = one('direct_observations', 375, **site(r))
            terms = get('response', **reading(r))
            a, b = F(terms['delta_facing']), F(terms['delta_far'])
            self.assertEqual(float(a-b), float(r['delta_contrast']))
            self.assertEqual(float(F(terms['delta_pct'])), float(r['delta_pct']))
            inputs = {}
            for name in ('factor', 'effect', 'facing', 'far'):
                inputs[name] = [number(raw, p+'_'+name) for p in ('low', 'high')]
            for k, e, f, g, sign in product(*inputs.values(), (-1, 1)):
                contrast = f-g+a-b+sign*number(terms, 'section_cost')
                estimate = k*contrast
                pct = 100*(estimate-e)/e
                self.assertTrue(number(r, 'low_estimate') <= estimate <= number(r, 'high_estimate'))
                self.assertTrue(number(r, 'low_pct') <= pct <= number(r, 'high_pct'))
                self.assertTrue(number(terms, 'low_scale') <= 100*k/e <= number(terms, 'high_scale'))
            for label, error in [('pct', 'cost'), ('estimate', 'estimate_cost')]:
                diff = F(terms['delta_'+label])
                c = number(terms, error)
                self.assertEqual(float(number(raw, label)+diff), float(r[label]))
                lo, hi = number(raw, 'low_'+label)+diff-c, number(raw, 'high_'+label)+diff+c
                self.assertEqual(number(r, 'low_'+label), below(lo) if c else lo)
                self.assertEqual(number(r, 'high_'+label), up(hi) if c else hi)

    def test_exact_strict_margins_including_both_miss_tests(self):
        for r in table('summary', 383):
            old = one('direct_observations', 375, **site(r))
            rates = get('response', **reading(r))
            delta, error = F(rates['delta_pct']), number(rates, 'cost')
            self.assertEqual((number(r, 'low_delta'), number(r, 'high_delta')),
                             (below(delta-error), up(delta+error)))
            self.assertEqual(r['change_sign'], 'zero' if delta == error == 0 else
                             'unresolved' if abs(delta) <= 4*error else
                             'positive' if delta > 0 else 'negative')
            decisions, strict = [], []
            for name, before, low, high in direct_margins(old):
                m = before+(delta if name == 'lower' else -delta)
                left, right = before-low+error, high-before+error
                q = get('conditions', **reading(r), margin=name)
                self.assertEqual(tuple(F(q[k]) for k in ('center', 'low', 'high')), (m, m-left, m+right))
                for side, distance in [('minus', left), ('plus', right)]:
                    self.assertEqual(m-4*distance, F(q[side]))
                    # Negating an interval exchanges its lower and upper deviations.
                    reverse = 'plus' if side == 'minus' else 'minus'
                    self.assertEqual(-m-4*distance, F(q['miss_'+reverse]))
                bound = 4*max(left, right)
                strict.append(m-bound)
                state = 'pass' if m > bound else 'fail' if -m > bound else 'unresolved'
                self.assertEqual(q['result'], state)
                decisions.append(state)
            self.assertEqual(number(r, 'strict_remaining'), below(min(strict)))
            self.assertEqual(r['decision'], 'fail' if 'fail' in decisions else
                             'unresolved' if 'unresolved' in decisions else 'pass')

    def test_preserve_every_unresolved_result(self):
        for model, count in [('paired', 48), ('separate', 10), ('shared', 50)]:
            group = matches('summary', model=model)
            self.assertEqual(Counter(r['decision'] for r in group),
                             Counter({'pass': count, 'unresolved': 50-count}))
        uncertain = matches('summary', model='paired', decision='unresolved')
        self.assertEqual([(r['case'], r['width_mm'], r['dx_um'], r['dz_um']) for r in uncertain],
                         [('lower', '0.0', '-1', '0'), ('lower', '0.0', '0', '-1')])
        self.assertGreater(number(uncertain[0], 'pct'), -1)
        self.assertLess(number(uncertain[1], 'pct'), -1)
        for r in uncertain:
            self.assertTrue(number(r, 'low_pct') < -1 < number(r, 'high_pct'))
