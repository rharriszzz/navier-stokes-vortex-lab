"""Standard-library reconstruction from the R359 release, mode, sector and sample tables."""
import json
import math
import operator
import unittest
from itertools import product

from tests.test_ring_grid_archive import (BASE, GAPS, ORIGINS, PHASE, SIDES, SamplingChecks, bounds,
                                          classification, combine, key, magnitude, outward, read, times)
from tests.test_ring_offsets_archive import plus, rounded

FOLDER = BASE/'r359'
LABELS = ('nominal', 'gamma_low', 'gamma_high', 'core_low', 'core_high',
          'gap_low', 'gap_high', 'tilt_low', 'tilt_high')
CHANGES = tuple(label for label in LABELS if label not in GAPS)
NAMES = ('Nominal', 'Circulation −10%', 'Circulation +10%', 'Core 1.8 mm', 'Core 2.2 mm',
         'Gap 7 mm', 'Gap 9 mm', 'Tilt 25°', 'Tilt 35°')


def archived(name):
    return read(FOLDER/(name+'.csv'))


def idx(r):
    return r['release'], r['side'], r['axis'], r['origin']


class TransferArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ideal = {r['release']: r for r in read(BASE/'r353/comparison.csv') if r['fraction'] == '0.5'}
        cls.rows = {r['release']: r for r in archived('comparison')}
        cls.c, cls.r, cls.b, cls.u = [archived(k) for k in
                                     ('samples', 'grid_rims', 'grid_budgets', 'grid_uncertainty')]
        cls.rims = {(*key(r), r['side']): r for r in cls.r}
        cls.budgets = {(*key(r), r['side'], r['origin'], r['setting']): r for r in cls.b}
        cls.joint = {(r['release'], r['side']): r for r in archived('joint_rims')}
        cls.ranges = {(r['release'], r['axis']): r for r in archived('axis_ranges')}
        cls.charges = {idx(r): r for r in archived('axis_charges')}
        cls.errors = {idx(r): r for r in archived('axis_uncertainty')}

    def test_releases(self):
        self.assertEqual(tuple(self.rows), LABELS)
        sources = read(BASE/'ring-experiment/sensitivity.csv')
        self.assertEqual(len(sources), 9)
        for label, src in zip(LABELS, sources, strict=True):
            r = self.rows[label]
            self.assertEqual(r['role'], 'calibration' if label == 'nominal' else 'transfer')
            self.assertEqual(r['source'], 'r358' if label in GAPS else 'r359')
            self.assertEqual(float(r['core_mm'])/1000, float(src['core']))
            self.assertEqual(float(r['gap_mm'])/1000, float(src['gap']))
            self.assertEqual(float(r['gamma_mm2_s'])/1e6, float(src['gamma']))
            self.assertAlmostEqual(float(r['tilt_deg']), math.degrees(float(src['tilt'])))
            for k in ('factor', 'effect'):
                self.assertEqual(bounds(r, k), bounds(self.ideal[label], k))
            self.assertEqual(bounds(r, 'base'), bounds(self.ideal[label], 'pct'))
        for old in read(BASE/'r358/comparison.csv'):
            for k, v in old.items():
                self.assertEqual(self.rows[old['release']][k], v)

    def test_controls(self):
        controls = json.loads((FOLDER/'controls.json').read_text())
        self.assertEqual(len(controls['direct']), 24)
        self.assertLess(controls['max_relative_level'], 1e-10)
        self.assertEqual(len(controls['reindex']), 48)
        for r in controls['direct']:
            strength = float(self.rows[r['release']]['gamma_mm2_s'])*1e-6
            for term in ('circulation', 'interior'):
                self.assertLess(abs(r[term]/strength-.5), 1e-9)
            self.assertLess(r['x_max_mm'], 0.)
            self.assertGreater(r['convexity_mm'], 0.)
            self.assertGreater(r['descent_scaled'], .02)
        self.assertEqual(len(controls['patches']), 12)
        for r in controls['patches']:
            self.assertLess(r['velocity_mm_s'], 1e-8)
            self.assertLess(r['local_coefficient'], 1e-9)
            self.assertEqual(r['samples'], 673)
            self.assertEqual(r['clearance'], 2.-r['extent'])
            self.assertGreater(r['clearance'], 0.)

    def test_direct_measurements(self):
        self.assertEqual(set(map(key, self.c)), set(product(CHANGES, (.5,), PHASE, PHASE)))
        self.assertEqual(set(self.rims), set(product(CHANGES, (.5,), PHASE, PHASE, SIDES)))
        self.assertEqual((len(self.budgets), len(self.u)), (1056, 384))
        SamplingChecks.test_uncertainty(self)
        SamplingChecks.test_signed_decomposition_and_corners(self)
        for r in self.r:
            target = (float(self.rows[r['release']]['gamma_mm2_s'])/2,)*3
            delta = combine(bounds(r, 'circulation'), target)
            self.assertEqual(bounds(r, 'loop_change'), delta)
            self.assertEqual(bounds(r, 'loop_pct'), combine(times((100.,)*3, delta), target,
                                                            operator.truediv))
            self.assertLess(abs(float(r['net'])-float(r['outward'])+float(r['inward'])), 1e-9)
        for r in self.b:
            self.assertLess(float(r['closure']), 1e-8)
            if r['setting'] == 'fine':
                self.assertLess(max(float(r[k]) for k in ('drift', 'alt_drift')), 1e-8)
                self.assertLess(abs(float(r['area_mm2'])-float(r['alt_area'])), 1e-8)

    def test_velocity_remainders_and_modes(self):
        b = archived('joint_budgets')
        self.assertEqual(len(b), 312)
        modes = read(BASE/'r357/modes.csv')
        for r in b:
            n = int(r['order'])
            case = self.rows[r['release']]
            strength = float(case['gamma_mm2_s'])
            inv = 2/float(case['core_mm'])
            minimum = (strength*60*math.pi/(4*math.pi**2*(n+1))*inv**(n+2)*math.factorial(n//2)
                       *2*1.5**n/math.factorial(n)*2*n)
            self.assertGreaterEqual(float(r['velocity_remainder']), minimum)
            self.assertLess(float(r['velocity_remainder']), minimum*(1+1e-12))
            self.assertGreater(int(r['angular_count']), 2*int(r['bandwidth']))
            self.assertAlmostEqual(float(r['mixed_tail']),
                                   float(r['max_length_mm'])*(9/4)**2*float(r['velocity_remainder']),
                                   delta=1e-17)
        pieces = archived('joint_terms')
        self.assertEqual(len(pieces), 9408)
        for label, side in product(CHANGES, SIDES):
            group = [r for r in pieces if (r['release'], r['side']) == (label, side)]
            self.assertEqual({(int(r['x_mode']), int(r['z_mode'])) for r in group},
                             set(product(range(4, 32), repeat=2)))
            for r in group:
                expected = math.tau*float(r['rms'])
                for j in ('x_mode', 'z_mode'):
                    expected *= float(modes[int(r[j])]['amplitude'])
                self.assertEqual(float(r['mixed']), expected)
            fine, = [r for r in b if (r['release'], r['side'], r['origin'], r['setting']) ==
                     (label, side, 'peak', 'fine')]
            self.assertAlmostEqual(math.fsum(float(r['mixed']) for r in group),
                                   float(fine['mixed_poly']), delta=1e-16)
            self.assertEqual(fine['mixed'], self.joint[label, side]['mixed'])

    def test_sensitivity(self):
        b = {(*idx(r), r['setting']): r for r in archived('axis_budgets')}
        self.assertEqual(len(b), 768)
        self.assertEqual(set(self.errors), set(product(CHANGES, SIDES, ('x', 'z'), ORIGINS)))
        self.assertEqual(set(self.charges), set(self.errors))
        mid = dict(angular=64, radial=12, source=256, digits=9, order=28, angles=32768, phases=16384)
        for k, u in self.errors.items():
            for name, n in mid.items():
                self.assertEqual(u[name], b[*k, f'{name}_{n}']['change'])
            self.assertEqual(u['independent'], b[*k, 'independent']['change'])
            keys = ('independent', 'split', 'gauss', 'drift', *mid)
            self.assertLess(max(float(u[name]) for name in (*keys, 'shift')), 2e-5)
            total = 2e-5+sum(float(u[name]) for name in keys)
            self.assertAlmostEqual(total, float(u['subtotal']), delta=1e-17)
            larger = max(float(self.errors[*k[:-1], o]['subtotal']) for o in ORIGINS)
            self.assertEqual(float(u['total']), larger+float(u['shift']))
            ch = self.charges[k]
            trap = (math.tau/65536)**2/8*(float(ch['smooth'])+float(ch['jumps']))
            self.assertAlmostEqual(float(ch['trapezoid']), trap, delta=1e-19)
            self.assertAlmostEqual(float(ch['between']), float(ch['lipschitz'])/65536, delta=1e-18)
            partial = sum(float(ch[n]) for n in ('velocity', 'trapezoid', 'assignment', 'between'))
            self.assertGreaterEqual(float(ch['total']), partial)
        probes = archived('axis_probes')
        self.assertEqual(len(probes), 576)
        for r in probes:
            self.assertLess(abs(float(r['at_node'])-float(r['fine'])), float(r['limit']))
        u = archived('joint_uncertainty')
        self.assertEqual(len(u), 48)
        for r in u:
            keys = ('source', 'radial', 'angular', 'digits', 'order', 'independent', 'samples')
            self.assertLess(max(float(r[k]) for k in (*keys, 'shift')), 2e-5)
            self.assertAlmostEqual(float(r['floor'])+sum(float(r[k]) for k in keys),
                                   float(r['subtotal']), delta=1e-17)
            other = self.joint[r['release'], r['side']]
            term, delta = r['term'], float(r['total'])
            v = float(other[term])
            self.assertEqual(bounds(other, term), outward(v, v-delta, v+delta))

    def test_one_axis(self):
        sectors = archived('axis_sectors')
        self.assertEqual(len(sectors), 1536)
        for label, axis in product(CHANGES, ('x', 'z')):
            group = [s for s in sectors if (s['release'], s['axis']) == (label, axis)]
            self.assertEqual([float(s['start']) for s in group], [i/128 for i in range(128)])
            for i, r in enumerate(group):
                self.assertEqual(float(r['facing'])-float(r['far']), float(r['first']))
                for v in ('argmin', 'argmax'):
                    self.assertEqual(int(r[v])//256, i)
                self.assertEqual(int(r['count']), 256)
            charge, err = [sum(float(table[label, s, axis, 'peak']['total']) for s in SIDES)
                           for table in (self.charges, self.errors)]
            row = self.rows[label]
            scale = combine(times((100.,)*3, bounds(row, 'factor')), bounds(row, 'effect'),
                            operator.truediv)
            change = self.ranges[label, axis]
            for name, op, p in (('maximum', max, 'low_pct'), ('minimum', min, 'high_pct')):
                v = op(float(r[name]) for r in group)
                flux = outward(v, v-err, v+err)
                self.assertEqual(bounds(change, name), flux)
                self.assertEqual(bounds(change, p), times(scale, flux))
            self.assertEqual(bounds(change, 'allowance'), times(magnitude(scale), (charge,)*3))

    def test_all_translations(self):
        for label in CHANGES:
            r = self.rows[label]
            j = plus(*(bounds(self.joint[label, s], 'mixed') for s in SIDES))
            mixed = combine(times((100.,)*3, times(bounds(r, 'factor'), j)),
                            magnitude(bounds(r, 'effect')), operator.truediv)
            x, z = (self.ranges[label, k] for k in ('x', 'z'))
            lo, hi = [plus(bounds(r, 'base'), bounds(x, k), bounds(z, k))
                      for k in ('low_pct', 'high_pct')]
            allowance = plus(bounds(x, 'allowance'), bounds(z, 'allowance'), mixed)
            lower, upper = combine(lo, allowance), plus(hi, allowance)
            worst = tuple(map(max, zip(magnitude(lower), magnitude(upper))))
            margin = combine((1.,)*3, worst)
            for term, val in dict(mixed=mixed, low_knots=lo, high_knots=hi, allowance=allowance,
                                  lower=lower, upper=upper, worst=worst, margin=margin).items():
                self.assertEqual(bounds(r, term), val)
                err = max(val[0]-val[1], val[2]-val[0])
                self.assertEqual(float(r['error_'+term]), err)
                self.assertEqual(r['sign_'+term], classification(val[0], err))
            self.assertEqual(r['sign_margin'], 'positive')
            self.assertEqual(r['decision'], 'sufficient')

    def test_signed_reconstruction(self):
        checks = {(*key(r), r['side']): r for r in archived('checks')}
        self.assertEqual(set(checks), set(self.rims))
        for k, r in checks.items():
            total = plus(*(bounds(r, t) for t in ('base', 'x', 'z', 'mixed')))
            self.assertEqual(bounds(r, 'rebuilt'), total)
            self.assertEqual(bounds(r, 'direct'), bounds(self.rims[k], 'net'))
            self.assertEqual(bounds(r, 'discrepancy'), combine(total, bounds(r, 'direct')))
            self.assertLess(abs(float(r['discrepancy'])), .0001)
            self.assertEqual(r['sign_discrepancy'], 'unresolved')
        for r in self.c:
            first, second = (bounds(checks[*key(r), side], 'rebuilt') for side in SIDES)
            total = times(bounds(r, 'factor'), combine(first, second))
            self.assertEqual(bounds(r, 'rebuilt'), total)
            self.assertEqual(bounds(r, 'discrepancy'), combine(total, bounds(r, 'estimate')))
            self.assertEqual(r['sign_discrepancy'], 'unresolved')
            row = self.rows[r['release']]
            self.assertLessEqual(float(row['low_lower']), float(r['low_pct']))
            self.assertGreaterEqual(float(row['high_upper']), float(r['high_pct']))

    def test_strength_scaling(self):
        checks = archived('scaling')
        self.assertEqual(len({(r['release'], r['quantity']) for r in checks}), 48)
        for r in checks:
            ratio = float(self.rows[r['release']]['gamma_mm2_s'])/3600
            if r['quantity'] == 'viscous_mm2_s':
                ratio = 1.
            self.assertAlmostEqual(float(r['scale']), ratio, places=15)
            predicted = times((float(r['scale']),)*3, bounds(r, 'nominal'))
            self.assertEqual(bounds(r, 'predicted'), predicted)
            self.assertEqual(bounds(r, 'discrepancy'), combine(bounds(r, 'measured'), predicted))
            self.assertLess(abs(float(r['discrepancy'])), float(r['limit']))
            self.assertEqual(r['sign_discrepancy'], 'unresolved')

    def test_report(self):
        report = (BASE/'RING_TRANSFER.md').read_text()
        for label, name in zip(LABELS, NAMES, strict=True):
            r = self.rows[label]
            lo, hi = rounded(r['low_lower'], math.floor), rounded(r['high_upper'], math.ceil)
            margin = math.floor(float(r['low_margin'])*1e5)/1e5
            self.assertIn(f'| {name} | {lo}% | {hi}% | {margin:.5f} |', report)
