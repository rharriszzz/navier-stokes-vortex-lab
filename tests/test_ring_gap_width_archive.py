"""Reconstruct R375 independently from the stored measurements and the earlier controls."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
import math
import operator
from pathlib import Path
import unittest

from tests.test_ring_grid_archive import (BASE, FLOORS, ORIGINS, SIDES, bounds, classification,
                                          combine, magnitude, outward, read, times)
from tests.test_ring_offsets_archive import AXES, P, T, plus

FOLDER = BASE/'r375'
SITES = {'lower': (17082, 32254), 'upper': (752, 16020),
         'narrow': (10001.5, 26431.25), 'wide': (31937.75, 16955.5)}
REFINEMENTS = dict(source=256, radial=12, angular=64, digits=9, order=28)


def rows(name, n=375):
    return read(BASE/f'r{n}'/(name+'.csv'))


def exact(r, key):
    return F(float(r[key]))


def up(x):
    return math.nextafter(float(x), math.inf) if x else 0.


def around(x, e):
    return outward(x, x-e, x+e)


def keyed(records, *fields):
    result = {tuple(r[k] for k in fields): r for r in records}
    if len(result) != len(records):
        raise AssertionError('duplicate '+str(fields))
    return result


def sign(v):
    c, a, b = v
    return classification(c, max(c-a, b-c))


class GapEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = json.loads((FOLDER/'controls.json').read_text())
        cls.endpoint, = rows('endpoint')
        cls.slope, = rows('slopes')
        cls.summary, = rows('summary')
        cls.factor = bounds(cls.endpoint, 'factor')
        cls.effect = bounds(cls.endpoint, 'effect')
        cls.scale = combine(times((100.,)*3, cls.factor), cls.effect, operator.truediv)

    def test_binding_and_controls(self):
        manifest = (FOLDER/'inputs.sha256').read_text().splitlines()
        self.assertEqual(len(set(manifest)), 58)
        for entry in manifest:
            digest, path = entry.split()
            self.assertEqual(sha256(Path(path).read_bytes()).hexdigest(), digest)
        prior = json.loads((BASE/'r364/controls.json').read_text())
        for key in ('geometry', 'direct', 'patches'):
            self.assertEqual(self.controls[key], [r for r in prior[key] if r['release'] == 'gap_high'])
        for key in ('modes', 'disk'):
            self.assertEqual(self.controls[key], json.loads((BASE/'r373/controls.json').read_text())[key])
        self.assertEqual(self.controls['axes'], json.loads((BASE/'r374/controls.json').read_text())['disk'])
        self.assertLess(self.controls['max_relative_level'], 1e-10)
        self.assertEqual(len(self.controls['direct']), 4)
        for path in FOLDER.glob('*.csv'):
            for row in read(path):
                self.assertEqual(row['release'], 'gap_high')
                if 'index' in row:
                    self.assertEqual(row['index'], '2')
        earlier, = [r for r in rows('summary', 374) if float(r['assumed_min_mm']) == .5]
        self.assertEqual(earlier['all_widths'], 'sufficient')
        self.assertLess(float(earlier['largest_all']), .97674)

    def test_signed_full_square_reference(self):
        prior, = [r for r in rows('comparison', 353)
                  if r['release'] == 'gap_high' and r['fraction'] == '0.5']
        self.assertEqual(bounds(prior, 'factor'), self.factor)
        self.assertEqual(bounds(prior, 'effect'), self.effect)
        self.assertEqual(bounds(prior, 'pct'), bounds(self.endpoint, 'base'))
        self.assertEqual(self.scale, bounds(self.endpoint, 'scale'))
        self.assertEqual(sign(self.scale), 'negative')
        old, = [r for r in rows('widths', 364) if r['release'] == 'gap_high' and r['width_index']=='16']
        for k in ('lower', 'upper', 'low_knots', 'high_knots', 'allowance'):
            self.assertEqual(bounds(self.endpoint, k), bounds(old, k))
        for side in SIDES:
            b, = [r for r in rows('budgets', 363) if (r['release'], r['side'], r['origin'],
                  r['setting']) == ('gap_high', side, 'peak', 'fine')]
            self.assertEqual(self.endpoint[side+'_spatial'], b['remainder'])
            self.assertGreaterEqual(exact(b, 'remainder'),
                exact(b, 'length')*(1+F(17, 12)**2)*exact(b, 'velocity'))
            self.assertEqual(float(b['mixed']), up(float(b['mixed_poly'])+float(b['remainder'])))
        self.assertEqual(bounds(old, 'allowance'), plus(*(bounds(self.endpoint, field)
                         for field in ('x_charge', 'z_charge', 'mixed'))))

    def test_direct_samples_and_node_charges(self):
        old = keyed([r for r in rows('nodes', 365) if r['release'] == 'gap_high'], 'case', 'side')
        samples = rows('direct_nodes')
        self.assertEqual(len(samples), 20)
        matched = set()
        for r in samples:
            k = r['case'], r['side']
            self.assertEqual(tuple(float(r['phase_'+a])*P for a in AXES), SITES[r['case']])
            self.assertEqual(float(r['h_mm']), .5)
            self.assertLess(float(r['full_reindex']), 1e-9)
            for n in (128, 256, 512):
                self.assertEqual(len(r[f'digest_{n}']), 64)
            if r['archived'] == 'True':
                matched.add(k)
                for column, value in old[k].items():
                    self.assertEqual(r[column], value)
            weight = exact(r, 'full_weight')
            self.assertGreaterEqual(weight, F(17, 12))
            m = exact(r, 'length')*weight**2
            self.assertGreaterEqual(exact(r, 'full_numerical'), m*sum(exact(r, f)
                for f in ('refinement', 'primitive', 'projected')))
            self.assertGreaterEqual(exact(r, 'full_tail'), m*exact(r, 'remainder'))
            self.assertGreaterEqual(exact(r, 'full_charge'),
                                    exact(r, 'full_numerical')+exact(r, 'full_tail'))
            self.assertGreaterEqual(float(r['full_charge']), float(r['allowance']))
            self.assertLess(float(r['full_charge']), 2e-5)
        self.assertEqual(matched, set(product(SITES, SIDES)))
        saved = {r['case']: r for r in rows('comparison', 365) if r['release'] == 'gap_high'}
        controls = rows('direct_matched')
        self.assertEqual(len(controls), 4)
        for r in controls:
            self.assertEqual(r['assumed_mm'], r['width_mm'])
            for k, v in saved[r['case']].items():
                self.assertEqual(r[k], v)

    def test_direct_refinements(self):
        fields = ('side', 'case', 'width_mm', 'assumed_mm')
        rows_by_setting = keyed(rows('direct_budgets'), *fields, 'origin', 'setting')
        errors = keyed(rows('direct_uncertainty'), *fields, 'origin', 'term')
        totals = keyed(rows('direct_rims'), *fields)
        self.assertEqual((len(rows_by_setting), len(errors), len(totals)), (528, 192, 24))
        for k, row in totals.items():
            peak, line = [rows_by_setting[*k, o, 'fine'] for o in ORIGINS]
            self.assertEqual((peak['edges'], peak['crossings']), (line['edges'], line['crossings']))
            for term, floor in FLOORS.items():
                shift = abs(float(peak[term])-float(line[term]))
                costs = []
                for o in ORIGINS:
                    e = errors[*k, o, term]
                    fine = rows_by_setting[*k, o, 'fine']
                    value = float(fine[term])
                    alternate = abs(value-float(fine['alt_'+term]))
                    extra = (max(float(fine[s]) for s in ('drift', 'alt_drift'))
                             if term in ('net', 'circulation') else float(fine['root_charge']))
                    changes = {a: abs(value-float(rows_by_setting[*k, o, f'{a}_{n}'][term]))
                        for a, n in dict(source=256, radial=12, angular=64, digits=9, gauss=8).items()}
                    terms = dict(floor=floor, independent=alternate, drift_or_roots=extra, **changes)
                    for field, expected in terms.items():
                        self.assertEqual(float(e[field]), expected)
                    costs.append(sum(terms.values()))
                    self.assertEqual(float(e['subtotal']), costs[-1])
                    self.assertEqual(float(e['shift']), shift)
                    self.assertLess(max(alternate, shift, *changes.values()), floor)
                self.assertEqual(bounds(row, term), around(float(peak[term]), max(costs)+shift))

    def test_direct_signed_estimates(self):
        nodes = keyed(rows('direct_nodes'), 'case', 'width_mm', 'side')
        nets = keyed(rows('direct_charged'), 'case', 'width_mm', 'side')
        raw = keyed([r for r in rows('direct_rims') if r['assumed_mm'] == '0.5'],
                    'case', 'width_mm', 'side')
        self.assertEqual(set(nets), set(raw))
        self.assertEqual(set(nodes), set(raw))
        for key, r in nets.items():
            self.assertEqual(r['allowance'], nodes[key]['full_charge'])
            charge = around(0., float(r['allowance']))
            for term in FLOORS:
                self.assertEqual(bounds(r, term), combine(bounds(raw[key], term), charge))
        direct = keyed(rows('direct_observations'), 'case', 'width_mm')
        comparison = keyed(rows('comparison'), 'case', 'width_mm')
        self.assertEqual(set(direct), set(comparison))
        self.assertEqual(len(direct), 10)
        for key, r in direct.items():
            self.assertEqual(r['assumed_mm'], '0.5')
            self.assertEqual(float(r['lam']), (2*float(r['width_mm']))**2)
            self.assertEqual(tuple(float(r['phase_'+a])*P for a in AXES), SITES[r['case']])
            front, back = [bounds(nets[*key, s], 'net') for s in SIDES]
            estimate = times(self.factor, combine(front, back))
            pct = combine(times((100.,)*3, combine(estimate, self.effect)), self.effect, operator.truediv)
            margin = combine((1.,)*3, magnitude(pct))
            self.assertEqual(bounds(r, 'estimate'), estimate)
            self.assertEqual(bounds(r, 'pct'), pct)
            self.assertEqual(bounds(r, 'margin'), margin)
            self.assertEqual(sign(margin), 'positive')
            self.assertEqual(r['decision'], 'pass')
            self.assertEqual(bounds(comparison[key], 'measured'), pct)
        worst = min(direct, key=lambda k: float(direct[k]['low_pct']))
        self.assertEqual(worst, ('lower', '0.0'))
        self.assertAlmostEqual(float(direct[worst]['pct']), -.97718527126, places=10)

    def test_integer_reconstruction_of_all_endpoint_sums(self):
        fields = ('side', 'origin', 'true_index')
        first = keyed(rows('initial_controls'), *fields)
        old = keyed(rows('original_sums'), *fields)
        final = keyed(rows('remainder'), *fields)
        self.assertEqual(set(final), set(product(SIDES, ORIGINS, map(str, range(32)))))
        self.assertEqual(set(first), set(final))
        self.assertEqual(set(old), set(final))
        self.assertEqual(self.controls['intermediate_shortfalls'], 0)
        losses, failures = 0, []
        for k, row in final.items():
            before = old[k]
            terms = ('rate_change', 'value_shift', 'value_change', 'rate_shift', 'mixed')
            self.assertEqual(row['center'], first[k]['center'])
            self.assertEqual(row['previous'], first[k]['radius'])
            self.assertEqual(row['mixed'], first[k]['product'])
            base = exact(first[k], 'center')
            initial = sum(exact(first[k], f) for f in ('derivative', 'value', 'product'))
            self.assertLess(exact(first[k], 'lower'), base-initial)
            self.assertGreater(exact(first[k], 'upper'), base+initial)
            for name in ('center', 'previous', *terms):
                self.assertEqual(row[name], before[name])
            # Align all binary significands with one common power of two.
            values = [float(row[f]) for f in terms]
            a, b, c, d, e = values
            self.assertEqual(up(a+b+c+d+e), float(before['radius']))
            numbers = values+[float(row['center'])]
            for v in (before, row):
                numbers.extend(float(v[f]) for f in ('radius', 'lower', 'upper'))
            pairs = [x.as_integer_ratio() for x in numbers]
            unit = max(b for _, b in pairs)
            integers = [a*(unit//b) for a, b in pairs]
            total = sum(integers[:5])
            mid, original, lo, hi, radius, left, right = integers[5:]
            self.assertEqual(F(before['exact_sum']), F(total, unit))
            self.assertEqual(F(before['rad_diff']), F(original-total, unit))
            self.assertEqual(F(before['lo_slack']), F(mid-total-lo, unit))
            self.assertEqual(F(before['hi_slack']), F(hi-mid-total, unit))
            losses += original < total
            if not lo < mid-total <= mid+total < hi:
                failures.append(k)
            self.assertEqual(float(row['radius']), max(float(before['radius']), up(F(total, unit))))
            self.assertGreater(radius, total)
            self.assertGreaterEqual(radius, original)
            self.assertLessEqual(left, lo)
            self.assertGreaterEqual(right, hi)
            self.assertLess(left, mid-total)
            self.assertGreater(right, mid+total)
        self.assertEqual((losses, failures), (6, [('far', 'peak', '5')]))

    def test_rate_refinements_and_floors(self):
        start = keyed(rows('initial_uncertainty'), 'side', 'origin')
        end = keyed(rows('sensitivity'), 'side', 'origin')
        self.assertEqual(set(start), set(product(SIDES, ORIGINS)))
        self.assertEqual(set(end), set(start))
        for name, records in [('initial_budgets', start), ('refinements', end)]:
            data = keyed(rows(name), 'side', 'origin', 'setting')
            self.assertEqual(len(data), 52)
            for r in data.values():
                self.assertGreater(int(r['samples']), 2*int(r['degree']))
                if records is end:
                    self.assertEqual(int(r['checks']), 32)
                    self.assertEqual(float(r['change']), max(float(r[k]) for k in ('before', 'after')))
            for k, r in records.items():
                terms = {f: float(data[*k, f'{f}_{n}']['change'])
                         for f, n in dict(**REFINEMENTS, samples=8192).items()}
                terms['independent'] = float(data[*k, 'independent']['change'])
                if records is start:
                    group = [p for p in rows('initial_probes') if (p['side'], p['origin']) == k]
                    for field in ('alternate', 'gauss', 'drift'):
                        terms[field] = max(float(p[field]) for p in group)
                    terms['integral'] = max(float(p['discrepancy']) for p in rows('initial_integrals')
                                            if (p['side'], p['origin'])==k)
                for key, value in terms.items():
                    self.assertEqual(float(r[key]), value)
                self.assertLess(max(terms.values()), 2e-5)
                shift = float(r['shift'])
                self.assertLess(shift, 2e-5)
                costs = max(float(records[k[0], o]['subtotal']) for o in ORIGINS)
                if records is start:
                    terms['floor'] = 2e-5
                    self.assertEqual(float(r['floor']), 2e-5)
                    total = up(costs+shift)
                else:
                    self.assertEqual(shift, max(float(r['before']), float(r['after'])))
                    self.assertEqual(r['previous'], start[k]['total'])
                    total = up(math.fsum((float(r['previous']), costs, shift)))
                self.assertEqual(float(r['subtotal']), up(math.fsum(terms.values())))
                self.assertEqual(float(r['total']), total)

    def test_phase_charges_and_seams(self):
        fields = ('side', 'origin', 'axis')
        budgets = keyed(rows('budgets'), *fields, 'setting')
        errors = keyed(rows('uncertainty'), *fields)
        charges = keyed(rows('charges'), *fields)
        self.assertEqual(len(budgets), 128)
        self.assertEqual(set(errors), set(product(SIDES, ORIGINS, AXES)))
        self.assertEqual(set(charges), set(errors))
        guard = keyed(rows('geometry'), 'side', 'origin')
        self.assertEqual(len(rows('lengths')), 24)
        for r in rows('lengths'):
            self.assertGreater(float(r['measure']), 0.)
            self.assertLess(float(r['measure']), float(r['limit']))
            self.assertEqual(r['limit'], guard[r['side'], r['origin']]['length'])
        for k, r in charges.items():
            self.assertEqual(r['length'], guard[k[:2]]['length'])
            jump = float(r['jump'])
            self.assertEqual(int(r['contacts']), 14)
            self.assertGreater(jump, 0.)
            total = float(r['smooth'])+14*float(r['speed'])*jump
            self.assertAlmostEqual(float(r['trapezoid']), total*(math.tau/T)**2/8, delta=1e-18)
            self.assertAlmostEqual(float(r['seam']), jump*float(r['length'])/(4*P), delta=1e-18)
            self.assertEqual(float(r['between']), up(float(r['seam'])+float(r['assignment'])))
            self.assertEqual(float(r['total']), up(math.fsum(float(r[f]) for f in
                                                            ('trapezoid', 'assignment', 'between'))))
            probes = [v for v in rows('probes') if tuple(v[f] for f in fields) == k]
            self.assertEqual(len(probes), 15)
            self.assertEqual({p['trial'] for p in probes}, {*SITES, 'minimum', 'maximum', 'wrap',
                                                            *(f'prior_{j}' for j in range(8))})
            for p in probes:
                at_knot = (float(p['phase'])*P).is_integer()
                lim = up(float(r['trapezoid'])+float(r['assignment'])) if at_knot else float(r['total'])
                self.assertEqual(float(p['limit']), lim)
                difference = abs(float(p['expected'])-float(p['prediction']))
                self.assertEqual(float(p['difference']), difference)
                self.assertLess(difference, lim)
            terms = {f: float(budgets[*k, f'{f}_{n}']['change']) for f, n in
                     dict(**REFINEMENTS, angles=T//2, phases=P//2).items()}
            terms['independent'] = float(budgets[*k, 'independent']['change'])
            for f in ('split', 'alternate', 'gauss', 'drift'):
                terms[f] = max(float(p['difference' if f == 'split' else f]) for p in probes)
            self.assertLess(max(terms.values()), 2e-5)
            e = errors[k]
            for f, v in terms.items():
                self.assertEqual(v, float(e[f]))
            self.assertEqual(float(e['floor']), 2e-5)
            self.assertEqual(float(e['subtotal']), up(math.fsum([2e-5, *terms.values()])))
            largest = max(float(errors[k[0], o, k[2]]['subtotal']) for o in ORIGINS)
            self.assertLess(float(e['shift']), 2e-5)
            self.assertEqual(float(e['total']), up(largest+float(e['shift'])))

    def test_signed_rate_across_every_phase_and_width(self):
        data = keyed(rows('remainder'), 'side', 'origin', 'true_index')
        errors = keyed(rows('sensitivity'), 'side', 'origin')
        signed = rows('signed')
        self.assertEqual([int(r['true_index']) for r in signed], list(range(32)))
        for r in signed:
            def limit(side, name):
                v = float(data[side, 'peak', r['true_index']][name])
                return around(v, float(errors[side, 'peak']['total']))
            for term, a, b in [('minimum', 'lower', 'upper'), ('maximum', 'upper', 'lower')]:
                v = combine(limit('facing', a), limit('far', b))
                self.assertEqual(v, bounds(r, term))
                self.assertEqual(times(self.scale, v), bounds(r, b))
        limits = {r['axis']: r for r in rows('ranges')}
        for d, r in limits.items():
            sectors = [a for a in rows('sectors') if a['axis'] == d]
            self.assertEqual(len(sectors), 64)
            for i, a in enumerate(sectors):
                self.assertEqual((float(a['start']), int(a['count'])), (i/64, P//64))
                self.assertTrue(float(a['minimum']) <= float(a['first']) <= float(a['maximum']))
                for f in ('argmin', 'argmax'):
                    self.assertEqual(int(a[f])//(P//64), i)
            def total(table):
                return up(sum(float(x['total']) for x in rows(table)
                              if x['axis'] == d and x['origin'] == 'peak'))
            error, charge = total('uncertainty'), total('charges')
            self.assertEqual((error, charge), (float(r['uncertainty']), float(r['charge'])))
            self.assertEqual(bounds(r, 'allowance'), times(magnitude(self.scale), (charge,)*3))
            for term, op, key in [('minimum', min, 'high_pct'), ('maximum', max, 'low_pct')]:
                value = around(op(float(s[term]) for s in sectors), error)
                self.assertEqual(value, bounds(r, term))
                self.assertEqual(times(self.scale, value), bounds(r, key))
        extra = plus(*(bounds(limits[d], 'allowance') for d in AXES))
        self.assertEqual(extra, bounds(self.slope, 'allowance'))
        for name, k, op in [('lower', 'low', min), ('upper', 'high', max)]:
            residual = tuple(map(op, zip(*(bounds(a, name) for a in signed))))
            self.assertEqual(residual, bounds(self.slope, 'residual_'+k))
            subtotal = plus(residual, *(bounds(limits[d], k+'_pct') for d in AXES))
            value = combine(subtotal, extra) if name == 'lower' else plus(subtotal, extra)
            self.assertEqual(value, bounds(self.slope, name))
            self.assertEqual(sign(value), self.slope['sign_'+name])

    def test_split_rates_integrals_and_centered_products(self):
        index = ('side', 'origin', 'site')
        split = keyed(rows('initial_probes'), *index, 'lam')
        direct = keyed(rows('reconstruction'), *index, 'lam')
        residuals = keyed(rows('remainder'), 'side', 'origin', 'true_index')
        axis = keyed(rows('probes'), 'side', 'origin', 'trial', 'axis')
        self.assertEqual(set(split), set(product(SIDES, ORIGINS, SITES, ('0.0', '0.25', '0.5', '1.0'))))
        self.assertEqual(set(split), set(direct))
        for k, row in direct.items():
            s, o, name, lam = k
            self.assertEqual(row['rate'], split[k]['rate'])
            x, z = [float(axis[s, o, name, d]['expected']) for d in AXES]
            net = float(row['rate'])-(x+z)
            self.assertEqual(net, float(row['residual']))
            u = F(lam)
            weights = [math.comb(31, j)*u**j*(1-u)**(31-j) for j in range(32)]
            for f in ('lower', 'upper'):
                v = sum(w*exact(residuals[s, o, str(j)], f) for j, w in enumerate(weights))
                self.assertAlmostEqual(float(v), float(row[f]), delta=1e-17)
                self.assertTrue(v < F(net) if f == 'lower' else F(net) < v)
        integrals = keyed(rows('initial_integrals'), *index)
        small = keyed(rows('centered'), *index)
        self.assertEqual(set(integrals), set(product(SIDES, ORIGINS, SITES)))
        self.assertEqual(set(small), set(integrals))
        for k, r in integrals.items():
            self.assertEqual(r['point'], split[*k, '0.0']['net'])
            self.assertEqual(r['square'], split[*k, '1.0']['net'])
            change = float(r['square'])-float(r['point'])
            self.assertEqual(change, float(r['change']))
            difference = abs(change-float(r['integral']))
            self.assertEqual(difference, float(r['discrepancy']))
            self.assertLess(difference, 1e-9)
            first = residuals[*k[:2], '0']
            c = small[k]
            a, b = [float(c[f]) for f in ('centered', 'independent')]
            v = float(direct[*k, '0.0']['residual'])-float(first['center'])
            self.assertEqual(v, float(c['reconstructed']))
            self.assertEqual(c['radius'], first['radius'])
            self.assertLess(max(abs(a), abs(b), abs(v)), float(c['radius']))
            self.assertEqual(max(abs(a-b), abs(a-v), abs(b-v)), float(c['discrepancy']))
            self.assertLess(float(c['discrepancy']), 2e-5)
        errors = keyed(rows('sensitivity'), 'side', 'origin')
        checks = keyed(rows('checks'), 'site', 'lam')
        self.assertEqual(len(checks), 16)
        for k, r in checks.items():
            rates = [around(float(split[s, 'peak', *k]['rate']), float(errors[s, 'peak']['total']))
                     for s in SIDES]
            v = times(self.scale, combine(*rates))
            self.assertEqual(v, bounds(r, 'probe'))
            self.assertLess(float(self.slope['low_lower']), v[1])
            self.assertGreater(float(self.slope['high_upper']), v[2])
        # Compare the signed integral itself with a difference of two
        # independently measured contrasts on the same physical grid.
        obs = keyed(rows('direct_observations'), 'case', 'width_mm')
        for site, origin in product(SITES, ORIGINS):
            front, back = [float(integrals[s, origin, site]['integral']) for s in SIDES]
            signed = self.scale[0]*(front-back)
            observed = float(obs[site, '0.5']['pct'])-float(obs[site, '0.0']['pct'])
            self.assertAlmostEqual(signed, observed, delta=1e-9)
            self.assertTrue(float(self.slope['low_lower']) < signed < float(self.slope['high_upper']))

    def test_value_sensitivity_and_each_measured_interval(self):
        samples = keyed(rows('direct_charged'), 'side', 'case', 'width_mm')
        comparisons = rows('values')
        self.assertEqual(len(comparisons), 40)
        for r in comparisons:
            v = bounds(samples[r['side'], r['case'], r['width_mm']], 'net')
            self.assertEqual(v, bounds(r, 'observed'))
            x = float(r['net'])
            self.assertTrue(v[1] <= x <= v[2])
            self.assertEqual(abs(x-v[0]), float(r['difference']))
        parts = rows('validation')
        self.assertEqual([r['side'] for r in parts], list(SIDES))
        for r in parts:
            subset = [v for v in comparisons if r['side'] == v['side']]
            direct = max(float(v['difference']) for v in subset)
            subset += [v for v in rows('initial_probes') if v['side'] == r['side']]
            errors = [max(float(v['net_'+f]) for v in subset) for f in ('alternate', 'gauss', 'drift')]
            self.assertEqual(direct, float(r['direct']))
            self.assertEqual(up(math.fsum([direct, *errors])), float(r['total']))
        charge = up(F(magnitude(self.scale)[2])*sum(exact(r, 'total') for r in parts))
        self.assertTrue(all(float(r['additional_pct']) == charge for r in parts))
        for row in rows('comparison'):
            t = 1.-float(row['lam'])
            for key, other in [('lower', 'upper'), ('upper', 'lower')]:
                a = plus(bounds(self.endpoint, key), around(0., charge))
                self.assertEqual(a, bounds(self.summary, 'square_'+key))
                value = combine(a, times((t,)*3, bounds(self.slope, other))) if t else a
                self.assertEqual(bounds(row, key), value)
            self.assertGreater(float(row['above']), 0)
            self.assertGreater(float(row['below']), 0)
            self.assertEqual(float(row['above']), float(row['low_measured'])-float(row['low_lower']))
            self.assertEqual(float(row['below']), float(row['high_upper'])-float(row['high_measured']))

    def test_both_strict_conditions_over_the_continuum(self):
        cases = keyed(rows('conditions'), 'side', 'lam')
        self.assertEqual(set(cases), set(product(('lower', 'upper'), ('0', '1'))))
        unresolved = []
        for (side, width), r in cases.items():
            t = 1-int(width)
            a, b, c = map(F, bounds(self.summary, 'square_'+side))
            other = 'upper' if side == 'lower' else 'lower'
            d, e, f = map(F, bounds(self.slope, other))
            direction = 1 if side == 'lower' else -1
            m = 1+direction*(a-t*d)
            l, u = sorted([1+direction*(b-t*f), 1+direction*(c-t*e)])
            self.assertEqual(tuple(F(r[v]) for v in ('center', 'low', 'high')), (m, l, u))
            self.assertEqual((F(r['minus']), F(r['plus'])), (m-4*(m-l), m-4*(u-m)))
            slack = m-4*max(m-l, u-m)
            self.assertEqual(float(r['slack']), float(slack))
            self.assertEqual(r['resolved'], str(slack > 0))
            if slack <= 0:
                unresolved.append((side, width))
        self.assertEqual(unresolved, [('lower', '0')])
        self.assertEqual(self.summary['slack'], cases['lower', '0']['slack'])
        self.assertEqual(self.summary['enclosure'], 'inconclusive')
        self.assertEqual((self.summary['controls'], self.summary['measured_misses']), ('10', '0'))
        self.assertEqual(sign(bounds(self.slope, 'lower')), 'positive')
        self.assertEqual(sign(bounds(self.slope, 'upper')), 'positive')
        self.assertEqual(self.summary['low_all'], self.summary['low_point_lower'])
        self.assertEqual(self.summary['high_all'], self.summary['high_square_upper'])
        self.assertGreater(float(self.summary['point_lower']), -1.)
        self.assertLess(float(self.summary['low_all']), -1.)
