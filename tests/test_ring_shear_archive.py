"""Reconstruct the R382 checks with the standard library and archived data only."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import inf, nextafter, pi
import unittest

from tests.test_ring_gain_archive import (DOCS, FLOOR, METHODS, MID, ORIGINS, PREFIX, ROOT, SIDES,
                                          direct_margins, key, nodes, number, one, rows, site,
                                          table, up)

SIGN = {'facing': 1, 'far': -1}
TICK = F(1, 10**10)
CONTROL = F(1, 16)
MODELS = ('velocity', 'shared')


def trace(r):
    return {**key(r), 'origin': r['origin'], 'method': r['method']}


def weighted(r, prefix):
    return sum(number(w, prefix+'x')*number(v, 'uz_mm_s') for w, v in nodes(**site(r)))


def radius(r):
    return F(one('summary', 382, **site(r))['sufficient_k'])


class Measurements(unittest.TestCase):
    def test_frozen_plan_and_inputs(self):
        path = DOCS/'r382/inputs.sha256'
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),
                         '43165d1a73e4df41d421c752e1dc4638940a577446a48fe4b5d6ae8c3b21c4d3')
        entries = [line.split() for line in path.read_text().splitlines()]
        self.assertEqual((len(entries), len({p for h, p in entries})), (191, 191))
        self.assertIn('docs/physics-first/r382/PLAN.md', dict((p, h) for h, p in entries))
        for digest, name in entries:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), digest, name)

    def test_fixed_observations_and_decisions(self):
        direct = table('direct_observations', 375)
        self.assertEqual([r for r in direct if r['width_mm'] == '0.0'],
                         table('direct_observations', 376))
        counts = dict(circles=24, forward=40, changes=40, products=80, projections=40,
                      uncertainty=20, response=10, conditions=60, summary=10,
                      integrals=800, shifts=400)
        self.assertEqual({p.stem: len(table(p.stem, 382)) for p in (DOCS/'r382').glob('*.csv')},
                         counts)
        for old, r in zip(direct, table('summary', 382), strict=True):
            self.assertEqual(site(old), site(r))
            for name in ['release', 'phase_x', 'phase_z', 'h_mm', 'assumed_mm', 'pct',
                         'low_pct', 'high_pct']:
                self.assertEqual(old[name], r[name])
            self.assertEqual((r['release'], r['h_mm'], r['assumed_mm']), ('gap_high', '0.5', '0.5'))
            for n in [379, 380, 381]:
                previous = rows('summary', n, **site(r))
                self.assertEqual(len(previous), 2 if n == 380 else 1)
                for saved in previous:
                    self.assertEqual(saved['outcome'], 'sufficient')
                    self.assertEqual(saved['pct'], r['pct'])

    def test_section_products_and_loop_directions(self):
        for r in table('products', 382):
            sign = SIGN[r['side']]
            x, z = (one('products', 381, **trace(r), axis=a) for a in ('x', 'z'))
            self.assertEqual(int(r['sign']), sign)
            self.assertEqual(number(r, 'area'), -sign*number(x, 'signed_area'))
            self.assertGreater(number(r, 'area'), 0)
            self.assertEqual((r['x'], r['z']), (x['normal'], z['normal']))
            self.assertEqual(F(r['h']), -F(x['crossed']))
            if (r['origin'], r['method']) == ('peak', 'fine'):
                self.assertEqual(F(r['h']), weighted(r, r['side']+'_'))
            self.assertLess(sign*F(r['h']), 0)
            self.assertEqual((r['net'], r['loop']), (x['net'], x['loop']))
            for name, reference, field in [
                    ('h', F(r['h']), 'forward'),
                    ('net', F(r['x'])+F(r['z']), 'net'),
                    ('loop', sign*(F(z['crossed'])-F(r['h'])), 'loop')]:
                err = up(abs(reference-number(r, field)))
                self.assertEqual(number(r, name+'_error'), err)
                self.assertLess(err, F(1e-8))

    def test_address_contrasts_and_four_projections(self):
        for r in table('projections', 382):
            fields = dict(**site(r), origin=r['origin'], method=r['method'])
            old = one('projections', 381, **fields)
            self.assertEqual(int(r['nodes']), len(nodes(**site(r))))
            for s in SIDES:
                self.assertEqual(r[s], one('products', 382, **fields, side=s)['h'])
            h = weighted(r, PREFIX[r['origin'], r['method']])
            self.assertEqual(h, -F(old['minus_wx_uz']))
            self.assertEqual(h, F(r['facing'])-F(r['far']))
            self.assertEqual(h, F(r['contrast']))
            for a in ('x', 'z'):
                x, y = (one('products', 382, **fields, side=s)[a] for s in SIDES)
                self.assertEqual(F(r[a]), F(x)-F(y))

    def test_both_shears_on_each_stored_node(self):
        count = 0
        for r in table('summary', 382):
            b = radius(r)
            totals = {-b: F(0), b: F(0)}
            for w, v in nodes(**site(r)):
                x, z = number(v, 'ux_mm_s'), number(v, 'uz_mm_s')
                a, c = number(w, 'wx'), number(w, 'wz')
                before = a*x+c*z
                for k in totals:
                    velocity = a*(x+k*z)+c*z
                    shared = a*(x+k*z)+(c-k*a)*z
                    self.assertEqual(shared, before)
                    totals[k] += velocity-before
                count += 1
            h = F(one('response', 382, **site(r))['contrast'])
            self.assertEqual(totals, {-b: -b*h, b: b*h})
        self.assertEqual(count, 2266)


class Integrals(unittest.TestCase):
    def test_analytic_circle_from_integrated_derivatives(self):
        observed = set()
        for r in table('circles', 382):
            sign, k, g = int(r['sign']), F(r['k']), F(r['g'])
            observed.add((sign, r['method'], r['model'], k))
            self.assertEqual(g, k if r['model'] == 'shared' else 0)
            a = float(r['radius'])**2
            h = -sign*(6+3*a/4)
            area = pi*a
            net = area*(5+float(k-g)*h)
            loop = area*(11+9*a/4+sign*float(2*k-3*g-k*g*h))
            base = area*(11+9*a/4)
            for field, target in [('net', net), ('loop', loop), ('area', area),
                                  ('metric_loop', base if k == g else loop)]:
                self.assertAlmostEqual(float(r[field]), target, delta=1e-8)
            self.assertLess(float(r['mean_error']), 1e-8)
        self.assertEqual(observed, set(product((-1, 1), METHODS, MODELS, (0, -CONTROL, CONTROL))))

    def test_relabel_drift_and_element_checks(self):
        for name in ['circles', 'integrals']:
            for r in table(name, 382):
                for label in ('grid_error', 'area_error', 'pull_error', 'normal_error',
                              'rim_area_error', 'velocity_error', 'element_error', 'metric_error',
                              'relabeled', 'drift'):
                    self.assertTrue(0 <= float(r[label]) < 1e-8, label)

    def test_net_loop_and_metric_at_all_shears(self):
        tests = set()
        for r in table('integrals', 382):
            k, g = F(r['k']), F(r['g'])
            tests.add((*trace(r).values(), r['step'], r['model'], k))
            self.assertEqual(g, k if r['model'] == 'shared' else 0)
            ref = one('products', 382, **trace(r))
            sign = SIGN[r['side']]
            a, b, c = F(ref['x']), F(ref['z']), F(ref['h'])
            base, original = number(ref, 'net'), number(ref, 'loop')
            # Expand the integral using the sheared covector and the new tangent.
            net = base+k*c-g*c
            loop = original+sign*(k*b-g*(a+k*c))
            for name, before, expected in [('net', base, net), ('loop', original, loop)]:
                actual = number(r, name)
                self.assertEqual(float(r['predicted_'+name]), float(expected))
                self.assertEqual(float(r['delta_'+name]), float(actual-before))
                self.assertEqual(number(r, name+'_error'), up(abs(actual-expected)))
                self.assertLess(abs(actual-expected), F(1e-8))
            self.assertLess(abs(number(r, 'area')-number(ref, 'area')), F(1e-8))
            corrected = number(r, 'metric_loop')
            self.assertLess(abs(corrected-(original if k == g else loop)), F(1e-8))
            if g and abs(k) == CONTROL:
                self.assertGreater(abs(corrected-number(r, 'loop')), F(1, 1000))
            if k != g:
                self.assertLess(k*sign*number(r, 'delta_net'), 0)
        expected = set()
        for r in table('products', 382):
            b = radius(r)
            for model in MODELS:
                for step, k in [('zero', 0), ('bound', b), ('bound', -b),
                                ('control', CONTROL), ('control', -CONTROL)]:
                    expected.add((*trace(r).values(), step, model, k))
        self.assertEqual(tests, expected)

    def test_contrast_uses_the_same_shear_on_both_sections(self):
        seen = set()
        for r in table('shifts', 382):
            k, g = F(r['k']), F(r['g'])
            fields = {key: r[key] for key in ('case', 'width_mm', 'origin', 'method',
                                               'step', 'model', 'k', 'g')}
            seen.add(tuple(fields.values()))
            response = one('response', 382, **site(r))
            delta = {}
            for side in SIDES:
                actual = one('integrals', 382, **fields, side=side)
                value = one('products', 382, **trace(actual))
                d = delta[side] = number(actual, 'net')-number(value, 'net')
                self.assertEqual(float(d), float(r['delta_'+side]))
            points = F(response['scale'])*(delta['facing']-delta['far'])
            forecast = F(response['slope'])*(k-g)
            extra = number(response, 'total')*abs(k-g)
            self.assertEqual(float(points), float(r['points']))
            self.assertEqual(float(forecast), float(r['predicted']))
            self.assertEqual(number(r, 'sensitivity'), up(extra))
            self.assertEqual(number(r, 'error'), up(abs(points-forecast)))
            if k == g:
                self.assertEqual((forecast, extra), (0, 0))
                self.assertLess(abs(points), F(1e-8))
            else:
                self.assertGreater(k*points, 0)
                self.assertLess(abs(points-forecast), extra)
        self.assertEqual(len(seen), 400)


class Costs(unittest.TestCase):
    def test_every_forward_setting_including_coarse_orders(self):
        fields = ['fine', 'independent', 'relabeled', 'shifted', 'shifted_spline']
        for axis, orders in dict(source=(128, 256), radial=(8, 12), angular=(32, 64),
                                 digits=(5, 9), gauss=(4, 8)).items():
            fields.extend(f'{axis}_{n}' for n in orders)
        for r in table('forward', 382):
            prev = one('forward', 381, **key(r), origin=r['origin'], axis='x')
            gap = up(max(abs(number(r, a)+number(prev, a)) for a in fields))
            self.assertEqual(number(r, 'max_reversal_error'), gap)
            self.assertLess(gap, F(1e-8))
            for method in METHODS:
                p = one('products', 382, **key(r), origin=r['origin'], method=method)
                self.assertEqual(r[method], p['forward'])

    def test_forward_cost_for_each_origin(self):
        for r in table('changes', 382):
            v = one('forward', 382, **key(r), origin=r['origin'])

            def gap(field, other='fine'):
                return up(abs(number(v, field)-number(v, other)))

            terms = {axis: gap(f'{axis}_{order}') for axis, order in MID.items()}
            terms.update(floor=FLOOR, independent=gap('independent'), relabeled=gap('relabeled'),
                         drift=max(gap('shifted'), gap('shifted_spline', 'independent')))
            self.assertEqual({k: number(r, k) for k in terms}, terms)
            self.assertEqual(number(r, 'subtotal'), up(sum(terms.values())))
            self.assertTrue(all(x < FLOOR for k, x in terms.items() if k != 'floor'))

    def test_whole_joint_product_and_h_only_checks(self):
        for r in table('uncertainty', 382):
            prev = one('uncertainty', 381, **key(r))
            for name in ('norm', 'radius', 'speed', 'velocity_error', 'node', 'weight_cost',
                         'velocity_cost', 'cross_cost', 'product_cost'):
                self.assertEqual(r[name], prev[name])
            self.assertEqual(r['prior'], prev['total'])
            u, v, w = number(r, 'speed'), number(r, 'velocity_error'), F(r['norm'])
            dw, node = number(r, 'radius'), number(r, 'node')
            joint = up(up(u*dw)+up(max(w*v, 2*node))+up(dw*v))
            self.assertEqual(number(r, 'product_cost'), joint)
            origins = rows('changes', 382, **key(r))
            self.assertEqual({o['origin'] for o in origins}, set(ORIGINS))
            subtotal = max(number(o, 'subtotal') for o in origins)
            peak, line = (one('products', 382, **key(r), origin=o, method='fine') for o in ORIGINS)
            shift = up(abs(number(peak, 'forward')-number(line, 'forward')))
            forward = up(subtotal+shift+number(peak, 'h_error')+node)
            self.assertEqual(number(r, 'shift'), shift)
            self.assertEqual(number(r, 'residual'), number(peak, 'h_error'))
            self.assertEqual(number(r, 'subtotal'), subtotal)
            self.assertEqual(number(r, 'forward_cost'), forward)
            self.assertEqual(number(r, 'total'), max(joint, forward, number(prev, 'total')))
            self.assertGreater(-SIGN[r['side']]*F(peak['h']), 4*number(r, 'total'))

    def test_slope_scale_and_all_corners(self):
        for r in table('response', 382):
            raw = one('direct_observations', 375, **site(r))
            centers, direct, costs = [], [], []
            for side in SIDES:
                data = one('products', 382, **site(r), side=side, origin='peak', method='fine')
                charge = one('uncertainty', 382, **site(r), side=side)
                self.assertEqual(data['h'], r[side])
                self.assertEqual(charge['total'], r[side+'_cost'])
                centers.append(F(data['h']))
                direct.append(number(data, 'forward'))
                costs.append(number(charge, 'total'))
            a, b = centers
            scale = 100*number(raw, 'factor')/number(raw, 'effect')
            slope = scale*(a-b)
            self.assertEqual((F(r['scale']), F(r['contrast']), F(r['slope'])), (scale, a-b, slope))
            lo, hi = number(r, 'low_scale'), number(r, 'high_scale')
            total = up(sum(costs))
            flux = up(max(abs(lo), abs(hi))*total)
            drift = up(max(scale-lo, hi-scale)*(abs(a)+abs(b)))
            residual = up(abs(scale*(direct[0]-direct[1])-slope))
            self.assertEqual(F(r['forward_contrast']), direct[0]-direct[1])
            self.assertEqual(F(r['magnitude']), abs(a)+abs(b))
            self.assertEqual((number(r, 'flux_cost'), number(r, 'scaled_flux_cost'),
                              number(r, 'scale_cost'), number(r, 'identity_gap')),
                             (total, flux, drift, residual))
            self.assertEqual(number(r, 'total'), up(flux+drift+residual))
            self.assertGreater(slope, 4*number(r, 'total'))
            for factor, effect in product(('low_factor', 'high_factor'), ('low_effect', 'high_effect')):
                s = 100*number(raw, factor)/number(raw, effect)
                self.assertTrue(lo <= s <= hi < 0)
                for i, j in product((-1, 1), repeat=2):
                    changed = s*(a+i*costs[0]-(b+j*costs[1]))
                    self.assertLessEqual(abs(changed-slope), number(r, 'total'))


class StrictLimits(unittest.TestCase):
    def test_exact_open_cutoff_and_reported_decimal(self):
        for r in table('summary', 382):
            direct = one('direct_observations', 375, **site(r))
            c = one('response', 382, **site(r))
            h = weighted(r, 'w')
            slope = 100*number(direct, 'factor')*h/number(direct, 'effect')
            error = number(c, 'total')
            self.assertEqual(float(r['points_per_ppm']), float(slope/10**6))
            self.assertEqual(r['slope_cost'], c['total'])
            # Solve all four limiting equalities independently from the
            # two asymmetric deviations, without a rounded decision or search.
            limits = {}
            for name, m, l, u in direct_margins(direct):
                for side, deviation in [('minus', m-l), ('plus', u-m)]:
                    limits[name, side] = (m-4*deviation)/(abs(slope)+4*error)
            limit = min(limits.values())
            self.assertEqual(min(limits, key=limits.get), ('lower', 'minus'))
            self.assertEqual(r['limiting'], 'lower')
            self.assertEqual(r['worst_sign'], '-1')
            self.assertEqual(F(r['open_ppm']), limit*10**6)
            ticks = (limit.numerator*10**10-1)//limit.denominator
            self.assertEqual(F(r['sufficient_k']), ticks*TICK)
            self.assertEqual(F(r['sufficient_ppm']), ticks*F(1, 10**4))
            self.assertTrue(ticks*TICK < limit < (ticks+1)*TICK)
            self.assertEqual(r['outcome'], 'sufficient')
            self.assertEqual(r['next_decision'], 'outside sufficient bound')

    def test_shift_and_widen_each_signed_margin(self):
        for raw in table('direct_observations', 375):
            c = one('response', 382, **site(raw))
            summary = one('summary', 382, **site(raw))
            b = radius(raw)
            slope = F(c['slope'])
            d = number(c, 'total')
            radii = {'reported': b, 'cutoff': F(summary['open_ppm'])/10**6, 'next': b+TICK}
            for name, m, l, u in direct_margins(raw):
                for step, bound in radii.items():
                    r = one('conditions', 382, **site(raw), margin=name, step=step)
                    self.assertEqual((F(r['center']), F(r['low']), F(r['high'])), (m, l, u))
                    k = bound if name == 'upper' else -bound
                    self.assertEqual(F(r['worst_k']), k)
                    loss, extra = abs(k*slope), bound*d
                    self.assertEqual((F(r['loss']), F(r['extra'])), (loss, extra))
                    self.assertEqual((F(r['shifted']), F(r['shifted_low']), F(r['shifted_high'])),
                                     (m-loss, l-loss-extra, u-loss+extra))
                    self.assertEqual(r['shared'], 'sufficient')
                    for field, deviation in [('minus', m-l), ('plus', u-m)]:
                        self.assertEqual(F(r['shared_'+field]), m-4*deviation)
                        self.assertGreater(m-4*deviation, 0)
                        remaining = m-loss-4*(deviation+extra)
                        self.assertEqual(F(r['remaining_'+field]), remaining)
                        if (name, field) == ('lower', 'minus') and step == 'cutoff':
                            self.assertEqual(remaining, 0)
                            self.assertEqual(r['velocity_only'], 'excluded equality')
                        elif (name, field) == ('lower', 'minus') and step == 'next':
                            self.assertLess(remaining, 0)
                            self.assertEqual(r['velocity_only'], 'outside sufficient bound')
                        elif step == 'reported' or name == 'upper':
                            self.assertGreater(remaining, 0)
                            self.assertEqual(r['velocity_only'], 'sufficient')

    def test_two_signed_endpoints_and_all_numerical_corners(self):
        for raw in table('direct_observations', 375):
            slope = one('response', 382, **site(raw))
            bounds = list(direct_margins(raw))
            b = radius(raw)
            for k, delta in product((-b, b), (-1, 1)):
                for (name, m, l, u), direction in zip(bounds, (1, -1), strict=True):
                    central = m+direction*k*F(slope['slope'])
                    for endpoint in (l, u):
                        numerical = endpoint-m+direction*k*delta*number(slope, 'total')
                        self.assertGreater(central, 4*abs(numerical))
                        self.assertGreater(central+numerical, 0)

    def test_outward_summary_and_common_bound(self):
        bounds = []
        for r in table('summary', 382):
            prior = one('conditions', 382, **site(r), margin='lower', step='reported')
            following = one('conditions', 382, **site(r), margin='lower', step='next')
            for term, saved in [('loss', 'deterministic'), ('extra', 'added_sensitivity')]:
                self.assertEqual(number(r, saved), up(F(prior[term])))
            for term, saved in [('shared_minus', 'strict_room'), ('shared_minus', 'shared_remaining'),
                                ('remaining_minus', 'strict_remaining')]:
                self.assertEqual(float(r[saved]), nextafter(float(F(prior[term])), -inf))
            self.assertEqual(number(r, 'next_remaining'), up(F(following['remaining_minus'])))
            bounds.append((F(r['sufficient_ppm']), r['case'], r['width_mm']))
        self.assertEqual(min(bounds), (F('0.6378'), 'lower', '0.0'))
        self.assertEqual(max(bounds), (F('6.9088'), 'upper', '0.5'))
        common = min(bounds)[0]/10**6
        for r in table('summary', 382):
            slope = one('response', 382, **site(r))
            change = common*(F(slope['slope'])+4*number(slope, 'total'))
            self.assertGreater(number(r, 'strict_room'), change)
