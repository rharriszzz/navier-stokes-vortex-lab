"""Independent R403 checks. Use the archived readings and the standard library.

Map the coordinate box to the plane of movement differences by trying
its corners. Recover the first contact from supporting lines of their
convex hull, including segments. Then check exact interior assignments
and separating sums directly, without any production optimizer.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from math import gcd
from typing import NamedTuple
import unittest

from tests.test_ring_coexist_archive import CASES, SITES, tag
from tests.test_ring_contact_archive import (FIELDS, MODES, ORDERS, ends, lookup, products)
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_order_archive import PROBLEMS, ids, records
from tests.test_ring_reuse_archive import (corners, group as old_group, ordered, path)
from tests.test_ring_separation_archive import (D, R, classes, extrema, movement, position, rebuild)


@cache
def data(name):
    return table(name, 403)


@cache
def group(name, case, mode=None):
    return [r for r in data(name) if tag(r) == case and (mode is None or r['measurement'] == mode)]


@cache
def responses(i, j, k, l, s):
    return {(v[0], v[j]-v[i]-s*(v[l]-v[k])) for v in product((-1,1), repeat=5)}


@cache
def polygon(problem, a, b, s):
    """Corner images and supports perpendicular to every possible edge."""
    p, q = [responses(a[d]%5, a[d+2]%5, b[d]%5, b[d+2]%5, s) for d in (0,1)]
    points = frozenset((x, y) for (u,x),(v,y) in product(p,q)
                       if problem == 'pairs' or u == v)
    return points, supports(points)


@cache
def supports(points):
    if {(-x,-y) for x,y in points} != points:
        raise ValueError('asymmetric movement box')
    normals = {(1,0),(0,1)}
    for (a,b),(c,d) in combinations(sorted(points), 2):
        x, y = d-b, a-c
        g = gcd(x,y)
        x, y = x//g, y//g
        level = x*a+y*b
        if abs(level) == max(abs(x*u+y*v) for u,v in points):
            normals.add((x,y))
    return [(x,y,max(abs(x*a+y*b) for a,b in points)) for x,y in sorted(normals)]


def quotient(n, m):
    if not n:
        return 0
    if not m or n % m:
        raise ValueError('unexpected radius or unreachable point')
    return n//m


class Order(NamedTuple):
    gap: tuple
    weights: tuple
    spacing: int
    h: int
    binding: str
    corner: bool


@cache
def raw(p, i):
    return movement(records(p)[i])


@cache
def possibilities(case):
    p, site = case
    signs = (1,-1) if p == 'pairs' else (1,)
    result = {}
    for i, j in product(*classes(case)):
        choices = result[i,j] = {}
        for s in signs:
            gap = tuple(x-s*y for x,y in zip(raw(p,i), raw(p,j), strict=True))
            x, z, y, w = gap
            f, b = 24*(x*D+z*R), 24*(y*D+w*R)
            points, lines = polygon(p, path(case,i), path(case,j), s)
            # All candidate lengths use 1/(24 D) µm with the rational key R/D.
            weights = max(u for u,v in points), max(v for u,v in points)
            h = max(quotient(abs(u*f+v*b), m) for u,v,m in lines)
            hf, hb = quotient(abs(f), weights[0]), quotient(abs(b), weights[1])
            bind = ('origin' if h > max(hf,hb) else 'both' if hf == hb else
                    'facing' if hf > hb else 'far')
            old = quotient(abs(f-b), max(u-v for u,v in points))
            if not h >= old > 0:
                raise ValueError('lost inclusion or gained a zero match')
            corner = any((h*u,h*v) == (-f,-b) for u,v in points)
            choices[s] = Order(gap, weights, old, h, bind, corner)
    return result


@cache
def first(case, mode):
    flow = rebuild(case)[1]
    choices = {(i,j,s):c for (i,j), cases in possibilities(case).items() for s,c in cases.items()
               if mode == 'position' or flow.get((i,j)) == s}
    h = min((c.h for c in choices.values()), default=None)
    return h, {key:c for key,c in choices.items() if c.h == h}


def true_reading(case, i, root, scale, errors):
    """Return both readings at common scale 48*scale, for either enclosure endpoint."""
    p = case[0]
    x,z,w,t = raw(p,i)
    a,b,c,d = path(case,i)
    f = 24*scale*(D*x+root*z) + errors[c]-errors[a]
    v = 24*scale*(D*w+root*t) + errors[d]-errors[b]
    if f-v != 24*scale*((x-w)*D+(z-t)*root)+(errors[c]-errors[d])-(errors[a]-errors[b]):
        raise ValueError('spacing identity')
    return f,v


def projected(row, name, root, scale=24):
    x, z, d = (int(row[name+s]) for s in ('_x','_z','_den'))
    if scale % d:
        raise ValueError('unexpected reduced length')
    return (x*D+z*root)*(scale//d)


def assignment(row, bound, name, root):
    """Use exactly the saved ten errors, including a free common zero."""
    scale, rem = divmod(int(row['errors_den']),48)
    e = [x*D+z*root for x,z in zip(ids(row['errors_x']),ids(row['errors_z']),strict=True)]
    h = projected(bound, name, root) if bound[name+'_den'] else 0
    if rem or scale <= 0 or len(e) != 10 or max(map(abs,e)) > scale*h:
        raise ValueError('outside coordinate box')
    if row['problem'] == 'original' and e[0] != e[5]:
        raise ValueError('original spacing error')
    return scale,e


class Comparisons(unittest.TestCase):
    def length(self, r, key, value, scale=24):
        x,z,d,text = (r[key+s] for s in ('_x','_z','_den','_um'))
        if value is None:
            self.assertEqual((x,z,d,text), ('',)*4)
            return
        x,z,d = int(x),int(z),int(d)
        self.assertTrue(d > 0 and gcd(x,z,d) == 1 and scale % d == 0)
        self.assertEqual(projected(r,key,R,scale), value)
        self.assertLessEqual(max(abs(x),abs(z))*(scale//d), 2048)
        self.assertRegex(text, r'^-?\d+\.\d{9}$')
        for root in (R,R+1):
            self.assertEqual(round(F(x*D+z*root,d*D)*10**9), F(text)*10**9)

    def geometry(self, r, c):
        self.assertEqual(tuple(int(r[k]) for k in ('facing_x','facing_z','far_x','far_z')), c.gap)
        self.assertEqual(tuple(int(r[k]) for k in ('facing_weight','far_weight')), c.weights)
        self.assertEqual(r['binding'], c.binding)

    def test_manifest(self):
        folder = DOCS/'r403'
        for name,digest in [('PLAN.md', '178b3d50d0423b921e3c36a9667d34269bc56339d24e5ef810ab3775e941e56e'),
                            ('inputs.sha256', '8bb309fa6af5e3578cd4b0c936ec67969efe759de1a5ab8f21ab18d39b859554')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        rows = [line.split() for line in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows),len({k for h,k in rows})), (673,673))
        for h,k in rows:
            self.assertEqual(sha256((ROOT/k).read_bytes()).hexdigest(), h)

    def test_enclosure_and_corner_projection(self):
        self.assertTrue(R*R < 3*D*D < (R+1)**2)
        for z in range(1,4097):
            self.assertEqual(z*R//D, z*(R+1)//D)
        # Check that the two-section factorization sees the same joint
        # corner images as direct enumeration with the shared origin.
        for p in PROBLEMS:
            for a,b in [((0,5,1,8),(0,5,2,5)), ((3,7,4,6),(0,5,4,8)),
                        ((0,5,1,5),(0,5,0,7)), ((0,5,0,5),(0,5,0,5))]:
                for s in (1,-1):
                    pts, _ = polygon(p,a,b,s)
                    self.assertEqual(pts, {tuple(v[a[j+2]]-v[a[j]]-s*(v[b[j+2]]-v[b[j]])
                                                for j in (0,1)) for v in corners(p)})

    def test_all_order_bounds_and_inclusion(self):
        for case in CASES:
            flow = rebuild(case)[1]
            todo = {(i,j,s):c for (i,j),choices in possibilities(case).items()
                    for s,c in choices.items()}
            for r in group('orders',case):
                i,j,s = ordered(r)
                c = todo.pop((i,j,s))
                self.geometry(r,c)
                self.length(r,'spacing',c.spacing)
                self.length(r,'h',c.h)
                self.assertEqual(int(r['corner']), c.corner)
                self.assertEqual(int(r['best']), c.h == min(v.h for v in possibilities(case)[i,j].values()))
                k = lookup(case)[i,j] if flow.get((i,j)) == s else ''
                self.assertEqual(r['circulation_link'],str(k))
            self.assertFalse(todo)
        self.assertEqual(len(data('orders')),31230)

    def test_thresholds_and_unchanged_inputs(self):
        for case in CASES:
            flow = rebuild(case)[1]
            self.assertEqual(set(flow),set(lookup(case)))
            todo = dict(possibilities(case))
            prior = {(int(r['alert']),int(r['accurate'])):r for r in old_group('thresholds',case)}
            for r in group('thresholds',case):
                key = int(r['alert']),int(r['accurate'])
                options, old = todo.pop(key),prior.pop(key)
                h = min(c.h for c in options.values())
                self.length(r,'position',h)
                self.assertEqual(r['position_orders'].split(),[ORDERS[s] for s,c in options.items() if c.h==h])
                self.length(old,'position',min(c.spacing for c in options.values()))
                s = flow.get(key)
                self.assertEqual(r['combined_order'],ORDERS.get(s,''))
                self.assertEqual(r['circulation_link'],str(lookup(case).get(key,'')))
                self.length(r,'combined',options[s].h if s else None)
                self.length(old,'combined',options[s].spacing if s else None)
            self.assertFalse(todo or prior)
        self.assertEqual(len(data('thresholds')),16305)
        for p,counts in [('pairs',(146,1023,1831)),('original',(100,138,12))]:
            used = [{int(r[k]) for r in data('thresholds') if r['problem']==p}
                    for k in ('alert','accurate')]
            self.assertEqual(used,[{i for i,r in records(p).items() if r['group']==g}
                                   for g in ('alert','accurate')])
            self.assertEqual((len(used[0]),len(used[1]),len(set(records(p))-set.union(*used))),counts)
        self.assertEqual({i for i,r in records('original').items() if r['group']=='open'}, {7,19})

    def test_all_first_contacts_and_individual_witnesses(self):
        total = 0
        for case,mode in product(CASES,MODES):
            h,ties = first(case,mode)
            summary, = group('summary',case,mode)
            self.length(summary,'h',h)
            seen, todo = {}, dict(ties)
            for serial,r in enumerate(group('contacts',case,mode),1):
                total += 1
                self.assertEqual(int(r['contact']),serial)
                i,j,s = ordered(r)
                c = todo.pop((i,j,s))
                self.geometry(r,c)
                self.assertEqual(int(r['corner']), c.corner)
                self.assertEqual(int(r['link']),seen.setdefault((i,j),len(seen)+1))
                self.assertEqual(r['circulation_link'],str(lookup(case).get((i,j),'')))
                self.assertEqual(ends(case[0],i)+ends(case[0],j),
                                 tuple(int(r[k]) for k in ('first_a','second_a','first_b','second_b')))
                self.length(r,'h',h)
                for root in (R,R+1):
                    d,e = assignment(r,r,'h',root)
                    self.assertEqual(d,1)
                    a,b = [true_reading(case,k,root,d,e) for k in (i,j)]
                    self.assertEqual(a,tuple(s*x for x in b))
                    for name,value in zip(('common_facing','common_far'),a,strict=True):
                        self.assertEqual(projected(r,name,root,48),value)
                        if root == R:
                            self.length(r,name,value,48)
            self.assertFalse(todo)
            self.assertEqual(int(summary['individual']),len(seen))
        self.assertEqual(total,len(data('contacts')))

    def test_follow_the_earlier_first_contacts(self):
        for case,mode in product(CASES,MODES):
            h, ties = first(case,mode)
            row, = group('summary',case,mode)
            flow = rebuild(case)[1]
            thresholds = {}
            for key, options in possibilities(case).items():
                allowed = [v for s,v in options.items() if mode=='position' or flow.get(key)==s]
                if allowed:
                    thresholds[key] = min(c.spacing for c in allowed),min(c.h for c in allowed)
            old = min((a for a,b in thresholds.values()),default=None)
            self.length(row,'prior',old)
            self.assertEqual(int(row['compared']),len(possibilities(case)))
            self.assertEqual(int(row['eligible']),len(thresholds))
            for name,compare in [('unchanged',lambda a,b:a==b),('delayed',lambda a,b:a<b)]:
                self.assertEqual(int(row[name]),sum(compare(*v) for v in thresholds.values()))
            old_links = {e for e,(a,b) in thresholds.items() if a == old}
            self.assertEqual(int(row['prior_links']),len(old_links))
            self.assertEqual(int(row['retained']),len(old_links & {(i,j) for i,j,s in ties}))
            todo = {ordered(r):r for r in old_group('contacts',case,mode)}
            for r in group('prior',case,mode):
                i,j,s = ordered(r)
                self.assertEqual(todo.pop((i,j,s))['link'],r['prior_link'])
                c = possibilities(case)[i,j][s]
                self.geometry(r,c)
                self.length(r,'prior',old)
                self.length(r,'fixed_order',c.h)
                self.length(r,'best',thresholds[i,j][1])
                self.assertEqual(int(r['at_first']),thresholds[i,j][1] == h)
                for root in (R,R+1):
                    scale,e = assignment(r,r,'fixed_order',root)
                    a,b = [true_reading(case,k,root,scale,e) for k in (i,j)]
                    self.assertEqual(a,tuple(s*x for x in b))
            self.assertFalse(todo)
        self.assertEqual(len(data('prior')),93)

    def test_support_by_binding_section(self):
        by_side = defaultdict(dict)
        for case in CASES:
            flow = rebuild(case)[1]
            for (i,j), options in possibilities(case).items():
                for s,c in options.items():
                    by_side[case[0],'position',c.binding][i,j,s] = c
                    if flow.get((i,j))==s:
                        by_side[case[0],'combined',c.binding][i,j,s] = c
        for r in data('support'):
            cases = by_side.pop((r['problem'],r['measurement'],r['binding']))
            h = min(c.h for c in cases.values())
            self.assertEqual(int(r['orders']),len(cases))
            self.assertEqual(int(r['need_interior']),sum(not c.corner for c in cases.values()))
            self.assertEqual(int(r['at_minimum']),sum(c.h==h for c in cases.values()))
            self.length(r,'h',h)
            self.assertEqual(cases[ordered(r)].h,h)
        self.assertFalse(by_side)

    def test_sums_at_first_and_at_separate_minima(self):
        self.assertEqual((len(data('summary')),len(data('totals'))),(40,4))
        for p,mode in product(PROBLEMS,MODES):
            total, = [r for r in data('totals') if (r['problem'],r['measurement'])==(p,mode)]
            maps = [(first((p,site),mode)[0],group('summary',(p,site),mode)[0]) for site in SITES]
            self.assertEqual(int(total['maps']),len(maps))
            for key in ('compared','eligible','unchanged','delayed','prior_links','retained'):
                self.assertEqual(int(total[key]),sum(int(r[key]) for h,r in maps))
            first_h = min(h for h,r in maps if h is not None)
            self.length(total,'h',first_h)
            for prefix,col,which in [('first_','first_maps',lambda h:h==first_h),
                                     ('own_','with_contact',lambda h:h is not None)]:
                rows = [r for h,r in maps if which(h)]
                self.assertEqual(int(total[col]),len(rows))
                for name in FIELDS:
                    self.assertEqual(int(total[prefix+name]),sum(int(r[name]) for r in rows))


def regroup(case, flow, root, d, e):
    """Group complete readings, reversing all four signs together when allowed."""
    bins = defaultdict(lambda: ([], []))
    raw_values = {}
    for side,items in enumerate(classes(case)):
        for i in items:
            f,v = true_reading(case,i,root,d,e)
            if root == R:
                t,b,t2,b2 = path(case,i)
                if f-v != 24*d*position(case[0],i)+(e[t2]-e[b2])-(e[t]-e[b]):
                    raise ValueError('different from R402')
            fields = (f,v,*flow.get(i,()))
            raw_values[i] = fields
            if case[0] == 'pairs':
                fields = min(fields,tuple(-x for x in fields))
            bins[fields][side].append(i)
    choices = set()
    for left,right in bins.values():
        for i,j in product(left,right):
            for s in ((1,-1) if case[0]=='pairs' else (1,)):
                if raw_values[i] == tuple(s*x for x in raw_values[j]):
                    choices.add((i,j,s))
    return choices,sum(min(len(a),len(b)) for a,b in bins.values())


def uncovered(allowed, achieved, exclusions):
    """Any uncovered set must include an omission from every achieved set.

    Enumerate minimal such combinations. A positive separation for a
    subset rules out every superset, whether or not its errors are extreme.
    """
    candidates = {frozenset()}
    for group_ in achieved:
        additions = {s | {i} for s in candidates for i in allowed-group_}
        candidates = {s for s in additions if not any(t<s for t in additions)}
    return {s for s in candidates if not any(block <= s for block in exclusions)}


class Certificates(unittest.TestCase):
    def matching(self, r, edges, by_edge):
        self.assertEqual(ids(r['links']),sorted(by_edge[k] for k in edges))
        self.assertEqual(int(r['count']),len(edges))
        n = int(r['disjoint'])
        m = ids(r['matching'])
        self.assertEqual(len(m),n)
        self.assertEqual(len({i for pair in edges if by_edge[pair] in m for i in pair}),2*n)
        a,b = ids(r['cover_alert']),ids(r['cover_accurate'])
        self.assertEqual((len(a)+len(b),len(set(a+b))),(n,n))
        self.assertTrue(set(a) <= {i for i,j in edges} and set(b) <= {j for i,j in edges})
        self.assertTrue(all(i in a or j in b for i,j in edges))
        return len(edges),n

    def exclusion(self, row, case, contacts, summary):
        keys = ids(row['rejected'])
        w = ids(row['weights'])
        self.assertEqual(keys,sorted(set(keys)))
        self.assertTrue(set(keys) <= set(ids(row['allowed'])))
        self.assertEqual(len(w),2*len(keys))
        blocked = {k for t,k in enumerate(keys) if w[2*t] or w[2*t+1]}
        self.assertEqual(ids(row['support']),sorted(blocked))
        self.assertGreater(len(blocked),1)
        # The minimum of this one weighted sum over the full box occurs
        # at a corner. Recompute it from the two actual oriented readings.
        for root in (R,R+1):
            h = projected(summary,'h',root)
            def value(v):
                result = 0
                e = [x*h for x in v]
                for t,k in enumerate(keys):
                    i,j,s = contacts[k]
                    a,b = [true_reading(case,q,root,1,e) for q in (i,j)]
                    result += sum(w[2*t+y]*(a[y]-s*b[y]) for y in (0,1))
                return result
            gap = min(map(value,corners(case[0])))
            self.assertGreater(gap,0)
            self.assertEqual(gap,projected(row,'gap',root,48))
            self.assertEqual(round(F(gap*10**9,48*D)),F(row['gap_um'])*10**9)
        return frozenset(blocked)

    def test_no_uncovered_assignment_and_exact_counts(self):
        n_bounds = n_search = 0
        for case,mode in product(CASES,MODES):
            ties = first(case,mode)[1]
            contacts = {int(r['contact']):ordered(r) for r in group('contacts',case,mode)}
            self.assertEqual(set(contacts.values()),set(ties))
            by_edge = {ordered(r)[:2]:int(r['link']) for r in group('contacts',case,mode)}
            rows = group('bounds',case,mode)
            summary, = group('summary',case,mode)
            individual, = [r for r in rows if r['kind']=='individual']
            self.assertEqual(ids(individual['contacts']),sorted(contacts))
            self.assertFalse(''.join(individual[k] for k in ('facing','far','errors_x','errors_z','errors_den')))
            self.assertEqual(self.matching(individual,set(by_edge),by_edge),
                             (int(summary['individual']),int(summary['separate'])))
            n_bounds += 1
            scores,seen = [],set()
            for pair,flow in products(case,mode):
                allowed = frozenset(k for k,(i,j,s) in contacts.items()
                                    if not flow or flow[i]==tuple(s*x for x in flow[j]))
                achieved = set()
                for r in rows:
                    if r['kind']!='joint' or (r['facing'],r['far']) != pair:
                        continue
                    n_bounds += 1
                    subset = frozenset(ids(r['contacts']))
                    self.assertEqual(ids(r['contacts']),sorted(subset))
                    self.assertTrue(subset <= allowed)
                    self.assertFalse(any(y<=subset or y>=subset for y in achieved))
                    achieved.add(subset)
                    seen.update(subset)
                    expected = {contacts[k] for k in subset}
                    score = self.matching(r,{key[:2] for key in expected},by_edge)
                    scores.append(score)
                    for root in (R,R+1):
                        scale,e = assignment(r,summary,'h',root)
                        self.assertEqual(regroup(case,flow,root,scale,e),(expected,score[1]))
                self.assertTrue(achieved)
                cuts = [r for r in group('search',case,mode) if (r['facing'],r['far'])==pair]
                self.assertTrue(cuts)
                excluded = []
                for r in cuts:
                    n_search += 1
                    self.assertEqual(ids(r['allowed']),sorted(allowed))
                    self.assertEqual(int(r['maximal']),len(achieved))
                    if r['rejected']:
                        excluded.append(self.exclusion(r,case,contacts,summary))
                    else:
                        self.assertEqual(len(cuts),1)
                        self.assertFalse(''.join(r[k] for k in ('support','weights','gap_x','gap_z','gap_den','gap_um')))
                self.assertFalse(uncovered(allowed,achieved,excluded))
            self.assertEqual(seen,set(contacts))
            self.assertEqual(extrema(scores),tuple(int(summary[k]) for k in FIELDS[2:]))
        self.assertEqual((n_bounds,n_search),(len(data('bounds')),len(data('search'))))

    def test_omission_check_on_small_set_systems(self):
        for mask in range(2**8):
            sets = [frozenset(k for k in range(3) if i & (1<<k)) for i in range(8)]
            good = [s for i,s in enumerate(sets) if mask & (1<<i)]
            bad = [s for s in sets if not any(s<=g for g in good)]
            minimal = {s for s in bad if not any(t<s for t in bad)}
            self.assertEqual(uncovered(sets[-1],good,[]),minimal)
            self.assertFalse(uncovered(sets[-1],good,minimal))


class Examples(unittest.TestCase):
    def test_narrow_at_the_old_bound_and_at_its_own_first_match(self):
        case = ('pairs', ('narrow','0.0'))
        row, = old_group('contacts',case,'combined')
        i,j,s = ordered(row)
        self.assertEqual((ends('pairs',i),ends('pairs',j),s), ((17,21),(0,23),1))
        for root in (R,R+1):
            # Read the earlier assignment without consulting the new witness.
            e = [8*D*((k in row['plus'].split())-(k in row['minus'].split()))
                 for side in 'uv' for k in [side+str(n) for n in range(5)]]
            a,b = [true_reading(case,q,root,1,e) for q in (i,j)]
            self.assertEqual((a[0]-b[0],a[1]-b[1]),(24*root-16*D,)*2)
            self.assertEqual(a[0]-a[1],48*root+24*D)
            # Direct images of the entire box at h = 1/3. Only the
            # upper left corner lies on the diagonal. Zero is outside.
            image = set()
            for v in corners('pairs'):
                a,b = [true_reading(case,q,root,1,[x*8*D for x in v]) for q in (i,j)]
                image.add((a[0]-b[0],a[1]-b[1]))
            self.assertEqual(min(x for x,y in image),24*root-16*D)
            self.assertEqual(max(y for x,y in image),24*root-16*D)
            self.assertEqual({x for x,y in image if x == y},{24*root-16*D})
            self.assertGreater(24*root-16*D,0)
            prior, = group('prior',case,'combined')
            self.assertEqual(projected(prior,'fixed_order',root),12*root)
            self.assertFalse(possibilities(case)[i,j][s].corner)
            scale,e = assignment(prior,prior,'fixed_order',root)
            self.assertEqual(true_reading(case,i,root,scale,e),(36*root,-24*D-12*root))
            new, = group('contacts',case,'combined')
            self.assertEqual(ends('pairs',int(new['alert'])),(15,23))
            self.assertEqual(ends('pairs',int(new['accurate'])),(18,21))
            self.assertEqual(projected(new,'h',root),12*root-6*D)
            self.assertEqual(projected(new,'common_facing',root,48),48*root)
            self.assertEqual(projected(new,'common_far',root,48),-12*D)

    def test_wide_reversed_record_and_common_circulations(self):
        case = ('pairs',('wide','0.0'))
        row, = group('contacts',case,'combined')
        i,j,s = ordered(row)
        self.assertEqual((ends('pairs',i),ends('pairs',j),s), ((13,17),(12,23),-1))
        self.assertEqual((raw('pairs',i),raw('pairs',j)),((-1,-1,1,1),(-1,1,-1,-1)))
        self.assertEqual([k for k,f in products(case,'combined') if f[i]==tuple(-x for x in f[j])],
                         [('2','1')])
        flow = dict(products(case,'combined'))['2','1']
        self.assertEqual([round(v*10**9) for v in flow[i]],[-308868,-704674])
        for root in (R,R+1):
            d,e = assignment(row,row,'h',root)
            self.assertEqual(e,[0,0,-12*D,12*D,12*D]+[0]*5)
            a,b = [true_reading(case,q,root,d,e) for q in (i,j)]
            self.assertEqual(a,(-24*root,24*(D+root)))
            self.assertEqual(a,tuple(-v for v in b))

    def test_original_matches_with_one_assignment(self):
        for site in SITES:
            case = ('original',site)
            row, = [r for r in group('bounds',case,'position') if r['kind']=='joint']
            bound, = group('summary',case,'position')
            # In each section record left with down, right with up.
            v = [0,-1,1,1,-1]*2
            for root in (R,R+1):
                e = [k*12*(root-D) for k in v]
                links,n = regroup(case,{},root,1,e)
                expected = {(14,12),(14,22),(14,24),(16,8)}
                if site != ('lower','0.0'):
                    expected.update({(16,6),(16,18)})
                actual = {(ends('original',i)[1],ends('original',j)[1]) for i,j,s in links}
                self.assertEqual((actual,n),(expected,2))
                self.assertEqual(len(expected),int(row['count']))
                self.assertEqual(projected(bound,'h',root),12*(root-D))
            if site[0]=='narrow':
                old, = group('prior',case,'combined')
                self.assertEqual(projected(old,'fixed_order',R),12*(D+R))
                new, = group('contacts',case,'combined')
                self.assertEqual((new['second_a'],new['second_b']),('16','1'))
                self.assertEqual(projected(new,'h',R),12*R)

    def test_which_orders_need_interior_errors(self):
        signed = [r for r in data('orders') if r['circulation_link']]
        self.assertEqual(Counter((r['problem'], r['corner'],
                                  projected(r,'h',R)==projected(r,'spacing',R))
                                 for r in signed),
                         {('pairs','0',False):199, ('pairs','1',False):1,
                          ('pairs','1',True):177, ('original','0',False):9,
                          ('original','1',True):40})
        self.assertEqual({r['corner'] for r in data('contacts')},{'1'})
        self.assertEqual(sum(r['best']=='0' for r in signed),168)
        self.assertEqual(sum(r['position_orders']=='same both' for r in data('thresholds')),5218)
        self.assertEqual(sum(bool(r['allowed']) for r in data('search')),39)
        self.assertFalse(any(r['rejected'] for r in data('search')))


if __name__ == '__main__':
    unittest.main()
