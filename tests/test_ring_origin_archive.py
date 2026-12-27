"""Independent tests of R415 using distances to marks and original drawings."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import pairwise, product
import unittest

from tests.test_ring_alignment_archive import (HORIZONTAL, SCOPES, STATES, marked,
                                               orders_in, scope)
from tests.test_ring_arrows_archive import eligible
from tests.test_ring_coexist_archive import tag
from tests.test_ring_components_archive import ANY, gaps, orders, probes
from tests.test_ring_contact_archive import MODES
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_hidden_archive import brute, geometry, steps
from tests.test_ring_order_archive import ids
from tests.test_ring_reuse_archive import ordered

SPACINGS = dict(fine=F(2,3),low=F(7,10),thirds=F(3,4),middle=F(39,50),
                half=F(4,5),high=F(9,10),unit=F(1))
REGIMES = ('fixed','common','separate')
OBS = ('none','lower','upper','equal','span','gaps')
CELLS = {(1,1):'A',(1,2):'B',(2,1):'C'}


@cache
def data(name):
    return table(name,415)


def read(z,field):
    a,b = gaps(z)
    return str(dict(none='-',lower=a,upper=b,equal=int(a==b),span=a+b,gaps=f'{a}+{b}')[field])


def ties(d):
    return {(v+d/2)%d for v in (-1,0,1)}


@cache
def events(d):
    return {(v-u)%d for v,u in product(ties(d),repeat=2)}


def portions(d,mode):
    changes = events(d) if F(2,3)<d<1 else {F(0)}
    if mode=='fixed':
        edges = sorted(changes|{d})
    else:
        edges = sorted({min(v,d-v) for v in changes}|{d/2})
    for a,b in pairwise(edges):
        yield a,a
        yield a,b
    if mode!='fixed':
        yield edges[-1],edges[-1]


@cache
def positions(d,s):
    cuts = sorted(ties(d)|{(v-s)%d for v in ties(d)}|{F(0),d})
    return {(marked(d,z),marked(d,(z+s)%d)) for z in probes(cuts) if z<d}


@cache
def alternatives(d,mode,amount):
    if mode=='fixed':
        return [positions(d,amount)]
    cuts = sorted(events(d)|{F(0),amount,d-amount,d})
    options = [positions(d,s) for s in probes(cuts) if s<d and min(s,d-s)<=amount]
    return options if mode=='common' else [set().union(*options)]


@cache
def readings(d,mode,amount,field):
    pairs = set()
    if F(2,3)<d<1:
        for possible in alternatives(d,mode,amount):
            seen = defaultdict(set)
            for origin,ref in possible:
                seen[CELLS[gaps(origin)]].add(read(ref,field))
            for k in 'BC':
                pairs.update(('A'+k,item) for item in seen['A']&seen[k])
    return pairs


def actual(d,mode,amount,field,shared):
    """Mark all raw endpoints. Check the seven geometries with equal directions."""
    xs = {x for x,z in positions(d,0)}
    result = set()
    for options in alternatives(d,mode,amount):
        for n,(i,j,k,l) in geometry().items():
            left = {(steps(i,j,x,z)[0],read(ref,field),x if shared else None)
                    for x in xs for z,ref in options}
            right = {(steps(k,l,x,z)[0],read(ref,field),x if shared else None)
                     for x in xs for z,ref in options}
            if left&right:
                result.add(n)
    return result


def params(r):
    return F(r['delta']),r['mode'],F(r['sample'])


def checked(test,d,mode,amount,r):
    for side in 'ab':
        z,s,y = [F(r[f+'_'+side]) for f in ('phase','shift','ref')]
        test.assertTrue(all(0<=v<d for v in (z,s,y)))
        test.assertEqual(y,(z+s)%d)
        if mode=='fixed':
            test.assertEqual(s,amount)
        else:
            test.assertLessEqual(min(s,d-s),amount)
    if mode!='separate':
        test.assertEqual(r['shift_a'],r['shift_b'])


class Archive(unittest.TestCase):
    def test_integrity(self):
        folder=DOCS/'r415'
        for name,digest in [('PLAN.md','a41532b6580ee4f8b3e6c1fddaf22388f7077c2b18750879955cb0caf6f4f718'),
                            ('inputs.sha256','fd77f63ab2f005b3aa04f9ec3165fefa20c9f768c0533ccc61d60c2269a0e39c')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(),digest)
        rows=[s.split() for s in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows),len({p for h,p in rows})),(930,930))
        for h,p in rows:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(),h)

    def test_regions(self):
        expected={(name,mode,lo,hi,f) for name,d in SPACINGS.items() for mode in REGIMES
                  for lo,hi in portions(d,mode) for f in OBS}
        for num,r in enumerate(data('results'),1):
            d,m,v = params(r)
            self.assertEqual(d,SPACINGS[r['region']])
            lo,hi=F(r['lower']),F(r['upper'])
            expected.remove((r['region'],m,lo,hi,r['field']))
            self.assertEqual(int(r['row']),num)
            self.assertEqual(v,(lo+hi)/2)
            self.assertEqual(lo==hi,bool(int(r['singleton'])))
            w=1-d
            values={'0':0,'d':d,'h':d/2,'w':w,'L':d-2*w,'2w':2*w,'d-w':d-w}
            for k,y in [('left',lo),('right',hi)]:
                self.assertEqual({values[a] for a in r[k].split('=')},{y})
        self.assertFalse(expected)

    def test_shifts(self):
        todo={(d,lo,hi) for d in SPACINGS.values() if F(2,3)<d<1 for lo,hi in portions(d,'fixed')}
        for r in data('shifts'):
            d,m,v=params(r)
            self.assertEqual(m,'fixed')
            lo,hi=F(r['lower']),F(r['upper'])
            todo.remove((d,lo,hi))
            for s in (v,(7*lo+hi)/8,(lo+7*hi)/8):
                observed = defaultdict(set)
                for z,y in positions(d,s):
                    observed[CELLS[gaps(z)]].add(CELLS[gaps(y)])
                self.assertEqual({j:''.join(sorted(v)) for j,v in observed.items()},
                                 {j:r[j] for j in 'ABC'})
        self.assertFalse(todo)

    def test_states_and_observations(self):
        for r in data('results'):
            d,m,a=params(r)
            f=r['field']
            got = {(j,y) for j in ('AB','AC') for y in r[j].split()}
            self.assertEqual(got,readings(d,m,a,f))
            self.assertEqual(STATES[r['state']],{key for key,v in got})
            if not int(r['singleton']):
                lo,hi=F(r['lower']),F(r['upper'])
                for v in ((9*lo+hi)/10,(lo+9*hi)/10):
                    self.assertEqual(got,readings(d,m,v,f))

    def test_witnesses(self):
        results={r['row']:r for r in data('results')}
        todo={(n,f,y) for n,r in results.items() for f in ('AB','AC') for y in r[f].split()}
        self.assertEqual(len(todo),1750)
        for r in data('witnesses'):
            p=results[r['row']]
            d,m,v=params(p)
            todo.remove((r['row'],r['family'],r['observation']))
            checked(self,d,m,v,r)
            for side,cell in zip('ab',r['family'],strict=True):
                x,y = [marked(d,F(r[f+'_'+side])) for f in ('phase','ref')]
                self.assertEqual(CELLS[gaps(x)],cell)
                self.assertEqual(CELLS[gaps(y)],r['cell_'+side])
                self.assertEqual(read(y,p['field']),r['observation'])
        self.assertFalse(todo)

    def test_narrow(self):
        eps=F(1,1000)
        d=F(4,5)
        todo={(mode,a,ref) for mode in REGIMES for ref in ('1+1','1+2','2+1')
              for a in ((0,eps,d/4,d/2-eps,d/2,d/2+eps,3*d/4,d-eps) if mode=='fixed'
                        else (0,eps,d/4,d/4+eps,d/2))}
        for r in data('narrow'):
            mode,a,y=r['mode'],F(r['amount']),r['observation']
            todo.remove((mode,a,y))
            self.assertEqual(F(r['delta']),d)
            hit=('AB',y) in readings(d,mode,a,'gaps')
            self.assertEqual(int(r['conflict']),int(hit))
            if hit:
                checked(self,d,mode,a,r)
                for x,i in [('a',15),('b',0)]:
                    z=marked(d,F(r['phase_'+x]))
                    self.assertEqual(steps(i,23,marked(d,0),z)[0],(0,2,0,-1))
                    self.assertEqual(read(marked(d,F(r['ref_'+x])),'gaps'),y)
            else:
                self.assertFalse(any(r[q+'_'+x] for q in ('phase','shift','ref') for x in 'ab'))
        self.assertFalse(todo)


class Comparisons(unittest.TestCase):
    def test_all_movements(self):
        for r in data('results'):
            d,m,a=params(r)
            for h in HORIZONTAL:
                hits=orders_in(('pairs',ANY,'position',h),r['state'])
                self.assertEqual({int(orders()[n]['geometry']) for n in hits},
                                 actual(d,m,a,r['field'],h=='known'))

    def test_membership(self):
        todo={(h,m,k,n) for h in HORIZONTAL for m in MODES for k in ('AB','AC')
              for n in orders_in(('pairs',ANY,m,h),k)}
        self.assertEqual(len(todo),98)
        for r in data('membership'):
            n=int(r['number'])
            todo.remove((r['horizontal'],r['measurement'],r['family'],n))
            for key in ('geometry','case','width_mm','alert','accurate','order',
                        'circulation_link','products'):
                self.assertEqual(r[key],orders()[n][key])
        self.assertFalse(todo)

    def test_disjoint_and_covers(self):
        todo=set(product(SCOPES,STATES))
        for r in data('groups'):
            key,label=scope(r),r['state']
            todo.remove((key,label))
            hits=orders_in(key,label)
            available=eligible(*key[:3])
            self.assertEqual(int(r['eligible_orders']),len(available))
            self.assertEqual(int(r['eligible_comparisons']),len({ordered(orders()[i])[:2] for i in available}))
            self.assertEqual(r['status'],'no link' if not available else
                             'match' if orders_in(key,'both') else 'separated')
            self.assertEqual(int(r['orders']),len(hits))
            self.assertEqual(int(r['comparisons']),len({ordered(orders()[i])[:2] for i in hits}))
            selected=ids(r['matching'])
            count=int(r['disjoint'])
            self.assertTrue(set(selected)<=hits)
            self.assertEqual(len(selected),count)
            for k in ('alert','accurate'):
                self.assertEqual(len({orders()[n][k] for n in selected}),count)
            left,right=ids(r['cover_alert']),ids(r['cover_accurate'])
            self.assertEqual(len(left)+len(right),count)
            self.assertEqual(len(set(left))+len(set(right)),count)
            by_site=defaultdict(list)
            for n in hits:
                i,j,_=ordered(orders()[n])
                self.assertTrue(i in left or j in right)
                by_site[tag(orders()[n])].append(n)
            self.assertEqual(int(r['maps']),len(by_site))
            self.assertEqual(sum(brute(tuple(sorted(part))) for part in by_site.values()),count)
            self.assertEqual(r['example_order'],str(min(hits)) if hits else '')
        self.assertFalse(todo)

    def test_overall(self):
        totals={(r['state'],r['measurement'],r['horizontal']):r for r in data('groups')
                if r['problem']=='pairs' and r['case']=='all'}
        for r in data('results'):
            for m,h in product(MODES,HORIZONTAL):
                k=h if m=='position' else 'signed'
                ans=totals[r['state'],m,h]
                self.assertEqual(r[k],ans['comparisons'])
                self.assertEqual(r[k+'_disjoint'],ans['disjoint'])

    def test_controls(self):
        old={r['reference']:r for r in table('summary',413) if r['problem']=='pairs'
             and r['measurement']=='position' and r['case']=='all' and r['readout']=='full'}
        for r in data('results'):
            d,m,a=params(r)
            if not F(2,3)<d<1:
                self.assertEqual(r['state'],'none')
            elif not a:
                previous=old['equal' if r['field']=='gaps' else r['field']]
                self.assertEqual((r['hidden'],r['known']),(previous['orders'],previous['shared_x']))
            elif m!='fixed' or not int(r['singleton']):
                self.assertEqual((r['hidden'],r['known'],r['signed']),('56','36','3'))


if __name__=='__main__':
    unittest.main()
