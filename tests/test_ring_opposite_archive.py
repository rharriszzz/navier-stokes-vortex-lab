"""Reconstruct R384 independently with the standard library and the saved CSVs."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import pi
import unittest

from tests.test_ring_gain_archive import (DOCS, FLOOR, METHODS, ORIGINS, ROOT, SIDES,
                                          direct_margins, number, one, site, table, up)
from tests.test_ring_outline_archive import (LIMIT, OFFSETS, ZERO, below, get, position, reading,
                                             velocities, weights)


def data(name):
    return table(name, 384)


def current(name, r, **extra):
    return one(name, 384, **reading(r), **extra)


def offsets(r):
    return (int(r['dx_um']), int(r['dz_um']))


def where(r, side):
    sign = 1 if side == 'facing' else -1
    x, z = offsets(r)
    return dict(**site(r), side=side, dx_um=str(sign*x), dz_um=str(sign*z))


def section(r, side, origin='peak', method='fine'):
    return get('integrals', **where(r, side), origin=origin, method=method)


def net_flow(row):
    return F(row['x'])+F(row['z'])


class Inventory(unittest.TestCase):
    def test_frozen_inputs(self):
        path = DOCS/'r384/inputs.sha256'
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),
                         '9eccdc1521bf6dc07d5f32dca87a23c31e82d54d1f35ff6317b24c2f77e7bfd2')
        entries = [line.split() for line in path.read_text().splitlines()]
        paths = {p for _, p in entries}
        self.assertEqual((len(entries), len(paths)), (252, 252))
        for filename in ('r384/PLAN.md', 'r383/weights.csv', 'r383/integrals.csv',
                         'r383/uncertainty.csv', 'r379/velocities.csv'):
            self.assertIn('docs/physics-first/'+filename, paths)
        for digest, name in entries:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), digest, name)

    def test_only_these_assignments(self):
        inventory = dict(circles=40, forward=1200, projections=200, divided=50, cancellation=80,
                         conditions=200, response=100, summary=100, comparison=100)
        self.assertEqual({p.stem: len(data(p.stem)) for p in (DOCS/'r384').glob('*.csv')}, inventory)
        expected = [(r['case'], r['width_mm'], dx, dz, model)
                    for r in table('direct_observations', 375)
                    for dx, dz in OFFSETS for model in ('paired', 'separate')]
        for name in ('summary', 'response', 'comparison'):
            self.assertEqual([(r['case'], r['width_mm'], r['dx_um'], r['dz_um'], r['model'])
                              for r in data(name)], expected)
        for name in inventory.keys()-{'cancellation'}:
            for r in data(name):
                a, b = offsets(r)
                self.assertLessEqual(abs(a)+abs(b), 1)
                self.assertEqual((int(r['far_dx_um']), int(r['far_dz_um'])), (-a, -b))
                self.assertEqual((int(r['relative_dx_um']), int(r['relative_dz_um'])), (2*a, 2*b))

    def test_fixed_phases_original_bounds_and_common_controls(self):
        old = table('direct_observations', 375)
        self.assertEqual([r for r in old if r['width_mm'] == '0.0'], table('direct_observations', 376))
        for r in data('summary'):
            raw = one('direct_observations', 375, **site(r))
            self.assertEqual(r['baseline'], raw['pct'])
            self.assertEqual((r['h_mm'], r['assumed_mm']), ('0.5', '0.5'))
            for k in ('phase_x', 'phase_z'):
                self.assertEqual(r[k], raw[k])
            matched = get('summary', **site(r), **position(r), model='shared')
            for k in ('pct', 'low_pct', 'high_pct', 'estimate', 'low_estimate',
                      'high_estimate', 'decision'):
                self.assertEqual(raw[k], matched[k])
                if position(r) == ZERO:
                    self.assertEqual(r[k], raw[k])
            if position(r) == ZERO:
                for k in ('common', 'delta'):
                    self.assertEqual(F(section(r, 'facing')[k]), 0)
                    self.assertEqual(F(section(r, 'far')[k]), 0)

    def test_circles_with_identical_addresses(self):
        keys = set()
        for r in data('circles'):
            x, z = offsets(r)
            keys.add((x, z, r['width_mm'], r['method']))
            self.assertEqual(int(r['nodes']), 81)
            for k in ('expected', 'measured', 'weighted'):
                self.assertAlmostEqual(float(r[k]), pi*(4*x-8*z)/1000, delta=1e-8)
            for k in ('expected_loop_sum', 'measured_loop_sum'):
                self.assertAlmostEqual(float(r[k]), pi*(8*x+4*z)/1000, delta=1e-8)
            for k in ('net_error', 'loop_error', 'product_error', 'common_error', 'span_error',
                      'drift', 'relabeled', 'matched_error'):
                self.assertTrue(0 <= number(r, k) < LIMIT)
        self.assertEqual(len(keys), 40)


class SignedChecks(unittest.TestCase):
    def test_all_forward_settings_and_both_sections(self):
        seen = set()
        for r in data('forward'):
            previous = []
            for side in SIDES:
                key = {**where(r, side), 'origin': r['origin'], 'setting': r['setting']}
                seen.add(tuple(key.items()))
                item = get('forward', **key)
                previous.append(number(item, 'net'))
                self.assertEqual(number(r, side+'_error'), up(abs(previous[-1]-number(r, side))))
                self.assertLess(number(r, side+'_error'), LIMIT)
                self.assertLess(number(r, side+'_loop_error'), LIMIT)
            delta = number(r, 'facing')-number(r, 'far')
            self.assertEqual(float(r['contrast']), float(delta))
            self.assertEqual(number(r, 'contrast_error'), up(abs(delta-previous[0]+previous[1])))
            self.assertLess(number(r, 'contrast_error'), LIMIT)
        self.assertEqual(len(seen), 2400)

    def test_signed_projections_and_translation(self):
        self.assertEqual(Counter((r['origin'], r['method']) for r in data('projections')),
                         {k: 50 for k in product(ORIGINS, METHODS)})
        for r in data('projections'):
            branch = {k: r[k] for k in ('origin', 'method')}
            a, b = [section(r, s, **branch) for s in SIDES]
            net = net_flow(a)-net_flow(b)
            delta = F(a['delta'])-F(b['delta'])
            zero = F(get('projections', **site(r), **ZERO, **branch)['net'])
            self.assertEqual((F(r['net']), F(r['delta']), net-delta), (net, delta, zero))
            self.assertEqual(int(r['nodes']), len(velocities(**site(r))))
            common = number(a, 'common')-number(b, 'common')
            self.assertEqual(float(r['common_delta']), float(common))
            for field, expected in [('forward', net), ('direct_delta', delta),
                                    ('matched_net', zero), ('common_delta', delta)]:
                self.assertLess(abs(number(r, field)-expected), LIMIT)
            for k in ('net_error', 'delta_error', 'common_error', 'matched_error', 'matched_gap',
                      'drift', 'relabeled'):
                self.assertTrue(0 <= number(r, k) < LIMIT)

    def test_divided_weight_sum_at_each_address(self):
        for r in data('divided'):
            velocity = velocities(**site(r))
            dx, dz = offsets(r)
            t = F(dx+dz, 500)
            front = weights(r['case'], 'facing', str(dx), str(dz))
            far = weights(r['case'], 'far', str(-dx), str(-dz))
            a, b = [weights(r['case'], side, **ZERO) for side in SIDES]
            self.assertEqual(front.keys() | far.keys(), velocity.keys())
            self.assertEqual(len(velocity), int(r['nodes']))
            change = divided = distance = F(0)
            for k, u in velocity.items():
                z = (0, 0, 0, 0)
                for i in (0, 1):
                    df = front.get(k, z)[i]-a.get(k, z)[i]
                    db = far.get(k, z)[i]-b.get(k, z)[i]
                    difference = t*(front.get(k, z)[i+2]+far.get(k, z)[i+2])
                    change += (df-db)*u[i]
                    divided += difference*u[i]
                    distance += abs(df-db-difference)
            self.assertEqual(change, F(r['delta']))
            self.assertEqual(divided, F(r['divided']))
            self.assertEqual(up(distance), number(r, 'weight_error_mm'))
            self.assertEqual(up(abs(change-divided)), number(r, 'product_error'))
            self.assertLess(max(distance, abs(change-divided)), LIMIT)

    def test_cancellation_on_each_origin_and_projection(self):
        for r in data('cancellation'):
            branch = dict(**site(r), origin=r['origin'], method=r['method'])
            parts = []
            for sign, name in [('1', 'plus'), ('-1', 'minus')]:
                off = dict(dx_um=sign, dz_um='0') if r['axis'] == 'x' else dict(dx_um='0', dz_um=sign)
                common = get('projections', **branch, **off)
                other = one('projections', 384, **branch, **off)
                self.assertEqual((F(r['equal_'+name]), F(r['opposite_'+name])),
                                 (F(common['delta']), F(other['delta'])))
                parts.append((F(common['delta']), F(other['delta'])))
            (a, u), (b, v) = parts
            self.assertEqual(a+b, u+v)
            self.assertEqual(F(r['even_sum']), a+b)
            front, far = number(r, 'facing_span'), number(r, 'far_span')
            self.assertLess(abs(front-(u-b)), LIMIT)
            self.assertLess(abs(far-(b-v)), LIMIT)
            self.assertLess(abs(u-v-front-far), LIMIT)
            self.assertLess(abs(a-b-front+far), LIMIT)
            for k in ('loop_error', 'facing_error', 'far_error', 'equal_error', 'opposite_error'):
                self.assertLess(number(r, k), LIMIT)


class OutwardBudgets(unittest.TestCase):
    def test_select_costs_on_the_displaced_sides(self):
        for r in data('response'):
            for side in SIDES:
                fixed = {**site(r), 'side': side, **ZERO}
                base = get('uncertainty', **fixed)
                charged = get('uncertainty', **where(r, side))
                self.assertEqual(number(r, side+'_cost'), number(charged, r['model']+'_cost'))
                for name in ('radius', 'forward_cost'):
                    self.assertGreaterEqual(number(charged, name), FLOOR)
                if position(r) == ZERO:
                    self.assertEqual(number(r, side+'_cost'), 0)
                    continue
                node, speed, v = [number(charged, k) for k in ('node', 'speed', 'velocity_error')]
                self.assertEqual(node, number(one('direct_nodes', 375, **site(r), side=side),
                                              'full_charge'))
                for prefix in ('', 'divided_'):
                    radius = number(charged, prefix+'radius')
                    length = F(charged[prefix+'norm'])
                    cost = up(up(radius*speed)+up(max(length*v, 2*node))+up(radius*v))
                    self.assertEqual(cost, number(charged, prefix+'product_cost'))
                self.assertGreaterEqual(number(charged, 'divided_radius'),
                                        number(charged, 'radius')+number(base, 'radius'))
                direct = number(base, 'forward_cost')+number(charged, 'forward_cost')
                errors = number(charged, 'divided_error')+number(charged, 'common_error')
                product_cost = up(number(charged, 'divided_product_cost')/500)
                self.assertEqual(up(direct+product_cost+2*node+errors), number(charged, 'paired_cost'))
                self.assertEqual(up(number(base, 'endpoint')+number(charged, 'endpoint')),
                                 number(charged, 'separate_cost'))

    def test_signed_scaling_and_products(self):
        for r in data('response'):
            raw = one('direct_observations', 375, **site(r))
            kk, effect = number(raw, 'factor'), number(raw, 'effect')
            scale = 100*kk/effect
            self.assertEqual(F(r['scale']), scale)
            self.assertLess(scale, 0)
            a, b = (section(r, s) for s in SIDES)
            f, g = F(a['delta']), F(b['delta'])
            direct = number(a, 'common')-number(b, 'common')
            self.assertEqual((F(r['delta_facing']), F(r['delta_far']), F(r['direct'])), (f, g, direct))
            self.assertEqual(F(r['delta_pct']), scale*(f-g))
            self.assertEqual(F(r['delta_estimate']), kk*(f-g))
            total = up(number(r, 'facing_cost')+number(r, 'far_cost'))
            self.assertEqual(total, number(r, 'section_cost'))
            for bounds, key, center, name in ((r, 'scale', scale, 'cost'),
                                              (raw, 'factor', kk, 'estimate_cost')):
                lo, hi = (number(bounds, p+'_'+key) for p in ('low', 'high'))
                flux = up(max(abs(lo), abs(hi))*total)
                factor = up(max(center-lo, hi-center)*(abs(f)+abs(g)))
                residual = up(abs(center*(direct-f+g)))
                if bounds is r:
                    self.assertEqual((flux, factor, residual),
                                     tuple(number(r, k) for k in ('scaled_cost', 'scale_cost', 'residual')))
                self.assertEqual(number(r, name), up(flux+factor+residual))

    def test_all_corners_of_the_reference_and_both_flow_changes(self):
        for r in data('summary'):
            raw = one('direct_observations', 375, **site(r))
            q = current('response', r)
            bounds = [[number(raw, p+'_'+k) for p in ('low', 'high')]
                      for k in ('factor', 'effect', 'facing', 'far')]
            for side in SIDES:
                bounds.append([F(q['delta_'+side])+sign*number(q, side+'_cost') for sign in (-1, 1)])
            for k, e, a, b, f, g in product(*bounds):
                value = k*(a+f-b-g)
                pct = 100*(value-e)/e
                self.assertTrue(number(q, 'low_scale') <= 100*k/e <= number(q, 'high_scale'))
                self.assertTrue(number(r, 'low_estimate') <= value <= number(r, 'high_estimate'))
                self.assertTrue(number(r, 'low_pct') <= pct <= number(r, 'high_pct'))
                self.assertTrue(number(r, 'low_delta') <= 100*k*(f-g)/e <= number(r, 'high_delta'))
                self.assertTrue(number(r, 'low_delta_estimate') <= k*(f-g) <=
                                number(r, 'high_delta_estimate'))

    def test_centers_and_both_rounded_endpoints(self):
        for r in data('summary'):
            q = current('response', r)
            original = one('direct_observations', 375, **site(r))
            a, b = (section(r, side) for side in SIDES)
            for name, exact in [('facing', net_flow(a)), ('far', net_flow(b)), ('contrast', net_flow(a)-net_flow(b)),
                                ('delta_facing', F(a['delta'])), ('delta_far', F(b['delta'])),
                                ('delta_contrast', F(a['delta'])-F(b['delta']))]:
                self.assertEqual(float(r[name]), float(exact))
            for quantity, error, suffix in [('estimate', 'estimate_cost', '_estimate'),
                                            ('pct', 'cost', '')]:
                delta = F(q['delta_'+quantity])
                radius = number(q, error)
                self.assertEqual(float(r[quantity]), float(number(original, quantity)+delta))
                self.assertEqual(float(r['delta_'+quantity]), float(delta))
                for bound, sign, rounded in [('low_', -1, below), ('high_', 1, up)]:
                    change = delta+sign*radius
                    self.assertEqual(number(r, bound+'delta'+suffix), rounded(change))
                    limit = number(original, bound+quantity)+change
                    self.assertEqual(number(r, bound+quantity), rounded(limit) if radius else limit)

    def test_both_strict_tests_and_both_reverse_tests(self):
        for r in data('summary'):
            q = current('response', r)
            raw = one('direct_observations', 375, **site(r))
            delta, radius = F(q['delta_pct']), number(q, 'cost')
            expected_sign = ('zero' if radius == delta == 0 else 'unresolved' if abs(delta) <= 4*radius
                             else 'positive' if delta > 0 else 'negative')
            self.assertEqual(r['change_sign'], expected_sign)
            passed, missed = [], []
            for name, before, lo, hi in direct_margins(raw):
                condition = current('conditions', r, margin=name)
                center = before+(delta if name == 'lower' else -delta)
                left, right = before-lo+radius, hi-before+radius
                self.assertEqual(tuple(F(condition[k]) for k in ('low', 'center', 'high')),
                                 (center-left, center, center+right))
                # Test a direct fourfold distance from zero, independently of
                # the linear forms printed by the numerical implementation.
                limit = 4*max(left, right)
                state = 'pass' if center > limit else 'fail' if center < -limit else 'unresolved'
                self.assertEqual(state, condition['result'])
                self.assertEqual(tuple(F(condition[k]) for k in
                                      ('minus', 'plus', 'miss_minus', 'miss_plus')),
                                 (center-4*left, center-4*right, -center-4*right, -center-4*left))
                passed.append(center-limit)
                missed.append(-center-limit)
            self.assertEqual(number(r, 'strict_remaining'), below(min(passed)))
            result = 'pass' if min(passed) > 0 else 'fail' if max(missed) > 0 else 'unresolved'
            self.assertEqual(r['decision'], result)
            if result == 'unresolved':
                self.assertFalse(r['decision_clearance'])
            else:
                self.assertEqual(number(r, 'decision_clearance'), below(max(min(passed), max(missed))))


class Interpretation(unittest.TestCase):
    def test_exact_reversal_against_equal_assignment(self):
        for r in data('comparison'):
            equal = get('summary', **reading(r))
            other = current('summary', r)
            old, new = get('response', **reading(r)), current('response', r)
            for name, source, response in [('equal_', equal, old), ('opposite_', other, new)]:
                for k, field in [('decision', 'decision'), ('change', 'delta_pct'), ('pct', 'pct'),
                                 ('low', 'low_pct'), ('high', 'high_pct')]:
                    self.assertEqual(r[name+k], source[field])
                self.assertEqual(r[name+'cost'], response['cost'])
            self.assertEqual(old['delta_facing'], new['delta_facing'])
            self.assertEqual(F(r['far_span']), F(old['delta_far'])-F(new['delta_far']))
            self.assertEqual(F(r['shift_points']), F(new['delta_pct'])-F(old['delta_pct']))
            self.assertEqual(F(r['shift_points']), F(r['far_span'])*F(new['scale']))

    def test_magnitude_ratios_outward_even_when_unresolved(self):
        for r in data('comparison'):
            a, b = [abs(F(t['delta_pct'])) for t in (get('response', **reading(r)),
                                                      current('response', r))]
            x, y = 4*number(r, 'equal_cost'), 4*number(r, 'opposite_cost')
            self.assertEqual(number(r, 'strict_advantage'), below(max(0, b-y)-a-x))
            if a == 0:
                self.assertEqual(position(r), ZERO)
                self.assertFalse(any(r[k] for k in ('ratio', 'low_ratio', 'high_ratio')))
                continue
            self.assertEqual(float(r['ratio']), float(b/a))
            self.assertEqual(number(r, 'low_ratio'), below(max(0, b-y)/(a+x)))
            if a > x:
                self.assertEqual(number(r, 'high_ratio'), up((b+y)/(a-x)))
            else:
                self.assertFalse(r['high_ratio'])
            if r['model'] == 'paired':
                self.assertGreater(b-y, 28*(a+x))
                self.assertGreater(number(r, 'strict_advantage'), 0)

    def test_by_assignment_and_both_ways_to_charge(self):
        totals = Counter()
        for r in data('summary'):
            if position(r) == ZERO:
                self.assertEqual(r['decision'], 'pass')
                continue
            x, z = offsets(r)
            totals[r['model'], r['decision']] += 1
            if r['model'] == 'paired':
                self.assertEqual(r['decision'], 'fail' if x+z < 0 else 'pass')
                self.assertGreater(number(r, 'decision_clearance'), F(47, 100))
                self.assertLess(number(r, 'delta_facing')*number(r, 'delta_far'), 0)
                self.assertEqual(number(r, 'pct') > 0, z == 1)
            else:
                self.assertEqual(r['decision'], 'fail' if z == -1 else 'unresolved')
        self.assertEqual(totals, {('paired', 'pass'): 20, ('paired', 'fail'): 20,
                                  ('separate', 'fail'): 10, ('separate', 'unresolved'): 30})

    def test_earlier_unresolved_results_still_unresolved(self):
        previous = [r for r in data('comparison') if r['model'] == 'paired' and position(r) != ZERO]
        self.assertEqual(Counter((r['equal_decision'], r['opposite_decision']) for r in previous),
                         {('pass', 'pass'): 20, ('pass', 'fail'): 18, ('unresolved', 'fail'): 2})
        self.assertEqual([(r['case'], r['width_mm'], offsets(r)) for r in previous
                          if r['equal_decision'] == 'unresolved'],
                         [('lower', '0.0', (-1, 0)), ('lower', '0.0', (0, -1))])
