"""Independent R417 checks from difference constraints and absolute nearest marks.

Build a directed graph on phases and *negative* shifts. A directed cycle
adds its upper bounds. A strictly negative sum, or zero with a strict
edge, forbids an assignment. No production intersection code is used.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import unittest

from tests.test_ring_alignment_archive import SCOPES, marked, scope
from tests.test_ring_arrows_archive import eligible
from tests.test_ring_baseline_archive import height, keep, ref_marks, selected
from tests.test_ring_coexist_archive import tag
from tests.test_ring_components_archive import gaps, orders
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_hidden_archive import brute, geometry
from tests.test_ring_order_archive import ids
from tests.test_ring_reuse_archive import ordered

OPTIONS=tuple(product(('common','separate'),('difference','both'),('0','1')))


@cache
def data(name):
    return table(name,417)


@cache
def configurations():
    return {r['case_id']:r for r in data('cases')}


@cache
def routes(n):
    return [p for p in data('paths') if p['case_id']==n]


@cache
def cycles(common):
    # (u,v) stands for var[v] - var[u] <= edge cost.
    reference=(3,4,3,4) if common else (3,4,5,6)
    edges=[(0,1),(0,2),*((i,j) for i,j in zip(reference,(1,1,2,2),strict=True)),
           *((0,i) for i in sorted(set(reference)))]
    links=defaultdict(list)
    for n,(a,b) in enumerate(edges):
        links[a].append((b,2*n))
        links[b].append((a,2*n+1))
    result=[]
    def follow(path,taken):
        for v,edge in links[path[-1]]:
            if v==path[0]:
                result.append((*taken,edge))
            elif v>path[0] and v not in path:
                follow((*path,v),(*taken,edge))
    for j in links:
        follow((j,),())
    # Edges with indices 12 and up are closed bounds on a signed shift.
    return [(tuple(i for i in trace if i<12),sum(i>=12 for i in trace),
             any(i%2 and i<12 for i in trace)) for trace in result]


@cache
def graph(x,family,common,digits,refs):
    # Scale units of one mark by 2*denominator(x), so every cost is integral.
    h=x.denominator
    d=2*h
    t=h-2*x.numerator
    cell={'A':(-t,t),'B':(-h,-t),'C':(t,h),'-':(-h,h)}
    weights=[]
    for name,n in zip((*family,*refs,*refs),(0,0,*digits),strict=True):
        a,b=cell[name]
        weights.extend((b+n*d,-a-n*d))
    lo=0
    inclusive=True
    for indices,k,strict in cycles(common):
        cost=sum(weights[i] for i in indices)
        if k==0:
            if cost<0 or (cost==0 and strict):
                return None
            continue
        # At most two radius edges meet node 0. Store bound in half cost units.
        level=-cost*(2//k)
        if level>lo:
            lo,inclusive=level,not strict
        elif level==lo and strict:
            inclusive=False
    if lo>d or (lo==d and not inclusive):
        return None
    return F(lo,2*d),inclusive


def requirement(x,c,p):
    ns=tuple(int(p[t]) for t in ('af','ab','bf','bb'))
    return graph(x,c['family'],c['mode']=='common',ns,(p['facing'],p['far']))


@cache
def optimum(x,n):
    all_bounds=[v for p in routes(n) if (v:=requirement(x,configurations()[n],p)) is not None]
    return min(all_bounds,key=lambda v:(v[0],not v[1]),default=None)


def line_values(encoded,x):
    for pair in encoded.split():
        a,b=map(F,pair.split(','))
        yield a+b*x


def saved_threshold(p,x):
    if max(line_values(p['strict'],x))>=0:
        return None
    y=max(line_values(p['lower'],x))
    return None if y>=F(1,2) else (max(0,y),y<0)


def mask(d,r,mode,k,g):
    if not F(2,3)<d<1:
        return set()
    result=set()
    for n,c in configurations().items():
        if (c['mode'],c['kept'],c['gaps'])!=(mode,k,g):
            continue
        v=optimum((1-d)/d,n)
        if v and (r>d*v[0] or (r==d*v[0] and v[1])):
            result.update(ids(c['geometries']))
    return result


class Cycles(unittest.TestCase):
    def test_inputs(self):
        folder=DOCS/'r417'
        for name,digest in [('PLAN.md','c3288208f00b595e0072534133d643ce45f2af7860c9180ed859899b10d30861'),
                            ('inputs.sha256','f63f3bb14e924ae8958e02832d5e64ba915d3ab5affdf5e5fde98bef202d0fc2')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(),digest)
        rows=[s.split() for s in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows),len({p for h,p in rows})),(970,970))
        for h,p in rows:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(),h)

    def test_cases(self):
        prior=table('geometry',416)
        todo={(mode,k,g,int(r['geometry'])) for mode,k,g in OPTIONS for r in prior}
        self.assertEqual(len(configurations()),32)
        for n,c in configurations().items():
            expected=set()
            for j in ids(c['geometries']):
                todo.remove((c['mode'],c['kept'],c['gaps'],j))
                geo,=[r for r in prior if int(r['geometry'])==j]
                self.assertEqual(c['family'],geo['family'])
                self.assertEqual((c['df'],c['db']),(geo['df'],geo['db']))
                self.assertEqual(int(c['need']),-int(geo['difference']))
                expected.update(ids(geo['orders']))
            self.assertEqual(set(ids(c['orders'])),expected)
        self.assertFalse(todo)

    def test_path_inventory(self):
        self.assertEqual([int(p['path']) for p in data('paths')],list(range(1,521)))
        for common in (True,False):
            self.assertTrue(all(0<=k<=2 for edges,k,strict in cycles(common)))
        for n,c in configurations().items():
            todo=set()
            for a,b,u,v in product((-1,0,1),repeat=4):
                f=int(c['df'])+a-u
                r=int(c['db'])+b-v
                if f!=r or (c['kept']=='both' and f):
                    continue
                for refs in product('ABC' if c['gaps']=='1' else '-',repeat=2):
                    todo.add(((a,b,u,v),refs))
            for p in routes(n):
                todo.remove((tuple(int(p[k]) for k in ('af','ab','bf','bb')),
                             (p['facing'],p['far'])))
            # Also examine omitted combinations, without the production pruning rules.
            for digits,refs in todo:
                for x in (F(1,8),F(1,4),F(1,3),F(2,5)):
                    self.assertIsNone(graph(x,c['family'],c['mode']=='common',digits,refs))

    def test_every_path_and_envelope(self):
        groups=defaultdict(list)
        for r in data('envelope'):
            n=r['case_id']
            lo,hi,x=map(F,(r['lower'],r['upper'],r['x']))
            self.assertEqual(int(r['singleton']),int(lo==hi))
            self.assertEqual(x,(lo+hi)/2)
            self.assertEqual(F(r['delta']),1/(1+x))
            groups[n].append((lo,hi))
            for z in {x,(lo+7*hi)/8,(7*lo+hi)/8}:
                for p in routes(n):
                    self.assertEqual(requirement(z,configurations()[n],p),saved_threshold(p,z))
                expected=optimum(z,n)
                if expected is None:
                    self.assertFalse(any(r[q] for q in ('path','constant','slope','infimum','attained')))
                else:
                    y=F(r['constant'])+F(r['slope'])*z
                    self.assertEqual(expected,(y,False))
                    self.assertEqual(r['attained'],'0')
                    if x==z:
                        self.assertEqual(F(r['infimum']),y/(1+z))
                    path=data('paths')[int(r['path'])-1]
                    self.assertEqual(path['case_id'],n)
                    self.assertEqual(requirement(z,configurations()[n],path),expected)
        self.assertEqual(len(data('envelope')),400)
        self.assertEqual(set(groups),set(configurations()))
        for order in groups.values():
            self.assertEqual(order[0][0],0)
            self.assertEqual(order[-1][1],F(1,2))
            self.assertEqual([v[0] for v in order[1:]],[v[1] for v in order[:-1]])
            self.assertTrue(all((a==b)==(i%2==1) for i,(a,b) in enumerate(order)))

    def test_radius_selection(self):
        selections=defaultdict(list)
        for j,r in enumerate(data('results'),1):
            self.assertEqual(int(r['row']),j)
            d=F(r['delta'])
            a,b,x=map(F,(r['lower'],r['upper'],r['radius']))
            self.assertEqual((a+b)/2,x)
            self.assertEqual(int(a==b),int(r['singleton']))
            key=(d,r['mode'],r['kept'],r['gaps'])
            selections[key].append((a,b))
            for radius in {x,(a+7*b)/8,(7*a+b)/8}:
                self.assertEqual(mask(d,radius,*key[1:]),set(ids(r['geometries'])))
        self.assertEqual(len(selections),56)
        for key,intervals in selections.items():
            self.assertEqual(intervals[0],(0,0))
            self.assertEqual(intervals[-1],(key[0]/2,key[0]/2))
            self.assertEqual([v[0] for v in intervals[1:]],[v[1] for v in intervals[:-1]])


def raw_witness(test,meta,n,row):
    d,r=F(meta['delta']),F(meta['radius'])
    figures=geometry()[n]
    seen=[]
    starts=[]
    for side,(i,j) in zip('ab',(figures[:2],figures[2:]),strict=True):
        p=F(row['phase_'+side])
        test.assertTrue(0<=p<d)
        zs=marked(d,p)
        displacement=tuple(F(row['s'+k+'_'+side]) for k in 'fb')
        test.assertLessEqual(max(map(abs,displacement)),r)
        seen.append(displacement)
        refs=[ref_marks(d,p,s) for s in displacement]
        for k,y in zip('fb',refs,strict=True):
            test.assertEqual(row['gaps_'+k+'_'+side],'+'.join(map(str,gaps(y))))
        def pos(draw):
            return tuple(height(draw,zs,y)[idx] for idx,y in enumerate(refs))
        a,b=pos(i),pos(j)
        test.assertEqual(tuple(ids(row['start_'+side])),a)
        test.assertEqual(tuple(ids(row['end_'+side])),b)
        info=(keep(a,meta['kept']),keep(b,meta['kept']),tuple(v-u for u,v in zip(a,b)))
        starts.append(info+(tuple(map(gaps,refs)),) if meta['gaps']=='1' else info)
    if meta['mode']=='common':
        test.assertEqual(*seen)
    test.assertFalse(all(f==b for f,b in seen))
    test.assertEqual(*starts)


class Archive(unittest.TestCase):
    def test_absolute_observations(self):
        todo={(r['row'],n) for r in data('results') for n in ids(r['geometries'])}
        self.assertEqual(len(todo),472)
        for r in data('witnesses'):
            n=int(r['geometry'])
            todo.remove((r['row'],n))
            parent=data('results')[int(r['row'])-1]
            c=configurations()[r['case_id']]
            self.assertIn(n,ids(c['geometries']))
            self.assertEqual([c[k] for k in ('mode','kept','gaps')],
                             [parent[k] for k in ('mode','kept','gaps')])
            raw_witness(self,parent,n,r)
        self.assertFalse(todo)

    def test_narrow(self):
        seen=set()
        for r in data('narrow'):
            d,v=F(r['delta']),F(r['radius'])
            m,k,g=r['mode'],r['kept'],r['gaps']
            n,=[n for n,c in configurations().items() if 1425 in ids(c['geometries'])
                and (m,k,g)==(c['mode'],c['kept'],c['gaps'])]
            b=optimum((1-d)/d,n)
            self.assertEqual(r['infimum'],str(d*b[0]) if b else '')
            found=1425 in mask(d,v,m,k,g)
            self.assertEqual(int(r['conflict']),int(found))
            if found:
                raw_witness(self,r,1425,r)
            else:
                self.assertFalse(any(r[t] for t in r if t.endswith(('_a','_b'))))
            seen.add((d,v,m,k,g))
        self.assertEqual(len(seen),136)
        for d,(m,k,g) in product((F(3,4),F(4,5),F(9,10)),OPTIONS):
            for v in (0,d/2,F(1,10),F(101,1000)):
                self.assertIn((d,v,m,k,g),seen)

    def test_disjoint(self):
        masks={tuple(ids(r['geometries'])) for r in data('results')}
        self.assertEqual(len(masks),3)
        todo=set(product(SCOPES,masks))
        for r in data('groups'):
            key,numbers=scope(r),tuple(ids(r['geometries']))
            todo.remove((key,numbers))
            pool=eligible(*key[:3])
            found=selected(key,numbers)
            for stem,group in (('eligible_',pool),('',found)):
                self.assertEqual(int(r[stem+'orders']),len(group))
                self.assertEqual(int(r[stem+'comparisons']),len({ordered(orders()[n])[:2] for n in group}))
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
            self.assertEqual(int(r['signed']),3 if 1425 in ids(r['geometries']) else 0)

    def test_shared_origin_control(self):
        prior=[r for r in table('results',416) if r['kept'] in ('difference','both')]
        self.assertTrue(prior and all(not r['geometries'] for r in prior))
        self.assertTrue(all(not r['geometries'] for r in data('results') if not F(r['radius'])))
        # With one shift per drawing pair, crossing differences must vanish.
        for p in data('paths'):
            self.assertFalse(p['af']==p['ab'] and p['bf']==p['bb'])


if __name__=='__main__':
    unittest.main()
