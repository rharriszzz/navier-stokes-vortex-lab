"""R416 independent controls from absolute marks at the two centers and outline positions."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import pairwise, product
import unittest

from tests.test_ring_alignment_archive import (SCOPES, marked, orders_in, scope)
from tests.test_ring_arrows_archive import eligible
from tests.test_ring_coexist_archive import SITES, tag
from tests.test_ring_components_archive import ANY, gaps, orders, probes
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_hidden_archive import brute, geometry
from tests.test_ring_order_archive import ids
from tests.test_ring_origin_archive import SPACINGS, REGIMES, events, ties
from tests.test_ring_reuse_archive import ordered
from tests.test_ring_separation_archive import coordinates

OBS = tuple(product(('none','facing','far','both','difference'),('0','1')))
CELLS = {'A':(1,1),'B':(1,2),'C':(2,1)}


@cache
def data(name):
    return table(name,416)


def cuts(d,mode):
    h=d/2
    values=events(d) if F(2,3)<d<1 else {F(0)}
    positive={min(x,d-x) for x in values}|{h}
    return sorted(positive|{-x for x in positive} if mode=='fixed' else positive)


def partition(d,mode):
    points=cuts(d,mode)
    for left,right in pairwise(points):
        yield left,left
        yield left,right
    yield points[-1],points[-1]


@cache
def ref_marks(d,z,s):
    return tuple(min(range(-6,7),key=lambda n:(abs(v-s-z-n*d),-n)) for v in (-1,0,1))


@cache
def positions(d,s):
    edges=sorted({0,d,*ties(d),*((v-s)%d for v in ties(d))})
    return frozenset((marked(d,z),ref_marks(d,z,s)) for z in probes(edges) if z<d)


@cache
def blocks(d,mode,x):
    if mode=='fixed':
        return (positions(d,x),)
    points=sorted({-x,x,*(v for v in cuts(d,'fixed') if abs(v)<=x)})
    all_options=[positions(d,s) for s in probes(points)]
    if mode=='common':
        return tuple(all_options)
    return (frozenset().union(*all_options),)


@cache
def height(i,z,y):
    first=coordinates()[SITES[0],str(i)]
    return z[first[1]+1]-y[1],z[first[3]+1]-y[1]


def keep(z,k):
    f,b=z
    return {'none':(),'facing':(f,),'far':(b,),'both':z,'difference':(f-b,)}[k]


@cache
def record(i,j,z,y,k,g):
    first,last=height(i,z,y),height(j,z,y)
    change=(last[0]-first[0],last[1]-first[1])
    return change,keep(first,k),gaps(y) if g=='1' else ()


@cache
def raw(d,mode,x,k,g,reverse=False):
    out=set()
    for block in blocks(d,mode,x):
        for n,(i,j,p,q) in geometry().items():
            if reverse:
                i,j,p,q=j,i,q,p
            left={record(i,j,z,y,k,g) for z,y in block}
            right={record(p,q,z,y,k,g) for z,y in block}
            if left&right:
                out.add(n)
    return out


def check_witness(test,d,mode,x,k,g,n,r):
    pairs=geometry()[n]
    if mode!='separate':
        test.assertEqual(r['shift_a'],r['shift_b'])
    readings=[]
    for side,(i,j) in zip('ab',(pairs[:2],pairs[2:]),strict=True):
        phase,shift=F(r['phase_'+side]),F(r['shift_'+side])
        test.assertTrue(0<=phase<d)
        test.assertTrue(-d/2<=shift<=d/2)
        if mode=='fixed':
            test.assertEqual(shift,x)
        else:
            test.assertLessEqual(abs(shift),x)
        z,y=marked(d,phase),ref_marks(d,phase,shift)
        test.assertEqual(int(r['crossing_'+side]),z[1]-y[1])
        test.assertEqual(r['gaps_'+side],'+'.join(map(str,gaps(y))))
        for column,t in (('start_',i),('end_',j)):
            test.assertEqual(tuple(ids(r[column+side])),height(t,z,y))
        readings.append((record(i,j,z,y,k,g),record(j,i,z,y,k,g)))
    test.assertEqual(*readings)


def args(r):
    return F(r['delta']),r['mode'],F(r['sample']),r['kept'],r['gaps']


class Raw(unittest.TestCase):
    def test_inputs(self):
        folder=DOCS/'r416'
        for name,digest in [('PLAN.md','335f56da18cb4af56b1a15133ebea5870de46c83e6e70cc4cd5b1aa8b722c9ce'),
                            ('inputs.sha256','7c824766642ac54c58f0719eabd0161b2335f8821432aab1df72e11dcca5044d')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(),digest)
        rows=[s.split() for s in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows),len({p for h,p in rows})),(950,950))
        for h,p in rows:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(),h)

    def test_partition(self):
        todo={(z,m,a,b,k,g) for z,d in SPACINGS.items() for m in REGIMES
              for a,b in partition(d,m) for k,g in OBS}
        for number,r in enumerate(data('results'),1):
            d,m,x,k,g=args(r)
            lo,hi=F(r['lower']),F(r['upper'])
            todo.remove((r['region'],m,lo,hi,k,g))
            self.assertEqual((d,x,int(r['row'])),(SPACINGS[r['region']],(lo+hi)/2,number))
            self.assertEqual(int(r['singleton']),int(lo==hi))
            v={'0':F(0),'h':d/2,'w':1-d,'u':min(3*d-2,2-2*d)}
            for key,n in ((r['left'],lo),(r['right'],hi)):
                self.assertEqual(v[key.lstrip('-')]*(-1 if key.startswith('-') else 1),n)
        self.assertFalse(todo)

    def test_absolute_counts(self):
        for r in data('results'):
            d,m,x,k,g=args(r)
            want=set(ids(r['geometries']))
            self.assertEqual(want,raw(d,m,x,k,g))
            self.assertEqual(want,raw(d,m,x,k,g,True))
            a,b=F(r['lower']),F(r['upper'])
            if a<b:
                for value in ((a+3*b)/4,(3*a+b)/4):
                    self.assertEqual(want,raw(d,m,value,k,g))

    def test_witnesses(self):
        todo={(r['row'],n) for r in data('results') for n in ids(r['geometries'])}
        self.assertEqual(len(todo),2966)
        for r in data('witnesses'):
            n=int(r['geometry'])
            todo.remove((r['row'],n))
            check_witness(self,*args(data('results')[int(r['row'])-1]),n,r)
        self.assertFalse(todo)

    def test_narrow(self):
        d=F(4,5)
        points={F(0),F(1,1000),F(1,5),F(201,1000),F(3,10),F(2,5)}
        todo={(m,x,k,g) for m in REGIMES for x in (points|{-t for t in points} if m=='fixed' else points)
              for k,g in OBS}
        for r in data('narrow'):
            self.assertEqual(F(r['delta']),d)
            m,x,k,g=r['mode'],F(r['amount']),r['kept'],r['gaps']
            todo.remove((m,x,k,g))
            hit=1425 in raw(d,m,x,k,g)
            self.assertEqual(int(r['conflict']),int(hit))
            if hit:
                check_witness(self,d,m,x,k,g,1425,r)
            else:
                self.assertFalse(any(r[q] for q in r if q.endswith(('_a','_b'))))
        self.assertFalse(todo)

    def test_onsets(self):
        todo={(d,m,int(v['geometry']),k,g) for d in SPACINGS.values() for m in REGIMES[1:]
              for k,g in OBS for v in data('geometry')}
        for r in data('onsets'):
            d,m,n,k,g=F(r['delta']),r['mode'],int(r['geometry']),r['kept'],r['gaps']
            todo.remove((d,m,n,k,g))
            self.assertEqual(d,SPACINGS[r['region']])
            values=[(a,b) for a,b in partition(d,m) if n in raw(d,m,(a+b)/2,k,g)]
            if not values:
                self.assertFalse(r['limit'] or r['lower'] or r['attained'])
            else:
                a,b=values[0]
                self.assertEqual(F(r['lower']),a)
                self.assertEqual(int(r['attained']),int(a==b))
                self.assertEqual(a,{'0':0,'w':1-d,'u':min(3*d-2,2-2*d),'h':d/2}[r['limit']])
                self.assertEqual(values[-1],(d/2,d/2))
        self.assertFalse(todo)


@cache
def members(key):
    return orders_in(key,'both')


def selected(key,mask):
    return {n for n in members(key) if int(orders()[n]['geometry']) in mask}


class Inventory(unittest.TestCase):
    def test_geometry(self):
        todo=members(('pairs',ANY,'position','hidden')).copy()
        self.assertEqual(len(todo),56)
        effects=defaultdict(int)
        for g in data('geometry'):
            n=int(g['geometry'])
            i,j,p,q=geometry()[n]
            self.assertEqual([int(g[k]) for k in ('start_a','end_a','start_b','end_b')],[i,j,p,q])
            group=set(ids(g['orders']))
            self.assertEqual(group,selected(('pairs',ANY,'position','hidden'),{n}))
            self.assertTrue(group<=todo)
            todo-=group
            for code,k,m in [('known_x','known','position'),('signed','hidden','combined')]:
                self.assertEqual(int(g[code]),len(selected(('pairs',ANY,m,k),{n})))
            terms=[]
            for side,start,cell in zip('ab',(i,p),g['family'],strict=True):
                minus,plus=CELLS[cell]
                z=(-minus,0,plus)
                level=height(start,z,z)
                self.assertEqual(level,(int(g['facing_'+side]),int(g['far_'+side])))
                terms.append(level)
            a,b=terms
            f,r=a[0]-b[0],a[1]-b[1]
            self.assertEqual([int(g[k]) for k in ('df','db','difference')],[f,r,f-r])
            effects[f-r]+=len(group)
        self.assertFalse(todo)
        self.assertEqual(dict(effects),{-1:36,-2:20})

    def test_disjoint(self):
        masks={tuple(ids(r['geometries'])) for r in data('results')}
        self.assertEqual(len(masks),8)
        todo=set(product(SCOPES,masks))
        for r in data('groups'):
            key,mask=scope(r),tuple(ids(r['geometries']))
            todo.remove((key,mask))
            pool=eligible(*key[:3])
            found=selected(key,mask)
            for base,values in (('eligible_',pool),('',found)):
                self.assertEqual(int(r[base+'orders']),len(values))
                self.assertEqual(int(r[base+'comparisons']),len({ordered(orders()[i])[:2] for i in values}))
            self.assertEqual(r['status'],'no link' if not pool else 'match' if found else 'separated')
            self.assertEqual(r['example_order'],str(min(found)) if found else '')
            picked=ids(r['matching'])
            size=int(r['disjoint'])
            self.assertTrue(set(picked)<=found)
            self.assertEqual(len(picked),size)
            for field in ('alert','accurate'):
                self.assertEqual(len({orders()[n][field] for n in picked}),size)
            left,right=ids(r['cover_alert']),ids(r['cover_accurate'])
            self.assertEqual(len(left)+len(right),size)
            self.assertEqual(len(set(left))+len(set(right)),size)
            by_site=defaultdict(list)
            for n in found:
                i,j,_=ordered(orders()[n])
                self.assertTrue(i in left or j in right)
                by_site[tag(orders()[n])].append(n)
            self.assertEqual(int(r['maps']),len(by_site))
            self.assertEqual(sum(brute(tuple(sorted(a))) for a in by_site.values()),size)
        self.assertFalse(todo)

    def test_totals(self):
        totals={(r['geometries'],r['measurement'],r['horizontal']):r for r in data('groups')
                if r['problem']=='pairs' and r['case']=='all'}
        for r in data('results'):
            for m,h in product(('position','combined'),('known','hidden')):
                p=totals[r['geometries'],m,h]
                key=h if m=='position' else 'signed'
                self.assertEqual((p['comparisons'],p['disjoint']),(r[key],r[key+'_disjoint']))

    def test_earlier_control(self):
        prior=table('results',415)
        for r in data('results'):
            d,m,x,k,g=args(r)
            if k in ('both','difference'):
                self.assertFalse(r['geometries'])
            if k!='none':
                continue
            sample=x%d if m=='fixed' else x
            def contains(v):
                a,b=F(v['lower']),F(v['upper'])
                return a==sample==b or a<sample<b
            ref,=[v for v in prior if v['region']==r['region'] and v['mode']==m and
                  v['field']==('none' if g=='0' else 'gaps') and contains(v)]
            for key in ('hidden','known','signed','hidden_disjoint','known_disjoint','signed_disjoint'):
                self.assertEqual(ref[key],r[key])

    def test_circulation(self):
        for h in ('known','hidden'):
            self.assertEqual(members(('pairs',ANY,'combined',h)),{13285,16435,19375})
            self.assertFalse(members(('original',ANY,'combined',h)))
            self.assertFalse(members(('original',ANY,'position',h)))
        for r in data('results'):
            self.assertEqual(int(r['signed']),3 if 1425 in ids(r['geometries']) else 0)


if __name__=='__main__':
    unittest.main()
