"""R412. Exhaust the endpoint combinations to reconstruct every reported meaning.

Use only the standard library and earlier independent archive readers. Each
possible observed count is found by marking real pairs of drawings.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import unittest

from tests.test_ring_arrows_archive import eligible, grouped, sign
from tests.test_ring_clearance_archive import CUTS, directions, raw
from tests.test_ring_coexist_archive import CASES, SITES, tag
from tests.test_ring_components_archive import ANY, events, gaps, orders, probes
from tests.test_ring_contact_archive import MODES, ends
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_order_archive import PROBLEMS, ids, records
from tests.test_ring_reuse_archive import ordered
from tests.test_ring_separation_archive import classes, coordinates
from tests.test_ring_vertical_archive import indexed, region

REFS = ('none', 'lower', 'upper', 'equal', 'span')
OUTPUTS = ('three', 'certain', 'possible')
CELLS = {'fine': (F(1, 2), F(0)), 'A': (F(4, 5), F(0)), 'B': (F(4, 5), F(1, 2)),
         'C': (F(4, 5), F(3, 10)), 'unit': (F(1), F(0))}
SCOPES = tuple(product(PROBLEMS, (*SITES, ANY), MODES, REFS, OUTPUTS))


@cache
def data(name):
    return table(name, 412)


def scope(r):
    return *tag(r), r['measurement'], r['reference'], r['report']


def ref_value(ref, pattern):
    a, b = pattern
    return {'none': '', 'lower': str(a), 'upper': str(b), 'equal': str(int(a==b)), 'span': str(a+b)}[ref]


def vertical(vec):
    return max(abs(vec[1]), abs(vec[3]))


@cache
def marked(i, j, d, z):
    a, b = (coordinates()[SITES[0], str(t)] for t in (i, j))
    m = (raw(d, d/2), raw(d, z))*2
    v = tuple(g[y+1]-g[x+1] for g, x, y in zip(m, a, b, strict=True))
    truth = tuple(y-x for x, y in zip(a, b, strict=True))
    return tuple(map(sign, v)), vertical(v), vertical(truth)


@cache
def alternatives(d):
    """Inverse lookup by a direct scan over grid offsets and endpoint pairs."""
    result = defaultdict(set)
    for z in probes(events(d)):
        if z == d:
            continue
        pattern = gaps(raw(d, z))
        for problem in PROBLEMS:
            starts = range(25) if problem == 'pairs' else [0]
            observations = {marked(i, j, d, z)[1:] for i, j in product(starts, range(25))}
            for (n, length), ref in product(observations, REFS):
                result[problem, ref, ref_value(ref, pattern), n].add((pattern, length))
    return result


def report(possible, output):
    if output == 'three' and len(possible) > 1:
        return 'uncertain'
    yes = 2 in possible if output == 'possible' else possible == {2}
    return 'yes' if yes else 'no'


@cache
def observation(p, idx, key, ref):
    d, z = CELLS[key]
    signs, n, truth = marked(*ends(p, idx), d, z)
    value = ref_value(ref, gaps(raw(d, z)))
    options = alternatives(d)[p, ref, value, n]
    return signs, n, truth, {v for pat, v in options}


@cache
def matches(case, key, ref, output):
    p, site = case
    bad, good = classes(case)
    grouped_by_report = defaultdict(list)
    for j, s in product(good, (1, -1) if p == 'pairs' else (1,)):
        signs, n, truth, values = observation(p, j, key, ref)
        grouped_by_report[tuple(s*x for x in signs), report(values, output)].append((j, s))
    found = set()
    for i in bad:
        signs, n, truth, values = observation(p, i, key, ref)
        for j, s in grouped_by_report[signs, report(values, output)]:
            found.add(indexed()[case][i, j, s])
    return found


@cache
def pool(key, cell):
    p, site, mode, ref, output = key
    sites = SITES if site == ANY else (site,)
    return set.union(*(matches((p, m), cell, ref, output) for m in sites)) & eligible(p, site, mode)


class Grids(unittest.TestCase):
    def test_manifest_and_positions(self):
        folder = DOCS/'r412'
        for name, digest in [('PLAN.md', 'fa738b85a2ffdc27792f791e0d45ee7e62213f733e3ae4549d37dac2ec6d0bf8'),
                             ('inputs.sha256', 'e32301d54a391f6e91ea21cb4bba5cd069e53abca4fa6b7b7280a870452894e0')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        hashes = [s.split() for s in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(hashes), len({p for h, p in hashes})), (865, 865))
        for h, p in hashes:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(), h)
        for site, i in product(SITES, range(25)):
            self.assertEqual(coordinates()[site, str(i)], coordinates()[SITES[0], str(i)])

    def test_phase_membership(self):
        self.assertEqual(len(data('phases')), 5)
        for key, row in zip(CELLS, data('phases'), strict=True):
            self.assertEqual(row['cell'], key)
            d, z = CELLS[key]
            self.assertEqual((F(row['delta']), F(row['phase'])), (d, z))
            pat = gaps(raw(d, z))
            self.assertEqual((int(row['a']), int(row['b'])), pat)
            for ref in ('equal', 'span'):
                self.assertEqual(row[ref], ref_value(ref, pat))
            lo, hi = F(row['lower']), F(row['upper'])
            for t in probes(sorted({*events(d), lo%d, hi%d})):
                if t != d:
                    self.assertEqual(pat==gaps(raw(d, t)), any(lo < t+s <= hi for s in (-d,0,d)))

    def test_tie_sweep(self):
        for d in probes(CUTS):
            total = defaultdict(set)
            for z in probes(events(d)):
                if z == d:
                    continue
                pat = gaps(raw(d, z))
                a, b = pat
                self.assertLessEqual(abs(a-b), 1)
                self.assertEqual(a == b, (a+b)%2 == 0)
                total[a==b].add(a+b)
                if F(2, 3) < d < 1:
                    expected = ((1, 1) if z <= 3*d/2-1 or z > 1-d/2 else
                                (1, 2) if z > d/2 else (2, 1))
                    self.assertEqual(pat, expected)
            self.assertTrue(all(len(v) == 1 for v in total.values()))
            # Directly mark every ordered pair of vertical endpoints. Both
            # sides use this same set, so a maximum is one of the two values.
            book = defaultdict(set)
            for z in probes(events(d)):
                if z < d:
                    m = raw(d, z)
                    for i, j in product(range(3), repeat=2):
                        book[abs(m[i]-m[j])].add(abs(i-j))
            ambiguous = {n: v for n, v in book.items() if len(v) > 1}
            self.assertEqual(ambiguous, {2: {1, 2}} if F(2, 3) < d < 1 else {})

    def test_inverse_lookup(self):
        self.assertEqual(len(data('meanings')), 145)
        keys = set()
        for key, (d, z) in CELLS.items():
            pat = gaps(raw(d, z))
            for (p, ref, value, n), choices in alternatives(d).items():
                if any(pair == pat for pair, v in choices):
                    keys.add((key, p, ref, value, n))
        for r in data('meanings'):
            key, problem, ref, value, n = r['cell'], r['problem'], r['reference'], r['value'], int(r['steps'])
            keys.remove((key, problem, ref, value, n))
            d, z = CELLS[key]
            choices = alternatives(d)[problem, ref, value, n]
            represented = set()
            for label, length in zip(r['support'].split(), ids(r['lengths']), strict=True):
                self.assertEqual(CELLS[label][0], d)
                represented.add((gaps(raw(*CELLS[label])), length))
            self.assertEqual(represented, choices)
            self.assertEqual(len(represented), len(r['support'].split()))
            possible = {v for pat, v in choices}
            self.assertEqual(ids(r['possible_um']), sorted(possible))
            for field, output in zip(('answer', 'certain', 'possible'), OUTPUTS, strict=True):
                self.assertEqual(r[field], report(possible, output))
        self.assertFalse(keys)

    def test_equality_is_enough_at_arbitrarily_small_scales(self):
        for d in (F(1, 25), F(7, 10**24), F(1, 10**30)):
            full, short = set(), set()
            for z in probes(events(d)):
                if z == d:
                    continue
                marks = []
                for s in (-1, 0, 1):
                    j = (s-z)//d
                    marks.append(min((j, j+1), key=lambda n: (abs(s-z-n*d), -n)))
                a, b = gaps(marks)
                self.assertEqual((a+b)%2 == 0, a==b)
                short.update([a, b])
                full.add(a+b)
            self.assertLess(max(short), min(full))


class Evidence(unittest.TestCase):
    def verify_counts(self, r, ns, prefix=''):
        self.assertEqual(int(r[prefix+'orders']), len(ns))
        self.assertEqual(int(r[prefix+'comparisons']), len({ordered(orders()[n])[:2] for n in ns}))

    def test_every_selected_record(self):
        expected = {(p, n) for p in PROBLEMS for n, r in records(p).items()
                    if r['group'] in ('accurate', 'alert')}
        self.assertEqual(len(expected), 1407)
        for r in data('readings'):
            p, n = r['problem'], int(r['id'])
            expected.remove((p, n))
            for k in ('id', 'case', 'width_mm', 'first', 'second', 'group'):
                self.assertEqual(r[k], records(p)[n][k])
            sites = tag(r)[1]
            i, j = ends(p, n)
            a, b = [coordinates()[sites, str(t)] for t in (i, j)]
            expected_routes = [0 if a[k]==b[k] else 3 if abs(a[k]-b[k])==2 else
                               1 if -1 in (a[k], b[k]) else 2 for k in (1, 3)]
            self.assertEqual(ids(r['routes']), expected_routes)
            for cell, (d, z) in CELLS.items():
                s, steps, truth = marked(i, j, d, z)
                self.assertEqual(truth, int(r['true_um']))
                self.assertEqual(steps, int(r['steps_'+cell]))
                self.assertEqual(s, tuple(sign(y-x) for x, y in zip(a,b,strict=True)))
            for ref in REFS:
                self.assertEqual(r[ref].split(), [report(observation(p,n,c,ref)[3], 'three') for c in CELLS])
        self.assertFalse(expected)

    def test_unknown_readings_by_group(self):
        todo = set(product(PROBLEMS, (*SITES, ANY), ('alert','accurate'), REFS, (*CELLS, 'any')))
        for r in data('uncertainty'):
            p, site = tag(r)
            group, ref, cell = (r[k] for k in ('group', 'reference', 'cell'))
            todo.remove((p, site, group, ref, cell))
            ns = [i for i, row in records(p).items() if (site==ANY or tag(row)[1]==site) and row['group']==group]
            cells = CELLS if cell == 'any' else [cell]
            unknown = {n for n in ns if any(len(observation(p,n,c,ref)[3]) > 1 for c in cells)}
            full = {n for n in ns if marked(*ends(p,n), F(1), F(0))[2]==2}
            self.assertEqual(int(r['readings']), len(ns))
            self.assertEqual(int(r['true_full']), len(full))
            self.assertEqual(int(r['uncertain']), len(unknown))
            self.assertEqual(int(r['uncertain_one']), len(unknown-full))
            self.assertEqual(int(r['uncertain_two']), len(unknown & full))
            self.assertEqual(r['example_id'], str(min(unknown)) if unknown else '')
        self.assertFalse(todo)

    def test_residuals(self):
        full = {n for case in CASES for n in grouped()[case,15]}
        self.assertEqual(len(full), 66)
        todo = set(product(full, REFS))
        for r in data('residuals'):
            n, ref = int(r['number']), r['reference']
            todo.remove((n, ref))
            old = orders()[n]
            for k in ('geometry', 'problem', 'case', 'width_mm', 'alert', 'accurate', 'order',
                      'circulation_link', 'products'):
                self.assertEqual(r[k], old[k])
            i, j, s = ordered(old)
            for col, idx in [('alert_answers', i), ('accurate_answers', j)]:
                expected = [report(observation('pairs',idx,key,ref)[3], 'three') for key in CELLS]
                self.assertEqual(r[col].split(), expected)
            for output in OUTPUTS:
                self.assertEqual(r[output].split(), [k for k in CELLS if n in matches(tag(r),k,ref,output)])
        self.assertFalse(todo)

    def test_profile_and_signs(self):
        todo = set(product(SCOPES, CELLS))
        for r in data('profile'):
            key, cell = scope(r), r['cell']
            todo.remove((key, cell))
            hits = pool(key, cell)
            self.verify_counts(r, hits)
            self.assertEqual(r['example_order'], str(min(hits)) if hits else '')
            self.assertEqual(int(r['maps']), len({tag(orders()[n]) for n in hits}))
            if key[3] in ('span','equal') or key[4]=='three':
                self.assertFalse(hits)
        self.assertFalse(todo)

    def test_summary(self):
        todo = set(SCOPES)
        for r in data('summary'):
            key = scope(r)
            todo.remove(key)
            p, site, mode, ref, output = key
            by_cell = {k:pool(key, k) for k in CELLS}
            self.assertFalse(by_cell['fine'] | by_cell['unit'])
            self.assertEqual(r['cells'].split(), [k for k in CELLS if by_cell[k]])
            some = set.union(*by_cell.values())
            every = set.intersection(*(by_cell[k] for k in 'ABC'))
            allowed = eligible(p, site, mode)
            maps = SITES if site==ANY else (site,)
            signs = {n for m in maps for n in grouped()[(p, m),15]} & allowed
            self.verify_counts(r, allowed, 'eligible_')
            self.verify_counts(r, signs, 'signs_')
            self.verify_counts(r, some, 'any_')
            self.verify_counts(r, every, 'every_')
            self.verify_counts(r, by_cell['A'], 'zero_')
            self.assertEqual(r['status'], 'no link' if not allowed else 'match' if some else 'separated')
            self.assertEqual(r['limit'], '' if not allowed else '2/3' if some else '1')
            self.assertEqual(r['example_order'], str(min(some)) if some else '')
        self.assertFalse(todo)

    def test_sharing_an_actual_grid(self):
        # Interpreting counts uses multiple possible grids, but a comparison
        # cannot combine the first report on A with the second report on B.
        i, j, _ = ordered(orders()[13285])
        first = {k: observation('pairs',i,k,'none') for k in 'ABC'}
        second = {k: observation('pairs',j,k,'none') for k in 'ABC'}
        self.assertEqual(first['A'][0:2], second['B'][0:2])
        self.assertEqual(first['A'][3], second['B'][3])
        for k in 'ABC':
            self.assertNotEqual(first[k][1], second[k][1])
            self.assertNotEqual(first[k][3], second[k][3])

    def test_narrow_examples(self):
        todo = set(product(CELLS, REFS))
        i, j, _ = ordered(orders()[13285])
        for r in data('narrow'):
            key, ref = r['cell'], r['reference']
            todo.remove((key, ref))
            d, z = CELLS[key]
            self.assertEqual((F(r['delta']), F(r['phase'])), (d,z))
            self.assertEqual(r['value'], ref_value(ref,gaps(raw(d,z))))
            for col, idx in [('alert',i), ('accurate',j)]:
                s, n, truth, values = observation('pairs',idx,key,ref)
                self.assertEqual(int(r[col+'_steps']), n)
                self.assertEqual(ids(r[col+'_lengths']), sorted(values))
                self.assertEqual(r[col+'_answer'], report(values,'three'))
            midpoint = [2*d*int(r[c+'_steps'])>3 for c in ('alert','accurate')]
            self.assertEqual(int(r['midpoint']), int(midpoint[0]==midpoint[1]))
            for output in OUTPUTS:
                self.assertEqual(int(r[output]), int(13285 in matches(tag(orders()[13285]),key,ref,output)))
        self.assertFalse(todo)

    def test_midpoint_control(self):
        earlier = {(*tag(r), r['measurement'], int(r['region']), r['rule']): r
                   for r in table('profile',411) if r['keep_signs']=='1' and r['layout']=='either'}
        todo = set(product(PROBLEMS, (*SITES,ANY), MODES, (F(1,2),F(2,3),F(7,10),F(3,4),F(4,5),F(1)),
                           ('strict', 'inclusive')))
        for r in data('midpoint'):
            p, site = tag(r)
            mode, d, rule = r['measurement'], F(r['delta']), r['rule']
            todo.remove((p, site, mode, d, rule))
            old = earlier[p, site, mode, region(d), rule]
            for k in set(r)-{'delta'}:
                self.assertEqual(r[k], old[k])
            maps = SITES if site==ANY else (site,)
            signed = {n for m in maps for n in grouped()[(p, m),15]} & eligible(p, site, mode)
            seen = {}
            for z in probes(events(d)):
                if z == d:
                    continue
                hits = set()
                for n in signed:
                    i, j, k, l = directions(orders()[n])
                    x, y = (2*d*marked(a,b,d,z)[1] for a,b in [(i,j),(k,l)])
                    same = (x >= 3) == (y >= 3) if rule == 'inclusive' else (x > 3) == (y > 3)
                    if same:
                        hits.add(n)
                seen[z] = hits
            self.verify_counts(r, set.union(*seen.values()), 'any_')
            self.verify_counts(r, set.intersection(*seen.values()), 'every_')
            self.verify_counts(r, seen[0], 'zero_')
        self.assertFalse(todo)


if __name__ == '__main__':
    unittest.main()
