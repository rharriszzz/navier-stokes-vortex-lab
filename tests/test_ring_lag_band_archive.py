"""R429. Check ranks, absolute records, links and certificates without production imports."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import chain, product
import unittest

from tests import ring_lag_band_cycles as proof
from tests import test_ring_hidden_archive as hidden
from tests.test_ring_alignment_archive import SCOPES, scope
from tests.test_ring_arrows_archive import eligible
from tests.test_ring_clearance_archive import directions
from tests.test_ring_coexist_archive import tag
from tests.test_ring_components_archive import orders
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_intervals_archive import numbers, record, verify
from tests.test_ring_lag_archive import known, selected
from tests.test_ring_lag_joint_archive import direction, distance, true_offsets
from tests.test_ring_lag_plan_archive import COUNTS, D, H, NUMBERS, W, least
from tests.test_ring_order_archive import ids

BASE = DOCS/'r429'
MODES = ('value', 'reading', 'sign', 'joint', 'category', 'band', 'hidden')
OPTIONS = proof.graph.OPTIONS
unpack = proof.graph.unpack


def rows(name):
    with (BASE/(name+'.csv')).open(newline='') as stream:
        yield from csv.DictReader(stream)


def report(row):
    return tuple(F(row[k]) for k in ('a', 'b', 'nu', 'tau', 'eta'))


def label(x, tau):
    return 'unresolved' if abs(x) <= tau else direction(x)


def threshold(changes, bit):
    return next((('≥' if closed else '>')+str(r) for r, closed, mask in changes
                 if mask & bit), 'never')


def along(a, b, x, y):
    """Feasible bits on the entire open segment from x to y.

    Each mark condition is affine. Its endpoint values must be
    nonnegative and at least one must be strictly positive.
    """
    scale, u, z, lo, hi = proof.graph.scaled(a, b, x, y)
    code = 0
    for i, (c, j, k, m) in enumerate(proof.graph.forms()):
        base = c*scale + j*u + k*z
        p, q = base+m*lo, base+m*hi
        if min(p, q) >= 0 and max(p, q) > 0:
            code |= 1 << i
    return proof.graph.masks(code)


class Continuum(unittest.TestCase):
    def test_cut_orders(self):
        p = proof.prior
        self.assertEqual((len(p.levels()), len(p.lines()), len(p.roots()), len(p.centers())),
                         (41, 32, 9, 217))
        self.assertEqual((DOCS/'r427/bounds.tsv').read_text(), p.bounds_text())
        self.assertEqual(set(p.levels()), {tuple(-x for x in row) for row in p.levels()})
        by_center = Counter()
        balance = Counter()
        for a, b, v, t in proof.reports():
            by_center[a, b] += 1
            balance.update(total=1, below=t < v, above=t > v, same=t == v, zero=t == 0)
        self.assertEqual(balance, dict(total=56125, below=26452, above=26452, same=3221, zero=3221))
        for a, b in p.centers():
            n = len(p.bounds(a, b))
            # Each open strip for ν creates two extra positions for τ.
            self.assertEqual(by_center[a, b], n*n+n-1)

    def test_all_cut_contacts_and_both_routes(self):
        counts, onsets = Counter(), Counter()
        for a, b, v, tau in proof.reports():
            result = proof.solve(a, b, v, tau)
            counts.update(pairs=result.pairs, same=result.same, feasible=result.feasible,
                          seam=result.seam, tied=result.ties, pieces=len(result.pieces()))
            used = 0
            for r, closed, mask in result.changes:
                self.assertFalse(mask & used)
                self.assertTrue(0 <= r < H/2)
                self.assertFalse(r and closed)
                onsets[r > 0, closed] += mask.bit_count()
                used |= mask
            self.assertEqual(used, result.category)
            onsets['absent'] += len(OPTIONS)-used.bit_count()
            if not v:
                self.assertFalse(used)
            if tau == 0:
                self.assertEqual(result.changes, result.old.changes)
            if tau >= v:
                self.assertEqual(result.changes, result.old.previous.changes)
        self.assertEqual(counts, dict(pairs=15121356, same=9494444, feasible=9372490,
                                     seam=584652, tied=104548, pieces=173847))
        self.assertEqual(onsets, {(False, True): 892704, (False, False): 64204,
                                  (True, False): 1648, 'absent': 612944})

    def test_open_approaches_from_absolute_ranks(self):
        todo, counts = {}, Counter()
        for i, p in enumerate(proof.prior.triples(), 1):
            old = proof.prior.solve(*p)
            remaining = old.hidden ^ old.value
            for key, n, gap, left, right, pos, side in proof.approaches(*p):
                bit = 1 << OPTIONS.index((key, n))
                self.assertTrue(remaining & bit)
                remaining ^= bit
                self.assertTrue(-p[2] <= left < 0 <= gap < right <= p[2])
                self.assertIn((gap/2, False), {(r, c) for r, c, m in old.changes if m & bit})
                j = int(side == 'second')
                index = 1 << (pos-1)
                self.assertTrue(index & along(*p[:2], left, 0)[j] & along(*p[:2], gap, right)[1-j])
                self.assertTrue(index & proof.graph.filters()[OPTIONS.index((key, n))])
                if gap:
                    self.assertIn((0, gap, bit), old.bridges)
                counts[key, n, bool(gap)] += 1
                todo[i, key, n] = p, gap, bit
            self.assertFalse(remaining)
        self.assertEqual(counts, {('none', 22, True): 56, ('none', 1893, True): 56,
                                  ('none', 22, False): 540, ('none', 1893, False): 540,
                                  ('all', 1425, False): 1186, ('all', 177, False): 1186,
                                  ('two', 1425, False): 174, ('two', 177, False): 174})
        for row in rows('approaches'):
            key, n = row['choice'], int(row['geometry'])
            p, gap, bit = todo.pop((int(row['bound']), key, n))
            self.assertEqual((*p, gap, gap/2), tuple(F(row[s]) for s in ('a', 'b', 'nu', 'gap', 'radius')))
            self.assertEqual(row['sign_onset'], threshold(proof.signed.solve(*p).changes, bit))
            width = F(row['epsilon_limit'])
            self.assertTrue(0 < width <= p[2]-gap)
            lo, hi = along(*p[:2], -width, 0), along(*p[:2], gap, gap+width)
            side = ('a', 'b').index(row['negative_side'])
            self.assertTrue(proof.graph.pack(lo[side] & hi[1-side]) & bit)
        self.assertFalse(todo)

    def test_thresholds_from_rank(self):
        # The upper edge of the compulsory gap, when present, is a lag cut.
        # At positive τ it must be crossed strictly, even though ±τ are included.
        for point in proof.reports():
            a, b, v, tau = point
            truth = proof.solve(*point)
            if not tau:
                continue
            source = truth.old.previous
            expected = []
            for r, closed, mask in source.changes:
                if r:
                    self.assertTrue(0 < 2*r < v <= W)
                    self.assertIn(2*r, proof.prior.bounds(a, b)[::2])
                    for i, (key, n) in enumerate(OPTIONS):
                        if mask & (1 << i):
                            self.assertEqual(key, 'none')
                            self.assertEqual(2*r, {22: a, 1893: -b}[n]-W)
                if tau > 2*r:
                    expected.append((r, closed, mask))
            self.assertEqual(tuple(expected), truth.changes)

    def test_inclusions_limits_and_widening(self):
        totals = Counter()
        last = None
        for a, b, v, tau in proof.reports():
            truth = proof.solve(a, b, v, tau)
            if not tau:
                last = None
            for eta in truth.pieces():
                x, r, s, j, c, t, h = truth.decisions(eta)
                self.assertFalse(x & ~j or j & ~t or t & ~(c & r) or j & ~s or s & ~c or (r | c) & ~h)
                if last:
                    self.assertFalse(last.decisions(eta)[5] & ~t)
                if not eta:
                    self.assertEqual(t, x)
                if eta == H:
                    self.assertEqual(t, c)
                if tau:
                    self.assertEqual(t, c & r)
                    m = proof.prior.solve(a, b, min(v, tau)).decisions(eta)[1]
                    self.assertEqual(t, x | m)
                totals.update(over_value=(t ^ x).bit_count(), over_joint=(t ^ j).bit_count(),
                              category=(c ^ t).bit_count(), reading=(r ^ t).bit_count(),
                              intersection=(c & r & ~t).bit_count(),
                              positive=(r ^ t).bit_count() if tau else 0)
            last = truth
        self.assertEqual(totals, dict(over_value=136872, over_joint=134936, category=69148,
                                     reading=8632, intersection=80, positive=624))

    def test_onsets_and_prior_limits(self):
        points = list(proof.prior.triples())
        pending = set(product(range(1, len(points)+1), COUNTS))
        for row, old in zip(rows('onsets'), table('onsets', 428), strict=True):
            i, key = int(row['bound']), row['choice']
            pending.remove((i, key))
            p = points[i-1]
            self.assertEqual(tuple(F(row[k]) for k in ('a', 'b', 'nu')), p)
            truth = proof.signed.solve(*p)
            for n in NUMBERS:
                bit = 1 << OPTIONS.index((key, n))
                self.assertEqual(row[f'sign{n}'], old[f'g{n}'])
                self.assertEqual(row[f'sign{n}'], threshold(truth.changes, bit))
                self.assertEqual(row[f'g{n}'], threshold(truth.previous.changes, bit))
        self.assertFalse(pending)

    def test_profiles_and_nesting(self):
        self.assertEqual((BASE/'cases.tsv').read_text(), proof.cases_text())
        self.assertEqual(len(proof.profiles()), 61)
        masks = set()
        for x, r, s, j, c, t, h in proof.profiles():
            for bits in (x, r, s, j, c, t, h, r & c):
                choices = [unpack(bits, key) for key in COUNTS]
                self.assertTrue(all(set(a) >= set(b) for a, b in zip(choices, choices[1:])))
                masks.update(choices)
        self.assertEqual(len(masks), 11)
        self.assertEqual(masks, {numbers(row) for row in rows('groups')})
        self.assertEqual(masks, {numbers(row) for row in rows('results') if row['mode'] == 'band'})


class Inventory(unittest.TestCase):
    def test_inputs_and_tables(self):
        for name, digest in (
            ('PLAN.md', 'b5f27d08514f68edbd13e76e6d6c70640cd2ffbfd6cd82e74e358b0d7a4ff3dc'),
            ('inputs.sha256', '5e8bec09f30e5eabeb76b871abc538e400b2ff82a9a0c2fea68e38de666a46d3')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for _, p in manifest})), (1285, 1285))
        for digest, path in manifest:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)
        prior = [len(table(p.stem, 428)) for p in (DOCS/'r428').glob('*.csv')]
        new = [sum(1 for _ in rows(p.stem)) for p in BASE.glob('*.csv')]
        self.assertEqual((len(prior), sum(prior), len(new), sum(new)), (13, 19711, 13, 24979))

    def test_same_orders_and_exclusions(self):
        self.assertEqual(Counter((r['problem'], r['group']) for r in table('readings', 395)),
                         {('pairs', 'alert'): 146, ('pairs', 'accurate'): 1023, ('pairs', 'other'): 1831,
                          ('original', 'alert'): 100, ('original', 'accurate'): 138,
                          ('original', 'open'): 2, ('original', 'unchanged'): 10})
        self.assertEqual(len(orders()), 31230)
        self.assertEqual(Counter(r['problem'] for r in orders().values() if r['circulation_link']),
                         {'pairs': 377, 'original': 49})
        self.assertEqual(list(rows('geometry')), table('geometry', 428))
        seen = set()
        for row in rows('geometry'):
            n = int(row['geometry'])
            self.assertEqual(tuple(ids(row['drawings'])), hidden.geometry()[n])
            self.assertEqual(int(row['known_x']), int(n in known()))
            for i in ids(row['order_ids']):
                self.assertEqual(directions(orders()[i]), hidden.geometry()[n])
                self.assertEqual(orders()[i]['problem'], 'pairs')
                seen.add(i)
        self.assertEqual(len(seen), 66)
        self.assertEqual({i: int(orders()[i]['circulation_link']) for i in seen
                          if orders()[i]['circulation_link']}, {13285: 76, 16435: 76, 19375: 69})

    def test_signed_assignments(self):
        # The prior test re-evaluates all weights and both signs. Match each
        # field, including both common numerical changes in each product.
        self.assertEqual(list(rows('circulation')), table('circulation', 428))
        todo = set(product((13285, 16435, 19375), ('1/1', '1/2')))
        for row in rows('circulation'):
            i = int(row['order'])
            todo.remove((i, row['product']))
            self.assertEqual((orders()[i]['case'], orders()[i]['order'], orders()[i]['geometry']),
                             ('narrow', 'same', '1425'))
            self.assertEqual(orders()[i]['circulation_link'], row['link'])
        self.assertFalse(todo)

    def test_earlier_examples_and_selections(self):
        todo = {(name, i): r for name in ('results', 'examples') for i, r in enumerate(table(name, 428), 1)}
        self.assertEqual(len(todo), 2160)
        for row in rows('controls'):
            src = todo.pop((row['source'], int(row['row'])))
            for key in ('a', 'b', 'nu', 'eta', 'mode', 'choice'):
                self.assertEqual(src[key], row[key])
            self.assertEqual(row['earlier'], src['geometries'])
            a, b, v, eta = (F(row[k]) for k in ('a', 'b', 'nu', 'eta'))
            key = row['choice']
            zero, full = (proof.solve(a, b, v, t).decisions(eta) for t in (0, v))
            self.assertEqual(numbers(src), unpack(zero[MODES.index(row['mode'])], key))
            self.assertEqual(tuple(ids(row['zero_band'])), unpack(zero[5], key))
            self.assertEqual(tuple(ids(row['full_band'])), unpack(full[5], key))
        self.assertFalse(todo)

    def test_all_matchings_and_covers(self):
        self.assertEqual(list(rows('groups')), table('groups', 428))
        todo = set(product(SCOPES, {numbers(r) for r in rows('results')}))
        self.assertEqual(len(todo), 968)
        for row in rows('groups'):
            key, mask = scope(row), numbers(row)
            todo.remove((key, mask))
            pool, found = eligible(*key[:3]), selected(key, mask)
            hidden.Conflicts.counts(self, row, pool, 'eligible_')
            hidden.Conflicts.counts(self, row, found)
            hidden.Conflicts.certificates(self, row, found)
            self.assertEqual(row['status'], 'no link' if not pool else 'match' if found else 'separated')
            self.assertEqual(int(row['maps']), len({tag(orders()[i]) for i in found}))
            self.assertEqual(row['orders'], row['comparisons'])
            if key[0] == 'original':
                self.assertFalse(found)
            if not pool:
                self.assertEqual((row['case'], row['measurement']), ('upper', 'combined'))
        self.assertFalse(todo)
        self.assertEqual(Counter(r['status'] for r in rows('groups')),
                         {'match': 231, 'separated': 649, 'no link': 88})

    def test_exchanging_an_edge_never_uses_another_map(self):
        full = {i: orders()[i] for r in rows('geometry') for i in ids(r['order_ids'])}
        self.assertEqual(len({(tag(r), r['alert']) for r in full.values()}), 66)
        todo = {i for i, row in full.items() if row['geometry'] in ('22', '1893')}
        self.assertEqual(len(todo), 20)
        for row in table('replacements', 427):
            i = int(row['number'])
            todo.remove(i)
            hit, swap = full[i], full[int(row['replacement'])]
            for key in ('case', 'width_mm', 'accurate'):
                self.assertEqual(hit[key], swap[key])
                self.assertEqual(hit[key], row[key])
            self.assertEqual(swap['geometry'], '2205')
            for r in hit, swap:
                self.assertIn(int(r['geometry']), known())
                self.assertFalse(r['circulation_link'])
        self.assertFalse(todo)


class Archive(unittest.TestCase):
    def test_selections_and_minima(self):
        refs = {str(i): p for i, p in enumerate(proof.profiles().values(), 1)}
        seen = set()
        for row in chain(rows('results'), rows('examples')):
            p, key, mode = report(row), row['choice'], row['mode']
            if row['profile']:
                self.assertEqual((row['report'], p), ('profile', refs[row['profile']]))
            bits = proof.solve(*p[:4]).decisions(p[4])
            self.assertIn(bits, proof.profiles())
            self.assertEqual(numbers(row), unpack(bits[MODES.index(mode)], key))
            seen.add((row['report'], row['profile'], p, key, mode))
        samples = {t[:3] for t in seen}
        self.assertEqual(len(samples), 111)
        self.assertEqual(seen, {(*p, k, m) for p, k, m in product(samples, COUNTS, MODES)})
        self.assertEqual({p[1] for p in samples if p[1]}, refs.keys())
        pools = {'hidden_x': set(NUMBERS), 'known_x': known(), 'combined': {1425}}
        todo = set(product(samples, pools))
        for row in rows('minimum'):
            p, label = report(row), row['comparison']
            todo.remove(((row['report'], row['profile'], p), label))
            bits = proof.solve(*p[:4]).decisions(p[4])
            for k, mask in zip((*MODES, 'intersection'), (*bits, bits[1] & bits[4]), strict=True):
                self.assertEqual(row[k], least(pools[label], mask))
        self.assertFalse(todo)

    def test_result_totals(self):
        entries = {(numbers(r), r['measurement'], r['horizontal']): r for r in rows('groups')
                   if r['case'] == 'all' and r['problem'] == 'pairs'}
        for row in rows('results'):
            for key, mode, h in (('hidden', 'position', 'hidden'), ('known', 'position', 'known'),
                                 ('signed', 'combined', 'hidden'), ('signed', 'combined', 'known')):
                entry = entries[numbers(row), mode, h]
                self.assertEqual((row[key], row[key+'_disjoint']),
                                 (entry['comparisons'], entry['disjoint']))

    def test_first_costs_by_map_and_overall(self):
        first = {}
        for key in SCOPES:
            present = {int(orders()[i]['geometry']) for i in selected(key, NUMBERS)}
            have_link = bool(eligible(*key[:3]))
            for i, bits in enumerate(proof.profiles(), 1):
                costs = tuple(least(present, m) if have_link else 'no link' for m in bits)
                first.setdefault((key, *costs), i)
        self.assertEqual(len(first), 424)
        for row in rows('transitions'):
            key = scope(row), *(row[m] for m in MODES)
            self.assertEqual(str(first.pop(key)), row['first_profile'])
        self.assertFalse(first)

    def test_first_differences(self):
        first = {}
        for i, (x, r, s, j, c, t, h) in enumerate(proof.profiles(), 1):
            tests = dict(value=x, band_not_value=t & ~x, band_not_joint=t & ~j,
                         reading_not_band=r & ~t, category_not_band=c & ~t,
                         intersection_not_band=r & c & ~t, hidden_not_band=h & ~t, absent=~h)
            for label, bits in tests.items():
                for pos, option in enumerate(OPTIONS):
                    if bits & (1 << pos):
                        first.setdefault((*option, label), str(i))
        todo = set(OPTIONS)
        for row in rows('differences'):
            option = row['choice'], int(row['geometry'])
            todo.remove(option)
            for label in tests:
                self.assertEqual(row[label], first.pop((*option, label), ''))
        self.assertFalse(todo or first)

    def test_witnesses_and_all_uses(self):
        usage, totals = defaultdict(list), Counter()
        for name in ('results', 'examples'):
            for row in rows(name):
                for n, i in zip(numbers(row), ids(row['witnesses']), strict=True):
                    usage[i].append((report(row), row['mode'], n, row['choice']))
                    totals[name] += 1
        self.assertEqual(totals, dict(results=7276, examples=6018))
        self.assertEqual(sum(map(len, usage.values())), 13294)
        self.assertEqual(set(usage), set(range(1, 1108)))
        for row in rows('witnesses'):
            x, y = true_offsets(row)
            keys = set()
            for (a, b, v, tau, eta), mode, n, key in usage.pop(int(row['id'])):
                keys.add(key)
                self.assertEqual((int(row['geometry']), *(F(row[t]) for t in ('delta', 'a', 'b', 'lag'))),
                                 (n, D, a, b, v))
                if mode in ('value', 'reading', 'joint', 'band'):
                    ell = F(row['ell'])
                    self.assertTrue(-H <= ell < H)
                    self.assertLessEqual(max(distance(x, ell), distance(y, ell)), 0 if mode == 'value' else eta)
                else:
                    self.assertEqual(row['ell'], '')
                if mode in ('sign', 'joint'):
                    self.assertEqual(direction(x), direction(y))
                if mode in ('category', 'band'):
                    self.assertEqual(label(x, tau), label(y, tau))
            verify(self, row, keys)
        self.assertFalse(usage)

    def test_fixed_offsets_and_freely_chosen_offsets(self):
        tests = defaultdict(list)
        for row in rows('worked'):
            name, key = row['report'], row['choice']
            verify(self, row, {key})
            x, y = true_offsets(row)
            a, b, v, tau, eta, ell = (F(row[k]) for k in ('a', 'b', 'lag', 'tau', 'eta', 'ell'))
            self.assertTrue(-H <= ell < H)
            errors = distance(x, ell), distance(y, ell)
            self.assertLessEqual(max(errors), eta)
            self.assertEqual(errors, (F(row['error_a']), F(row['error_b'])))
            self.assertEqual((row['category_a'], row['category_b']), (label(x, tau), label(y, tau)))
            same = label(x, tau) == label(y, tau)
            self.assertEqual(int(row['same_category']), same)
            bits = proof.solve(a, b, v, tau).decisions(eta)[5]
            any_match = int(row['geometry']) in unpack(bits, key)
            self.assertEqual(int(row['any_match']), any_match)
            self.assertTrue(any_match or not same)
            tests[name].append((same, any_match))
            if name == 'outside':
                self.assertTrue(ell > v and max(x, y) < 0)
            if name == 'wrap':
                self.assertEqual((x, y, ell, *errors), (v, -v, -H, eta, eta))
            if name == 'half':
                self.assertEqual([F(row[f'far_{k}'])-F(row[f'facing_{k}']) for k in 'ab'], [H, -H])
                self.assertEqual((x, y, ell), (-H, -H, -H))
        self.assertEqual(len(tests), 11)
        self.assertEqual(tests['negative'], [(True, True)]*2+[(False, True)]*2+[(True, True)])
        self.assertEqual(tests['positive'], [(True, True), (False, True), (True, True)])
        self.assertEqual(tests['facing'], [(False, False)]*2+[(False, True)]+[(True, True)]*2)
        self.assertEqual(tests['far'], tests['facing'])


class Guarantees(unittest.TestCase):
    def test_positive_band_and_error_by_map_and_overall(self):
        pairs = set()
        for p in proof.reports():
            if not p[3]:
                continue
            truth = proof.solve(*p)
            for eta in truth.pieces()[1:]:
                t, h = truth.decisions(eta)[5:]
                pairs.add((t, h))
        entries = {(scope(row), numbers(row)): row for row in rows('groups')}
        losses = set()
        for t, h in pairs:
            for key in COUNTS:
                smaller, larger = unpack(t, key), unpack(h, key)
                if smaller != larger:
                    self.assertEqual(key, 'none')
                    self.assertLess(set(smaller), set(larger))
                    self.assertIn(2205, smaller)
                    losses.update(set(larger)-set(smaller))
                for group in SCOPES:
                    narrow, broad = entries[group, smaller], entries[group, larger]
                    self.assertEqual(narrow['status'], broad['status'])
                    self.assertEqual(narrow['disjoint'], broad['disjoint'])
                    if group[2] == 'combined':
                        self.assertEqual(narrow['comparisons'], broad['comparisons'])
        self.assertEqual(losses, {22, 1893})

    def test_all_map_costs_for_positive_band_and_error(self):
        # The previous test checks every actual mask against the bound alone.
        for a, b, v in proof.prior.triples():
            bits = proof.prior.solve(a, b, v).hidden
            for label, pool in (('hidden', set(NUMBERS)), ('known', known()), ('combined', {1425})):
                signed = label == 'combined'
                if not v or a == b == 0 or signed and 0 <= a <= b <= W:
                    expected = '0'
                elif -W <= a <= b <= 0:
                    expected = '1'
                elif 0 <= a <= b <= W:
                    expected = '2'
                elif a == b and abs(a) == H or signed and a >= W:
                    expected = '4'
                else:
                    expected = 'fail'
                self.assertEqual(least(pool, bits), expected, (a, b, v, label))

    def test_narrow_count_choices_and_precisions(self):
        seen = Counter()
        for row in rows('minimum'):
            name = row['report'].split('-')[0]
            if row['report'] == 'outer-reflection':
                self.assertEqual(row['band'], '4' if row['comparison'] == 'combined' else 'fail')
                continue
            if name not in ('outer', 'cross'):
                continue
            seen[name] += 1
            a, b, v, tau, eta = report(row)
            if row['comparison'] == 'hidden_x':
                self.assertEqual(row['band'], 'fail')
                continue
            cost = '4' if name == 'outer' else '2'
            exact_sign = name == 'cross' or eta <= F(1, 40)
            expected = cost if not eta or not tau and exact_sign else 'fail'
            self.assertEqual(row['band'], expected)
        self.assertEqual(seen, {'outer': 36, 'cross': 36})

    def test_constructions_at_both_band_edges(self):
        for epsilon in (F(1, 2000), F(1, 10**40)):
            for shifts, gaps in (((F('-.3'),)*2, (1, 1, 1, 1)),
                                 ((epsilon, -epsilon), (2, 1, 2, 1))):
                phases = [(0, W-epsilon/2, W+epsilon/2, shifts[0]),
                          (0, H+epsilon/2, H-epsilon/2, shifts[1])]
                for item in record(1425, D, phases):
                    self.assertEqual((item['steps'], item['start'], item['gaps']),
                                     ((0, 2, 0, -2), (-1, 0), gaps))
                offsets = tuple(q-p for _, p, q, _ in phases)
                self.assertEqual(offsets, (epsilon, -epsilon))
                self.assertEqual({label(t, epsilon) for t in offsets}, {'unresolved'})
                self.assertEqual({distance(t, 0) for t in offsets}, {epsilon})

    def test_exact_offset_with_fewer_counts(self):
        worked = {row['report']: row for row in rows('worked')}
        for label, first, second in (('two-exact', '1 2 2 1', '1 1 1 1'),
                                     ('lower-exact', '2 1 2 1', '2 1 1 2')):
            row = worked[label]
            self.assertEqual(row['lag_a'], row['lag_b'])
            self.assertEqual((row['gaps_a'], row['gaps_b']), (first, second))

    def test_two_positive_gaps(self):
        expected = {(name, str(i), str(j)): int(i == j == 2)
                    for name, i, j in product(('facing', 'far'), range(3), range(3))}
        for row in rows('examples'):
            if row['mode'] != 'band' or row['choice'] != 'none':
                continue
            key = tuple(row['report'].split('-'))
            if key[0] in ('facing', 'far'):
                n = 22 if key[0] == 'facing' else 1893
                self.assertEqual(int(n in numbers(row)), expected.pop(key))
        self.assertFalse(expected)
