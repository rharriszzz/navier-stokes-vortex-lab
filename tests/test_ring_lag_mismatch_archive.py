"""R433. Read the archive against the unprojected steps and absolute marks."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import chain, pairwise, product
import unittest

from tests import ring_lag_mismatch_oracle as proof
from tests import test_ring_lag_steps_archive as old
from tests.test_ring_lag_steps_archive import (
    COUNTS, COSTS, D, H, NUMBERS, SCOPES, edges, eligible, graph, ids, known, least,
    mask, numbers, orders, profiles, scope, selected, span, step, target, true_offsets, verify,
)

BASE = old.DOCS/'r433'
raw = proof.raw
box = old.prior.box
POOLS = dict(hidden=set(NUMBERS), known=known(), signed={1425})


@cache
def rows(name):
    return old.table(name, 433)


@cache
def archived():
    steps, out = defaultdict(list), {}
    for r in rows('steps'):
        items = steps[r['scenario']]
        if len(items)+1 != int(r['pair']):
            raise ValueError('pair index')
        items.append(step(r))
    for r in rows('cases'):
        name = r['scenario']
        history = tuple(steps.pop(name, ()))
        if len(history) != int(r['pairs']) or name in out:
            raise ValueError('history')
        out[name] = history, target(r)
    if steps:
        raise ValueError('unexpected history')
    return out


@cache
def firsts(name):
    return proof.starts(*archived()[name])


def condition(cut):
    value, strict = cut
    return 'never' if cut == proof.NEVER else ('>' if strict else '>=')+str(value)


def limits(name, pool, link=True):
    first = firsts(name)
    target = min((cut for bits, cut in first.items() if bits is not None), default=proof.NEVER)
    out = dict(history=condition(min(first.values(), default=proof.NEVER)), target=condition(target))
    for k in COUNTS:
        start = min((cut for bits, cut in first.items()
                     if bits is not None and not pool.isdisjoint(graph.unpack(bits, k))), default=proof.NEVER)
        out[k] = condition(start) if link else 'no link'
    return out


def group(name, key):
    groups = defaultdict(list)
    for r in rows(name):
        groups[key(r)].append(r)
    return groups


def sample(r):
    return r['scenario'], int(r['sample'])


def point(r):
    return *sample(r), int(r.get('piece', 0))


def examples():
    yield from rows('pieces')
    yield from (r for r in rows('summary') if r['state'] == 'possible')


def zone(r, k):
    return *box(r), k, bool(int(r['mp'])), bool(int(r['pm']))


def state(values):
    if not values:
        return 'impossible history'
    return 'impossible target' if values == {None} else 'possible'


class Inventory(unittest.TestCase):
    def test_inputs(self):
        for name, digest in (
            ('PLAN.md', 'd56829d3f8298804c7fd6bb14a11416fd5cd7f28e0d4c49a2df1b233933c847a'),
            ('inputs.sha256', '49e8cafa41ce64fb5740887397578bfef9c3b021c26b12091e461844b77e20ef')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for _, p in manifest})), (1416, 1416))
        for digest, path in manifest:
            self.assertEqual(sha256((old.ROOT/path).read_bytes()).hexdigest(), digest, path)

    def test_all_rows(self):
        expected = dict(cases=69, steps=108, windows=332, scopes=88, orders=483,
                        tiles=251, ranges=117, onsets=6072, summary=301, controls=602,
                        bands=274, pieces=616, assignments=1392, offsets=993,
                        results=3060, witnesses=271)
        names = {p.stem for p in BASE.glob('*.csv')}
        self.assertEqual({name: len(rows(name)) for name in names}, expected)
        self.assertEqual(sum(expected.values()), 15029)
        for r in chain.from_iterable(rows(name) for name in names):
            self.assertNotIn(None, r)
            self.assertNotIn(None, r.values())

    def test_records_and_raw_windows(self):
        for name in ('cases', 'steps', 'windows'):
            self.assertEqual(rows(name)[:len(old.rows(name))], old.rows(name))
        found = defaultdict(list)
        for r in rows('windows'):
            parts = found[r['scenario'], int(r['pair']), r['side']]
            self.assertEqual(int(r['part']), len(parts)+1)
            parts.append(span(r))
        self.assertEqual(len(archived()), 69)
        for name, (steps, t) in archived().items():
            self.assertTrue(-H <= t.a <= t.b <= H and 0 <= t.nu <= H)
            for i, s in enumerate(steps, 1):
                self.assertTrue(0 <= s.lo <= s.hi <= H)
                for ans in (s.forward, s.backward, t):
                    self.assertIn(ans.direction, raw.DIRECTIONS)
                    self.assertTrue(-H <= ans.ell < H and 0 <= ans.eta <= H)
                for side, parts in zip(('plus', 'minus', 'common'), raw.x_sets(s), strict=True):
                    self.assertEqual(found.pop((name, i, side), []), list(parts))
        self.assertFalse(found)

    def test_order_identities_and_signed_products(self):
        old.Inventory.test_order_inventory_and_signed_products(self)
        old.Inventory.test_all_profiles_and_shared_lists(self)

    def test_matching_cover_and_map_minimum_certificates(self):
        old.Inventory.test_matchings_and_covers_of_the_actual_order_lists(self)
        old.Inventory.test_all_totals_and_minima(self)

    def test_scopes_and_eligibility(self):
        todo = set(SCOPES)
        for i, r in enumerate(rows('scopes'), 1):
            key = scope(r)
            todo.remove(key)
            self.assertEqual(int(r['scope']), i)
            pool = eligible(*key[:3])
            self.assertEqual(int(r['eligible_orders']), len(pool))
            self.assertEqual(int(r['eligible_comparisons']),
                             len({old.hidden.ordered(orders()[j])[:2] for j in pool}))
            found = selected(key, NUMBERS)
            self.assertEqual(ids(r['order_ids']), sorted(found))
            self.assertEqual(ids(r['geometries']), sorted({int(orders()[j]['geometry']) for j in found}))
        self.assertFalse(todo)

    def test_all_first_matches(self):
        geometry = {r['geometry']: r for r in old.rows('geometry')}
        todo = set(product(archived(), geometry))
        for r in rows('orders'):
            name, n = r['scenario'], r['geometry']
            todo.remove((name, n))
            starts = limits(name, {int(n)})
            for key in ('order_ids', 'known_x', 'signed_orders', 'links', *COUNTS):
                self.assertEqual(r[key], starts[key] if key in COUNTS else geometry[n][key])
        self.assertFalse(todo)
        sites = {r['scope']: r for r in rows('scopes')}
        todo = set(product(archived(), sites))
        for r in rows('onsets'):
            name, i = r['scenario'], r['scope']
            todo.remove((name, i))
            site = sites[i]
            expected = limits(name, set(ids(site['geometries'])), bool(int(site['eligible_orders'])))
            self.assertEqual({k: r[k] for k in expected}, expected)
        self.assertFalse(todo)


class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.patterns = {r['profile']: r['pattern'] for r in old.rows('profiles')}

    def check_decision(self, r, t, bits):
        self.assertEqual(mask(r), raw.decode(bits or 0))
        i = '' if bits is None else profiles()[t.direction, bits]
        self.assertEqual((r['profile'], r['pattern']), (i, self.patterns.get(i, '')))
        for name, pool in POOLS.items():
            self.assertEqual(r[name], '' if bits is None else least(pool, bits))

    def test_absolute_marks_and_tile_contacts(self):
        tiles = group('tiles', lambda r: r['scenario'])
        for name, (steps, t) in archived().items():
            records = tiles.pop(name)
            levels = raw.target_cuts(t) | {x for r in records for s in box(r) for x in s[:2]}
            points = list(map(proof.mid, proof.axis(levels)))
            answers = {pt: raw.truth(t, *pt) for pt in product(points, repeat=2)}
            for i, r in enumerate(records, 1):
                self.assertEqual(int(r['tile']), i)
                m, p = box(r)
                bits, = {answers.pop((x, y)) for x, y in product(points, repeat=2)
                         if raw.inside(m, x) and raw.inside(p, y)}
                self.check_decision(r, t, bits)
                self.assertEqual(r['onset'], condition(proof.onset(steps, (m, p))))
            self.assertFalse(answers)
        self.assertFalse(tiles)

    def test_continuum_of_mismatch_bounds(self):
        intervals = group('ranges', lambda r: r['scenario'])
        tiles = group('tiles', lambda r: r['scenario'])
        for name, (steps, t) in archived().items():
            first = firsts(name)
            starts = {i: proof.onset(steps, box(r)) for i, r in enumerate(tiles[name], 1)}
            limits = {v for v, s in (*starts.values(), *first.values()) if v <= H}
            values = intervals.pop(name)
            previous = None
            for i, r in enumerate(values, 1):
                self.assertEqual(int(r['interval']), i)
                self.assertNotEqual(previous, r['tiles'])
                previous = r['tiles']
                lo, hi, l, u = span(r)
                self.assertTrue(0 <= lo <= hi <= H and (lo < hi or l and u))
                limits.update((lo, hi))
            for cell in proof.axis(limits | {F(0), H}):
                k = proof.mid(cell)
                r, = [r for r in values if raw.inside(span(r), k)]
                self.assertEqual(ids(r['tiles']), [i for i, cut in starts.items() if proof.admitted(cut, k)])
                answers = proof.possible(first, k)
                self.assertEqual(r['state'], state(answers))
                self.check_decision(r, t, proof.union(answers))
        self.assertFalse(intervals)

    def test_limits_and_sample_coverage(self):
        previous = {(r['scenario'], k): r for r in old.rows('summary')
                    for k, mode in ((0, 'paired'), (H, 'separate')) if r['mode'] == mode}
        intervals = group('ranges', lambda r: r['scenario'])
        items = group('summary', lambda r: r['scenario'])
        for name in archived():
            cuts = sorted({0, H} | {x for r in intervals[name] for x in span(r)[:2]})
            needed = set(cuts) | {(a+b)/2 for a, b in pairwise(cuts)}
            last = -1
            for i, r in enumerate(items.pop(name), 1):
                k = F(r['kappa'])
                self.assertEqual(int(r['sample']), i)
                self.assertTrue(last < k <= H)
                last = k
                needed.discard(k)
                base, = [row for row in intervals[name] if raw.inside(span(row), k)]
                self.assertEqual(base['interval'], r['interval'])
                if (name, k) in previous:
                    old_row = previous.pop((name, k))
                    for key in ('state', 'profile', *COUNTS, *POOLS, *(p+'_costs' for p in POOLS)):
                        self.assertEqual(r[key], old_row[key])
            self.assertFalse(needed)
        self.assertFalse(previous or items)

    def partition(self, records, k, cuts, area, field):
        covered = {}
        for i, r in enumerate(records, 1):
            z = zone(r, k)
            self.assertEqual(i, int(r[field]))
            for flag in ('mp', 'pm'):
                self.assertIn(r[flag], ('0', '1'))
            inside = {pt for pt in area if proof.includes(z, *pt)}
            self.assertTrue(inside)
            self.assertTrue(inside.isdisjoint(covered))
            self.assertEqual(z[:2], tuple(old.projection(a, cuts) for a in zip(*inside, strict=True)))
            covered.update(dict.fromkeys(inside, i))
        return covered

    def test_entire_partitions_projections_and_controls(self):
        bands, pieces = group('bands', sample), group('pieces', sample)
        tiles = group('tiles', lambda r: r['scenario'])
        controls = group('controls', sample)
        for r in rows('summary'):
            key, k = sample(r), F(r['kappa'])
            name = key[0]
            steps, t = archived()[name]
            b, p = bands.pop(key, []), pieces.pop(key, [])
            self.assertEqual((len(b), len(p)), (int(r['bands']), int(r['pieces'])))
            extra = {x for q in b+p+tiles[name] for s in box(q) for x in s[:2]}
            cuts, probes = proof.probes(steps, k, t, extra)
            outer = self.partition(b, k, cuts, probes, 'band')
            inner = self.partition(p, k, cuts, probes, 'piece')
            expected = {pt for pt in probes if proof.admitted(proof.onset(steps, proof.pin(*pt)), k)}
            self.assertEqual(set(outer), expected)
            self.assertEqual(set(inner), expected)
            answers = {pt: raw.truth(t, *pt) for pt in probes}
            values = defaultdict(set)
            target_boxes = [box(q) for q in tiles[name]]
            for pt, i in inner.items():
                piece = p[i-1]
                self.assertEqual(outer[pt], int(piece['band']))
                x, y = target_boxes[int(piece['tile'])-1]
                self.assertTrue(raw.inside(x, pt[0]) and raw.inside(y, pt[1]))
                values[i].add(answers[pt])
            found = {answers[pt] for pt in expected}
            self.assertEqual(found, proof.possible(firsts(name), k))
            self.assertEqual(r['state'], state(found))
            union = proof.union(found)
            self.check_decision(r, t, union)
            feasible = 0
            for i, q in enumerate(p, 1):
                bits, = values[i]
                self.assertTrue(proof.includes(zone(q, k), *edges(q)))
                self.assertEqual(raw.truth(t, *edges(q)), bits)
                self.assertEqual(q['feasible'], str(int(bits is not None)))
                feasible += bits is not None
                self.check_decision(q, t, bits)
            self.assertEqual(int(r['feasible_pieces']), feasible)
            for field, pool in POOLS.items():
                costs = {least(pool, a) for a in found if a is not None}
                self.assertEqual(r[field+'_costs'].split(), [c for c in COSTS if c in costs])
                self.assertEqual(r[field], max(costs, default=''))
            if union is None:
                self.assertEqual((r['minus'], r['plus']), ('', ''))
            else:
                self.assertTrue(proof.admitted(proof.fixed(steps, *edges(r)), k))
                self.assertEqual(raw.truth(t, *edges(r)), union)
                self.assertEqual(sum(proof.includes(zone(q, k), *edges(r)) for q in p), 1)
            items = controls.pop(key)
            self.assertEqual([q['mode'] for q in items], ['bounds', 'closed'])
            for q in items:
                possible = set()
                if expected:
                    axes = [old.projection(x, cuts) for x in zip(*expected, strict=True)]
                    if q['mode'] == 'closed':
                        axes = [(x, y, True, True) for x, y, _, _ in axes]
                    possible = {a for pt, a in answers.items()
                                if all(raw.inside(s, x) for s, x in zip(axes, pt, strict=True))}
                self.assertTrue(found <= possible)
                self.check_decision(q, t, proof.union(possible))
                self.assertEqual(q['state'], state(possible))
                self.assertEqual(int(q['extra']), len(possible-found))
                self.assertEqual(int(q['changed']), int(union != proof.union(possible)))
                if q['mode'] == 'bounds':
                    self.assertEqual(union, proof.union(possible))
        self.assertFalse(bands or pieces or controls)

    def test_step_assignments(self):
        assignments = group('assignments', point)
        bounds = {sample(r): F(r['kappa']) for r in rows('summary')}
        for r in examples():
            steps, _ = archived()[r['scenario']]
            values = []
            for i, (q, s) in enumerate(zip(assignments.pop(point(r), []), steps, strict=True), 1):
                self.assertEqual(edges(q), edges(r))
                self.assertEqual(int(q['pair']), i)
                x, y = F(q['x_plus']), F(q['x_minus'])
                values.append((x, y))
                self.assertEqual(abs(x-y), F(q['difference']))
                self.assertEqual((F(q['lag_plus']), F(q['lag_minus'])), (-H if x == H else x, -y))
                self.assertEqual(F(q['error_plus']), raw.distance(x, s.forward.ell))
                self.assertEqual(F(q['error_minus']), raw.distance(-y, s.backward.ell))
            proof.validate(steps, *edges(r), bounds[sample(r)], values)
        self.assertFalse(assignments)
    def test_possible_true_offsets(self):
        found = defaultdict(list)
        for r in rows('offsets'):
            parts = found[point(r)]
            self.assertEqual(int(r['part']), len(parts)+1)
            parts.append(span(r))
        for r in examples():
            _, t = archived()[r['scenario']]
            expected_parts = old.prior.possible_offsets(t.nu, *edges(r), t.direction, t.ell, t.eta)
            self.assertEqual(found.pop(point(r), []), expected_parts)
            self.assertEqual(bool(r['profile']), bool(expected_parts))
        self.assertFalse(found)

    def test_each_use_of_a_witness_and_its_reverse(self):
        pending, usage = {}, defaultdict(list)
        for r in examples():
            if r['profile']:
                _, t = archived()[r['scenario']]
                bits = raw.truth(t, *edges(r))
                for k in COUNTS:
                    pending[point(r), k] = t, edges(r), graph.unpack(bits, k)
        for r in rows('results'):
            t, edges_here, wanted = pending.pop((point(r), r['choice']))
            self.assertEqual(numbers(r), wanted)
            for n, i in zip(wanted, ids(r['witnesses']), strict=True):
                usage[i].append((t, edges_here, n, r['choice']))
        self.assertFalse(pending)
        self.assertEqual(set(usage), set(range(1, len(rows('witnesses'))+1)))
        for r in rows('witnesses'):
            x, y = true_offsets(r)
            keys = set()
            for t, edges_here, n, choice in usage.pop(int(r['id'])):
                keys.add(choice)
                self.assertEqual((int(r['geometry']), *(F(r[k]) for k in ('delta', 'a', 'b', 'lag', 'ell'))),
                                 (n, D, t.a, t.b, t.nu, t.ell))
                errors = raw.distance(x, t.ell), raw.distance(y, t.ell)
                self.assertEqual(errors, (F(r['error_a']), F(r['error_b'])))
                self.assertLessEqual(max(errors), t.eta)
                for lag in (x, y):
                    self.assertEqual(raw.direction(lag, *edges_here), t.direction)
            verify(self, r, keys)
        self.assertFalse(usage)


if __name__ == '__main__':
    unittest.main()
