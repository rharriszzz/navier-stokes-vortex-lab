"""R427. Verify the archive from absolute marks and cycles, without production formulas."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import chain, product
import unittest

from tests import ring_lag_plan_cycles as proof
from tests import test_ring_coexist_archive as coexist
from tests import test_ring_hidden_archive as hidden
from tests.test_ring_alignment_archive import SCOPES, scope
from tests.test_ring_arrows_archive import eligible, grouped
from tests.test_ring_clearance_archive import directions
from tests.test_ring_coexist_archive import CASES, tag
from tests.test_ring_components_archive import orders
from tests.test_ring_consistent_archive import coefficients
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_intervals_archive import numbers, record, verify
from tests.test_ring_lag_archive import inventory, known, selected
from tests.test_ring_order_archive import ids, records
from tests.test_ring_signs_archive import absolute

BASE = DOCS/'r427'
D, H, W = F(4, 5), F(2, 5), F(1, 5)
MODES = ('value', 'reading', 'sign', 'hidden')
COUNTS, NUMBERS = proof.graph.COUNTS, proof.graph.NUMBERS


def rows(name):
    with (BASE/(name+'.csv')).open(newline='') as stream:
        yield from csv.DictReader(stream)


def report(row):
    return tuple(F(row[k]) for k in ('a', 'b', 'nu', 'eta'))


def least(pool, mask):
    return next((cost for cost, key in zip(('0', '1', '2', '4'), COUNTS, strict=True)
                 if pool.isdisjoint(proof.graph.unpack(mask, key))), 'fail')


@cache
def totals():
    return {(numbers(r), r['measurement'], r['horizontal']): r for r in rows('groups')
            if r['case'] == 'all' and r['problem'] == 'pairs'}


class Continuum(unittest.TestCase):
    def test_absolute_cycle_assignments(self):
        g = proof.graph
        self.assertEqual((len(inventory()), sum(map(len, inventory().values()))), (39, 207))
        self.assertEqual((len(g.sources()), len(g.sources())*len(g.TARGETS)**2), (208, 16848))
        self.assertEqual(len(g.CYCLES), 20)
        self.assertEqual(Counter(map(len, g.local().values())), {0: 414, 2: 77, 3: 13})
        self.assertEqual((len(g.candidates()), len(g.clauses()), len(g.forms())), (766, 114, 72))

    def test_all_cuts_and_center_orders(self):
        levels = set(proof.levels())
        self.assertEqual(len(levels), 41)
        for c in range(-4, 5):
            for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                lo, hi = proof.graph.extrema((c, i, j))
                self.assertEqual((c, i, j) in levels, lo <= 2 and hi >= -2)
        self.assertEqual(len(proof.lines()), 32)
        self.assertEqual(proof.roots(), [F(k, 2) for k in range(-4, 5)])
        ranks = set()
        for a, b in proof.centers():
            values = [F(c, 5)+i*a+j*b for c, i, j in proof.levels()]
            interior = sorted({t for t in values if abs(t) <= H})
            ranks.add(tuple(-1 if t < -H else -2 if t > H else interior.index(t) for t in values))
            self.assertEqual(interior, [-t for t in reversed(interior)])
            self.assertEqual((interior[0], interior[-1]), (-H, H))
        self.assertEqual((len(proof.centers()), len(ranks)), (217, 217))
        self.assertEqual((BASE/'bounds.tsv').read_bytes(), proof.bounds_text().encode())

    def test_openness_and_shift_endpoints(self):
        # A feasible boundary assignment extends into both adjacent cells.
        for a, b in proof.centers():
            m, u, v, h = proof.graph.scaled(a, b, H)
            cells = proof.atoms(m, u, v, h)
            self.assertEqual(cells[0].lo, -h)
            self.assertEqual(cells[-1].hi, h)
            for j in range(0, len(cells), 2):
                for pos in (2, 3):
                    bits = cells[j][pos]
                    self.assertFalse(bits & ~cells[j-1][pos])
                    self.assertFalse(bits & ~cells[j+1][pos])
            self.assertTrue(-H <= a <= b <= H)

    def test_contacts_and_circular_gaps(self):
        totals = Counter()
        states = Counter()
        for p in proof.triples():
            answer = proof.solve(*p)
            totals['triples'] += 1
            totals['pairs'] += answer.pairs
            totals['seam'] += answer.seam
            totals['pieces'] += len(answer.pieces())
            states['never'] += 28-answer.hidden.bit_count()
            positive = 0
            for r, closed, bits in answer.changes:
                states[(r > 0, closed)] += bits.bit_count()
                if r:
                    positive += bits.bit_count()
                    self.assertLess(r, W/2)
                    self.assertFalse(closed)
                    self.assertIn(proof.graph.unpack(bits, 'none'), ((22,), (1893,)))
            self.assertLessEqual(positive, 1)
            self.assertEqual(answer.decisions(0)[1], answer.value)
            self.assertEqual(answer.decisions(H)[1], answer.hidden)
            if not p[2] or p[0] == p[1] == 0:
                self.assertEqual(answer.hidden, 0)
        self.assertEqual(totals, dict(triples=3221, pairs=701296, seam=94188, pieces=9887))
        self.assertEqual(states, {'never': 36068, (False, True): 50208,
                                  (False, False): 3800, (True, False): 112})

    def test_gap_endpoints_by_rank(self):
        checked = Counter()
        for a, b, v in proof.triples():
            result = proof.solve(a, b, v)
            for lo, hi, bit in result.bridges:
                key, n = proof.OPTIONS[bit.bit_length()-1]
                self.assertEqual(key, 'none')
                self.assertIn(n, (22, 1893))
                self.assertEqual((lo, hi), (0, (a if n == 22 else -b)-W))
                self.assertTrue(0 < hi < v <= W)
                self.assertIn((hi/2, False, bit), result.changes)
                checked[n] += 1
        self.assertEqual(checked, {22: 56, 1893: 56})

    def test_outcomes_and_information(self):
        self.assertEqual((BASE/'cases.tsv').read_bytes(), proof.cases_text().encode())
        self.assertEqual(len(proof.profiles()), 33)
        masks, positive, changes = set(), set(), Counter()
        for point in proof.triples():
            result = proof.solve(*point)
            for r in result.pieces():
                x, finite, sign, unseen = result.decisions(r)
                self.assertFalse(x & ~finite or x & ~sign or (finite | sign) & ~unseen)
                if r:
                    self.assertFalse(sign & ~finite)
                    if finite != unseen:
                        self.assertIn(2205, proof.graph.unpack(finite, 'none'))
                        positive.add((proof.graph.unpack(finite, 'none'),
                                      proof.graph.unpack(unseen, 'none')))
                        self.assertEqual((finite ^ unseen).bit_count(), 1)
                for bits in x, finite, sign, unseen:
                    active = [proof.graph.unpack(bits, k) for k in COUNTS]
                    masks.update(active)
                    self.assertTrue(all(set(v) >= set(w) for v, w in zip(active, active[1:])))
        self.assertEqual(len(positive), 2)
        self.assertEqual(len(masks), 11)
        self.assertEqual(masks, {numbers(r) for r in rows('groups')})
        for x, r, s, h in proof.profiles():
            changes[x != r, r != s, s != h, r != h] += 1
        self.assertEqual(sorted(changes.values()), [2, 2, 2, 8, 8, 11])

    def test_all_onset_fields(self):
        points = list(proof.triples())
        todo = set(product(range(1, len(points)+1), COUNTS))
        for row in rows('onsets'):
            i, key = int(row['bound']), row['choice']
            todo.remove((i, key))
            p = tuple(F(row[k]) for k in ('a', 'b', 'nu'))
            self.assertEqual(p, points[i-1])
            truth = proof.solve(*p)
            for n in NUMBERS:
                actual = next((('≥' if closed else '>')+str(r) for r, closed, bits in truth.changes
                               if n in proof.graph.unpack(bits, key)), 'never')
                self.assertEqual(row[f'g{n}'], actual)
            for name in ('value', 'sign', 'hidden'):
                self.assertEqual(tuple(ids(row[name])), proof.graph.unpack(getattr(truth, name), key))
        self.assertFalse(todo)


class Inventory(unittest.TestCase):
    def test_bound_inputs(self):
        for name, digest in (
            ('PLAN.md', 'd2772a8d365402d72a757cd001fcbfe002acbf296aca3b611804e0e99b812353'),
            ('inputs.sha256', 'd3077aaf2ce91ecb51341101d95d15487aba5803c114c8e5125abc1211b30d9f')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for h, p in manifest})), (1222, 1222))
        for digest, path in manifest:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)
        prior = [len(table(p.stem, 426)) for p in (DOCS/'r426').glob('*.csv')]
        new = [sum(1 for _ in rows(p.stem)) for p in BASE.glob('*.csv')]
        self.assertEqual((len(prior), sum(prior)), (13, 44371))
        self.assertEqual((len(new), sum(new)), (13, 25039))

    def test_orders_and_exclusions(self):
        self.assertEqual(Counter((r['problem'], r['group']) for r in table('readings', 395)),
                         {('pairs', 'alert'): 146, ('pairs', 'accurate'): 1023, ('pairs', 'other'): 1831,
                          ('original', 'alert'): 100, ('original', 'accurate'): 138,
                          ('original', 'open'): 2, ('original', 'unchanged'): 10})
        self.assertEqual(len(orders()), 31230)
        self.assertEqual(Counter(r['problem'] for r in orders().values() if r['circulation_link']),
                         {'pairs': 377, 'original': 49})
        todo = set().union(*(grouped()[case, 15] for case in CASES))
        self.assertEqual(len(todo), 66)
        self.assertEqual(list(rows('geometry')), table('geometry', 426))
        for r in rows('geometry'):
            n = int(r['geometry'])
            self.assertEqual(tuple(ids(r['drawings'])), hidden.geometry()[n])
            self.assertEqual(int(r['known_x']), int(n in known()))
            for i in ids(r['order_ids']):
                todo.remove(i)
                self.assertEqual(directions(orders()[i]), hidden.geometry()[n])
                self.assertEqual(orders()[i]['problem'], 'pairs')
        self.assertFalse(todo)

    def test_signed_values_and_joint_reversal(self):
        self.assertEqual(list(rows('circulation')), table('circulation', 426))
        links = {13285: '76', 16435: '76', 19375: '69'}
        todo = set(product(links, ('1/1', '1/2')))
        for r in rows('circulation'):
            i = int(r['order'])
            todo.remove((i, r['product']))
            o = orders()[i]
            self.assertEqual((o['case'], o['products']), ('narrow', '1/1 1/2'))
            self.assertEqual((o['order'], o['circulation_link']), ('same', links[i]))
            for side, family in zip(('facing', 'far'), r['product'].split('/'), strict=True):
                values, = [coexist.read(line['values']) for line in coexist.block('families', tag(o), side)
                           if line['kind'] == 'joint' and line['family'] == family]
                self.assertEqual(len(values), 16)
                for value, (mid, cost) in zip(values, coexist.radii(tag(o), side), strict=True):
                    self.assertLessEqual(abs(value-mid), 4*cost)
                u, v = (coexist.reading(tag(o), int(o[k]), side, values) for k in ('alert', 'accurate'))
                self.assertEqual(F(r[side+'_mm2_s']), u)
                self.assertEqual(u, v)
                for k in ('alert', 'accurate'):
                    source = records('pairs')[int(o[k])]
                    pos = ('facing', 'far').index(side)
                    i, j = (divmod(int(source[t]), 5)[pos] for t in ('first', 'second'))
                    backwards = coefficients(j, i)
                    self.assertEqual(coexist.dot([backwards[t] for t in coexist.NAMES], values), -u)
        self.assertFalse(todo)

    def test_replacements_on_every_map(self):
        todo = set()
        for r in rows('geometry'):
            if int(r['geometry']) in (22, 1893):
                todo.update(ids(r['order_ids']))
        self.assertEqual(len(todo), 20)
        for row in rows('replacements'):
            i = int(row['number'])
            todo.remove(i)
            hit, swap = orders()[i], orders()[int(row['replacement'])]
            for name in ('case', 'width_mm', 'accurate'):
                self.assertEqual(row[name], hit[name])
                self.assertEqual(row[name], swap[name])
            self.assertEqual((row['geometry'], row['alert']), (hit['geometry'], hit['alert']))
            self.assertEqual((swap['geometry'], swap['alert']), ('2205', row['other_alert']))
            for r in hit, swap:
                self.assertIn(int(r['geometry']), known())
                self.assertFalse(r['circulation_link'])
        self.assertFalse(todo)
        full = [orders()[n] for r in rows('geometry') for n in ids(r['order_ids'])]
        self.assertEqual(len({(tag(r), r['alert']) for r in full}), 66)

    def test_every_matching_and_cover(self):
        masks = {numbers(r) for r in rows('results')}
        todo = set(product(SCOPES, masks))
        self.assertEqual(len(todo), 968)
        earlier = {(*scope(r), numbers(r)): r for r in table('groups', 426)}
        for r in rows('groups'):
            key, mask = scope(r), numbers(r)
            todo.remove((key, mask))
            pool, found = eligible(*key[:3]), selected(key, mask)
            hidden.Conflicts.counts(self, r, pool, 'eligible_')
            hidden.Conflicts.counts(self, r, found)
            hidden.Conflicts.certificates(self, r, found)
            self.assertEqual(r['status'], 'no link' if not pool else 'match' if found else 'separated')
            self.assertEqual(int(r['maps']), len({tag(orders()[i]) for i in found}))
            self.assertEqual(r['orders'], r['comparisons'])
            distinct = {(tag(orders()[i]), orders()[i]['accurate']) for i in found}
            self.assertEqual(int(r['disjoint']), len(distinct))
            self.assertEqual(r, earlier[*key, mask])
            if key[0] == 'original':
                self.assertFalse(found)
            if not pool:
                self.assertEqual((r['case'], r['measurement']), ('upper', 'combined'))
        self.assertFalse(todo)
        self.assertEqual(Counter(r['status'] for r in rows('groups')),
                         {'match': 231, 'separated': 649, 'no link': 88})

    def test_all_prospective_and_fixed_controls(self):
        todo = {}
        for j, r in enumerate(table('controls', 426), 1):
            if r['test'] == 'hidden' or r['lag_sign'] == 'reported':
                todo[r['source'], j] = r
        for name in ('examples', 'results'):
            todo.update({('426-'+name, j): r for j, r in enumerate(table(name, 426), 1)})
        self.assertEqual(len(todo), 7988)
        count = 0
        for row in rows('controls'):
            old = todo.pop((row['source'], int(row['row'])))
            a, b, v, eta = report(row)
            key, mode = row['choice'], row['mode']
            self.assertEqual((F(old['a']), F(old['b']), old['choice']), (a, b, key))
            if 'ell' not in old:
                self.assertEqual((mode, v, eta), (old['test'], F(old['nu']), H))
                self.assertEqual(row['relation'], 'equal')
            else:
                ell = F(old['ell'])
                self.assertEqual(eta, F(old['eta']))
                self.assertEqual(v, min(H, abs(ell)+(0 if old['mode'] == 'exact' else eta)))
                self.assertEqual(mode, 'reading' if old['mode'] == 'arc' else 'value')
            truth = proof.solve(a, b, v).decisions(eta)[MODES.index(mode)]
            self.assertEqual(numbers(row), proof.graph.unpack(truth, key))
            self.assertLessEqual(set(numbers(old)), set(numbers(row)))
            strict = numbers(old) != numbers(row)
            count += strict
            self.assertEqual(row['relation'], 'subset' if strict else 'equal')
        self.assertFalse(todo)
        self.assertEqual(count, 3056)


class Archive(unittest.TestCase):
    def test_all_selections(self):
        refs = {str(i): p for i, p in enumerate(proof.profiles().values(), 1)}
        seen = set()
        for r in chain(rows('results'), rows('examples')):
            p = report(r)
            key, mode = r['choice'], r['mode']
            if r['profile']:
                self.assertEqual((r['report'], p), ('profile', refs[r['profile']]))
            bits = proof.solve(*p[:3]).decisions(p[3])
            self.assertIn(bits, proof.profiles())
            expected = proof.graph.unpack(bits[MODES.index(mode)], key)
            self.assertEqual(numbers(r), expected)
            for m, h in product(('position', 'combined'), ('known', 'hidden')):
                label = h if m == 'position' else 'signed'
                selection = totals()[expected, m, h]
                self.assertEqual((r[label], r[label+'_disjoint']),
                                 (selection['comparisons'], selection['disjoint']))
            self.assertEqual(int(r['signed']), 3 if 1425 in expected else 0)
            seen.add((r['report'], r['profile'], p, key, mode))
        samples = {t[:3] for t in seen}
        self.assertEqual(len(samples), 84)
        self.assertEqual(seen, {(*p, k, m) for p, k, m in product(samples, COUNTS, MODES)})
        self.assertEqual({p[1] for p in samples if p[1]}, refs.keys())
        pools = {'hidden_x': set(NUMBERS), 'known_x': known(), 'combined': {1425}}
        todo = set(product(samples, pools))
        for r in rows('minimum'):
            p = report(r)
            label = r['comparison']
            todo.remove(((r['report'], r['profile'], p), label))
            for mode, bits in zip(MODES, proof.solve(*p[:3]).decisions(p[3]), strict=True):
                self.assertEqual(r[mode], least(pools[label], bits))
        self.assertFalse(todo)

    def test_all_scope_minima_and_disjoint_counts(self):
        # Check each positive-radius outcome even when its saved example has η = 0.
        positive = {proof.solve(*p).decisions(r) for p in proof.triples()
                    for r in proof.solve(*p).pieces() if r}
        first = {}
        groups = {(scope(r), numbers(r)): r for r in rows('groups')}
        for key in SCOPES:
            pool = selected(key, NUMBERS)
            present = {int(orders()[i]['geometry']) for i in pool}
            linked = bool(eligible(*key[:3]))
            for i, bits in enumerate(proof.profiles(), 1):
                transition = tuple(least(present, m) if linked else 'no link' for m in bits)
                first.setdefault((key, *transition), i)
                if bits in positive:
                    self.assertEqual(transition[1], transition[3])
                    for choice in COUNTS:
                        r, h = (groups[key, proof.graph.unpack(bits[j], choice)] for j in (1, 3))
                        for field in ('disjoint', 'status'):
                            self.assertEqual(r[field], h[field])
        self.assertEqual(len(first), 310)
        for row in rows('transitions'):
            key = scope(row), *(row[m] for m in MODES)
            self.assertEqual(str(first.pop(key)), row['first_profile'])
        self.assertFalse(first)

    def test_first_differences(self):
        first = {}
        for i, (x, r, s, h) in enumerate(proof.profiles(), 1):
            masks = dict(value=x, reading_not_value=r & ~x, sign_not_value=s & ~x,
                         reading_not_sign=r & ~s, sign_not_reading=s & ~r,
                         hidden_not_sign=h & ~s, hidden_not_reading=h & ~r, absent=~h)
            for label, bits in masks.items():
                for j, option in enumerate(proof.OPTIONS):
                    if bits & (1 << j):
                        first.setdefault((*option, label), str(i))
        todo = set(proof.OPTIONS)
        for row in rows('differences'):
            key = row['choice'], int(row['geometry'])
            todo.remove(key)
            for label in masks:
                self.assertEqual(row[label], first.pop((*key, label), ''))
        self.assertFalse(todo or first)

    def test_all_constructions_and_reversals(self):
        usage = defaultdict(list)
        for row in chain(rows('results'), rows('examples')):
            for n, i in zip(numbers(row), ids(row['witnesses']), strict=True):
                usage[i].append((report(row), row['mode'], n, row['choice']))
        self.assertEqual(sum(map(len, usage.values())), 5699)
        self.assertEqual(set(usage), set(range(1, 1226)))
        separate = calls = 0
        for w in rows('witnesses'):
            x, y = F(w['lag_a']), F(w['lag_b'])
            separate += x != y
            keys = set()
            for point, mode, n, key in usage.pop(int(w['id'])):
                a, b, v, r = point
                keys.add(key)
                self.assertEqual((n, D, a, b, v), (int(w['geometry']),
                                 *(F(w[t]) for t in ('delta', 'a', 'b', 'lag'))))
                if mode in ('value', 'reading'):
                    ell = F(w['ell'])
                    self.assertTrue(-H <= ell < H)
                    for t in x, y:
                        self.assertLessEqual(min(abs(t-ell+k*D) for k in (-1, 0, 1)),
                                             0 if mode == 'value' else r)
                else:
                    self.assertEqual(w['ell'], '')
                if mode == 'sign':
                    self.assertGreater(x*y, 0)
                calls += x != y
            verify(self, w, keys)
        self.assertFalse(usage)
        self.assertEqual((separate, calls), (363, 845))

    def test_worked_contacts(self):
        worked = {r['report']: r for r in rows('worked')}
        self.assertEqual(len(worked), 7)
        for name, row in worked.items():
            verify(self, row, {row['choice']})
            ell, eta, v = map(F, (row['ell'], row['eta'], row['lag']))
            x, y = F(row['lag_a']), F(row['lag_b'])
            distances = [min(abs(t-ell+k*D) for k in (-1, 0, 1)) for t in (x, y)]
            self.assertLessEqual(max(distances), eta)
            if name == 'outside':
                self.assertEqual((ell, x, y, eta, v), (-H, F('.25'), F('-.25'), F('.15'), F('.25')))
                self.assertEqual(distances, [eta, eta])
                self.assertGreater(abs(ell), v)
                self.assertGreater(abs(y-x), 2*eta)
            if name == 'half':
                self.assertEqual([F(row[f'far_{t}'])-F(row[f'facing_{t}']) for t in 'ab'], [H, -H])
                self.assertEqual((ell, x, y, eta), (-H, -H, -H, 0))

    def test_shrinking_ambiguity_at_fixed_shift(self):
        for t in (F(1, 4000), F(1, 10**12), F(1, 10**40)):
            s = F('-.30')
            phases = ((0, W-t, W+t, s), (0, H+t, H-t, s))
            self.assertEqual(tuple(q-p for _, p, q, _ in phases), (2*t, -2*t))
            for reverse in (False, True):
                u, v = record(1425, D, phases, reverse)
                for k in ('steps', 'start', 'end', 'gaps'):
                    self.assertEqual(u[k], v[k])
                self.assertEqual(u['gaps'], (1, 1, 1, 1))
                self.assertEqual(u['steps'], (0, -2, 0, 2) if reverse else (0, 2, 0, -2))

    def test_absolute_ties_keep_higher_index(self):
        small = F(1, 10**20)
        for s, y in product((-H, -W, 0, W, H), (-1, 0, 1)):
            p = (y-s+H) % D
            mark = absolute(D, p, s)[y+1]
            self.assertEqual(y-s-p-mark*D, -H)
            self.assertEqual(absolute(D, p+small, s)[y+1], mark-1)
            self.assertEqual(absolute(D, p-small, s)[y+1], mark)


class Report(unittest.TestCase):
    def test_all_map_minima_for_each_instrument(self):
        """Read the rule from containment of [a,b], independently of the geometry table."""
        for a, b, v in proof.triples():
            central = -W <= a <= b <= W
            left = central and b <= 0
            right = central and a >= 0
            edge = a == b and abs(a) == H
            outer = W <= a or a == b == -H
            for label, pool in (('hidden', set(NUMBERS)), ('known', known()), ('combined', {1425})):
                signed = label == 'combined'
                for mode, bits in zip(MODES, proof.solve(a, b, v).decisions(H), strict=True):
                    refine = label != 'hidden' and mode in ('value', 'sign') and 0 < v <= W
                    extra = False
                    if label != 'hidden' and mode == 'value' and v > W:
                        intervals = ((a, b),) if signed else ((a, b), (-b, -a))
                        extra = any(-H < p == q < -W or v-3*W <= p < q <= -v for p, q in intervals)
                    if not v or a == b == 0 or signed and right:
                        cost = '0'
                    elif left:
                        cost = '1'
                    elif right or refine and central:
                        cost = '2'
                    elif edge or signed and outer or refine or extra:
                        cost = '4'
                    else:
                        cost = 'fail'
                    self.assertEqual(least(pool, bits), cost, (a, b, v, label, mode))

    def test_plot_count_limits(self):
        a, b = F('-.35'), F('-.25')
        for v in proof.bounds(a, b):
            result = proof.solve(a, b, v)
            for eta in result.pieces():
                actual = tuple(least({1425}, x) for x in result.decisions(eta))
                if not v:
                    self.assertEqual(actual, ('0',)*4)
                else:
                    value = '4' if v <= F('.25') else 'fail'
                    sign = '4' if v <= W else 'fail'
                    self.assertEqual(actual, (value, 'fail' if eta else value, sign, 'fail'))

    def test_plot_shared_reading(self):
        outer, = [r for r in rows('worked') if r['report'] == 'outer']
        eta = F(outer['eta'])
        x, y = (F(outer['lag_'+t]) for t in 'ab')
        self.assertEqual((eta, x, y, F(outer['ell'])), (F('.001'), F('.0005'), -F('.0005'), 0))
        self.assertEqual((max(x, y)-eta, min(x, y)+eta), (-F('.0005'), F('.0005')))
        for t in 'ab':
            self.assertEqual((outer['shift_'+t], outer['start_'+t], outer['end_'+t]),
                             ('-3/10', '-1 0', '1 -2'))

    def test_plot_disjoint_jump(self):
        tally = Counter()
        for r in rows('examples'):
            if (r['report'].startswith('facing-') and r['mode'] == 'reading'
                    and r['choice'] == 'none' and F(r['nu']) == W):
                after = F(r['eta']) > F('.075')
                tally[after] += 1
                self.assertEqual(22 in numbers(r), after)
                self.assertEqual((int(r['hidden']), int(r['known'])), (46+10*after, 26+10*after))
                self.assertEqual((r['hidden_disjoint'], r['known_disjoint']), ('30', '10'))
        self.assertEqual(tally, {False: 3, True: 3})

    def test_report_examples(self):
        # In the order value, finite reading, sign, bound only.
        expected = {'outer-exact': '44xx', 'outer-positive': '4xxx', 'outer-tiny': '4xxx',
                    'outer-sign': '4x4x', 'left-limit': 'xxxx', 'right-limit': 'xxxx',
                    'bound-limit': 'xxxx', 'central-exact': '222x', 'central-positive': '2x2x',
                    'central-tiny': '2x2x', 'central-looser': 'xxxx', 'central-zero': '0000'}
        seen = set()
        for row in rows('minimum'):
            name = row['report']
            if name in expected:
                actual = ''.join(row[m] for m in MODES).replace('fail', 'x')
                want = expected[name]
                if row['comparison'] == 'hidden_x' and F(row['nu']):
                    want = 'xxxx'
                self.assertEqual(actual, want, (name, row['comparison']))
                seen.add((name, row['comparison']))
        self.assertEqual(len(seen), 3*len(expected))
