"""R402 independent checks using archived records and the standard library alone.

Enumerate the full coordinate boxes at their vertices. Recover h from
direct differences of the two readings. At each map minimum regroup all
readings under every corner and circulation product. No production
contact, clique or matching code enters this calculation.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from math import gcd
from typing import NamedTuple
import unittest

from tests.test_ring_coexist_archive import CASES, SITES, block, tag
from tests.test_ring_contact_archive import (FIELDS, MODES, ORDERS, ends, first as old_first,
                                             group as old_group, lookup, possibilities as previous, products)
from tests.test_ring_gain_archive import DOCS, ROOT, SIDES, table
from tests.test_ring_order_archive import PROBLEMS, ids, records
from tests.test_ring_separation_archive import (D, R, assignments, classes, coordinates, extrema,
                                                movement, position, rebuild)


NAMES = ('u0','u1','u2','u3','u4','v0','v1','v2','v3','v4')
OFFSETS = ((0,0), (-1,0), (1,0), (0,-1), (0,1))
SIGNS = {o:s for s,o in ORDERS.items()}


@cache
def data(name):
    return table(name, 402)


@cache
def group(name, case, mode=None):
    return [r for r in data(name) if tag(r) == case and (mode is None or r['measurement'] == mode)]


@cache
def corners(p):
    return [v for v in product((-1,1), repeat=10) if p == 'pairs' or v[0] == v[5]]


@cache
def indices(site, t):
    # Identify saved coordinates by their actual x,z displacements.
    x, z, w, r = coordinates()[site, str(t)]
    return OFFSETS.index((x,z)), 5+OFFSETS.index((w,r))


@cache
def path(case, i):
    return (*indices(case[1], ends(case[0], i)[0]), *indices(case[1], ends(case[0], i)[1]))


def change(trace, v):
    f, b, g, c = trace
    return (v[g]-v[f]) - (v[c]-v[b])


@cache
def shifts(p, trace):
    return tuple(change(trace, v) for v in corners(p))


@cache
def support(p, trace_a, trace_b, s, increasing):
    a, b = shifts(p, trace_a), shifts(p, trace_b)
    differences = [x - s*y for x, y in zip(a, b, strict=True)]
    lo, hi = min(differences), max(differences)
    if lo != -hi or hi <= 0:
        raise ValueError('unexpected spacing range')
    needed = hi if increasing else lo
    winners = frozenset(k for k, d in enumerate(differences) if d == needed)
    # A coordinate is forced exactly when it is constant among all winners.
    forced = tuple(v[0] if min(v) == max(v) else 0
                   for v in zip(*(corners(p)[k] for k in winners), strict=True))
    free = forced.count(0) - int(p == 'original' and forced[0] == 0)
    if len(winners) != 2**free:
        raise ValueError('not all completions attain the bound')
    return hi, winners, forced


def reported(case, i, h, v):
    # h has units 1/(24 D), while readings use 1/(48 D) µm.
    return 24*position(case[0], i) + h*change(path(case, i), v)


class Hit(NamedTuple):
    weight: int
    h: int
    winners: frozenset
    forced: tuple
    common: int


@cache
def possibilities(case):
    p = case[0]
    orders = (1,-1) if p == 'pairs' else (1,)
    result = {}
    for i, j in product(*classes(case)):
        options = result[i,j] = {}
        for s in orders:
            gap = position(p,i) - s*position(p,j)
            w, winners, forced = support(p, path(case,i), path(case,j), s, gap < 0)
            h, rem = divmod(24*abs(gap), w)
            common = reported(case,i,h,forced)
            if not h or rem or common != s*reported(case,j,h,forced):
                raise ValueError('unattained corner bound')
            options[s] = Hit(w, h, winners, forced, common)
    return result


@cache
def minima(case, mode):
    flow = rebuild(case)[1]
    result = {}
    for pair, options in possibilities(case).items():
        allowed = [s for s in options if mode == 'position' or flow.get(pair) == s]
        if allowed:
            result[pair] = min(options[s].h for s in allowed)
    return result


@cache
def first(case, mode):
    flow = rebuild(case)[1]
    h = min(minima(case, mode).values(), default=None)
    ties = {(i,j,s):c for (i,j), options in possibilities(case).items()
            for s,c in options.items() if c.h == h and (mode == 'position' or flow.get((i,j)) == s)}
    return h, ties


def assignment(r):
    minus, plus = r['minus'].split(), r['plus'].split()
    if (len(minus+plus) != len(set(minus+plus)) or not set(minus+plus) <= set(NAMES)
            or minus != sorted(minus) or plus != sorted(plus)):
        raise ValueError('bad coordinate list')
    v = tuple(int(k in plus)-int(k in minus) for k in NAMES)
    if r['problem'] == 'original' and v[0] != v[5]:
        raise ValueError('original spacing error')
    return v


def ordered(r):
    return int(r['alert']), int(r['accurate']), SIGNS[r['order']]


class Exact(unittest.TestCase):
    def check_length(self, r, name, n, scale=24):
        x, z, d, text = (r[name+s] for s in ('_x','_z','_den','_um'))
        if n is None:
            self.assertEqual((x,z,d,text), ('','','',''))
            return
        x, z, d = int(x), int(z), int(d)
        self.assertGreater(d, 0)
        self.assertEqual((gcd(x,z,d), scale%d), (1,0))
        self.assertLessEqual(max(abs(x),abs(z))*(scale//d), 480)
        self.assertEqual((x*D+z*R)*(scale//d), n)
        for root in (R,R+1):
            self.assertEqual(round(F((x*D+z*root)*10**9, d*D)), F(text)*10**9)
        self.assertRegex(text, r'^-?\d+\.\d{9}$')

    def test_manifest_and_plan(self):
        folder = DOCS/'r402'
        for name, digest in [('PLAN.md', '28354410537d8d785fe270e9f1db19ecbb86eb5d2105f28fb825139e6615cbd7'),
                             ('inputs.sha256', '2431d02bff25b65b2bde1bbbd898097594f88fe3f104d310d4ff81e83d50c8f2')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        files = [line.split() for line in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(files),len({k for h,k in files})), (652,652))
        for h,k in files:
            self.assertEqual(sha256((ROOT/k).read_bytes()).hexdigest(), h)

    def test_enclosure_and_saved_coordinates(self):
        # In 1/48 µm a reading has coefficients at most 24*4 + 4*96.
        # Even a difference between readings cannot cross a rational
        # boundary anywhere in this enclosure of sqrt(3).
        self.assertTrue(R*R < 3*D*D < (R+1)**2)
        for z in range(1, 961):
            self.assertLess((z*R//D)*D, z*R)
            self.assertLess(z*(R+1), (z*R//D+1)*D)
        for site in SITES:
            for t in range(25):
                f, b = indices(site,t)
                self.assertEqual(5*f+b-5, t)
        for p, n in [('pairs',1024), ('original',512)]:
            self.assertEqual(len(corners(p)), n)
            for v in corners(p):
                e = [v[f]-v[b] for f,b in product(range(5),range(5,10))]
                self.assertLessEqual(max(map(abs,e)), 2)
                if p == 'original':
                    self.assertEqual(e[0], 0)

    def test_all_order_bounds_and_inclusion(self):
        count = 0
        for case in CASES:
            p = case[0]
            flow = rebuild(case)[1]
            self.assertEqual(set(lookup(case)), set(flow))
            todo = dict(possibilities(case))
            for r in group('thresholds', case):
                pair = int(r['alert']), int(r['accurate'])
                options = todo.pop(pair)
                for s, order in ORDERS.items():
                    if s not in options:
                        self.assertEqual(r[order+'_weight'], '')
                        continue
                    c = options[s]
                    earlier = previous(case)[pair][s]
                    self.assertEqual(int(r[order+'_weight']), c.weight)
                    self.assertLessEqual(c.weight, 2*earlier.weight)
                    self.assertGreaterEqual(c.h, 3*earlier.h)
                    # Evaluate both R401 readings with the induced errors.
                    e = [c.forced[f]-c.forced[b] for f,b in product(range(5),range(5,10))]
                    self.assertLessEqual(max(map(abs,e)), 2)
                    for i, sign in zip(pair, (1,s), strict=True):
                        start, end = ends(p,i)
                        self.assertEqual(24*position(p,i)+c.h*(e[end]-e[start]), sign*c.common)
                    count += 1
                h = minima(case,'position')[pair]
                self.check_length(r, 'position', h)
                self.assertEqual(r['position_orders'].split(), [ORDERS[s] for s,c in options.items() if c.h==h])
                self.assertEqual(r['combined_order'], ORDERS.get(flow.get(pair), ''))
                self.assertEqual(r['circulation_link'], str(lookup(case).get(pair,'')))
                self.check_length(r, 'combined', minima(case,'combined').get(pair))
            self.assertFalse(todo)
        self.assertEqual((len(data('thresholds')), count), (16305, 31230))

    def test_prior_contacts_and_possible_order_changes(self):
        for case, mode in product(CASES, MODES):
            old_h, old_hits = old_first(case,mode)
            todo = dict(old_hits)
            h, ties = first(case,mode)
            current = minima(case,mode)
            previous_links = {}
            for r in old_group('contacts',case,mode):
                previous_links[ordered(r)] = r['link']
            for r in group('prior',case,mode):
                i,j,s = key = ordered(r)
                pair = i,j
                a, b = todo.pop(key), possibilities(case)[pair][s]
                self.assertEqual(r['prior_link'], previous_links[key])
                self.assertEqual((int(r['prior_weight']), int(r['weight'])), (a.weight,b.weight))
                self.check_length(r, 'prior', 3*old_h)
                self.check_length(r, 'fixed_order', b.h)
                self.check_length(r, 'best', current[pair])
                self.assertEqual(int(r['at_first']), current[pair] == h)
                self.assertEqual(assignment(r), b.forced)
            self.assertFalse(todo)
            summary, = group('summary',case,mode)
            self.check_length(summary, 'prior', None if old_h is None else 3*old_h)
            flow = rebuild(case)[1]
            old = previous(case)
            equal = 0
            for pair, n in current.items():
                earlier = min(c.h for s,c in old[pair].items() if mode=='position' or s==flow[pair])
                equal += n == 3*earlier
            self.assertEqual((int(summary['unchanged']), int(summary['delayed'])), (equal,len(current)-equal))
            before = {(i,j) for i,j,s in old_hits}
            after = {(i,j) for i,j,s in ties}
            self.assertEqual((int(summary['prior_links']), int(summary['retained'])),
                             (len(before),len(before & after)))
        self.assertEqual(len(data('prior')), 205)

    def test_all_first_ties_and_reported_values(self):
        count = 0
        for case, mode in product(CASES, MODES):
            p = case[0]
            h, ties = first(case,mode)
            row, = group('summary',case,mode)
            self.check_length(row, 'h', h)
            remaining, seen = dict(ties), {}
            for r in group('contacts',case,mode):
                i,j,s = key = ordered(r)
                c = remaining.pop(key)
                self.assertEqual(int(r['link']), seen.setdefault((i,j), len(seen)+1))
                self.assertEqual(r['circulation_link'], str(lookup(case).get((i,j),'')))
                self.assertEqual(ends(p,i)+ends(p,j), tuple(int(r[k]) for k in
                                 ('first_a','second_a','first_b','second_b')))
                a, b = (movement(records(p)[t]) for t in (i,j))
                x,z,y,w = (u-s*v for u,v in zip(a,b,strict=True))
                self.assertEqual((int(r['dx']), int(r['dz'])), (x-y,z-w))
                self.assertEqual(int(r['weight']), c.weight)
                self.check_length(r, 'h', c.h)
                self.check_length(r, 'common', c.common, 48)
                self.assertEqual(assignment(r), c.forced)
                for k, val in enumerate(c.forced):
                    if val:
                        v = list(c.forced)
                        if p == 'original' and k in (0,5):
                            v[0] = v[5] = 0
                        else:
                            v[k] = 0
                        self.assertNotEqual(reported(case,i,h,v), s*reported(case,j,h,v))
                count += 1
            self.assertFalse(remaining)
            self.assertEqual(len(seen), int(row['individual']))
            self.assertEqual(int(row['compared']), len(possibilities(case)))
            self.assertEqual(int(row['eligible']), len(minima(case,mode)))
        self.assertEqual(count, len(data('contacts')))

    def test_totals_and_summation_domains(self):
        self.assertEqual((len(data('totals')), len(data('summary'))), (4,40))
        for p, mode in product(PROBLEMS, MODES):
            row, = [r for r in data('totals') if (r['problem'],r['measurement']) == (p,mode)]
            maps = [(first((p,site),mode)[0], group('summary',(p,site),mode)[0]) for site in SITES]
            self.assertEqual(int(row['maps']), len(maps))
            for k in ('compared','eligible','unchanged','delayed','prior_links','retained'):
                self.assertEqual(int(row[k]), sum(int(r[k]) for h,r in maps))
            h = min(n for n,r in maps if n is not None)
            self.check_length(row, 'h', h)
            for prefix, col, which in [('first_', 'first_maps', lambda n:n == h),
                                       ('own_', 'with_contact', lambda n:n is not None)]:
                rows = [r for n,r in maps if which(n)]
                self.assertEqual(len(rows), int(row[col]))
                for k in FIELDS:
                    self.assertEqual(int(row[prefix+k]), sum(int(r[k]) for r in rows))

    def test_lower_bounds_by_maximum_correction(self):
        groups = defaultdict(dict)
        for case in CASES:
            p = case[0]
            circulation = rebuild(case)[1]
            for (i,j), options in possibilities(case).items():
                for s,c in options.items():
                    gap = abs(position(p,i)-s*position(p,j))
                    groups[p,'position',c.weight][i,j,s] = gap,c.h
                    if circulation.get((i,j)) == s:
                        groups[p,'combined',c.weight][i,j,s] = gap,c.h
        self.assertEqual((len(groups),len(data('support'))), (12,12))
        for r in data('support'):
            w = int(r['weight'])
            entries = groups.pop((r['problem'],r['measurement'],w))
            gap, h = min(entries.values())
            self.assertEqual(len(entries), int(r['orders']))
            self.assertEqual(entries[ordered(r)], (gap,h))
            self.assertEqual(sum(g==gap for g,k in entries.values()), int(r['at_minimum']))
            self.assertEqual(24*gap, h*w)
            self.check_length(r, 'gap', 12*gap)
            self.check_length(r, 'h', h)
        self.assertFalse(groups)

    def test_unchanged_groups_and_no_missing_records(self):
        for p, counts in [('pairs',(146,1023,1831)), ('original',(100,138,12))]:
            used = [{int(r[k]) for r in data('thresholds') if r['problem']==p} for k in ('alert','accurate')]
            self.assertEqual(used, [{i for i,r in records(p).items() if r['group']==g}
                                    for g in ('alert','accurate')])
            self.assertEqual((len(used[0]),len(used[1]),len(set(records(p))-set.union(*used))), counts)
        self.assertEqual({i for i,r in records('original').items() if r['group']=='open'}, {7,19})


def active(ties, flow):
    return {(i,j,s):c for (i,j,s),c in ties.items()
            if not flow or flow[i] == tuple(s*x for x in flow[j])}


def prepare(case, flow):
    """Index exact signed circulation tuples once for fast direct regrouping."""
    p = case[0]
    codes = {}
    def entry(i):
        pair = flow.get(i, ())
        code = codes.setdefault(pair, len(codes))
        opposite = codes.setdefault(tuple(-x for x in pair), len(codes))
        # Pick the smaller circulation code. Break a zero-flow tie using the spacing.
        sign = 1 if p == 'original' else (code < opposite) - (code > opposite)
        label = code if sign >= 0 else opposite
        trace = path(case,i)
        base = 24*position(p,i)
        return i, label, sign, trace, base, shifts(p, trace)
    return tuple([entry(i) for i in items] for items in classes(case))


def regroup(entries, h, corner=None, v=None):
    """Group actual readings. Count disjoint links as the minority size in each bin."""
    bins = {}
    for side, items in enumerate(entries):
        for i, label, sign, trace, base, increments in items:
            y = base + h*(increments[corner] if v is None else change(trace, v))
            key = label, sign*y if sign else abs(y)
            if key not in bins:
                bins[key] = ([],[])
            bins[key][side].append(i)
    edges = set()
    n = 0
    for left, right in bins.values():
        if left and right:
            edges.update(product(left, right))
            n += min(len(left),len(right))
    return edges, n


def complete_sets(enabled, p):
    # Do not infer compatibility from pairs. Try the entire assignment
    # on every order and return every inclusion-maximal set found.
    candidates = {frozenset(key for key,c in enabled.items() if t in c.winners)
                  for t in range(len(corners(p)))}
    return {a for a in candidates if not any(a < b for b in candidates)}


class Certificates(unittest.TestCase):
    def proof(self, r, links, edges):
        self.assertEqual(ids(r['links']), sorted(links[e] for e in edges))
        self.assertEqual(int(r['count']), len(edges))
        matching = ids(r['matching'])
        n = int(r['disjoint'])
        self.assertEqual(len(matching), n)
        chosen = [e for e in edges if links[e] in matching]
        self.assertEqual(len(chosen), n)
        self.assertEqual(len({i for pair in chosen for i in pair}), 2*n)
        a,b = ids(r['cover_alert']), ids(r['cover_accurate'])
        self.assertEqual((len(a)+len(b), len(set(a+b))), (n,n))
        self.assertTrue(set(a) <= {i for i,j in edges} and set(b) <= {j for i,j in edges})
        self.assertTrue(all(i in a or j in b for i,j in edges))
        return len(edges), n

    def test_joint_bounds_by_regrouping_every_corner(self):
        total = 0
        for case, mode in product(CASES, MODES):
            p = case[0]
            limit, ties = first(case, mode)
            h = limit or 0
            links = {ordered(r)[:2]:int(r['link']) for r in group('contacts',case,mode)}
            individual = {(i,j) for i,j,s in ties}
            self.assertEqual(set(links), individual)
            rows = group('bounds',case,mode)
            summary, = group('summary',case,mode)
            row, = [r for r in rows if r['kind']=='individual']
            self.assertFalse(row['facing'] + row['far'] + row['minus'] + row['plus'])
            self.assertEqual(self.proof(row, links, individual),
                             (int(summary['individual']),int(summary['separate'])))
            total += 1
            scores, all_corners, covered = [], set(), set()
            for pair, flow in products(case,mode):
                enabled = active(ties, flow)
                expected = complete_sets(enabled, p)
                entries = prepare(case, flow)
                for k in range(len(corners(p))):
                    edges, n = regroup(entries, h, corner=k)
                    self.assertEqual(edges, {(i,j) for (i,j,s),c in enabled.items() if k in c.winners})
                    all_corners.add((len(edges),n))
                for r in rows:
                    if r['kind'] != 'joint' or (r['facing'],r['far']) != pair:
                        continue
                    v = assignment(r)
                    attained = frozenset((i,j,s) for i,j,s in enabled
                                         if reported(case,i,h,v) == s*reported(case,j,h,v))
                    self.assertIn(attained, expected)
                    expected.remove(attained)
                    covered.update(attained)
                    for t in range(10):
                        needs = {enabled[key].forced[t] for key in attained} - {0}
                        self.assertEqual(needs, {v[t]} if v[t] else set())
                    # Substitute the induced spacing errors under the R401 rules as well.
                    e = [v[f]-v[b] for f,b in product(range(5),range(5,10))]
                    self.assertLessEqual(max(map(abs,e)), 2)
                    for i,j,s in attained:
                        a,b = ends(p,i)
                        c,d = ends(p,j)
                        self.assertEqual(24*position(p,i) + h*(e[b]-e[a]),
                                         s*(24*position(p,j) + h*(e[d]-e[c])))
                    edges, n = regroup(entries, h, v=v)
                    self.assertEqual(edges, {(i,j) for i,j,s in attained})
                    score = self.proof(r, links, edges)
                    self.assertEqual(n, score[1])
                    scores.append(score)
                    total += 1
                self.assertFalse(expected)
            self.assertEqual(covered, set(ties))
            self.assertEqual(extrema(scores), extrema(all_corners))
            self.assertEqual(extrema(scores), tuple(int(summary[k]) for k in FIELDS[2:]))
        self.assertEqual(total, len(data('bounds')))

    def test_compatibility_and_circulation_exclusions(self):
        examined = 0
        for case, mode in product(CASES, MODES):
            ties = first(case, mode)[1]
            by_number = {(r['link'],r['order']):ordered(r) for r in group('contacts',case,mode)}
            todo = {frozenset(pair) for pair in combinations(ties,2)}
            banks = {'/'.join(k):active(ties,flow) for k,flow in products(case,mode) if flow}
            pairwise = {frozenset((int(r['first']),int(r['second']))):r for r in block('pairs',case)}
            for r in group('compatibility',case,mode):
                keys = [by_number[r[k],r[k+'_order']] for k in ('first','second')]
                todo.remove(frozenset(keys))
                a, b = (ties[key] for key in keys)
                opposing = [k for k,x,y in zip(NAMES,a.forced,b.forced,strict=True) if x*y<0]
                self.assertEqual(r['opposed'].split(), opposing)
                same_coordinates = bool(a.winners & b.winners)
                self.assertEqual(same_coordinates, not opposing)
                common = [k for k, bank in banks.items() if all(key in bank for key in keys)]
                self.assertEqual(r['circulation_products'].split(), common)
                if mode == 'combined':
                    link_pair = frozenset(lookup(case)[key[:2]] for key in keys)
                    self.assertEqual(int(pairwise[link_pair]['possible']), bool(common))
                self.assertEqual(int(r['possible']), same_coordinates and (mode=='position' or bool(common)))
                examined += 1
            self.assertFalse(todo)
        self.assertEqual(examined, len(data('compatibility')))


class Report(unittest.TestCase):
    def test_thresholds_and_counts_on_every_map(self):
        # In units of 1/(24 D) µm.
        combined = {'lower':(12*R,24*R), 'upper':(None,None),
                    'narrow':(8*D,6*D), 'wide':(12*D,12*R)}
        for p, site in CASES:
            k = PROBLEMS.index(p)
            self.assertEqual(first((p,site),'position')[0], (6*D,6*(R-D))[k])
            self.assertEqual(first((p,site),'combined')[0], combined[site[0]][k])
        counts = {('pairs','position'):(10,29,10,29,10, 29,10,29,10),
                  ('pairs','combined'):(3,3,3,3,3, 10,10,10,10),
                  ('original','position'):(10,38,19,20,10, 38,19,20,10),
                  ('original','combined'):(3,3,3,3,3, 16,16,16,16)}
        for r in data('totals'):
            scores = [int(r[prefix+k]) for prefix in ('first_', 'own_') for k in FIELDS[:4]]
            self.assertEqual((int(r['first_maps']), *scores), counts.pop((r['problem'],r['measurement'])))
        self.assertFalse(counts)

    def test_shared_far_movement_on_narrow(self):
        for site in (s for s in SITES if s[0]=='narrow'):
            case = 'pairs',site
            h, ties = old_first(case,'combined')
            ((i,j,s),) = ties
            self.assertEqual((h, ends('pairs',i), ends('pairs',j),s), (R,(3,19),(23,24),1))
            c = possibilities(case)[i,j][s]
            self.assertEqual((c.h,c.weight,c.common), (12*R,2,-48*R))
            self.assertEqual(c.forced, (-1,0,0,1,0, 0,0,0,0,0))
            if site[1]=='0.0':
                self.assertEqual((i,j), (1285,1500))

    def test_new_first_match_on_narrow(self):
        for site in (s for s in SITES if s[0]=='narrow'):
            case = 'pairs',site
            h, ties = first(case,'combined')
            ((i,j,s),c), = ties.items()
            self.assertEqual((h,ends('pairs',i),ends('pairs',j),s), (8*D,(17,21),(0,23),1))
            self.assertEqual([position('pairs',r) for r in (i,j)], [2*D+2*R,2*R])
            self.assertEqual((c.weight,c.common), (6,24*D+48*R))
            self.assertEqual(c.forced, (-1,0,0,1,0, 1,1,-1,-1,0))
            self.assertEqual([change(path(case,k),c.forced) for k in (i,j)], [-3,3])
            self.assertEqual(previous(case)[i,j][s].h, 2*D)
            readings = assignments(case)
            flow = [readings[side,1][i] for side in SIDES]
            self.assertEqual(flow,[readings[side,1][j] for side in SIDES])
            if site[1]=='0.0':
                self.assertEqual((i,j,lookup(case)[i,j]), (1476,1223,82))
                self.assertEqual([round(f*10**6,9) for f in flow],
                                 [F('-636.770024851'),F('-210.223400674')])
                self.assertEqual([round(F(records('pairs')[r]['percent']),4) for r in (i,j)],
                                 [F('2.1406'),F('1.3500')])

    def test_original_reference_is_a_shared_unknown(self):
        for site in (s for s in SITES if s[0]=='narrow'):
            case = 'original',site
            h, ties = first(case,'combined')
            ((i,j,s),c), = ties.items()
            self.assertEqual((h,ends('original',i),ends('original',j),s), (6*D,(0,2),(0,18),1))
            self.assertEqual(c.forced, (1,0,0,-1,0, 1,0,-1,1,0))
            self.assertEqual(c.common,-12*D)
            self.assertTrue(all(corners('original')[k][0] == corners('original')[k][5] == 1
                                for k in c.winners))
            if site[1]=='0.0':
                self.assertEqual((i,j), (103,119))
                self.assertEqual([round(assignments(case)[side,1][i]*10**6,9) for side in SIDES],
                                 [0,F('-240.178569997')])

    def test_why_38_links_give_20_together(self):
        for site in SITES:
            case = 'original', site
            h, ties = first(case,'position')
            targets = {(ends('original',i)[1],ends('original',j)[1]): c for (i,j,s),c in ties.items()}
            groups = [{(16,12),(16,24)}]
            if site != ('lower','0.0'):
                groups.append({(14,6),(14,18)})
            self.assertEqual(set(targets), set.union(*groups))
            for group_ in groups:
                a,b = [targets[k] for k in group_]
                self.assertTrue(a.winners & b.winners)
            if len(groups)==2:
                for i,j in product(*groups):
                    self.assertFalse(targets[i].winners & targets[j].winners)
                    self.assertEqual(sum(x*y < 0 for x,y in
                                         zip(targets[i].forced, targets[j].forced, strict=True)), 2)
        conflicts = [r for r in data('compatibility') if r['possible']=='0']
        self.assertEqual(len(conflicts),36)
        self.assertEqual({(r['problem'],r['measurement']) for r in conflicts}, {('original','position')})

    def test_changes_of_order_and_exact_delay_factors(self):
        ratios, closest = Counter(), Counter()
        reversed_only = tied = forced = 0
        for case in CASES:
            p = case[0]
            flow = rebuild(case)[1]
            for (i,j), choices in possibilities(case).items():
                old = previous(case)[i,j]
                best = {s for s,c in choices.items() if c.h==minima(case,'position')[i,j]}
                earlier = {s for s,c in old.items() if c.h==min(v.h for v in old.values())}
                tied += len(best)==2
                reversed_only += best.isdisjoint(earlier)
                if (i,j) not in flow:
                    continue
                s = flow[i,j]
                forced += s not in best
                h = choices[s].h
                ratios[p,F(h,3*old[s].h)] += 1
                if p=='pairs' and abs(position(p,i)-s*position(p,j))==R:
                    closest[h] += 1
        self.assertEqual(ratios,{('pairs',1):42, ('pairs',F(4,3)):119, ('pairs',2):194,
                                 ('pairs',4):22, ('original',1):9, ('original',2):40})
        self.assertEqual(closest, {12*R:8})
        self.assertEqual((tied,reversed_only,forced), (984,2675,227))

    def test_first_position_only_pairs_need_one_shared_record(self):
        for site in SITES:
            h, ties = first(('pairs',site),'position')
            expected = {0,12} if site==('lower','0.0') else {0,6,12}
            self.assertEqual({(ends('pairs',i),ends('pairs',j),s) for i,j,s in ties},
                             {((11,19),(t,23),-1) for t in expected})
            self.assertTrue(frozenset.intersection(*(c.winners for c in ties.values())))
            self.assertEqual({(c.weight,c.common) for c in ties.values()}, {(8,-24*D-48*R)})
