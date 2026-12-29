"""R431. Independent checks of the two edges, archived records and maxima."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import chain, pairwise, product
import unittest

from tests import ring_lag_edges_cycles as proof
from tests import test_ring_hidden_archive as hidden
from tests import test_ring_lag_report_archive as old
from tests.test_ring_alignment_archive import SCOPES, scope
from tests.test_ring_arrows_archive import eligible
from tests.test_ring_coexist_archive import tag
from tests.test_ring_components_archive import orders
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_intervals_archive import numbers, verify
from tests.test_ring_lag_archive import known, selected
from tests.test_ring_lag_joint_archive import distance, true_offsets
from tests.test_ring_lag_plan_archive import COUNTS, D, H, NUMBERS, least
from tests.test_ring_lag_report_archive import covered, mask, span, together, unpack, vertices
from tests.test_ring_order_archive import ids

BASE = DOCS/'r431'
graph = proof.graph


def rows(name):
    return table(name, 431)


def report(r):
    return (*(F(r[k]) for k in ('a', 'b', 'nu', 'minus', 'plus')),
            r['direction'], F(r['ell']), F(r['eta']))


def classify(x, m, p):
    return proof.DIRECTIONS[0 if x < -m else 2 if x > p else 1]


def possible_offsets(v, m, p, d, ell, eta):
    """Test true coordinates at each cut and between cuts, without projecting a category."""
    cuts = {-H, H, -v, v, -m, p}
    cuts.update(ell+r+j for r in (-eta, eta) for j in (-D, 0, D) if -H < ell+r+j < H)
    pieces = []
    for u, z in pairwise(sorted(cuts)):
        for lo, hi, point in ((u, u, True), (u, z, False)):
            x = (lo+hi)/2
            if abs(x) > v or classify(x, m, p) != d or distance(x, ell) > eta:
                continue
            start, left = lo, point
            if pieces and pieces[-1][1] == lo and (point or pieces[-1][3]):
                start, _, left, _ = pieces.pop()
            pieces.append((start, hi, left, point))
    return pieces


def box(r):
    return tuple(span({k: r[prefix+k] for k in ('lo', 'hi', 'left', 'right')})
                 for prefix in ('minus_', 'plus_'))


def includes(s, x):
    a, b, l, r = s
    return (a < x or a == x and l) and (x < b or x == b and r)


@cache
def advance(a, b, v, m, p, eta):
    """Exact union and all distinct possible answers on the three reading circles."""
    seen = set()
    combined = 0
    for d in proof.DIRECTIONS:
        for *_, bits in proof.sweep((a, b, v, m, p, d), eta):
            if bits is not None:
                combined |= bits
                seen.add(bits)
    return combined, seen


class Continuum(unittest.TestCase):
    def test_category_ranks(self):
        p = proof.prior
        self.assertEqual((len(graph.candidates()), len(graph.forms())), (766, 72))
        self.assertEqual((len(p.levels()), len(p.lines()), len(p.roots()), len(p.centers())),
                         (41, 32, 9, 217))
        counts = Counter()
        for a, b, v, m, t, d in proof.parameters():
            if d == 'unresolved':
                self.assertTrue(0 <= min(m, t) <= max(m, t) == v <= H)
            else:
                u, w = (m, t) if d == 'negative' else (t, m)
                self.assertTrue(0 <= u < v <= w == H)
            counts[a, b, d] += 1
        for a, b in p.centers():
            n = len(p.bounds(a, b))
            self.assertEqual(counts[a, b, 'unresolved'], n*n)
            for d in ('negative', 'positive'):
                self.assertEqual(counts[a, b, d], (n*n-1)//2)
        self.assertEqual(sum(counts.values()), 106025)

    def test_every_direction_and_count_vector(self):
        samples, counts = proof.profiles()
        self.assertEqual(counts, dict(negative=26452, unresolved=53121, positive=26452,
                                     cells=1349688, contacts=698292, pairs=25604640,
                                     blocks=24360977, split=10883813))
        self.assertEqual((BASE/'cases.tsv').read_text(), proof.cases_text())
        self.assertEqual(Counter(d for d, _ in samples),
                         {'unresolved': 102, 'negative': 68, 'positive': 19})
        self.assertEqual({m for d, m in samples if d == 'unresolved'}, {m for d, m in samples})
        self.assertEqual(len({s for _, m in samples for s in unpack(m)}), 38)
        for (d, bits), p in samples.items():
            self.assertEqual((d, bits), (p[5], proof.answer(*p)))
            self.assertTrue(all(set(x) >= set(y) for x, y in pairwise(unpack(bits))))

    def test_concrete_arcs_in_all_representatives(self):
        for p in {point[:6] for point in proof.profiles()[0].values()}:
            unit, atoms = proof.cells(*p)
            for i, j, bits in proof.previous.blocks(atoms):
                ell, eta = proof.previous.arc(unit, atoms, i, j)
                self.assertTrue(-H <= ell < H and 0 <= eta < H)
                self.assertEqual(proof.answer(*p, ell, eta), bits)

    def test_three_new_vectors_on_moving_one_edge(self):
        old_ids = {(r['direction'], mask(r)): r['profile'] for r in old.rows('profiles')}
        new = {}
        for i, ((d, bits), r) in enumerate(zip(proof.profiles()[0], rows('profiles'), strict=True), 1):
            self.assertEqual((str(i), d, unpack(bits)), (r['profile'], r['direction'], mask(r)))
            prior = old_ids.pop((d, unpack(bits)), '')
            self.assertEqual(r['symmetric_profile'], prior)
            if not prior:
                a, b, v, m, p, direction, ell, eta = proof.profiles()[0][d, bits]
                self.assertEqual(direction, 'unresolved')
                self.assertLess(m, p)
                self.assertEqual(unpack(bits)[:3], ((177, 481, 1425, 1577),)*2+((481, 1577),))
                before = proof.answer(a, b, v, p, p, d, ell, eta)
                self.assertEqual(unpack(before), unpack(bits)[:3]+((481, 1577),))
                new[i] = graph.unpack(bits, 'all')
        self.assertFalse(old_ids)
        self.assertEqual(new, {119: (481,), 121: (1577,), 128: ()})

    def test_symmetric_and_advance_controls(self):
        for i, (r, source) in enumerate(zip(rows('controls'), old.rows('minimum'), strict=True), 1):
            self.assertEqual((r['source'], r['row'], r['tau'], r['feasible']),
                             ('minimum', str(i), source['tau'], source['feasible']))
            a, b, v, t, d, ell, eta = old.report(source)
            bits = proof.answer(a, b, v, t, t, d, ell, eta)
            self.assertEqual(bits, proof.previous.answer(a, b, v, t, d, ell, eta))
            self.assertEqual(mask(r), unpack(bits or 0))
            before = advance(a, b, v, t, t, eta)[0]
            self.assertEqual(before, proof.previous.band.solve(a, b, v, t).decisions(eta)[5])
            self.assertEqual(tuple(tuple(ids(r['union_'+k])) for k in COUNTS), unpack(before))


class Disjoint(unittest.TestCase):
    def test_all_exact_offsets_and_two_positive_edges(self):
        counts = Counter()
        for a, b, v in proof.prior.triples():
            _, atoms = proof.cells(a, b, v, v, v, 'unresolved')
            diagonal = {graph.pack(x.first & x.second) for x in atoms}
            zero = together(x for x in atoms if x.lo <= 0 <= x.hi)
            reference = proof.prior.solve(a, b, v)
            self.assertEqual(together(atoms), reference.hidden)
            for key in COUNTS:
                exact = {covered(graph.unpack(m, key)) for m in diagonal}
                self.assertIn(covered(graph.unpack(reference.value, key)), exact)
                full = covered(graph.unpack(reference.hidden, key))
                if full in exact:
                    counts['exact'] += 1
                else:
                    self.assertGreater(v, 0)
                    self.assertEqual(covered(graph.unpack(zero, key)), full)
                    counts['near_zero'] += 1
        self.assertEqual(counts, dict(exact=11382, near_zero=1502))

    def test_all_segments_when_at_least_one_edge_is_zero(self):
        """Use both closed half intervals as an upper bound for any such category."""
        counts = Counter()
        for a, b, v in proof.prior.triples():
            _, atoms = proof.cells(a, b, v, v, v, 'unresolved')
            diagonal = 0
            for x in atoms:
                diagonal |= graph.pack(x.first & x.second)
            halves = together(x for x in atoms if x.lo >= 0) | together(x for x in atoms if x.hi <= 0)
            for key in COUNTS:
                exact = covered(graph.unpack(diagonal, key))
                upper = covered(graph.unpack(halves, key))
                self.assertLessEqual(exact, upper)
                if exact == upper:
                    counts['same'] += 1
                    continue
                new, = [n for n in graph.unpack(halves, key) if vertices()[n] & (upper-exact)]
                self.assertEqual(key, 'all')
                self.assertIn(new, (177, 1425))
                counts[new] += 1
                bit = 1 << graph.OPTIONS.index((key, new))
                found = False
                for i, x in enumerate(atoms):
                    for j, y in enumerate(atoms[i:], i):
                        if x.lo < 0 and y.hi > 0:
                            continue
                        assignments = (x.first & y.second) | (y.first & x.second)
                        if not graph.pack(assignments) & bit:
                            continue
                        # Any two points in these cells include a part of both
                        # endpoint cells and every intervening cell in their span.
                        bits = together(atoms[i:j+1])
                        self.assertEqual(covered(graph.unpack(bits, key)), upper)
                        counts['segments'] += 1
                        counts['with_zero'] += x.sign == 0 or y.sign == 0
                        counts['contacts'] += x.point or y.point
                        found = True
                self.assertTrue(found)
        self.assertEqual(counts, {'same': 12824, 177: 30, 1425: 30, 'segments': 1706,
                                  'contacts': 1266, 'with_zero': 340})

    def test_every_archived_maximum(self):
        sizes = {int(r['geometry']): len(ids(r['order_ids'])) for r in rows('geometry')}

        def size(group):
            return sum(sizes[n] for n in group)

        settings = {}
        for r in rows('minimum'):
            a, b, v, m, p, d, ell, eta = report(r)
            data = a, b, v, m, p, eta
            self.assertEqual(settings.setdefault(r['setup'], data), data)
        self.assertEqual(len(settings), len(set(settings.values())))
        todo = set(product(settings, COUNTS))
        for r in rows('maxima'):
            key = r['choice']
            todo.remove((r['setup'], key))
            data = settings[r['setup']]
            a, b, v, m, p, d, ell, eta = report(r)
            self.assertEqual((a, b, v, m, p, eta), data)
            total, seen = advance(*data)
            group = graph.unpack(total, key)
            saved = graph.unpack(proof.answer(*report(r)), key)
            choices = {graph.unpack(x, key) for x in seen}
            self.assertEqual(group, tuple(ids(r['union'])))
            self.assertEqual(saved, tuple(ids(r['kept'])))
            self.assertEqual(covered(group), covered(saved))
            self.assertEqual(len(covered(group)), int(r['tagged_vertices']))
            self.assertEqual((int(r['total']), int(r['kept_total'])), (size(group), size(saved)))
            self.assertEqual(size(saved), max(size(x) for x in choices if covered(x) == covered(group)))
            self.assertEqual(int(r['largest_single']), max(map(size, choices)))
            self.assertEqual((int(r['full_list']), int(r['full_vector'])), (group in choices, total in seen))
            targets = tuple(map(covered, unpack(total)))
            self.assertEqual(int(r['joint_disjoint']), any(tuple(map(covered, unpack(bits))) == targets
                                                           for bits in seen))
        self.assertFalse(todo)

    def test_largest_total_and_maxima_for_different_choices_can_conflict(self):
        """Read the possible disjoint sizes directly off the accurate endpoint IDs."""
        settings = -H, F('-.35'), F('.25'), F('.25'), F(0), F(0)
        total, seen = advance(*settings)
        key, = [k for k in SCOPES if k[0] == 'pairs' and k[1][0] == 'all'
                and k[2:] == ('position', 'hidden')]

        def score(bits, choice):
            found = selected(key, graph.unpack(bits, choice))
            return len(found), len({(tag(orders()[i]), orders()[i]['accurate']) for i in found})

        self.assertEqual(score(total, 'none'), (66, 30))
        self.assertEqual(score(total, 'all'), (20, 20))
        self.assertEqual(max(score(bits, 'none') for bits in seen), (50, 20))
        self.assertEqual(max(score(bits, 'none')[::-1] for bits in seen), (30, 46))
        self.assertFalse(any(score(bits, 'none')[1] == 30 and score(bits, 'all')[1] == 20
                             for bits in seen))
        self.assertTrue(any(score(bits, 'all')[1] == 20 for bits in seen))


class Inventory(unittest.TestCase):
    def test_inputs(self):
        for name, digest in (
            ('PLAN.md', 'c49cc64c418cd8defae79ba29ea964992c7131f75023de6afc151fcb0be4c94d'),
            ('inputs.sha256', '643d403a525a9d38c32ea1396b45e6830e4358b96347f6bbcc016469a01dbf0a')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for _, p in manifest})), (1346, 1346))
        for digest, path in manifest:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)
        prior = [len(old.rows(p.stem)) for p in old.BASE.glob('*.csv')]
        self.assertEqual((len(prior), sum(prior)), (12, 27128))

    def test_same_identities_and_exclusions(self):
        self.assertEqual(rows('geometry'), old.rows('geometry'))
        self.assertEqual(rows('circulation'), old.rows('circulation'))
        old.Inventory.test_same_orders_and_exclusions(self)
        old.Inventory.test_signed_products(self)

    def test_every_order_set_matching_and_cover(self):
        sets = {tuple(n for n, keep in zip(NUMBERS, flags, strict=True) if keep)
                for flags in product((False, True), repeat=len(NUMBERS))}
        attainable = {m for _, bits in proof.profiles()[0] for m in unpack(bits)}
        self.assertEqual([r for r in rows('groups') if numbers(r) in attainable], old.rows('groups'))
        todo = set(product(SCOPES, sets))
        self.assertEqual(len(todo), 11264)
        inputs = {k: eligible(*k[:3]) for k in SCOPES}
        expected = {k: (len(pool), len({hidden.ordered(orders()[i])[:2] for i in pool}))
                    for k, pool in inputs.items()}
        for row in rows('groups'):
            key, m = scope(row), numbers(row)
            todo.remove((key, m))
            pool, found = inputs[key], selected(key, m)
            self.assertEqual((int(row['eligible_orders']), int(row['eligible_comparisons'])), expected[key])
            hidden.Conflicts.counts(self, row, found)
            hidden.Conflicts.certificates(self, row, found)
            self.assertEqual(row['status'], 'no link' if not pool else 'match' if found else 'separated')
            self.assertEqual(int(row['maps']), len({tag(orders()[i]) for i in found}))
            self.assertEqual(int(row['disjoint']), len({(tag(orders()[i]), orders()[i]['accurate'])
                                                       for i in found}))
            self.assertEqual(row['orders'], row['comparisons'])
            if key[0] == 'original':
                self.assertFalse(found)
            if not pool:
                self.assertEqual((row['case'], row['measurement']), ('upper', 'combined'))
        self.assertFalse(todo)
        self.assertEqual(Counter(r['status'] for r in rows('groups')),
                         {'match': 3253, 'separated': 6987, 'no link': 1024})

    def test_minimum_and_totals_for_each_map(self):
        totals = {(scope(r), numbers(r)): r for r in rows('groups')}
        samples = {str(i): bits for i, (_, bits) in enumerate(proof.profiles()[0], 1)}
        todo = set(product(samples, SCOPES))
        self.assertEqual(len(todo), 16632)
        pools = {key: {int(orders()[i]['geometry']) for i in selected(key, NUMBERS)}
                 for key in SCOPES}
        for row in rows('by_map'):
            key, i = scope(row), row['profile']
            todo.remove((i, key))
            bits = samples[i]
            ok = bool(eligible(*key[:3]))
            self.assertEqual(row['least'], least(pools[key], bits) if ok else 'no link')
            for k in COUNTS:
                ref = totals[key, graph.unpack(bits, k)]
                self.assertEqual(row[k], ref['comparisons']+'/'+ref['disjoint'] if ok else '')
        self.assertFalse(todo)


class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profiles = {key: str(i) for i, key in enumerate(proof.profiles()[0], 1)}
        cls.pools = {'hidden': set(NUMBERS), 'known': known(), 'signed': {1425}}

    def check_decision(self, r, bits):
        self.assertEqual(r['feasible'], str(int(bits is not None)))
        self.assertEqual(r['profile'], self.profiles[r['direction'], bits] if bits is not None else '')
        for name, pool in self.pools.items():
            self.assertEqual(r[name], '' if bits is None else least(pool, bits))

    def test_true_intervals(self):
        found = defaultdict(list)
        for r in rows('offsets'):
            parts = found[r['report'], r['profile']]
            self.assertEqual(int(r['part']), len(parts)+1)
            parts.append(span(r))
        for r in rows('minimum'):
            expected = possible_offsets(*report(r)[2:])
            self.assertEqual(found.pop((r['report'], r['profile']), []), expected)
            self.assertEqual(r['feasible'], str(int(bool(expected))))
            self.assertLessEqual(len(expected), 2)
        self.assertFalse(found)

    def test_all_saved_choices_and_minima(self):
        todo = {}
        actual = []
        for r in rows('minimum'):
            p = report(r)
            bits = proof.answer(*p)
            self.check_decision(r, bits)
            if r['report'] == 'profile':
                actual.append(p)
            key = r['report'], r['profile']
            self.assertNotIn(key, todo)
            todo[key] = r, bits, set(COUNTS)
            before = advance(*p[:5], p[-1])[0]
            self.assertFalse((bits or 0) & ~before)
            for name, pool in self.pools.items():
                self.assertEqual(r['advance_'+name], least(pool, before))
        self.assertEqual(actual, list(proof.profiles()[0].values()))
        for name in ('results', 'examples'):
            for r in rows(name):
                self.assertEqual(r['report'] == 'profile', name == 'results')
                key = r['report'], r['profile']
                entry, bits, pending = todo[key]
                pending.remove(r['choice'])
                for k in ('scan', 'grid', 'setup', 'a', 'b', 'nu', 'minus', 'plus',
                          'direction', 'ell', 'eta', 'feasible'):
                    self.assertEqual(r[k], entry[k])
                if bits is None:
                    self.assertEqual((r['geometries'], r['witnesses']), ('', ''))
                else:
                    self.assertEqual(numbers(r), graph.unpack(bits, r['choice']))
                if not pending:
                    del todo[key]
        self.assertFalse(todo)

    def test_full_reading_partitions(self):
        settings, actual = {}, defaultdict(list)
        for r in rows('minimum'):
            a, b, v, m, p, d, _, eta = report(r)
            data = a, b, v, m, p, d, eta
            self.assertEqual(settings.setdefault(r['scan'], data), data)
        self.assertEqual(len(settings), len(set(settings.values())))
        for r in rows('ranges'):
            actual[r['scan']].append(r)
        for scan, data in settings.items():
            p, eta = data[:6], data[6]
            for row, (lo, hi, l, h, bits) in zip(actual.pop(scan), proof.sweep(p, eta), strict=True):
                fields = (*(F(row[k]) for k in ('a', 'b', 'nu', 'minus', 'plus')),
                          row['direction'], F(row['eta']))
                self.assertEqual(fields, data)
                self.assertEqual(span(row), (lo, hi, l, h))
                self.check_decision(row, bits)
                self.assertEqual(mask(row), unpack(bits or 0))
                for x in (lo if l else None, (lo+hi)/2, hi if h else None):
                    if x is not None:
                        self.assertEqual(proof.answer(*p, x, eta), bits)
        self.assertFalse(actual)

    def test_edge_conditions_and_tilings(self):
        """Probe contacts and gaps from all absolute cuts, arc ends and reported rectangles."""
        settings, terms, tiles = {}, defaultdict(list), defaultdict(list)
        for r in rows('minimum'):
            a, b, v, _, _, d, ell, eta = report(r)
            data = a, b, v, d, ell, eta
            self.assertEqual(settings.setdefault(r['grid'], data), data)
        self.assertEqual(len(settings), len(set(settings.values())))
        for r in rows('conditions'):
            bits = sum(1 << i for i, (k, n) in enumerate(graph.OPTIONS) if n in ids(r[k]))
            self.assertEqual(unpack(bits), mask(r))
            self.assertIn(r['calibration'], ('0', '1'))
            self.assertTrue(bits or int(r['calibration']))
            terms[r['grid']].append((box(r), bits | int(r['calibration'])*proof.VALID))
        for r in rows('edges'):
            data = F(r['a']), F(r['b']), F(r['nu']), r['direction'], F(r['ell']), F(r['eta'])
            self.assertEqual(settings[r['grid']], data)
            tiles[r['grid']].append((box(r), r))
        for grid, (a, b, v, d, ell, eta) in settings.items():
            regions = tiles.pop(grid)
            requirements = terms.pop(grid, [])
            unit, atoms = proof.cells(a, b, v, v, v, 'unresolved')
            ends = {-H, H, F(0)} | {F(t, unit) for x in atoms for t in x[:2]}
            ends.update(ell+r+j for r in (-eta, eta) for j in (-D, 0, D) if -H < ell+r+j < H)
            cuts = [{-x for x in ends if x <= 0}, {x for x in ends if x >= 0}]
            for rect, _ in regions+requirements:
                for axis, (lo, hi, l, h) in enumerate(rect):
                    self.assertTrue(0 <= lo <= hi <= H and (lo < hi or l and h))
                    self.assertTrue({lo, hi} <= cuts[axis])
            self.assertEqual(len(requirements), len(dict(requirements)))
            essential = [0]*len(requirements)
            for m, p in product(*(graph.interleave(sorted(x)) for x in cuts)):
                bits = proof.answer(a, b, v, m, p, d, ell, eta)
                r, = [r for (s, t), r in regions if includes(s, m) and includes(t, p)]
                self.check_decision(r, bits)
                self.assertEqual(mask(r), unpack(bits or 0))
                active = repeated = 0
                for (s, t), flags in requirements:
                    if includes(s, m) and includes(t, p):
                        repeated |= active & flags
                        active |= flags
                self.assertEqual(active, 0 if bits is None else bits | proof.VALID)
                for i, ((s, t), flags) in enumerate(requirements):
                    if includes(s, m) and includes(t, p):
                        essential[i] |= flags & ~repeated
            self.assertEqual(essential, [flags for rect, flags in requirements])
        self.assertFalse(tiles or terms)

    def test_witnesses_and_all_uses(self):
        usage = defaultdict(list)
        counts = Counter()
        for name in ('results', 'examples'):
            for r in rows(name):
                for n, i in zip(numbers(r), ids(r['witnesses']), strict=True):
                    usage[i].append((report(r), n, r['choice']))
                    counts[name] += 1
        self.assertEqual(counts, {'results': 2457, 'examples': 1323})
        self.assertEqual(len(usage), 1246)
        self.assertEqual(set(usage), set(range(1, len(rows('witnesses'))+1)))
        for r in rows('witnesses'):
            x, y = true_offsets(r)
            keys = set()
            for (a, b, v, m, p, d, ell, eta), n, key in usage.pop(int(r['id'])):
                keys.add(key)
                self.assertEqual((int(r['geometry']), *(F(r[t]) for t in ('delta', 'a', 'b', 'lag', 'ell'))),
                                 (n, D, a, b, v, ell))
                self.assertTrue(-H <= ell < H)
                errors = distance(x, ell), distance(y, ell)
                self.assertEqual(errors, (F(r['error_a']), F(r['error_b'])))
                self.assertLessEqual(max(errors), eta)
                self.assertEqual((classify(x, m, p), classify(y, m, p)), (d, d))
            verify(self, r, keys)
        self.assertFalse(usage)

    def test_discarded_counts_and_endpoint_costs(self):
        data = {r['report']: r for r in rows('minimum')}
        for name, cost in (('A-one-count', '1'), ('A-strict', 'fail'), ('A-two-counts', '2'),
                           ('A-impossible', ''), ('B-one-count', '1'), ('B-four-counts', '4'),
                           ('B-no-counts', '0'), ('B-impossible', ''), ('B-open', 'fail')):
            self.assertEqual(data[name]['signed'], cost, name)
            self.assertEqual(data[name]['advance_signed'], 'fail')

    def test_all_rows_accessible(self):
        names = {p.stem for p in BASE.glob('*.csv')}
        self.assertEqual(names, {'geometry', 'circulation', 'results', 'examples', 'minimum', 'offsets',
                                 'witnesses', 'ranges', 'controls', 'profiles', 'groups', 'by_map',
                                 'conditions', 'edges', 'maxima'})
        self.assertEqual(sum(len(rows(name)) for name in names), 35743)
        self.assertEqual(Counter(r['feasible'] for r in rows('minimum') if r['report'] != 'profile'),
                         {'0': 24, '1': 135})
        for row in chain.from_iterable(rows(n) for n in names):
            self.assertNotIn(None, row)
            self.assertNotIn(None, row.values())


if __name__ == '__main__':
    unittest.main()
