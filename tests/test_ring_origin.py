"""Assertions for the exact phase and reading rules of R415."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_components import Axis
from physics_first.ring_origin import (FAMILIES, FIELDS, MODES, PATTERNS, bounds, changes,
                                       intervals, reach, samples, solve, state, value)
from physics_first.ring_origin_query import query

D = F(4,5)
TINY = F(1,10**20)
SAMPLES = (F(2,3)+TINY,F(7,10),F(3,4)-TINY,F(3,4),F(3,4)+TINY,
           D-TINY,D,D+TINY,F(9,10),1-TINY)


class Offsets(unittest.TestCase):
    def test_fields(self):
        self.assertEqual([''.join(value(j,f) for j in 'ABC') for f in FIELDS],
                         ['---','112','121','100','233','1+11+22+1'])
        with self.assertRaises(ValueError):
            value('T','none')

    def test_events(self):
        for d in SAMPLES:
            w = 1-d
            self.assertEqual(changes(d),sorted({0,w,2*w,d-w,d-2*w}))
            self.assertEqual(len(changes(d)), {F(3,4):3,D:4}.get(d,5))

    def test_zero(self):
        for d in SAMPLES:
            self.assertEqual([state(solve(d,f,'fixed',0)) for f in FIELDS],
                             ['both','AB','AC','none','none','none'])
            for f in FIELDS:
                self.assertEqual(solve(d,f,'fixed',0),solve(d,f,'common',0))
                self.assertEqual(solve(d,f,'common',0),solve(d,f,'separate',0))

    def test_almost_zero(self):
        for d in SAMPLES:
            delta = TINY/10
            self.assertEqual(set(solve(d,'gaps','fixed',delta)['AB']),{'1+1'})
            self.assertEqual(set(solve(d,'gaps','fixed',d-delta)['AB']),{'1+2'})
            self.assertEqual(set(solve(d,'gaps','fixed',delta)['AC']),{'2+1'})
            self.assertEqual(set(solve(d,'gaps','fixed',d-delta)['AC']),{'1+1'})

    def test_only_separation_shifts(self):
        for d in SAMPLES:
            for f in ('gaps','equal','span'):
                found = {x for lo,hi,x in intervals(d) if state(solve(d,f,'fixed',x))=='none'}
                target = {0}
                if d==D:
                    target.add(d/2)
                if d==F(3,4) and f=='gaps':
                    target |= {d/3,2*d/3}
                self.assertEqual(found,target)

    def test_open_intervals(self):
        for d in SAMPLES:
            for lo,hi,s in intervals(d):
                if lo < hi:
                    for f in FIELDS:
                        self.assertEqual(state(solve(d,f,'fixed',s)),'both')
                        self.assertEqual(state(solve(d,f,'fixed',(2*lo+hi)/3)),'both')

    def test_common_radius(self):
        for d in SAMPLES:
            first = min(1-d,3*d-2)
            for name,key in (('AB','2+1'),('AC','1+2')):
                for r in (first/2,first):
                    self.assertNotIn(key,solve(d,'gaps','common',r)[name])
                self.assertIn(key,solve(d,'gaps','common',(first+d/2)/2)[name])
                self.assertIn(key,solve(d,'gaps','separate',TINY)[name])

    def test_samples(self):
        for d in SAMPLES:
            for lo,hi,r in bounds(d):
                s = list(samples(d,r))
                self.assertEqual(s,sorted(set(s)))
                self.assertTrue({0,r,(-r)%d}<=set(s))
                self.assertTrue(all(min(x,d-x)<=r for x in s))

    def test_raw_witnesses(self):
        for d in SAMPLES:
            for lo,hi,s in intervals(d):
                result = reach(d,s)
                for key,options in result.items():
                    for target,o in options.items():
                        self.assertEqual(Axis.at(d,o.phase),PATTERNS[key])
                        self.assertEqual(Axis.at(d,o.at_reference(d)),PATTERNS[target])

    def test_tie_inversion(self):
        self.assertEqual({k:set(v) for k,v in reach(D,D/2).items()},
                         {'A':set('BC'),'B':{'A'},'C':{'A'}})
        for s in (D/2-TINY,D/2+TINY):
            self.assertEqual(state(solve(D,'gaps','fixed',s)),'both')
        self.assertEqual(state(solve(D,'gaps','fixed',D/2)),'none')

    def test_other_spacings(self):
        for d,m,f in product((TINY,F(1,2),F(2,3),1),MODES,FIELDS):
            self.assertEqual(state(solve(d,f,m,F(d)/2)),'none')

    def test_validation(self):
        for args in ((0,'none','fixed',0),(D,'span','test',0),(D,'none','fixed',1),
                     (D,'other','fixed',0),(D,'lower','fixed',-1),(D,'none','common',D),
                     (D,'equal','separate',-1),(D,'gaps','fixed',.5)):
            with self.assertRaises(ValueError):
                solve(*args)


class Reader(unittest.TestCase):
    def test_intervals(self):
        lines = query(D, measurement='position')
        self.assertEqual(len(lines),10)
        self.assertEqual([int(r.split(' µm    ')[1].split()[0]) for r in lines[2:]],
                         [0,56,30,56,0,56,26,56])

    def test_witness(self):
        lines = query(D,amount=F(1,1000),order=13285,horizontal='known')
        self.assertIn('observed 1+1',lines[-3])
        self.assertTrue(all('x 0 ' in item and 'steps (0, 2, 0, -1)' in item for item in lines[-2:]))

    def test_common(self):
        self.assertIn('0 orders',query(D,mode='common',amount=F(1,5),observation='2+1')[2])
        self.assertIn('3 orders',query(D,mode='separate',amount=TINY,observation='2+1')[2])

    def test_distance_filter(self):
        self.assertIn('20 orders',query(F(7,10),measurement='position',amount=F(3,10),
                                        horizontal='known')[2])
        self.assertIn('0 orders',query(D,amount=F(3,5))[2])

    def test_no_link(self):
        self.assertIn('No signed circulation',query(D,site=('upper','0'))[-1])
        self.assertIn('0 orders',query(D,problem='original',amount=F(1,10))[2])

    def test_invalid(self):
        for kwargs in (dict(field='unknown'),dict(mode='independent'),dict(observation='1'),
                       dict(limit=-1),dict(order=0),dict(amount=D),dict(mode='separate',amount=D)):
            with self.assertRaises(ValueError):
                query(D,**kwargs)


if __name__=='__main__':
    unittest.main()
