"""R417 tests for exact spacing regions and paired reference placements."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_components import Axis
from physics_first.ring_unequal import (Case, HALF, KEPT, MODES, Line, best, cases,
    cuts, formula, paths, plans, regions, threshold, undominated, witness)
from physics_first.ring_unequal_query import query

D=F(4,5)
EPS=F(1,10**17)
DS=(F(2,3)+EPS,F(7,10),F(3,4)-EPS,F(3,4),F(3,4)+EPS,D-EPS,D,D+EPS,F(9,10),1-EPS)


def simple(c,d):
    if not F(2,3)<d<1:
        return None
    gap=1-d
    span=3*d-2
    if c.need==1:
        if not c.gaps:
            return 0
        if c.mode=='common':
            return gap if d>D else None
        return min(gap,span)/2
    if c.mode=='common':
        return None
    v=min(2*gap,max(gap,span)) if c.gaps else gap
    return v if v<d/2 else None


class Limits(unittest.TestCase):
    def test_pruning(self):
        lines=[Line(F(a),F(b)) for a in range(-2,3) for b in (2,-2,0)]
        self.assertEqual(undominated(lines),(Line(F(2),F(2)),))
        for x in (0,F(1,4),HALF):
            self.assertEqual(max(v(x) for v in lines),max(v(x) for v in undominated(lines)))

    def test_inventory(self):
        self.assertEqual(len(list(cases())),32)
        self.assertEqual(sum(len(list(paths(c))) for c in cases()),520)
        self.assertEqual(sum(1 for c in cases() for r in regions(c)),400)

    def test_all_crossings(self):
        for c in cases():
            edges=cuts(c)
            self.assertEqual((edges[0],edges[-1]),(0,HALF))
            self.assertEqual(sorted(set(edges)),list(edges))
            self.assertTrue({F(1,4),F(1,3)}<=set(edges))
            for lo,hi,x in regions(c):
                sol=best(c,x)
                want=formula(c,x)
                if want is None:
                    self.assertIsNone(sol)
                else:
                    self.assertEqual(sol[0],want(x))
                    self.assertTrue(0<=sol[0]<HALF)
                    if lo<hi:
                        self.assertEqual(sol[1],want)
                        for y in ((3*lo+hi)/4,(lo+3*hi)/4):
                            self.assertEqual(best(c,y)[1:],sol[1:])

    def test_simple_rule(self):
        for c,d in product(cases(),DS):
            self.assertEqual(threshold(c,d),simple(c,d))

    def test_equality(self):
        for c,d in product(cases(),DS):
            bound=threshold(c,d)
            self.assertIsNone(witness(c,d,0))
            if bound is None:
                self.assertIsNone(witness(c,d,d/2))
            else:
                self.assertIsNone(witness(c,d,bound))
                self.assertIsNotNone(witness(c,d,bound+EPS/8))
                self.assertIsNotNone(witness(c,d,d/2))

    def test_same_count_information(self):
        for c,d in product(cases(),DS):
            other=Case(c.family,c.df,c.db,c.mode,'both',c.gaps)
            self.assertEqual(threshold(c,d),threshold(other,d))

    def test_two_step_separation(self):
        for family,kept,g in product(('AB','AC'),KEPT,(False,True)):
            common=Case(family,-1,1,'common',kept,g)
            for d in DS:
                self.assertIsNone(threshold(common,d))
            p=Case(family,-1,1,'separate',kept,True)
            self.assertIsNone(threshold(p,D))
            self.assertEqual(threshold(p,D-EPS),3*(D-EPS)-2)
            self.assertEqual(threshold(p,D+EPS),2*(1-D-EPS))

    def test_shared_shift_cutoff(self):
        c=Case('AB',-1,0,'common','both',True)
        self.assertIsNone(threshold(c,D))
        self.assertEqual(threshold(c,D+EPS),1-D-EPS)
        self.assertTrue(witness(c,F(9,10),F(11,100)))

    def test_closed_control(self):
        for c,d in product(cases(),(EPS,F(2,3),F(1))):
            self.assertIsNone(threshold(c,d))

    def test_narrow(self):
        c=Case('AB',-1,0,'separate','both',True)
        self.assertEqual(threshold(c,D),F(1,10))
        path,a,b=witness(c,D,F(101,1000))
        self.assertNotEqual(a[1:],b[1:])
        for j in (1,2):
            self.assertEqual(Axis.at(D,(a.phase+a[j])%D),Axis.at(D,(b.phase+b[j])%D))

    def test_common_pairs(self):
        for c in cases():
            if c.mode!='common':
                continue
            for d in DS:
                got=witness(c,d,d/2)
                if got:
                    p,a,b=got
                    self.assertEqual(a[1:],b[1:])
                    self.assertNotEqual(a[1],a[2])

    def test_invalid(self):
        for args in (('AA',-1,0,'common','both',True),('AC',-1,0,'common','both',False),
                     ('AB',-1,0,'any','both',False),('AB',-1,0,'common','one',False)):
            with self.assertRaises(ValueError):
                Case(*args)
        c=next(cases())
        for d,r in ((D,-EPS),(D,D),(0,0),(2,1),(.8,0)):
            with self.assertRaises(ValueError):
                witness(c,d,r)


class Reader(unittest.TestCase):
    def test_no_reference(self):
        lines=query(D,gaps=False,radius=EPS,horizontal='known')
        self.assertIn('3 orders',lines[3])
        self.assertTrue(all('steps (0, 2, 0, -1)' in lines[j] for j in (-3,-1)))

    def test_partial(self):
        lines=query(F(9,10),mode='separate',measurement='position')
        self.assertIn('[0, 1/20]',lines[-3])
        self.assertIn('36 orders',lines[-2])
        self.assertIn('56 orders',lines[-1])

    def test_absolute_boundary(self):
        self.assertIn('0 orders',query(D,'separate',radius=F(1,10))[-1])
        self.assertIn('3 orders',query(D,'separate',radius=F(1,10)+EPS,limit=0)[-1])

    def test_specific(self):
        lines=query(F(9,10),'separate','difference',True,F(21,100),measurement='position',order=22)
        self.assertIn('order 22',lines[4])
        self.assertIn('> 1/5',lines[2])

    def test_original(self):
        self.assertIn('No conflict',query(D,problem='original',gaps=False)[-1])
        self.assertIn('No signed',query(D,site=('upper','0'))[-1])

    def test_invalid(self):
        for args in (dict(limit=-1),dict(radius=1),dict(mode='hidden'),dict(kept='one'),
                     dict(gaps=1),dict(order=22)):
            with self.assertRaises(ValueError):
                query(D,**args)


if __name__=='__main__':
    unittest.main()
