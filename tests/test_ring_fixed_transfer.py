"""Independent small examples for the fixed-width error and derivative checks."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb, inf, nextafter
import unittest

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_fixed_endpoint import LABELS, sensitivity
from physics_first.ring_fixed_rate import change, contract, enclose, integers
from physics_first.ring_fixed_readings import locations, match
from physics_first.ring_fixed_transfer import compare, conditions, rule_for
from physics_first.ring_gap_width import Transfer
from physics_first.ring_grid_check import columns
from physics_first.ring_offsets_check import fixed
from physics_first.ring_true_width import catalogue
from physics_first.ring_width_bound import Moments


def bernstein(values, t):
    """Exact de Casteljau evaluation without product weights."""
    row = list(map(F, values))
    while len(row) > 1:
        row = [(1-t)*a+t*b for a, b in zip(row, row[1:])]
    return row[0]


class ExactRate(unittest.TestCase):
    def test_common_denominator_including_subnormal(self):
        a = np.array([[0., -1e12], [nextafter(0., 1.), 1./3]])
        b, d = integers(a)
        self.assertEqual(d, 2**1074)
        self.assertEqual(b.shape, a.shape)
        for i in np.ndindex(a.shape):
            self.assertEqual(F(b[i], d), F(a[i]))

    def test_shared_index_and_both_directions(self):
        a = np.array([[.2, -3.], [1., 0.], [2.5, 1.]])
        c = np.array([[.25, 3.], [-1., 2.]])
        b = np.array([[-1., 2.], [0., 6.]])
        values = contract(a, c, b)
        self.assertEqual(len(values), 4)
        for t in (F(0), F(1, 3), F(3, 5), F(1)):
            x = [bernstein(u, t) for u in a.T]
            z = [bernstein(u, t) for u in b.T]
            exact = sum((x[i]*z[j]+z[i]*x[j])*F(c[i, j]) for i, j in product(range(2), repeat=2))
            self.assertEqual(bernstein(values, t), exact)
        self.assertEqual(contract(a, c-c.T, b), [0]*4)

    def test_degree_31_disjoint_control_support(self):
        a, b = np.zeros((16, 1)), np.zeros((17, 1))
        a[5, 0], b[12, 0] = -.25, 1.
        values = contract(a, np.array([[6.]]), b)
        expected = [F(0)]*32
        expected[17] = -3*F(comb(15, 5)*comb(16, 12), comb(31, 17))
        self.assertEqual(values, expected)

    def test_signed_center_and_radius_by_direct_fractions(self):
        means = np.arange(25).reshape(5, 5)*.03125-.25
        rms = abs(means)+.125
        old, new, records = enclose(Moments(means, rms, 0))
        v, d = catalogue()[:2]
        vectors = [a[1, :, :5] for a in (v.centers, v.radii, d.centers, d.radii)]
        a, r, b, s = vectors
        for i in (0, 8, 15, 25, 31):
            center = radius = F(0)
            for j in range(max(0, i-16), min(15, i)+1):
                k = i-j
                weight = F(comb(15, j)*comb(16, k), comb(31, i))
                for l, m in product(range(5), repeat=2):
                    u = F(b[j, l])*F(a[k, m])
                    h = (F(s[j, l])*abs(F(a[k, m]))+abs(F(b[j, l]))*F(r[k, m])
                         +F(s[j, l])*F(r[k, m]))
                    center += weight*u*(F(means[l, m])+F(means[m, l]))
                    radius += weight*h*(F(rms[l, m])+F(rms[m, l]))
            row = records[i]
            self.assertLess(F(row['lower']), F(2*np.pi)*(center-radius))
            self.assertGreater(F(row['upper']), F(2*np.pi)*(center+radius))
            self.assertLessEqual(new['lower'][2, i], old['lower'][2, i])
            self.assertGreaterEqual(new['upper'][2, i], old['upper'][2, i])

    def test_no_loss_of_refinement_sensitivity(self):
        def sample(x, y):
            return {'lower': np.full((3, 32), x), 'upper': np.full((3, 32), y)}
        base = sample(0., 2.)
        for a, b in ((sample(-.25, 2.), sample(0., 2.125)),
                     (sample(0., 2.125), sample(-.25, 2.))):
            charges = change((base, base), (a, b))
            self.assertGreaterEqual(charges['change'], .25)
            self.assertEqual({charges['before'], charges['after']}, {.25, .125})

    def test_sensitivity_exact_small_addend(self):
        rows = [dict(origin=s, floor=2e-5, shift_test=2.**-90,
                     subtotal=2e-5, shift=0., total=2e-5) for s in ('peak', 'line')]
        self.assertEqual(sensitivity(rows), (2e-5, F(1, 2**90)))
        with self.assertRaises(ValueError):
            sensitivity([dict(r, floor=0.) for r in rows])
        with self.assertRaises(ValueError):
            sensitivity(rows[::-1])


class FixedCorrection(unittest.TestCase):
    def test_unique_sites_and_widths(self):
        for label in LABELS:
            cases, sites = locations(label)
            self.assertEqual(set(sites.values()), {c.phase for c in cases})
            self.assertEqual(len(sites), 4)
            self.assertEqual(len(cases), len(set((c.phase, c.width) for c in cases)))
            if label == 'nominal':
                self.assertEqual([c.width for c in cases], [.5, .5, .1875, .46875])
            else:
                self.assertEqual([c.width for c in cases], [0., 0., 0., 0., .5])
                self.assertEqual(cases[-1].phase, (0., .5))

    def test_matched_csv_requires_same_precision_and_blanks(self):
        saved = dict(release='nominal', x='0.5', y='', z='')
        data = dict(release='nominal', x=.5, z=None)
        match(data, saved, 'trial')
        for bad in (dict(saved, x=str(nextafter(.5, 1.))), dict(saved, y='0'), dict(saved, z='None')):
            with self.assertRaises(ValueError):
                match(data, bad, 'trial')

    def test_different_release_or_width_refused(self):
        start = dict(release='nominal', width_index=16, assumed_mm=.5, rounding_pct=1e-12,
                     **columns(lower=fixed(-.1), upper=fixed(.2)))
        slope = dict(release='nominal', index=2, **columns(lower=fixed(-.2), upper=fixed(.4)))
        rule = rule_for(start, slope, .001)
        self.assertEqual(rule.lower.value, -.1)
        self.assertLess(rule.lower.low, -.101)
        self.assertGreater(rule.upper.high, .201)
        for a, b in [(dict(start, width_index=15), slope), (start, dict(slope, index=0)),
                     (start, dict(slope, release='tilt_low')), (dict(start, assumed_mm=.4), slope)]:
            with self.assertRaises(ValueError):
                rule_for(a, b, 0.)

    def test_no_derivative_sign_assumption(self):
        for d, e in [(-.2, .3), (-.3, -.2), (.2, .3), (0., 0.)]:
            rule = Transfer(fixed(-.1), fixed(.3), fixed(d), fixed(e))
            rows = list(conditions('nominal', rule))
            self.assertEqual(len(rows), 4)
            for r in rows:
                self.assertTrue(r['resolved'])
                t = 1-r['lam']
                m = (1+F(-.1)-t*F(e)) if r['side'] == 'lower' else (1-F(.3)+t*F(d))
                self.assertEqual((r['center'], r['minus'], r['plus']), (m, m, m))
            self.assertEqual(rows, [dict(r, release='nominal') for r in rule.conditions()])

    def test_either_quarter_equality_is_inconclusive(self):
        for l, h, key in [(-.625, -.5, 'minus'), (-.5, -.375, 'plus')]:
            r = Transfer(Interval(-.5, l, h), fixed(.1), fixed(0.), fixed(0.))
            test = next(conditions('nominal', r))
            self.assertEqual(test[key], 0)
            self.assertFalse(test['resolved'])

    def test_affine_quarter_tests_between_endpoints(self):
        rule = Transfer(Interval(-.3, -.31, -.28), Interval(.4, .38, .41),
                        Interval(-.4, -.42, -.38), Interval(.25, .235, .26))
        for side in ('lower', 'upper'):
            at_zero, at_one = [r for r in conditions('nominal', rule) if r['side'] == side]
            for j in range(19):
                lam = F(j, 18)
                for key in ('minus', 'plus'):
                    test = (1-lam)*at_zero[key]+lam*at_one[key]
                    self.assertGreaterEqual(test, min(at_zero[key], at_one[key]))
                    self.assertGreater(test, 0)

    def test_inconclusive_enclosure_is_not_a_direct_failure(self):
        rule = Transfer(fixed(-.5), fixed(.25), fixed(-.3), fixed(.8))
        sample = dict(release='nominal', assumed_mm=.5, width_mm=0., lam=0.,
                      phase_x=.5, phase_z=.5, case='point', decision='pass', **fixed(-.2).columns('pct'))
        report = compare('nominal', rule, [sample], defaultdict(list))
        self.assertEqual((report['enclosure'], report['measured_misses']), ('inconclusive', 0))
        miss = dict(sample, decision='fail', **fixed(-1.2).columns('pct'))
        self.assertEqual(compare('nominal', rule, [miss], defaultdict(list))['measured_misses'], 1)
        with self.assertRaises(ValueError):
            compare('nominal', rule, [dict(miss, width_mm=.5, lam=1.)], defaultdict(list))
