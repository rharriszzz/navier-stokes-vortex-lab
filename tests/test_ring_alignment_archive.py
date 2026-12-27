"""R414 independent overlap tests from nearest marks, without production arc formulas."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import unittest

from tests.test_ring_arrows_archive import eligible
from tests.test_ring_clearance_archive import directions
from tests.test_ring_coexist_archive import SITES, tag
from tests.test_ring_components_archive import ANY, events, gaps, orders, probes
from tests.test_ring_contact_archive import MODES
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_hidden_archive import brute, conflicts, steps
from tests.test_ring_order_archive import PROBLEMS, ids
from tests.test_ring_reuse_archive import ordered

SPACINGS = (F(1,2), F(2,3), F(7,10), F(3,4), F(4,5), F(9,10), F(1))
LABELS = {'A':(1,1), 'B':(1,2), 'C':(2,1)}
HORIZONTAL = ('hidden','known')
STATES = {'none':set(), 'AB':{'AB'}, 'AC':{'AC'}, 'both':{'AB','AC'}}
SCOPES = tuple(product(PROBLEMS,(*SITES,ANY),MODES,HORIZONTAL))


@cache
def data(name):
    return table(name,414)


def scope(r):
    return *tag(r),r['measurement'],r['horizontal']


def separation(d,q,z):
    return min(abs(q-z+s*d) for s in (-1,0,1))


@cache
def marked(d,z):
    # Absolute coordinates first. The spacings here are at least one half.
    return tuple(min(range(-5,6),key=lambda n:(abs(v-z-n*d),-n)) for v in (-1,0,1))


@cache
def allowed(d,q,e):
    """Partition at each raw tie and at both ends of the clipped band."""
    cuts=sorted({*events(d),(q-e)%d,(q+e)%d})
    return {gaps(marked(d,z)):z for z in probes(cuts) if z<d and separation(d,q,z)<=e}


@cache
def supports(d,q,e):
    if not F(2,3)<d<1:
        return set()
    observed=allowed(d,q,e)
    labels={k for k,v in LABELS.items() if v in observed}
    labels.update({k for k in ('AB','AC') if set(k)<=labels})
    if 'AB' in labels or 'AC' in labels:
        labels.add('first')
    return labels


def state(d,q,e):
    active=supports(d,q,e) & {'AB','AC'}
    return next(label for label,members in STATES.items() if active==members)


@cache
def sweep(d,q):
    """The allowed set can change at a distance to a mark tie."""
    cuts=sorted({F(0),d/2,*(separation(d,q,z) for z in events(d))})
    result={}
    last=F(0)
    for e in probes(cuts):
        for key in supports(d,q,e):
            if key not in result:
                result[key]=(e,1) if e in cuts else (last,0)
        last=e
    return result


def letters(numbers):
    return {s for s,t in LABELS.items() if t in numbers}


def raw_conflicts(d,q,e,common):
    """Evaluate actual clipped grids on the seven common-direction geometries."""
    z_options=[marked(d,z) for z in allowed(d,q,e).values()]
    x_options=[marked(d,z) for z in allowed(d,q,d/2).values()]
    result=set()
    from tests.test_ring_hidden_archive import geometry
    for n,(i,j,k,l) in geometry().items():
        accurate=defaultdict(set)
        for x,z in product(x_options,z_options):
            accurate[x if common else None].add(steps(k,l,x,z)[0])
        for x,z in product(x_options,z_options):
            if steps(i,j,x,z)[0] in accurate[x if common else None]:
                result.add(n)
    return result


@cache
def orders_in(key,label):
    p,site,mode,horiz=key
    available=eligible(p,site,mode)
    return {n for n,grids in conflicts()['none','full'].items() if n in available and
            any(a[1]+b[1] in STATES[label] and (horiz=='hidden' or a[0]==b[0]) for a,b in grids)}


class Circular(unittest.TestCase):
    def test_integrity(self):
        folder=DOCS/'r414'
        for name,digest in [('PLAN.md','5ec6a1b0b3715d3fd151da5049660345460c245110bcd0b393b4e181931a53e7'),
                            ('inputs.sha256','8428a9117954f0c7095d52777cc81c843f3171b550d19996e9f4e443626e4e15')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(),digest)
        rows=[s.split() for s in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows),len({p for h,p in rows})),(909,909))
        for h,p in rows:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(),h)

    def test_first_uncertainties(self):
        self.assertEqual(len(data('thresholds')),38)
        reports=defaultdict(set)
        for r in data('thresholds'):
            d,q=F(r['delta']),F(r['report'])
            self.assertIn(d,SPACINGS)
            self.assertNotIn(q,reports[d])
            reports[d].add(q)
            first=sweep(d,q)
            for k in ('A','B','C','AB','AC','first'):
                v,closed=r[k+'_inf'],r[k+'_attained']
                if k in first:
                    self.assertEqual((F(v),int(closed)),first[k])
                else:
                    self.assertEqual((v,closed),('',''))
            if F(2,3)<d<1:
                t,h=3*d/2-1,d/2
                expected={'zero':0,'right':t,'half':h,'left':d-t,'inner_right':t/2,
                          'center_c':(t+h)/2,'center_b':d-(t+h)/2,'inner_left':d-t/2}
                self.assertEqual(q,expected[r['point']])
            else:
                self.assertEqual(q,{'zero':0,'half':d/2}[r['point']])
        for d in SPACINGS:
            if F(2,3)<d<1:
                self.assertEqual(reports[d],set(probes(events(d)))-{d})
            else:
                self.assertEqual(reports[d],{0,d/2})

    def test_radius_intervals_and_witnesses(self):
        g=defaultdict(list)
        for r in data('radii'):
            d,q,e=map(F,(r['delta'],r['report'],r['epsilon']))
            lo,hi=F(r['lower']),F(r['upper'])
            self.assertEqual(e,(lo+hi)/2)
            self.assertEqual(int(r['singleton']),int(lo==hi))
            self.assertEqual(r['state'],state(d,q,e))
            known=supports(d,q,e)
            for k in LABELS:
                z=r['phase_'+k]
                self.assertEqual(bool(z),k in known)
                if z:
                    self.assertTrue(0<=F(z)<d)
                    self.assertLessEqual(separation(d,q,F(z)),e)
                    self.assertEqual(gaps(marked(d,F(z))),LABELS[k])
            g[d,q].append((lo,hi,r['state']))
        self.assertEqual(len(data('radii')),194)
        self.assertEqual(set(g),{(F(r['delta']),F(r['report'])) for r in data('thresholds')})
        for (d,q),pieces in g.items():
            cuts=sorted({F(0),d/2,*(separation(d,q,z) for z in events(d)),
                         *(x for a,b,k in pieces for x in (a,b))})
            for e in probes(cuts):
                self.assertEqual([k for a,b,k in pieces if a<e<b or a==b==e],[state(d,q,e)])

    def test_report_arcs_and_seam(self):
        self.assertEqual(len(data('reports')),144)
        g=defaultdict(list)
        for r in data('reports'):
            d,e,lo,hi=map(F,(r['delta'],r['epsilon'],r['lower'],r['upper']))
            self.assertTrue(0<=lo<hi<=d)
            self.assertEqual(F(r['sample_q']),(lo+hi)/2)
            self.assertEqual(int(r['includes_zero']),int(hi==d))
            g[d,e].append((lo,hi,r['state']))
        for (d,e),segments in g.items():
            cuts=sorted({F(0),d,*((z+s*e)%d for z,s in product(events(d),(-1,1))),
                         *(x for a,b,k in segments for x in (a,b))})
            for t in probes(cuts):
                q=t%d
                self.assertEqual([k for lo,hi,k in segments if lo<(q or d)<=hi],[state(d,q,e)])
        for d in SPACINGS:
            self.assertTrue({F(0),d/16,d/4,d/2}<={e for x,e in g if x==d})

    def test_raw_grid_contacts(self):
        for d in SPACINGS:
            reports={0,d/2} if d in (F(1,2),F(2,3),F(1)) else set(events(d))-{d}
            for q in reports:
                cuts=sorted({F(0),d/2,*(separation(d,q,z) for z in events(d))})
                for e,mode in product(probes(cuts),HORIZONTAL):
                    k=('pairs',ANY,'position',mode)
                    ns=orders_in(k,state(d,q,e))
                    self.assertEqual({int(orders()[n]['geometry']) for n in ns},
                                     raw_conflicts(d,q,e,mode=='known'))

    def test_narrow(self):
        todo=set(product((F(0),F(1,5),F(2,5),F(3,5)),(F(0),F(1,1000),F(1,20),
                         F(199,1000),F(1,5),F(201,1000),F(2,5))))
        for r in data('narrow'):
            d,q,e=F(r['delta']),F(r['report']),F(r['epsilon'])
            todo.remove((q,e))
            self.assertEqual(d,F(4,5))
            self.assertEqual(state(d,q,e),r['state'])
            hit=1425 in raw_conflicts(d,q,e,True)
            self.assertEqual(int(r['conflict']),int(hit))
            if hit:
                a,b=F(r['z_a']),F(r['z_b'])
                self.assertTrue(0<=a<d and 0<=b<d)
                self.assertLessEqual(max(separation(d,q,a),separation(d,q,b)),e)
                x=marked(d,0)
                for i,z in ((15,a),(0,b)):
                    self.assertEqual(steps(i,23,x,marked(d,z))[0],tuple(ids(r['steps'])))
            else:
                self.assertFalse(r['z_a'] or r['z_b'] or r['steps'])
        self.assertFalse(todo)


class Counts(unittest.TestCase):
    def counts(self,r,ns,prefix=''):
        self.assertEqual(int(r[prefix+'orders']),len(ns))
        self.assertEqual(int(r[prefix+'comparisons']),len({ordered(orders()[n])[:2] for n in ns}))

    def test_same_hidden_orders(self):
        todo=set(conflicts()['none','full'])
        self.assertEqual(len(todo),56)
        previously={int(r['number']):r for r in table('conflicts',413)
                    if r['reference']=='none' and r['readout']=='full'}
        for r in data('orders'):
            n=int(r['number'])
            todo.remove(n)
            a=orders()[n]
            for k in ('geometry','problem','case','width_mm','order','alert','accurate','circulation_link','products'):
                self.assertEqual(r[k],a[k])
            self.assertEqual(tuple(int(r[k]) for k in ('start_a','end_a','start_b','end_b')),directions(a))
            grids=conflicts()['none','full'][n]
            self.assertEqual({x[1]+y[1] for x,y in grids},{r['family']})
            self.assertEqual(sorted({x[0]+y[0] for x,y in grids}),r['x_pairs'].split())
            self.assertEqual(r['scenarios'],previously[n]['scenarios'])
            possible={x[0] for x,y in grids if x[0]==y[0]}
            self.assertEqual(possible,set('ABC') if int(r['known_x']) else set())
        self.assertFalse(todo)

    def test_disjoint_and_covers(self):
        todo=set(product(SCOPES,STATES))
        for r in data('states'):
            key,label=scope(r),r['state']
            todo.remove((key,label))
            hits=orders_in(key,label)
            self.counts(r,hits)
            count=int(r['disjoint'])
            selected=ids(r['matching'])
            self.assertTrue(set(selected)<=hits)
            self.assertEqual(len(selected),count)
            for k in ['alert','accurate']:
                self.assertEqual(len({orders()[n][k] for n in selected}),count)
            left,right=ids(r['cover_alert']),ids(r['cover_accurate'])
            self.assertEqual(len(left)+len(right),count)
            self.assertEqual(len(set(left))+len(set(right)),count)
            by_site=defaultdict(list)
            for n in hits:
                i,j,s=ordered(orders()[n])
                self.assertTrue(i in left or j in right)
                by_site[tag(orders()[n])].append(n)
            self.assertEqual(int(r['maps']),len(by_site))
            self.assertEqual(sum(brute(tuple(sorted(part))) for part in by_site.values()),count)
            self.assertEqual(r['example_order'],str(min(hits)) if hits else '')
        self.assertFalse(todo)

    def test_summary(self):
        todo=set(SCOPES)
        prior={(*tag(r),r['measurement']):r for r in table('summary',413)
               if r['reference']=='none' and r['readout']=='full'}
        for r in data('summary'):
            key=scope(r)
            todo.remove(key)
            p,site,mode,x=key
            ns=eligible(p,site,mode)
            self.counts(r,ns,'eligible_')
            self.assertFalse(orders_in(key,'none'))
            hits=orders_in(key,'both')
            self.counts(r,hits,'full_')
            before=prior[p,site,mode]
            self.assertEqual(int(before['shared_z']),0)
            self.assertEqual(int(before['orders' if x=='hidden' else 'shared_x']),len(hits))
            kinds=[k for k in ['AB','AC'] if orders_in(key,k)]
            self.assertEqual(r['families'].split(),kinds)
            self.assertEqual(r['status'],'no link' if not ns else 'match' if hits else 'separated')
            self.assertEqual(r['uniform_limit'],'' if not ns else '2/3' if hits else '1')
            if hits:
                self.assertEqual((r['uniform_inf'],r['uniform_attained']),('0','0'))
                for d in SPACINGS:
                    if F(2,3)<d<1:
                        q_values={F(0),*events(d)}-{d}
                        first=min((sweep(d,q)[k] for q in q_values for k in kinds),
                                  key=lambda t:(t[0],-t[1]))
                        self.assertEqual(first,(0,0))
                        at_zero=min((sweep(d,0)[k] for k in kinds),key=lambda t:(t[0],-t[1]))
                        self.assertEqual(at_zero,(F(r['zero_slope'])*d+F(r['zero_constant']),int(r['zero_attained'])))
            else:
                for col in ('uniform_inf','uniform_attained','zero_slope','zero_constant','zero_attained'):
                    self.assertFalse(r[col])
        self.assertFalse(todo)

    def test_signed_conflicts(self):
        for x in HORIZONTAL:
            key=('pairs',ANY,'combined',x)
            for label in STATES:
                ns=orders_in(key,label)
                self.assertEqual(ns,{13285,16435,19375} if 'AB' in STATES[label] else set())
                self.assertFalse(orders_in(('original',ANY,'combined',x),label))

    def test_representative_reports(self):
        labels={'AB':(30,20,3),'AC':(26,16,0),'none':(0,0,0),'both':(56,36,3)}
        for key,expected in labels.items():
            totals=[len(orders_in(('pairs',ANY,mode,h),key))
                    for mode,h in [('position','hidden'),('position','known'),('combined','hidden')]]
            self.assertEqual(tuple(totals),expected)
        for d in (F(7,10),F(3,4),F(4,5),F(9,10)):
            t=3*d/2-1
            self.assertEqual(state(d,0,t),'AB')
            self.assertEqual(state(d,0,(t+d/2)/2),'both')
            self.assertEqual(state(d,d-t,F(1,10**12)),'AB')
            self.assertEqual(state(d,t,F(1,10**12)),'AC')


if __name__=='__main__':
    unittest.main()
