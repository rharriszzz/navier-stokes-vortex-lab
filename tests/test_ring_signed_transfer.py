"""Independent examples for the signed full-correction transfer."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb, inf, nextafter
import unittest

import numpy as np

from physics_first import ring_signed_axes as axes, ring_signed_charges as guards
from physics_first import ring_signed_remainder as residual, ring_true_width as true
from physics_first import ring_slope_axes as series
from physics_first.ring_calibration import Interval
from physics_first.ring_fixed_transfer import conditions
from physics_first.ring_gap_point import harmonic_bounds
from physics_first.ring_gap_point_axes import Response
from physics_first.ring_gap_remainder import TERMS
from physics_first.ring_gap_width import FULL, Transfer
from physics_first.ring_mean_modes import basis
from physics_first.ring_mixed_check import cuts
from physics_first.ring_offsets import PHASES
from physics_first.ring_offsets_check import fixed
from physics_first.ring_phase import AxisCuts
from physics_first.ring_signed_controls import LABELS, recover
from physics_first.ring_slope_verify import fixture
from physics_first.ring_width_bound import Moments, moments


class ProtectedResidual(unittest.TestCase):
    def test_all_four_differences_by_independent_ordered_products(self):
        n = 6
        rms = np.arange(n*n, dtype=float).reshape(n, n)/31.
        data = Moments(np.zeros_like(rms), rms, 0)
        terms = residual.products(data)
        a, d = true.catalogue()[:2]
        delta = series.differences()[0]
        da, dr = delta['value']
        dd, ds = delta['rate']
        for index in (0, 1, 10, 16, 29, 31):
            values = [F(0)]*4
            for i in range(max(0, index-16), min(15, index)+1):
                j = index-i
                weight = F(comb(15, i)*comb(16, j), comb(31, index))
                for x, z in product(range(n), repeat=2):
                    for k, l in ((x, z), (z, x)):
                        left = (ds[1, i, k], d.radii[1, 0, k], abs(d.centers[1, i, k]), dd[1, i, k])
                        right = (abs(a.centers[1, j, l]), da[1, j, l], dr[1, j, l], a.radii[1, 0, l])
                        for m in range(4):
                            values[m] += weight*F(rms[x, z])*F(left[m])*F(right[m])
            self.assertEqual(values, [terms[k][index] for k in TERMS[:-1]])
        self.assertEqual([v[0] for v in terms.values()], [0]*4)
        self.assertTrue(all(v[-1] > 0 for v in terms.values()))

    def test_every_protected_term_and_strict_endpoints(self):
        source, curve = fixture(power=4)
        data = moments(source, curve, 2048)
        (raw, rounded, final), _, old, records = residual.enclosure(data)
        for i, r in enumerate(records):
            for k in TERMS:
                self.assertGreaterEqual(r[k], raw[k][FULL, i])
            self.assertEqual((r['center'], r['center_guard'], r['mixed']),
                             tuple(old[i][k] for k in ('center', 'center_guard', 'product')))
            s = sum(F(r[k]) for k in TERMS)+F(r['center_guard'])
            self.assertGreaterEqual(F(r['radius']), s)
            self.assertLess(F(r['lower']), F(r['center'])-s)
            self.assertGreater(F(r['upper']), F(r['center'])+s)
            self.assertLessEqual(final['lower'][FULL, i], rounded['lower'][FULL, i])
            self.assertGreaterEqual(final['upper'][FULL, i], rounded['upper'][FULL, i])

    def test_nonzero_interaction_at_off_knot_positions_and_interior_widths(self):
        source, curve = fixture(power=4)
        group = residual.enclosure(moments(source, curve, 2048))[0][2]
        for phase in ((.254, .111), (1-.25/PHASES, 1/3)):
            points = cuts(curve, phase, AxisCuts())
            one = series.split(source, curve, points, phase, independent=False)[:, FULL]
            for lam in (0., .43, .94, 1.):
                rate = true.split(source, curve, points, phase, lam, independent=True)[1, FULL]
                value = rate-sum(one)
                lo, hi = [group[k][FULL] @ basis(lam, 31) for k in ('lower', 'upper')]
                self.assertLess(lo, value)
                self.assertGreater(hi, value)
                if lam == 0.:
                    self.assertGreater(abs(value-group['center'][FULL, 0]), 1e-10)

    def test_cancellation_at_center_retains_guard_and_tiny_terms(self):
        original = dict(center=1., previous=1., radius=1., lower=0., upper=2., mixed=1.,
                        **dict.fromkeys(TERMS[:-1], 2.**-84))
        prior = dict(true_index=0, center=1., center_guard=2.**-60, product=1.,
                     original_radius=1., radius=1.)
        exact = dict.fromkeys(TERMS[:-1], F(0))
        r = residual.protect(original, 1., prior, exact)
        self.assertLess(F(r['lower']), -F(1, 2**60)-F(4, 2**84))
        with self.assertRaisesRegex(ValueError, 'R377 center'):
            residual.protect(original, 1., dict(prior, center=0.), exact)

    def test_largest_change_may_precede_protection(self):
        def sample(x):
            values = np.zeros((3, 32))
            values[2, 5] = x
            values[1, 7] = -x*100
            return dict(lower=-values, upper=values)
        base = [sample(0)]*3
        for changes in ((1., 0., .1), (.3, 1., 0.), (.2, .5, 1.)):
            row = residual.change(base, list(map(sample, changes)))
            self.assertEqual(row['change'], nextafter(1., inf))


class SignedAxes(unittest.TestCase):
    def test_harmonic_guard_against_fraction_loop(self):
        for row in (np.array([2.+3.j]), np.array([-.2, 3.j, 7.2e-281-1j, -.77+.51j]),
                    np.array([complex(0., nextafter(0., 1.)), 1., 3.2j, 1.e-190])):
            self.assertEqual(guards.harmonic_bounds(row), harmonic_bounds(row))

    def test_angular_and_two_distinct_phase_charges(self):
        source, curve = fixture()
        spectrum = series.spectra(source, curve)[0]
        record, rows = guards.charges(curve, spectrum)
        self.assertEqual(len(rows), 20)
        self.assertEqual([(r['kind'], r['mode']) for r in rows],
                         [(k, j) for k in ('value', 'rate') for j in range(2, 12)])
        self.assertGreater(record['seam'], 0)
        self.assertGreaterEqual(F(record['between']), F(record['assignment'])+F(record['seam']))
        self.assertGreaterEqual(F(record['total']),
                                sum(F(record[k]) for k in ('trapezoid', 'assignment', 'between')))
        self.assertGreaterEqual(record['total'], record['original_total'])

    def test_common_shift_removes_shared_signal_before_extrema(self):
        x = np.arange(PHASES, dtype=float)
        z = x.copy()
        x[13], x[32760] = 12., 32762.
        tables = defaultdict(list)
        pair = {k: [Response(v, dict(total=.125), .25)]
                for k, v in [('facing', x), ('far', z)]}
        lo, hi, allowance = axes.contrast('core_low', 0, pair, fixed(-3.), tables)
        self.assertEqual((lo.value, hi.value), (-6., 3.))
        # The sum of the two analytic side costs rounds upward before scaling.
        charge = nextafter(.25, inf)
        self.assertEqual(allowance.value, 3*charge)
        self.assertGreaterEqual(F(allowance.value), F(3, 4))
        self.assertLess(F(allowance.low), 3*F(charge))
        self.assertGreater(F(allowance.high), 3*F(charge))
        self.assertLessEqual(lo.low, -7.5)
        self.assertGreaterEqual(hi.high, 4.5)
        self.assertEqual(len(tables['sectors']), 64)
        self.assertEqual(tables['sectors'][0]['argmin'], 13)
        self.assertEqual(tables['sectors'][-1]['argmax'], 32760)
        self.assertGreater(x.max()-z.min(), 10000)

    def test_different_grids_or_sign_refused(self):
        response = Response(np.zeros(PHASES), dict(total=0.), 0.)
        short = Response(np.zeros(PHASES//2), dict(total=0.), 0.)
        for scale, back in ((fixed(2.), response), (fixed(-1.), short)):
            with self.assertRaises(ValueError):
                axes.contrast('tilt_low', 0, dict(facing=[response], far=[back]),
                              scale, defaultdict(list))

    def test_scope_guard_before_reads(self):
        self.assertEqual(LABELS, ('core_low', 'tilt_low', 'tilt_high'))
        for label in ('nominal', 'core_high', 'gap_high'):
            with self.assertRaisesRegex(ValueError, 'three open'):
                recover(None, label, None)

    def test_strict_quarter_can_govern_either_end_without_a_sign(self):
        for d, e, critical in ((-.1, .2, 0), (.02, .12, 0), (-.2, -.01, 1)):
            rule = Transfer(Interval(-.75, -.78, -.74), fixed(.1), fixed(d), fixed(e))
            checks = list(conditions('tilt_high', rule))
            self.assertEqual(len(checks), 4)
            active = min(checks, key=lambda r: min(r['minus'], r['plus']))
            self.assertEqual((active['side'], active['lam']), ('lower', critical))
            for r in checks:
                m = r['center']
                self.assertEqual(r['resolved'], m > 4*max(m-r['low'], r['high']-m))
