"""Audit R385 with the standard library and the CSVs, independently of the driver."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import pi
import unittest

from tests.test_ring_gain_archive import (DOCS, FLOOR, ROOT, SIDES,
                                          direct_margins, number, one, site, table, up)
from tests.test_ring_outline_archive import LIMIT, OFFSETS, ZERO, below, get, velocities, weights

O, L, R, D, U = OFFSETS
MODELS = ('paired', 'separate')
EDGES = ('low', 'high')


def data(name):
    return table(name, 385)


def pair(r):
    return tuple((r[p+'dx_um'], r[p+'dz_um']) for p in ('', 'far_'))


def section(r, side, name='integrals', **extra):
    x, z = pair(r)[SIDES.index(side)]
    return get(name, **site(r), side=side, dx_um=x, dz_um=z, **extra)


def where(r):
    return r['case'], r['width_mm']


def key(r):
    return (*where(r), *pair(r), r['model'])


@lru_cache(None)
def index(name):
    items = {key(r)+((r['margin'],) if 'margin' in r else ()): r for r in data(name)}
    if len(items) != len(data(name)):
        raise ValueError('duplicate case')
    return items


class Inventory(unittest.TestCase):
    def test_frozen_plan_and_all_inputs(self):
        path = DOCS/'r385/inputs.sha256'
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),
                         '99927b9dab2f2891226c73d279d04714b32ac8d64c6e190f23be9281a8bac393')
        entries = [line.split() for line in path.read_text().splitlines()]
        paths = {name for digest, name in entries}
        self.assertEqual((len(entries), len(paths)), (276, 276))
        for relative in ('r385/PLAN.md', 'r383/weights.csv', 'r383/uncertainty.csv',
                         'r383/integrals.csv', 'r384/summary.csv', 'r379/velocities.csv'):
            self.assertIn('docs/physics-first/'+relative, paths)
        for digest, name in entries:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), digest, name)

    def test_exact_inventory_in_original_reading_order(self):
        sizes = dict(circles=200, forward=6000, translations=200, projections=1000, divided=250,
                     response=500, conditions=1000, summary=500, cancellation=500, pairs=50)
        self.assertEqual({p.stem: len(data(p.stem)) for p in (DOCS/'r385').glob('*.csv')}, sizes)
        self.assertEqual(sum(sizes.values()), 10200)
        original = table('direct_observations', 375)
        self.assertEqual([r for r in original if r['width_mm'] == '0.0'], table('direct_observations', 376))
        expected = [(*where(r), a, b, m) for r in original
                    for a, b, m in product(OFFSETS, OFFSETS, MODELS)]
        for name in ('summary', 'response', 'cancellation'):
            self.assertEqual(list(index(name)), expected)
        self.assertEqual(list(index('conditions')),
                         [(*k, tail) for k in expected for tail in ('lower', 'upper')])

    def test_displacements_and_partition(self):
        for name in ('pairs', 'summary', 'response', 'conditions', 'cancellation',
                     'projections', 'divided', 'circles'):
            for r in data(name):
                a, b = pair(r)
                self.assertIn(a, OFFSETS)
                self.assertIn(b, OFFSETS)
                for axis, x, y in zip(('x', 'z'), a, b, strict=True):
                    self.assertEqual(2*number(r, 'mean_d'+axis+'_um'), int(x)+int(y))
                    self.assertEqual(int(r['relative_d'+axis+'_um']), int(x)-int(y))
                group = ('zero' if a == b == O else 'far_only' if a == O else
                         'facing_only' if b == O else 'equal' if a == b else
                         'different_axes' if (a[0] == '0') != (b[0] == '0') else 'opposite')
                self.assertEqual(r['group'], group)

    def test_full_recovery_of_all_nine_old_cases(self):
        for name in ('summary', 'response', 'conditions'):
            seen = set()
            for stage in (383, 384):
                for old in table(name, stage):
                    if old['model'] == 'shared':
                        continue
                    a = old['dx_um'], old['dz_um']
                    b = a if stage == 383 else tuple(str(-int(x)) for x in a)
                    k = (*where(old), a, b, old['model'])
                    seen.add(k)
                    r = index(name)[k+((old['margin'],) if name == 'conditions' else ())]
                    self.assertEqual(old, {field: r[field] for field in old})
            self.assertEqual(len(seen), 180)

    def test_original_grid_matched_control_and_charged_baseline(self):
        for r in data('summary'):
            orig = one('direct_observations', 375, **site(r))
            self.assertEqual(r['baseline'], orig['pct'])
            self.assertEqual((r['h_mm'], r['assumed_mm']), ('0.5', '0.5'))
            for k in ('phase_x', 'phase_z', 'h_mm', 'assumed_mm'):
                self.assertEqual(r[k], orig[k])
            a, b = pair(r)
            shared = get('summary', **site(r), model='shared', dx_um=a[0], dz_um=a[1])
            for k in ('pct', 'low_pct', 'high_pct', 'estimate', 'low_estimate',
                      'high_estimate', 'decision'):
                self.assertEqual(shared[k], orig[k])
                if a == b == O:
                    self.assertEqual(r[k], orig[k])


class Integrals(unittest.TestCase):
    def test_translated_unit_disks_keep_even_terms(self):
        seen = set()
        for r in data('circles'):
            a, b = pair(r)
            seen.add((a, b, r['method'], r['width_mm']))
            self.assertEqual(int(r['nodes']), 81)

            def disk(d):
                x, z = (F(n)/1000 for n in d)
                return 2*x-4*z+3*x*x+3*z*z, 4*x+2*z+3*x*x+6*z*z

            f, b1 = disk(a), disk(b)
            for k in ('expected', 'weighted', 'direct', 'common'):
                self.assertAlmostEqual(float(r[k]), pi*float(f[0]-b1[0]), delta=1e-8)
            for k in ('expected_loop_sum', 'loop_sum'):
                self.assertAlmostEqual(float(r[k]), pi*float(f[1]-b1[1]), delta=1e-8)
            for k in ('net_error', 'loop_error', 'product_error', 'common_error',
                      'drift', 'relabeled', 'matched_error'):
                self.assertTrue(0 <= number(r, k) < LIMIT)
        self.assertEqual(seen, set(product(OFFSETS, OFFSETS, ('angular', 'spline'),
                                           ('0.0', '0.1875', '0.46875', '0.5'))))

    def test_every_forward_pair_and_its_four_corners(self):
        # Recover the individual direct values from the R384 replay, where the
        # far offset was reversed. Compare with R383's other interpolator.
        prior = {}
        for r in table('forward', 384):
            for side, d in zip(SIDES, pair(r), strict=True):
                prior[where(r), r['origin'], r['setting'], side, d] = r
        self.assertEqual(len(prior), 2400)
        groups = defaultdict(dict)
        for r in data('forward'):
            g = where(r), r['origin'], r['setting']
            old = []
            for side, d in zip(SIDES, pair(r), strict=True):
                previous = prior[(*g, side, d)]
                self.assertEqual(r[side], previous[side])
                raw = section(r, side, 'forward', origin=r['origin'], setting=r['setting'])
                old.append(number(raw, 'net'))
                self.assertEqual(up(abs(number(r, side)-old[-1])), number(r, side+'_error'))
                self.assertEqual(r[side+'_loop_error'], previous[side+'_loop_error'])
                self.assertLess(number(r, side+'_loop_error'), LIMIT)
                self.assertLess(number(r, side+'_error'), LIMIT)
            net = number(r, 'facing')-number(r, 'far')
            self.assertEqual(float(net), float(r['contrast']))
            self.assertEqual(number(r, 'contrast_error'), up(abs(net-old[0]+old[1])))
            self.assertLess(number(r, 'contrast_error'), LIMIT)
            groups[g][pair(r)] = r
        self.assertEqual(len(groups), 240)
        for rows in groups.values():
            self.assertEqual(set(rows), set(product(OFFSETS, repeat=2)))
            for (a, b), r in rows.items():
                mixed = sum(sign*number(rows[p], 'contrast') for sign, p in
                            [(1, (a, b)), (-1, (a, O)), (-1, (O, b)), (1, (O, O))])
                self.assertEqual(number(r, 'corner_error'), up(abs(mixed)))
                self.assertLess(abs(mixed), LIMIT)

    def test_translation_drift_and_integer_relabeling(self):
        seen = set()
        for r in data('translations'):
            fields = {k: r[k] for k in ('origin', 'method', 'dx_um', 'dz_um')}
            seen.add((where(r), *fields.values()))
            old = one('projections', 384, **site(r), **fields)
            self.assertEqual(r['matched_net'], old['matched_net'])
            original = get('projections', **site(r), **ZERO, origin=r['origin'], method=r['method'])
            self.assertLess(abs(F(original['net'])-number(r, 'baseline')), LIMIT)
            self.assertLess(abs(F(original['net'])-number(r, 'matched_net')), LIMIT)
            for field in ('matched_error', 'matched_gap', 'drift', 'relabeled'):
                self.assertTrue(0 <= number(r, field) < LIMIT)
        self.assertEqual(len(seen), 200)

    def test_projections_against_sections_and_exact_mixed_difference(self):
        groups = defaultdict(dict)
        for r in data('projections'):
            basis = dict(origin=r['origin'], method=r['method'])
            f, b = (section(r, side, **basis) for side in SIDES)
            net = F(f['x'])+F(f['z'])-F(b['x'])-F(b['z'])
            delta = F(f['delta'])-F(b['delta'])
            old = get('projections', **site(r), **ZERO, **basis)
            self.assertEqual(net-delta, F(old['net']))
            self.assertEqual((F(r['net']), F(r['delta'])), (net, delta))
            self.assertEqual(int(r['nodes']), len(velocities(**site(r))))
            for k, target in [('forward', net), ('forward_delta', delta), ('common_delta', delta)]:
                self.assertLess(abs(number(r, k)-target), LIMIT)
            for field in ('net_error', 'delta_error', 'common_error', 'prior_error'):
                self.assertTrue(0 <= number(r, field) < LIMIT)
            groups[where(r), *basis.values()][pair(r)] = r
        self.assertEqual(len(groups), 40)
        for rows in groups.values():
            self.assertEqual(len(rows), 25)
            for (a, b), r in rows.items():
                left = F(r['net'])-F(rows[a, O]['net'])
                right = F(rows[O, b]['net'])-F(rows[O, O]['net'])
                self.assertEqual((left-right, F(r['corner'])), (0, 0))

    def test_signed_divided_products_at_all_native_addresses(self):
        seen = set()
        for r in data('divided'):
            a, b = pair(r)
            seen.add((where(r), a, b))
            v = velocities(**site(r))
            w, u = (weights(r['case'], s, *d) for s, d in zip(SIDES, (a, b), strict=True))
            w0, u0 = (weights(r['case'], s, *O) for s in SIDES)
            self.assertEqual((w.keys(), u.keys()), (w0.keys(), u0.keys()))
            self.assertEqual(w.keys() | u.keys(), v.keys())
            self.assertEqual(int(r['nodes']), len(v))
            change = divided = distance = F(0)
            t, h = (F(int(x)+int(z), 500) for x, z in (a, b))
            z = (0, 0, 0, 0)
            for k, velocity in v.items():
                f, g = w.get(k, z), u.get(k, z)
                for i in (0, 1):
                    first = f[i]-w0.get(k, z)[i]
                    second = g[i]-u0.get(k, z)[i]
                    exact = first-second
                    q = t*f[i+2]-h*g[i+2]
                    distance += abs(q-exact)
                    change += exact*velocity[i]
                    divided += q*velocity[i]
            self.assertEqual((change, divided), (F(r['delta']), F(r['divided'])))
            self.assertEqual((up(distance), up(abs(change-divided))),
                             (number(r, 'weight_error_mm'), number(r, 'product_error')))
            self.assertLess(max(distance, abs(change-divided)), LIMIT)
        self.assertEqual(len(seen), 250)


class Uncertainty(unittest.TestCase):
    def test_all_section_costs_including_fixed_sides(self):
        seen = set()
        for r in data('response'):
            for side, d in zip(SIDES, pair(r), strict=True):
                issued = number(r, side+'_cost')
                term = section(r, side, 'uncertainty')
                self.assertEqual(issued, number(term, r['model']+'_cost'))
                self.assertEqual(issued == 0, d == O)
                if (where(r), side, d) in seen:
                    continue
                seen.add((where(r), side, d))
                original = get('uncertainty', **site(r), side=side, **ZERO)
                speed, v, node = (number(term, k) for k in ('speed', 'velocity_error', 'node'))
                source = one('direct_nodes', 375, **site(r), side=side)
                self.assertEqual(node, number(source, 'full_charge'))
                prior = max(FLOOR, number(term, 'original_cost'))
                self.assertGreaterEqual(number(term, 'forward_cost'), prior)
                self.assertGreaterEqual(number(term, 'radius'), FLOOR)
                for prefix in ('', 'divided_'):
                    radius, length = number(term, prefix+'radius'), F(term[prefix+'norm'])
                    charge = 0 if prefix and d == O else 2*node
                    terms = (up(radius*speed), up(max(length*v, charge)), up(radius*v))
                    self.assertEqual(terms, tuple(number(term, prefix+k)
                                     for k in ('weight_cost', 'velocity_cost', 'cross_cost')))
                    self.assertEqual(up(sum(terms)), number(term, prefix+'product_cost'))
                self.assertEqual(number(term, 'endpoint'), max(number(term, k) for k in
                                 ('forward_cost', 'prior', 'product_cost')))
                if d != O:
                    self.assertGreaterEqual(number(term, 'divided_radius'),
                                            number(term, 'radius')+number(original, 'radius'))
                    separate = up(number(term, 'endpoint')+number(original, 'endpoint'))
                    fixed = 2*node+number(original, 'forward_cost')
                    change = sum(number(term, k) for k in ('forward_cost', 'divided_error', 'common_error'))
                    paired = up(fixed+change+up(number(term, 'divided_product_cost')/500))
                    self.assertEqual((number(term, 'paired_cost'), number(term, 'separate_cost')),
                                     (paired, separate))
        self.assertEqual(len(seen), 100)

    def test_signed_changes_normalization_and_charged_endpoints(self):
        for q in data('response'):
            r = index('summary')[key(q)]
            raw = one('direct_observations', 375, **site(q))
            k, e = number(raw, 'factor'), number(raw, 'effect')
            scale = 100*k/e
            self.assertEqual(scale, F(q['scale']))
            self.assertLess(scale, 0)
            front, back = (section(q, s, origin='peak', method='fine') for s in SIDES)
            f, b = (F(t['x'])+F(t['z']) for t in (front, back))
            x, y = F(front['delta']), F(back['delta'])
            direct = number(front, 'common')-number(back, 'common')
            self.assertEqual((F(q['direct']), F(q['delta_facing']), F(q['delta_far'])), (direct, x, y))
            cols = ('facing', 'far', 'contrast', 'delta_facing', 'delta_far', 'delta_contrast')
            self.assertEqual([float(r[c]) for c in cols], list(map(float, (f, b, f-b, x, y, x-y))))
            charge = up(number(q, 'facing_cost')+number(q, 'far_cost'))
            self.assertEqual(charge, number(q, 'section_cost'))
            for name, bounds, param, center, cost_key, delta_key in [
                    ('pct', q, 'scale', scale, 'cost', 'delta'),
                    ('estimate', raw, 'factor', k, 'estimate_cost', 'delta_estimate')]:
                lo, hi = (number(bounds, p+'_'+param) for p in EDGES)
                parts = (up(max(abs(lo), abs(hi))*charge),
                         up(max(center-lo, hi-center)*(abs(x)+abs(y))),
                         up(abs(center*(direct-x+y))))
                if name == 'pct':
                    self.assertEqual(parts, tuple(number(q, t) for t in
                                                  ('scaled_cost', 'scale_cost', 'residual')))
                cost = up(sum(parts))
                change = center*(x-y)
                self.assertEqual((number(q, cost_key), F(q['delta_'+name])), (cost, change))
                self.assertEqual(float(r['delta_'+name]), float(change))
                self.assertEqual(float(r[name]), float(number(raw, name)+change))
                for p, sign, rounded in [('low_', -1, below), ('high_', 1, up)]:
                    delta = change+sign*cost
                    expected = number(raw, p+name)+delta
                    self.assertEqual(number(r, p+delta_key), rounded(delta))
                    self.assertEqual(number(r, p+name), rounded(expected) if cost else expected)

    def test_every_reference_and_flow_corner(self):
        # Check the joint endpoints without reconstructing the error budget.
        count = 0
        for r in data('summary'):
            q = index('response')[key(r)]
            raw = one('direct_observations', 375, **site(r))
            varying = [tuple(number(raw, p+'_'+k) for p in EDGES)
                       for k in ('factor', 'effect', 'facing', 'far')]
            for side in SIDES:
                varying.append(tuple(F(q['delta_'+side])+sign*number(q, side+'_cost')
                                     for sign in (-1, 1)))
            intervals = [(number(row, 'low_'+name), number(row, 'high_'+name)) for row, name in
                         [(q, 'scale'), (r, 'delta_estimate'), (r, 'delta'), (r, 'estimate'), (r, 'pct')]]
            for k, e, f, b, x, y in product(*varying):
                change = k*(x-y)
                total = k*(f-b)+change
                targets = 100*k/e, change, 100*change/e, total, 100*(total-e)/e
                for (lo, hi), value in zip(intervals, targets, strict=True):
                    self.assertTrue(lo <= value <= hi, key(r))
                count += 1
        self.assertEqual(count, 32000)

    def test_both_strict_tests_both_margins_both_directions(self):
        for r in data('summary'):
            q = index('response')[key(r)]
            raw = one('direct_observations', 375, **site(r))
            delta, cost = F(q['delta_pct']), number(q, 'cost')
            sign = ('zero' if cost == delta == 0 else 'unresolved' if abs(delta) <= 4*cost
                    else 'negative' if delta < 0 else 'positive')
            self.assertEqual(r['change_sign'], sign)
            positive, negative = [], []
            for name, original, lo, hi in direct_margins(raw):
                m = original+(delta if name == 'lower' else -delta)
                left, right = original-lo+cost, hi-original+cost
                row = index('conditions')[(*key(r), name)]
                self.assertEqual(tuple(F(row[k]) for k in ('center', 'low', 'high')),
                                 (m, m-left, m+right))
                self.assertEqual(tuple(F(row[k]) for k in ('minus', 'plus', 'miss_minus', 'miss_plus')),
                                 (m-4*left, m-4*right, -m-4*right, -m-4*left))
                # Use the largest distance to either endpoint in place of the
                # two printed linear forms. Equality leaves the sign open.
                radius = 4*max(left, right)
                state = 'pass' if m > radius else 'fail' if m < -radius else 'unresolved'
                self.assertEqual(row['result'], state)
                positive.append(m-radius)
                negative.append(-m-radius)
            proof = max(min(positive), max(negative))
            self.assertEqual(number(r, 'strict_remaining'), below(min(positive)))
            verdict = 'pass' if min(positive) > 0 else 'fail' if max(negative) > 0 else 'unresolved'
            self.assertEqual(r['decision'], verdict)
            if proof > 0:
                self.assertEqual(number(r, 'decision_clearance'), below(proof))
            else:
                self.assertEqual(r['decision_clearance'], '')


class Interpretation(unittest.TestCase):
    def test_cancellation_against_both_constituents_and_original_bias(self):
        results, terms = index('summary'), index('response')
        hidden = Counter()
        for r in data('cancellation'):
            a, b = pair(r)
            k = key(r)
            front = (*where(r), a, O, r['model'])
            back = (*where(r), O, b, r['model'])
            x, y = (F(terms[t]['delta_pct']) for t in (front, back))
            self.assertEqual((x, y, x+y), tuple(F(r[c]) for c in
                             ('facing_points', 'far_points', 'total_points')))
            self.assertEqual(x+y, F(terms[k]['delta_pct']))
            direction = ('zero' if a == b == O else 'single' if O in (a, b) else
                         'reinforce' if x*y > 0 else 'cancel')
            self.assertEqual(r['direction'], direction)
            states = tuple(results[t]['decision'] for t in (front, back, k))
            self.assertEqual(states, (r['facing_alone'], r['far_alone'], r['decision']))
            radius = 4*number(terms[k], 'cost')
            lo, hi = abs(x+y)-radius, abs(x+y)+radius
            self.assertEqual((number(r, 'low_magnitude'), number(r, 'high_magnitude')),
                             (below(max(0, lo)), up(hi)))
            passing = states[2] == 'pass'
            single = passing and 'fail' in states[:2]
            bias = passing and lo > 1
            self.assertEqual(r['single_unresolved'], str(passing and 'unresolved' in states[:2]))
            self.assertEqual(r['hides_single_miss'], str(single))
            self.assertEqual(r['hides_large_change'], str(bias))
            if single:
                self.assertLess(x*y, 0)
                hidden['single', r['group']] += 1
            if bias:
                self.assertLess(number(results[k], 'baseline'), 0)
                self.assertGreater(x+y-radius, F('1.05354'))
                hidden['bias', r['group']] += 1
            self.assertFalse(single and bias)
        self.assertEqual(hidden, {('single', 'equal'): 38, ('single', 'different_axes'): 20,
                                  ('bias', 'opposite'): 10, ('bias', 'different_axes'): 20})

    def test_observed_order_for_every_pair_including_the_two_close_calls(self):
        order = (D, L, O, R, U)
        unresolved = []
        for r in data('summary'):
            if r['model'] != 'paired':
                continue
            a, b = pair(r)
            if r['decision'] == 'unresolved':
                unresolved.append((where(r), a, b))
                continue
            expected = 'fail' if order.index(a) < order.index(b) else 'pass'
            self.assertEqual(r['decision'], expected)
            if expected == 'fail':
                self.assertLess(number(r, 'high_pct'), -1)
            if a != b:
                self.assertGreater(number(r, 'decision_clearance'), F('0.07083'))
        self.assertEqual(unresolved, [(('lower', '0.0'), d, d) for d in (L, D)])

    def test_vertical_effect_dominates_across_different_axes(self):
        singles = Counter()
        for r in data('cancellation'):
            if r['model'] != 'paired':
                continue
            a, b = pair(r)
            if r['group'] == 'different_axes':
                vertical = r['facing_alone'] if a in (D, U) else r['far_alone']
                self.assertEqual(r['decision'], vertical)
                self.assertGreater(number(r, 'low_magnitude'), F('.25030'))
            elif r['group'] in ('facing_only', 'far_only'):
                d = b if a == O else a
                if d in (D, U):
                    self.assertGreater(number(r, 'low_magnitude'), F('.65502'))
                else:
                    self.assertLess(number(r, 'high_magnitude'), F('.40762'))
                singles[r['group'], d] += 1
        self.assertEqual(singles, {k: 10 for k in product(('facing_only', 'far_only'), (D, L, R, U))})

    def test_counts_and_signed_ranges_for_the_figure(self):
        rows = defaultdict(list)
        for r in data('summary'):
            rows[*pair(r), r['model']].append(r)
        self.assertEqual([(*pair(r), r['model']) for r in data('pairs')],
                         list(product(OFFSETS, OFFSETS, MODELS)))
        for item in data('pairs'):
            group = rows[*pair(item), item['model']]
            self.assertEqual(len(group), 10)
            for col, state in [('passes', 'pass'), ('misses', 'fail'), ('unresolved', 'unresolved')]:
                self.assertEqual(int(item[col]), sum(r['decision'] == state for r in group))
            for col, fn in [('min_pct', min), ('max_pct', max)]:
                self.assertEqual(number(item, col), fn(number(r, 'pct') for r in group))
            limits = [float(r['decision_clearance']) for r in group if r['decision_clearance']]
            self.assertEqual(item['min_clearance'], str(min(limits)) if limits else '')
            for flag in ('hides_single_miss', 'hides_large_change', 'single_unresolved'):
                self.assertEqual(int(item[flag]), sum(index('cancellation')[key(r)][flag] == 'True'
                                                      for r in group))

    def test_totals_and_separate_charges_never_reverse_a_decision(self):
        totals = defaultdict(Counter)
        for r in data('summary'):
            totals[r['model'], r['group']][r['decision']] += 1
            if r['model'] == 'separate':
                primary = index('summary')[(*key(r)[:-1], 'paired')]
                for field in ('pct', 'estimate', 'delta_pct', 'delta_estimate'):
                    self.assertEqual(primary[field], r[field])
                self.assertLessEqual(number(r, 'low_pct'), number(primary, 'low_pct'))
                self.assertGreaterEqual(number(r, 'high_pct'), number(primary, 'high_pct'))
                self.assertIn(r['decision'], ('unresolved', primary['decision']))
        for model, expected in [('paired', [(10, 0, 0), (38, 0, 2), (20, 20, 0),
                                           (20, 20, 0), (20, 20, 0), (40, 40, 0)]),
                                ('separate', [(10, 0, 0), (0, 0, 40), (0, 10, 30),
                                              (16, 10, 14), (15, 7, 18), (0, 8, 72)])]:
            for group, counts in zip(('zero', 'equal', 'opposite', 'facing_only', 'far_only',
                                       'different_axes'), expected, strict=True):
                self.assertEqual(tuple(totals[model, group][state] for state in
                                       ('pass', 'fail', 'unresolved')), counts)

    def test_resolved_single_misses_under_both_models(self):
        singles = [r for r in data('summary') if r['model'] == 'separate'
                   and r['group'] in ('facing_only', 'far_only') and r['decision'] == 'fail']
        self.assertEqual(Counter(map(pair, singles)), {(D, O): 10, (O, U): 7})
