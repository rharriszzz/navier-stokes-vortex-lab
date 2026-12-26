"""R398. Verify the archive by independent bounds, subset enumeration and substitutions."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
from math import gcd
import unittest

from tests.test_ring_consistent_archive import bank, form, links as prior
from tests.test_ring_gain_archive import DOCS, ROOT, SIDES, table
from tests.test_ring_order_archive import PROBLEMS, ids, records
from tests.test_ring_parity_archive import key

NAMES = ('x', 'z', 'r1', 'r2', 'r3', 'r4', *('e%d%d'%e for e in combinations(range(5), 2)))
SITES = tuple(dict.fromkeys(key(r) for r in table('assignments', 394)))
CASES = tuple(product(PROBLEMS, SITES))


@cache
def data(t):
    return table(t, 398)


def tag(r):
    return r['problem'], key(r)


@cache
def block(t, case, side=None):
    return [r for r in data(t) if tag(r)==case and (side is None or r['side']==side)]


@cache
def equations(case, side):
    return {int(r['equation']): ids(r['coefficients']) for r in block('equations', case, side)}


@cache
def labels(case):
    return {int(r['link']): r for r in block('links', case)}


@cache
def radii(case, side):
    return [bank()[case[1], side, k] for k in NAMES]


def bounds(row, terms):
    endpoints = [sorted((v*(x-4*q), v*(x+4*q))) for v, (x,q) in zip(row, terms, strict=True)]
    return tuple(map(sum, zip(*endpoints, strict=True)))


def dot(a, b):
    return sum((x*y for x, y in zip(a,b,strict=True) if x), F(0))


def weighted(a, u, b, v):
    return [u*x+v*y for x, y in zip(a, b, strict=True)]


def read(s):
    return list(map(F,s.split()))


def reading(case, i, side, x):
    z = form(case[0], i, side)
    return dot([z[k] for k in NAMES], x)


@cache
def checks(case, side):
    return {(int(r['first']), int(r['second'])): int(r['possible']) for r in block('ranges', case, side)}


@cache
def group(case, side, mode):
    return {int(r['family']): frozenset(ids(r['equations'])) for r in block('families', case, side)
            if r['kind']==mode}


def mask(items):
    return sum(1 << (i-1) for i in items)


def expand(universe, forbidden):
    # Enumerate all subsets that contain no forbidden pair or triple.
    ok = {0}
    for i in universe:
        bit = mask((i,))
        relevant = [f^bit for f in forbidden if f & bit]
        ok.update([v|bit for v in ok if all(v&f != f for f in relevant)])
    return ok


def subsets(value):
    current = value
    while current:
        yield current
        current = (current-1)&value
    yield 0


class Evidence(unittest.TestCase):
    def test_manifest(self):
        folder = DOCS/'r398'
        for name, expected in [('PLAN.md', '22ebbdf36e13919b52e4481efb4884c2d8fde361d19b5918e385b781e71783ce'),
                               ('inputs.sha256', '94e8ae8da9f8222fb53ddfc72c043ff5a03287e3c9e89d21fbbc1255c61ae540')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), expected)
        inputs = [v.split() for v in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(inputs), len({k for h, k in inputs})), (574,574))
        for h, k in inputs:
            self.assertEqual(sha256((ROOT/k).read_bytes()).hexdigest(), h)

    def test_inventory(self):
        counts = dict(links=426, equations=127, ranges=647, families=108, exclusions=4,
                      pairs=18297, bounds=94, readings=572, summary=22)
        self.assertEqual({f.stem:len(data(f.stem)) for f in (DOCS/'r398').glob('*.csv')}, counts)
        self.assertEqual(sum(counts.values()), 20297)
        self.assertEqual({tag(r) for r in data('summary')}, set(CASES)|set(product(PROBLEMS,[('all','')])))
        for t in counts:
            if t != 'summary':
                self.assertTrue(all(tag(r) in CASES for r in data(t)))

    def test_all_source_links(self):
        for case in CASES:
            p, site = case
            saved = labels(case)
            reference = {e:r for e,r in prior(p).items() if key(r)==site and int(r['signed'])}
            self.assertEqual(set(saved), set(range(1,len(reference)+1)))
            self.assertEqual(len(saved),len(block('links',case)))
            self.assertEqual({(int(r['alert']),int(r['accurate'])) for r in saved.values()},set(reference))
            for side in SIDES:
                rows = equations(case,side)
                self.assertEqual(set(rows),{int(r[side]) for r in saved.values()})
                self.assertEqual(len({tuple(a) for a in rows.values()}), len(rows))
                for r in saved.values():
                    i,j = int(r['alert']),int(r['accurate'])
                    old = reference[i,j]
                    names = set(old['consistent'].split()) & ({'same','both'} if p=='pairs' else {'same'})
                    self.assertEqual(names,{r['orientation']})
                    a,b = form(p,i,side),form(p,j,side)
                    d = 1 if r['orientation']=='same' else -1
                    diff = [a[k]-d*b[k] for k in NAMES]
                    v = rows[int(r[side])]
                    scale = gcd(*diff)*next((1 if x>0 else -1 for x in diff if x),0)
                    self.assertEqual(diff,[scale*x for x in v])
                    self.assertEqual(gcd(*v),int(bool(scale)))

    def test_every_conditional_interval(self):
        for case,side in product(CASES, SIDES):
            forms = equations(case,side)
            terms = radii(case,side)
            rows = block('ranges',case,side)
            self.assertEqual(len(checks(case,side)),len(rows))
            self.assertEqual(set(checks(case,side)),set(combinations_with_replacement(forms,2)))
            for r in rows:
                a, b = [forms[int(r[k])] for k in ('first','second')]
                # On a·x=0 every b−t a gives b·x. Test all breakpoints of its support.
                slopes = {F(y,x) for x,y in zip(a,b,strict=True) if x} | {F(0)}
                projections = [bounds(weighted(b,1,a,-t),terms) for t in slopes]
                lo,hi = max(x for x,_ in projections),min(x for _,x in projections)
                self.assertEqual((lo,hi),(F(r['low']),F(r['high'])))
                self.assertLessEqual(lo,hi)
                self.assertEqual(int(r['possible']),lo<=0<=hi)
                if lo<=0<=hi:
                    x = read(r['values'])
                    self.assertEqual((dot(a,x),dot(b,x)),(0,0))
                    self.assertTrue(all(abs(y-h)<=4*q for y,(h,q) in zip(x,terms,strict=True)))
                    self.assertFalse(r['u']+r['v']+r['gap'])
                else:
                    row = weighted(a,int(r['u']),b,int(r['v']))
                    self.assertEqual(bounds(row,terms)[0],F(r['gap']))
                    self.assertGreater(F(r['gap']),0)
                    self.assertFalse(r['values'])

    def test_all_link_pairs(self):
        for case in CASES:
            lookup = labels(case)
            comparisons = block('pairs',case)
            self.assertEqual([(int(r['first']),int(r['second'])) for r in comparisons],
                             list(combinations(lookup,2)))
            for r in comparisons:
                a,b = [lookup[int(r[k])] for k in ('first','second')]
                disjoint = a['alert']!=b['alert'] and a['accurate']!=b['accurate']
                self.assertEqual(disjoint, int(r['disjoint']))
                for side in SIDES:
                    e = tuple(sorted((int(a[side]),int(b[side]))))
                    self.assertEqual(checks(case,side)[e],int(r[side]))
                self.assertEqual(int(r['possible']),int(r['facing'])*int(r['far']))

    def test_triple_exclusions(self):
        for r in data('exclusions'):
            case, side = tag(r), r['side']
            eq = equations(case,side)
            triple,weights = ids(r['equations']),ids(r['weights'])
            self.assertEqual(len(set(triple)),3)
            self.assertTrue(all(checks(case,side)[e] for e in combinations(triple,2)))
            row = [dot(weights,column) for column in zip(*(eq[i] for i in triple),strict=True)]
            self.assertEqual(bounds(row,radii(case,side))[0],F(r['gap']))
            self.assertGreater(F(r['gap']),0)

    def test_exact_cover_of_all_subsets(self):
        for case, side in product(CASES,SIDES):
            broken = {mask(pair) for pair,yes in checks(case,side).items() if not yes}
            for mode in ('pairwise','joint'):
                if mode=='joint':
                    broken.update(mask(ids(r['equations'])) for r in block('exclusions',case,side))
                valid = expand(equations(case,side),broken)
                saved = list(group(case,side,mode).values())
                represented = {s for family in saved for s in subsets(mask(family))}
                self.assertEqual(len(valid ^ represented),0)
                self.assertTrue(all(not a <= b and not b <= a for a,b in combinations(saved,2)))

    def test_simultaneous_values(self):
        for case,side in product(CASES,SIDES):
            terms = radii(case,side)
            for r in block('families',case,side):
                if r['kind']=='pairwise':
                    self.assertFalse(r['values'])
                    continue
                values = read(r['values'])
                self.assertTrue(all(abs(x-h)<=4*q for x,(h,q) in zip(values,terms,strict=True)))
                active = {i for i,a in equations(case,side).items() if not dot(a,values)}
                self.assertEqual(active,set(ids(r['equations'])))
                self.assertFalse(any(values[6:]))
                for v in labels(case).values():
                    a,b = [reading(case,int(v[k]),side,values) for k in ('alert','accurate')]
                    equal = a == (b if v['orientation']=='same' else -b)
                    self.assertEqual(equal, int(v[side]) in active)


def family_id(r):
    return r['kind'], r['facing'], r['far']


class Counts(unittest.TestCase):
    def test_all_matchings_and_covers(self):
        for case in CASES:
            events = labels(case)
            entries = block('bounds',case)
            cells = {('individual','','')}
            for k in ('pairwise','joint'):
                cells.update((k,str(i),str(j)) for i,j in product(*(group(case,s,k) for s in SIDES)))
            self.assertEqual(len(entries),len(cells))
            self.assertEqual(set(map(family_id, entries)),cells)
            for r in entries:
                k = r['kind']
                active = set(events)
                if k!='individual':
                    for s in SIDES:
                        eligible = group(case,s,k)[int(r[s])]
                        active &= {i for i,t in events.items() if int(t[s]) in eligible}
                self.assertEqual(ids(r['links']),sorted(active))
                self.assertEqual(len(active),int(r['count']))
                chosen = ids(r['matching'])
                self.assertTrue(set(chosen)<=active)
                self.assertEqual(len(chosen),int(r['disjoint']))
                a,b = set(ids(r['cover_alert'])),set(ids(r['cover_accurate']))
                self.assertEqual(len(a)+len(b),len(chosen))
                self.assertTrue(all(int(events[i]['alert']) in a or int(events[i]['accurate']) in b for i in active))
                self.assertEqual(len({events[i][s] for i in chosen for s in ('alert','accurate')}),2*len(chosen))

    def test_substitution_into_each_original_reading(self):
        for case in CASES:
            lookup = labels(case)
            values = {(s,r['family']):read(r['values']) for s in SIDES for r in block('families',case,s)
                      if r['kind']=='joint'}
            expected = {}
            for r in block('bounds',case):
                if r['kind']=='joint':
                    for j in ids(r['links']):
                        expected[r['facing'],r['far'],j] = j in ids(r['matching'])
            for r in block('readings',case):
                j = int(r['link'])
                entry = lookup[j]
                self.assertEqual(int(r['selected']),expected.pop((r['facing_family'],r['far_family'],j)))
                for s in SIDES:
                    x = values[s,r[s+'_family']]
                    a,b = [reading(case,int(entry[k]),s,x) for k in ('alert','accurate')]
                    self.assertEqual(F(r[s]),a)
                    self.assertEqual(F(r[s]),b if entry['orientation']=='same' else -b)
            self.assertFalse(expected)

    def test_all_summary_rows(self):
        for case in CASES:
            summary, = block('summary',case)
            pairs = block('pairs',case)
            counts = Counter((int(r['facing']),int(r['far'])) for r in pairs)
            self.assertEqual((int(summary['checked']),int(summary['possible'])),(len(pairs),counts[1,1]))
            self.assertEqual([int(summary[v]) for v in ['facing_only','far_only','both']],
                             [counts[0,1],counts[1,0],counts[0,0]])
            disjoint = [r for r in pairs if int(r['disjoint'])]
            self.assertEqual(int(summary['disjoint']),len(disjoint))
            self.assertEqual(int(summary['disjoint_possible']),sum(int(r['possible']) for r in disjoint))
            for k in ('individual','pairwise','joint'):
                records_ = [r for r in block('bounds',case) if r['kind']==k]
                for col, suffix in [('count','links'),('disjoint','disjoint')]:
                    field = ('individual' if col=='count' else 'separate') if k=='individual' else k+'_'+suffix
                    self.assertEqual(int(summary[field]),max(int(r[col]) for r in records_))
        for p in PROBLEMS:
            row, = block('summary',(p,('all','')))
            for field in list(row)[3:]:
                self.assertEqual(int(row[field]),sum(int(block('summary',(p,site))[0][field]) for site in SITES))

    def test_four_records_on_wide(self):
        case = 'pairs', ('wide','0.0')
        subset = {1,4,6,7}
        allowed = [r for r in block('pairs',case) if {int(r['first']),int(r['second'])}<=subset]
        self.assertEqual(len(allowed),6)
        self.assertTrue(all(int(r['disjoint']) and int(r['possible']) for r in allowed))
        self.assertFalse(any(subset<=set(ids(r['links'])) for r in block('bounds',case) if r['kind']=='joint'))
        self.assertEqual({int(labels(case)[i]['facing']) for i in subset},{1,3,5,6})

    def test_two_objectives(self):
        case = 'pairs', ('wide','0.5')
        values = [(int(r['count']),int(r['disjoint'])) for r in block('bounds',case) if r['kind']=='joint']
        self.assertEqual(set(values),{(4,2),(3,3),(2,1)})
