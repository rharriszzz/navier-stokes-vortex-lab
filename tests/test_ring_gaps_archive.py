"""Independent tests of R422 from signed orders, absolute marks and cycle inequalities."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import unittest

from tests import ring_gaps_cycles as proof
from tests import test_ring_coexist_archive as coexist
from tests import test_ring_hidden_archive as hidden
from tests.test_ring_alignment_archive import SCOPES, scope
from tests.test_ring_arrows_archive import eligible, grouped
from tests.test_ring_clearance_archive import directions
from tests.test_ring_coexist_archive import CASES, tag
from tests.test_ring_components_archive import gaps, orders
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_lag_archive import LETTERS, inventory, known, observation, selected
from tests.test_ring_order_archive import ids
from tests.test_ring_signs_archive import absolute


def data(name):
    return table(name, 422)


def options(row):
    return row['facing'], row['far'], row['shift_sign']


def point(row):
    return tuple(F(row[k]) for k in ('delta', 'radius', 'lag'))


def geometry_ids(row):
    return tuple(ids(row['geometries']))


@cache
def totals():
    return {(geometry_ids(r), r['measurement'], r['horizontal']): r for r in data('groups')
            if r['case'] == 'all' and r['problem'] == 'pairs'}


class Continuum(unittest.TestCase):
    def test_full_sweep(self):
        self.assertEqual((len(inventory()), sum(map(len, inventory().values()))), (39, 207))
        self.assertEqual(len(proof.sources()), 208)
        self.assertEqual(len(proof.sources())*len(proof.TARGETS)**2, 16848)
        self.assertEqual(len(proof.local()), 504*3)
        self.assertEqual(len(proof.feasible()), 1124)
        rows = proof.graph.forms()
        self.assertEqual(len(rows), 22)
        self.assertTrue(all(r[-1] for r in rows))
        # Every proposed comparison is included in this independent partition.
        cuts = {(0, -1, 1, 0), (0, -1, 0, 1), (0, -2, 1, 0), (0, -2, 0, 1),
                (-2, 1, 1, 1), (-2, 2, 1, 0), (2, -3, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)}
        self.assertTrue(cuts <= {r[:4] for r in rows})
        samples = set(proof.graph.samples(rows))
        self.assertEqual((len(samples), len(proof.graph.supports()[0])), (2289, 176))
        self.assertIn((F(2, 3), 1, 1), samples)
        self.assertIn((F(1, 2), 0, 0), samples)

    def test_every_rule_on_the_continuum(self):
        todo = proof.regions().copy()
        self.assertEqual(len(todo), 700)
        for r in data('rules'):
            key = int(r['geometry']), *options(r)
            self.assertEqual(proof.rule_mask(r['rule']), todo.pop(key), key)
        self.assertFalse(todo)
        self.assertEqual(len({r['rule'] for r in data('rules')}), 11)

    def test_unions_and_refinements(self):
        masks = proof.regions()
        for n, f, b in product(hidden.geometry(), proof.MODES, proof.MODES):
            def take(s):
                return masks[n, f, b, s]
            self.assertEqual(take('zero'), 0)
            self.assertEqual(take('reported'), take('negative') | take('positive'))
            for sx in (*proof.SIGNS, 'reported'):
                for a, c in (('both', b), (f, 'both')):
                    self.assertEqual(masks[n, a, c, sx] & ~take(sx), 0)
                for a, c in (('none', b), (f, 'none')):
                    self.assertEqual(take(sx) & ~masks[n, a, c, sx], 0)

    def test_profiles_cover_every_cut(self):
        events = (F(0), F(2, 3), F(3, 4), F(4, 5), F(5, 6), F(6, 7), F(1))
        intervals = set(zip(events, events[1:])) | {(t, t) for t in events[1:]}
        todo = {(0, events[1], 'off'), (events[1], events[1], 'off'), (1, 1, 'off')}
        for x, y, z in proof.graph.samples(proof.graph.forms()):
            d = 2/(2+x)
            (a, b), = [(a, b) for a, b in intervals if a == b == d or a < d < b]
            todo.add((a, b, proof.flags(x, y, z)))
        self.assertEqual(len(todo), 96)
        primary = set()
        for row in data('profiles'):
            d, r, v = point(row)
            lo, hi = F(row['lower']), F(row['upper'])
            self.assertTrue(lo == hi == d or lo < d < hi)
            self.assertTrue(0 <= r <= d/2 and 0 <= v <= d/2)
            code = proof.label(d, r, v)
            self.assertEqual(row['profile'], code)
            self.assertEqual(row['representative'], str(int(code not in primary)))
            primary.add(code)
            todo.remove((lo, hi, code))
        self.assertFalse(todo)
        self.assertEqual(len(primary), 27)

    def test_every_result(self):
        primary = {r['profile']: point(r) for r in data('profiles') if r['representative'] == '1'}
        todo = proof.expected().copy()
        self.assertEqual(len(todo), 2700)
        for row in data('results'):
            self.assertEqual(primary[row['profile']], point(row))
            self.assertEqual(geometry_ids(row), todo.pop((*options(row), row['profile'])))
        self.assertFalse(todo)

    def test_both_controls(self):
        masks = set()
        controls = 0
        for row in table('results', 421):
            if row['kept'] != 'both' or row['shift_sign'] == 'hidden' or row['lag_sign'] != 'hidden':
                continue
            m = 'both' if row['gaps'] == '1' else 'none'
            key = (m, m, row['shift_sign'], proof.label(*point(row)))
            self.assertEqual(geometry_ids(row), proof.expected()[key])
            controls += 1
            masks.add(row['geometries'])
        self.assertEqual((controls, len(masks)), (144, 7))
        self.assertEqual([r for r in data('groups') if r['geometries'] in masks],
                         [r for r in table('groups', 421) if r['geometries'] in masks])

    def test_protection_range_and_minimum(self):
        """Use all positive states through w, with no restriction on the other bound."""
        codes = {proof.flags(x, y, z) for x, y, z in proof.graph.supports()[0] if 0 < y <= x and z}
        todo = set(proof.OPTIONS)
        rows = data('choices')
        for row in rows:
            f, b, sx = options(row)
            todo.remove((f, b, sx))
            counts = sum(len({'none': (), 'equal': (), 'lower': (0,), 'upper': (1,),
                              'both': (0, 1)}[k]) for k in (f, b))
            eq = (f, b).count('equal')
            self.assertEqual((counts, eq, counts+eq),
                             tuple(int(row[k]) for k in ('counts', 'equalities', 'answers')))
            actual = {proof.expected()[f, b, sx, code] for code in codes}
            self.assertEqual(actual, {geometry_ids(row)})
            # Check the physical interpretation of the two indispensable counts.
            survive = set()
            if sx in ('negative', 'reported') and f not in ('lower', 'both'):
                survive.update((1425, 1577))
            if sx in ('positive', 'reported') and b not in ('upper', 'both'):
                survive.update((177, 481))
            self.assertEqual(set(geometry_ids(row)), survive)
        self.assertFalse(todo)
        for sx in (*proof.SIGNS, 'reported'):
            for field in ('hidden', 'known', 'signed'):
                available = [r for r in rows if r['shift_sign'] == sx]
                best = min(int(r['answers']) for r in available if r[field] == '0')
                for row in available:
                    self.assertEqual(row['minimum_'+field],
                                     str(int(int(row['answers']) == best and row[field] == '0')))
                if sx == 'reported':
                    winners = [options(r)[:2] for r in available if r['minimum_'+field] == '1']
                    self.assertEqual(winners, [('lower', 'none' if field == 'signed' else 'upper')])


def verify(test, row, selected_modes):
    """Measure every coordinate from absolute marks independently in both directions."""
    d, r, v = point(row)
    n = int(row['geometry'])
    i, j, k, l = hidden.geometry()[n]
    test.assertIn(row['x'], inventory()[n, row['z_a']+row['z_b']])
    observed = []
    for tag, cell, (u, w) in zip('ab', row['x'], ((i, j), (k, l)), strict=True):
        x, p, q, s, lag = (F(row[key+'_'+tag]) for key in ('x', 'facing', 'far', 'shift', 'lag'))
        test.assertTrue(all(0 <= t < d for t in (x, p, q)))
        test.assertTrue(-r <= s <= r and -v <= lag <= v)
        test.assertEqual((q-p+d/2) % d-d/2, lag)
        horizontal, face, back = (absolute(d, phase, 0) for phase in (x, p, q))
        a, b = (absolute(d, phase, s) for phase in (p, q))
        test.assertEqual(cell, LETTERS[gaps(horizontal)])
        test.assertEqual(row['z_'+tag], LETTERS[gaps(face)]+LETTERS[gaps(back)])
        test.assertEqual(row['targets_'+tag], LETTERS[gaps(a)]+LETTERS[gaps(b)])
        jumps = face[1]-a[1], back[1]-b[1]
        test.assertEqual(jumps, tuple(ids(row['jumps_'+tag])))
        test.assertEqual(gaps(a)+gaps(b), tuple(ids(row['gaps_'+tag])))
        steps, first, last, equal = observation(u, w, horizontal, face, back)
        test.assertEqual(observation(w, u, horizontal, face, back),
                         (tuple(-t for t in steps), last, first, equal))
        test.assertEqual(steps, tuple(ids(row['steps_'+tag])))
        for name, raw in (('start', first), ('end', last)):
            test.assertEqual((raw[0]+jumps[0], raw[1]+jumps[1]), tuple(ids(row[name+'_'+tag])))
        observed.append((gaps(a), gaps(b), (s > 0)-(s < 0)))
    test.assertEqual(row['x_a'] == row['x_b'], n in known())
    for key in ('steps', 'start', 'end'):
        test.assertEqual(row[key+'_a'], row[key+'_b'])
    for f, b, sx in selected_modes:
        left, right = [(proof.answer(x, f), proof.answer(y, b), sign) for x, y, sign in observed]
        test.assertEqual(left, right)
        if sx != 'reported':
            test.assertEqual(left[2], proof.SIGNS[sx])


class Archive(unittest.TestCase):
    def test_binding(self):
        folder = DOCS/'r422'
        for name, digest in [('PLAN.md', '04d237585eb933246b7393327f2435f641eb22d89fc32cc2d272a6ca11fb597a'),
                             ('inputs.sha256', '1262e26227c6c240badfcb4dd542794fd7b3c836d6eaf9af50b655086a9c96de')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        manifest = [line.split() for line in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for _, p in manifest})), (1078, 1078))
        for digest, path in manifest:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)

    def test_population_and_signs(self):
        self.assertEqual(Counter((r['problem'], r['group']) for r in table('readings', 395)),
                         {('pairs', 'alert'): 146, ('pairs', 'accurate'): 1023, ('pairs', 'other'): 1831,
                          ('original', 'alert'): 100, ('original', 'accurate'): 138,
                          ('original', 'open'): 2, ('original', 'unchanged'): 10})
        self.assertEqual(len(orders()), 31230)
        self.assertEqual(Counter(r['problem'] for r in orders().values() if r['circulation_link']),
                         {'pairs': 377, 'original': 49})
        self.assertEqual(sum(len(grouped()[case, 0]) for case in CASES), 31230)
        todo = set().union(*(grouped()[case, 15] for case in CASES))
        self.assertEqual(len(todo), 66)
        self.assertEqual(data('geometry'), table('geometry', 421))
        for r in data('geometry'):
            n = int(r['geometry'])
            self.assertEqual(tuple(ids(r['drawings'])), hidden.geometry()[n])
            self.assertEqual(bool(int(r['known_x'])), n in known())
            for i in ids(r['order_ids']):
                todo.remove(i)
                self.assertEqual(directions(orders()[i]), hidden.geometry()[n])
                self.assertEqual(orders()[i]['problem'], 'pairs')
            linked = [i for i in ids(r['order_ids']) if orders()[i]['circulation_link']]
            self.assertEqual(linked, [13285, 16435, 19375] if n == 1425 else [])
            self.assertEqual(ids(r['links']), [int(orders()[i]['circulation_link']) for i in linked])
            for i in linked:
                self.assertEqual((orders()[i]['case'], orders()[i]['products']), ('narrow', '1/1 1/2'))
        self.assertFalse(todo)

    def test_signed_assignments(self):
        todo = set(product((13285, 16435, 19375), ('1/1', '1/2')))
        for row in data('circulation'):
            n = int(row['order'])
            todo.remove((n, row['product']))
            source = orders()[n]
            for key in ('case', 'width_mm', 'geometry', 'alert', 'accurate'):
                self.assertEqual(row[key], source[key])
            self.assertEqual(row['link'], source['circulation_link'])
            self.assertEqual(row['orientation'], source['order'])
            case = tag(source)
            for side, family in zip(('facing', 'far'), row['product'].split('/'), strict=True):
                assignment, = [coexist.read(r['values']) for r in coexist.block('families', case, side)
                               if r['kind'] == 'joint' and r['family'] == family]
                for value, (center, cost) in zip(assignment, coexist.radii(case, side), strict=True):
                    self.assertLessEqual(abs(value-center), 4*cost)
                first, second = [coexist.reading(case, int(row[k]), side, assignment)
                                 for k in ('alert', 'accurate')]
                self.assertEqual(F(row[side+'_mm2_s']), first)
                self.assertEqual(first, second if source['order'] == 'same' else -second)
        self.assertFalse(todo)

    def test_all_witness_references(self):
        witnesses = {int(r['id']): r for r in data('witnesses')}
        self.assertEqual(list(witnesses), list(range(1, 746)))
        uses = {i: set() for i in witnesses}
        for row in data('results'):
            for g, i in zip(geometry_ids(row), ids(row['witnesses']), strict=True):
                w = witnesses[i]
                self.assertEqual((g, row['profile'], point(row)),
                                 (int(w['geometry']), w['profile'], point(w)))
                uses[i].add(options(row))
        self.assertEqual(sum(map(len, uses.values())), 7981)
        for i, row in witnesses.items():
            self.assertTrue(uses[i])
            verify(self, row, uses[i])

    def test_examples(self):
        rules = {(int(r['geometry']), *options(r)): r['rule'] for r in data('rules')}
        seen = set()
        for row in data('examples'):
            n = int(row['geometry'])
            self.assertEqual(int(orders()[int(row['order'])]['geometry']), n)
            self.assertEqual(row['rule'], rules[n, *options(row)])
            match = n in proof.expected()[*options(row), proof.label(*point(row))]
            self.assertEqual(row['match'], str(int(match)))
            if match:
                verify(self, row, [options(row)])
            else:
                self.assertFalse(any(v for k, v in row.items() if k.endswith(('_a', '_b')) or k == 'x'))
            seen.add((row['order'], options(row), point(row)))
        self.assertEqual(len(data('examples')), 55)
        self.assertEqual(len(seen), 55)
        self.assertEqual(sum(int(r['match']) for r in data('examples')), 25)

    def test_ties(self):
        for d in (F(7, 10), F(3, 4), F(31, 40), F(4, 5), F(5, 6), F(6, 7), F(9, 10)):
            h = d/2
            for s, t in product((-h, 0, h), (-1, 0, 1)):
                p = (t-s+h) % d
                index = absolute(d, p, s)[t+1]
                self.assertEqual(t-s-p-index*d, -h)
                self.assertEqual(absolute(d, p+d/10000, s)[t+1], index-1)
                self.assertEqual(absolute(d, p-d/10000, s)[t+1], index)
                self.assertEqual((((p+h) % d)-p+h) % d-h, -h)

    def test_disjoint_certificates_and_missing_links(self):
        masks = set(proof.expected().values())
        self.assertEqual(len(masks), 10)
        todo = set(product(SCOPES, masks))
        for row in data('groups'):
            key, mask = scope(row), geometry_ids(row)
            todo.remove((key, mask))
            pool, found = eligible(*key[:3]), selected(key, mask)
            hidden.Conflicts.counts(self, row, pool, 'eligible_')
            hidden.Conflicts.counts(self, row, found)
            hidden.Conflicts.certificates(self, row, found)
            self.assertEqual(row['status'], 'no link' if not pool else 'match' if found else 'separated')
            self.assertEqual(int(row['maps']), len({tag(orders()[n]) for n in found}))
            self.assertEqual(row['orders'], row['comparisons'])
            if key[0] == 'original':
                self.assertFalse(found)
            if not pool:
                self.assertEqual((row['case'], row['measurement']), ('upper', 'combined'))
        self.assertFalse(todo)

    def test_overall_totals(self):
        for row in data('results')+data('choices'):
            mask = geometry_ids(row)
            for m, h in product(('position', 'combined'), ('known', 'hidden')):
                key = h if m == 'position' else 'signed'
                group = totals()[mask, m, h]
                self.assertEqual((row[key], row[key+'_disjoint']),
                                 (group['comparisons'], group['disjoint']))
            self.assertEqual(int(row['signed']), 3 if 1425 in mask else 0)


class Constructions(unittest.TestCase):
    """Check the analytic examples in REPLAY.md using absolute distances to marks."""

    def record(self, d, n, modes, a, b, r, v):
        i, j, k, l = hidden.geometry()[n]
        records = []
        for (u, w), (p, q, s) in zip(((i, j), (k, l)), (a, b), strict=True):
            self.assertTrue(0 < abs(s) <= r <= d/2)
            self.assertTrue(abs((q-p+d/2) % d-d/2) <= v <= d/2)
            x, f, back = (absolute(d, phase % d, 0) for phase in (0, p, q))
            front, rear = (absolute(d, phase % d, s) for phase in (p, q))
            steps, first, _, _ = observation(u, w, x, f, back)
            start = first[0]+f[1]-front[1], first[1]+back[1]-rear[1]
            answers = proof.answer(gaps(front), modes[0]), proof.answer(gaps(rear), modes[1])
            records.append((s > 0, steps, start, answers))
        self.assertEqual(records[0], records[1])
        return records[0][-1]

    def test_arbitrarily_small_shifts(self):
        tiny = F(1, 10**30)
        for d in (F(2, 3)+tiny, F(3, 4), F(4, 5), F(9, 10), 1-tiny):
            h, w = d/2, 1-d
            c = h-w
            e = min(w, c, tiny)/8
            b = (-h+e, -h+3*e, -2*e)
            for f, back, t in [('upper', 'lower', 3), ('equal', 'equal', F(3, 2))]:
                a = (-c+t*e, -c+e, -2*e)
                self.record(d, 1425, (f, 'both'), a, b, tiny, tiny)
                def opposite(p, q, s):
                    return -q, -p, -s
                self.record(d, 177, ('both', back), opposite(*a), opposite(*b), tiny, tiny)

    def test_just_above_the_center_limit(self):
        tiny = F(1, 10**30)
        for d in (F(2, 3)+tiny, F(3, 4), F(4, 5), F(9, 10), 1-tiny):
            h, w = d/2, 1-d
            c = h-w
            e = min(w, c, tiny)/8
            a = (c-e, c+e, -2*e)
            b = (-h+e, h-e, -w-2*e)
            self.assertEqual(self.record(d, 1425, ('both', 'both'), a, b, w+2*e, 2*e),
                             ((1, 1), (1, 1)))

    def test_just_above_three_quarters(self):
        tiny = F(1, 10**30)
        for d in (F(3, 4)+tiny, F(31, 40), F(4, 5), F(9, 10), 1-tiny):
            h, w = d/2, 1-d
            c = h-w
            e = min(w, c, 2*c-w, tiny)/8
            a = (c-e, c-3*e, w+2*e)
            b = (-c+e, h-e, w+3*e)
            self.assertEqual(self.record(d, 22, ('lower', 'upper'), a, b, w+3*e, w+2*e),
                             (1, 1))


if __name__ == '__main__':
    unittest.main()
