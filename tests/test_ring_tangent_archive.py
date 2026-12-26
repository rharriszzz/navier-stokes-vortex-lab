"""R392. Recover archived node moments, numerical allowances and signs without NumPy."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
from math import pi
import unittest

from tests.test_ring_agreement_archive import nodal
from tests.test_ring_flight_archive import MODELS, edges, shift
from tests.test_ring_gain_archive import (AXES, DOCS, FLOOR, MID, ORIGINS, PREFIX, ROOT, SIDES,
                                          address, number, table, up)
from tests.test_ring_outline_archive import ZERO, below, get, velocities, weights
from tests.test_ring_parity_archive import H as ROOT_HIGH, L as ROOT_LOW, MAPS, key
from tests.test_ring_secant_archive import sign

NAMES = ('fine', 'source_128', 'source_256', 'radial_8', 'radial_12',
         'angular_32', 'angular_64', 'digits_5', 'digits_9', 'gauss_4',
         'gauss_8', 'independent', 'relabeled')
TERMS = ('floor', *MID, 'independent', 'relabeled', 'drift')


def data(name):
    return table(name, 392)


def geom(r):
    return r['case'], r['side'], r['axis']


def site(r):
    return *key(r), r['side'], r['axis']


@cache
def grouped(name, columns):
    index = defaultdict(list)
    for r in data(name):
        index[tuple(r[c] for c in columns.split())].append(r)
    return index


def records(name, k):
    return grouped(name, 'case side axis' if len(k) == 3 else 'case width_mm side axis')[k]


def item(name, k):
    r, = records(name, k)
    return r


def total(r, names):
    return up(sum(number(r, c) for c in names))


@cache
def coefficients(k, prefix):
    return {address(r): tuple(number(r, prefix+c) for c in AXES) for r in records('weights', k)}


def norm(w):
    return sum(abs(x) for a in w.values() for x in a)


def distance(a, b):
    return up(sum(abs(x-y) for k in a for x, y in zip(a[k], b[k], strict=True)))


@cache
def signed(k, prefix):
    case, width, side, axis = k
    w = coefficients((case, side, axis), prefix)
    u = velocities(case, width)
    return tuple(sum(v[j]*u[i][j] for i, v in w.items()) for j in range(2))


@cache
def vector(k, source, axis):
    if axis in AXES:
        a, b = {'facing': (F(1), F(0)), 'far': (F(0), F(1)),
                'mean': (F(1), -F(1)), 'relative': (F(1, 2), F(1, 2))}[source]
        value = error = 0
        for side, factor in zip(SIDES, (a, b), strict=True):
            idx = *k, side, axis
            value -= factor*2*sum(signed(idx, 'w'))
            error += abs(factor)*2*number(item('uncertainty', idx), 'total')
        return value, error
    x, ex = vector(k, source, 'x')
    z, ez = vector(k, source, 'z')
    if axis == 'perpendicular':
        x, z, ex, ez = -z, x, ez, ex
    return ((2*x+(ROOT_HIGH+ROOT_LOW)*z)/4,
            (2*ex+2*ROOT_HIGH*ez+(ROOT_HIGH-ROOT_LOW)*abs(z))/4)


class Inputs(unittest.TestCase):
    def test_manifest(self):
        p = DOCS/'r392'
        for name, digest in [('PLAN.md', '2ade400a251f52229ea1479c06b6829e989f07bfd41af53723917b2ccf4eb06b'),
                             ('inputs.sha256', '878d47b0e59be81f5329f62f3f2092ac7a9e6693a39484e8b2058a3abc7fb41d')]:
            self.assertEqual(sha256((p/name).read_bytes()).hexdigest(), digest)
        files = [s.split() for s in (p/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(files), len({s for h, s in files})), (432, 432))
        for h, s in files:
            self.assertEqual(sha256((ROOT/s).read_bytes()).hexdigest(), h, s)

    def test_tables(self):
        sizes = dict(circles=64, identities=416, refinements=416, moments=96, weight_costs=32,
                     radii=16, weights=1804, forward=2080, changes=160, uncertainty=40,
                     vectors=160, sections=200, assignments=250, comparisons=3000, summary=18)
        self.assertEqual({p.stem: len(data(p.stem)) for p in (DOCS/'r392').glob('*.csv')}, sizes)
        self.assertEqual(sum(sizes.values()), 8752)

    def test_disks_and_orientation(self):
        expected = set(product(('0.0', '0.1875', '0.46875', '0.5'), ('1', '-1'), ('1', '-1'),
                               ('angular', 'spline'), AXES))
        for r in data('circles'):
            expected.remove(tuple(r[c] for c in ('width_mm', 'scale', 'sign', 'path', 'axis')))
            target = int(r['scale'])*(2 if r['axis'] == 'x' else -4)*pi
            self.assertEqual((float(r['expected']), int(r['contacts'])), (target, 4))
            for c in ('actual', 'independent', 'forward', 'divergence'):
                self.assertLessEqual(abs(float(r[c])-target), float(r['error']))
            for c in ('velocity_error', 'weight_error', 'drift_error', 'drift', 'affine', 'error'):
                self.assertLess(float(r[c]), 1e-8)
        self.assertFalse(expected)


class NodeTests(unittest.TestCase):
    def test_norms_moments_and_cross_derivatives(self):
        for r in data('radii'):
            k = case, side, axis = geom(r)
            base = weights(case, side, **ZERO)
            for (origin, name), tag in PREFIX.items():
                w = coefficients(k, tag)
                self.assertEqual(w.keys(), base.keys())
                self.assertEqual(len(w), len(records('weights', k)))
                ref, = [t for t in records('refinements', k)
                        if (t['origin'], t['setting']) == (origin, name)]
                self.assertEqual(number(ref, 'norm_mm'), up(norm(w)))
                self.assertEqual(number(ref, 'change_mm'), distance(coefficients(k, 'w' if
                    origin == 'peak' else 'line_'), w))
                for c in range(2):
                    self.assertLess(abs(sum(v[c] for v in w.values())), 1e-8)
                    for a in range(2):
                        self.assertLess(abs(sum(v[c]*i[a]/2 for i, v in w.items())), 1e-8)
                if axis == 'x':
                    z = coefficients((case, side, 'z'), tag)
                    self.assertLess(sum(abs(v[1]-z[j][0]) for j, v in w.items()), 1e-8)
            self.assertEqual(F(r['norm']), norm(coefficients(k, 'w')))

    def test_cuts_and_derivative_identities(self):
        for r in data('identities'):
            path = r['setting'] if r['setting'] not in ('relabeled', 'gauss_4', 'gauss_8') else 'fine'
            prior = get('support', case=r['case'], side=r['side'], **ZERO, origin=r['origin'],
                        model='outline', setting=path)
            for n in ('arcs', 'edges', 'tangencies'):
                self.assertEqual(r[n], prior[n])
            self.assertEqual(r['clearance'], prior['clearance_mm'])
            self.assertEqual(r['tangencies'], '0')
            for n in ('adjoint', 'separate', 'halved'):
                self.assertLess(number(r, n), FLOOR if r['setting'] == 'gauss_4' else 1.e-8)

    def test_refinement_costs(self):
        for r in data('weight_costs'):
            k, o = geom(r), r['origin']
            refs = {w['setting']: number(w, 'change_mm') for w in records('refinements', k)
                    if w['origin'] == o}
            self.assertEqual(set(refs), set(NAMES))
            for c, n in MID.items():
                self.assertEqual(number(r, c), refs[f'{c}_{n}'])
            for c in ('independent', 'relabeled'):
                self.assertEqual(number(r, c), refs[c])
            moments = [w for w in records('moments', k) if w['origin'] == o]
            self.assertEqual({w['setting'] for w in moments}, {'fine', 'independent', 'relabeled'})
            self.assertTrue(all(number(w, 'affine') < 1e-8 and not number(w, 'target_mm2') for w in moments))
            self.assertEqual(number(r, 'drift'), max(number(w, 'drift') for w in moments))
            self.assertEqual(number(r, 'floor'), FLOOR)
            self.assertEqual(number(r, 'subtotal'), total(r, TERMS))
            shift = distance(coefficients(k, 'w'), coefficients(k, 'line_'))
            self.assertEqual(number(r, 'shift'), shift)
            self.assertEqual(number(r, 'total'), up(shift+max(number(w, 'subtotal')
                             for w in records('weight_costs', k))))

    def test_radius(self):
        for r in data('radii'):
            k = geom(r)
            old = get('weight_costs', case=k[0], side=k[1], **ZERO, origin='peak', form='absolute')
            self.assertEqual(r['prior'], old['total'])
            self.assertTrue(all(row['total'] == r['refined'] for row in records('weight_costs', k)))
            amount = max(number(r, 'prior'), number(r, 'refined'))
            for name in ('adjoint', 'separate', 'halved'):
                x = max(number(v, name) for v in records('identities', k))
                self.assertEqual(number(r, name), x)
                amount += x
            self.assertEqual(number(r, 'radius'), up(amount))

    def test_independent_integrals(self):
        for r in data('forward'):
            n = number(r, 'normal')
            self.assertEqual(number(r, 'residual'), up(abs(n-F(r['product']))))
            self.assertEqual(number(r, 'gap'), up(abs(n-number(r, 'divergence'))))
            for c in ('residual', 'gap', 'velocity_check'):
                self.assertLess(number(r, c), 1e-8)
            if r['setting'] in ('fine', 'independent'):
                self.assertLess(number(r, 'drift'), 1e-8)
                products = signed(site(r), PREFIX[r['origin'], r['setting']])
                self.assertEqual(F(r['product']), products[AXES.index(r['component'])])

    def test_forward_costs(self):
        for r in data('changes'):
            k, c, o = site(r), r['component'], r['origin']
            rows = [w for w in records('forward', k) if w['component'] == c]
            values = {(w['origin'], w['setting']): number(w, 'normal') for w in rows}
            self.assertEqual(set(values), set(product(ORIGINS, NAMES)))
            for a, ref in [*((x, f'{x}_{n}') for x, n in MID.items()),
                           ('independent', 'independent'), ('relabeled', 'relabeled')]:
                self.assertEqual(number(r, a), up(abs(values[o, 'fine']-values[o, ref])))
            self.assertEqual(number(r, 'floor'), FLOOR)
            self.assertEqual(number(r, 'drift'), up(max(number(v, 'drift') for v in rows
                             if v['origin'] == o and v['drift'])))
            self.assertEqual(number(r, 'subtotal'), total(r, TERMS))
            shift = up(abs(values['peak', 'fine']-values['line', 'fine']))
            self.assertEqual(number(r, 'shift'), shift)
            peak = max(number(w, 'subtotal') for w in records('changes', k) if w['component'] == c)
            self.assertEqual(number(r, 'cost'), up(peak+shift+number(r, 'node')))
            for name in ('gap', 'residual'):
                self.assertEqual(number(r, name), max(number(w, name) for w in rows))

    def test_complete_product_and_sign(self):
        expected = set(product(MAPS, SIDES, AXES))
        for r in data('uncertainty'):
            expected.remove((key(r), r['side'], r['axis']))
            old = get('uncertainty', case=r['case'], width_mm=r['width_mm'], side=r['side'], **ZERO)
            for name in ('speed', 'velocity_error', 'node'):
                self.assertEqual(r[name], old[name])
            for name in ('radius', 'norm'):
                self.assertEqual(r[name], item('radii', geom(r))[name])
            rad, eps, node = (number(r, k) for k in ('radius', 'velocity_error', 'node'))
            self.assertEqual(number(r, 'weight_cost'), up(rad*number(r, 'speed')))
            self.assertEqual(number(r, 'velocity_cost'), up(max(2*node, eps*F(r['norm']))))
            self.assertEqual(number(r, 'cross_cost'), up(rad*eps))
            self.assertEqual(number(r, 'product_cost'), total(r, ['weight_cost', 'velocity_cost', 'cross_cost']))
            changes = [a for a in records('changes', site(r)) if a['origin'] == 'peak']
            self.assertEqual(len(changes), 2)
            for c in ('cost', 'gap', 'residual'):
                self.assertEqual(number(r, 'forward_cost' if c == 'cost' else c),
                                 up(sum(number(a, c) for a in changes)))
            top = max(number(r, 'forward_cost'), number(r, 'product_cost'))
            self.assertEqual(number(r, 'total'), up(top+number(r, 'gap')+number(r, 'residual')))
            self.assertEqual((F(r['x']), F(r['z'])), signed(site(r), 'w'))
            self.assertEqual((F(r['response']), F(r['cost'])), vector(key(r), r['side'], r['axis']))
        self.assertFalse(expected)


class Predictions(unittest.TestCase):
    def compare(self, r, value, error, observed, costs):
        self.assertEqual((F(r['predicted']), F(r['cost'])), (value, error))
        self.assertEqual((number(r, 'low'), number(r, 'high')),
                         (below(value-4*error), up(value+4*error)))
        self.assertEqual((F(r['observed']), F(r['residual'])), (observed, observed-value))
        self.assertEqual(r['sign'], sign(value, error))
        self.assertEqual(number(r, 'upper_abs'), up(abs(observed-value)+4*(costs[0]+error)))
        for m, e in zip(MODELS, costs, strict=True):
            self.assertEqual(F(r[m]), e)
            self.assertEqual(r[m+'_sign'], sign(observed, e))
            self.assertEqual(r[m+'_residual'], sign(observed-value, error+e))

    def test_four_vectors_with_costs(self):
        previous = {(*key(r), r['source'], r['axis'], r['model']): r for r in table('vectors', 391)}
        expected = set(product(MAPS, (*SIDES, 'mean', 'relative'), (*AXES, 'flight', 'perpendicular')))
        for r in data('vectors'):
            k = key(r), r['source'], r['axis']
            expected.remove(k)
            v, e = vector(*k)
            old = [previous[*k[0], k[1], k[2], m] for m in MODELS]
            self.compare(r, v, e, F(old[0]['center']), [F(w['cost']) for w in old])
            target = 60 if r['axis'] == 'flight' and r['source'] != 'mean' else 0
            self.assertEqual(int(r['target']), target)
            self.assertEqual(r['against_target'], sign(v-target, e))
            self.assertEqual(r['finite_target'], old[0]['against_target'])
        self.assertFalse(expected)

    def test_all_original_measurements_and_labels(self):
        for name in ['sections', 'assignments', 'comparisons']:
            for r, old in zip(data(name), table(name, 390), strict=True):
                for c in ('case', 'width_mm', 'first', 'second', 'side', 'decision',
                          'outcomes', 'band', 'two_points', 'resolved'):
                    self.assertEqual(r.get(c), old.get(c))
                self.assertEqual(r['circular'], old['predicted'])
                value = error = observed = 0
                offsets = []
                for side, i, j, s in edges(name, r):
                    observed += s*(nodal(*key(r), side, j)[0]-nodal(*key(r), side, i)[0])
                    delta = shift(i, j)
                    offsets.append(delta)
                    for a, u in zip(AXES, delta, strict=True):
                        v, e = vector(key(r), side, a)
                        value -= s*u*v/1000
                        error += abs(u)*e/1000
                self.compare(r, value, error, observed, [F(old[m]) for m in MODELS])
                if name != 'sections':
                    relative = common = 0
                    for n, (f, b) in enumerate(zip(*offsets, strict=True)):
                        relative += (f-b)*vector(key(r), 'relative', AXES[n])[0]/1000
                        common += (f+b)*vector(key(r), 'mean', AXES[n])[0]/2000
                    self.assertEqual((relative, common), (F(r['relative']), F(r['common'])))
                    self.assertEqual(relative+common, value)

    def test_summary(self):
        clear = {'positive', 'negative'}
        groups = {(n, 'all') for n in ('sections', 'vectors', 'assignments', 'comparisons')}
        groups.update({('comparisons', 'common'), ('comparisons', 'relative')})
        expected = set(product(groups, MODELS))
        for r in data('summary'):
            group, model = r['group'], r['model']
            expected.remove(((r['table'], group), model))
            g = [v for v in data(r['table']) if group == 'all' or
                 (group == 'common') == (not F(v['relative']))]
            self.assertEqual(int(r['total']), len(g))
            counts = Counter((v['sign'] in clear, v[model+'_sign'] in clear) for v in g)
            for c, idx in [('both', (1, 1)), ('local_only', (1, 0)), ('observed_only', (0, 1)),
                           ('neither', (0, 0))]:
                self.assertEqual(int(r[c]), counts[idx])
            self.assertEqual(int(r['fixed']), sum(v['sign'] == 'fixed' for v in g))
            self.assertEqual(int(r['opposite']), sum({v['sign'], v[model+'_sign']} == clear for v in g))
            self.assertEqual(int(r['clear_residual']), sum(v[model+'_residual'] in clear for v in g))
            self.assertEqual(float(r['max_abs']), max(abs(float(F(v['residual']))) for v in g))
            radius = max(abs(F(v['residual']))+4*(F(v[model])+F(v['cost'])) for v in g)
            self.assertEqual(number(r, 'max_with_cost'), up(radius))
        self.assertFalse(expected)

    def test_projection_conclusions(self):
        v = data('vectors')
        axial = [r for r in v if r['source'] == 'relative' and r['axis'] == 'flight']
        self.assertTrue(all(float(r['low']) > 60.014 for r in axial))
        self.assertEqual(sum(r['finite_target'] == 'unresolved' for r in axial), 5)
        resolved = [r for r in v if r['source'] == 'far' and r['axis'] == 'perpendicular'
                    and r['sign'] == 'positive']
        self.assertEqual({key(r) for r in resolved}, {('lower', '0.0'), ('lower', '0.5')})
        self.assertTrue(all(float(r['low']) > 0 for r in v if r['source'] == 'mean'))

    def test_split_between_prediction_and_observation(self):
        rows = data('comparisons')
        self.assertTrue(all(F(r['predicted'])*F(r['observed']) > 0 for r in rows))
        self.assertEqual(Counter(r['sign'] for r in rows), {'negative': 1330, 'positive': 1670})
        self.assertTrue(all(r['direct_residual'] == 'unresolved' for r in rows))
        self.assertLess(max(number(r, 'upper_abs') for r in rows), .000786)
        open_ = [r for r in rows if r['direct_sign'] == 'unresolved']
        self.assertEqual(len(open_), 40)
        self.assertTrue(all(not F(r['relative']) and abs(F(r['predicted'])) > 4*F(r['cost'])
                            for r in open_))
