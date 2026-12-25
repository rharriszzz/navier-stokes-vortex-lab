"""Independent reconstruction of R376 from the CSVs using the standard library."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
import math
import operator
from pathlib import Path
import unittest

from tests.test_ring_grid_archive import (BASE, ORIGINS, SIDES, bounds, combine, magnitude,
                                          outward, read, times)
from tests.test_ring_mean_bound_archive import subdivide
from tests.test_ring_gap_width_archive import SITES, around, exact, keyed, up

FOLDER = BASE/'r376'
AXES = ('x', 'z')
P, N = 32768, 65536
TAU = F(up(math.tau))
FLOOR = 2e-5
CHECKS = ('alternate', 'gauss', 'drift', 'period', 'combined')
MID = dict(source=256, radial=12, angular=64, digits=9, order=28)


def rows(name, study=376):
    return read(BASE/f'r{study}'/(name+'.csv'))


def charges(row, fields):
    return sum(exact(row, k) for k in fields)


def signed_sum(*positive, minus=()):
    """One rounding from each exact sum of archived binary numbers."""
    terms = [*positive, *((-m, -u, -l) for m, l, u in minus)]
    return outward(*(float(sum(map(F, column))) for column in zip(*terms, strict=True)))


def basis_value(k, x):
    """Real part of (x + i sqrt(1-x²))^k, evaluated as an integer sum."""
    p, q = x.numerator, x.denominator
    return F(sum(math.comb(k, 2*r)*p**(k-2*r)*(p*p-q*q)**r
                 for r in range(k//2+1)), q**k)


class PointArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modes = {int(r['mode']): r for r in rows('modes')}
        cls.harmonics = keyed(rows('harmonics'), 'side', 'origin', 'k')
        cls.analytic = keyed(rows('charges'), 'side', 'origin', 'axis')
        cls.axis_error = keyed(rows('uncertainty'), 'side', 'origin', 'axis')
        cls.budgets = keyed(rows('moment_budgets'), 'side', 'origin', 'setting')
        cls.parts = keyed(rows('parts'), 'side', 'origin', 'trial', 'part')
        cls.limits, = rows('bounds')
        cls.summary = {r['scope']: r for r in rows('summary')}
        cls.scale = bounds(cls.limits, 'scale')
        cls.sites = {r['case']: r for r in rows('direct_observations')}

    def test_manifest_and_controls(self):
        manifest = (FOLDER/'inputs.sha256').read_text().splitlines()
        self.assertEqual(len(set(manifest)), 115)
        for row in manifest:
            expected, name = row.split()
            self.assertEqual(sha256(Path(name).read_bytes()).hexdigest(), expected)
        checks = json.loads((FOLDER/'controls.json').read_text())
        old = json.loads((BASE/'r375/controls.json').read_text())
        for key in ('geometry', 'direct', 'patches', 'affine'):
            self.assertEqual(checks[key], old[key])
        self.assertLess(checks['max_relative_level'], 1e-10)
        for k, n in dict(disk=2, axes=32, affine=8, circles=24).items():
            self.assertEqual(len(checks[k]), n)
            self.assertEqual({v['normal_y'] for v in checks[k]}, {-1, 1})
        for r in checks['disk']:
            self.assertLess(abs(r['mixed']), r['bound'])
            self.assertAlmostEqual(r['cubic'], -math.pi*1.1**2/8, places=11)
            self.assertLess(max(r['alternate'], r['discrepancy']), 1e-9)
        for r in checks['axes']:
            self.assertLess(abs(r['expected']-r['estimate']), r['limit'])
        self.assertLess(checks['modes']['inversion'], 1e-12)
        self.assertLess(checks['roundoff']['remaining'], 3e-17)
        self.assertEqual(sum(r['count'] for r in checks['roundoff']['knots']), 57344)
        self.assertTrue(all(r['maximum'] < 3e-17 for r in checks['roundoff']['knots']))

    def test_all_point_polynomials_by_independent_exact_moments(self):
        # Four point weights with wrong inverse. The raw moments are
        # 1, t, t²−1/12 and t³−t/4. Solve for the weights on −1,0,1,2.
        records = rows('coefficients')
        self.assertEqual(len(records), 32)
        for i in range(35):
            t = F(i, 34)
            m2, m3 = t*t-F(1, 12), t**3-t/4
            last = (m3-t)/6
            left, right = (m2-t-2*last)/2, (m2+t-6*last)/2
            weights = (left, 1-left-right-last, right, last)
            b = [math.comb(34, s)*i**s*(34-i)**(34-s) for s in range(35)]
            for k, r in enumerate(records):
                self.assertEqual((r['endpoint'], r['mode']), ('1', str(k)))
                v = sum(w*basis_value(k, 2*(j-t)/5) for j, w in enumerate(weights, -1))
                a = list(map(int, r['numerators'].split()))
                stored = F(sum(x*y for x, y in zip(a, b, strict=True)), 34**34*int(r['denominator']))
                self.assertEqual(stored, v-(1, 0, -1, 0)[k % 4])

    def test_seam_and_subdivision(self):
        self.assertEqual(set(self.modes), set(range(32)))
        for k, r in enumerate(rows('coefficients')):
            a, d = list(map(int, r['numerators'].split())), int(r['denominator'])
            m = self.modes[k]
            self.assertEqual(a[0], a[-1])
            jump = F(34*(a[1]-a[0]-a[-1]+a[-2]), d)
            self.assertEqual(jump, F(m['signed_jump']))
            self.assertEqual(up(abs(jump)), float(m['jump']))
            for half in subdivide(a):
                for part in subdivide(half):
                    e = d << 68
                    center = exact(m, 'center')
                    low, high = F(min(part), e), F(max(part), e)
                    self.assertTrue(exact(m, 'low') <= low <= high <= exact(m, 'high'))
                    self.assertGreaterEqual(exact(m, 'radius'), max(high-center, center-low))
                    self.assertGreaterEqual(exact(m, 'amplitude'), max(-low, high))
                    s = [y-x for x, y in zip(part, part[1:])]
                    c = [y-x for x, y in zip(s, s[1:])]
                    self.assertGreaterEqual(exact(m, 'slope'), F(4*34*max(map(abs, s)), e))
                    self.assertGreaterEqual(exact(m, 'curvature'), F(16*34*33*max(map(abs, c)), e))
        self.assertEqual(F(self.modes[6]['signed_jump']), F(1792, 625))
        self.assertEqual(F(self.modes[4]['signed_jump']), F(-128, 125))

    def test_exact_moment_contractions(self):
        data = keyed(rows('moments'), 'side', 'origin', 'x_mode', 'z_mode')
        self.assertEqual(len(data), 4096)
        for side, origin in product(SIDES, ORIGINS):
            signed = mixed = raw = F(0)
            for i, j in product(range(32), repeat=2):
                row = data[side, origin, str(i), str(j)]
                x, z = self.modes[i], self.modes[j]
                a, b = ((1, 0, -1, 0)[k % 4] for k in (i, j))
                contrast = (a+exact(x, 'center'))*(b+exact(z, 'center'))-a*b
                signed += F(math.tau)*exact(row, 'mean')*contrast
                rms = exact(row, 'rms')
                self.assertGreaterEqual(rms, 0)
                mixed += TAU*rms*exact(x, 'radius')*exact(z, 'radius')
                raw += TAU*rms*exact(x, 'amplitude')*exact(z, 'amplitude')
            r = self.budgets[side, origin, 'fine']
            self.assertEqual(exact(r, 'constant'), F(float(signed)))
            self.assertGreaterEqual(exact(r, 'rounding'), abs(signed-exact(r, 'constant')))
            for key, s in [('mixed_poly', mixed), ('raw_poly', raw)]:
                self.assertGreaterEqual(exact(r, key), s)
                self.assertAlmostEqual(float(s), float(r[key]), places=15)
        self.assertEqual(len(self.budgets), 52)
        for r in self.budgets.values():
            self.assertGreater(int(r['angles']), 2*int(r['degree']))
            tail = exact(r, 'length')*(1+F(17, 12)**2)*exact(r, 'velocity')
            self.assertGreaterEqual(exact(r, 'spatial'), tail)
            for value, key in [('mixed', 'mixed_poly'), ('uncentered', 'raw_poly')]:
                s = charges(r, (key, 'spatial'))
                self.assertGreaterEqual(exact(r, value), s)
                self.assertLess(exact(r, value), s+tail/1000)
        self.assertTrue(all(float(r['maximum']) < 1e-9 for r in rows('projection')))

    def test_constant_and_mixed_sensitivities(self):
        records = keyed(rows('moment_uncertainty'), 'side', 'origin', 'term')
        rims = {r['side']: r for r in rows('rims')}
        self.assertEqual(len(records), 12)
        for side, term in product(SIDES, ('constant', 'mixed', 'uncentered')):
            costs = []
            values = []
            for origin in ORIGINS:
                row = records[side, origin, term]
                v = float(self.budgets[side, origin, 'fine'][term])
                values.append(v)
                steps = {k: f'{k}_{n}' for k, n in dict(MID, samples=8192).items()}
                steps['independent'] = 'independent'
                for key, setting in steps.items():
                    diff = abs(v-float(self.budgets[side, origin, setting][term]))
                    self.assertEqual(float(row[key]), diff)
                    self.assertLess(diff, FLOOR)
                self.assertEqual(float(row['floor']), FLOOR)
                self.assertEqual(float(row['subtotal']),
                                 up(charges(row, (*steps, 'floor', 'contraction', 'rounding'))))
                costs.append(exact(row, 'subtotal'))
            shift = abs(values[0]-values[1])
            error = up(max(costs)+F(shift))
            for origin in ORIGINS:
                self.assertEqual(float(records[side, origin, term]['total']), error)
            self.assertEqual(bounds(rims[side], term), around(values[0], error))

    def test_projection_guard_and_turns(self):
        for k in ('geometry', 'lengths'):
            self.assertEqual(rows(k), rows(k, 375))
        self.assertEqual(len(self.harmonics), 260)
        geometry = keyed(rows('geometry'), 'side', 'origin')
        for (side, origin), g in geometry.items():
            base = self.harmonics[side, origin, '0']
            radius = 2*exact(base, 'real')
            self.assertEqual(radius, exact(g, 'radius'))
            for j, key in enumerate(('offset', 'first', 'second')):
                terms = []
                for k in range(1, 65):
                    r = self.harmonics[side, origin, str(k)]
                    terms.append(2*(k+1)**j*(abs(exact(r, 'real'))+abs(exact(r, 'imag'))))
                self.assertEqual(float(g[key]), up(sum(terms)))
            self.assertGreater(exact(g, 'speed'), 0)
            self.assertGreater(exact(g, 'bend'), 0)
            self.assertGreaterEqual(exact(g, 'single')**2*exact(g, 'bend'), F(2, P))
            self.assertGreaterEqual(exact(g, 'length'), F(2*int(g['strips']), P)/exact(g, 'speed')
                                    + F(22, 7*P)+4*exact(g, 'single'))
        for r in rows('lengths'):
            self.assertTrue(0 < exact(r, 'measure') <= exact(r, 'limit'))
            self.assertEqual(r['limit'], geometry[r['side'], r['origin']]['length'])

    def test_point_jump_and_both_interpolation_terms(self):
        terms = keyed(rows('mode_charges'), 'side', 'origin', 'axis', 'mode')
        self.assertEqual(len(terms), 240)
        self.assertEqual(len(self.analytic), 8)
        for key, a in self.analytic.items():
            v, acc = exact(a, 'speed'), exact(a, 'acceleration')
            data = [terms[*key, str(k)] for k in range(2, 32)]
            for r in data:
                m = self.modes[int(r['mode'])]
                size, first, second = (exact(r, k) for k in ('size', 'first', 'second'))
                derivative = second*exact(m, 'radius')+2*first*exact(m, 'slope')*v
                derivative += size*(exact(m, 'curvature')*v*v+exact(m, 'slope')*acc)
                self.assertEqual(float(r['smooth']), up(TAU*derivative))
                self.assertEqual(float(r['jump']), up(size*exact(m, 'jump')))
                self.assertEqual(float(r['curvature']), up(size*exact(m, 'curvature')))
            for k in ('smooth', 'jump', 'curvature'):
                self.assertEqual(float(a[k]), up(sum(exact(r, k) for r in data)))
            contact = int(a['contacts'])*v*exact(a, 'jump')
            self.assertGreaterEqual(exact(a, 'contact'), contact)
            self.assertGreaterEqual(exact(a, 'trapezoid'),
                                    (exact(a, 'smooth')+contact)*(TAU/N)**2/8)
            self.assertGreaterEqual(exact(a, 'assignment'), TAU*exact(a, 'curvature')/(8*P*P))
            self.assertEqual(float(a['seam']), up(exact(a, 'length')*exact(a, 'jump')/(4*P)))
            self.assertEqual(float(a['between']), up(charges(a, ('assignment', 'seam'))))
            self.assertEqual(float(a['total']), up(charges(a, ('trapezoid', 'assignment', 'between'))))
            self.assertLess(float(a['total']), float(a['nearest_total']))

    def test_split_at_knots_between_knots_and_at_wrap(self):
        probes = keyed(rows('probes'), 'side', 'origin', 'axis', 'trial')
        trials = [*(f'prior_{i}' for i in range(8)), 'minimum', 'maximum', 'wrap', *SITES]
        self.assertEqual(set(probes), set(product(SIDES, ORIGINS, AXES, trials)))
        self.assertEqual(len(self.parts), 240)
        for key, r in probes.items():
            side, origin, axis, trial = key
            a = self.analytic[side, origin, axis]
            p = float(r['phase'])
            self.assertEqual(p, float(r['phase_'+axis]))
            position = p*P
            self.assertEqual(int(r['left']), int(position) % P)
            w = position-int(position)
            self.assertEqual(float(r['weight']), w)
            f, s = float(r['first']), float(r['second'])
            predicted = (1-w)*f+w*s
            self.assertEqual(predicted, float(r['estimate']))
            observed = float(r['direct'])
            self.assertEqual(float(r['split']), abs(predicted-observed))
            nearest = f if round(position) == int(position) else s
            self.assertEqual(float(r['nearest']), abs(nearest-observed))
            expected = float(a['total']) if w else up(charges(a, ('trapezoid', 'assignment')))
            self.assertEqual(float(r['limit']), expected)
            self.assertLess(float(r['split']), expected)
            self.assertLess(float(r['nearest']), float(r['nearest_limit']))
            part = self.parts[side, origin, trial, axis]
            for k in ('direct', *CHECKS):
                self.assertEqual(part[k], r[k])
        for (side, origin, _, part), r in self.parts.items():
            self.assertEqual(float(r['subtotal']), up(F(FLOOR)+charges(r, CHECKS)))
            self.assertLess(max(float(r[k]) for k in CHECKS[2:]), 1e-8)
            budget = self.budgets[side, origin, 'fine']
            if part == 'constant':
                self.assertLess(abs(float(r['direct'])-float(budget[part])), FLOOR)
            if part == 'mixed':
                self.assertLess(abs(float(r['direct'])), float(budget['mixed_poly']))

    def test_phase_floors_and_last_changes(self):
        estimates = keyed(rows('budgets'), 'side', 'origin', 'axis', 'setting')
        self.assertEqual(len(estimates), 128)
        probes = rows('probes')
        self.assertEqual(len(self.axis_error), 8)
        for key, r in self.axis_error.items():
            selected = [p for p in probes if (p['side'], p['origin'], p['axis']) == key]
            fine = estimates[*key, 'fine']
            self.assertEqual((int(fine['angles']), int(fine['phases'])), (N, P))
            self.assertEqual(int(fine['degree']), 4095)
            steps = {k: f'{k}_{n}' for k, n in dict(MID, angles=N//2, phases=P//2).items()}
            steps['independent'] = 'independent'
            for k, v in steps.items():
                self.assertEqual(r[k], estimates[*key, v]['change'])
                self.assertLess(float(r[k]), FLOOR)
            for k in CHECKS:
                self.assertEqual(float(r[k]), max(float(p[k]) for p in selected))
            self.assertEqual(float(r['floor']), FLOOR)
            self.assertEqual(float(r['split']),
                             max(float(p[k]) for p in selected for k in ('nearest', 'split')))
            self.assertEqual(float(r['subtotal']), up(charges(r, ('floor', *steps, 'split', *CHECKS))))
            shift = exact(r, 'shift')
            self.assertLess(shift, FLOOR)
            before = max(exact(self.axis_error[key[0], g, key[2]], 'subtotal') for g in ORIGINS)
            self.assertEqual(float(r['total']), up(before+shift))
        for r in estimates.values():
            self.assertRegex(r['digest'], '^[0-9a-f]{64}$')
            self.assertLess(float(r['discarded']), 1e-10)

    def test_common_phase_before_extrema_and_scaling(self):
        self.assertLess(self.scale[2], 0)
        for r in rows('ranges'):
            d = r['axis']
            sectors = [s for s in rows('sectors') if s['axis'] == d]
            self.assertEqual(len(sectors), 64)
            for j, s in enumerate(sectors):
                self.assertEqual(float(s['start']), j/64)
                self.assertEqual(int(s['count']), 512)
                for k in ('argmin', 'argmax'):
                    self.assertEqual(int(s[k])//512, j)
                self.assertTrue(float(s['minimum']) <= float(s['first']) <= float(s['maximum']))
            error, allowance = [up(sum(exact(group[side, 'peak', d], 'total') for side in SIDES))
                                for group in (self.axis_error, self.analytic)]
            self.assertEqual(float(r['uncertainty']), error)
            self.assertEqual(float(r['charge']), allowance)
            for term, op, field in [('minimum', min, 'high_pct'), ('maximum', max, 'low_pct')]:
                v = op(float(s[term]) for s in sectors)
                span = signed_sum(outward(v, v, v), around(0., error))
                self.assertEqual(bounds(r, term), span)
                self.assertEqual(bounds(r, field), times(self.scale, span))
            self.assertEqual(bounds(r, 'allowance'), times(magnitude(self.scale), (allowance,)*3))

    def test_direct_records_identical_to_point_subset(self):
        inventory = dict(nodes=8, budgets=176, uncertainty=64, rims=8, charged=8, observations=4)
        for key, n in inventory.items():
            records = rows('direct_'+key)
            self.assertEqual(len(records), n)
            self.assertEqual(records, [r for r in rows('direct_'+key, 375) if r['width_mm'] == '0.0'])
            for r in records:
                self.assertEqual(r['h_mm'], '0.5')
                self.assertEqual(tuple(float(r['phase_'+d])*P for d in AXES), SITES[r['case']])
        self.assertEqual(sum(int(r['nodes']) for r in rows('direct_nodes')), 902)
        for r in rows('direct_nodes'):
            self.assertEqual(float(r['remainder']), 0.)
            self.assertGreaterEqual(exact(r, 'full_weight'), F(17, 12))
            budget = exact(r, 'length')*exact(r, 'full_weight')**2
            self.assertGreaterEqual(exact(r, 'full_charge'),
                                    budget*charges(r, ('refinement', 'primitive', 'projected')))
        self.assertEqual(set(self.sites), set(SITES))
        for r in rows('comparison', 375):
            if r['lam'] == '0.0':
                self.assertEqual(bounds(r, 'measured'), bounds(self.sites[r['case']], 'pct'))

    def test_flux_closure_both_origins_and_value_charges(self):
        data = keyed(rows('values'), 'side', 'origin', 'case')
        old = keyed([r for r in rows('values', 375) if r['lam'] == '0.0'],
                    'side', 'origin', 'case')
        prior = rows('validation', 375)
        self.assertEqual(set(data), set(product(SIDES, ORIGINS, SITES)))
        for (s, o, name), r in data.items():
            pieces = [self.parts[s, o, name, term] for term in ('constant', 'x', 'z', 'mixed')]
            ref, = [v for v in rows('comparison', 353)
                    if v['release'] == 'gap_high' and v['fraction'] == '0.5']
            value = exact(ref, s)+sum(exact(v, 'direct') for v in pieces)
            self.assertEqual(float(r['value']), float(value))
            self.assertEqual(float(r['difference']), up(abs(value-exact(self.sites[name], s))))
            self.assertEqual(float(r['previous']), up(abs(value-exact(old[s, o, name], 'net'))))
            self.assertTrue(exact(r, 'low_observed') <= value <= exact(r, 'high_observed'))
            for key in CHECKS:
                self.assertEqual(float(r[key]), up(sum(exact(v, key) for v in pieces)))
        validation = rows('validation')
        for r in validation:
            fields = ('difference', 'previous', *CHECKS)
            for key in fields:
                self.assertEqual(exact(r, key), max(exact(v, key) for v in data.values()
                                                    if v['side'] == r['side']))
            self.assertEqual(float(r['subtotal']), up(charges(r, fields)))
            self.assertEqual(float(r['prior_pct']), up(float(prior[0]['additional_pct'])))
            new = F(magnitude(self.scale)[2])*sum(exact(v, 'subtotal') for v in validation)
            self.assertEqual(float(r['new_pct']), up(new))
            self.assertEqual(float(r['total_pct']), up(charges(r, ('prior_pct', 'new_pct'))))
            self.assertEqual(bounds(self.limits, 'validation'), around(0., float(r['total_pct'])))

    def test_independent_signed_predictions(self):
        rims = {r['side']: r for r in rows('rims')}
        components = keyed(rows('components'), 'side', 'case')
        direct = keyed(rows('comparison'), 'case')
        for (side, name), r in components.items():
            for k in ('constant', 'x', 'z', 'mixed'):
                a, b = [self.parts[side, origin, name, k] for origin in ORIGINS]
                charge = max(exact(a, 'subtotal'), exact(b, 'subtotal'))
                shift = abs(float(a['direct'])-float(b['direct']))
                self.assertEqual(bounds(r, k), around(float(a['direct']), up(charge+F(shift))))
            for k in AXES:
                value = combine(bounds(r, 'from_'+k), bounds(r, k))
                self.assertTrue(value[1] <= 0 <= value[2])
            prediction = signed_sum(bounds(r, 'base'), bounds(rims[side], 'constant'),
                                    *(bounds(r, k) for k in ('from_x', 'from_z', 'mixed')))
            self.assertEqual(prediction, bounds(r, 'predicted'))
            self.assertEqual(bounds(r, 'observed'), bounds(self.sites[name], side))
            self.assertTrue(exact(r, 'low_discrepancy') <= 0 <= exact(r, 'high_discrepancy'))
        for name, r in self.sites.items():
            a, b = [bounds(components[s, name], 'predicted') for s in SIDES]
            predicted = times(bounds(r, 'factor'), combine(a, b))
            result = direct[name,]
            self.assertEqual(predicted, bounds(result, 'estimate'))
            self.assertEqual(bounds(result, 'measured'), bounds(r, 'pct'))
            self.assertEqual(result['decision'], 'pass')
            self.assertGreater(min(float(result['above']), float(result['below'])), 0)

    def test_exact_final_endpoint_sums(self):
        r = self.limits
        prior, = rows('endpoint', 375)
        self.assertEqual((r['true_mm'], r['assumed_mm']), ('0.0', '0.5'))
        for key in ('factor', 'effect', 'base', 'scale'):
            self.assertEqual(bounds(r, key), bounds(prior, key))
        self.assertEqual(self.scale, combine(times((100.,)*3, bounds(r, 'factor')),
                                             bounds(r, 'effect'), operator.truediv))
        f, b = rows('rims')
        self.assertEqual((f['side'], b['side']), SIDES)
        c = times(self.scale, combine(bounds(f, 'constant'), bounds(b, 'constant')))
        self.assertEqual(bounds(r, 'constant'), c)
        mixed = times(magnitude(self.scale), signed_sum(bounds(f, 'mixed'), bounds(b, 'mixed')))
        self.assertEqual(bounds(r, 'mixed'), mixed)
        x, z = rows('ranges')
        costs = []
        for q in (x, z):
            self.assertEqual(bounds(r, q['axis']+'_charge'), bounds(q, 'allowance'))
            costs.append(bounds(q, 'allowance'))
        a = signed_sum(mixed, *costs)
        self.assertEqual(a, bounds(r, 'allowance'))
        for key, limit in [('low', 'lower'), ('high', 'upper')]:
            k = signed_sum(bounds(r, 'base'), c, bounds(x, key+'_pct'), bounds(z, key+'_pct'))
            self.assertEqual(k, bounds(r, key+'_knots'))
            extra = bounds(r, 'validation')
            full = signed_sum(k, extra, minus=(a,)) if key == 'low' else signed_sum(k, extra, a)
            self.assertEqual(full, bounds(r, limit))
            self.assertEqual(full, bounds(self.summary['point'], limit))
            for endpoint, i, j, sign in [('low_', 1, 2, -1), ('high_', 2, 1, 1)]:
                exact_total = F(k[i])+F(extra[i])+(-F(a[j]) if key == 'low' else F(a[i]))
                self.assertGreater(sign*(exact(r, endpoint+limit)-exact_total), 0)

    def test_transfer_uses_the_point_lower_and_square_upper(self):
        archive, = rows('summary', 375)
        summary = self.summary
        self.assertEqual(set(summary), {'previous', 'point', 'square', 'all'})
        for key in ('lower', 'upper'):
            self.assertEqual(bounds(summary['previous'], key), bounds(archive, 'point_'+key))
            self.assertEqual(bounds(summary['square'], key), bounds(archive, 'square_'+key))
            source = 'point' if key == 'lower' else 'square'
            self.assertEqual(bounds(summary['all'], key), bounds(summary[source], key))
        for key in ('d', 'e'):
            self.assertEqual(bounds(summary['all'], key), bounds(archive, key))
            m, lo, hi = map(F, bounds(archive, key))
            self.assertGreater(m, 4*max(m-lo, hi-m))
        for r in rows('direct_observations', 375):
            self.assertTrue(exact(summary['all'], 'low_lower') < exact(r, 'low_pct')
                            <= exact(r, 'high_pct') < exact(summary['all'], 'high_upper'))
        self.assertEqual(int(summary['all']['controls']), 10)
        self.assertEqual(int(summary['all']['measured_misses']), 0)

    def test_strict_margins_with_exact_stored_numbers(self):
        rules = keyed(rows('conditions'), 'scope', 'side')
        self.assertEqual(len(rules), 8)
        for scope, summary in self.summary.items():
            slacks = []
            for key, direction in [('lower', 1), ('upper', -1)]:
                r = rules[scope, key]
                limit = bounds(summary, key)
                center = 1+direction*F(limit[0])
                low, high = sorted(1+direction*F(v) for v in limit[1:])
                self.assertEqual((center, low, high), tuple(F(r[k]) for k in ('center', 'low', 'high')))
                self.assertEqual(F(r['minus']), center-4*(center-low))
                self.assertEqual(F(r['plus']), center-4*(high-center))
                slack = center-4*max(center-low, high-center)
                self.assertEqual(float(r['slack']), float(slack))
                self.assertEqual(r['resolved'], str(slack > 0))
                slacks.append(slack)
            self.assertEqual(float(summary['slack']), float(min(slacks)))
            self.assertEqual(summary['enclosure'], 'sufficient' if min(slacks) > 0 else 'inconclusive')
        self.assertLess(float(self.summary['previous']['slack']), 0.)
        self.assertGreater(float(self.summary['all']['slack']), .00246)
        self.assertGreater(float(self.summary['all']['low_lower']), -.98574)
        self.assertLess(float(self.summary['all']['high_upper']), -.81404)
