"""Check R377 from the CSV files with standard-library arithmetic alone."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import json
import math
import operator
from pathlib import Path
import unittest

from tests.test_ring_grid_archive import (BASE, FLOORS, ORIGINS, SIDES, bounds, combine,
                                          magnitude, read, times)
from tests.test_ring_offsets_archive import plus, rounded
from tests.test_ring_gap_width_archive import REFINEMENTS, around, exact, keyed, sign, up

FOLDER = BASE/'r377'
LABELS = ('nominal', 'gamma_low', 'gamma_high', 'core_low', 'core_high', 'tilt_low', 'tilt_high')
GAPS = ('gap_low', 'gap_high')
SITE = ('release', 'case', 'phase_x', 'phase_z')
CURVE = ('release', 'side', 'origin')
FLOOR = FLOORS['net']


@cache
def rows(name, study=377):
    return read(BASE/f'r{study}'/(name+'.csv'))


def group(name, label):
    return [r for r in rows(name) if r['release'] == label]


def error(row):
    estimate = times(bounds(row, 'factor'), combine(bounds(row, 'facing'), bounds(row, 'far')))
    effect = bounds(row, 'effect')
    pct = combine(times((100.,)*3, combine(estimate, effect)), effect, operator.truediv)
    return estimate, pct, combine((1.,)*3, magnitude(pct))


def at_width(row, lam):
    for key, slope in [('lower', 'e'), ('upper', 'd')]:
        start = bounds(row, 'square_'+key)
        yield start if lam == 1 else combine(start, times((1-lam,)*3, bounds(row, slope)))


class TransferArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = {r['release']: r for r in rows('comparison', 353) if r['fraction'] == '0.5'}
        cls.endpoints = {r['release']: r for r in rows('endpoint')}
        cls.slopes = {r['release']: r for r in rows('slopes')}
        cls.transfers = {r['release']: r for r in rows('transfer')}
        cls.costs = keyed(rows('uncertainty'), *CURVE)
        cls.controls = keyed(rows('controls'), *CURVE, 'true_index')
        cls.probes = keyed(rows('probes'), *CURVE, 'site', 'lam')
        cls.nets = keyed(rows('charged'), *SITE, 'side')
        cls.old = keyed(rows('matched'), *SITE)
        cls.new = keyed(rows('observations'), *SITE)
        cls.results = {r['release']: r for r in rows('summary')}

    def test_binding_and_independent_controls(self):
        lines = (FOLDER/'inputs.sha256').read_text().splitlines()
        self.assertEqual(len(lines), 157)
        self.assertEqual(len(set(lines)), 157)
        for line in lines:
            digest, name = line.split()
            self.assertEqual(sha256(Path(name).read_bytes()).hexdigest(), digest)
        checks = json.loads((FOLDER/'controls.json').read_text())
        def controls(n):
            return json.loads((BASE/f'r{n}/controls.json').read_text())
        for name, src, key in [('modes', 373, 'modes'), ('disk', 373, 'disk'),
                               ('axes', 374, 'disk'), ('affine', 375, 'affine')]:
            self.assertEqual(checks[name], controls(src)[key])
        for label in LABELS:
            prior = controls(364 if label == 'nominal' else 366)
            for name in ('geometry', 'direct', 'patches'):
                self.assertEqual(checks[label][name], [r for r in prior[name] if r['release'] == label])
            self.assertLess(checks[label]['max_relative_level'], 1e-10)

    def test_coverage(self):
        counts = dict(endpoint=7, endpoint_costs=56, controls=896, refinements=364, uncertainty=28,
            probes=448, integrals=112, signed=224, slopes=7, checks=224, matched=34, nodes=68,
            direct_budgets=1496, direct_rims=68, direct_uncertainty=544, charged=68, observations=34,
            values=136, validation=14, conditions=28, comparison=34, transfer=7, summary=9, scaling=934)
        self.assertEqual(set(counts), {p.stem for p in FOLDER.glob('*.csv')})
        for name, count in counts.items():
            self.assertEqual(len(rows(name)), count, name)
            if name not in ('scaling', 'summary'):
                self.assertEqual({r['release'] for r in rows(name)}, set(LABELS))
            if 'index' in rows(name)[0]:
                self.assertEqual({r['index'] for r in rows(name)}, {'2'})
        self.assertEqual(set(self.controls), set(product(LABELS, SIDES, ORIGINS, map(str, range(32)))))
        self.assertEqual(set(self.costs), set(product(LABELS, SIDES, ORIGINS)))
        self.assertEqual(set(self.old), set(self.new))
        self.assertEqual(set(self.nets), {(*k, s) for k in self.new for s in SIDES})

    def test_signed_endpoint_and_one_spatial_allowance(self):
        costs = keyed(rows('endpoint_costs'), 'release', 'side', 'term')
        for label, r in self.endpoints.items():
            ref = self.reference[label]
            k, effect = [bounds(ref, name) for name in ('factor', 'effect')]
            self.assertEqual(sign(effect), 'negative')
            self.assertEqual(bounds(r, 'factor'), k)
            self.assertEqual(bounds(r, 'effect'), effect)
            scale = combine(times((100.,)*3, k), effect, operator.truediv)
            self.assertEqual(bounds(r, 'scale'), scale)
            self.assertEqual(bounds(r, 'base'), bounds(ref, 'pct'))
            nominal = label == 'nominal'
            prior = rows('widths', 364) if nominal else rows('axis_widths', 366)
            old, = [a for a in prior if a['release'] == label and a['width_index'] == '16']
            self.assertEqual((r['width_index'], r['assumed_mm']), ('16', '0.5'))
            for key in ('low_knots', 'high_knots', 'allowance', 'lower', 'upper'):
                self.assertEqual(bounds(r, key), bounds(old, key))
            budgets = rows('budgets', 363) if nominal else rows('joint_budgets', 366)
            for side in SIDES:
                b, = [v for v in budgets if tuple(v[k] for k in (*CURVE, 'setting')) ==
                      (label, side, 'peak', 'fine')]
                self.assertEqual(r[side+'_spatial'], b['remainder'])
                self.assertGreaterEqual(exact(b, 'remainder'),
                    exact(b, 'length')*(1+F(17, 12)**2)*exact(b, 'velocity'))
                self.assertEqual(float(b['mixed']), up(float(b['mixed_poly'])+float(b['remainder'])))
                for term in ('constant', 'mixed', 'x', 'z'):
                    a = costs[label, side, term]
                    self.assertEqual(a['spatial'], b['remainder'] if term == 'mixed' else '0.0')
                    self.assertEqual(int(a['components']), 3 if term in ('x', 'z') else 784)
                    self.assertGreaterEqual(float(a['sensitivity']), FLOOR)
            guard = sum(exact(a, 'extra') for a in group('endpoint_costs', label))
            self.assertGreaterEqual(exact(r, 'rounding_pct'), F(abs(scale[1]))*guard)
            allowance = plus(*(bounds(r, key) for key in ('x_charge', 'z_charge', 'mixed')))
            self.assertEqual(bounds(r, 'allowance'), allowance)
            self.assertEqual(bounds(r, 'lower'), combine(bounds(r, 'low_knots'), allowance))
            self.assertEqual(bounds(r, 'upper'), plus(bounds(r, 'high_knots'), allowance))

    def test_exact_center_and_radius_totals(self):
        for r in self.controls.values():
            terms = [exact(r, k) for k in ('derivative', 'value', 'product', 'center_guard')]
            self.assertGreaterEqual(min(terms), 0)
            self.assertEqual(float(r['radius']), max(up(sum(terms)), float(r['original_radius'])))
            c, d = exact(r, 'center'), exact(r, 'radius')
            self.assertLess(exact(r, 'lower'), c-d)
            self.assertGreater(exact(r, 'upper'), c+d)
            self.assertLess(float(r['discrepancy']), 4e-17)

    def test_derivative_sensitivity_and_both_origins(self):
        records = keyed(rows('refinements'), *CURVE, 'setting')
        integrals = keyed(rows('integrals'), *CURVE, 'site')
        for r in records.values():
            self.assertGreater(int(r['samples']), 2*int(r['degree']))
            self.assertEqual(int(r['checks']), 32)
            self.assertEqual(float(r['change']), up(max(float(r[k]) for k in ('before', 'after'))))
            self.assertLess(float(r['maximum_difference']), 4e-17)
        for k, row in self.costs.items():
            items = {f: float(records[*k, f'{f}_{n}']['change'])
                     for f, n in dict(**REFINEMENTS, samples=8192).items()}
            items['independent'] = float(records[*k, 'independent']['change'])
            probes = [p for key, p in self.probes.items() if key[:3] == k]
            for field in ('alternate', 'gauss', 'drift'):
                items[field] = max(float(p[field]) for p in probes)
            items['integral'] = max(float(r['discrepancy']) for key, r in integrals.items()
                                    if key[:3] == k)
            self.assertLess(max(items.values()), FLOOR)
            items['floor'] = FLOOR
            self.assertEqual(items, {name: float(row[name]) for name in items})
            self.assertEqual(float(row['subtotal']), up(sum(map(F, items.values()))))
            delta = max(abs(exact(self.controls[*k[:2], 'peak', str(i)], side)
                           -exact(self.controls[*k[:2], 'line', str(i)], side))
                        for side in ('lower', 'upper') for i in range(32))
            self.assertGreaterEqual(exact(row, 'shift'), delta)
            self.assertLess(float(row['shift']), FLOOR)
            charge = max(exact(self.costs[*k[:2], o], 'subtotal') for o in ORIGINS)
            self.assertEqual(float(row['total']), up(charge+exact(row, 'shift')))

    def test_same_index_signed_differences(self):
        for label in LABELS:
            scale = bounds(self.endpoints[label], 'scale')
            series = group('signed', label)
            self.assertEqual([int(r['true_index']) for r in series], list(range(32)))
            for r in series:
                def at(side, limit):
                    k = label, side, 'peak'
                    a = self.controls[*k, r['true_index']]
                    return around(float(a[limit]), float(self.costs[k]['total']))
                small = combine(at('facing', 'lower'), at('far', 'upper'))
                large = combine(at('facing', 'upper'), at('far', 'lower'))
                terms = dict(minimum=small, maximum=large, lower=times(scale, large),
                             upper=times(scale, small))
                for name, triple in terms.items():
                    self.assertEqual(bounds(r, name), triple)
            for name, op in [('lower', min), ('upper', max)]:
                expected = tuple(map(op, zip(*(bounds(r, name) for r in series))))
                self.assertEqual(bounds(self.slopes[label], name), expected)

    def test_split_probes_and_derivative_integrals(self):
        checks = keyed(rows('checks'), 'release', 'origin', 'site', 'lam')
        for r in rows('integrals'):
            k = tuple(r[f] for f in (*CURVE, 'site'))
            probes = [self.probes[*k, lam] for lam in ('0.0', '0.25', '0.5', '1.0')]
            self.assertEqual((r['point'], r['square']), (probes[0]['net'], probes[-1]['net']))
            change = float(r['square'])-float(r['point'])
            self.assertEqual(change, float(r['change']))
            self.assertEqual(abs(change-float(r['integral'])), float(r['discrepancy']))
            for p in probes:
                item = checks[k[0], k[2], k[3], p['lam']]
                rate = float(p['rate'])
                self.assertLessEqual(float(p['lower']), rate)
                self.assertGreaterEqual(float(p['upper']), rate)
                self.assertEqual(bounds(item, k[1]), around(rate, float(self.costs[k[:3]]['total'])))
                lam = exact(p, 'lam')
                for limit in ('lower', 'upper'):
                    expected = sum(math.comb(31, i)*lam**i*(1-lam)**(31-i)
                        *exact(self.controls[*k[:3], str(i)], limit) for i in range(32))
                    self.assertAlmostEqual(float(p[limit]), float(expected), delta=1e-15)
        for p in checks.values():
            scale = bounds(self.endpoints[p['release']], 'scale')
            v = times(scale, combine(bounds(p, 'facing'), bounds(p, 'far')))
            self.assertEqual(v, bounds(p, 'probe'))
            self.assertLessEqual(float(p['low_lower']), v[1])
            self.assertGreaterEqual(float(p['high_upper']), v[2])

    def test_original_readings_and_full_norm(self):
        matched = [r for r in rows('comparison', 365) if r['release'] == 'nominal']+rows('samples', 366)
        archived = keyed(matched, *SITE)
        self.assertEqual(set(archived), set(self.old))
        for k, r in self.old.items():
            self.assertEqual(r['assumed_mm'], r['width_mm'])
            for name in r.keys()-{'source', 'assumed_mm'}:
                self.assertEqual(r[name], archived[k][name])
            current = self.new[k]
            self.assertEqual(current['width_mm'], r['width_mm'])
            if r['width_mm'] == '0.5':
                for term in ('facing', 'far', 'pct'):
                    first, second = bounds(r, term), bounds(current, term)
                    self.assertEqual(first[0], second[0])
                    self.assertLessEqual(second[1], first[1])
                    self.assertGreaterEqual(second[2], first[2])
        saved = [r for r in rows('nodes', 365) if r['release'] == 'nominal']+rows('grid_nodes', 366)
        nodes = keyed(rows('nodes'), *SITE, 'side')
        self.assertEqual(set(nodes), set(self.nets))
        self.assertEqual(sum(int(r['nodes']) for r in nodes.values()), 7948)
        for k, r in keyed(saved, *SITE, 'side').items():
            for name in r:
                self.assertEqual(nodes[k][name], r[name])
        for k, r in nodes.items():
            self.assertEqual(r['assumed_mm'], '0.5')
            self.assertLess(float(r['full_reindex']), 1e-9)
            for order in (128, 256, 512):
                self.assertRegex(r['digest_'+str(order)], '^[0-9a-f]{64}$')
            weight = exact(r, 'full_weight')
            self.assertGreaterEqual(weight, F(17, 12))
            m = exact(r, 'length')*weight**2
            change = sum(exact(r, f) for f in ('refinement', 'primitive', 'projected'))
            self.assertGreaterEqual(exact(r, 'full_numerical'), m*change)
            self.assertGreaterEqual(exact(r, 'full_tail'), m*exact(r, 'remainder'))
            self.assertGreaterEqual(exact(r, 'full_charge'),
                                    exact(r, 'full_numerical')+exact(r, 'full_tail'))
            self.assertGreaterEqual(exact(r, 'full_charge'), exact(r, 'allowance'))
            self.assertGreaterEqual(exact(self.nets[k], 'allowance'), exact(r, 'full_charge'))
            self.assertLess(exact(self.nets[k], 'allowance'), FLOOR)

    def test_direct_contour_budgets(self):
        trials = keyed(rows('direct_budgets'), *SITE, 'side', 'origin', 'setting')
        errors = keyed(rows('direct_uncertainty'), *SITE, 'side', 'origin', 'term')
        totals = keyed(rows('direct_rims'), *SITE, 'side')
        self.assertEqual(set(totals), set(self.nets))
        mid = dict(source=256, radial=12, angular=64, digits=9, gauss=8)
        for k, r in totals.items():
            peak, line = [trials[*k, o, 'fine'] for o in ORIGINS]
            self.assertEqual(peak['edges'], line['edges'])
            self.assertEqual(peak['crossings'], line['crossings'])
            for term, floor in FLOORS.items():
                shift = abs(float(peak[term])-float(line[term]))
                costs, protected = [], []
                for o in ORIGINS:
                    fine = trials[*k, o, 'fine']
                    value = float(fine[term])
                    extra = (max(float(fine[f]) for f in ('drift', 'alt_drift'))
                             if term in ('net', 'circulation') else float(fine['root_charge']))
                    changes = {a: abs(value-float(trials[*k, o, f'{a}_{n}'][term])) for a, n in mid.items()}
                    parts = dict(floor=floor, independent=abs(value-float(fine['alt_'+term])),
                                 drift_or_roots=extra, **changes)
                    e = errors[*k, o, term]
                    self.assertEqual(parts, {f: float(e[f]) for f in parts})
                    self.assertLess(max(shift, parts['independent'], *changes.values()), floor)
                    costs.append(sum(parts.values()))
                    protected.append(max(F(costs[-1]), sum(map(F, parts.values()))))
                    self.assertEqual(float(e['subtotal']), costs[-1])
                total = max(costs)+shift
                self.assertEqual(bounds(r, term), around(float(peak[term]), total))
                q = self.nets[k]
                if term == 'net':
                    self.assertEqual(float(q['rounding']), up(max(F(0), max(protected)+F(shift)-F(total))))
                self.assertEqual(bounds(q, term), combine(bounds(r, term), around(0., float(q['allowance']))))

    def test_direct_errors_at_actual_widths(self):
        pairs = keyed(rows('comparison'), *SITE)
        self.assertEqual(set(pairs), set(self.new))
        for k, r in self.new.items():
            self.assertEqual((r['h_mm'], r['assumed_mm']), ('0.5', '0.5'))
            lam = float(r['lam'])
            self.assertEqual(lam, (2*float(r['width_mm']))**2)
            for s in SIDES:
                self.assertEqual(bounds(r, s), bounds(self.nets[*k, s], 'net'))
            estimate, pct, margin = error(r)
            self.assertEqual(bounds(r, 'estimate'), estimate)
            self.assertEqual(bounds(r, 'pct'), pct)
            self.assertEqual(bounds(r, 'margin'), margin)
            self.assertEqual((sign(margin), r['decision']), ('positive', 'pass'))
            lo, hi = at_width(self.transfers[k[0]], lam)
            a = pairs[k]
            self.assertEqual([bounds(a, f) for f in ('lower', 'upper', 'measured')], [lo, hi, pct])
            self.assertEqual((float(a['above']), float(a['below'])), (pct[1]-lo[1], hi[2]-pct[2]))
            self.assertLessEqual(lo[1], pct[1])
            self.assertGreaterEqual(hi[2], pct[2])

    def test_separate_value_validation(self):
        checks = keyed(rows('validation'), 'release', 'side')
        values = keyed(rows('values'), *SITE, 'side', 'origin')
        self.assertEqual(set(values), {(*k, o) for k in self.nets for o in ORIGINS})
        for k, v in values.items():
            self.assertEqual(bounds(v, 'observed'), bounds(self.nets[k[:-1]], 'net'))
            self.assertLessEqual(float(v['low_observed']), float(v['net']))
            self.assertGreaterEqual(float(v['high_observed']), float(v['net']))
            self.assertEqual(float(v['difference']), up(abs(exact(v, 'observed')-exact(v, 'net'))))
            p = self.probes[k[0], k[-2], k[-1], v['site'], '0.0']
            self.assertEqual((p['phase_x'], p['phase_z']), k[2:4])
            if v['lam'] in ('0.0', '1.0'):
                self.assertEqual(v['net'], self.probes[k[0], k[-2], k[-1], v['site'], v['lam']]['net'])
        for (label, side), row in checks.items():
            def select(name):
                return [r for r in group(name, label) if r['side'] == side]
            readings = select('values')
            probes = readings+select('probes')
            costs = {f: max(float(r['net_'+f]) for r in probes) for f in ('alternate', 'gauss', 'drift')}
            costs['direct'] = max(float(r['difference']) for r in readings)
            self.assertEqual(costs, {k: float(row[k]) for k in costs})
            self.assertEqual(float(row['total']), up(sum(map(F, costs.values()))))
            total = sum(exact(checks[label, s], 'total') for s in SIDES)
            endpoint = self.endpoints[label]
            extra = up(total*abs(exact(endpoint, 'low_scale')))
            self.assertEqual(float(row['additional_pct']), extra)
            allowance = around(0., up(F(extra)+exact(endpoint, 'rounding_pct')))
            rule = self.transfers[label]
            for term, rate in [('lower', 'd'), ('upper', 'e')]:
                self.assertEqual(bounds(rule, rate), bounds(self.slopes[label], term))
                self.assertEqual(bounds(rule, 'square_'+term),
                                 combine(bounds(endpoint, term), allowance))

    def test_both_strict_tests_at_both_ends(self):
        conditions = keyed(rows('conditions'), 'release', 'side', 'lam')
        unresolved = set()
        for name, r in self.transfers.items():
            slacks = []
            for side, direction, rate in [('lower', 1, 'e'), ('upper', -1, 'd')]:
                start = list(map(F, bounds(r, 'square_'+side)))
                d = list(map(F, bounds(r, rate)))
                for lam in (0, 1):
                    k = name, side, str(lam)
                    condition = conditions[k]
                    center = 1+direction*(start[0]-(1-lam)*d[0])
                    limits = [1+direction*(a-(1-lam)*b) for a, b in product(start[1:], d[1:])]
                    lower, upper = min(limits), max(limits)
                    tests = (4*lower-3*center, 5*center-4*upper)
                    fields = ('center', 'low', 'high', 'minus', 'plus')
                    self.assertEqual(tuple(F(condition[f]) for f in fields), (center, lower, upper, *tests))
                    slacks.append(min(tests))
                    self.assertEqual(condition['resolved'], str(min(tests) > 0))
                    if min(tests) <= 0:
                        unresolved.add(k)
            self.assertEqual(float(r['slack']), float(min(slacks)))
            self.assertEqual(r['enclosure'], 'sufficient' if min(slacks) > 0 else 'inconclusive')
            lo, hi = at_width(r, 0)
            self.assertEqual(float(r['low_all']), min(float(r['low_square_lower']), lo[1]))
            self.assertEqual(float(r['high_all']), max(float(r['high_square_upper']), hi[2]))
        self.assertEqual(unresolved, {('core_low', 'lower', '0'), ('core_low', 'upper', '0'),
                                      ('tilt_low', 'upper', '0'), ('tilt_high', 'lower', '0')})

    def test_scale_before_normalizing(self):
        data = rows('scaling')
        self.assertEqual(Counter(r['source'] for r in data), {'r366': 156, 'derivative': 768, 'direct': 10})
        for r, old in zip(data[:156], rows('scaling', 366), strict=True):
            for k in old:
                self.assertEqual(r[k.replace('nominal', 'reference_value')], old[k])
        unique = keyed(data, 'source', 'release', 'quantity')
        for label, side, origin, i, term in product(('gamma_low', 'gamma_high'), SIDES,
                                                    ORIGINS, range(32), ('center', 'lower', 'upper')):
            r = unique['derivative', label, f'{side}_{origin}_{i}_{term}']
            for key, name in [('measured', label), ('reference_value', 'nominal')]:
                c = self.controls[name, side, origin, str(i)]
                cost = self.costs[name, side, origin]
                self.assertEqual(bounds(r, key), around(float(c[term]), float(cost['total'])))
        for r in data:
            scale = float(r['scale'])
            if r['source'] == 'derivative':
                self.assertEqual(scale, .9 if r['release'] == 'gamma_low' else 1.1)
            if r['source'] == 'direct':
                side, w, x, z = r['quantity'].split('_')
                self.assertEqual(scale, 3960/3240)
                for key, name in [('measured', 'gamma_high'), ('reference_value', 'gamma_low')]:
                    s = self.new[name, 'point' if w == '0.0' else 'full', x, z]
                    self.assertEqual(bounds(r, key), bounds(s, side))
            expected = times((scale,)*3, bounds(r, 'reference_value'))
            delta = combine(bounds(r, 'measured'), expected)
            self.assertEqual(bounds(r, 'predicted'), expected)
            self.assertEqual(bounds(r, 'discrepancy'), delta)
            self.assertLessEqual(delta[1], 0.)
            self.assertGreaterEqual(delta[2], 0.)
            self.assertLess(abs(delta[0]), 6e-13)

    def test_two_distinct_gap_controls(self):
        small = self.results['gap_low']
        tests = [r for r in rows('conditions', 374) if r['assumed_min_mm'] == '0.5']
        slack = min(F(r['intercept'])+min(0, F(r['slope'])) for r in tests)
        self.assertEqual(float(small['slack']), float(slack))
        for side, key, direction in [('lower', 'low_all', -1), ('upper', 'high_all', 1)]:
            worst = max(1-F(r['margin_low'])-min(0, F(r['rate_low'])) for r in tests if r['side'] == side)
            self.assertEqual(float(small[key]), direction*up(worst))
        large = self.results['gap_high']
        old, = [r for r in rows('summary', 376) if r['scope'] == 'all']
        self.assertEqual(large['low_all'], old['low_lower'])
        self.assertEqual(large['high_all'], old['high_upper'])
        self.assertEqual(large['slack'], old['slack'])
        self.assertEqual(sign(bounds(old, 'd')), 'positive')
        self.assertEqual(sign(bounds(old, 'e')), 'positive')
        self.assertEqual((small['source'], large['source']), ('r374', 'r376'))

    def test_all_direct_intervals_and_decisions(self):
        small = [r for n in (367, 368) for r in rows('comparison', n)
                 if r['readings'] == 'direct' and r['assumed_mm'] == '0.5']
        observations = rows('observations')+small+rows('direct_observations', 375)
        self.assertEqual((len(small), len(observations)), (3, 47))
        matched = {r['release']: r for r in rows('comparison', 366)}
        self.assertEqual(set(self.results), set(matched))
        for label, r in self.results.items():
            self.assertEqual(bounds(r, 'factor'), bounds(self.reference['nominal'], 'factor'))
            self.assertEqual(bounds(r, 'effect'), bounds(self.reference[label], 'effect'))
            for field in ('role', 'gap_mm', 'core_mm', 'gamma_mm2_s', 'tilt_deg'):
                self.assertEqual(r[field], matched[label][field])
            self.assertEqual(matched[label]['decision'], 'sufficient')
            self.assertEqual((r['matched_low'], r['matched_high']),
                             (matched[label]['low_lower'], matched[label]['high_upper']))
            if label in LABELS:
                for key in ('low_all', 'high_all', 'slack', 'enclosure'):
                    self.assertEqual(r[key], self.transfers[label][key])
            direct = [a for a in observations if a['release'] == label]
            for a in direct:
                self.assertEqual(a['assumed_mm'], '0.5')
                self.assertEqual(bounds(a, 'effect'), bounds(r, 'effect'))
                self.assertEqual(bounds(a, 'factor'), bounds(r, 'factor'))
                estimate, pct, margin = error(a)
                self.assertEqual((estimate, pct, margin), tuple(bounds(a, v) for v in
                                 ('estimate', 'pct', 'margin')))
                self.assertEqual((a['decision'], sign(margin)), ('pass', 'positive'))
            lo = min(float(a['low_pct']) for a in direct)
            hi = max(float(a['high_pct']) for a in direct)
            self.assertEqual((lo, hi), (float(r['direct_low']), float(r['direct_high'])))
            self.assertLessEqual(float(r['low_all']), lo)
            self.assertGreaterEqual(float(r['high_all']), hi)
            self.assertEqual((r['direct_count'], r['passes'], r['misses'], r['unresolved']),
                             (str(len(direct)), str(len(direct)), '0', '0'))
            self.assertEqual(float(r['slack']) > 0, r['enclosure'] == 'sufficient')
        self.assertEqual(Counter(r['enclosure'] for r in self.results.values()),
                         {'sufficient': 6, 'inconclusive': 3})

    def test_prior_misses_and_open_results_preserved(self):
        self.assertEqual(Counter(r['decision'] for r in rows('comparison', 354)),
                         {'pass': 32, 'fail': 3, 'unresolved': 1})
        self.assertTrue(any(r['release'] == 'gap_low' and r['fraction'] == '0.75'
                            and r['decision'] == 'fail' for r in rows('comparison', 353)))
        cases = {r['assumed_mm']: r['decision'] for r in rows('comparison', 367)
                 if r['readings'] == 'direct'}
        self.assertEqual((cases['0.0'], cases['0.375'], cases['0.5']), ('fail', 'unresolved', 'pass'))
        previous, = [r for r in rows('summary', 376) if r['scope'] == 'previous']
        self.assertEqual(previous['enclosure'], 'inconclusive')

    def test_published_table_rounds_both_ranges_outward(self):
        report = (BASE/'RING_FIXED_TRANSFER.md').read_text()
        names = ('Nominal', 'Circulation −10%', 'Circulation +10%', 'Core 1.8 mm', 'Core 2.2 mm',
                 'Gap 7 mm', 'Gap 9 mm', 'Tilt 25°', 'Tilt 35°')
        order = (*LABELS[:5], *GAPS, *LABELS[-2:])
        self.assertEqual(tuple(self.results), order)
        for name, label in zip(names, order, strict=True):
            r = self.results[label]
            def interval(lo, hi):
                return rounded(r[lo], math.floor)+'% to '+rounded(r[hi], math.ceil)+'%'
            decision = 'Pass' if r['enclosure'] == 'sufficient' else 'Open'
            self.assertIn(f"| {name} | {interval('low_all', 'high_all')} | {decision} | "
                          f"{interval('direct_low', 'direct_high')} | {r['passes']}/{r['direct_count']} |",
                          report)
