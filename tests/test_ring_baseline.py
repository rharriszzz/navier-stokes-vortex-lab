"""Exact starting-height tests, including both signed half steps."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_baseline import (KEPT, MODES, differences, fields, first, levels,
    match, offsets, options, parts, placements, shifts, starting)
from physics_first.ring_baseline_query import query
from physics_first.ring_components import Axis
from physics_first.ring_origin import PATTERNS, solve

D = F(4,5)
EPS = F(1,10**14)
SPACINGS = [F(2,3)+EPS,F(7,10),F(3,4)-EPS,F(3,4),F(3,4)+EPS,D-EPS,D,D+EPS,F(9,10),1-EPS]
NARROW = ('AB',(-1,0))


class Rule(unittest.TestCase):
    def test_zero(self):
        for d in SPACINGS:
            self.assertEqual({(p.cell,p.target,p.crossing) for p in placements(d,0)},
                             {(j,j,0) for j in 'ABC'})
            for k,m in product(KEPT,MODES):
                self.assertEqual(bool(match(d,m,0,*NARROW,k,False)),k in ('none','far'))
                self.assertIsNone(match(d,m,0,*NARROW,k,True))

    def test_levels(self):
        self.assertEqual(levels(23,'B'),(2,-1))
        self.assertEqual(levels(23,'C'),(1,-2))
        self.assertEqual(differences(15,0,'AB'),differences(23,23,'AB'))
        self.assertEqual(differences(3,23,'AC'),(-1,1))

    def test_parts(self):
        for d in SPACINGS:
            w,h=1-d,d/2
            u=min(2*w,d-2*w)
            self.assertEqual(offsets(d),sorted({0,w,-w,u,-u,h,-h}))
            for m in MODES:
                values=list(parts(d,m))
                self.assertEqual(values[0][0],-h if m=='fixed' else 0)
                self.assertEqual(values[-1][-1],h)
                self.assertEqual([v[0] for v in values[1:]],[v[1] for v in values[:-1]])

    def test_crossings(self):
        for d in SPACINGS:
            for _,_,s in parts(d,'fixed'):
                for p in placements(d,s):
                    self.assertEqual(Axis.at(d,p.phase),PATTERNS[p.cell])
                    self.assertEqual(Axis.at(d,(p.phase+s)%d),PATTERNS[p.target])
                    z=p.phase
                    self.assertEqual(p.crossing,(d/2-z)//d - (d/2-z-s)//d)

    def test_signed_halves(self):
        for d in SPACINGS:
            def signatures(s,adjust):
                return {(p.cell,p.target,p.crossing+adjust) for p in placements(d,s)}
            self.assertEqual(signatures(d/2,0),signatures(-d/2,1))

    def test_matching_examples(self):
        p,q = match(D,'fixed',-F(3,10),*NARROW,'facing',True)
        self.assertEqual((p.target,q.target),('A','A'))
        self.assertEqual((starting(15,p),starting(0,q)),((-1,0),(-1,-1)))
        self.assertNotEqual(fields(starting(15,p),'difference'),fields(starting(0,q),'difference'))

    def test_r415(self):
        for d in SPACINGS:
            for m in MODES:
                for _,_,s in parts(d,m):
                    for fam in ('AB','AC'):
                        got={p.target for p,q in options(d,m,s,fam) if p.target==q.target}
                        ref=set(solve(d,'gaps',m,s%d if m=='fixed' else s)[fam])
                        self.assertEqual(ref,{dict(A='1+1',B='1+2',C='2+1')[k] for k in got})

    def test_narrow_first_bound(self):
        for d in SPACINGS:
            self.assertEqual(first(d,'common',*NARROW,'facing',True),
                             (1-d,False) if d>F(3,4) else None)
            self.assertEqual(first(d,'separate',*NARROW,'facing',True),(0,False))
            self.assertEqual(first(d,'common',*NARROW,'facing',False),(0,False))
            self.assertEqual(first(d,'common',*NARROW,'far',False),(0,True))
            self.assertEqual(first(d,'common',*NARROW,'far',True),(0,False))

    def test_narrow_equalities(self):
        for r in (0,F(1,10),F(1,5)):
            self.assertFalse(match(D,'common',r,*NARROW,'facing',True))
        self.assertTrue(match(D,'common',F(1,5)+EPS,*NARROW,'facing',True))
        self.assertFalse(match(D,'fixed',D/2,*NARROW,'facing',True))
        self.assertTrue(match(D,'fixed',-D/2+EPS,*NARROW,'facing',True))

    def test_bound_samples(self):
        for d in SPACINGS:
            for _,_,r in parts(d,'common'):
                actual=list(shifts(d,'common',r))
                self.assertEqual(actual,sorted(set(actual)))
                self.assertEqual((actual[0],actual[-1]),(-r,r))
                self.assertEqual(actual,[-v for v in reversed(actual)])

    def test_relative_counts(self):
        for d in SPACINGS:
            for m,k in product(MODES,('both','difference')):
                for _,_,x in parts(d,m):
                    for fam,delta in (('AC',(-1,1)),('AC',(0,1)),NARROW,('AB',(-1,1))):
                        self.assertIsNone(match(d,m,x,fam,delta,k,False))

    def test_limits(self):
        for d,m in product((EPS,F(2,3),F(1)),MODES):
            self.assertFalse(options(d,m,d/2,'AB'))
            self.assertFalse(options(d,m,0,'AC'))

    def test_invalid(self):
        for args in ((D,'common',-EPS,'AB'),(D,'fixed',D,'AC'),(D,'none',0,'AB'),
                     (D,'fixed',0,'BA'),(0,'separate',0,'AB')):
            with self.assertRaises(ValueError):
                options(*args)
        with self.assertRaises(ValueError):
            levels(-1,'A')
        with self.assertRaises(ValueError):
            fields((1,0),'sign')
        with self.assertRaises(ValueError):
            first(D,'fixed',*NARROW,'facing',True)


class Reader(unittest.TestCase):
    def test_separated(self):
        self.assertIn('No conflict',query(D,measurement='position')[-1])
        self.assertIn('No conflict',query(D,kept='none',problem='original')[-1])

    def test_shift(self):
        lines=query(D,'facing',True,'fixed',-F(3,10),order=13285)
        self.assertIn('start (-1, 0)',lines[-2])
        self.assertIn('start (-1, -1)',lines[-1])

    def test_known(self):
        self.assertIn('26 orders',query(D,'facing',False,'common',EPS,
                                       measurement='position',horizontal='known',limit=0)[-1])

    def test_first(self):
        self.assertIn('> 1/5',query(D,'facing',True)[2])
        self.assertIn('> 0',query(D,'facing',True,'separate')[2])
        self.assertIn('≥ 0',query(D,'far')[2])

    def test_upper(self):
        self.assertIn('No signed circulation',query(D,site=('upper','0'))[-1])

    def test_invalid(self):
        for kw in (dict(mode='free'),dict(kept='upper'),dict(order=0),dict(limit=-1),
                   dict(amount=-EPS),dict(amount=1),dict(gaps=1)):
            with self.assertRaises(ValueError):
                query(D,**kw)


if __name__=='__main__':
    unittest.main()
