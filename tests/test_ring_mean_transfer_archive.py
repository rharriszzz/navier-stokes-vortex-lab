"""Rebuild the six R366 enclosures from the two signs and the common width coefficients."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
import json
import math
import operator
import unittest

from tests import test_ring_mean_range_archive as ranges
from tests.test_ring_grid_archive import (BASE, FLOORS, GAPS, ORIGINS, SIDES, SamplingChecks, bounds,
                                          classification, combine, key, magnitude, outward, read, times)
from tests.test_ring_offsets_archive import AXES, P, T, index, plus, rounded
from tests.test_ring_transfer_archive import CHANGES, LABELS, NAMES

FOLDER = BASE/'r366'


def table(name):
    return read(FOLDER/(name+'.csv'))


def sample(r):
    return (*key(r), r['case'])


class TransferAxes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = defaultdict(list)
        for s in table('axis_sectors'):
            cls.s[ranges.key(s)].append(s)
        cls.u = {index(r): r for r in table('axis_uncertainty')}
        cls.c = {index(r): r for r in table('axis_charges')}
        cls.r = {ranges.key(r): r for r in table('axis_ranges')}
        cls.w = {(r['release'], int(r['width_index'])): r for r in table('axis_widths')}
        cls.results = {r['release']: r for r in table('axis_comparison')}
        cls.b = {(*index(r), r['setting']): r for r in table('axis_budgets')}
        cls.old = {r['release']: r for r in table('limits')}

    def test_all_common_phases(self):
        self.assertEqual(set(self.c), set(product(CHANGES, SIDES, AXES, ORIGINS)))
        self.assertEqual(set(self.c), set(self.u))
        self.assertEqual(set(self.r), set(product(CHANGES, AXES, range(17))))
        self.assertEqual(set(self.s), set(self.r))
        self.assertEqual(set(self.w), set(product(CHANGES, range(17))))
        self.assertEqual(len(self.b), 768)
        self.assertEqual(set(self.results), set(CHANGES))
        ranges.RangeArchive.test_shared_phase_sectors(self)
        ranges.RangeArchive.test_sensitivity(self)

    def test_analytic_charges_and_probes(self):
        for row in self.c.values():
            trap = (math.tau/T)**2/8*(float(row['smooth'])+float(row['jumps']))
            self.assertAlmostEqual(float(row['trapezoid']), trap, delta=1e-18)
            self.assertAlmostEqual(float(row['between']), float(row['lipschitz'])/(2*P), delta=1e-18)
            self.assertGreater(float(row['jumps']), 0.)
            self.assertNotIn('velocity', row)
            subtotal = sum(float(row[k]) for k in ('trapezoid', 'assignment', 'between'))
            self.assertGreaterEqual(float(row['total']), subtotal)
        rows = table('axis_probes')
        self.assertEqual(len(rows), 384)
        for r in rows:
            c = self.c[index(r)]
            x = float(r['phase_'+r['axis']])*P
            self.assertEqual(round(x) % P, int(r['node']))
            limit = float(c['total'])-(float(c['between']) if x.is_integer() else 0.)
            self.assertEqual(float(r['limit']), limit)
            self.assertLess(abs(float(r['direct'])-float(r['estimate'])), min(2e-5, limit))
            self.assertLess(float(r['gauss']), 2e-5)
            self.assertLess(float(r['drift']), 1e-8)

    def test_width_controls_and_final_decision(self):
        for label, row in self.results.items():
            c, mixed = [bounds(self.old[label], k) for k in ('constant', 'mixed')]
            base = bounds(row, 'base')
            lows, highs = [], []
            for q in range(17):
                x, z = [self.r[label, k, q] for k in AXES]
                lo, hi = [plus(base, c, bounds(x, k), bounds(z, k)) for k in ('low_pct', 'high_pct')]
                extra = plus(bounds(x, 'allowance'), bounds(z, 'allowance'), mixed)
                a, b = combine(lo, extra), plus(hi, extra)
                for name, triple in dict(low_knots=lo, high_knots=hi, allowance=extra,
                                         lower=a, upper=b).items():
                    self.assertEqual(bounds(self.w[label, q], name), triple)
                lows.append(a)
                highs.append(b)
            a, b = tuple(map(min, zip(*lows))), tuple(map(max, zip(*highs)))
            worst = tuple(map(max, zip(magnitude(a), magnitude(b))))
            margin = combine((1.,)*3, worst)
            for name, triple in dict(constant=c, mixed=mixed, lower=a, upper=b, worst=worst,
                                     margin=margin).items():
                self.assertEqual(bounds(row, name), triple)
                error = max(triple[0]-triple[1], triple[2]-triple[0])
                self.assertEqual(float(row['error_'+name]), error)
                self.assertEqual(row['sign_'+name], classification(triple[0], error))
            decision = 'sufficient' if row['sign_margin'] == 'positive' else 'inconclusive'
            self.assertEqual(row['decision'], decision)


class TransferEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ideal = {r['release']: r for r in read(BASE/'r353/comparison.csv') if r['fraction'] == '0.5'}
        cls.rows = {r['release']: r for r in table('comparison')}
        cls.rims = {(r['release'], r['side']): r for r in table('joint_rims')}
        cls.samples = {sample(r): r for r in table('samples')}

    def test_releases(self):
        self.assertEqual(tuple(self.rows), LABELS)
        sources = read(BASE/'ring-experiment/sensitivity.csv')
        for g, src in zip(LABELS, sources, strict=True):
            r = self.rows[g]
            self.assertEqual(r['role'], 'calibration' if g == 'nominal' else 'transfer')
            self.assertEqual(r['source'], 'r364' if g in GAPS else 'r366')
            for k in ('core', 'gap'):
                self.assertEqual(float(r[k+'_mm'])/1000, float(src[k]))
            self.assertEqual(float(r['gamma_mm2_s'])/1e6, float(src['gamma']))
            self.assertAlmostEqual(float(r['tilt_deg']), math.degrees(float(src['tilt'])))
            for k in ('factor', 'effect'):
                self.assertEqual(bounds(r, k), bounds(self.ideal[g], k))
            self.assertEqual(bounds(r, 'base'), bounds(self.ideal[g], 'pct'))
        for old in read(BASE/'r364/comparison.csv')+table('axis_comparison'):
            for k, v in old.items():
                self.assertEqual(self.rows[old['release']][k], v)

    def test_controls(self):
        c = json.loads((FOLDER/'controls.json').read_text())
        old = json.loads((BASE/'r364/controls.json').read_text())
        prior = json.loads((BASE/'r359/controls.json').read_text())
        for n in ('modes', 'disk', 'response'):
            self.assertEqual(c[n], old[n])
        for n in ('geometry', 'direct'):
            self.assertEqual(c[n], prior[n])
        self.assertLess(c['max_relative_level'], 1e-10)
        self.assertEqual(len(c['patches']), 12)
        for r in c['patches']:
            self.assertEqual(r['count'], 673)
            self.assertGreater(r['clearance'], 0.)
            self.assertLess(r['velocity'], 1e-8)
            self.assertLess(r['local'], 1e-9)

    def test_mixed_terms_and_velocity_bounds(self):
        modes = read(BASE/'r363/modes.csv')
        terms = table('joint_terms')
        budgets = table('joint_budgets')
        self.assertEqual((len(terms), len(budgets)), (9408, 312))
        self.assertEqual(set(self.rims), set(product(CHANGES, SIDES)))
        for b in budgets:
            case = self.rows[b['release']]
            n = int(b['order'])
            derivative = (float(case['gamma_mm2_s'])*15/(math.pi*(n+1))
                          *(2/float(case['core_mm']))**(n+2)*math.factorial(n//2))
            velocity = 4*n*derivative*(3.25/2)**n/math.factorial(n)
            self.assertGreater(float(b['velocity']), velocity)
            self.assertLess(float(b['velocity']), velocity*(1+2e-13))
            tail = float(b['length'])*(1+(17/12)**2)*float(b['velocity'])
            self.assertAlmostEqual(float(b['remainder']), tail, delta=1e-13)
            self.assertGreater(int(b['angles']), 2*int(b['degree']))
        for k, row in self.rims.items():
            group = [r for r in terms if (r['release'], r['side']) == k]
            self.assertEqual(len(group), 784)
            ref = next(b for b in budgets if (b['release'], b['side']) == k and b['origin'] == 'peak'
                       and b['setting'] == 'fine')
            for name, term, scale in (('mixed', 'rms', 'radius'), ('zero', 'rms', 'amplitude'),
                                      ('constant', 'mean', 'center')):
                for r in group:
                    x, z = [float(modes[int(r[d+'_mode'])][scale]) for d in AXES]
                    expected = math.tau*float(r[term])*(x*z)
                    self.assertEqual(-expected if name == 'constant' else expected, float(r[name]))
                total = math.fsum(float(r[name]) for r in group)
                if name != 'constant':
                    total += float(ref['remainder'])
                self.assertAlmostEqual(total, float(row[name]), delta=1e-16)

    def test_constants_signed_mixed_added(self):
        u = {(r['release'], r['side'], r['term'], r['origin']): r for r in table('joint_uncertainty')}
        self.assertEqual(len(u), 72)
        for k, r in u.items():
            names = ['source', 'radial', 'angular', 'digits', 'order', 'samples', 'independent']
            self.assertLess(max(float(r[name]) for name in [*names, 'shift']), 2e-5)
            self.assertEqual(float(r['floor']), 2e-5)
            self.assertAlmostEqual(float(r['subtotal']), 2e-5+sum(float(r[n]) for n in names),
                                   delta=1e-17)
            e = max(float(u[*k[:-1], o]['subtotal']) for o in ORIGINS)+float(r['shift'])
            x = float(self.rims[k[:2]][k[2]])
            self.assertEqual(bounds(self.rims[k[:2]], k[2]), outward(x, x-e, x+e))
        for r in table('limits'):
            g = r['release']
            for name in ('constant', 'mixed', 'zero'):
                a, b = [bounds(self.rims[g, s], name) for s in SIDES]
                e = bounds(self.ideal[g], 'effect')
                val, divisor = (combine(a, b), e) if name == 'constant' else (plus(a, b), magnitude(e))
                numerator = times((100.,)*3, times(bounds(self.ideal[g], 'factor'), val))
                self.assertEqual(bounds(r, name), combine(numerator, divisor, operator.truediv))

    def test_direct_node_checks(self):
        records = table('grid_nodes')
        self.assertEqual(len(records), 12)
        for r in records:
            self.assertEqual(int(r['order']), 8)
            self.assertEqual(float(r['weight']), 17/12)
            self.assertEqual(float(r['width_mm']), .5)
            self.assertEqual((float(r['phase_x']), float(r['phase_z'])), (0., .5))
            self.assertLess(float(r['reindexed']), 1e-9)
            source = self.rows[r['release']]
            core, gamma = float(source['core_mm']), float(source['gamma_mm2_s'])
            v = gamma*15*(2/core)**18*math.factorial(8)/(17*math.pi)
            expected = 4*v*.25**16/math.factorial(16)
            tail = float(r['remainder'])
            self.assertLess(expected, tail)
            self.assertLess(tail, expected*(1+2e-13))
            errors = [float(r[k]) for k in ('refinement', 'primitive', 'projected')]
            self.assertLess(max(errors), 1e-8)
            exact = Fraction(float(r['length']))*Fraction(17, 12)**2*sum(map(Fraction, [*errors, tail]))
            self.assertGreaterEqual(Fraction(float(r['allowance'])), exact)
            self.assertLess(float(r['allowance']), 2e-5)

    def test_full_measurements(self):
        self.c = [r for r in self.samples.values() if r['case'] == 'full']
        self.r, self.b, self.u = [table(k) for k in ('grid_rims', 'grid_budgets', 'grid_uncertainty')]
        self.rims = {(*key(r), r['side']): r for r in self.r}
        self.budgets = {(*key(r), r['side'], r['origin'], r['setting']): r for r in self.b}
        self.assertEqual((len(self.c), len(self.r), len(self.b), len(self.u)), (6, 12, 264, 96))
        SamplingChecks.test_uncertainty(self)
        for row in self.b:
            self.assertEqual(int(row['crossings']), 2)
            self.assertLess(float(row['closure']), 1e-8)
            if row['setting'] == 'fine':
                for k in ('drift', 'alt_drift'):
                    self.assertLess(float(row[k]), 1e-8)
                for k in ('root_change', 'edge_shift', 'root_shift'):
                    self.assertLess(float(row[k]), 2e-5)
        charged = table('grid_charged')
        for r in charged:
            raw = self.rims[*key(r), r['side']]
            e = float(r['allowance'])
            for t in FLOORS:
                self.assertEqual(bounds(r, t), combine(bounds(raw, t), outward(0., -e, e)))
            target = (float(self.rows[r['release']]['gamma_mm2_s'])/2,)*3
            self.assertEqual(bounds(r, 'loop_change'), combine(bounds(r, 'circulation'), target))
        self.rims = {(*key(r), r['side']): r for r in charged}
        SamplingChecks.test_signed_decomposition_and_corners(self)

    def test_scaling(self):
        rows = table('scaling')
        self.assertEqual(len({(r['release'], r['quantity']) for r in rows}), 156)
        for r in rows:
            ratio = float(self.rows[r['release']]['gamma_mm2_s'])/3600.
            scale = 1. if r['quantity'].startswith('visc') else ratio
            self.assertAlmostEqual(float(r['scale']), scale, places=14)
            predicted = times((float(r['scale']),)*3, bounds(r, 'nominal'))
            self.assertEqual(bounds(r, 'predicted'), predicted)
            self.assertEqual(bounds(r, 'discrepancy'), combine(bounds(r, 'measured'), predicted))
            self.assertEqual(r['sign_discrepancy'], 'unresolved')
            self.assertLess(abs(float(r['discrepancy'])), 2e-4)

    def test_reconstructions(self):
        parts = {(*sample(r), r['side']): r for r in table('grid_sides')}
        self.assertEqual(len(parts), 60)
        check = {(*sample(r), r['side']): r for r in table('checks')}
        self.assertEqual(set(check), set(parts))
        self.assertEqual(len(table('grid_terms')), 480)
        for k, r in check.items():
            independent = parts[k]
            for axis in AXES:
                dx = combine(bounds(r, axis), bounds(independent, axis))
                self.assertEqual(bounds(r, 'difference_'+axis), dx)
                self.assertLess(abs(dx[0]), 2e-5)
            for a in (r, independent):
                rebuilt = plus(*(bounds(a, n) for n in ('base', 'constant', 'x', 'z', 'mixed')))
                self.assertEqual(bounds(a, 'rebuilt'), rebuilt)
                self.assertEqual(bounds(a, 'discrepancy'), combine(rebuilt, bounds(a, 'direct')))
                self.assertLess(abs(float(a['discrepancy'])), 6*2e-5)
                self.assertEqual(a['sign_discrepancy'], 'unresolved')
            self.assertEqual(bounds(r, 'independent'), bounds(independent, 'rebuilt'))
        points = {key(r): r for r in read(BASE/'r359/samples.csv')}
        ends = {(r['release'], int(r['width_index'])): r for r in table('axis_widths')}
        self.assertEqual(len(self.samples), 30)
        for k, r in self.samples.items():
            if r['case'] == 'point':
                old = points.pop(key(r))
                for name in ('effect', 'factor', 'estimate', 'pct', 'margin'):
                    self.assertEqual(bounds(r, name), bounds(old, name))
            g = r['release']
            for limits in (ends[g, 0 if r['case'] == 'point' else 16], self.rows[g]):
                self.assertLessEqual(float(limits['low_lower']), float(r['low_pct']))
                self.assertGreaterEqual(float(limits['high_upper']), float(r['high_pct']))
            for name, delta in (('rebuilt', 'discrepancy'), ('independent', 'difference')):
                a, b = [bounds(check[*k, s], name) for s in SIDES]
                estimate = times(bounds(r, 'factor'), combine(a, b))
                self.assertEqual(bounds(r, name), estimate)
                self.assertEqual(bounds(r, delta), combine(estimate, bounds(r, 'estimate')))
                self.assertLess(abs(float(r[delta])), 12*2e-5*float(r['high_factor']))
                self.assertEqual(r['sign_'+delta], 'unresolved')
        self.assertFalse(points)

    def test_report(self):
        text = (BASE/'RING_MEAN_TRANSFER.md').read_text()
        for g, label in zip(LABELS, NAMES, strict=True):
            r = self.rows[g]
            low = rounded(r['low_lower'], math.floor)
            high = rounded(r['high_upper'], math.ceil)
            margin = math.floor(1e5*float(r['low_margin']))/1e5
            self.assertIn(f'| {label} | {low}% | {high}% | {margin:.5f} |', text)
