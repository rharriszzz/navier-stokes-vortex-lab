"""R414. Endpoints and interpretation of one constant reported vertical offset."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_alignment import (Onset, circular, distance, earliest, lifts, onset,
        radii, reports, state, thresholds, together, validate, witness)
from physics_first.ring_alignment_query import query
from physics_first.ring_components import choices
from physics_first.ring_hidden import PATTERNS

D, T, H = F(4,5), F(1,5), F(2,5)
EPS = F(1,10**66)


class Bounds(unittest.TestCase):
    def test_tied_requirements(self):
        a,b = Onset(T,True),Onset(T,False)
        self.assertEqual(earliest([b,a]),a)
        self.assertEqual(together(a,b),b)
        self.assertIsNone(earliest([]))
        self.assertEqual(together(a,Onset(T-EPS,False)),a)
        self.assertEqual(earliest([b,Onset(T+EPS,True)]),b)

    def test_outside(self):
        for d in (EPS,F(1,2),F(2,3),F(1)):
            self.assertEqual(thresholds(d,d/3),{})
            self.assertIsNone(onset(d,d/3))
            self.assertEqual(list(reports(d,d/2)),[(F(0),d,'none')])
            self.assertEqual(state(d,F(0),d/2),'none')

    def test_zero(self):
        for d in (F(2,3)+EPS,F(7,10),F(3,4),D,1-EPS):
            t=3*d/2-1
            self.assertEqual(thresholds(d,0),{'AB':Onset(t,True),'AC':Onset(t,False)})
            self.assertEqual(state(d,0,t),'AB')
            self.assertEqual(onset(d,0,iter(['AC'])),Onset(t,False))
            self.assertEqual(onset(d,0,()),None)

    def test_wrap(self):
        self.assertEqual(circular(D,0,D-T),T)
        self.assertEqual(witness(D,0,T,'B'),D-T)
        self.assertIsNone(witness(D,0,T,'C'))
        self.assertEqual(state(D,0,T-EPS),'none')
        self.assertEqual(state(D,0,T+EPS),'both')

    def test_boundary_reports(self):
        for d in (F(7,10), F(3,4)-EPS, F(3,4), F(3,4)+EPS, D):
            t,w=3*d/2-1,1-d
            self.assertEqual(thresholds(d,t)['AB'],Onset(min(2*t,w),2*t<=w))
            self.assertEqual(thresholds(d,t)['AC'],Onset(0,False))
            self.assertEqual(thresholds(d,d-t)['AB'],Onset(0,False))
            self.assertEqual(thresholds(d,d-t)['AC'],Onset(min(2*t,w),w<=2*t))
            self.assertEqual(thresholds(d,d/2),{'AB':Onset(w,True),'AC':Onset(w,True)})

    def test_edges_at_three_quarters(self):
        d=F(3,4)
        self.assertEqual(state(d,F(1,8),F(1,4)),'both')
        self.assertEqual(state(d,F(5,8),F(1,4)),'both')
        self.assertEqual(state(d,F(1,8),F(1,4)-EPS),'AC')
        self.assertEqual(state(d,F(5,8),F(1,4)-EPS),'AB')

    def test_any_positive_error(self):
        self.assertEqual(state(D,D-T,0),'none')
        self.assertEqual(state(D,D-T,EPS),'AB')
        self.assertEqual(state(D,T,EPS),'AC')
        self.assertEqual(state(D,H,EPS),'none')

    def test_no_offset_excluded_at_half(self):
        for q in (F(0), T, H, D-T, D-EPS):
            self.assertEqual(state(D,q,H),'both')
            for key in 'ABC':
                self.assertIsNotNone(witness(D,q,H,key))

    def test_validation(self):
        for args in [(0,0,0),(F(2),0,0),(D,D,0),(D,-1,0),(D,0,H+EPS),(D,0,-EPS),(.8,0,0)]:
            with self.assertRaises(ValueError):
                validate(*args)
        for d,k in [(F(2,3),'A'),(F(1),'B'),(D,'a')]:
            with self.assertRaises(ValueError):
                lifts(d,k)
        with self.assertRaises(ValueError):
            onset(D,0,['BA'])


class Intervals(unittest.TestCase):
    def test_open_left_closed_right(self):
        e=F(1,20)
        expected=[(F(3,20),F(1,4),'AC'),(F(11,20),F(13,20),'AB')]
        self.assertEqual([r for r in reports(D,e) if r[2]!='none'],expected)
        for lo,hi,label in expected:
            self.assertEqual(state(D,lo,e),'none')
            self.assertEqual(state(D,lo+EPS,e),label)
            self.assertEqual(state(D,hi,e),label)
            self.assertEqual(state(D,hi+EPS,e),'none')

    def test_witness_consistency(self):
        for d in (F(7,10),F(3,4),D,F(97,100)):
            for j,k in product(range(13),range(7)):
                q,e=j*d/13,k*d/12
                for label in 'ABC':
                    z=witness(d,q,e,label)
                    self.assertEqual(z is not None,distance(d,q,label).admits(e))
                    if z is not None:
                        self.assertLessEqual(circular(d,q,z),e)
                        self.assertEqual(choices(d,z),[PATTERNS[label]])

    def test_partition_for_reports(self):
        for d in (F(7,10),F(3,4),D,F(99,100)):
            for e in (F(0),EPS,d/8,d/3,d/2):
                arcs=list(reports(d,e))
                self.assertEqual(sum(hi-lo for lo,hi,s in arcs),d)
                for lo,hi,s in arcs:
                    self.assertLess(lo,hi)
                    self.assertEqual(state(d,(lo+hi)/2,e),s)
                    self.assertEqual(state(d,hi%d,e),s)

    def test_partition_for_uncertainty(self):
        for q in (F(0), T,H,D-T,D-EPS):
            bands=list(radii(D,q))
            self.assertEqual(sum(hi-lo for lo,hi,b,s in bands),H)
            for i,(a,b,single,s) in enumerate(bands):
                self.assertEqual(single,a==b)
                self.assertEqual(single,i%2==0)
                self.assertEqual(state(D,q,(a+b)/2),s)


class Reader(unittest.TestCase):
    def test_at_contact(self):
        text='\n'.join(query(D,0,T,order=13285,horizontal='known'))
        self.assertIn('ε ≥ 1/5',text)
        self.assertIn('z 3/5',text)
        self.assertEqual(text.count('(0, 2, 0, -1)'),2)

    def test_before_contact(self):
        self.assertIn('0 comparisons', query(D,0,T-EPS)[-1])
        self.assertIn('ε > 0 µm', query(D,D-T)[1])

    def test_arc_and_interval_queries(self):
        text='\n'.join(query(D,e=F(1,20),measurement='position'))
        self.assertIn('(3/20, 1/4]    AC    26 orders',text)
        self.assertIn('(11/20, 13/20]    AB    30 orders',text)
        self.assertIn('ε {1/5}    AB    30 orders','\n'.join(query(D,0,measurement='position')))

    def test_hidden_and_known_horizontal(self):
        for x,n in [('hidden',56),('known',36)]:
            text=query(D,0,H,measurement='position',horizontal=x,limit=0)
            self.assertIn(f'{n} comparisons',text[-1])

    def test_no_link_and_separation(self):
        self.assertIn('No signed circulation link',query(D,site=('upper','0'))[-1])
        self.assertIn('No conflict',query(D,problem='original')[-1])
        self.assertIn('No conflict',query(F(2,3))[-1])

    def test_invalid(self):
        for kw in [dict(q=D), dict(e=-EPS), dict(horizontal='off'), dict(order=0), dict(limit=-1)]:
            with self.assertRaises(ValueError):
                query(D,**kw)


if __name__ == '__main__':
    unittest.main()
