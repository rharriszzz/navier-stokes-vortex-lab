"""R421. Independent cycle, nearest-mark, signed-link and disjoint-set checks."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import unittest

from tests import ring_signs_cycles as graph
from tests import test_ring_hidden_archive as hidden
from tests.test_ring_alignment_archive import SCOPES, marked, scope
from tests.test_ring_arrows_archive import eligible, grouped
from tests.test_ring_baseline_archive import keep
from tests.test_ring_clearance_archive import directions
from tests.test_ring_coexist_archive import CASES, tag
from tests.test_ring_components_archive import gaps, orders
from tests.test_ring_coupling_archive import direct
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_lag_archive import LETTERS, inventory, known, observation, selected
from tests.test_ring_order_archive import ids

ALL = tuple(product(graph.ANSWERS, repeat=2))


@cache
def data(name):
    return table(name, 421)


def flags(x, y, z):
    """Normalized variables w/h, ρ/h and ν/h, with all strict inequalities explicit."""
    if not 0 < x < 1 or y == 0 or z == 0:
        return 'off'
    tests = dict(R=y > x, L=z > x, S=y+z > x, T=y+z > 2-x, U=y > 2*x, V=z > 2*x)
    return ''.join(c for c, yes in tests.items() if yes) or 'base'


def label(d, r, v):
    return flags(2/d-2, 2*r/d, 2*v/d)


def answers(row):
    return row['kept'], row['gaps'] == '1', row['shift_sign'], row['lag_sign']


def point(row):
    return tuple(F(row[k]) for k in ('delta', 'radius', 'lag'))


@cache
def rule_mask(rule):
    points, _ = graph.supports()
    result = 0
    for i, p in enumerate(points):
        code = flags(*p)
        if code == 'off' or rule == 'never':
            continue
        if rule == 'always' or any(all(c in code for c in term) for term in rule.split('|')):
            result |= 1 << i
    return result


@cache
def expected():
    """Require that the six cuts really suffice for every cycle outcome."""
    points, _ = graph.supports()
    by_observation = {}
    for (kept, save), (s, l) in product(graph.CHOICES, ALL):
        masks = {n: graph.region(n, kept, save, s, l) for n in hidden.geometry()}
        for i, p in enumerate(points):
            key = (kept, save, s, l, flags(*p))
            reached = tuple(sorted(n for n, mask in masks.items() if mask & (1 << i)))
            if by_observation.setdefault(key, reached) != reached:
                raise ValueError('more cuts needed')
    return by_observation


class Continuum(unittest.TestCase):
    def test_graph_inventory(self):
        self.assertEqual(len(graph.CYCLES), 20)
        self.assertEqual(len(set(graph.CYCLES)), 20)
        configurations = graph.assignments()
        self.assertEqual(len(configurations), 28)
        self.assertEqual(sum(map(len, configurations.values())), 7540)
        self.assertEqual(len({i for q in configurations.values() for pair in q for i in pair}), 660)
        self.assertEqual(len(graph.forms()), 22)
        self.assertTrue(all(t[-1] for t in graph.forms()))
        self.assertTrue(all(t[2] >= 0 and t[3] >= 0 for t in graph.forms()))
        # All six reported cuts and both zero controls are swept by the graph.
        cuts = {(0, -1, 1, 0), (0, -1, 0, 1), (0, -1, 1, 1), (-2, 1, 1, 1),
                (0, -2, 1, 0), (0, -2, 0, 1), (0, 0, 1, 0), (0, 0, 0, 1)}
        self.assertTrue(cuts <= {q[:4] for q in graph.forms()})

    def test_endpoints(self):
        for strict in (False, True):
            self.assertIs(graph.constant(1, -1, 0, 0, strict), True)
            self.assertIs(graph.constant(-1, 1, 0, 0, strict), False)
            self.assertEqual(graph.satisfied((-1, 0, 1, 0, strict), (F(1, 3), 1, 0)), not strict)
        self.assertIsNone(graph.constant(-1, 0, 1, 0, False))
        self.assertIs(graph.constant(-1, 0, 1, 0, True), False)
        self.assertIsNone(graph.constant(0, 0, 0, 1, True))
        self.assertIs(graph.constant(0, 0, 0, 1, False), True)
        points = list(graph.samples(graph.forms()))
        self.assertEqual((len(points), len(set(points)), len(graph.supports()[0])), (2289, 2289, 176))
        for axis in (1, 2):
            self.assertEqual({p[axis] for p in points} & {0, 1}, {0, 1})
        self.assertTrue(all(0 < x < 1 and 0 <= y <= 1 and 0 <= z <= 1 for x, y, z in points))

    def test_all_rules(self):
        todo = {(n, k, g, s, l) for n, (k, g), (s, l) in product(hidden.geometry(), graph.CHOICES, ALL)}
        self.assertEqual(len(todo), 700)
        for row in data('rules'):
            key = (int(row['geometry']), *answers(row))
            todo.remove(key)
            self.assertEqual(rule_mask(row['rule']), graph.region(*key), key)
        self.assertFalse(todo)

    def test_zero_and_common_answers(self):
        for n, (k, g) in product(hidden.geometry(), graph.CHOICES):
            for s in graph.ANSWERS:
                self.assertEqual(graph.region(n, k, g, 'zero', s), 0)
                self.assertEqual(graph.region(n, k, g, s, 'zero'), 0)
                for i in (0, 1):
                    def answers_for(t):
                        return graph.region(n, k, g, t, s) if i == 0 else graph.region(n, k, g, s, t)
                    common = answers_for('positive') | answers_for('negative')
                    self.assertEqual(answers_for('reported'), common)
                    self.assertEqual(common & answers_for('hidden'), common)

    def test_spacing_partition(self):
        bounds = (F(0), F(2, 3), F(3, 4), F(4, 5), F(5, 6), F(6, 7), F(1))
        intervals = set(zip(bounds, bounds[1:])) | {(v, v) for v in bounds[1:]}
        todo = {(F(0), bounds[1], 'off'), (bounds[1], bounds[1], 'off'), (1, 1, 'off')}
        for x, y, z in graph.samples(graph.forms()):
            d = 2/(2+x)
            (lo, hi), = [(a, b) for a, b in intervals if a == b == d or a < d < b]
            todo.add((lo, hi, flags(x, y, z)))
        self.assertEqual(len(todo), 101)
        primary = set()
        for row in data('profiles'):
            a, b = F(row['lower']), F(row['upper'])
            d, r, v = point(row)
            self.assertTrue(a == b == d or a < d < b)
            self.assertTrue(0 <= r <= d/2 and 0 <= v <= d/2)
            code = label(d, r, v)
            self.assertEqual(row['profile'], code)
            todo.remove((a, b, code))
            self.assertEqual(row['representative'], str(int(code not in primary)))
            primary.add(code)
        self.assertFalse(todo)
        self.assertEqual(len(primary), 18)

    def test_results(self):
        reference = {row['profile']: point(row) for row in data('profiles') if row['representative'] == '1'}
        todo = expected().copy()
        self.assertEqual(len(todo), 1800)
        for i, row in enumerate(data('results'), 1):
            self.assertEqual(i, int(row['row']))
            self.assertEqual(reference[row['profile']], point(row))
            self.assertEqual(tuple(ids(row['geometries'])), todo.pop((*answers(row), row['profile'])))
        self.assertFalse(todo)

    def test_omitted_sign_control(self):
        earlier = table('results', 420)
        self.assertEqual(len(earlier), 344)
        for r in earlier:
            key = (r['kept'], r['gaps'] == '1', 'hidden', 'hidden', label(*point(r)))
            self.assertEqual(tuple(ids(r['geometries'])), expected()[key])
        masks = {r['geometries'] for r in earlier}
        self.assertEqual([r for r in data('groups') if r['geometries'] in masks], table('groups', 420))


@cache
def absolute(d, phase, shift):
    # Find the nearest mark by distance, using the larger index in a tie.
    return direct(d, phase, -shift)


def verify(test, row, selection):
    """Recount all absolute marks, jumps, gaps and both orientations of a saved witness."""
    d, r, v = point(selection)
    kept, save, sx, sy = answers(selection)
    n = int(row['geometry'])
    i, j, k, l = hidden.geometry()[n]
    records = []
    for index, (tag, (u, w)) in enumerate(zip('ab', ((i, j), (k, l)), strict=True)):
        x, p, q, s, lag = (F(row[name+'_'+tag]) for name in ('x', 'facing', 'far', 'shift', 'lag'))
        test.assertTrue(all(0 <= t < d for t in (x, p, q)))
        test.assertTrue(-r <= s <= r and -v <= lag <= v)
        test.assertEqual((q-p+d/2) % d-d/2, lag)
        horizontal, a, b = (absolute(d, phi, 0) for phi in (x, p, q))
        f, back = (absolute(d, phi, s) for phi in (p, q))
        test.assertEqual(row['x'][index], LETTERS[gaps(horizontal)])
        test.assertEqual(row['z_'+tag], LETTERS[gaps(a)]+LETTERS[gaps(b)])
        test.assertEqual(row['targets_'+tag], LETTERS[gaps(f)]+LETTERS[gaps(back)])
        refs = gaps(f)+gaps(back)
        jumps = (a[1]-f[1], b[1]-back[1])
        test.assertEqual(refs, tuple(ids(row['gaps_'+tag])))
        test.assertEqual(jumps, tuple(ids(row['jumps_'+tag])))
        steps, first, last, eq = observation(u, w, horizontal, a, b)
        test.assertEqual(steps, tuple(ids(row['steps_'+tag])))
        test.assertEqual(observation(w, u, horizontal, a, b),
                         (tuple(-t for t in steps), last, first, eq))
        retained = []
        for key, values in (('start', first), ('end', last)):
            counts = tuple(t+v for t, v in zip(values, jumps, strict=True))
            test.assertEqual(counts, tuple(ids(row[key+'_'+tag])))
            retained.append(keep(counts, kept))
        for val, mode in ((s, sx), (lag, sy)):
            if mode != 'hidden':
                sign = (val > 0)-(val < 0)
                test.assertIn(sign, graph.ANSWERS[mode])
                retained.append(sign)
        records.append((steps, retained, refs if save else ()))
    test.assertEqual(records[0], records[1])
    test.assertIn(row['x'], inventory()[n, row['z_a']+row['z_b']])
    if n in known():
        test.assertEqual(row['x_a'], row['x_b'])


class Archive(unittest.TestCase):
    def test_binding(self):
        folder = DOCS/'r421'
        for name, digest in [('PLAN.md', 'aab01697fea8f8374afc5c699a4d814c1d6a2671f64c6d9adf158f3bd65ef775'),
                             ('inputs.sha256', '7cae0542dbf470f8969ade8fc6b89e6b912ac3433614feb99a5d889f7ae3c1de')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        items = [line.split() for line in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(items), len({p for h, p in items})), (1054, 1054))
        for digest, path in items:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)

    def test_orders_and_links(self):
        self.assertEqual(len(orders()), 31230)
        self.assertEqual(sum(bool(r['circulation_link']) for r in orders().values()), 426)
        todo = set().union(*(grouped()[case, 15] for case in CASES))
        self.assertEqual(len(todo), 66)
        self.assertEqual((len(inventory()), sum(map(len, inventory().values()))), (39, 207))
        geometries = set(hidden.geometry())
        linked = []
        for r in data('geometry'):
            n = int(r['geometry'])
            geometries.remove(n)
            self.assertEqual(tuple(ids(r['drawings'])), hidden.geometry()[n])
            self.assertEqual(bool(int(r['known_x'])), n in known())
            self.assertEqual(int(r['patterns']), sum(g == n for g, _ in inventory()))
            positions = ids(r['order_ids'])
            self.assertEqual(len(positions), int(r['orders']))
            for i in positions:
                todo.remove(i)
                self.assertEqual(int(orders()[i]['geometry']), n)
                self.assertEqual(directions(orders()[i]), hidden.geometry()[n])
                self.assertEqual(orders()[i]['problem'], 'pairs')
            signed = [i for i in positions if orders()[i]['circulation_link']]
            self.assertEqual(signed, ids(r['signed_orders']))
            self.assertEqual(ids(r['links']), [int(orders()[i]['circulation_link']) for i in signed])
            linked.extend(signed)
        self.assertFalse(todo or geometries)
        self.assertEqual(linked, [13285, 16435, 19375])
        self.assertEqual([(orders()[i]['case'], orders()[i]['width_mm']) for i in linked],
                         [('narrow', '0.0'), ('narrow', '0.1875'), ('narrow', '0.5')])

    def test_all_witnesses(self):
        todo = {(r['row'], n) for r in data('results') for n in ids(r['geometries'])}
        self.assertEqual(len(todo), 4394)
        for row in data('witnesses'):
            todo.remove((row['row'], int(row['geometry'])))
            verify(self, row, data('results')[int(row['row'])-1])
        self.assertFalse(todo)

    def test_examples(self):
        rules = {(*answers(r), int(r['geometry'])): r['rule'] for r in data('rules')}
        seen = set()
        for row in data('examples'):
            n, order = int(row['geometry']), int(row['order'])
            self.assertEqual(int(orders()[order]['geometry']), n)
            if n == 1425:
                self.assertEqual(order, 13285)
            key = (*answers(row), n)
            self.assertEqual(row['rule'], rules[key])
            match = n in expected()[(*answers(row), label(*point(row)))]
            self.assertEqual(row['match'], str(int(match)))
            if match:
                verify(self, row, row)
            else:
                self.assertFalse(any(row[k] for k in row if k.endswith(('_a', '_b')) or k == 'x'))
            seen.add((key, point(row)))
        self.assertEqual(len(data('examples')), 48)
        self.assertEqual(len(seen), 48)

    def test_ties_and_shifted_marks(self):
        for d in (F(7, 10), F(3, 4), F(4, 5), F(5, 6), F(6, 7), F(9, 10)):
            h = d/2
            for shift, value in product((-h, F(0), h), (-1, 0, 1)):
                p = (value-shift+h) % d
                m = absolute(d, p, shift)
                self.assertEqual(m, marked(d, p+shift))
                self.assertEqual(value-shift-p-d*m[value+1], -h)
                q = (p+h) % d
                self.assertEqual((q-p+h) % d-h, -h)

    def test_all_scopes_and_certificates(self):
        masks = {tuple(ids(r['geometries'])) for r in data('results')}
        self.assertEqual(len(masks), 16)
        todo = set(product(SCOPES, masks))
        for row in data('groups'):
            key, mask = scope(row), tuple(ids(row['geometries']))
            todo.remove((key, mask))
            pool, found = eligible(*key[:3]), selected(key, mask)
            hidden.Conflicts.counts(self, row, pool, 'eligible_')
            hidden.Conflicts.counts(self, row, found)
            hidden.Conflicts.certificates(self, row, found)
            self.assertEqual(row['status'], 'no link' if not pool else 'match' if found else 'separated')
            self.assertEqual(len({tag(orders()[n]) for n in found}), int(row['maps']))
            self.assertEqual(row['orders'], row['comparisons'])
            if key[0] == 'original':
                self.assertFalse(found)
        self.assertFalse(todo)

    def test_counts_and_signed_matches(self):
        overall = {(r['geometries'], r['measurement'], r['horizontal']): r for r in data('groups')
                   if r['problem'] == 'pairs' and r['case'] == 'all'}
        for r in data('results'):
            for m, h in product(('position', 'combined'), ('known', 'hidden')):
                group = overall[r['geometries'], m, h]
                key = h if m == 'position' else 'signed'
                self.assertEqual((r[key], r[key+'_disjoint']), (group['comparisons'], group['disjoint']))
            self.assertEqual(int(r['signed']), 3 if 1425 in ids(r['geometries']) else 0)


if __name__ == '__main__':
    unittest.main()
