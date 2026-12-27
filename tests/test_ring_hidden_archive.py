"""R413. Independently index observations by retained fields on every alignment.

Only standard library and earlier archive readers. Project absolute positions
using both ends of the earlier rational enclosure of √3 before differencing.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
import unittest

from tests.test_ring_anchors_archive import alternatives, ref_value, report
from tests.test_ring_arrows_archive import eligible, grouped, sign
from tests.test_ring_clearance_archive import CUTS, directions, raw
from tests.test_ring_coexist_archive import CASES, SITES, tag
from tests.test_ring_components_archive import ANY, events, gaps, orders, probes
from tests.test_ring_contact_archive import MODES, ends
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_order_archive import PROBLEMS, ids
from tests.test_ring_reuse_archive import ordered
from tests.test_ring_separation_archive import D, R, classes, coordinates
from tests.test_ring_vertical_archive import indexed

STEP = F(4,5)
PHASES = {'A':F(0), 'B':F(1,2), 'C':F(3,10)}
GRIDS = tuple(x+z for x,z in product(PHASES, repeat=2))
REFS = ('none','lower','upper','equal','span')
FIELDS = ('answer','maximum','vertical','full','projected')
SCOPES = tuple(product(PROBLEMS, (*SITES,ANY), MODES, REFS, FIELDS))


@cache
def data(name):
    return table(name,413)


def scope(r):
    return *tag(r), r['measurement'], r['reference'], r['readout']


@cache
def indices(d,z):
    if d >= F(1,24):
        return raw(d,z)
    result = []
    for s in (-1,0,1):
        j = (s-z)//d
        result.append(min((j,j+1),key=lambda n:(abs(s-z-n*d),-n)))
    return tuple(result)


@cache
def shifts(d):
    return {gaps(indices(d,z)):indices(d,z) for z in probes(events(d)) if z < d}


@cache
def steps(i,j,x,z):
    """Signed counts from absolute marked positions, plus two direct projections."""
    first, last = [coordinates()[SITES[0], str(n)] for n in (i,j)]
    axes = (x,z,x,z)
    p,q = [tuple(a[t+1] for a,t in zip(axes,v,strict=True)) for v in (first,last)]
    signed = tuple(b-a for a,b in zip(p,q,strict=True))
    proj = tuple((q[t]*D + q[t+1]*root)-(p[t]*D+p[t+1]*root)
                 for root,t in product((R,R+1),(0,2)))
    return signed,proj


@cache
def movement(i,j,grid):
    return steps(i,j,*(raw(STEP,PHASES[c]) for c in grid))


@cache
def observation(p,i,j,g,ref):
    v, proj = movement(i,j,g)
    n = max(abs(v[1]),abs(v[3]))
    value = ref_value(ref,gaps(raw(STEP,PHASES[g[1]])))
    meanings = {length for pat,length in alternatives(STEP)[p,ref,value,n]}
    return (tuple(map(sign,v)),value), (report(meanings,'three'),n,v[1::2],v,proj)


@cache
def conflicts():
    """Index every accurate record under its own grid, including both pair orders."""
    result = defaultdict(lambda:defaultdict(set))
    for case in CASES:
        p,site = case
        alert,accurate = classes(case)
        for ref in REFS:
            book = defaultdict(list)
            for j,s,g in product(accurate,(1,-1) if p=='pairs' else (1,), GRIDS):
                pair = ends(p,j)
                key,words = observation(p,*(pair if s==1 else pair[::-1]),g,ref)
                for field,word in zip(FIELDS,words,strict=True):
                    book[key,field,word].append((j,s,g))
            for i,g in product(alert,GRIDS):
                key,words = observation(p,*ends(p,i),g,ref)
                for field,word in zip(FIELDS,words,strict=True):
                    for j,s,h in book[key,field,word]:
                        result[ref,field][indexed()[case][i,j,s]].add((g,h))
    return result


def valid(key):
    p,site,mode,ref,field = key
    return set(conflicts()[ref,field]) & eligible(p,site,mode)


@cache
def geometry():
    return {int(orders()[n]['geometry']):directions(orders()[n])
            for c in CASES for n in grouped()[c,15]}


def compare_at(d, pair):
    """Direct Cartesian comparison at each control spacing, without the inverse table."""
    axes = tuple(shifts(d).values())
    i,j,k,l = pair
    values = Counter()
    for x,z,u,w in product(axes,repeat=4):
        a,fa = steps(i,j,x,z)
        b,fb = steps(k,l,u,w)
        if tuple(map(sign,a)) != tuple(map(sign,b)):
            continue
        m,n = (max(abs(v[1]),abs(v[3])) for v in (a,b))
        values['maximum'] += int(m==n)
        values['vertical'] += int(a[1::2] == b[1::2])
        values['full'] += int(a==b)
        values['projected'] += int(fa==fb)
        def flag(t):
            if F(2,3)<d<1 and t==2:
                return 'uncertain'
            return 'yes' if 2*d*t>3 else 'no'
        values['answer'] += int(flag(m)==flag(n))
    return values


class Inputs(unittest.TestCase):
    def test_manifest(self):
        folder = DOCS/'r413'
        for name,digest in [('PLAN.md','fdb4c3a59f3befd5895a6226cb5e25510616662de4e5252039f81cf729e02281'),
                            ('inputs.sha256','bd0186985409027df268648197f5a090293f711210a752fb3e24525c29cea6ed')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(),digest)
        rows = [s.split() for s in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows),len({p for h,p in rows})),(888,888))
        for h,p in rows:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(),h)

    def test_all_grids(self):
        self.assertEqual(len(data('grids')),9)
        self.assertEqual({r['grid'] for r in data('grids')},set(GRIDS))
        for r in data('grids'):
            self.assertEqual(F(r['delta']),STEP)
            for t,letter in zip(('x','z'),r['grid'],strict=True):
                z=F(r[t+'_phase'])
                self.assertEqual(z,PHASES[letter])
                pat=gaps(raw(STEP,z))
                self.assertEqual(pat,(int(r[t+'_minus']),int(r[t+'_plus'])))
                lo,hi = F(r[t+'_lower']), F(r[t+'_upper'])
                for phi in probes(sorted({*events(STEP),lo%STEP,hi%STEP})):
                    if phi != STEP:
                        self.assertEqual(any(lo < phi+j <= hi for j in (-STEP,0,STEP)),
                                         gaps(raw(STEP,phi))==pat)

    def test_ties_and_arbitrary_small_steps(self):
        for d in [*probes(CUTS), F(3,10**45), F(1,10**30)]:
            for phi in probes(events(d)):
                if phi==d:
                    continue
                m = indices(d,phi)
                self.assertTrue(m[0]<m[1]<m[2])
                if F(2,3)<d<1:
                    letter = 'A' if phi<=3*d/2-1 or phi>1-d/2 else 'B' if phi>d/2 else 'C'
                    self.assertEqual(gaps(m),gaps(raw(STEP,PHASES[letter])))
            if not F(2,3)<d<1:
                self.assertLess(max(max(q) for q in shifts(d)),min(sum(q) for q in shifts(d)))

    def test_cases(self):
        self.assertEqual(len(orders()),31230)
        self.assertEqual(len(geometry()),7)
        for site,i in product(SITES,range(25)):
            self.assertEqual(coordinates()[site,str(i)],coordinates()[SITES[0],str(i)])
        for case in CASES:
            self.assertEqual(set(indexed()[case].values()),grouped()[case,0])
            for n in grouped()[case,15]:
                r = orders()[n]
                self.assertEqual(directions(r),geometry()[int(r['geometry'])])
                self.assertEqual(r['problem'],'pairs')
        self.assertEqual(sum(len(grouped()[c,15]) for c in CASES),66)

    def test_every_scenario(self):
        todo = set(product(geometry(),GRIDS,GRIDS))
        for n,r in enumerate(data('scenarios'),1):
            self.assertEqual(n,int(r['scenario']))
            t,g,h = int(r['geometry']),r['grid_a'],r['grid_b']
            todo.remove((t,g,h))
            i,j,k,l = geometry()[t]
            self.assertEqual(tuple(int(r[s]) for s in ('start_a','end_a','start_b','end_b')),(i,j,k,l))
            self.assertEqual(tuple(ids(r['steps_a'])),movement(i,j,g)[0])
            self.assertEqual(tuple(ids(r['steps_b'])),movement(k,l,h)[0])
            for ref in REFS:
                a,va = observation('pairs',i,j,g,ref)
                b,vb = observation('pairs',k,l,h,ref)
                keep = [field for field,v,w in zip(FIELDS,va,vb,strict=True) if a==b and v==w]
                self.assertEqual(r[ref].split(),keep)
                if g==h:
                    self.assertFalse(keep)
        self.assertFalse(todo)

    def test_every_spacing_control(self):
        eps = F(1,10**18)
        todo = set(product((F(3,10**20),F(1,24),F(1,2),F(2,3),F(2,3)+eps,
                            F(7,10),F(3,4),STEP,1-eps,F(1)),geometry()))
        for r in data('controls'):
            d,t = F(r['delta']),int(r['geometry'])
            todo.remove((d,t))
            self.assertEqual(int(r['grid_pairs']),len(shifts(d))**4)
            self.assertEqual(int(r['shared']),len(shifts(d))**2)
            counts = compare_at(d,geometry()[t])
            self.assertEqual([int(r[k]) for k in FIELDS],[counts[k] for k in FIELDS])
        self.assertFalse(todo)


@cache
def brute(ns):
    """Each map is small enough to try every subset of the conflicts."""
    for n in range(len(ns),-1,-1):
        for subset in combinations(ns,n):
            if all(len({orders()[v][k] for v in subset})==n for k in ('alert','accurate')):
                return n


class Conflicts(unittest.TestCase):
    def counts(self,r,ns,prefix=''):
        self.assertEqual(int(r[prefix+'orders']),len(ns))
        self.assertEqual(int(r[prefix+'comparisons']),len({ordered(orders()[n])[:2] for n in ns}))

    def certificates(self,r,ns):
        n=int(r['disjoint'])
        chosen=ids(r['matching'])
        self.assertTrue(set(chosen)<=ns)
        self.assertEqual(len(chosen),n)
        for k in ('alert','accurate'):
            self.assertEqual(len({orders()[v][k] for v in chosen}),n)
        left,right=ids(r['cover_alert']),ids(r['cover_accurate'])
        self.assertEqual(len(set(left))+len(set(right)),n)
        self.assertEqual(len(left)+len(right),n)
        by_map=defaultdict(list)
        for v in ns:
            i,j,s=ordered(orders()[v])
            self.assertTrue(i in left or j in right)
            by_map[tag(orders()[v])].append(v)
        self.assertEqual(n,sum(brute(tuple(sorted(part))) for part in by_map.values()))
        self.assertEqual(r['example_order'],str(min(ns)) if ns else '')

    def test_all_grouped_matches(self):
        todo={(n,ref,field) for (ref,field),book in conflicts().items() for n in book}
        archive={int(r['scenario']):r for r in data('scenarios')}
        self.assertEqual(len(todo),692)
        for r in data('conflicts'):
            n,ref,field=int(r['number']),r['reference'],r['readout']
            todo.remove((n,ref,field))
            old=orders()[n]
            for k in ('geometry','case','problem','width_mm','alert','accurate','order','circulation_link','products'):
                self.assertEqual(old[k], r[k])
            witnesses=[archive[j] for j in ids(r['scenarios'])]
            self.assertTrue(all(u['geometry']==r['geometry'] and field in u[ref].split() for u in witnesses))
            pairs={(u['grid_a'],u['grid_b']) for u in witnesses}
            self.assertEqual(pairs, conflicts()[ref,field][n])
            self.assertEqual(int(r['grids']),len(pairs))
            self.assertEqual(len(witnesses),len(pairs))
            self.assertEqual(r['x_pairs'].split(), sorted({a[0]+b[0] for a,b in pairs}))
            self.assertEqual(r['z_pairs'].split(), sorted({a[1]+b[1] for a,b in pairs}))
        self.assertFalse(todo)

    def test_every_summary(self):
        todo=set(SCOPES)
        for r in data('summary'):
            key=scope(r)
            todo.remove(key)
            p,site,mode,ref,field=key
            available=eligible(p,site,mode)
            self.counts(r,available,'eligible_')
            maps=SITES if site==ANY else (site,)
            signs={n for m in maps for n in grouped()[(p,m),15]} & available
            self.counts(r,signs,'signs_')
            hits=valid(key)
            self.assertTrue(hits<=signs)
            self.counts(r,hits)
            self.certificates(r,hits)
            self.assertEqual(int(r['maps']),len({tag(orders()[v]) for v in hits}))
            for k in ('alert','accurate'):
                self.assertEqual(int(r['alerts' if k=='alert' else k]),len({orders()[v][k] for v in hits}))
            for col,test in [('shared',lambda a,b:a==b), ('shared_x',lambda a,b:a[0]==b[0]),
                             ('shared_z',lambda a,b:a[1]==b[1]), ('zero_a',lambda a,b:a=='AA'),
                             ('zero_b',lambda a,b:b=='AA')]:
                self.assertEqual(int(r[col]),sum(any(test(a,b) for a,b in conflicts()[ref,field][n])
                                                 for n in hits))
            self.assertEqual(r['limit'],'' if not available else '2/3' if hits else '1')
            self.assertEqual(r['status'],'no link' if not available else 'match' if hits else 'separated')
        self.assertFalse(todo)

    def test_z_restrictions(self):
        todo=set(product(MODES,REFS,FIELDS,PHASES,PHASES))
        for r in data('offsets'):
            mode,ref,field,a,b=(r[k] for k in ('measurement','reference','readout','z_a','z_b'))
            todo.remove((mode,ref,field,a,b))
            pool=valid(('pairs',ANY,mode,ref,field))
            ns={n for n in pool if any(g[1]==a and h[1]==b for g,h in conflicts()[ref,field][n])}
            self.counts(r,ns)
            self.certificates(r,ns)
        self.assertFalse(todo)

    def test_reference_and_readout_inclusions(self):
        for ref in REFS:
            by_field=[conflicts()[ref,k] for k in FIELDS]
            self.assertEqual(by_field[0],by_field[1])
            self.assertEqual(by_field[3],by_field[4])
            for broad,narrow in [(by_field[1],by_field[2]),(by_field[2],by_field[3])]:
                self.assertTrue(set(narrow)<=set(broad))
                for n,grids in narrow.items():
                    self.assertTrue(grids<=broad[n])
            if ref in ('span','equal'):
                self.assertTrue(all(not m for m in by_field))

    def test_narrow_explanations(self):
        todo=set(product(PHASES,repeat=2))
        signed=eligible('pairs',ANY,'combined')
        self.assertEqual(set(conflicts()['none','full']) & signed,{13285,16435,19375})
        for r in data('narrow'):
            v=data('scenarios')[int(r['scenario'])-1]
            self.assertEqual(int(v['geometry']),1425)
            a,b=v['grid_a'],v['grid_b']
            self.assertEqual((a[0],b[0]),('A','A'))
            todo.remove((a[1],b[1]))
            self.assertEqual((F(r['delta']),F(r['z_a']),F(r['z_b'])),(STEP,PHASES[a[1]],PHASES[b[1]]))
            for k in ('steps_a','steps_b'):
                self.assertEqual(r[k],v[k])
            pa,pb=[gaps(raw(STEP,PHASES[g[1]])) for g in (a,b)]
            self.assertEqual(r['same_reference'].split(),[k for k in REFS if ref_value(k,pa)==ref_value(k,pb)])
            for field in ('maximum','full','projected'):
                self.assertEqual(int(r['same_'+field]),int((a,b) in conflicts()['none',field][13285]))
        self.assertFalse(todo)

    def test_horizontal_alignment_changes_which_explanations_work(self):
        full=conflicts()['none','full']
        self.assertEqual(len(full),56)
        need_xy={n for n,pairs in full.items() if not any(g[0]==h[0] for g,h in pairs)}
        self.assertEqual(len(need_xy),20)
        self.assertEqual({directions(orders()[n]) for n in need_xy},{(9,13,0,13),(17,21,0,21)})
        self.assertEqual({len(full[n]) for n in need_xy},{1})
        self.assertEqual({len(full[n]) for n in set(full)-need_xy},{9})


if __name__ == '__main__':
    unittest.main()
