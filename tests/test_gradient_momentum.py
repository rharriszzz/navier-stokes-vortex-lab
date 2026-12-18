"""R315. Conservation, gradient accuracy and the remaining acceleration error."""
from fractions import Fraction as F
from itertools import combinations_with_replacement
import json
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import gradient_momentum as op
from physics_first import gradient_momentum_check as check


class GradientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = op.solve()
        cls.terms = check.unpack(cls.data)
        cls.phi = list(map(F, cls.data['phi']))

    def test_stream_products_for_every_scalar(self):
        streams = [(a, n-a) for n in range(1, 6) for a in range(n+1)]
        for p, q in combinations_with_replacement(streams, 2):
            if sum(p)+sum(q) > 6:
                continue
            expected = check.scalar_response(p, q, 0)
            self.assertEqual(list(op.gradient(p, q)), expected, (p, q))
            self.assertEqual(check.scalar_response(p[::-1], q[::-1], 1), expected)
        with self.assertRaisesRegex(ValueError, 'nonquadratic'):
            check.scalar_response((1, 2), (2, 2), 0)

    def test_scalar_basis_independent(self):
        # Each group of jets can be varied at zero via quadratic or cubic streams.
        modes = [[(2, 0)], [(1, 1)], [(2, 0), (0, 2)],
                 [(0, 1), (2, 1)], [(1, 0), (3, 0)]]
        rows = [op.compact.Equation('phi', (), {i: F(x) for i, x in enumerate(
            check.scalars(stream, 0, 0)) if x}, F(0)) for stream in modes]
        counts, _, _ = op.compact.eliminate(rows)
        self.assertEqual(counts['phi']['pivots'], 5)

    def test_necessary_condition_and_mixed_terms(self):
        self.assertEqual(check.verify_six(self.data), ['-6', '-24', '0', '0', '0'])
        self.assertEqual(op.gradient((0, 2), (1, 2)), (0, 8, 0, 0, 0))
        self.assertEqual(op.gradient((0, 2), (3, 0)), (12, 24, 0, 0, 0))
        self.assertEqual(self.phi, [F(1, 6), 0, 0, 0, 0])
        with self.assertRaisesRegex(ValueError, 'necessary condition'):
            check.check(dict(self.data, phi=['0']*5))

    def test_only_degree_three_rows_change(self):
        original, before = op.compact.system()
        columns, after = op.system()
        self.assertEqual(columns, original)
        self.assertEqual(len(after), 1272)
        self.assertEqual(sum(row['pivots'] for row in self.data['elimination'].values()), 151)
        for row, previous in zip(after, before):
            if row.kind != 'degree_3':
                self.assertEqual(row, previous)
            self.assertEqual(row.target, previous.target)
            self.assertEqual({k: v for k, v in row.coefficients.items() if k < 210},
                             previous.coefficients)

    def test_unpermitted_support_and_reflection(self):
        raw = json.loads(json.dumps(self.data))
        for bad in ((0, 1), (-5, -1), (-6, 0)):
            raw['products'][0][0] = bad
            with self.assertRaisesRegex(ValueError, 'location'):
                check.unpack(raw)
        with self.assertRaisesRegex(ValueError, 'reflection'):
            check.unpack(dict(self.data, products=self.data['products'][1:]))
        with self.assertRaisesRegex(ValueError, 'invalid product'):
            check.unpack(dict(self.data, products=self.data['products']*2))

    def test_cell_shifts_and_axis_exchange(self):
        for r in op.compact.OFFSETS:
            i, dy, dx = check.cell_offset(0, r)
            self.assertEqual((2*dx-i, 2*dy+i), r)
            self.assertEqual(check.cell_offset(1, r), (1-i, dx, dy))

    def test_arbitrary_compact_input_coefficients(self):
        self.assertEqual(check.block_checks(self.terms),
                         dict(force_x=416, force_y=416, torque=431, work=1304))
        altered = self.terms.copy()
        altered.pop(next(iter(altered)))
        with self.assertRaisesRegex(ValueError, 'force'):
            check.block_checks(altered)

    def test_total_balance_on_compact_and_short_periods(self):
        cases = check.field_checks(self.terms)
        self.assertEqual(len(cases), 6)
        for name, case in cases.items():
            self.assertTrue(case['max_Q'])
            self.assertEqual(case['force'], [0, 0])
            self.assertEqual(case['torque'], [] if name.startswith('periodic') else [0, 0])
            self.assertEqual(case['power']['net'], 0)
        self.assertEqual(cases['general']['power']['density'], F(3, 4))
        self.assertEqual(cases['periodic_3x2']['power']['momentum'], F(-681, 250))

    def test_compact_margin(self):
        field = check.isolated_torque_check.examples()['stream']
        field.x[0, 1] = F(1)
        with self.assertRaisesRegex(ValueError, 'margin'):
            check.balance_case(field, self.terms, compact=True, solenoidal=False)

    def test_direct_transverse_means_both_components(self):
        result = check.polynomial_checks(self.terms, self.phi)
        self.assertEqual(result['by_degree'], [6, 12, 28, 44, 74])
        self.assertEqual(result['pure'], 18)
        self.assertEqual(result['without_Q_mismatches'], 12)

    def test_false_gradient_passes_six_but_fails_other_moments(self):
        wrong = [0, F(1, 24), 0, 0, 0]
        self.assertEqual(wrong[0]+4*wrong[1], F(1, 6))
        with self.assertRaisesRegex(ValueError, 'polynomial failure'):
            check.polynomial_checks(self.terms, wrong)

    def test_unavoidable_reversal(self):
        rows = check.force_examples(self.terms, self.phi)
        for row in rows:
            h2 = row['h']**2
            self.assertEqual(row['error'], -h2/6)
            if row['field'] == 'curved':
                self.assertEqual(row['exact'], h2/24)
                self.assertEqual(row['corrected'], -h2/8)
            else:
                self.assertEqual(row['exact'], 0)
        with self.assertRaisesRegex(ValueError, 'force error'):
            check.force_examples(self.terms, self.phi[:4]+[F(1)])

    def test_complex_and_real_wave_references(self):
        x, y = np.meshgrid([.11, .4], [-.3, .2])
        for i in (0, 1):
            real = check.transport_moments.wave_means(x, y, .09, i)
            wide = check.wide_means(x.astype(np.longdouble), y.astype(np.longdouble),
                                    np.longdouble(.09), i)
            np.testing.assert_allclose(real, wide, rtol=0, atol=2.e-14)

    def test_curl_of_error_refines_faster_than_force(self):
        result = check.wave_checks(self.terms)
        self.assertEqual(len(result), 3)
        self.assertLess(result[-1]['reconstructed']['rms'], 1.e-5)
        self.assertGreater(result[-1]['acceleration']['rms'], 1.e-3)
        self.assertTrue(all(r['signed'][0][2] < 0 for r in result))

    def test_plan_and_previous_result(self):
        check.prerequisites(check.prior.ROOT)
        with patch.dict(check.INPUTS, {'r314/certificate.json': '0'*64}):
            with self.assertRaisesRegex(ValueError, 'changed prerequisite'):
                check.prerequisites(check.prior.ROOT)
