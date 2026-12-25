"""Audit R380 from the CSVs using only the standard library."""
import csv
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import inf, nextafter
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT/'docs/physics-first'
SIDES = ('facing', 'far')
AXES = ('x', 'z')
ORIGINS = ('peak', 'line')
MODELS = ('shared', 'separate')
METHODS = ('fine', 'independent')
PREFIX = {('peak', 'fine'): 'w', ('line', 'fine'): 'line_',
          ('peak', 'independent'): 'spline_', ('line', 'independent'): 'line_spline_'}
MID = dict(source=256, radial=12, angular=64, digits=9, gauss=8)
FLOOR = F(2e-5)


@lru_cache(None)
def table(name, study=380):
    with (DOCS/f'r{study}'/(name+'.csv')).open(newline='') as stream:
        return list(csv.DictReader(stream))


def rows(name, study=380, **key):
    return [r for r in table(name, study) if all(r[k] == v for k, v in key.items())]


def one(*args, **key):
    r, = rows(*args, **key)
    return r


def number(r, k):
    return F(float(r[k]))  # Original round-trip binary64 text.


def up(q):
    return F(nextafter(float(q), inf)) if q else F(0)


def site(r):
    return {k: r[k] for k in ('case', 'width_mm')}


def key(r):
    return {**site(r), 'side': r['side']}


def address(r):
    return int(r['i']), int(r['j'])


@lru_cache(None)
def nodes(case, width_mm):
    w = {address(r): r for r in rows('weights', 379, case=case)}
    v = {address(r): r for r in rows('velocities', 379, case=case, width_mm=width_mm)}
    if w.keys() != v.keys():
        raise ValueError('node address')
    return [(w[k], v[k]) for k in w]


@lru_cache(None)
def signed(case, width_mm, prefix, axis):
    return sum(number(w, prefix+axis)*number(v, 'u'+axis+'_mm_s')
               for w, v in nodes(case, width_mm))


def direct_margins(row):
    """Build the two signed distances independently from the unrounded baseline."""
    p = number(row, 'pct')
    lo, hi = number(row, 'low_pct'), number(row, 'high_pct')
    for name, center, left, right in [('lower', 1+p, 1+lo, 1+hi),
                                      ('upper', 1-p, 1-hi, 1-lo)]:
        yield name, center, F(nextafter(float(left), -inf)), up(right)


class Identity(unittest.TestCase):
    def test_frozen_inputs(self):
        path = DOCS/'r380/inputs.sha256'
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),
                         '0cdb67b4e2e9a9ba73a7e43fa4c2002da91fdee6ff0c3067a0fc7b6d4704cca9')
        entries = [line.split() for line in path.read_text().splitlines()]
        self.assertEqual(len(entries), 138)
        self.assertEqual(len({name for digest, name in entries}), 138)
        for digest, name in entries:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), digest, name)

    def test_only_the_ten_existing_readings(self):
        original = table('direct_observations', 375)
        self.assertEqual(rows('direct_observations', 375, width_mm='0.0'),
                         table('direct_observations', 376))
        self.assertEqual([site(r) for r in table('components')], [site(r) for r in original])
        counts = dict(nodes=20, forward=80, changes=80, uncertainty=20, products=80,
                      components=10, summary=20, conditions=40, corners=240)
        self.assertEqual({p.stem: len(table(p.stem)) for p in (DOCS/'r380').glob('*.csv')},
                         counts)
        for r in original:
            self.assertEqual((r['release'], r['decision'], r['h_mm'], r['assumed_mm']),
                             ('gap_high', 'pass', '0.5', '0.5'))
            for name in ('components', 'summary', 'conditions'):
                for copy in rows(name, **site(r)):
                    for k in ('phase_x', 'phase_z', 'h_mm', 'assumed_mm', 'release'):
                        self.assertEqual(r[k], copy[k])

    def test_source_digests_and_velocity_charges(self):
        for r in table('nodes'):
            old = one('direct_nodes', 375, **key(r))
            for n in (128, 256, 512):
                self.assertEqual(r[f'digest_{n}'], old[f'digest_{n}'])
            self.assertEqual(r['count'], old['nodes'])
            costs = ['refinement', 'primitive', 'projected', 'remainder', 'full_reindex']
            for cost in costs:
                self.assertEqual(number(r, cost), number(old, cost))
            self.assertEqual(number(r, 'radius'), up(sum(number(r, c) for c in costs+['last'])))
            self.assertLess(number(r, 'radius'), F(1e-8))

    def test_signed_components_and_normalization(self):
        for r in table('components'):
            old = one('direct_observations', 375, **site(r))
            k, e = number(old, 'factor'), number(old, 'effect')
            self.assertEqual(k, number(one('endpoint', 375), 'factor'))
            self.assertLess(e, 0)
            for c in AXES:
                # Subtract the two section products independently of the W column.
                f, b = (signed(**site(r), prefix=s+'_', axis=c) for s in SIDES)
                self.assertEqual(f-b, F(r['exact_c'+c]))
                self.assertEqual(100*k*(f-b)/e, F(r['exact_'+c]))
                self.assertEqual(float(f-b), float(r['c'+c]))
                self.assertEqual(float(100*k*(f-b)/e), float(r[c+'_points']))
            cx, cz = (F(r['exact_c'+c]) for c in AXES)
            self.assertLess(cx, 0)
            self.assertGreater(cz, 0)
            self.assertEqual(float(cx+cz), float(r['contrast']))
            self.assertEqual(float(k*(cx+cz)), float(r['estimate']))
            self.assertEqual(number(r, 'contrast_gap'),
                             up(abs(cx+cz-number(old, 'facing')+number(old, 'far'))))
            self.assertLess(number(r, 'contrast_gap'), F(1e-8))

    def test_shared_identity_and_separate_signs(self):
        for r in table('components'):
            x, z = F(r['exact_x']), F(r['exact_z'])
            p = number(one('direct_observations', 375, **site(r)), 'pct')
            self.assertEqual(number(r, 'pct'), p)
            self.assertEqual(float(x+z-100), float(r['weighted_pct']))
            self.assertEqual(number(r, 'identity_gap'), up(abs(x+z-p-100)))
            self.assertLess(number(r, 'identity_gap'), F(1e-8))
            self.assertGreater(min(x, -z, x+z), 4*number(r, 'response_cost'))
            self.assertEqual(float(r['shared']), float(x+z))
            self.assertEqual(float(r['separate']), float(x-z))
            self.assertEqual(float(r['ratio']), float((x-z)/(x+z)))
            self.assertTrue(11.50 < float(r['ratio']) < 11.54)


class ForwardChecks(unittest.TestCase):
    def test_both_component_integrals_close_each_direct_flow(self):
        for r in table('nodes'):
            for o in ORIGINS:
                old = one('direct_budgets', 375, **key(r), origin=o,
                          setting='fine', assumed_mm='0.5')
                for method, column in zip(METHODS, ('net', 'alt_net'), strict=True):
                    total = sum(number(one('forward', **key(r), origin=o, axis=c), method)
                                for c in AXES)
                    self.assertLess(abs(total-number(old, column)), F(1e-8))

    def test_all_weight_projections(self):
        for r in table('products'):
            o, method, axis = r['origin'], r['method'], r['axis']
            weighted = signed(**site(r), prefix=PREFIX[o, method], axis=axis)
            self.assertEqual(float(weighted), float(r['weighted']))
            for side in SIDES:
                self.assertEqual(number(r, side),
                                 number(one('forward', **site(r), side=side, origin=o, axis=axis),
                                        method))
            flux = number(r, 'facing')-number(r, 'far')
            self.assertEqual(float(flux), float(r['forward']))
            self.assertEqual(number(r, 'error'), up(abs(flux-weighted)))
            self.assertLess(number(r, 'error'), F(1e-8))

    def test_refinements_and_forward_subtotals(self):
        for r in table('changes'):
            f = one('forward', **key(r), axis=r['axis'], origin=r['origin'])
            fine = number(f, 'fine')
            charges = {k: up(abs(number(f, f'{k}_{n}')-fine)) for k, n in MID.items()}
            charges.update(independent=up(abs(fine-number(f, 'independent'))),
                           relabeled=up(abs(fine-number(f, 'relabeled'))),
                           drift=up(max(abs(fine-number(f, 'shifted')),
                               abs(number(f, 'independent')-number(f, 'shifted_spline')))))
            self.assertLess(max(charges.values()), FLOOR)
            self.assertLess(max(charges['drift'], charges['relabeled']), F(1e-8))
            for k, v in charges.items():
                self.assertEqual(number(r, k), v)
            self.assertEqual(number(r, 'floor'), FLOOR)
            self.assertEqual(number(r, 'subtotal'), up(FLOOR+sum(charges.values())))

    def test_origin_shift_and_peak_residual(self):
        for r in table('nodes'):
            for c in AXES:
                peak, line = [number(one('forward', **key(r), axis=c, origin=o), 'fine')
                              for o in ORIGINS]
                change = rows('changes', **key(r), axis=c)
                subtotal = max(number(a, 'subtotal') for a in change)
                initial = signed(**site(r), prefix=r['side']+'_', axis=c)
                shift, residual = up(abs(peak-line)), up(abs(initial-peak))
                node = number(one('direct_nodes', 375, **key(r)), 'full_charge')
                self.assertLess(shift, FLOOR)
                self.assertLess(residual, F(1e-8))
                for a in change:
                    self.assertEqual((number(a, 'shift'), number(a, 'residual'), number(a, 'node')),
                                     (shift, residual, node))
                    self.assertEqual(number(a, 'total'), up(subtotal+shift+residual+node))

    def test_joint_product_cost_and_guarded_totals(self):
        for r in table('uncertainty'):
            s = r['side']
            patch = [(w, v) for w, v in nodes(**site(r)) if w[s] == 'True']
            norm = sum(abs(number(w, s+'_'+c)) for w, v in patch for c in AXES)
            speed = max(abs(number(v, 'u'+c+'_mm_s')) for w, v in patch for c in AXES)
            delta = number(one('nodes', **key(r)), 'radius')
            radius = number(one('uncertainty', 379, case=r['case'], side=s, origin='peak'), 'total')
            node = number(one('direct_nodes', 375, **key(r)), 'full_charge')
            self.assertEqual((norm, speed, radius, delta, node),
                             (F(r['norm']), *(number(r, k) for k in
                               ('speed', 'radius', 'velocity_error', 'node'))))
            weight, velocity, cross = up(radius*speed), up(max(norm*delta, 2*node)), up(radius*delta)
            self.assertEqual((weight, velocity, cross),
                             tuple(number(r, k) for k in ('weight_cost', 'velocity_cost', 'cross_cost')))
            combined = up(weight+velocity+cross)
            self.assertGreaterEqual(combined, (norm+radius)*(speed+delta)-norm*speed)
            self.assertEqual(number(r, 'product_cost'), combined)
            forward = up(sum(number(one('changes', **key(r), axis=c, origin='peak'), 'total')
                             for c in AXES))
            old = one('direct_observations', 375, **site(r))
            flux = sum(signed(**site(r), prefix=s+'_', axis=c) for c in AXES)
            direct = up(max(number(old, 'high_'+s)-flux, flux-number(old, 'low_'+s)))
            self.assertEqual((forward, direct), (number(r, 'forward_cost'), number(r, 'direct_cost')))
            self.assertEqual(number(r, 'total'), max(combined, forward, direct))

    def test_scale_corners_and_response_uncertainty(self):
        for r in table('components'):
            old = one('direct_observations', 375, **site(r))
            k, e = number(old, 'factor'), number(old, 'effect')
            scales = [100*number(old, a+'_factor')/number(old, d+'_effect')
                      for a, d in product(('low', 'high'), repeat=2)]
            low, high = number(r, 'low_scale'), number(r, 'high_scale')
            self.assertLessEqual(low, min(scales))
            self.assertGreaterEqual(high, max(scales))
            self.assertEqual(float(r['scale']), float(100*float(k)/float(e)))
            cost = up(sum(number(one('uncertainty', **site(r), side=s), 'total') for s in SIDES))
            size = sum(abs(F(r['exact_c'+c])) for c in AXES)
            scale_cost = up(max(100*k/e-low, high-100*k/e)*size)
            flux = up(cost*abs(low))
            prior = up(max(number(old, 'high_pct')-number(old, 'pct'),
                           number(old, 'pct')-number(old, 'low_pct')))
            self.assertEqual((cost, flux, scale_cost, prior),
                             tuple(number(r, k) for k in ('flux_cost', 'scaled_flux_cost',
                                                         'scale_cost', 'prior_cost')))
            self.assertEqual(number(r, 'response_cost'),
                             max(prior, up(scale_cost+flux+number(r, 'identity_gap'))))


class Decisions(unittest.TestCase):
    def test_eighty_strict_tests_and_excluded_next_step(self):
        checked = 0
        for item in table('components'):
            raw = one('direct_observations', 375, **site(item))
            x, z = F(item['exact_x']), F(item['exact_z'])
            error = number(item, 'response_cost')
            for model in MODELS:
                r = one('summary', **site(item), model=model)
                self.assertEqual(r['outcome'], 'sufficient')
                self.assertEqual(r['limiting'], 'lower')
                self.assertEqual([r[c] for c in ('pct', 'low_pct', 'high_pct')],
                                 [raw[c] for c in ('pct', 'low_pct', 'high_pct')])
                b = F(r['sufficient_ppm'])/1_000_000
                gain = x+z if model == 'shared' else x-z
                self.assertEqual((float(gain), error), (float(r['gain']), number(r, 'gain_cost')))
                self.assertEqual(number(r, 'deterministic'), up(gain*b))
                self.assertEqual(number(r, 'added_sensitivity'), up(error*b))
                strict = gain+4*error
                rooms = []
                for name, m, lo, hi in direct_margins(raw):
                    a = one('conditions', **site(r), model=model, margin=name)
                    self.assertEqual((m, lo, hi), (F(a['center']), F(a['low']), F(a['high'])))
                    self.assertEqual(strict, F(a['strict_cost']))
                    self.assertEqual(int(a['ticks']), b*10**8)
                    decrease = m-4*(m-lo)
                    increase = m-4*(hi-m)
                    rooms.extend((decrease, increase))
                    self.assertEqual((decrease, increase), (F(a['minus']), F(a['plus'])))
                    center = m-gain*b
                    left, right = lo-(gain+error)*b, hi-(gain-error)*b
                    self.assertEqual((center, left, right), (F(a['remaining']),
                                     F(a['remaining_low']), F(a['remaining_high'])))
                    self.assertEqual(a['passed'], 'True')
                    for distance, k in [(center-left, 'minus'), (right-center, 'plus')]:
                        self.assertGreater(center/4, distance)
                        self.assertEqual(center-4*distance, F(a['remaining_'+k]))
                        checked += 1
                room = min(rooms)
                cutoff = F(r['open_ppm'])/1_000_000
                self.assertEqual(room, strict*cutoff)
                self.assertEqual(float(r['strict_room']), nextafter(float(room), -inf))
                self.assertEqual(float(r['strict_remaining']),
                                 nextafter(float(room-strict*b), -inf))
                self.assertGreater(room, strict*b)
                self.assertLessEqual(room, strict*(b+F(1, 10**8)))
                self.assertEqual((b*10**8).denominator, 1)
                self.assertEqual(len(r['sufficient_ppm'].split('.')[1]), 2)
        self.assertEqual(checked, 80)

    def test_unmodified_shared_interval_also_suffices(self):
        # Scale the original charged percentage interval directly at both signs.
        for r in rows('summary', model='shared'):
            b = F(r['sufficient_ppm'])/1_000_000
            for sign in (-1, 1):
                p, lo, hi = ((1+sign*b)*(100+number(r, k))-100
                             for k in ('pct', 'low_pct', 'high_pct'))
                self.assertGreater(1-abs(p), 4*max(p-lo, hi-p))

    def test_corner_inventory_and_signs(self):
        for r in table('summary'):
            for origin, method in product(ORIGINS, METHODS):
                trials = rows('corners', **site(r), model=r['model'], origin=origin, method=method)
                pairs = {(int(a['sign_x']), int(a['sign_z'])) for a in trials}
                expected = ({(-1, -1), (1, 1)} if r['model'] == 'shared'
                            else set(product((-1, 1), repeat=2)))
                self.assertEqual(pairs, expected)
                self.assertEqual(len(trials), len(expected))
                for sign, extreme in [(-1, min), (1, max)]:
                    edge = extreme(trials, key=lambda a: number(a, 'points'))
                    self.assertEqual(int(edge['extreme']), sign)
                    self.assertEqual(int(edge['sign_x']), sign)
                    self.assertEqual(int(edge['sign_z']), sign if r['model'] == 'shared' else -sign)

    def test_all_scaled_maps_against_original_flows(self):
        for r in table('corners'):
            summary = one('summary', **site(r), model=r['model'])
            parts = one('components', **site(r))
            old = one('direct_observations', 375, **site(r))
            rate = 100*number(old, 'factor')/number(old, 'effect')
            self.assertEqual(F(r['ppm']), F(summary['sufficient_ppm']))
            b = F(r['ppm'])/10**6
            sx, sz = int(r['sign_x']), int(r['sign_z'])
            target = b*(sx*F(parts['exact_x'])+sz*F(parts['exact_z']))
            self.assertEqual(float(target), float(r['predicted']))
            if sx == sz:
                identity = sx*b*(100+number(old, 'pct'))
                self.assertEqual(float(identity), float(r['identity']))
                self.assertLessEqual(abs(target-identity), b*number(parts, 'identity_gap'))
            else:
                self.assertEqual(r['identity'], '')
            column = 'net' if r['method'] == 'fine' else 'alt_net'
            original = [number(one('direct_budgets', 375, **site(r), side=s, origin=r['origin'],
                                   assumed_mm='0.5', setting='fine'), column) for s in SIDES]
            move = number(r, 'facing')-number(r, 'far')-(original[0]-original[1])
            predicted = []
            for side, base in zip(SIDES, original, strict=True):
                change = sum(sign*b*number(one('forward', **site(r), side=side,
                                origin=r['origin'], axis=axis), r['method'])
                             for axis, sign in zip(AXES, (sx, sz), strict=True))
                self.assertLess(abs(number(r, side)-base-change), F(1e-8))
                predicted.append(change)
            self.assertEqual(number(r, 'linear_error'), up(abs(move-predicted[0]+predicted[1])))
            self.assertLess(number(r, 'linear_error'), F(1e-8))
            self.assertEqual(float(move), float(r['flux_change']))
            self.assertEqual(float(rate*move), float(r['points']))
            self.assertEqual(number(r, 'discrepancy'), up(abs(rate*move-target)))
            self.assertLess(number(r, 'discrepancy'), b*number(summary, 'gain_cost'))

    def test_inclusive_minima_cover_every_reading(self):
        for model, expected in zip(MODELS, ('155.32', '13.52'), strict=True):
            data = rows('summary', model=model)
            worst = min(data, key=lambda r: F(r['open_ppm']))
            self.assertEqual((worst['case'], worst['width_mm'], worst['sufficient_ppm']),
                             ('lower', '0.0', expected))
            self.assertTrue(all(F(expected) < F(r['open_ppm']) for r in data))
            self.assertGreaterEqual(F(expected)+F(1, 100), F(worst['open_ppm']))
