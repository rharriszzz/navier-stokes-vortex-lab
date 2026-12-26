"""R400. Exact order, complete reversals, cancellations and restrictions of products."""
from collections import defaultdict
from decimal import Decimal, localcontext
from itertools import product
from types import SimpleNamespace
import unittest

from physics_first.ring_coexist_inputs import Link
from physics_first.ring_separation import Projection, ZERO, compare, distance, nearest, position_key
from physics_first.ring_separation_check import certify, comparisons, levels
from physics_first.ring_separation_inputs import check_prediction, movements


class Arithmetic(unittest.TestCase):
    def test_order_and_display(self):
        with localcontext() as ctx:
            ctx.prec = 80
            root = Decimal(3).sqrt()
            values = {Projection(i, j): (i + root*j)/2 for i, j in product(range(-8, 9), repeat=2)}
            self.assertEqual(len(set(values.values())), 289)
            self.assertEqual(sorted(values), sorted(values, key=values.get))
            for p, n in values.items():
                self.assertEqual(p.sign, (n > 0) - (n < 0))
                self.assertEqual(p.um, f'{n:.9f}')
                self.assertEqual(values[abs(p)], abs(n))
                self.assertEqual(abs(p), abs(-p))
                self.assertEqual((p - p), ZERO)

    def test_near_cancellation_below_display_precision(self):
        # (2+√3)^n and its conjugate have product one.
        x, z = 1, 0
        previous = Projection(x, z)
        for n in range(1, 201):
            x, z = 2*x + 3*z, x + 2*z
            tiny = Projection(x, -z)
            self.assertEqual(x*x - 3*z*z, 1)
            self.assertTrue(ZERO < tiny < previous)
            self.assertLess(-tiny, ZERO)
            if n >= 17:
                self.assertEqual(tiny.um, ZERO.um)
                self.assertNotEqual(tiny, ZERO)
            previous = tiny

    def test_invalid_coefficients(self):
        for x in [1., True, '1', None]:
            with self.assertRaises(ValueError):
                Projection(x, 0)
            with self.assertRaises(ValueError):
                Projection(1, x)

    def test_all_tracing_movements_and_common_translation(self):
        points = [ZERO, Projection(-1, 0), Projection(1, 0), Projection(0, -1), Projection(0, 1)]
        assignments = list(product(points, repeat=2))
        zeros = 0
        for start, end in product(assignments, repeat=2):
            u, v, p = movements(start, end)
            self.assertEqual(movements(end, start), (-u, -v, -p))
            self.assertEqual(p == ZERO, u == v)
            if start != end and p == ZERO:
                zeros += 1
            # Either tracing can be translated as a whole without affecting P.
            q = Projection(123, -29)
            self.assertEqual(movements(start, [t - q for t in end])[2], p)
        self.assertEqual(zeros, 36)

    def test_flight_check_requires_coefficients_and_sign(self):
        p = Projection(-1, 1)
        correct = dict(dx_um='-1', dz_um='1', a='-3/100', b='3/100', model_sign='positive')
        check_prediction(p, correct)
        for k, v in [('dx_um','1'), ('dz_um','0'), ('a','0'), ('b','-3/100'), ('model_sign','zero')]:
            with self.assertRaises(ValueError):
                check_prediction(p, {**correct, k:v})


class ReaderOrder(unittest.TestCase):
    def test_every_order_in_the_finite_range(self):
        points = [Projection(i,j) for i,j in product(range(-4,5),repeat=2)]
        for a, b in product(points, repeat=2):
            direct, reversed_ = abs(a-b), abs(a-(-b))
            self.assertEqual(nearest('original', a, b), ('same', direct))
            order, gap = nearest('pairs', a, b)
            self.assertEqual(gap, min(direct, reversed_))
            self.assertEqual(order, 'same' if direct <= reversed_ else 'both')
            self.assertEqual(gap, nearest('pairs', -a, b)[1])
            self.assertEqual(gap, nearest('pairs', a, -b)[1])
            self.assertEqual(gap, nearest('pairs', b, a)[1])

    def test_order_must_apply_to_all_three(self):
        p = Projection(1, -2)
        for q, good, wrong in [(p, 'same', 'both'), (-p, 'both', 'same')]:
            self.assertTrue(compare('pairs', 1, 2, p, q, good).combined)
            mismatch = compare('pairs', 1, 2, p, q, wrong)
            self.assertTrue(mismatch.position)
            self.assertFalse(mismatch.combined)
            self.assertEqual(mismatch.gap, abs(p - (-p)))

    def test_zero_does_not_restrict_circulation_order(self):
        self.assertEqual(nearest('pairs', ZERO, ZERO), ('same', ZERO))
        for order in ('same', 'both'):
            self.assertTrue(compare('pairs', 3, 4, ZERO, ZERO, order).combined)
        self.assertFalse(compare('pairs', 3, 4, ZERO, ZERO).combined)

    def test_known_original_is_fixed(self):
        p = Projection(0, 1)
        self.assertFalse(compare('original', 1, 2, p, -p, 'same').position)
        with self.assertRaises(ValueError):
            distance('original', p, -p, 'both')
        for name in ('facing', 'far', '', None):
            with self.assertRaises(ValueError):
                distance('pairs', p, -p, name)
        with self.assertRaises(ValueError):
            position_key('missing', p)


class Products(unittest.TestCase):
    def setUp(self):
        self.meta = dict(problem='pairs', case='example', width_mm='0.0')
        self.tables = defaultdict(list)
        p = Projection(1, 1)
        self.groups = dict(alert={1:p, 2:p, 3:ZERO}, accurate={4:p, 5:-p, 6:ZERO})
        # For the facing section the two possible assignments set different
        # coordinates to zero. The far section is always an identity.
        self.circulation = {
            k: Link(a, b, order, (row, (0,)), ((0, 0), (0,)), ())
            for k, (a, b, order, row) in enumerate([
                (1, 4, 'same', (1, 0)), (2, 5, 'both', (0, 1)),
                (2, 4, 'both', (1, 0)), (3, 6, 'same', (0, 0))], 1)}
        self.sections = {
            'facing': SimpleNamespace(codes={1:1, 2:2, 3:1, 4:3},
                                      complete=[({1,3}, (0,1)), ({2,3}, (1,0))]),
            'far': SimpleNamespace(codes={k:1 for k in self.circulation}, complete=[({1}, (0,))])}

    def evaluate(self):
        links = comparisons(self.meta, self.groups, self.circulation, self.tables)
        return certify(self.meta, links, self.circulation, self.sections, self.tables)

    def test_disjoint_bounds_and_reversal(self):
        self.assertEqual(levels(self.meta, self.groups, self.tables), (5, 3))
        scores = self.evaluate()
        self.assertEqual((scores['position'], scores['position_disjoint']), (5, 3))
        self.assertEqual((scores['combined_individual'], scores['combined_separate']), (3, 3))
        self.assertEqual((scores['combined_joint_links'], scores['combined_joint_disjoint']), (2, 2))
        self.assertEqual([r['links'] for r in self.tables['bounds'] if r['measurement']=='combined'],
                         ['1 2 4', '1 4', '2 4'])
        self.assertEqual(len(self.tables['links']), 5)
        self.assertEqual(sum(r['count'] for r in self.tables['gaps'] if r['pool']=='position'), 9)

    def test_empty_and_repeated_links(self):
        self.circulation = {}
        self.sections = {s: SimpleNamespace(complete=[(set(), ())], codes={}) for s in self.sections}
        self.assertEqual(self.evaluate()['combined_joint_links'], 0)
        proof, = [r for r in self.tables['bounds'] if r['measurement']=='position']
        self.assertEqual((proof['count'], proof['disjoint']), (5, 3))
        self.assertEqual(len(proof['matching'].split()), 3)

    def test_missing_product(self):
        self.sections['facing'].complete.pop()
        with self.assertRaisesRegex(ValueError, 'lacks simultaneous construction'):
            self.evaluate()

    def test_corrupt_family(self):
        self.sections['facing'].complete[0] = ({1, 3}, (1, 1))
        with self.assertRaisesRegex(ValueError, 'family substitution'):
            self.evaluate()
