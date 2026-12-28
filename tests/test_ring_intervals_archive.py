"""R423 archive tests. No imports from the production solver or reader."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import unittest

from tests import ring_intervals_cycles as proof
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
    return table(name, 423)


def point(row):
    return tuple(F(row[k]) for k in ('delta', 'a', 'b', 'lag'))


def numbers(row):
    return tuple(ids(row['geometries']))


def outcome(d, a, b, v, key):
    return proof.expected()[proof.label(d, a, b, v), key]


@cache
def totals():
    return {(numbers(r), r['measurement'], r['horizontal']): r for r in data('groups')
            if r['case'] == 'all' and r['problem'] == 'pairs'}


class Continuum(unittest.TestCase):
    def test_cycle_inventory(self):
        self.assertEqual((len(inventory()), sum(map(len, inventory().values()))), (39, 207))
        self.assertEqual(len(proof.sources()), 208)
        self.assertEqual(len(proof.sources())*len(proof.TARGETS)**2, 16848)
        self.assertEqual(len(proof.CYCLES), 20)
        self.assertEqual(len(proof.local()), 504)
        self.assertEqual(proof.regions()[1], 1412)
        self.assertEqual(len(proof.forms()), 50)
        self.assertTrue(all(r[-1] for r in proof.forms()))
        self.assertEqual(tuple(map(len, proof.project(proof.forms()))), (29, 54, 29))

    def test_all_rule_planes_are_swept(self):
        # Both reflections, plus the ν = 0 control, are already cycle boundaries.
        tests = {(0, 0, 1, 0, 0), (0, -1, 1, 0, 0), (0, -2, 1, 0, 0), (2, -3, 0, 0, 0)}
        for c, m, n in ((0, 0, 0), (0, -1, 0), (0, 1, 0), (0, -2, 0),
                        (2, -2, 0), (0, 1, 1), (-2, 1, 1)):
            tests.update(((c, m, n, -1, 0), (c, m, n, 0, 1)))
        self.assertEqual(len(tests), 18)
        self.assertTrue(tests <= {r[:5] for r in proof.forms()})
        states, planes, count = proof.supports()
        self.assertEqual((planes, count, len(states)), (1361, 877113, 3598))
        # Independently evaluate the rows again, without the sweep's split into endpoints.
        for mask, (x, z, a, b) in states.items():
            self.assertTrue(0 < x < 1 and 0 <= z <= 1 and -1 <= a <= b <= 1)
            actual = sum(1 << i for i, (c, m, n, l, r, _) in enumerate(proof.forms())
                         if c+m*x+n*z+l*a+r*b > 0)
            self.assertEqual(actual, mask)

    def test_conditions_on_every_cell_and_face(self):
        expected = proof.expected()
        self.assertEqual(len(expected), 840)
        codes = {code for code, _ in expected}
        self.assertEqual(len(codes), 210)
        self.assertEqual(len(set(expected.values())), 8)
        self.assertEqual(len({tuple(expected[c, k] for k in proof.OPTIONS) for c in codes}), 31)
        todo = set(product(hidden.geometry(), proof.OPTIONS))
        used = set()
        for row in data('rules'):
            n, key = int(row['geometry']), row['choice']
            todo.remove((n, key))
            clauses = [s.split(' and ') for s in row['condition'].split(' or ')]
            used.update(t for clause in clauses for t in clause)
            for yes in codes:
                self.assertEqual(any(yes.issuperset(clause) for clause in clauses),
                                 n in expected[yes, key], (n, key, yes))
        self.assertFalse(todo)
        self.assertEqual(used, set().union(*codes))
        self.assertEqual(len(used), 17)

    def test_nested_observations_and_half_steps(self):
        for n in hidden.geometry():
            masks = [proof.regions()[0][n, k] for k in proof.OPTIONS]
            for more, less in zip(masks[1:], masks[:-1], strict=True):
                self.assertFalse(more & ~less)
        for x, z, a, b in proof.supports()[0].values():
            hits = [set(proof.expected()[proof.flags(x, z, a, b), key]) for key in proof.OPTIONS]
            if not z:
                self.assertFalse(any(hits))
                continue
            outside = a < -x or b > x
            self.assertEqual(bool(hits[0]), a < 0 or b > 0)
            self.assertEqual(1425 in hits[0], a < 0 or b > x)
            self.assertEqual(bool(hits[1]), a < -x or b > 0)
            self.assertEqual(bool(hits[2]), outside or a < 0 < b)
            self.assertEqual(1425 in hits[1], bool(hits[2]))
            self.assertEqual(1425 in hits[2], bool(hits[2]))
            def full(u, v):
                return u < 0 < v or u < x < v or v > 2*x or u < -x and v > 2*x-2

            self.assertEqual(1425 in hits[3], full(a, b))
            self.assertEqual(bool(hits[3]), full(a, b) or full(-b, -a))
            self.assertTrue(all(bool(group) == bool(group & known()) for group in hits))
            if a == b:
                self.assertEqual(bool(hits[3]), x < abs(a) < 2-2*x)
                self.assertEqual(1425 in hits[3], 2*x-2 < a < -x or a > 2*x)
            if not outside and a < 0 < b:
                self.assertTrue(all(group == {177, 481, 1425, 1577} for group in hits))

    def test_full_profile_coverage(self):
        todo = {code for code, _ in proof.expected()}
        samples = {}
        for i, row in enumerate(data('profiles'), 1):
            self.assertEqual(i, int(row['profile']))
            d, a, b, v = point(row)
            self.assertTrue(-d/2 <= a <= b <= d/2 and 0 <= v <= d/2)
            code = proof.label(d, a, b, v)
            todo.remove(code)
            self.assertEqual({k for k in list(row)[5:] if row[k] == '1'}, code)
            self.assertTrue(all(row[k] in ('0', '1') for k in list(row)[5:]))
            samples[i] = point(row)
        self.assertFalse(todo)
        pending = set(product(samples, proof.OPTIONS))
        for row in data('results'):
            key = int(row['profile']), row['choice']
            pending.remove(key)
            self.assertEqual(point(row), samples[key[0]])
            self.assertEqual(numbers(row), outcome(*point(row), key[1]))
        self.assertFalse(pending)

    def test_r420_symmetric_and_r422_direction_controls(self):
        choices = {('none', 'none'): 'none', ('lower', 'none'): 'lower',
                   ('lower', 'upper'): 'two', ('both', 'both'): 'all'}
        prior = {}
        for study in (420, 422):
            for j, r in enumerate(table('results', study), 1):
                if study == 420:
                    if r['kept'] != 'both':
                        continue
                    key = 'all' if r['gaps'] == '1' else 'none'
                else:
                    key = choices.get((r['facing'], r['far']))
                    if key is None:
                        continue
                prior[study, j] = (r, key)
        self.assertEqual(Counter(s for s, j in prior), {420: 172, 422: 432})
        for row in data('controls'):
            r, k = prior.pop((int(row['source']), int(row['row'])))
            for col in ('delta', 'radius', 'lag', 'geometries'):
                self.assertEqual(r[col], row[col])
            sx = r.get('shift_sign', 'hidden')
            self.assertEqual((row['choice'], row['shift_sign']), (k, sx))
            d, t, v = (F(r[name]) for name in ('delta', 'radius', 'lag'))
            limits = {'hidden': [(-t, t)], 'zero': [(0, 0)], 'negative': [(-t, 0)],
                      'positive': [(0, t)], 'reported': [(-t, 0), (0, 0), (0, t)]}
            result = set().union(*(outcome(d, a, b, v, k) for a, b in limits[sx]))
            self.assertEqual(tuple(sorted(result)), numbers(row))
        self.assertFalse(prior)
        for study in (420, 422):
            earlier = table('groups', study)
            masks = {numbers(r) for r in data('groups')} & {numbers(r) for r in earlier}
            self.assertEqual(len(masks), 3 if study == 420 else 8)
            self.assertEqual([r for r in earlier if numbers(r) in masks],
                             [r for r in data('groups') if numbers(r) in masks])


def record(n, d, phases, reverse=False):
    """Read raw mark indices by distance, without using the phase or jump formulas."""
    i, j, k, l = hidden.geometry()[n]
    for (first, last), (x, p, q, s) in zip(((i, j), (k, l)), phases, strict=True):
        if reverse:
            first, last = last, first
        horizontal, face, back = (absolute(d, t, 0) for t in (x, p, q))
        f, b = (absolute(d, t, s) for t in (p, q))
        steps, start, end, _ = observation(first, last, horizontal, face, back)
        jumps = face[1]-f[1], back[1]-b[1]
        yield dict(cell=LETTERS[gaps(horizontal)], z=LETTERS[gaps(face)]+LETTERS[gaps(back)],
                   targets=LETTERS[gaps(f)]+LETTERS[gaps(b)], gaps=gaps(f)+gaps(b),
                   steps=steps, jumps=jumps, start=tuple(t+v for t, v in zip(start, jumps, strict=True)),
                   end=tuple(t+v for t, v in zip(end, jumps, strict=True)))


def answer(ordered, choice):
    if choice == 'all':
        return ordered
    if choice == 'two':
        return ordered[0], ordered[3]
    if choice == 'lower':
        return ordered[:1]
    if choice == 'none':
        return ()
    raise ValueError(choice)


def direct_examples(d, a, b, v):
    """Four constructions in the direct proof for 1425. Return ε and both shifts."""
    h, w = d/2, 1-d
    c, t = h-w, d-2*w
    if not v:
        return
    margin = min(w, c, v)
    for cut in (0, w):
        if a < cut < b:
            e = min(margin, cut-a, b-cut)/8
            yield e, cut+2*e, cut-2*e
    if b > 2*w:
        yield min(margin, b-2*w)/8, b, b
    if a < -w and b > -t:
        s = (max(a, -t)+min(b, 0))/2
        yield min(margin, -s, s+t, -w-a)/8, s, a


def verify(test, row, choices):
    d, a, b, v = point(row)
    n = int(row['geometry'])
    phases = []
    for tag in 'ab':
        x, p, q, s, lag = (F(row[key+'_'+tag]) for key in ('x', 'facing', 'far', 'shift', 'lag'))
        test.assertTrue(all(0 <= t < d for t in (x, p, q)))
        test.assertTrue(a <= s <= b and -v <= lag <= v and -d/2 <= lag < d/2)
        test.assertEqual((q-p+d/2) % d-d/2, lag)
        phases.append((x, p, q, s))
    test.assertEqual(phases[0][0] == phases[1][0], n in known())
    test.assertIn(row['x'], inventory()[n, row['z_a']+row['z_b']])
    records = list(record(n, d, phases))
    for tag, cell, r, back in zip('ab', row['x'], records, record(n, d, phases, True), strict=True):
        test.assertEqual(r['cell'], cell)
        for key in ('z', 'targets'):
            test.assertEqual(r[key], row[key+'_'+tag])
        for key in ('steps', 'jumps', 'gaps', 'start', 'end'):
            test.assertEqual(r[key], tuple(ids(row[key+'_'+tag])))
        test.assertEqual(back, dict(r, steps=tuple(-t for t in r['steps']), start=r['end'], end=r['start']))
    for key in ('steps', 'start', 'end'):
        test.assertEqual(records[0][key], records[1][key])
    for choice in choices:
        test.assertEqual(*(answer(r['gaps'], choice) for r in records))


class Archive(unittest.TestCase):
    def test_bound_files(self):
        base = DOCS/'r423'
        for name, digest in (
            ('PLAN.md', 'cafb64653b912780663356795c2baa56a45ec5a02f0e52b0dff447f7ff92c924'),
            ('inputs.sha256', 'c09798b6b089ab1aac40355d88ed3d0c8bd6bea3cd7189cbfcd7567a12098542')):
            self.assertEqual(sha256((base/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (base/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for h, p in manifest})), (1104, 1104))
        for digest, path in manifest:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)

    def test_full_order_inventory_and_exclusions(self):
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
        self.assertEqual(data('geometry'), table('geometry', 422))
        for r in data('geometry'):
            n = int(r['geometry'])
            self.assertEqual(tuple(ids(r['drawings'])), hidden.geometry()[n])
            self.assertEqual(int(r['known_x']), int(n in known()))
            for i in ids(r['order_ids']):
                todo.remove(i)
                self.assertEqual(directions(orders()[i]), hidden.geometry()[n])
                self.assertEqual(orders()[i]['problem'], 'pairs')
            matches = [i for i in ids(r['order_ids']) if orders()[i]['circulation_link']]
            self.assertEqual(matches, [13285, 16435, 19375] if n == 1425 else [])
            self.assertEqual(ids(r['links']), [int(orders()[i]['circulation_link']) for i in matches])
        self.assertFalse(todo)

    def test_both_signed_changes_with_common_assignments(self):
        self.assertEqual(data('circulation'), table('circulation', 422))
        todo = set(product((13285, 16435, 19375), ('1/1', '1/2')))
        for r in data('circulation'):
            i = int(r['order'])
            todo.remove((i, r['product']))
            o = orders()[i]
            self.assertEqual(r['orientation'], o['order'])
            self.assertEqual(r['link'], o['circulation_link'])
            self.assertEqual((o['case'], o['products']), ('narrow', '1/1 1/2'))
            for side, family in zip(('facing', 'far'), r['product'].split('/'), strict=True):
                values, = [coexist.read(line['values']) for line in coexist.block('families', tag(o), side)
                           if line['kind'] == 'joint' and line['family'] == family]
                for value, (center, cost) in zip(values, coexist.radii(tag(o), side), strict=True):
                    self.assertLessEqual(abs(value-center), 4*cost)
                u, v = (coexist.reading(tag(o), int(o[k]), side, values) for k in ('alert', 'accurate'))
                self.assertEqual(F(r[side+'_mm2_s']), u)
                self.assertEqual(u, v if o['order'] == 'same' else -v)
        self.assertFalse(todo)

    def test_disjoint_sets_covers_and_missing_links(self):
        todo = set(product(SCOPES, set(proof.expected().values())))
        self.assertEqual(len(todo), 704)
        for row in data('groups'):
            key, mask = scope(row), numbers(row)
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
        self.assertEqual(Counter(r['status'] for r in data('groups')),
                         {'match': 198, 'separated': 442, 'no link': 64})

    def test_overall_counts_and_examples(self):
        sample = {r['profile']: proof.label(*point(r)) for r in data('profiles')}
        for row in data('results')+data('examples'):
            mask = numbers(row)
            self.assertEqual(mask, outcome(*point(row), row['choice']))
            self.assertEqual(sample[row['profile']], proof.label(*point(row)))
            self.assertEqual(F(row['width']), F(row['b'])-F(row['a']))
            for m, h in product(('position', 'combined'), ('known', 'hidden')):
                key = h if m == 'position' else 'signed'
                group = totals()[mask, m, h]
                self.assertEqual((row[key], row[key+'_disjoint']),
                                 (group['comparisons'], group['disjoint']))
            self.assertEqual(int(row['signed']), 3 if 1425 in mask else 0)
        self.assertEqual(len({(point(r), r['choice']) for r in data('examples')}), 180)

    def test_witnesses_against_absolute_marks(self):
        witnesses = {int(r['id']): r for r in data('witnesses')}
        self.assertEqual(list(witnesses), list(range(1, 2594)))
        uses = defaultdict(list)
        for row in data('results')+data('examples'):
            for n, i in zip(numbers(row), ids(row['witnesses']), strict=True):
                w = witnesses[i]
                self.assertEqual((n, point(row)), (int(w['geometry']), point(w)))
                uses[i].append(row['choice'])
        self.assertEqual(sum(map(len, uses.values())), 4439)
        self.assertEqual(uses.keys(), witnesses.keys())
        for i, row in witnesses.items():
            verify(self, row, uses[i])

    def test_tie_and_half_step_conventions(self):
        for d in map(F, ('.7', '.75', '.775', '.8', '.81', '5/6', '6/7', '.9')):
            h = d/2
            for s, t in product((-h, d-1, 0, 1-d, h), (-1, 0, 1)):
                p = (t-s+h) % d
                index = absolute(d, p, s)[t+1]
                self.assertEqual(t-s-p-index*d, -h)
                self.assertEqual(absolute(d, p+d/10000, s)[t+1], index-1)
                self.assertEqual(absolute(d, p-d/10000, s)[t+1], index)
                self.assertEqual((((p+h) % d)-p+h) % d-h, -h)

    def test_narrow_examples_by_hand(self):
        lookup = {int(r['id']): r for r in data('witnesses')}
        d, e, w = F(4, 5), F(1, 4000), F(1, 5)
        for i, s, t, start, gaps in (
                (2238, 2*e, -2*e, (-1, 0), (2, 1)),
                (2313, F(-3, 10), F(-3, 10), (-1, 0), (1, 1)),
                (2279, w+2*e, w-2*e, (0, 1), (1, 2))):
            row = lookup[i]
            layouts = ((0, w-e, w+e, s), (0, d/2+e, d/2-e, t))
            for tag, layout, r in zip('ab', layouts, record(1425, d, layouts), strict=True):
                self.assertEqual(tuple(F(row[k+'_'+tag]) for k in ('x', 'facing', 'far', 'shift')),
                                 layout)
                self.assertEqual((r['steps'], r['start'], r['gaps']), ((0, 2, 0, -2), start, gaps*2))

    def test_four_direct_constructions_and_reflections(self):
        for x, z, u, v in proof.supports()[0].values():
            h = 1/(2+x)
            d, c, lag = 2*h, (1-x)*h, z*h
            a, b = u*h, v*h
            expected = proof.expected()[proof.flags(x, z, u, v), 'all']
            for reverse, pair in ((False, (1425, 1577)), (True, (177, 481))):
                lower, upper = (-b, -a) if reverse else (a, b)
                examples = list(direct_examples(d, lower, upper, lag))
                for n in pair:
                    self.assertEqual(n in expected, bool(examples))
                for e, s, t in examples:
                    self.assertTrue(0 < 2*e < lag)
                    offsets = [(c-e, c+e, s), (h+e, h-e, t)]
                    if reverse:
                        offsets = [((-q) % d, (-p) % d, -r) for p, q, r in offsets]
                    for p, q, r in offsets:
                        self.assertTrue(a <= r <= b)
                        self.assertEqual(abs((q-p+h) % d-h), 2*e)
                    horizontal = (h+c)/2
                    for n, phase in zip(pair, (0, d-horizontal if reverse else horizontal), strict=True):
                        layouts = ((0, *offsets[0]), (phase, *offsets[1]))
                        first, second = record(n, d, layouts)
                        for key in ('steps', 'start', 'end', 'gaps'):
                            self.assertEqual(first[key], second[key], (n, layouts))

    def test_arbitrarily_small_crossing_construction(self):
        tiny = F(1, 10**30)
        for d, reach in product((F(2, 3)+tiny, F(7, 10), F(4, 5), 1-tiny), (tiny, F(1, 3))):
            h, w = d/2, 1-d
            c = h-w
            e = min(w, c, reach)/8
            layouts = ((0, c-e, c+e, 2*e), (0, h+e, h-e, -2*e))
            for (_, p, q, s), r in zip(layouts, record(1425, d, layouts), strict=True):
                self.assertEqual((q-p+h) % d-h, s)
                self.assertLess(abs(s), reach)
                self.assertEqual(r['steps'], (0, 2, 0, -2))
                self.assertEqual(r['start'], (-1, 0))
                self.assertEqual(r['gaps'], (2, 1, 2, 1))
