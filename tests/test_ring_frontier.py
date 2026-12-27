"""R405 movement equations, exact intersections, and controls for both directions."""
from dataclasses import replace
from itertools import product
import unittest

from physics_first.ring_contact import scaled
from physics_first.ring_frontier import HALF, Bounds, add, nearest, order
from physics_first.ring_frontier_sweep import first, sweep
from physics_first.ring_registration import divide
from physics_first.ring_separation import Projection as P, ZERO
from tests.test_ring_reuse import record


def pair(i, j, k, l, orientation='same'):
    return order('pairs', record(i, j), record(k, l), orientation)


def original(i, j):
    return order('original', record(0, i), record(0, j), 'same')


class Geometry(unittest.TestCase):
    def test_narrow_spacing_and_half_shift(self):
        m = pair(17, 21, 0, 23)
        q = m.bounds
        self.assertEqual(q, Bounds(P(64,0), P(96,-48), P(0,96)))
        self.assertEqual(q.at_spacing(q.spacing), scaled(HALF, 2))
        self.assertEqual(q.at_shift(HALF), P(32,48))
        w = m.witness(q.spacing, scaled(HALF, 2))
        self.assertEqual(m.read(w), (P(0,144), P(-96,-48)))
        self.assertIsNone(q.at_spacing(q.spacing-P(4,0)))
        self.assertEqual(q.at_spacing(P(0,96)), ZERO)
        with self.assertRaises(ValueError):
            m.witness(q.spacing, HALF)

    def test_original_requires_a_sum_constraint(self):
        # Each side alone can reach zero with h = 1/2. Together, h = 1.
        m = original(1, 10)
        self.assertEqual(m.bounds, Bounds(ZERO, P(96,0), P(192,0)))
        self.assertEqual(m.shared, 1)
        self.assertEqual(original(10,1).shared, -1)
        self.assertEqual(m.bounds.at_shift(P(24,0)), P(96,0))
        with self.assertRaises(ValueError):
            m.witness(P(96,0), ZERO)
        for model in (m, original(10,1)):
            for g in (ZERO, P(24,0), P(48,0)):
                h = model.bounds.at_shift(g)
                w = model.witness(h,g)
                self.assertEqual(w.point.errors[0], w.point.errors[5])
                self.assertEqual(model.read(w), w.read(model.a))

    def test_original_center_when_only_one_side_uses_it(self):
        m = original(2, 18)
        q = m.bounds
        self.assertEqual(q, Bounds(P(48,0), P(96,96), ZERO))
        g = q.at_spacing(q.spacing)
        self.assertEqual(g, P(24,48))
        w = m.witness(q.spacing,g)
        self.assertEqual(w.point.errors[0], w.point.errors[5])
        self.assertEqual(w.point.errors[0], P(24,0))
        for x in (-g, ZERO, HALF, g):
            trial = replace(w, shifts96=(x,*w.shifts96[1:]))
            trial.check('original', q.spacing, g)
            self.assertEqual(m.read(trial), tuple(y-x for y in m.read(w)))

    def test_shared_endpoint_cancels_or_doubles(self):
        a = pair(0,1,0,10)
        b = pair(0,1,0,10,'both')
        self.assertEqual((a.row, a.weight), (((1,1),(10,-1)),2))
        self.assertEqual((b.row, b.weight), (((0,-2),(1,1),(10,1)),4))
        self.assertEqual(b.bounds, pair(0,1,10,0).bounds)
        for m in (a,b):
            m.witness(m.bounds.at_shift(HALF),HALF)

    def test_zero_shift_and_zero_weight(self):
        for m in (pair(0,6,6,0,'both'), original(3,3)):
            self.assertEqual(m.weight,0)
            self.assertEqual(m.bounds, Bounds(ZERO,ZERO,ZERO))
            self.assertEqual(m.witness(ZERO,ZERO).shifts96, (ZERO,)*25)
        m = pair(13,17,12,23,'both')
        self.assertEqual((m.far.weight, m.bounds.spacing), (0, P(96,0)))
        self.assertEqual(m.bounds.at_spacing(P(96,0)), ZERO)
        m.witness(P(96,0),ZERO)

    def test_constant_offset_and_spacing_identity(self):
        m = pair(17,21,0,23)
        w = m.witness(m.bounds.at_shift(HALF), HALF)
        translated = replace(w, shifts96=tuple(x-P(1,2) for x in w.shifts96))
        unshifted = replace(w, shifts96=(ZERO,)*25)
        for i,j in product(range(25), repeat=2):
            rec = record(i,j)
            x,y = w.read(rec)
            self.assertEqual((x,y), translated.read(rec))
            f,b = unshifted.read(rec)
            self.assertEqual(x-y, f-b)
            self.assertEqual(w.read(record(j,i)), (-x,-y))

    def test_interior_coordinates_and_corruption(self):
        m = pair(17,21,0,23)
        h = m.bounds.at_shift(HALF)
        w = m.witness(h, HALF)
        self.assertTrue(any(ZERO < scaled(abs(x),2) < h for x in w.point.errors))
        with self.assertRaises(ValueError):
            w.check('pairs', h, HALF-P(1,0))
        with self.assertRaises(ValueError):
            m.read(replace(w, shifts96=(ZERO,)*25))
        with self.assertRaises(ValueError):
            replace(w, shifts96=w.shifts96[:-1]).check('pairs', h, HALF)

    def test_invalid_domain_and_inputs(self):
        for a,b,o in [(record(0,1),record(0,2),'both'),(record(1,2),record(0,2),'same'),
                      (record(0,1),record(0,0),'same')]:
            with self.assertRaises(ValueError):
                order('original',a,b,o)
        with self.assertRaises(ValueError):
            pair(0,1,2,3,'far')
        with self.assertRaises(ValueError):
            nearest([(ZERO,ZERO),(HALF,ZERO)])
        with self.assertRaises(ValueError):
            Bounds(-HALF,ZERO,ZERO)
        for f in (original(1,2).bounds.at_shift, original(1,2).bounds.at_spacing):
            with self.assertRaises(ValueError):
                f(-HALF)


class Sweep(unittest.TestCase):
    def test_jump_and_two_sides_of_a_flat(self):
        # A new order can enter below the preceding left limit.
        a = Bounds(ZERO, P(192,0), ZERO)
        b = Bounds(P(96,0), ZERO, ZERO)
        f = sweep({a,b}, 'h')
        self.assertEqual([p.kind for p in f], ['point','open','point'])
        self.assertEqual((f[1].right, f[2].left), (P(48,0), ZERO))
        self.assertEqual((f[1].winners, f[2].winners), ({a},{b}))
        g = sweep({a,b}, 'g')
        self.assertEqual([p.left for p in g if p.kind == 'point'], [P(96,0),P(96,0),ZERO])
        self.assertEqual(g[2].winners, {a,b})
        self.assertEqual([p.slope4 for p in g if p.kind == 'open'], [0,-8])

    def test_switch_in_one_order_and_tie_in_another(self):
        a = Bounds(ZERO, P(144,0), P(192,0))
        b = Bounds(P(96,0), ZERO, P(192,0))
        f = sweep({a,b}, 'h')
        self.assertEqual([(p.lo,p.left) for p in f if p.kind == 'point'],
                         [(ZERO,P(72,0)),(P(96,0),P(24,0)),(P(192,0),ZERO)])
        self.assertEqual(f[1].winners,{a})
        self.assertEqual(f[2].winners,{a,b})
        self.assertEqual([p.slope4 for p in f if p.kind == 'open'],[-2,-1])

    def test_ties_on_the_final_flat(self):
        a = Bounds(P(48,0), ZERO, ZERO)
        b = Bounds(P(48,0), ZERO, P(144,0))
        c = Bounds(P(96,0), ZERO, ZERO)
        self.assertEqual(len(sweep({a,b,c}, 'h')), 1)
        inv = sweep({a,b,c}, 'g')
        self.assertEqual([p.kind for p in inv], ['point','open','point','tail'])
        self.assertEqual([p.winners for p in inv], [{a},{a},{a,b},{a,b}])
        self.assertEqual(inv[-1].lo, P(24,0))

    def test_prune_inactive_intersections(self):
        a = Bounds(ZERO, ZERO, P(192,0))
        b = Bounds(P(144,0), P(216,0), P(240,0))
        for given in ('g','h'):
            self.assertEqual(sweep({a,b}, given),sweep({a}, given))

    def test_no_orders(self):
        for given in ('g','h'):
            self.assertEqual(sweep(set(), given),[])
            with self.assertRaises(ValueError):
                first(set(), given, ZERO)
        with self.assertRaises(ValueError):
            sweep(set(),'x')

    def test_interval_coverage_on_an_exact_grid(self):
        # Dyadic controls also check singleton domains and coincident lines.
        choices = {Bounds(P(i,0), P(j,0), P(k,0)) for i,j,k in
                   [(24,192,0),(48,0,168),(96,120,0),(120,0,0)]}
        for given in ('g','h'):
            parts = sweep(choices, given)
            for n in range(0, 257, 4):
                x = P(n,0)
                chosen = [p for p in parts if p.lo == p.hi == x or
                          (p.lo < x and (p.hi is None or x < p.hi))]
                if not chosen:
                    self.assertTrue(given == 'h' and (x < parts[0].lo or x > parts[-1].lo))
                    continue
                p, = chosen
                result = first(choices, given, x)
                self.assertEqual(result.winners,p.winners)
                delta = divide(scaled(x-p.lo, p.slope4 or 0),4)
                self.assertEqual(result.left,add(p.left,delta))


class LinearPrograms(unittest.TestCase):
    def test_free_coordinates_on_both_axes(self):
        from fractions import Fraction as F
        from physics_first.ring_frontier_lp import equations, optimum
        r = dict(problem='original', order='same', first_a=0, second_a=1, first_b=0, second_b=10)
        system = list(equations(r,F(17,10)))
        self.assertEqual(optimum(system,'g',F(1,10)), F(3,5))
        self.assertEqual(optimum(system,'h',F(3,5)), F(1,10))
        self.assertEqual(optimum(system,'h',F(2)), 0)

    def test_broken_dual_and_primal(self):
        from physics_first.ring_frontier_lp import check
        rows = [([-1],-3)]
        check(rows,[3],[1])
        for x,y in [(2,1),(3,0),(4,1),(3,2),(-1,1),(3,-1)]:
            with self.assertRaises(ValueError):
                check(rows,[x],[y])


class Reader(unittest.TestCase):
    def ask(self,axis,number,**kwargs):
        from physics_first.ring_frontier_query import query
        from physics_first.ring_radius_check import EVIDENCE
        return query(EVIDENCE/'r405', axis, number.split(), **kwargs)

    def test_decimal_inputs_straddle_the_exact_switch(self):
        lo = self.ask('g','0.0915063509')
        at = self.ask('g','-1 1 8')
        hi = self.ask('g','0.091506351')
        self.assertEqual((len(lo),len(at),len(hi)),(8,11,8))
        self.assertEqual(set(lo[5:]+hi[5:]),set(at[5:]))
        self.assertTrue(all('Wide' in v for v in lo[5:]))
        self.assertTrue(all('Narrow' in v for v in hi[5:]))
        self.assertEqual(at[3],'g = (-1+√3)/8 µm  (0.091506351 µm)')
        self.assertEqual(lo[1],at[1])
        self.assertNotEqual(hi[1],at[1])

    def test_half_shift_separate_map_and_irrational(self):
        result = self.ask('g','-2 3 48',site=('narrow','3/16'))
        self.assertIn('0.299839684',result[2])
        self.assertIn('17 → 21 against 0 → 23',result[-1])
        self.assertEqual(self.ask('g','-2 3 48',problem='original')[4],'Attaining orders  9')
        self.assertIn('13 → 17 against 23 → 12',self.ask('g','0')[5])

    def test_h_and_unreachable_cases(self):
        self.assertIn('every reference shift',self.ask('h','0.333333333333333333333')[0])
        self.assertIn('0.133173018',self.ask('h','1/3')[3])
        self.assertIn('No signed',self.ask('g','1',site=('upper','1/2'))[0])
        self.assertEqual(self.ask('h','1/2')[3],'g = 0 µm  (0.000000000 µm)')
        self.assertEqual(self.ask('h','4',measurement='combined')[4],'Attaining orders  377')
        self.assertEqual(self.ask('g','1/8',measurement='position')[4],'Attaining orders  29')

    def test_unknown_inputs(self):
        for number in ('-1','1 2','-1 0 2','1 2 -3','nan'):
            with self.assertRaises(ValueError):
                self.ask('g',number)
        with self.assertRaises(ValueError):
            self.ask('g','0',site=('wide','0.125'))
