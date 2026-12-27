"""R405 independent check from archived endpoints and coordinate corners.

Use no production modules. Build the convex hull after adding every
reference corner. Compare the full feasible regions by their vertices.
Clip each published interval against *every* order to find any unreported
ties, including isolated ones. All lengths below are in 1/(192 D) µm.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from math import gcd
import unittest

from tests.test_ring_coexist_archive import CASES, SITES, tag
from tests.test_ring_contact_archive import MODES, ORDERS, ends, lookup, products, shift
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_movements_archive import polygon, raw, true_reading
from tests.test_ring_order_archive import PROBLEMS, ids, records
from tests.test_ring_registration_archive import event, image, length, read_shifts
from tests.test_ring_reuse_archive import ordered, path
from tests.test_ring_separation_archive import D, R, classes, rebuild


ROOTS = (R,R+1)
ANY = ('all','')
FIELDS = ('problem','case','width_mm','alert','accurate','order','circulation_link')
TRACES = ('first_a','second_a','first_b','second_b')


def data(name):
    return table(name,405)


def half(root):
    return 4*(3*root-2*D)


def turn(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


@cache
def normals(points, shifts):
    """Edges of the hull when h = 2 and g = 1. Positive scaling preserves directions."""
    cloud = sorted({(x+t,y+t) for x,y in points for t in shifts})

    def chain(ordered_points):
        side = []
        for p in ordered_points:
            while len(side) > 1 and turn(side[-2],side[-1],p) <= 0:
                side.pop()
            side.append(p)
        return side[:-1]

    hull = chain(cloud)+chain(reversed(cloud))
    if len(hull) < 3:
        raise ValueError('unexpected line or point image')
    axes = set()
    for (a,b),(c,d) in zip(hull,hull[1:]+hull[:1],strict=True):
        x,y = b-d,c-a
        den = gcd(x,y)*(1 if x > 0 or (x == 0 and y > 0) else -1)
        axes.add((x//den,y//den))
    return tuple((x,y,max(x*u+y*v for u,v in points),2*max((x+y)*t for t in shifts))
                 for x,y in sorted(axes))


@cache
def shape(case, key):
    p = case[0]
    i,j,s = key
    points,_ = polygon(p,path(case,i),path(case,j),s)
    shifts = frozenset(t for t, in image((event(p,key),)))
    gap = tuple(x-s*y for x,y in zip(raw(p,i),raw(p,j),strict=True))
    return gap,normals(points, shifts)


@cache
def inequalities(geometry, root):
    """All rows mean a h + b g ≥ c. Include both nonnegative axes."""
    (x,z,y,w),directions = geometry
    f,v = x*D+z*root,y*D+w*root
    return ((1,0,0),(0,1,0),*((a,b,192*abs(i*f+j*v)) for i,j,a,b in directions))


def sign(v):
    return int(v > 0)-int(v < 0)


def inclusion(left, right):
    """Check every vertex of left is in right, and record all crossing signs."""
    signature = []
    vertices = 0
    for (a,b,c),(u,v,w) in combinations(left,2):
        d = a*v-b*u
        if not d:
            continue
        h,g = (c*v-b*w)*sign(d),(a*w-c*u)*sign(d)
        slacks = [sign(i*h+j*g-k*abs(d)) for i,j,k in left+right]
        signature.extend(slacks)
        if min(slacks[:len(left)]) >= 0:
            if min(slacks) < 0:
                raise ValueError('proposed region and corner hull disagree')
            vertices += 1
    if not vertices:
        raise ValueError('missing finite vertex')
    return signature


@cache
def archive():
    """Use the order inventory only for indexing. Check coverage independently."""
    by_geometry, by_site, by_piece = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in data('orders'):
        by_geometry[int(r['geometry'])].append(r)
        by_site[tag(r)].append(r)
        by_site[r['problem'],ANY].append(r)
    for r in data('ties'):
        by_piece[int(r['piece'])].append(r)
    return by_geometry,by_site,by_piece


def selected(case, mode):
    return [r for r in archive()[1][case] if mode == 'position' or r['circulation_link']]


def pieces(case, mode, given):
    return [r for r in data('pieces') if tag(r)==case and r['measurement']==mode and r['given']==given]


@cache
def geometry(serial):
    return shape(*identity(serial))


def identity(serial):
    r = data('orders')[serial-1]
    return tag(r), ordered(r)


def lower(rows, given, x):
    """For fixed g or h take the exact lower bound on the other variable."""
    best = F(0)
    for a,b,c in rows:
        u,v = (a,b) if given == 'h' else (b,a)
        if v:
            best = max(best,F(c-u*x,v))
        elif u*x < c:
            return None
    if best.denominator != 1:
        raise ValueError('unexpected endpoint denominator')
    return best.numerator


def certificate(rows, given, kind, lo, hi, left, right, slope):
    """Is a match possible anywhere on this part of the proposed graph?

    For an open interval substitute y = left + slope*(x-lo)/4.
    An order either touches throughout or its feasible x set has empty
    intersection with the interval. Returning the same supporting or
    separating indices at both rational endpoints verifies √3 as well.
    """
    edges = [(a,b,c) if given == 'h' else (b,a,c) for a,b,c in rows]
    if kind == 'point':
        for j,(a,b,c) in enumerate(edges):
            if a*lo+b*left < c:
                return False, j
        for j,(a,b,c) in enumerate(edges):
            if b and a*lo+b*left == c:
                return True, j
        raise ValueError('point above minimum')
    if kind == 'tail':
        if given != 'g' or slope or left != right or hi is not None:
            raise ValueError('invalid infinite interval')
        for j,(a,b,c) in enumerate(edges):
            if not a and b*left < c:
                return False,j
        for j,(a,b,c) in enumerate(edges):
            if a*lo+b*left < c:
                raise ValueError('lost event in tail')
        return True,next(j for j,(a,b,c) in enumerate(edges) if not a and b*left==c)
    if kind != 'open' or 4*(right-left) != slope*(hi-lo) or lo >= hi:
        raise ValueError('invalid line segment')
    low, high = (lo,-1), (hi,-1)
    support = None
    for j,(a,b,c) in enumerate(edges):
        at_l,at_r = a*lo+b*left-c, a*hi+b*right-c
        if max(at_l,at_r) <= 0 and min(at_l,at_r) < 0:
            return False,j
        if at_l == at_r == 0 and b:
            support = j
        if min(at_l,at_r) < 0:
            # A strict interior crossing. Clip in the actual x coordinate.
            cut = F(4*c-b*(4*left-slope*lo), 4*a+slope*b)
            if at_l < 0:
                low = max(low,(cut,j))
            else:
                high = min(high,(cut,j))
    if low[0] > high[0]:
        return False,(low[1],high[1])
    if low[0] != lo or high[0] != hi or support is None:
        raise ValueError('unreported interior winner, tie or crossing')
    return True,support


class Check(unittest.TestCase):
    def lengths(self,r,names):
        for name in names:
            vals = [r[name+s] for s in ('_x','_z','_den','_um')]
            if not vals[2]:
                self.assertEqual(vals,['']*4)
                continue
            x,z,d = map(int,vals[:3])
            self.assertTrue(d > 0 and 192%d == 0 and gcd(x,z,d) == 1)
            self.assertRegex(vals[3],r'^-?\d+\.\d{9}$')
            for root in ROOTS:
                self.assertEqual(round(F(x*D+z*root,d*D)*10**9),F(vals[3])*10**9)

    def compare(self,r):
        n = int(r['number'])
        entry = data('orders')[n-1]
        for name in ('number','geometry',*FIELDS):
            self.assertEqual(r[name],entry[name])
        self.assertEqual(tuple(int(r[name]) for name in TRACES),
                         event(r['problem'],ordered(r))[:4])
        return n


class Inputs(Check):
    def test_binding_and_square_root(self):
        folder = DOCS/'r405'
        for name,digest in [('PLAN.md','bf1667741532f09ceb34c040dc41d80538615df7194a80f49a21f409dffb21b6'),
                            ('inputs.sha256','4b9fc868181bab80a9d445b5aed33684463e2543e4c6b87907cdb317b3b94aa8')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(),digest)
        lines = [s.split() for s in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(lines),len({path for _,path in lines})),(719,719))
        for digest,path in lines:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(),digest)
        self.assertTrue(R*R < 3*D*D < (R+1)**2)

    def test_all_orders_and_signs(self):
        rows = data('orders')
        self.assertEqual(len(rows),31230)
        for n,(r,old) in enumerate(zip(rows,table('orders',404),strict=True),1):
            self.assertEqual(int(r['number']),n)
            self.assertEqual(r['geometry'],old['witness'])
            self.assertEqual([r[k] for k in FIELDS],[old[k] for k in FIELDS])
        for case in CASES:
            p = case[0]
            links = rebuild(case)[1]
            used = archive()[1][case]
            allowed = (1,-1) if p=='pairs' else (1,)
            todo = set(product(*classes(case),allowed))
            flows = dict(products(case,'combined'))
            for r in used:
                i,j,s = ordered(r)
                todo.remove((i,j,s))
                k = lookup(case)[i,j] if links.get((i,j)) == s else ''
                self.assertEqual(r['circulation_link'],str(k))
                if k:
                    possible = ['/'.join(pair) for pair,f in flows.items()
                                if f[i] == tuple(s*v for v in f[j])]
                    self.assertTrue(possible)
                    self.assertEqual(r['products'].split(),possible)
                else:
                    self.assertFalse(r['products'])
            self.assertFalse(todo)
        for p,sizes in [('pairs',(146,1023,1831,377)),('original',(100,138,12,49))]:
            pool = archive()[1][p,ANY]
            a,b = [{int(r[k]) for r in pool} for k in ('alert','accurate')]
            self.assertEqual((len(a),len(b),len(set(records(p))-a-b),
                              sum(bool(r['circulation_link']) for r in pool)),sizes)
        self.assertEqual({i for i,r in records('original').items() if r['group']=='open'}, {7,19})

    def test_all_polygons_and_limits(self):
        self.assertEqual(len(data('bounds')),3290)
        self.assertEqual(set(archive()[0]),set(range(1,3291)))
        for n,r in enumerate(data('bounds'),1):
            self.assertEqual(n,int(r['geometry']))
            self.lengths(r,('spacing','two','four','first_g','zero_h','half_h'))
            group = archive()[0][n]
            shapes = {geometry(int(x['number'])) for x in group}
            geom, = shapes
            self.assertEqual({(x['problem'],x['order'],*event(x['problem'],ordered(x))[:4])
                              for x in group}, {(r['problem'],r['order'],*(int(r[k]) for k in TRACES))})
            case = tag(group[0])
            i,j,s = key = ordered(group[0])
            u,v = path(case,i),path(case,j)
            points,_ = polygon(case[0],u,v,s)
            self.assertEqual([int(r[k]) for k in ('facing_weight','far_weight','weight')],
                             [max(x for x,y in points),max(y for x,y in points),
                              max(t for t, in image((event(case[0],key),)))])
            def center(t):
                return int(t[2]==0)-int(t[0]==0),int(t[3]==5)-int(t[1]==5)
            f,b = (x-s*y for x,y in zip(center(u),center(v),strict=True))
            self.assertEqual(int(r['center']), f if case[0]=='original' and b else 0)
            traces = []
            for root in ROOTS:
                rows = inequalities(geom,root)
                h,u2,u4 = (length(r,k,root) for k in ('spacing','two','four'))
                proposal = ((1,0,h),(1,2,u2),(1,4,u4),(0,1,0))
                (x,z,y,w),norms = geom
                traces.append(([sign(a*(x*D+z*root)+b*(y*D+w*root)) for a,b,_,_ in norms],
                               inclusion(rows,proposal),inclusion(proposal,rows)))
                self.assertEqual(h, max(F(c,a) for a,b,c in rows if not b))
                self.assertEqual(length(r,'first_g',root),lower(rows,'h',h))
                self.assertEqual(length(r,'zero_h',root),lower(rows,'g',0))
                self.assertEqual(length(r,'half_h',root),lower(rows,'g',half(root)))
            self.assertEqual(*traces)


SCOPES = tuple(product(PROBLEMS, (*SITES,ANY)))


@cache
def by_shape(case, mode):
    result = defaultdict(list)
    for row in selected(case,mode):
        n = int(row['number'])
        result[geometry(n)].append(n)
    return result


@cache
def limits(case, mode, root):
    pool = by_shape(case,mode)
    if not pool:
        return None,None,None,None,set()
    rows = {g:inequalities(g,root) for g in pool}
    h = min(max(F(c,a) for a,b,c in r if not b) for r in rows.values())
    g = min(y for r in rows.values() if (y := lower(r,'h',h)) is not None)
    zero = min(lower(r,'g',0) for r in rows.values())
    costs = {key:lower(r,'g',half(root)) for key,r in rows.items()}
    at_half = min(costs.values())
    matches = {n for key,items in pool.items() if costs[key]==at_half for n in items}
    return h,g,zero,at_half,matches


def params(r,root):
    return (*(length(r,k,root) for k in ('lo','hi','left','right')),
            int(r['slope_times_four']) if r['slope_times_four'] else None)


class Coverage(Check):
    def test_summary_and_missing_links(self):
        todo = set(product(SCOPES,MODES))
        for r in data('summary'):
            case,mode = tag(r),r['measurement']
            todo.remove((case,mode))
            group = archive()[1][case]
            self.assertEqual(int(r['compared']),len({ordered(v)[:2] for v in group}))
            self.assertEqual(int(r['orders']),len(group))
            self.assertEqual(int(r['eligible']),len(selected(case,mode)))
            bounds = {tuple(length(data('bounds')[int(row['geometry'])-1],key)
                            for key in ('spacing','two','four')) for row in selected(case,mode)}
            self.assertEqual(int(r['bounds']),len(bounds))
            self.assertEqual(bool(bounds), mode!='combined' or case[1][0]!='upper')
            names = ('first_h','first_g','zero_h','half_h')
            self.lengths(r,names)
            for root in ROOTS:
                *expected,ties = limits(case, mode, root)
                self.assertEqual([length(r,k,root) for k in names], expected)
                self.assertEqual(int(r['half_orders']), len(ties))
            for given in ('h','g'):
                self.assertEqual(int(r[given+'_pieces']), len(pieces(case,mode,given)))
        self.assertFalse(todo)

    def test_contiguous_intervals_and_both_limits(self):
        seen = []
        for case,mode in product(SCOPES,MODES):
            for given in ('h','g'):
                parts = pieces(case,mode,given)
                seen.extend(int(r['piece']) for r in parts)
                if not selected(case,mode):
                    self.assertFalse(parts)
                    continue
                for root in ROOTS:
                    h,g,zero,_,_ = limits(case,mode,root)
                    start = params(parts[0],root)
                    self.assertEqual(start[:4],(h,h,g,g) if given=='h' else (0,0,zero,zero))
                    if given == 'g':
                        tail = params(parts[-1],root)
                        self.assertEqual(parts[-1]['kind'],'tail')
                        self.assertEqual(tail,(params(parts[-2],root)[0],None,h,h,0))
                        self.assertEqual({v['number'] for v in archive()[2][int(parts[-2]['piece'])]},
                                         {v['number'] for v in archive()[2][int(parts[-1]['piece'])]})
                    else:
                        self.assertEqual(params(parts[-1],root)[:4],(zero,zero,0,0))
                    finite = parts[:-1] if given=='g' else parts
                    self.assertEqual(len(finite)%2,1)
                    for j,p in enumerate(finite):
                        x,y,l,r,s = params(p,root)
                        if not j%2:
                            self.assertEqual((p['kind'],x,l,s),('point',y,r,None))
                            continue
                        left,right = params(parts[j-1],root),params(parts[j+1],root)
                        self.assertEqual((p['kind'],x,y,l),('open',left[0],right[0],left[2]))
                        self.assertLess(x,y)
                        self.assertGreaterEqual(r,right[2])
                        self.assertGreaterEqual(l,r)
                        if given=='g':
                            self.assertEqual(r,right[2])
                        self.assertIn(s, (0,-2,-1) if given=='h' else (0,-8,-16))
        self.assertEqual(sorted(seen), list(range(1,len(data('pieces'))+1)))

    def test_every_order_over_every_interval_and_point(self):
        # Membership, optimality, and exclusion use the independent hull.
        self.assertEqual(set(archive()[2]),set(range(1,len(data('pieces'))+1)))
        for n,row in enumerate(data('pieces'),1):
            self.assertEqual(n,int(row['piece']))
            self.lengths(row,('lo','hi','left','right'))
            case,mode = tag(row),row['measurement']
            allowed = set()
            for geom,serials in by_shape(case,mode).items():
                results = [certificate(inequalities(geom,root),row['given'],row['kind'],
                                       *params(row,root)) for root in ROOTS]
                self.assertEqual(*results)
                if results[0][0]:
                    allowed.update(serials)
            ties = archive()[2][n]
            self.assertTrue(ties)
            self.assertEqual([self.compare(r) for r in ties],sorted(allowed))
            self.assertEqual(int(row['maps']),len({tag(r) for r in ties}))
            self.assertEqual(int(row['comparisons']), len({ordered(r)[:2] for r in ties}))
            self.assertEqual(int(row['orders']),len(allowed))

    def test_order_status_and_exclusions(self):
        seen = defaultdict(set)
        for r in data('pieces'):
            for t in archive()[2][int(r['piece'])]:
                scope = 'all' if r['case']=='all' else 'map'
                seen[t['number'],scope,r['measurement']].add(r['given'])
        for r in data('orders'):
            for scope,mode in product(('map','all'),MODES):
                axes = ''.join(sorted(seen.pop((r['number'],scope,mode),set())))
                if mode=='combined' and not r['circulation_link']:
                    self.assertFalse(axes)
                    axes = 'excluded'
                self.assertEqual(r[scope+'_'+mode],axes or 'above')
        self.assertFalse(seen)

    def test_first_at_half_on_each_map_and_anywhere(self):
        left = {(c,m,n) for c,m in product(SCOPES,MODES) for n in limits(c,m,R)[4]}
        self.assertEqual(left,{(c,m,n) for c,m in product(SCOPES,MODES) for n in limits(c,m,R+1)[4]})
        for r in data('half'):
            n = self.compare(r)
            case = (r['problem'],ANY) if r['scope']=='all' else tag(r)
            self.assertEqual(r['scope'],case[1][0])
            left.remove((case,r['measurement'],n))
            self.lengths(r,('h','g','coordinate','need'))
            for root in ROOTS:
                h = limits(case,r['measurement'],root)[3]
                self.assertEqual(length(r,'g',root), half(root))
                self.assertEqual(length(r,'h',root), h)
                self.assertEqual(2*length(r,'coordinate',root), h)
                need = lower(inequalities(geometry(n),root),'h',h)
                self.assertEqual(length(r,'need',root), need)
                self.assertLessEqual(need,half(root))
        self.assertFalse(left)

    def test_recover_first_orders_from_earlier_tables(self):
        for case,mode in product(CASES,MODES):
            graph = pieces(case,mode,'h')
            def ids_at(index):
                return {ordered(t) for t in archive()[2][int(graph[index]['piece'])]} if graph else set()
            def old(stage):
                return {ordered(r) for r in table('contacts',stage) if tag(r)==case and
                        r['measurement']==mode and r.get('first','1')=='1'}
            self.assertEqual(ids_at(0),old(404))
            self.assertEqual(ids_at(-1),old(403))
            inverse = pieces(case,mode,'g')
            last = {ordered(t) for t in archive()[2][int(inverse[-1]['piece'])]} if inverse else set()
            self.assertEqual(last,old(402))


def read(case, i, root, errors, shifts):
    f,b = true_reading(case,i,root,4,errors)
    d = shift(case[0],i,shifts)
    return f+d,b+d


class Assignments(Check):
    def test_witness_references_and_endpoints(self):
        used = set()

        def check(r,key,h,g):
            m = int(r[key])
            w = data('witnesses')[m-1]
            self.assertEqual((int(w['witness']),w['geometry']),(m,r['geometry']))
            self.assertEqual((length(w,'h'),length(w,'g')),(h,g))
            used.add(m)

        for r in data('bounds'):
            check(r,'half_witness',length(r,'half_h'),half(R))
        for r in data('half'):
            check(r,'witness',length(r,'h'),length(r,'g'))
        for r in data('ties'):
            part = data('pieces')[int(r['piece'])-1]
            x,y,l,t,_ = params(part,R)
            if y is None:
                y = x
            for key,a,b in [('left_witness',x,l),('right_witness',y,t)]:
                check(r,key,*( (a,b) if part['given']=='h' else (b,a) ))
        self.assertEqual(used,set(range(1,len(data('witnesses'))+1)))

    def test_all_assignments_and_reuse(self):
        unique = set()
        for n,r in enumerate(data('witnesses'),1):
            self.assertEqual(n,int(r['witness']))
            k = int(r['geometry'])
            unique.add((k,length(r,'h'),length(r,'g')))
            self.lengths(r,('h','g','facing','far'))
            self.assertEqual(r['errors_den'],'192')
            case = tag(archive()[0][k][0])
            i,j,s = ordered(archive()[0][k][0])
            for root in ROOTS:
                h,g = length(r,'h',root),length(r,'g',root)
                errors = [x*D+z*root for x,z in zip(ids(r['errors_x']),ids(r['errors_z']),strict=True)]
                self.assertEqual(len(errors),10)
                self.assertLessEqual(2*max(map(abs,errors)),h)
                if case[0]=='original':
                    self.assertEqual(errors[0],errors[5])
                a = read_shifts(r,root)
                need = lower(inequalities(geometry(int(archive()[0][k][0]['number'])),root),'h',h)
                self.assertLessEqual(need,g)
                self.assertEqual(max(map(abs,a.values()),default=0),need)
                self.assertEqual(max([0,*a.values()])-min([0,*a.values()]),2*need)
                common = length(r,'facing',root),length(r,'far',root)
                translated = {t:a.get(t,0)+31*D for t in range(25)}
                for idx,factor in ((i,1),(j,s)):
                    value = tuple(factor*x for x in common)
                    self.assertEqual(read(case,idx,root,errors,a),value)
                    self.assertEqual(read(case,idx,root,errors,translated),value)
                    f,b = read(case,idx,root,errors,{})
                    self.assertEqual(f-b,value[0]-value[1])
        self.assertEqual(len(unique),len(data('witnesses')))


class Examples(Check):
    def test_only_three_candidates_below_half_a_micrometre(self):
        pool = selected(('pairs',ANY),'combined')
        self.assertEqual(len(pool),377)
        by_h = defaultdict(list)
        for row in pool:
            by_h[length(data('bounds')[int(row['geometry'])-1],'spacing')].append(row)
        first,second,third = sorted(by_h)[:3]
        self.assertEqual((first,second,third),(64*D,96*D,64*R))
        self.assertEqual([len(by_h[h]) for h in (first,second,third)],[3,3,2])
        for x,case,ends_ in [(first,'narrow',(17,21,0,23,1)),(second,'wide',(13,17,12,23,-1)),
                             (third,'narrow',(4,23,18,20,1))]:
            self.assertEqual({(r['case'],event('pairs',ordered(r))) for r in by_h[x]}, {(case,ends_)})
        self.assertEqual({r['width_mm'] for r in by_h[third]},{'0.0','0.1875'})

    def test_both_examples_with_numerical_families(self):
        point = {(r['case'],int(r['index'])):r for r in table('assignments',387)
                 if r['width_mm']=='0.0' and r['model']=='paired'}
        for name,ids_,family,flow,slowing,common in [
            ('wide',(2338,2333,-1),('2','1'),(-308867739,-704674366),
             (8298,8121,8321,8211),(-96*R,96*(D+R))),
            ('narrow',(1476,1223,1),('1','1'),(-636770025,-210223401),
             (8115,8292,8203,8315),(144*R,-96*D-48*R))]:
            case = 'pairs',(name,'0.0')
            row, = [r for r in data('half') if r['scope']==name and tag(r)==case
                    and r['measurement']=='combined']
            i,j,s = ordered(row)
            self.assertEqual((i,j,s),ids_)
            a,b,c,d,_ = event('pairs',ids_)
            directed = (a,b,c,d) if s==1 else (a,b,d,c)
            self.assertEqual(tuple(round(F(point[name,t]['slowing'])*1000) for t in directed),slowing)
            values = dict(products(case,'combined'))[family]
            self.assertEqual(values[i],tuple(s*v for v in values[j]))
            self.assertEqual(tuple(round(t*10**12) for t in values[i]),flow)
            w = data('witnesses')[int(row['witness'])-1]
            self.assertEqual((length(w,'facing'),length(w,'far')),common)
            if name=='wide':
                self.assertEqual(ids(w['errors_x']),[0,0,-48,48,48,0,0,0,0,0])
                self.assertFalse(any(ids(w['errors_z'])))
                self.assertFalse(w['tracings'])
            else:
                self.assertEqual(read_shifts(w,R),{0:-half(R),17:half(R),21:-half(R),23:half(R)})

    def test_plateau_switch_and_floor_in_figure(self):
        for site in (*SITES,ANY):
            case = 'pairs',site
            p = [r for r in pieces(case,'combined','g') if r['kind']=='point']
            actual = [(length(r,'lo'),length(r,'left'),int(r['orders'])) for r in p]
            name,width = site
            if name=='all':
                expected = [(0,96*D,3),(24*(R-D),96*D,6),(8*(3*R-2*D),64*D,3)]
            elif name=='narrow':
                expected = [(0,48*(2*R-D),1),(12*D,48*(2*R-D),2),(8*(3*R-2*D),64*D,1)]
            elif name=='wide':
                expected = [(0,96*D,1)]
            elif name=='lower':
                expected = [(0,96*R,1 if width=='0.0' else 3)]
            else:
                expected = []
            self.assertEqual(actual,expected)
        self.assertTrue(12*D < half(R) < 24*(R-D))
        self.assertEqual(limits(('pairs',('narrow','0.0')),'combined',R)[3],16*(2*D+3*R))

    def test_known_original_jumps_and_extra_ties(self):
        for mode,want in [('position',[(0,58),(48*D,77),(24*(2*R-D),19),(72*D,38),
                                       (24*(D+2*R),76),(24*(3*D+R),19),(24*(D+3*R),38)]),
                          ('combined',[(0,9),(48*D,12),(24*(D+2*R),3)])]:
            g = pieces(('original',ANY),mode,'g')
            self.assertEqual([(length(p,'lo'),int(p['orders'])) for p in g if p['kind']=='point'],want)
        h = pieces(('original',ANY),'position','h')
        self.assertEqual([length(r,'left') for r in h if r['kind']=='point'],
                         [24*(3*D+R),24*(2*R-D),0])
        self.assertEqual([length(r,'right') for r in h if r['kind']=='open'],[24*(D+2*R),48*D])
