"""R314. Exact balances and smooth consistency for one bounded family."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
import json
import unittest
from unittest.mock import patch

from physics_first import compact_momentum as op
from physics_first import compact_momentum_check as check


class CompactTests(unittest.TestCase):
    def test_orbits_exhaust_all_pairs(self):
        columns = op.basis()
        covered = {pair for col in columns for pair in col}
        self.assertEqual(len(covered), sum(map(len, columns)))
        self.assertEqual(sum(x % 2 == 0 for x, _ in op.OFFSETS), 25)
        self.assertEqual(len(op.OFFSETS), 41)
        for a, b in combinations_with_replacement(op.OFFSETS, 2):
            # Same-component products are odd under x reflection, unlike-component
            # products under y reflection. Check the full stabilizer independently.
            odd_axis = int(a[0] % 2 != b[0] % 2)
            killed = any(sorted((tuple(x*s for x, s in zip(a, signs)),
                                 tuple(y*s for y, s in zip(b, signs)))) == [a, b]
                         and signs[odd_axis] == -1 for signs in product((-1, 1), repeat=2))
            self.assertEqual((a, b) in covered, not killed)

    def test_label_uses_component_multiplicity_and_location(self):
        a, b = (0, 2, 0), (1, -1, 1)
        key = op.relative_key(a, b, b)
        self.assertEqual(key, op.relative_key((1, 3, 3), (0, 6, 2), (1, 3, 3)))
        self.assertNotEqual(key, op.relative_key(a, b, a))
        self.assertNotEqual(key, op.relative_key(a, b, (1, 1, -1)))

    def test_signed_face_convention(self):
        self.assertEqual(op.samples((0, 1))[2, 0], -1)
        self.assertEqual(op.samples((1, 0))[-1, 1], 1)
        self.assertEqual(op.samples((0, 3))[0, 0], F(-1, 4))
        self.assertEqual(op.samples((2, 1))[-1, 1], F(-1, 2))
        for n in range(1, 5):
            for a in range(n+1):
                p = a, n-a
                field, _, _ = check.polynomial_case([p], 0)
                for offset, value in op.samples(p).items():
                    self.assertEqual(check.sample(field, offset), value)

    def test_mixed_derivative_sign(self):
        # v=1 transports u=-4y^3, whose negative derivative averages to 1.
        self.assertEqual(op.advect((1, 0), (0, 4)), 1)
        self.assertEqual(op.advect((0, 4), (1, 0)), 0)

    def test_sparse_pivots_and_certificate(self):
        rows = [op.Equation('test', (), {1: F(3), 2: F(-2)}, F(1)),
                op.Equation('test', (), {0: F(1), 1: F(6)}, F(5))]
        _, solution, left = op.eliminate(rows)
        op.verify(rows, solution, left)
        self.assertEqual(solution, {0: 3, 1: F(1, 3)})
        with self.assertRaises(ValueError):
            op.verify(rows, {}, {})
        rows.append(rows[0]._replace(target=F(0)))
        _, solution, left = op.eliminate(rows)
        self.assertEqual(left, {0: 1, 2: -1})
        op.verify(rows, solution, left)
        with self.assertRaises(ValueError):
            op.verify(rows, {}, {2: F(1)})

    def test_all_moment_targets_against_R301(self):
        rows = list(op.moments(op.basis()))
        self.assertEqual(len(rows), 28)
        for row in rows:
            p, q = row.label
            _, exact, rate = check.polynomial_case([p, q], 0)
            for mode in (p, q):
                _, a, r = check.polynomial_case([mode], 0)
                exact -= a
                rate -= r
            self.assertEqual(row.target, exact-rate, row.label)

    def test_repeated_face_in_work_is_not_counted_twice(self):
        a, b = (0, 0, 0), (0, 2, 0)
        weights = dict(force=[], torque=[], work=[('1', [a, a, b])])
        self.assertEqual(check.absolute_balances(weights),
                         {((0, 0), (2, 0)): 1, ((-2, 0), (-2, 0)): 1})

    def test_sign_and_lever_on_two_distinct_output_faces(self):
        weights = dict(force=[], work=[], torque=[('1', [(0, 0, 0), (0, 2, 2)])])
        values = check.absolute_balances(weights)
        # Outputs u(0,2) and v(1,1), in half units relative to the first input.
        self.assertEqual(values[((0, -2), (2, 0))], -2)
        self.assertEqual(values[((-1, -1), (1, 1))], 1)

    def test_square_corner_and_face_parity(self):
        inputs = [(1, 3, 3), (0, -4, -4)]
        self.assertEqual(check.local_pair((0, 0, 0), inputs), ((-4, -4), (3, 3)))
        self.assertIsNone(check.local_pair((0, 2, 0), inputs))
        with self.assertRaises(ValueError):
            check.local_pair((0, 0, 0), [(0, 1, 1), (0, 0, 0)])

    def test_contradiction(self):
        data = op.certificate()
        self.assertEqual(data['retained'], 812)
        self.assertEqual(data['equations'], 1272)
        self.assertEqual(sum(v['pivots'] for v in data['through_first_contradiction'].values()), 148)
        report = check.check_certificate(json.loads(json.dumps(data)))
        self.assertEqual((report['products'], report['columns']), (861, 210))
        self.assertEqual((report['left'], report['right']), (0, '1'))
        self.assertEqual([row['required'] for row in report['cases']],
                         ['0', '0', '-4', '0', '-2/3', '-2'])

    def test_missing_balance_row(self):
        original = op.certificate()
        for kind in ('force', 'torque', 'work'):
            with self.subTest(kind=kind):
                weights = original['weights'].copy()
                weights[kind] = weights[kind][1:]
                with self.assertRaisesRegex(ValueError, 'left side'):
                    check.check_certificate(dict(original, weights=weights))

    def test_changed_target_weight(self):
        data = op.certificate()
        data['weights']['degree_3'][1][0] = '-1/4'
        with self.assertRaisesRegex(ValueError, 'right side'):
            check.check_certificate(data)

    def test_plan_and_replay_binding(self):
        check.prerequisites(check.ROOT)
        with patch.dict(check.INPUTS, {'r313/controls.json': '0'*64}):
            with self.assertRaisesRegex(ValueError, 'changed prerequisite'):
                check.prerequisites(check.ROOT)
