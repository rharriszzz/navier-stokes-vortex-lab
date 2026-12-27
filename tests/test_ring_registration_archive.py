"""R404 archive verification with the standard library alone.

Work from actual endpoints, corner images and shared numerical readings.
No production registration, optimization or matching code is imported.
Use the earlier rational enclosure of √3. Length keys below are in
1/(192 D) µm, except h24, which is in 1/(24 D) µm.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from math import gcd
from typing import NamedTuple
import unittest

from tests.test_ring_coexist_archive import CASES, SITES, tag
from tests.test_ring_contact_archive import FIELDS, MODES, ORDERS, ends, lookup, products, shift
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_movements_archive import (polygon, possibilities as movements, projected,
                                               true_reading)
from tests.test_ring_order_archive import PROBLEMS, ids, records
from tests.test_ring_reuse_archive import (NAMES, assignment, corners, first as spacing,
                                          group as earlier, ordered, path)
from tests.test_ring_separation_archive import D, R, classes, position, rebuild


@cache
def data(name):
    return table(name, 404)


@cache
def group(name, case, mode=None):
    return [r for r in data(name) if tag(r) == case and (mode is None or r['measurement'] == mode)]


def length(row, name, root=R):
    return projected(row, name, root, 192) if row[name+'_den'] else None


@cache
def image(events):
    """All corners for all *distinct* tracing references, including the original."""
    used = sorted({t for i,j,k,l,s in events for t in (i,j,k,l)})
    points = set()
    for values in product((-1,1), repeat=len(used)):
        a = dict(zip(used, values, strict=True))
        points.add(tuple((a[j]-a[i])-s*(a[l]-a[k]) for i,j,k,l,s in events))
    return points


def event(p, key):
    i,j,s = key
    return (*ends(p,i), *ends(p,j), s)


class Order(NamedTuple):
    h: int
    g: int
    residual: int
    weight: int


@cache
def options(case):
    p = case[0]
    result = {}
    for (i,j), pair in movements(case).items():
        for s, old in pair.items():
            points, _ = polygon(p, path(case,i), path(case,j), s)
            x,z,y,w = old.gap
            f,b = 96*(x*D+z*R),96*(y*D+w*R)
            # At the first h the supporting face is the convex hull of
            # the corner images on that face. All must have one residual.
            h = 8*old.spacing
            diagonal = {f+h*u//2 for u,v in points if f+h*u//2 == b+h*v//2}
            r, = diagonal
            trace = event(p, (i,j,s))
            attainable = {k for k, in image((trace,))}
            weight = max(attainable)
            g, rem = divmod(abs(r),weight)
            if rem or weight != -min(attainable) or (g == 0) != (old.h == old.spacing):
                raise ValueError('independent movement limit or shift support')
            result[i,j,s] = Order(h,g,r,weight)
    return result


@cache
def thresholds(case, mode):
    flow = rebuild(case)[1]
    choices = defaultdict(list)
    for (i,j,s), value in options(case).items():
        if mode == 'position' or flow.get((i,j)) == s:
            choices[i,j].append((value.h, value.g, s))
    return {pair:min((h,g) for h,g,s in rows) for pair,rows in choices.items()}


def read_shifts(row, root):
    which = ids(row['tracings'])
    xs, zs = ids(row['shift_x']), ids(row['shift_z'])
    if row['shift_den'] != '192' or which != sorted(set(which)) or not set(which) <= set(range(25)):
        raise ValueError('bad shift indices or denominator')
    if any(max(abs(x),abs(z)) > 4096 or x == z == 0 for x,z in zip(xs,zs,strict=True)):
        raise ValueError('invalid sparse shift')
    return {i:x*D+z*root for i,x,z in zip(which,xs,zs,strict=True)}


def read(case, i, root, h24, signs, shifts):
    errors = [sign*h24 for sign in signs]
    f,b = true_reading(case, i, root, 1, errors)
    offset = shift(case[0], i, shifts)
    readings = 4*f+offset, 4*b+offset
    u,v,x,y = path(case,i)
    if root == R and readings[0]-readings[1] != (96*position(case[0],i)
            + 4*h24*(signs[x]-signs[y]-signs[u]+signs[v])):
        raise ValueError('failed spacing projection')
    return readings


class Lengths(unittest.TestCase):
    def verify(self, row, name, value):
        fields = [row[name+s] for s in ('_x','_z','_den','_um')]
        if value is None:
            self.assertEqual(fields, ['']*4)
            return
        x,z,d = map(int,fields[:3])
        self.assertTrue(d > 0 and 192 % d == 0 and gcd(x,z,d) == 1)
        self.assertLessEqual(max(abs(x),abs(z))*(192//d),4096)
        self.assertEqual(length(row,name),value)
        self.assertRegex(fields[3],r'^-?\d+\.\d{9}$')
        for root in (R,R+1):
            self.assertEqual(round(F((x*D+z*root)*10**9,d*D)), F(fields[3])*10**9)


class Exact(Lengths):
    def test_manifest_plan_and_enclosure(self):
        folder = DOCS/'r404'
        for name,digest in [('PLAN.md', '08a31448b9d63c689f3d12818535cb915384bd1fbf447db084c6e2dcbc7b3356'),
                            ('inputs.sha256','cb27ac8293bb4c47d1ebfe091912ae61e3fe3186a2945c53bc02f51d38dbdead')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(),digest)
        rows = [s.split() for s in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows),len({name for digest,name in rows})), (696,696))
        for digest,name in rows:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(),digest)
        self.assertTrue(R*R < 3*D*D < (R+1)**2)
        for z in range(1,8193):
            self.assertEqual(z*R//D, z*(R+1)//D)

    def test_every_order_and_zero_shift(self):
        self.assertEqual(len(data('orders')),31230)
        for case in CASES:
            flow = rebuild(case)[1]
            todo = dict(options(case))
            for r in group('orders',case):
                i,j,s = ordered(r)
                order = todo.pop((i,j,s))
                self.verify(r, 'h', order.h)
                self.verify(r, 'g', order.g)
                self.verify(r, 'residual', order.residual)
                self.assertEqual(int(r['weight']),order.weight)
                h,g = thresholds(case,'position')[i,j]
                self.assertEqual(int(r['at_h']), h == order.h)
                self.assertEqual(int(r['at_both']), (h,g) == order[:2])
                k = lookup(case)[i,j] if flow.get((i,j)) == s else ''
                self.assertEqual(r['circulation_link'], str(k))
            self.assertFalse(todo)

    def test_every_comparison_and_order_tie(self):
        self.assertEqual(len(data('thresholds')),16305)
        for case in CASES:
            prior = {(int(r['alert']), int(r['accurate'])):r for r in earlier('thresholds',case)}
            flow = rebuild(case)[1]
            for r in group('thresholds',case):
                i,j = key = int(r['alert']), int(r['accurate'])
                old = prior.pop(key)
                h,g = thresholds(case,'position')[key]
                self.verify(r,'position_h',h)
                self.verify(r,'position_g',g)
                self.assertEqual(h,length(old,'position'))
                signs = [s for s in ORDERS if (i,j,s) in options(case)]
                tied = [s for s in signs if options(case)[i,j,s].h == h]
                self.assertEqual(r['spacing_orders'].split(), [ORDERS[s] for s in tied])
                self.assertEqual(r['position_orders'].split(),
                                 [ORDERS[s] for s in tied if options(case)[i,j,s].g == g])
                self.assertEqual(r['combined_order'], ORDERS.get(flow.get(key),''))
                self.assertEqual(r['circulation_link'], str(lookup(case).get(key,'')))
                h,g = thresholds(case,'combined').get(key,(None,None))
                self.assertEqual(h,length(old,'combined'))
                self.verify(r,'combined_h',h)
                self.verify(r,'combined_g',g)
            self.assertFalse(prior)

    def test_groups_exclusions_and_signed_links(self):
        for p,sizes in [('pairs',(146,1023,1831,377)), ('original',(100,138,12,49))]:
            pool = [r for r in data('thresholds') if r['problem']==p]
            left,right = [{int(r[k]) for r in pool} for k in ('alert','accurate')]
            self.assertEqual([left,right],[{i for i,r in records(p).items() if r['group']==g}
                                           for g in ('alert','accurate')])
            self.assertEqual((len(left),len(right),len(set(records(p))-left-right),
                              sum(bool(r['circulation_link']) for r in pool)),sizes)
        self.assertEqual({i for i,r in records('original').items() if r['group']=='open'}, {7,19})

    def test_first_spacing_orders_and_contact_witnesses(self):
        self.assertEqual(len(data('contacts')),93)
        for case,mode in product(CASES,MODES):
            h,ties = spacing(case,mode)
            prior = {ordered(r):r for r in earlier('contacts',case,mode)}
            self.assertEqual(set(ties),set(prior))
            first = min((options(case)[key].g for key in ties),default=None)
            for serial,r in enumerate(group('contacts',case,mode),1):
                key = i,j,s = ordered(r)
                old,hit = prior.pop(key),ties[key]
                self.assertEqual(int(r['contact']),serial)
                for name in ('link','circulation_link','first_a','second_a','first_b','second_b'):
                    self.assertEqual(r[name],old[name])
                c = options(case)[key]
                self.assertEqual(c.h,8*h)
                self.verify(r,'h',c.h)
                self.verify(r,'residual',c.residual)
                self.verify(r,'g',c.g)
                self.assertEqual(int(r['first']),c.g == first)
                self.assertEqual(int(r['weight']),c.weight)
                signs = assignment(r)
                self.assertEqual(signs,hit.forced)
                for root in (R,R+1):
                    a = read_shifts(r,root)
                    self.assertEqual(max(map(abs,a.values()),default=0),length(r,'g',root))
                    h24 = projected(old,'h',root)
                    f,b = read(case,i,root,h24,signs,a)
                    self.assertEqual((f,b),tuple(s*x for x in read(case,j,root,h24,signs,a)))
                    self.assertEqual((f,b),(length(r,'facing',root),length(r,'far',root)))
                    if root == R:
                        self.verify(r,'facing',f)
                        self.verify(r,'far',b)
            self.assertFalse(prior)


def dot(weights, values):
    return sum(w*v for w,v in zip(weights,values,strict=True))


def lower_bound(points, residuals, weights):
    """Necessary for any shifts by convexity, irrespective of overlap pattern."""
    r = abs(dot(weights,residuals))
    reach = max(abs(dot(weights,v)) for v in points)
    if not reach and r:
        raise ValueError('shift-independent conflict')
    return F(r,reach) if reach else F(0)


def count(edges):
    """Maximum matching by trying every subset of the graph."""
    for n in range(len(edges),-1,-1):
        for subset in combinations(edges,n):
            if len({i for i,j in subset}) == len({j for i,j in subset}) == n:
                return n


def regroup(case, flow, h24, signs, shifts):
    bins = defaultdict(lambda: ([],[]))
    for side,items in enumerate(classes(case)):
        for i in items:
            value = (*read(case,i,R,h24,signs,shifts),*flow.get(i,()))
            if case[0] == 'pairs':
                value = min(value,tuple(-v for v in value))
            bins[value][side].append(i)
    return ({edge for a,b in bins.values() for edge in product(a,b)},
            sum(min(len(a),len(b)) for a,b in bins.values()))


class Subset(NamedTuple):
    g: int | None
    allowed: dict
    opposed: set
    signs: tuple
    points: set
    residuals: tuple


@cache
def systems(case, mode):
    """Reconstruct every combination from R402 corner sets and R398 signed readings."""
    _,ties = spacing(case,mode)
    keys = [ordered(r) for r in group('contacts',case,mode)]
    if len(keys) != len(ties) or set(keys) != set(ties):
        raise ValueError('incomplete set of first contacts')
    flows = dict(products(case,mode))
    result = {}
    for chosen in product((False,True),repeat=len(keys)):
        events = [key for key,yes in zip(keys,chosen,strict=True) if yes]
        mask = sum(int(t)<<j for j,t in enumerate(chosen))
        allowed = {pair:flow for pair,flow in flows.items() if all(
            not flow or flow[i] == tuple(s*v for v in flow[j]) for i,j,s in events)}
        common = set(range(len(corners(case[0]))))
        for key in events:
            common.intersection_update(ties[key].winners)
        opposed = set()
        for k,name in enumerate(NAMES):
            if {ties[key].forced[k] for key in events} >= {-1,1}:
                opposed.add(name)
        if bool(common) == bool(opposed):
            raise ValueError('corner conflict disagrees with signs')
        signs, points, residuals, g = (), set(), (), None
        if common and allowed:
            signs = tuple(v[0] if min(v) == max(v) else 0
                          for v in zip(*(corners(case[0])[j] for j in common),strict=True))
            points = image(tuple(event(case[0],key) for key in events))
            residuals = tuple(options(case)[key].residual for key in events)
            # Sufficient only after the independent survival test below.
            bound = max(lower_bound(points,residuals,w) for w in product((-1,0,1),repeat=len(events)))
            if bound.denominator != 1:
                raise ValueError('lower bound outside lattice')
            g = bound.numerator
        result[mask] = Subset(g,allowed,opposed,signs,points,residuals)
    return result


@cache
def edges_by_id(case,mode):
    return {int(r['link']):ordered(r)[:2] for r in earlier('contacts',case,mode)}


@cache
def chosen_edges(case,mode,mask):
    return frozenset(ordered(r)[:2] for j,r in enumerate(group('contacts',case,mode)) if mask >> j & 1)


@cache
def scores(case,mode):
    leaves = systems(case,mode)
    result = {}
    for g in sorted({v.g for v in leaves.values() if v.g is not None}):
        possible = {m:chosen_edges(case,mode,m) for m,v in leaves.items() if v.g is not None and v.g <= g}
        union = set().union(*possible.values())
        n,d = max((len(e),count(e)) for e in possible.values())
        a,b = max((count(e),len(e)) for e in possible.values())
        result[g] = len(union), count(union), n,a,d,b
    return result


class Joint(Lengths):
    def proof(self,r,edges,expected):
        self.assertEqual({edges[k] for k in ids(r['links'])},expected)
        match = [edges[k] for k in ids(r['matching'])]
        size = count(expected)
        self.assertLessEqual(set(match),expected)
        self.assertEqual((len(match),len({i for i,j in match}),len({j for i,j in match})),(size,)*3)
        u,v = (set(ids(r[name])) for name in ('cover_alert','cover_accurate'))
        self.assertEqual(len(u)+len(v),size)
        self.assertTrue(all(i in u or j in v for i,j in expected))

    def test_all_subsets_and_products(self):
        checked = 0
        for case,mode in product(CASES,MODES):
            todo = dict(systems(case,mode))
            for r in group('subsets',case,mode):
                checked += 1
                mask = int(r['mask'])
                item = todo.pop(mask)
                active = chosen_edges(case,mode,mask)
                self.proof(r,edges_by_id(case,mode),active)
                self.assertEqual((int(r['count']),int(r['disjoint'])), (len(active),count(active)))
                self.assertEqual(ids(r['contacts']),[i+1 for i in range(mask.bit_length()) if mask>>i & 1])
                self.assertEqual(r['opposed'].split(),sorted(item.opposed))
                self.assertEqual(r['products'].split(),['/'.join(key) for key in item.allowed
                                                       if mode == 'combined'])
                self.verify(r,'g',item.g)
                if item.g is None or not mask:
                    for name in ('minus','plus','multipliers','tracings','shift_x','shift_z','shift_den'):
                        self.assertFalse(r[name])
                    continue
                self.assertEqual(assignment(r),item.signs)
                weights = ids(r['multipliers'])
                self.assertEqual(lower_bound(item.points,item.residuals,weights),item.g)
                self.assertEqual(max(map(abs,weights)),int(item.g > 0))
            self.assertFalse(todo)
        self.assertEqual(checked,len(data('subsets')))

    def test_all_shared_witnesses_by_regrouping(self):
        for case,mode in product(CASES,MODES):
            h24,_ = spacing(case,mode)
            old, = earlier('summary',case,mode)
            for r in group('subsets',case,mode):
                mask = int(r['mask'])
                item = systems(case,mode)[mask]
                if item.g is None or not mask:
                    continue
                for root in (R,R+1):
                    a = read_shifts(r,root)
                    x = [a.get(t,0) for t in range(25)]
                    self.assertEqual(max(map(abs,x)),length(r,'g',root))
                    self.assertEqual(max(x)-min(x),2*length(r,'g',root))
                    for j in ids(r['contacts']):
                        i,k,s = ordered(group('contacts',case,mode)[j-1])
                        h = projected(old,'h',root)
                        self.assertEqual(read(case,i,root,h,item.signs,a),
                                         tuple(s*v for v in read(case,k,root,h,item.signs,a)))
                a = read_shifts(r,R)
                known = {chosen_edges(case,mode,m) for m,v in systems(case,mode).items()
                         if v.g is not None and v.g <= item.g}
                for flow in item.allowed.values():
                    actual,d = regroup(case,flow,h24,item.signs,a)
                    self.assertLessEqual(chosen_edges(case,mode,mask),actual)
                    self.assertIn(actual,known)
                    self.assertEqual(count(actual),d)

    def test_level_certificates(self):
        checked = 0
        for case,mode in product(CASES,MODES):
            ids_to_edges = edges_by_id(case,mode)
            for r,(g,expected) in zip(group('levels',case,mode),scores(case,mode).items(),strict=True):
                self.verify(r,'g',g)
                self.assertEqual(tuple(int(r[name]) for name in FIELDS),expected)
                available = {m:chosen_edges(case,mode,m) for m,v in systems(case,mode).items()
                             if v.g is not None and v.g <= g}
                self.proof(r,ids_to_edges,set().union(*available.values()))
                links = available[int(r['links_mask'])]
                disjoint = available[int(r['disjoint_mask'])]
                self.assertEqual((len(links),count(disjoint),count(links),len(disjoint)),expected[2:])
                checked += 1
        self.assertEqual(checked,len(data('levels')))


class Totals(Lengths):
    def summary(self, row, curve):
        first = next((g for g,v in curve.items() if v[0]),None)
        self.verify(row,'g',first)
        maximum = curve[max(curve)]
        for k,name in [(2,'links'),(3,'disjoint')]:
            g = min((g for g,v in curve.items() if maximum[k] and v[k] == maximum[k]),default=None)
            self.verify(row,'recover_'+name,g)
        for prefix,values in [('first_',curve[first or 0]),('prior_',maximum)]:
            self.assertEqual(tuple(int(row[prefix+key]) for key in FIELDS),values)

    def test_each_map_and_both_limits(self):
        self.assertEqual(len(data('summary')),40)
        for case,mode in product(CASES,MODES):
            row, = group('summary',case,mode)
            choices = thresholds(case,mode)
            h = min((v for v,g in choices.values()), default=None)
            self.verify(row,'h',h)
            self.assertEqual(int(row['eligible']),len(choices))
            self.assertEqual(int(row['compared']),len(thresholds(case,'position')))
            self.assertEqual(int(row['zero']),sum(g==0 for v,g in choices.values()))
            curve = scores(case,mode)
            self.summary(row,curve)
            old, = earlier('summary',case,mode)
            self.assertEqual(curve[max(curve)],tuple(int(old[name]) for name in FIELDS))
            zero, = [v for v in table('summary',403) if tag(v)==case and v['measurement']==mode]
            self.assertEqual(int(row['zero']),int(zero['unchanged']))
            self.assertEqual(curve[0],tuple(int(zero[k]) for k in FIELDS)
                             if length(zero,'h') == h else (0,)*len(FIELDS))

    def test_at_common_h_and_at_each_own_h(self):
        self.assertEqual(len(data('totals')),8)
        counted = 0
        for p,mode in product(PROBLEMS,MODES):
            case_maps = [(p,site) for site in SITES]
            old, = [r for r in table('totals',402) if (r['problem'],r['measurement'])==(p,mode)]
            first_h = length(old,'h')
            for scope in ('first','own'):
                match = lambda r:(r['problem'],r['measurement'],r['scope'])==(p,mode,scope)
                row, = filter(match,data('totals'))
                maps = [c for c in case_maps if thresholds(c,mode)
                        and (scope=='own' or min(thresholds(c,mode).values())[0]==first_h)]
                h = first_h if scope=='first' else None
                self.verify(row,'h',h)
                self.assertEqual(int(row['maps']),len(maps))
                pool = [val for case in case_maps for val in thresholds(case,mode).values()]
                self.assertEqual(int(row['eligible']),len(pool))
                self.assertEqual(int(row['zero']),sum(g==0 for v,g in pool))
                self.assertEqual(int(row['compared']),sum(len(thresholds(c,'position')) for c in case_maps))
                curves = [scores(case,mode) for case in maps]
                full = {}
                for g,r in zip(sorted(set().union(*curves)),filter(match,data('aggregate')),strict=True):
                    counted += 1
                    self.verify(r,'h',h)
                    self.verify(r,'g',g)
                    self.assertEqual(int(r['maps']),len(maps))
                    by_map = [curve[max(v for v in curve if v<=g)] for curve in curves]
                    total = full[g] = tuple(map(sum,zip(*by_map,strict=True)))
                    self.assertEqual(tuple(int(r[name]) for name in FIELDS),total)
                self.summary(row,full)
                self.assertEqual(full[max(full)],tuple(int(old[scope+'_'+name]) for name in FIELDS))
        self.assertEqual(counted,len(data('aggregate')))


class Witnesses(Lengths):
    def test_all_order_witnesses(self):
        rows = data('witnesses')
        self.assertEqual(len(rows),3290)
        points = {}
        for n,r in enumerate(rows,1):
            self.assertEqual(int(r['witness']),n)
            key = r['problem'], *(int(r[k]) for k in ('first_a','second_a','first_b','second_b')),r['order']
            self.assertNotIn(key,points)
            points[key] = r
        used = set()
        for r in data('orders'):
            case = tag(r)
            p = case[0]
            i,j,s = ordered(r)
            key = p,*ends(p,i),*ends(p,j),r['order']
            w = points[key]
            self.assertEqual(w['witness'],r['witness'])
            used.add(key)
            v = assignment(w)
            for root in (R,R+1):
                h24 = projected(r,'h',root)
                g = length(r,'g',root)
                a = read_shifts(w,root)
                self.assertEqual(max(map(abs,a.values()),default=0),g)
                self.assertEqual(set(a.values()),{-g,g} if g else set())
                f,b = read(case,i,root,h24,v,a)
                self.assertEqual((f,b),tuple(s*x for x in read(case,j,root,h24,v,a)))
                self.assertEqual((f,b),(length(w,'facing',root),length(w,'far',root)))
                self.assertEqual((8*h24,g),(length(w,'h',root),length(w,'g',root)))
                if root == R:
                    self.assertEqual(length(r,'residual'),s*shift(p,j,a)-shift(p,i,a))
                    for k,x in [('h',8*h24),('g',g),('facing',f),('far',b)]:
                        self.verify(w,k,x)
        self.assertEqual(used,set(points))

    def test_order_tie_and_shared_endpoints(self):
        pairs = [r for r in data('thresholds') if r['problem']=='pairs']
        tied = [r for r in pairs if r['spacing_orders']=='same both']
        self.assertEqual(len(tied),984)
        self.assertEqual([sum(r['position_orders']==name for r in tied)
                          for name in ('same','both','same both')],[201,213,570])
        case = 'pairs',('lower','0.0')
        k = options(case)
        a,b = k[194,234,1],k[194,234,-1]
        self.assertEqual(event('pairs',(194,234,1)),(9,23,12,24,1))
        self.assertEqual(a.h,b.h)
        self.assertEqual((a.g,b.g),(8*(3*R-5*D),16*D))
        for case in CASES:
            for key,c in options(case).items():
                i,j,k,l,s = event(case[0],key)
                starts,ends_ = (i,l) if s==1 else (i,k), (j,k) if s==1 else (j,l)
                canceled = len(set(starts)&set(ends_))
                self.assertEqual(c.weight,4-2*canceled)
                if case[0]=='original':
                    self.assertEqual((i,k,c.weight),(0,0,2))

    def test_narrow_with_circulation(self):
        site = 'narrow','0.0'
        for p,ids_,ends_,g,shared,flow in [
            ('pairs',(1476,1223),(17,21,0,23),8*(3*R-2*D),(144*R,-96*D-48*R),
             (-636770025,-210223401)),
            ('original',(103,119),(0,2,0,18),24*(D+2*R),(-24*D-48*R,24*D-48*R),
             (0,-240178570))]:
            case = p,site
            r, = group('contacts',case,'combined')
            i,j,s = ordered(r)
            self.assertEqual((i,j,s),(*ids_,1))
            self.assertEqual(event(p,(i,j,s))[:4],ends_)
            self.assertEqual(length(r,'g'),g)
            self.assertEqual((length(r,'facing'),length(r,'far')),shared)
            h24 = projected(r,'h',R)
            before = [read(case,l,R,h24,assignment(r),{}) for l in (i,j)]
            self.assertEqual([x-y for x,y in zip(*before,strict=True)],
                             [g*(4 if p=='pairs' else 2)]*2)
            f = dict(products(case,'combined'))['1','1']
            self.assertEqual(f[i],f[j])
            self.assertEqual(tuple(round(x*10**12) for x in f[i]),flow)

    def test_interval_endpoints_on_the_figure(self):
        focus = [r for r in data('aggregate') if r['scope']=='first' and
                 (r['problem'],r['measurement'])==('pairs','position')]
        self.assertEqual([length(r,'g') for r in focus],[n*D for n in (0,24,48,96)])
        self.assertEqual([int(r['individual']) for r in focus],[10,29,29,29])
        self.assertEqual([int(r['joint_links']) for r in focus],[10,10,20,29])
        self.assertEqual([int(r['joint_disjoint']) for r in focus],[10]*4)
        for case in CASES:
            if case[0]!='pairs':
                continue
            for r in group('contacts',case,'position'):
                last = int(r['first_b'])
                self.assertEqual(event(case[0],ordered(r)),(11,19,last,23,-1))
                self.assertEqual(length(r,'residual'),{0:0,6:96*D,12:-96*D}[last])
