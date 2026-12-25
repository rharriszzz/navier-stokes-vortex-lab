"""Independently audit R379 with decimal parsing and exact binary fractions."""
from collections import Counter
import csv
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from math import inf, nextafter, pi
from pathlib import Path
from struct import pack
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT/'docs/physics-first'
HERE = DOCS/'r379'
CASES = ('lower', 'upper', 'narrow', 'wide')
SIDES = ('facing', 'far')
ORIGINS = ('peak', 'line')
AXES = ('x', 'z')
FLOOR = 2e-5
MID = dict(source=256, radial=12, angular=64, digits=9, gauss=8)
INDEX = {('peak', 'fine'): 'w', ('peak', 'independent'): 'spline_',
         ('line', 'fine'): 'line_', ('line', 'independent'): 'line_spline_'}


@lru_cache(None)
def table(name, study=379):
    with (DOCS/f'r{study}'/(name+'.csv')).open(newline='') as handle:
        return list(csv.DictReader(handle))


def rows(name, study=379, **filters):
    return [r for r in table(name, study) if all(r[k] == v for k, v in filters.items())]


def one(*args, **kwargs):
    value, = rows(*args, **kwargs)
    return value


def q(row, key):
    return F(float(row[key]))


def up(x):
    return nextafter(float(x), inf) if x else 0.


def address(row):
    return int(row['i']), int(row['j'])


def site(row):
    return dict(case=row['case'], width_mm=row['width_mm'])


def joined(case, width):
    weights = {address(r): r for r in rows('weights', case=case)}
    data = {address(r): r for r in rows('velocities', case=case, width_mm=width)}
    if weights.keys() != data.keys():
        raise ValueError('weight and data addresses differ')
    return [(weights[k], data[k]) for k in sorted(weights)]


class PriorReadings(unittest.TestCase):
    def test_frozen_inputs(self):
        path = HERE/'inputs.sha256'
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),
                         '17806feccb8b05c013d86cff5844980a1535639400fadd36b210ff5acfdaa9b9')
        entries = [line.split() for line in path.read_text().splitlines()]
        self.assertEqual(len(entries), 108)
        self.assertEqual(len({name for digest, name in entries}), 108)
        for digest, name in entries:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), digest, name)

    def test_full_recovery(self):
        self.assertEqual({r['file'] for r in table('recovery')},
                         {str(p.relative_to(DOCS)) for n in (375, 376)
                          for p in (DOCS/f'r{n}').glob('direct_*.csv')})
        for row in table('recovery'):
            content = (DOCS/row['file']).read_bytes()
            self.assertEqual(int(row['rows']), len(content.splitlines())-1)
            self.assertEqual(int(row['bytes']), len(content))
            self.assertEqual(sha256(content).hexdigest(), row['sha256'])
        self.assertEqual(table('direct_observations', 376),
                         rows('direct_observations', 375, width_mm='0.0'))

    def test_inventory_and_geometry(self):
        counts = dict(recovery=13, disk=16, outlines=514, refinements=208, moments=48,
                      uncertainty=16, weights=902, gains=4, extrema=32, products=80,
                      velocities=2266, contrast=10, conditions=20, summary=10)
        self.assertEqual({p.stem: len(table(p.stem)) for p in HERE.glob('*.csv')}, counts)
        current = json.loads((HERE/'controls.json').read_text())
        for n in (375, 376):
            old = json.loads((DOCS/f'r{n}/controls.json').read_text())
            for k in ('affine', 'patches', 'geometry', 'direct'):
                self.assertEqual(current[k], old[k])
        self.assertLess(current['max_relative_level'], 1e-10)
        for side, direction in zip(SIDES, (-1, 1), strict=True):
            path = rows('outlines', side=side)
            area = sum(q(a, 'x_mm')*q(b, 'z_mm')-q(b, 'x_mm')*q(a, 'z_mm')
                       for a, b in zip(path, path[1:]))/2
            self.assertGreater(direction*area, 8)
            self.assertLess(direction*area, 9)

    def test_only_the_fixed_observations(self):
        old = table('direct_observations', 375)
        self.assertEqual([site(r) for r in table('summary')], [site(r) for r in old])
        self.assertEqual(Counter(r['case'] for r in old), dict(zip(CASES, (2, 2, 3, 3))))
        prior = one('summary', 376, scope='all')
        for r in old:
            self.assertEqual((r['release'], r['h_mm'], r['assumed_mm'], r['decision']),
                             ('gap_high', '0.5', '0.5', 'pass'))
            self.assertLess(q(prior, 'low_lower'), q(r, 'low_pct'))
            self.assertLess(q(r, 'high_pct'), q(prior, 'high_upper'))
            now = one('summary', **site(r))
            for k in ('phase_x', 'phase_z', 'pct', 'low_pct', 'high_pct', 'decision'):
                self.assertEqual(now[k], r[k])

    def test_nodes_rebuild_all_twenty_original_digests(self):
        for record in table('direct_nodes', 375):
            side = record['side']
            samples = joined(record['case'], record['width_mm'])
            data = [v for w, v in samples if w[side] == 'True']
            self.assertEqual(len(data), int(record['nodes']))
            digest = sha256()
            for axis in AXES:
                labels = sorted({float(v[axis+'_mm']) for v in data})
                digest.update(pack('<'+'d'*len(labels), *labels))
            for v in data:
                digest.update(pack('<dd', float(v['ux_mm_s']), float(v['uz_mm_s'])))
            self.assertEqual(digest.hexdigest(), record['digest_512'])

    def test_global_signed_products(self):
        for r in table('contrast'):
            original = one('direct_observations', 375, **site(r))
            samples = joined(r['case'], r['width_mm'])
            signed = sum(q(w, 'w'+c)*q(v, 'u'+c+'_mm_s') for w, v in samples for c in AXES)
            self.assertEqual(float(signed), float(r['weighted']))
            diff = abs(signed-(q(original, 'facing')-q(original, 'far')))
            self.assertEqual(up(diff), float(r['difference']))
            self.assertLess(diff, F(1e-8))
            estimate = q(original, 'factor')*signed
            value = 100*(estimate-q(original, 'effect'))/q(original, 'effect')
            self.assertEqual(float(value), float(r['weighted_pct']))
            self.assertLessEqual(q(original, 'low_pct'), value)
            self.assertLessEqual(value, q(original, 'high_pct'))

    def test_original_and_independent_fluxes(self):
        for r in table('products'):
            side, method, origin = r['side'], r['method'], r['origin']
            prior = one('direct_budgets', 375, **site(r), origin=origin, side=side,
                        setting='fine', assumed_mm='0.5')
            self.assertEqual(prior['net' if method == 'fine' else 'alt_net'], r['original'])
            samples = joined(r['case'], r['width_mm'])
            coeff = INDEX[origin, method]
            value = sum(q(w, coeff+c)*q(v, 'u'+c+'_mm_s')
                        for w, v in samples if w[side] == 'True' for c in AXES)
            if side == 'far':
                value = -value
            self.assertLess(abs(value-q(r, 'flux')), F(1e-10))
            self.assertLess(abs(value-q(r, 'original')), F(FLOOR))
            self.assertLessEqual(q(r, 'low'), value)
            self.assertLessEqual(value, q(r, 'high'))
            self.assertLess(q(r, 'drift'), F(1e-8))


class VectorChecks(unittest.TestCase):
    def test_shared_coordinates_and_component_subtraction(self):
        for case in CASES:
            g = one('gains', case=case)
            points = rows('weights', case=case)
            self.assertEqual(len(points), len(set(map(address, points))))
            self.assertEqual(len(points), int(g['nodes']))
            self.assertEqual(int(g['shared']), 0)
            self.assertEqual(sum(bool(q(r, 'wx') or q(r, 'wz')) for r in points),
                             int(g['nonzero']))
            for r in points:
                self.assertEqual(sum(r[s] == 'True' for s in SIDES), 1)
                for c, i in zip(AXES, address(r), strict=True):
                    self.assertEqual(q(r, c+'_mm'), (i+q(g, 'phase_'+c))/2)
                    w = q(r, 'facing_'+c)-q(r, 'far_'+c)
                    self.assertEqual(q(r, 'w'+c), w)
                    self.assertEqual(int(r['sign_'+c]), (w > 0)-(w < 0))

    def test_unit_offsets_and_affine_moments_at_both_origins(self):
        for r in table('moments'):
            self.assertLess(q(r, 'drift'), F(1e-8))
            self.assertLess(q(r, 'affine'), F(1e-8))
            if r['method'] == 'relabeled':
                continue
            points = rows('weights', case=r['case'], **{r['side']: 'True'})
            sign = 1 if r['side'] == 'facing' else -1
            prefix = INDEX[r['origin'], r['method']]
            for c in AXES:
                offset = sum(sign*q(p, prefix+c) for p in points)
                self.assertEqual(float(offset), float(r['unit_'+c]))
                for d in AXES:
                    observed = sum(sign*q(p, prefix+c)*q(p, d+'_mm') for p in points)
                    expected = q(r, 'area_mm2') if c == d else 0
                    self.assertLess(abs(observed-expected), F(1e-8))

    def test_displaced_disk(self):
        for r in table('disk'):
            expected = pi*1.24**2*(5+1.5*1.24**2)
            self.assertAlmostEqual(float(r['flux']), expected, delta=FLOOR)
            self.assertLess(q(r, 'distance'), F(FLOOR))
            self.assertLess(max(q(r, 'affine'), q(r, 'drift')), F(1e-8))
        self.assertEqual({(r['case'], r['method'], r['orientation']) for r in table('disk')},
                         set(product(CASES, ('angular', 'spline'), ('1', '-1'))))

    def test_coefficient_differences_not_differences_of_norms(self):
        for case, side in product(CASES, SIDES):
            points = rows('weights', case=case, **{side: 'True'})
            def change(a, b):
                return sum(abs(q(r, a+c)-q(r, b+c)) for r in points for c in AXES)
            for origin in ORIGINS:
                row = one('uncertainty', case=case, side=side, origin=origin)
                ref, alt = (INDEX[origin, key] for key in ('fine', 'independent'))
                self.assertEqual(up(change(ref, alt)), float(row['independent']))
                self.assertEqual(up(change('w', 'line_')), float(row['shift']))
                for setting, prefix in [('fine', ref), ('independent', alt)]:
                    original = one('refinements', case=case, side=side, origin=origin,
                                   setting=setting)
                    norm = sum(abs(q(r, prefix+c)) for r in points for c in AXES)
                    self.assertEqual(up(norm), float(original['norm_mm']))

    def test_refinements_floors_and_origin_totals(self):
        settings = {'fine', 'relabeled', 'independent', 'source_128', 'source_256',
                    'radial_8', 'radial_12', 'digits_5', 'digits_9', 'angular_32',
                    'angular_64', 'gauss_4', 'gauss_8'}
        for case, side in product(CASES, SIDES):
            charges = rows('uncertainty', case=case, side=side)
            self.assertEqual([r['origin'] for r in charges], list(ORIGINS))
            for r in charges:
                site_key = dict(case=case, side=side, origin=r['origin'])
                changes = {v['setting']: q(v, 'change_mm')
                           for v in rows('refinements', **site_key)}
                self.assertEqual(changes.keys(), settings)
                self.assertEqual(changes['fine'], 0)
                self.assertEqual(q(r, 'floor'), F(FLOOR))
                for k, v in MID.items():
                    self.assertEqual(q(r, k), changes[f'{k}_{v}'])
                for k in ('independent', 'relabeled'):
                    self.assertEqual(q(r, k), changes[k])
                self.assertEqual(q(r, 'drift'), max(q(v, 'drift') for v in rows('moments', **site_key)))
                terms = [q(r, k) for k in (*MID, 'independent', 'drift', 'relabeled')]
                self.assertLess(max(*terms, q(r, 'shift')), F(FLOOR))
                self.assertEqual(up(sum(terms)+F(FLOOR)), float(r['subtotal']))
                worst = max(q(v, 'subtotal') for v in charges)
                self.assertEqual(up(worst+q(r, 'shift')), float(r['total']))

    def test_extremal_fields_and_constant_offset(self):
        for case in CASES:
            gain = one('gains', case=case)
            data = rows('weights', case=case)
            offset = 0
            for c in AXES:
                component = sum(q(r, 'w'+c) for r in data)
                offset += abs(component)
                self.assertEqual(float(component), float(gain['sum_'+c+'_mm']))
            self.assertEqual(up(offset), float(gain['uniform_mm']))
            self.assertLess(offset, F(1e-8))
            checks = rows('extrema', case=case)
            self.assertEqual({(r['origin'], r['method'], r['direction']) for r in checks},
                             set(product(ORIGINS, ('angular', 'spline'), ('1', '-1'))))
            for r in checks:
                key = INDEX[r['origin'], 'fine' if r['method'] == 'angular' else 'independent']
                direction = int(r['direction'])
                flux = direction*sum(q(p, key+c)*int(p['sign_'+c]) for p in data for c in AXES)
                self.assertLess(abs(flux-q(r, 'achieved')), F(1e-10))
                self.assertEqual(float(r['facing'])-float(r['far']), float(r['achieved']))
                self.assertEqual(q(r, 'target'), direction*q(gain, 'norm_mm'))
                self.assertLess(abs(flux-q(r, 'target')), 2*F(FLOOR))


@lru_cache(None)
def norm(case):
    return sum(abs(q(p, 'w'+c)) for p in rows('weights', case=case) for c in AXES)


class IndependentDecisions(unittest.TestCase):
    def test_negative_scale_covers_every_corner(self):
        old = one('endpoint', 375)
        for g in table('gains'):
            for key in ('scale', 'low_scale', 'high_scale'):
                self.assertEqual(g[key], old[key])
            self.assertLess(q(g, 'high_scale'), 0)
            for x, y in product(('low_', 'high_'), repeat=2):
                s = 100*q(old, x+'factor')/q(old, y+'effect')
                self.assertLessEqual(q(g, 'low_scale'), s)
                self.assertGreaterEqual(q(g, 'high_scale'), s)

    def test_numerical_cost_includes_weight_and_scale_change(self):
        for g in table('gains'):
            case = g['case']
            n = norm(case)
            self.assertEqual(float(n), float(g['norm_mm']))
            self.assertEqual(up(n), float(g['norm_upper_mm']))
            for c in AXES:
                self.assertEqual(float(sum(abs(q(p, 'w'+c)) for p in rows('weights', case=case))),
                                 float(g['norm_'+c+'_mm']))
            cost = sum(q(r, 'total') for r in rows('uncertainty', case=case, origin='peak'))
            self.assertEqual(up(cost), float(g['weight_error_mm']))
            ds = max(q(g, 'high_scale')-q(g, 'scale'), q(g, 'scale')-q(g, 'low_scale'))
            self.assertEqual(up(n*ds), float(g['scale_cost']))
            self.assertEqual(up(-q(g, 'low_scale')*q(g, 'weight_error_mm')),
                             float(g['weight_cost']))
            self.assertEqual(up(q(g, 'weight_cost')+q(g, 'scale_cost')), float(g['gain_error']))
            center = -n*q(g, 'scale')
            self.assertEqual(float(center), float(g['gain']))
            self.assertEqual(up(center+q(g, 'gain_error')), float(g['gain_upper']))
            self.assertEqual(up(center+4*q(g, 'gain_error')), float(g['strict_cost']))
            self.assertGreaterEqual(q(g, 'gain_upper'), -q(g, 'low_scale')*(n+cost))

    def test_all_forty_strict_inequalities(self):
        for r in table('summary'):
            old = one('direct_observations', 375, **site(r))
            g = one('gains', case=r['case'])
            b = F(r['sufficient_mm_s'])
            delta = b*q(g, 'gain_error')
            loss = b*norm(r['case'])*abs(q(g, 'scale'))
            self.assertEqual(up(loss), float(r['deterministic']))
            self.assertEqual(up(delta), float(r['added_sensitivity']))
            slacks = []
            for sign, side in [(1, 'lower'), (-1, 'upper')]:
                a = one('conditions', side=side, **site(r))
                p = [sign*q(old, prefix+'pct') for prefix in ('low_', 'high_')]
                m = 1+sign*q(old, 'pct')
                l = F(nextafter(float(1+min(p)), -inf))
                u = F(nextafter(float(1+max(p)), inf))
                if side == r['limiting']:
                    self.assertEqual((m, l, u), tuple(q(old, key) for key in
                                     ('margin', 'low_margin', 'high_margin')))
                    self.assertEqual(float(r['sensitivity']), up(max(m-l, u-m)))
                self.assertEqual((m, l, u), tuple(F(a[k]) for k in ('center', 'low', 'high')))
                self.assertEqual((4*l-3*m, 5*m-4*u), (F(a['minus']), F(a['plus'])))
                center, low, high = m-loss, l-loss-delta, u-loss+delta
                self.assertEqual((center, low, high), tuple(F(a[k]) for k in
                                 ('remaining', 'remaining_low', 'remaining_high')))
                # Direct quarter-signal check, independent of the threshold formula.
                self.assertGreater(center/4, max(center-low, high-center))
                after = (center-4*(center-low), center-4*(high-center))
                self.assertEqual(after, (F(a['remaining_minus']), F(a['remaining_plus'])))
                self.assertEqual(a['resolved'], 'True')
                slacks.extend(after)
            self.assertGreater(q(r, 'strict_remaining'), 0)
            self.assertLessEqual(q(r, 'strict_remaining'), min(slacks))

    def test_exact_open_limits_and_inclusive_rounding(self):
        step = F(1, 100_000_000)
        for r in table('summary'):
            g = one('gains', case=r['case'])
            rate = norm(r['case'])*abs(q(g, 'scale'))+4*q(g, 'gain_error')
            conditions = rows('conditions', **site(r))
            room = min(F(t[k]) for t in conditions for k in ('minus', 'plus'))
            self.assertLessEqual(q(r, 'strict_room'), room)
            threshold = F(r['open_limit_mm_s'])
            b = F(r['sufficient_mm_s'])
            self.assertEqual(threshold*rate, room)
            self.assertLess(b*rate, room)
            self.assertGreaterEqual((b+step)*rate, room)
            self.assertEqual(b % step, 0)
            for t in conditions:
                self.assertEqual(F(t['strict_cost']), rate)
                self.assertEqual(int(t['ticks'])*step, b)
            self.assertEqual(r['outcome'], 'sufficient')

    def test_common_bound_and_limiting_observation(self):
        weakest = min(table('summary'), key=lambda r: F(r['open_limit_mm_s']))
        self.assertEqual(site(weakest), dict(case='lower', width_mm='0.0'))
        common = F('0.00003560')
        self.assertEqual(common, min(F(r['sufficient_mm_s']) for r in table('summary')))
        for r in table('conditions'):
            self.assertGreater(min(F(r['minus']), F(r['plus'])), common*F(r['strict_cost']))
