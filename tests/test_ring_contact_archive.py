"""Independent R401 checks using only the standard library and prior archive readers.

Vary the tracing errors at all corners for one comparison, then split
the tied sets by each tracing separately. No production contact code,
clique routine or matching implementation enters these checks.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from typing import NamedTuple
import unittest

from tests.test_ring_coexist_archive import (CASES, SITES, block, equations, labels, radii,
                                             tag)
from tests.test_ring_gain_archive import DOCS, ROOT, SIDES, table
from tests.test_ring_order_archive import PROBLEMS, ids, records
from tests.test_ring_separation_archive import (D, R, assignments, classes, extrema, families,
                                                movement, position, rebuild)


MODES = ('position', 'combined')
ORDERS = {1:'same', -1:'both'}
FIELDS = ('individual', 'separate', 'joint_links', 'joint_disjoint',
          'disjoint_at_max_links', 'links_at_max_disjoint')


@cache
def data(name):
    return table(name, 401)


@cache
def group(name, case, mode=None):
    return [r for r in data(name) if tag(r) == case and (mode is None or r['measurement'] == mode)]


def ends(p, i):
    r = records(p)[i]
    return int(r['first']), int(r['second'])


def shift(p, i, errors):
    first, second = ends(p, i)
    return errors.get(second, 0) - errors.get(first, 0)


def reported(p, i, h, errors):
    # Integer key in eighths of a micrometre, using R400's enclosure of √3.
    return 4*position(p, i) + h*shift(p, i, errors)


class Hit(NamedTuple):
    h: int
    weight: int
    errors: dict
    common: int


def corners(p, i, j, s):
    """Try all sign choices on the distinct tracing numbers, without collecting coefficients."""
    free = sorted(set(ends(p, i)+ends(p, j)) - ({0} if p == 'original' else set()))
    gap = 4*(position(p, i) - s*position(p, j))
    by_shift = defaultdict(list)
    for values in product((-1, 1), repeat=len(free)):
        e = dict(zip(free, values, strict=True))
        by_shift[shift(p, i, e) - s*shift(p, j, e)].append(e)
    low, high = min(by_shift), max(by_shift)
    if high != -low or not high or not gap:
        raise ValueError('unexpected zero or asymmetric support')
    h, remainder = divmod(abs(gap), high)
    if remainder:
        raise ValueError('threshold outside eighths lattice')
    winners = by_shift[low if gap > 0 else high]
    forced = {t: winners[0][t] for t in free if len({e[t] for e in winners}) == 1}
    common = reported(p, i, h, forced)
    if common != s*reported(p, j, h, forced):
        raise ValueError('corner substitution failed')
    return Hit(h, high, forced, common)


@cache
def possibilities(case):
    p = case[0]
    orders = (1, -1) if p == 'pairs' else (1,)
    return {(i,j): {s: corners(p, i, j, s) for s in orders} for i,j in product(*classes(case))}


@cache
def lookup(case):
    return {(int(r['alert']), int(r['accurate'])): k for k, r in labels(case).items()}


@cache
def first(case, mode):
    circulation = rebuild(case)[1]
    possible = {(i,j,s):v for (i,j), choices in possibilities(case).items()
                for s,v in choices.items() if mode == 'position' or circulation.get((i,j)) == s}
    h = min((v.h for v in possible.values()), default=None)
    return h, {key:v for key,v in possible.items() if v.h == h}


class Exact(unittest.TestCase):
    def check_length(self, r, name, n):
        x, z, text = (r[name+s] for s in ('_x','_z','_um'))
        if n is None:
            self.assertEqual((x,z,text), ('','',''))
            return
        a, b = int(x), int(z)
        self.assertLessEqual(max(abs(a), abs(b)), 96)
        self.assertEqual(a*D + b*R, n)
        for value in (n, n+b):
            self.assertEqual(round(F(value*10**9, 8*D)), F(text)*10**9)

    def test_manifest_and_plan(self):
        plan = DOCS/'r401'/'PLAN.md'
        inputs = DOCS/'r401'/'inputs.sha256'
        self.assertEqual(sha256(plan.read_bytes()).hexdigest(),
                         'f2ff7655c0a67a238906ab433a3a85ed73f3e4f91b3673a7fa29263241b535b8')
        self.assertEqual(sha256(inputs.read_bytes()).hexdigest(),
                         '0d34eef589101704487c0c76e9847cd82be97a6d574e2368e7238b94dabf9002')
        entries = [line.split() for line in inputs.read_text().splitlines()]
        self.assertEqual((len(entries), len({k for h,k in entries})), (634, 634))
        for h, k in entries:
            self.assertEqual(sha256((ROOT/k).read_bytes()).hexdigest(), h)

    def test_eighths_have_unambiguous_order(self):
        # P uses coefficients through 4. The difference uses 8, h at
        # most 32 in eighths, a reported change at most 16+2*32.
        self.assertTrue(R*R < 3*D*D < (R+1)**2)
        intervals = []
        for x,z in product(range(-96,97), repeat=2):
            a = x*D+z*R
            intervals.append(sorted((a, a+z)))
        intervals.sort()
        self.assertTrue(all(a[1] < b[0] for a,b in zip(intervals, intervals[1:])))

    def test_all_thresholds_by_corner_bounds(self):
        for case in CASES:
            p = case[0]
            circulation = rebuild(case)[1]
            self.assertEqual(set(circulation), set(lookup(case)))
            todo = dict(possibilities(case))
            for r in group('thresholds', case):
                pair = int(r['alert']), int(r['accurate'])
                choices = todo.pop(pair)
                self.assertEqual(int(r['same_weight']), choices[1].weight)
                self.assertEqual(r['both_weight'], str(choices[-1].weight) if p=='pairs' else '')
                h = min(c.h for c in choices.values())
                self.check_length(r, 'position', h)
                self.assertGreater(h, 0)
                self.assertEqual(r['position_orders'].split(),
                                 [ORDERS[s] for s,c in choices.items() if c.h == h])
                s = circulation.get(pair)
                self.assertEqual(r['combined_order'], ORDERS.get(s, ''))
                self.assertEqual(r['circulation_link'], str(lookup(case).get(pair, '')))
                self.check_length(r, 'combined', choices[s].h if s else None)
            self.assertFalse(todo)
        self.assertEqual(len(data('thresholds')), 16305)

    def test_all_first_contacts_and_forced_errors(self):
        for case, mode in product(CASES, MODES):
            p = case[0]
            h, ties = first(case, mode)
            summary, = group('summary', case, mode)
            self.check_length(summary, 'h', h)
            remaining = dict(ties)
            seen = {}
            for r in group('contacts', case, mode):
                a, b = pair = int(r['alert']), int(r['accurate'])
                self.assertEqual(int(r['link']), seen.setdefault(pair, len(seen)+1))
                self.assertEqual(r['circulation_link'], str(lookup(case).get(pair, '')))
                s = {'same':1, 'both':-1}[r['order']]
                c = remaining.pop((a,b,s))
                self.assertEqual(ends(p,a)+ends(p,b), tuple(int(r[k]) for k in
                                ('first_a','second_a','first_b','second_b')))
                self.assertEqual(int(r['weight']), c.weight)
                u, v = [movement(records(p)[i]) for i in pair]
                x, z, w, t = (l-s*m for l,m in zip(u,v,strict=True))
                self.assertEqual((x-w, z-t), (int(r['dx']), int(r['dz'])))
                self.check_length(r, 'h', c.h)
                self.assertEqual(errors(r), c.errors)
                self.check_length(r, 'common', c.common)
                for index in c.errors:
                    e = {**c.errors, index:0}
                    self.assertNotEqual(reported(p,a,h,e), s*reported(p,b,h,e))
            self.assertFalse(remaining)
            self.assertEqual(len(seen), int(summary['individual']))

    def test_totals_at_common_and_map_specific_bounds(self):
        self.assertEqual(len(data('totals')), 4)
        self.assertEqual(len(data('summary')), 40)
        for p, mode in product(PROBLEMS, MODES):
            row, = [r for r in data('totals') if (r['problem'],r['measurement']) == (p,mode)]
            maps = [(first((p,site),mode)[0], group('summary',(p,site),mode)[0]) for site in SITES]
            self.assertEqual(int(row['maps']), 10)
            for k in ('compared','eligible'):
                self.assertEqual(int(row[k]), sum(int(r[k]) for h,r in maps))
            h = min(n for n,r in maps if n is not None)
            self.check_length(row, 'h', h)
            for prefix, col, which in [('first_', 'first_maps', lambda n:n == h),
                                       ('own_', 'with_contact', lambda n:n is not None)]:
                rows = [r for n,r in maps if which(n)]
                self.assertEqual(len(rows), int(row[col]))
                for k in FIELDS:
                    self.assertEqual(int(row[prefix+k]), sum(int(r[k]) for r in rows))


def errors(row):
    minus, plus = ids(row['minus']), ids(row['plus'])
    if sorted(set(minus+plus)) != sorted(minus+plus) or not set(minus+plus) <= set(range(25)):
        raise ValueError('inconsistent tracing signs')
    return {**dict.fromkeys(minus, -1), **dict.fromkeys(plus, 1)}


def split_by_tracing(choices):
    """Independently cover all endpoint assignments by branching on the 25 signs.

    A branch leaving fewer possible contacts can be dropped if all of
    them survive in another branch. Future intersections preserve this
    inclusion. No choices of circulation are mixed between products.
    """
    groups = {frozenset(choices)}
    for t in range(25):
        keep = [frozenset(k for k,c in choices.items() if c.errors.get(t,s) == s)
                for s in (-1, 1)]
        possibilities = {group & allowed for group in groups for allowed in keep}
        groups = {a for a in possibilities if not any(a < b for b in possibilities)}
    return groups


def products(case, mode):
    """Evaluate numerical readings rather than filtering saved lists of links."""
    if mode == 'position':
        yield ('', ''), {}
        return
    for pair in product(*(families(case, side) for side in SIDES)):
        values = [assignments(case)[side,k] for side,k in zip(SIDES,pair,strict=True)]
        flow = {i:(values[0][i], values[1][i]) for i in values[0]}
        yield tuple(map(str, pair)), flow


def allowed(ties, flow):
    return {(i,j,s):hit for (i,j,s),hit in ties.items()
            if not flow or flow[i] == tuple(s*x for x in flow[j])}


def regroup(case, flow, h, signs):
    """All matches of the actual readings, including ties that use a shared tracing."""
    bins = defaultdict(lambda: ([], []))
    for side, items in enumerate(classes(case)):
        for i in items:
            raw = (*flow.get(i, ()), reported(case[0], i, h, signs))
            if case[0] == 'pairs':
                raw = min(raw, tuple(-x for x in raw))
            bins[raw][side].append(i)
    edges = {pair for left, right in bins.values() for pair in product(left, right)}
    return edges, sum(min(len(left), len(right)) for left, right in bins.values())


class Certificates(unittest.TestCase):
    def proof(self, row, links, active):
        expected = sorted(links[pair] for pair in active)
        self.assertEqual(ids(row['links']), expected)
        self.assertEqual(int(row['count']), len(expected))
        n, matched = int(row['disjoint']), ids(row['matching'])
        chosen = [pair for pair in active if links[pair] in matched]
        self.assertEqual(len(chosen), n)
        self.assertEqual(len(matched), n)
        self.assertEqual(len(set(matched)), n)
        self.assertEqual(len({v for pair in chosen for v in pair}), 2*n)
        a, b = ids(row['cover_alert']), ids(row['cover_accurate'])
        self.assertEqual(len(a)+len(b), n)
        self.assertEqual(len(set(a+b)), n)
        self.assertTrue(all(i in a or j in b for i,j in active))
        return len(expected), n

    def test_individual_bounds_and_all_eligible_counts(self):
        for case, mode in product(CASES, MODES):
            source = group('contacts', case, mode)
            links = {(int(r['alert']), int(r['accurate'])):int(r['link']) for r in source}
            edges = {(i,j) for i,j,s in first(case, mode)[1]}
            self.assertEqual(set(links), edges)
            self.assertEqual(set(links.values()), set(range(1, len(edges)+1)))
            proof, = [r for r in group('bounds',case,mode) if r['kind']=='individual']
            self.assertFalse(proof['facing'] + proof['far'] + proof['plus'] + proof['minus'])
            n, m = self.proof(proof, links, edges)
            r, = group('summary',case,mode)
            self.assertEqual((int(r['individual']), int(r['separate'])), (n, m))
            self.assertEqual(int(r['compared']), len(possibilities(case)))
            eligible = possibilities(case) if mode == 'position' else rebuild(case)[1]
            self.assertEqual(int(r['eligible']), len(eligible))
            self.assertEqual(bool(eligible), bool(edges))

    def test_complete_joint_bounds_and_direct_regrouping(self):
        count = 0
        for case, mode in product(CASES, MODES):
            p = case[0]
            h, ties = first(case, mode)
            rows = group('bounds', case, mode)
            count += 1  # the individual certificate
            links = {(int(r['alert']), int(r['accurate'])):int(r['link'])
                     for r in group('contacts', case, mode)}
            scores, covered = [], set()
            for pair, flow in products(case, mode):
                enabled = allowed(ties, flow)
                expected = split_by_tracing(enabled)
                for r in rows:
                    if (r['facing'], r['far']) != pair or r['kind'] != 'joint':
                        continue
                    count += 1
                    e = errors(r)
                    if p == 'original':
                        self.assertNotIn(0, e)
                    attained = frozenset((i,j,s) for i,j,s in enabled
                                         if reported(p,i,h,e) == s*reported(p,j,h,e))
                    self.assertIn(attained, expected)
                    expected.remove(attained)
                    self.assertEqual(e, {t:s for k in attained for t,s in enabled[k].errors.items()})
                    covered.update(attained)
                    edges, n = regroup(case, flow, h or 0, e)
                    self.assertEqual(edges, {(i,j) for i,j,s in attained})
                    score = self.proof(r, links, edges)
                    self.assertEqual(score[1], n)
                    scores.append(score)
                self.assertFalse(expected)
            self.assertEqual(covered, set(ties))
            r, = group('summary',case,mode)
            self.assertEqual(tuple(int(r[k]) for k in FIELDS[2:]), extrema(scores))
        self.assertEqual(count, len(data('bounds')))

    def test_independent_bound_on_every_conflict(self):
        # The two assignments need one common tracing value. At first
        # contact, removing any required endpoint makes its equality strict.
        for case, mode in product(CASES, MODES):
            h, ties = first(case, mode)
            for (i,j,s), hit in ties.items():
                for t in hit.errors:
                    altered = dict(hit.errors)
                    altered[t] *= -1
                    self.assertNotEqual(reported(case[0], i, h, altered),
                                        s*reported(case[0], j, h, altered))


class Report(unittest.TestCase):
    def test_map_boundaries_and_earliest_totals(self):
        # In units of 1/(8D) µm, using the earlier root enclosure.
        by_grid = {'lower':(2*R, 4*R), 'upper':(None, None),
                   'narrow':(R, 2*D), 'wide':(2*D, 2*R)}
        for p, site in CASES:
            k = PROBLEMS.index(p)
            self.assertEqual(first((p,site), 'position')[0], (R, 2*R-2*D)[k])
            self.assertEqual(first((p,site), 'combined')[0], by_grid[site[0]][k])
        counts = {('pairs','position'):(10, 96,20,96,20, 96,20,96,20),
                  ('pairs','combined'):(3, 3,3,3,3, 17,16,11,10),
                  ('original','position'):(10, 76,20,76,20, 76,20,76,20),
                  ('original','combined'):(3, 3,3,3,3, 16,16,16,16)}
        for r in data('totals'):
            numbers = [int(r[prefix+k]) for prefix in ('first_', 'own_') for k in FIELDS[:4]]
            self.assertEqual((int(r['first_maps']), *numbers), counts.pop((r['problem'],r['measurement'])))
        self.assertFalse(counts)

    def test_narrow_point_and_other_two_widths(self):
        for p, i, j, f, g, h, e, common, far in [
            ('pairs', 1285, 1500, (3,19), (23,24), R, {3:-1, 19:1, 23:1, 24:-1}, -10*R,
             '-210.223400674'),
            ('original', 103, 119, (0,2), (0,18), 2*D, {2:1, 18:-1}, -2*D, '-240.178569997')]:
            for site in (s for s in SITES if s[0] == 'narrow'):
                case = p, site
                limit, ties = first(case,'combined')
                self.assertEqual(limit, h)
                ((a,b,s),hit), = ties.items()
                self.assertEqual((ends(p,a), ends(p,b), s), (f,g,1))
                self.assertEqual((hit.errors,hit.common), (e,common))
                flow = assignments(case)
                self.assertEqual([flow[side,1][a] for side in SIDES],
                                 [flow[side,1][b] for side in SIDES])
                if site[1] == '0.0':
                    self.assertEqual((a,b), (i,j))
                    self.assertEqual(flow['facing',1][i], 0)
                    self.assertEqual(round(flow['far',1][i]*10**6, 9), F(far))

    def test_reuse_in_the_first_numerical_match(self):
        case = 'pairs', ('narrow','0.5')
        pair = 1984, 1936
        self.assertEqual(lookup(case)[pair], 29)
        self.assertEqual(rebuild(case)[1][pair], 1)
        self.assertEqual([ends('pairs', i) for i in pair], [(9,13), (6,13)])
        hit = possibilities(case)[pair][1]
        self.assertEqual(hit, Hit(2*D+2*R, 2, {9:1,6:-1}, 6*D+6*R))
        for s in (-1,0,1):
            values = [reported('pairs', i, hit.h, {**hit.errors,13:s}) for i in pair]
            self.assertEqual(values, [hit.common+s*hit.h]*2)

    def test_smallest_gaps_and_changes_of_order(self):
        nearest, combined, weights = Counter(), Counter(), Counter()
        forced_later = order_change = tied = 0
        for site in SITES:
            case = 'pairs', site
            circulation = rebuild(case)[1]
            for (i,j), choices in possibilities(case).items():
                gaps = {s:abs(position('pairs',i)-s*position('pairs',j)) for s in choices}
                best = min(c.h for c in choices.values())
                signs = {s for s,c in choices.items() if c.h == best}
                close = {s for s,g in gaps.items() if g == min(gaps.values())}
                order_change += signs.isdisjoint(close)
                tied += len(signs) == 2
                if min(gaps.values()) == R:
                    nearest[best] += 1
                if (i,j) in circulation:
                    s = circulation[i,j]
                    weights[choices[s].weight] += 1
                    forced_later += s not in signs
                    if gaps[s] == R:
                        combined[choices[s].h] += 1
        self.assertEqual(nearest, {R:96, 2*R:76})
        self.assertEqual(combined, {R:3, 2*R:5})
        self.assertEqual(weights, {4:306, 2:71})
        self.assertEqual((order_change, tied, forced_later), (728,1987,130))
        case = 'pairs', ('lower','0.0')
        choices = possibilities(case)[85,26]
        self.assertEqual((choices[1].weight,choices[-1].weight), (4,2))
        self.assertEqual((choices[1].h,choices[-1].h), (4*R-D, 4*R+2*D))
        self.assertNotIn((85,26), rebuild(case)[1])

    def test_required_spacing_signs_can_all_hold_in_each_block(self):
        for case, mode in product(CASES, MODES):
            h, ties = first(case, mode)
            e = {}
            for c in ties.values():
                for t, s in c.errors.items():
                    self.assertEqual(e.setdefault(t,s),s)
            for i,j,s in ties:
                self.assertEqual(reported(case[0],i,h,e), s*reported(case[0],j,h,e))

    def test_all_reductions_follow_from_circulation_pair_exclusions(self):
        # Each nontrivial block has just two alternatives. All cross
        # combinations are excluded. Both entire alternatives are attained.
        conflicts = Counter()
        for case in CASES:
            rows = group('contacts',case,'combined')
            if not rows:
                continue
            ids_by_link = {int(r['link']): int(r['circulation_link']) for r in rows}
            products_ = {frozenset(ids(r['links'])) for r in group('bounds',case,'combined')
                         if r['kind']=='joint' and int(r['count'])}
            p, (grid, width) = case
            if p == 'pairs' and grid == 'lower':
                parts = [(1,2), (3,)] if width=='0.0' else [(1,4,5), (2,3)]
            elif p == 'pairs' and grid == 'wide':
                parts = [(1,), (2,)]
            else:
                parts = [tuple(ids_by_link)]
            self.assertEqual(products_, set(map(frozenset, parts)))
            pairs = {frozenset((int(r['first']),int(r['second']))):r for r in block('pairs',case)}
            for i,j in combinations(ids_by_link, 2):
                r = pairs[frozenset((ids_by_link[i], ids_by_link[j]))]
                possible = any({i,j} <= group_ for group_ in products_)
                self.assertEqual(int(r['possible']), possible)
                if not possible:
                    side = 'far' if grid == 'lower' else 'facing'
                    self.assertEqual(int(r[side]), 0)
                    conflicts[side] += 1
        self.assertEqual(conflicts, {'far':8, 'facing':3})

    def test_wide_point_larger_gap_touches_earlier(self):
        case = 'pairs', ('wide','0.0')
        values = possibilities(case)
        for pair, w, n in [((2209,2400),2,2*R), ((2284,2400),4,2*D), ((2338,2333),4,2*D)]:
            self.assertEqual(rebuild(case)[1][pair], -1)
            hit = values[pair][-1]
            self.assertEqual((hit.weight,hit.h), (w,n))
        self.assertEqual(ends('pairs',2209)+ends('pairs',2400), (4,23,23,24))
        self.assertEqual([lookup(case)[p] for p in [(2284,2400),(2338,2333)]], [6,8])
        self.assertEqual([labels(case)[k]['facing'] for k in (6,8)], ['5','7'])
        forms = equations(case,'facing')
        difference = [a-b for a,b in zip(forms[5],forms[7],strict=True)]
        gap = sum(v*h - 4*abs(v)*q for v,(h,q) in zip(difference,radii(case,'facing'),strict=True))
        self.assertGreater(gap*10**6, F('7.903'))
        row, = [r for r in block('ranges',case,'facing') if (r['first'],r['second']) == ('5','7')]
        self.assertEqual(gap, F(row['gap']))

    def test_excluded_records_and_zero_changes(self):
        for p, n in [('pairs',1831), ('original',12)]:
            outside = {i for i,r in records(p).items() if r['group'] not in ('alert','accurate')}
            self.assertEqual(len(outside), n)
            used = {int(r[k]) for r in data('thresholds') if r['problem']==p
                    for k in ('alert','accurate')}
            self.assertEqual(used, set(records(p))-outside)
        self.assertEqual({i for i,r in records('original').items() if r['group']=='open'}, {7,19})
        zero = [r for i,r in records('pairs').items() if not position('pairs',i)]
        self.assertEqual(len(zero),180)
        self.assertEqual(sum(r['first_result']==r['second_result']=='fail' for r in zero),40)
