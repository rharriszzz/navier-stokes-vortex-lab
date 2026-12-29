"""R430. Independent checks of absolute marks, calibration and every archived comparison."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import chain, pairwise, product
import unittest

from tests import ring_lag_report_cycles as proof
from tests import test_ring_hidden_archive as hidden
from tests.test_ring_alignment_archive import SCOPES, scope
from tests.test_ring_arrows_archive import eligible
from tests.test_ring_clearance_archive import directions
from tests.test_ring_coexist_archive import tag
from tests.test_ring_components_archive import orders
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_intervals_archive import numbers, verify
from tests.test_ring_lag_archive import known, selected
from tests.test_ring_lag_band_archive import label
from tests.test_ring_lag_joint_archive import distance, true_offsets
from tests.test_ring_lag_plan_archive import COUNTS, D, H, NUMBERS, least
from tests.test_ring_order_archive import ids

BASE = DOCS/'r430'
graph = proof.graph


def rows(name):
    return table(name, 430)


def report(r):
    return (*(F(r[k]) for k in ('a', 'b', 'nu', 'tau')), r['direction'], F(r['ell']), F(r['eta']))


def mask(row):
    return tuple(tuple(ids(row[k])) for k in COUNTS)


@cache
def unpack(bits):
    return tuple(graph.unpack(bits, k) for k in COUNTS)


def span(row):
    assert row['left'] in ('0', '1') and row['right'] in ('0', '1')
    return F(row['lo']), F(row['hi']), row['left'] == '1', row['right'] == '1'


def possible_offsets(v, t, d, ell, eta):
    """Evaluate all candidate changes of the three tests directly on the true axis."""
    cuts = {-H, H, -v, v, -t, t}
    cuts.update(ell+r+j for r in (-eta, eta) for j in (-D, 0, D) if -H < ell+r+j < H)
    parts = []
    for u, z in pairwise(sorted(cuts)):
        for lo, hi, point in ((u, u, True), (u, z, False)):
            m = (lo+hi)/2
            if abs(m) > v or label(m, t) != d or distance(m, ell) > eta:
                continue
            start, left = lo, point
            if parts and parts[-1][1] == lo and (point or parts[-1][3]):
                start, _, left, _ = parts.pop()
            parts.append((start, hi, left, point))
    return parts


class Continuum(unittest.TestCase):
    def test_all_rank_changes(self):
        p = proof.prior
        self.assertEqual((len(graph.candidates()), len(graph.forms())), (766, 72))
        self.assertEqual((len(p.levels()), len(p.lines()), len(p.roots()), len(p.centers())),
                         (41, 32, 9, 217))
        counts = Counter()
        for a, b, v, t, d in proof.parameters():
            self.assertTrue(0 <= t <= v <= H)
            self.assertEqual(t == v, d == 'unresolved')
            counts[a, b, d] += 1
        for a, b in p.centers():
            n = len(p.bounds(a, b))
            self.assertEqual(counts[a, b, 'unresolved'], n)
            for d in ('negative', 'positive'):
                self.assertEqual(counts[a, b, d], (n*n-1)//2)
        self.assertEqual(sum(counts.values()), 56125)

    def test_representatives_and_cell_runs(self):
        samples, counts = proof.profiles()
        self.assertEqual(counts, dict(categories=56125, cells=418280, contacts=209140,
                                     blocks=4493221, split=1856393))
        self.assertEqual((BASE/'cases.tsv').read_text(), proof.cases_text())
        self.assertEqual(Counter(d for d, _ in samples),
                         {'unresolved': 99, 'negative': 68, 'positive': 19})
        self.assertEqual(len({m for _, m in samples}), 99)
        self.assertEqual({m for d, m in samples if d == 'unresolved'}, {m for d, m in samples})
        self.assertEqual(len({s for _, m in samples for s in unpack(m)}), 38)
        for (d, bits), p in samples.items():
            self.assertEqual((d, bits), (p[4], proof.answer(*p)))
            sets = unpack(bits)
            self.assertTrue(all(set(x) >= set(y) for x, y in pairwise(sets)))

    def test_arc_construction_for_every_run_in_each_saved_setting(self):
        settings = {p[:5] for p in proof.profiles()[0].values()}
        for p in settings:
            unit, cells = proof.cells(*p)
            for first, last, bits in proof.blocks(cells):
                ell, eta = proof.arc(unit, cells, first, last)
                self.assertTrue(-H <= ell < H and 0 <= eta < H)
                self.assertEqual(proof.answer(*p, ell, eta), bits)

    def test_new_vectors_and_limiting_controls(self):
        controls = {426: set(), 429: set()}
        todo = {(stage, name, i): r for stage, mode in ((426, 'arc'), (429, 'band'))
                for name in ('results', 'examples') for i, r in enumerate(table(name, stage), 1)
                if r['mode'] == mode}
        for row in rows('controls'):
            stage = int(row['study'])
            source = todo.pop((stage, row['source'], int(row['row'])))
            for k in ('a', 'b', 'eta', 'choice', 'geometries'):
                self.assertEqual(row[k], source[k])
            a, b, v, t, eta = (F(row[k]) for k in ('a', 'b', 'nu', 'tau', 'eta'))
            if stage == 426:
                self.assertEqual((v, t, row['direction'], row['ell']),
                                 (H, H, 'unresolved', source['ell']))
                bits = proof.answer(*report(row))
            else:
                self.assertEqual((row['nu'], row['tau'], row['direction'], row['ell']),
                                 (source['nu'], source['tau'], '', ''))
                bits = proof.band.solve(a, b, v, t).decisions(eta)[5]
            self.assertEqual(graph.unpack(bits, row['choice']), numbers(source))
            controls[stage].add(bits)
        self.assertFalse(todo)
        full = {bits for _, bits in proof.profiles()[0]}
        self.assertEqual((len(controls[426]), len(controls[429])), (95, 24))
        self.assertEqual((len(full-controls[426]), len(controls[429]-full)), (4, 2))
        self.assertEqual({m for bits in controls[426] for m in unpack(bits)},
                         {m for bits in full for m in unpack(bits)})
        for i, ((d, bits), row) in enumerate(zip(proof.profiles()[0], rows('profiles'), strict=True), 1):
            self.assertEqual((str(i), d, unpack(bits)), (row['profile'], row['direction'], mask(row)))
            self.assertEqual(row['also_arc'], str(int(bits in controls[426])))
            self.assertEqual(row['also_advance'], str(int(bits in controls[429])))


@cache
def vertices():
    """Distinct accurate pairs, tagged by map, measurement and alignment."""
    inventory = defaultdict(set)
    for row in rows('geometry'):
        n = int(row['geometry'])
        for i in ids(row['order_ids']):
            order = orders()[i]
            for measurement, h in product(('position', 'combined'), ('hidden', 'known')):
                if measurement == 'combined' and not order['circulation_link']:
                    continue
                if h == 'known' and n not in known():
                    continue
                inventory[n].add((tag(order), measurement, h, order['accurate']))
    return inventory


@cache
def covered(mask):
    return frozenset().union(*(vertices()[n] for n in mask))


def together(atoms):
    first = second = 0
    for x in atoms:
        first |= x.first
        second |= x.second
    return graph.pack(first & second)


class Disjoint(unittest.TestCase):
    def test_exact_and_positive_band_maxima_on_one_report(self):
        counts = Counter()
        for a, b, v in proof.prior.triples():
            p = a, b, v, v, 'unresolved'
            _, atoms = proof.cells(*p)
            diagonal = {graph.pack(x.first & x.second) for x in atoms}
            zero = together(x for x in atoms if x.lo <= 0 <= x.hi)
            earlier = proof.prior.solve(a, b, v)
            self.assertEqual(together(atoms), earlier.hidden)
            for key in COUNTS:
                exact = {covered(graph.unpack(m, key)) for m in diagonal}
                self.assertIn(covered(graph.unpack(earlier.value, key)), exact)
                full = covered(graph.unpack(earlier.hidden, key))
                if full in exact:
                    counts['exact'] += 1
                else:
                    self.assertGreater(v, 0)
                    self.assertEqual(covered(graph.unpack(zero, key)), full)
                    counts['near_zero'] += 1
        self.assertEqual(counts, dict(exact=11382, near_zero=1502))

    def test_zero_band_can_retain_every_vertex_at_each_new_gap(self):
        counts = Counter()
        for a, b, v in proof.prior.triples():
            unit, atoms = proof.cells(a, b, v, v, 'unresolved')
            signed = proof.band.signed.solve(a, b, v)
            old = signed.previous
            for key in COUNTS:
                exact = covered(graph.unpack(old.value, key))
                full = covered(graph.unpack(old.sign, key))
                if exact == full:
                    counts['same'] += 1
                    continue
                new, = [n for n in graph.unpack(old.sign, key) if vertices()[n] & (full-exact)]
                self.assertEqual(key, 'all')
                self.assertIn(new, (177, 1425))
                counts[new] += 1
                bit = 1 << graph.OPTIONS.index((key, new))
                gaps = [(l, r) for flag, l, r in signed.gaps if flag == bit]
                self.assertTrue(gaps)
                for lo, hi in gaps:
                    i, = [i for i, x in enumerate(atoms) if not x.point and x.hi == lo*unit]
                    j, = [j for j, x in enumerate(atoms) if not x.point and x.lo == hi*unit]
                    self.assertLess(i, j)
                    self.assertNotEqual(atoms[i].sign, 0)
                    self.assertEqual(atoms[i].sign, atoms[j].sign)
                    # The middle cells are included however close the
                    # selected endpoints approach the gap from outside.
                    bits = together(atoms[i:j+1])
                    self.assertEqual(covered(graph.unpack(bits, key)), full)
                    ell, eta = proof.arc(unit, atoms, i, j)
                    d = 'negative' if atoms[i].sign < 0 else 'positive'
                    self.assertEqual(proof.answer(a, b, v, 0, d, ell, eta), bits)
                    counts['contact' if lo == hi else 'positive'] += 1
        self.assertEqual(counts, {'same': 12824, 177: 30, 1425: 30, 'contact': 32, 'positive': 120})


class Inventory(unittest.TestCase):
    def test_inputs(self):
        for name, digest in (
            ('PLAN.md', '8cb7630f6ef8b847a3b8a5780bd38f87f93f32346cb043b11bcae478ec6178b4'),
            ('inputs.sha256', 'a408d036290745dec558ef6ace673e03205e2a54de3c49f1a7598c184042e3d6')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for _, p in manifest})), (1316, 1316))
        for digest, path in manifest:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)
        prior = [len(table(p.stem, 429)) for p in (DOCS/'r429').glob('*.csv')]
        self.assertEqual((len(prior), sum(prior)), (13, 24979))

    def test_same_orders_and_exclusions(self):
        self.assertEqual(Counter((r['problem'], r['group']) for r in table('readings', 395)),
                         {('pairs', 'alert'): 146, ('pairs', 'accurate'): 1023, ('pairs', 'other'): 1831,
                          ('original', 'alert'): 100, ('original', 'accurate'): 138,
                          ('original', 'open'): 2, ('original', 'unchanged'): 10})
        self.assertEqual(len(orders()), 31230)
        self.assertEqual(Counter(r['problem'] for r in orders().values() if r['circulation_link']),
                         {'pairs': 377, 'original': 49})
        self.assertEqual(rows('geometry'), table('geometry', 429))
        keep = {}
        for row in rows('geometry'):
            n = int(row['geometry'])
            self.assertEqual(tuple(ids(row['drawings'])), hidden.geometry()[n])
            self.assertEqual(int(row['known_x']), int(n in known()))
            for i in ids(row['order_ids']):
                self.assertNotIn(i, keep)
                self.assertEqual(directions(orders()[i]), hidden.geometry()[n])
                self.assertEqual(orders()[i]['problem'], 'pairs')
                keep[i] = orders()[i]
        self.assertEqual(len(keep), 66)
        self.assertEqual(len({(tag(r), r['alert']) for r in keep.values()}), 66)
        self.assertEqual({i: int(r['circulation_link']) for i, r in keep.items()
                          if r['circulation_link']}, {13285: 76, 16435: 76, 19375: 69})

    def test_signed_products(self):
        self.assertEqual(rows('circulation'), table('circulation', 429))
        self.assertEqual(rows('circulation'), table('circulation', 423))
        todo = set(product((13285, 16435, 19375), ('1/1', '1/2')))
        for row in rows('circulation'):
            i = int(row['order'])
            todo.remove((i, row['product']))
            self.assertEqual((orders()[i]['case'], orders()[i]['order'], orders()[i]['geometry']),
                             ('narrow', 'same', '1425'))
            self.assertEqual(orders()[i]['circulation_link'], row['link'])
            self.assertEqual((row['alert'], row['accurate']), (orders()[i]['alert'], orders()[i]['accurate']))
        self.assertFalse(todo)

    def test_all_matchings_and_covers(self):
        sets = {m for _, bits in proof.profiles()[0] for m in unpack(bits)}
        self.assertEqual(rows('groups'), [r for r in table('groups', 426) if numbers(r) in sets])
        prior = {numbers(r) for r in table('groups', 429)}
        self.assertEqual([r for r in rows('groups') if numbers(r) in prior], table('groups', 429))
        todo = set(product(SCOPES, sets))
        self.assertEqual(len(todo), 3344)
        for row in rows('groups'):
            key, m = scope(row), numbers(row)
            todo.remove((key, m))
            pool, found = eligible(*key[:3]), selected(key, m)
            hidden.Conflicts.counts(self, row, pool, 'eligible_')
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
                         {'match': 909, 'separated': 2131, 'no link': 304})

    def test_every_map_minimum(self):
        totals = {(scope(r), numbers(r)): r for r in rows('groups')}
        samples = {str(i): bits for i, (_, bits) in enumerate(proof.profiles()[0], 1)}
        todo = set(product(samples, SCOPES))
        self.assertEqual(len(todo), 16368)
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
    def test_calibration_and_actual_true_intervals(self):
        found = defaultdict(list)
        for r in rows('offsets'):
            parts = found[r['report'], r['profile']]
            self.assertEqual(int(r['part']), len(parts)+1)
            parts.append(span(r))
        for r in rows('minimum'):
            _, _, v, t, d, ell, eta = report(r)
            expected = possible_offsets(v, t, d, ell, eta)
            self.assertEqual(found.pop((r['report'], r['profile']), []), expected)
            self.assertEqual(r['feasible'], str(int(bool(expected))))
            self.assertLessEqual(len(expected), 2)
        self.assertFalse(found)

    def test_selections_and_minima(self):
        pools = {'hidden': set(NUMBERS), 'known': known(), 'signed': {1425}}
        profile = {key: str(i) for i, key in enumerate(proof.profiles()[0], 1)}
        todo = {}
        actual = []
        for r in rows('minimum'):
            p = report(r)
            a, b, v, t, d, ell, eta = p
            bits = proof.answer(*p)
            self.assertEqual(r['profile'], profile[d, bits] if bits is not None else '')
            self.assertEqual(r['feasible'], str(int(bits is not None)))
            if r['report'] == 'profile':
                actual.append(p)
            key = r['report'], r['profile']
            self.assertNotIn(key, todo)
            todo[key] = r, bits, set(COUNTS)
            before = proof.band.solve(a, b, v, t).decisions(eta)[5]
            self.assertFalse((bits or 0) & ~before)
            for name, pool in pools.items():
                self.assertEqual(r[name], '' if bits is None else least(pool, bits))
                self.assertEqual(r['advance_'+name], least(pool, before))
        self.assertEqual(actual, list(proof.profiles()[0].values()))
        for name in ('results', 'examples'):
            for r in rows(name):
                self.assertEqual(r['report'] == 'profile', name == 'results')
                key = r['report'], r['profile']
                entry, bits, pending = todo[key]
                pending.remove(r['choice'])
                for k in ('scan', 'a', 'b', 'nu', 'tau', 'direction', 'ell', 'eta', 'feasible'):
                    self.assertEqual(r[k], entry[k])
                if bits is None:
                    self.assertEqual((r['geometries'], r['witnesses']), ('', ''))
                else:
                    self.assertEqual(numbers(r), graph.unpack(bits, r['choice']))
                if not pending:
                    del todo[key]
        self.assertFalse(todo)

    def test_full_partitions_and_all_endpoints(self):
        settings, actual = {}, defaultdict(list)
        pools = {'hidden': set(NUMBERS), 'known': known(), 'signed': {1425}}
        profile = {key: str(i) for i, key in enumerate(proof.profiles()[0], 1)}
        for row in rows('minimum'):
            a, b, v, t, d, _, eta = report(row)
            data = a, b, v, t, d, eta
            self.assertEqual(settings.setdefault(row['scan'], data), data)
        self.assertEqual(len(settings), len(set(settings.values())))
        self.assertEqual(len(settings), 235)
        self.assertEqual(sum(r['lo'] == r['hi'] for r in rows('ranges')), 277)
        for r in rows('ranges'):
            actual[r['scan']].append(r)
        for scan, data in settings.items():
            p, eta = data[:5], data[5]
            for row, (lo, hi, l, h, bits) in zip(actual.pop(scan), proof.sweep(p, eta), strict=True):
                fields = (*(F(row[k]) for k in ('a', 'b', 'nu', 'tau')), row['direction'], F(row['eta']))
                self.assertEqual(fields, data)
                self.assertEqual(span(row), (lo, hi, l, h))
                self.assertEqual(row['feasible'], str(int(bits is not None)))
                self.assertEqual(row['profile'], profile[p[-1], bits] if bits is not None else '')
                self.assertEqual(mask(row), unpack(bits or 0))
                for k, pool in pools.items():
                    self.assertEqual(row[k], '' if bits is None else least(pool, bits))
                for x in (lo if l else None, (lo+hi)/2, hi if h else None):
                    if x is not None:
                        self.assertEqual(proof.answer(*p, x, eta), bits)
        self.assertFalse(actual)

    def test_result_totals(self):
        entries = {(numbers(r), r['measurement'], r['horizontal']): r for r in rows('groups')
                   if r['case'] == 'all' and r['problem'] == 'pairs'}
        for row in rows('results'):
            for key, mode, h in (('hidden', 'position', 'hidden'), ('known', 'position', 'known'),
                                 ('signed', 'combined', 'hidden'), ('signed', 'combined', 'known')):
                entry = entries[numbers(row), mode, h]
                self.assertEqual((row[key], row[key+'_disjoint']),
                                 (entry['comparisons'], entry['disjoint']))

    def test_witnesses_and_all_uses(self):
        usage, totals = defaultdict(list), Counter()
        for name in ('results', 'examples'):
            for row in rows(name):
                for n, i in zip(numbers(row), ids(row['witnesses']), strict=True):
                    usage[i].append((report(row), n, row['choice']))
                    totals[name] += 1
        self.assertEqual(totals, dict(results=2425, examples=822))
        self.assertEqual(len(usage), 1279)
        self.assertEqual(set(usage), set(range(1, len(rows('witnesses'))+1)))
        for row in rows('witnesses'):
            x, y = true_offsets(row)
            keys = set()
            for (a, b, v, tau, d, ell, eta), n, key in usage.pop(int(row['id'])):
                keys.add(key)
                self.assertEqual((int(row['geometry']), *(F(row[t]) for t in ('delta', 'a', 'b', 'lag', 'ell'))),
                                 (n, D, a, b, v, ell))
                self.assertTrue(-H <= ell < H)
                errors = distance(x, ell), distance(y, ell)
                self.assertEqual(errors, (F(row['error_a']), F(row['error_b'])))
                self.assertLessEqual(max(errors), eta)
                self.assertEqual((label(x, tau), label(y, tau)), (d, d))
            verify(self, row, keys)
        self.assertFalse(usage)

    def test_discarded_counts_and_report_contacts(self):
        data = {r['report']: r for r in rows('minimum')}
        for name, cost in (('A-unresolved-minus-0.025', '4'), ('A-unresolved-0', 'fail'),
                           ('A-unresolved-plus-0.025', '0'), ('B-unresolved-minus-0.025', '0'),
                           ('B-unresolved-0', 'fail'), ('B-unresolved-plus-0.025', '2'),
                           ('B-unresolved-plus-0.026', '1'), ('A-negative-minus-0.175', '1'),
                           ('outer-left', '2'), ('outer-right', '4'), ('outer-wider', 'fail'),
                           ('before-contact', '2'), ('after-contact', '1'),
                           ('wrap-at', 'fail'), ('wrap-before', '4'), ('wrap-after', '2'),
                           ('two-pieces', '4'), ('plus-half', '')):
            self.assertEqual(data[name]['signed'], cost, name)
        for case in ('A', 'B'):
            for x in ('minus-0.025', '0', 'plus-0.025'):
                self.assertEqual(data[case+'-unresolved-'+x]['advance_signed'], 'fail')
        self.assertEqual(data['B-unresolved-minus-0.025']['hidden'], 'fail')
        self.assertEqual(data['B-unresolved-minus-0.025']['known'], '0')

    def test_one_observed_total_can_be_smaller_than_the_union(self):
        lookup = {numbers(r): (int(r['comparisons']), int(r['disjoint'])) for r in rows('groups')
                  if (r['problem'], r['case'], r['measurement'], r['horizontal'])
                  == ('pairs', 'all', 'position', 'hidden')}
        v = F('.3')
        values = []
        any_report = set()
        for lo, hi, l, r, bits in proof.sweep((-H, -H, v, v, 'unresolved'), F(0)):
            if bits is None:
                continue
            mask = graph.unpack(bits, 'none')
            any_report.update(mask)
            values.append((lo, hi, l, r, *lookup[mask]))
        self.assertEqual(values, [(-v, -F('.2'), True, False, 30, 10),
                                  (-F('.2'), -F('.2'), True, True, 10, 10),
                                  (-F('.2'), 0, False, False, 46, 30),
                                  (0, F('.2'), True, True, 0, 0),
                                  (F('.2'), v, False, True, 36, 30)])
        self.assertEqual(lookup[tuple(sorted(any_report))], (66, 30))

    def test_all_rows_accessible(self):
        names = {p.stem for p in BASE.glob('*.csv')}
        self.assertEqual(names, {'geometry', 'circulation', 'results', 'examples', 'minimum', 'offsets',
                                 'witnesses', 'ranges', 'controls', 'profiles', 'groups', 'by_map'})
        self.assertEqual(sum(len(rows(n)) for n in names), 27128)
        self.assertEqual(Counter(r['feasible'] for r in rows('minimum') if r['report'] != 'profile'),
                         {'0': 16, '1': 89})
        for row in chain.from_iterable(rows(n) for n in names):
            self.assertNotIn(None, row)
            self.assertNotIn(None, row.values())


if __name__ == '__main__':
    unittest.main()
