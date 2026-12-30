"""R434. Re-read the tables from raw linear positions and absolute mark cycles."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import chain, pairwise, product
from typing import NamedTuple
import unittest

from tests import ring_lag_zero_oracle as proof
from tests import test_ring_lag_mismatch_archive as previous
from tests import test_ring_lag_steps_archive as old
from tests.ring_lag_edges_reader import entries
from tests.test_ring_lag_mismatch_archive import POOLS, box, condition, state
from tests.test_ring_lag_steps_archive import (
    COUNTS, D, H, NUMBERS, edges, graph, ids, least, mask, numbers, scope, span, step,
    target, true_offsets, verify,
)

BASE = old.DOCS/'r434'
MODES = ('shared', 'separate', 'tight', 'closed')
paths, raw = proof.old, proof.raw
TERMS = {'m': (1, 0), 'neg_m': (-1, 0), 'p': (2, 0), 'neg_p': (-2, 0),
         'm_plus_p': (1, 2), 'neg_m_minus_p': (-1, -2), 'm_minus_p': (1, -2), 'p_minus_m': (-1, 2)}


class RawPair(NamedTuple):
    step: old.Step
    plus: tuple[F, F]
    minus: tuple[F, F]


@cache
def rows(name):
    return old.table(name, 434)


def group(name, key):
    out = defaultdict(list)
    for r in rows(name):
        out[key(r)].append(r)
    return out


def model(r):
    return r['scenario'], r['mode']


def interval(r):
    return *model(r), int(r['interval'])


def sample(r):
    return *model(r), int(r['sample'])


def point(r):
    return *sample(r), int(r['tile'])


def physical():
    return (r for r in rows('pieces') if r['mode'] in MODES[:2])


@cache
def archived():
    pairs, cases = defaultdict(list), {}
    for r in rows('steps'):
        h = pairs[r['scenario']]
        if int(r['pair']) != len(h)+1:
            raise ValueError('pair index')
        h.append(RawPair(step(r), (F(r['r_plus_lo']), F(r['r_plus_hi'])),
                         (F(r['r_minus_lo']), F(r['r_minus_hi']))))
    for r in rows('cases'):
        name = r['scenario']
        h = tuple(pairs.pop(name, ()))
        if name in cases or len(h) != int(r['pairs']):
            raise ValueError('case inventory')
        cases[name] = h, F(r['kappa']), target(r)
    if pairs:
        raise ValueError('unexpected history')
    return cases


def branches(name, mode):
    history, k, _ = archived()[name]
    return proof.prepare(history, k, mode == 'separate')


@cache
def firsts(name, mode):
    return proof.starts(branches(name, mode), archived()[name][2], mode)


@cache
def limits(name, mode, numbers, link=True):
    first = firsts(name, mode)
    target_limit = min((t for b, t in first.items() if b is not None), default=proof.NEVER)
    out = dict(history=condition(min(first.values(), default=proof.NEVER)), target=condition(target_limit))
    for key in COUNTS:
        hits = (t for bits, t in first.items() if bits is not None
                and not set(numbers).isdisjoint(graph.unpack(bits, key)))
        out[key] = condition(min(hits, default=proof.NEVER)) if link else 'no link'
    return out


def band(r):
    rows = []
    for k, (a, b) in TERMS.items():
        text = r[k]
        if text:
            if not text.startswith('<'):
                raise ValueError('missing inequality')
            strict = not text.startswith('<=')
            rows.append((a, b, F(text[1 if strict else 2:]), strict))
    return tuple(rows)


def accepts(bands, m, p):
    v = {1: m, 2: p, -1: -m, -2: -p, 0: 0}
    return any(all(v[i]+v[j] < t or not s and v[i]+v[j] == t for i, j, t, s in z) for z in bands)


@cache
def tiles(name):
    return tuple(r for r in rows('tiles') if r['scenario'] == name)


@cache
def answer(name, i):
    return raw.truth(archived()[name][2], *map(paths.mid, box(tiles(name)[i-1])))


def first_tile(choices, item):
    return next((i for i, x in choices.items() if x == item), None)


def clip(*spans):
    a, b = max(t[0] for t in spans), min(t[1] for t in spans)
    l, r = (all(raw.inside(t, x) for t in spans) for x in (a, b))
    if a < b or a == b and l and r:
        return a, b, l, r
    return None


@cache
def at_band(obs, k, m, p):
    """A direct interval formula for a single pair when the band is known."""
    s, (a, b), (c, d) = obs
    pos, neg, _ = raw.x_sets(s, (m, p))
    result = []
    for x, y in product(pos, neg):
        u = clip(x, (y[0]-k, y[1]+k, *y[2:]))
        v = clip(y, (x[0]-k, x[1]+k, *x[2:]))
        if not u or not v:
            continue
        z = clip((a-u[1], b-u[0], u[3], u[2]), (c+v[0], d+v[1], *v[2:]),
                 ((a+c-k)/2, (b+d+k)/2, True, True), (-H, H, True, True))
        if z:
            result.append(z)
    return proof.merged(result)


class Inventory(unittest.TestCase):
    def test_frozen_inputs(self):
        for name, digest in (
            ('PLAN.md', 'dbf6b7b7bade8254884f2257b3e39c618d0af1d53441b97671cc009437416301'),
            ('inputs.sha256', '72a9b852d9f3dfe4da428f8d9418e4434dc678bb5aec6567428478f162f4c5ce')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for _, p in manifest})), (1452, 1452))
        for digest, path in manifest:
            self.assertEqual(sha256((old.ROOT/path).read_bytes()).hexdigest(), digest, path)

    def test_all_tables(self):
        expected = dict(scopes=88, unrestricted=301, cases=43, steps=66, windows=197,
            tiles=165, zeros=740, orders=1204, onsets=15136, ranges=318, by_map=21296,
            summary=1012, bands=857, pieces=2231, assignments=1789, offsets=975,
            witnesses=371, results=3348)
        names = {p.stem for p in BASE.glob('*.csv')}
        self.assertEqual({name: len(rows(name)) for name in names}, expected)
        self.assertEqual(sum(expected.values()), 50137)
        for r in chain.from_iterable(rows(name) for name in names):
            self.assertNotIn(None, r)
            self.assertNotIn(None, r.values())

    def test_raw_histories(self):
        windows = defaultdict(list)
        for r in rows('windows'):
            item = windows[r['scenario'], int(r['pair']), r['side']]
            self.assertEqual(len(item)+1, int(r['part']))
            item.append(span(r))
        for name, (history, k, t) in archived().items():
            self.assertTrue(-H <= t.a <= t.b <= H and 0 <= t.nu <= H and 0 <= k <= H)
            self.assertTrue(-H <= t.ell < H and 0 <= t.eta <= H and t.direction in raw.DIRECTIONS)
            for i, (s, plus, minus) in enumerate(history, 1):
                self.assertTrue(plus[0] <= plus[1] and minus[0] <= minus[1] and 0 <= s.lo <= s.hi <= H)
                for a in (s.forward, s.backward):
                    self.assertTrue(-H <= a.ell < H and 0 <= a.eta <= H and a.direction in raw.DIRECTIONS)
                for side, found in zip(('plus', 'minus', 'common'), raw.x_sets(s), strict=True):
                    self.assertEqual(windows.pop((name, i, side), []), list(found))
        self.assertFalse(windows)

    def test_unrestricted_endpoints_and_both_caps(self):
        needed = set(product(previous.archived(), (F(0), H)))
        for r, saved in zip(rows('unrestricted'), previous.rows('summary'), strict=True):
            name, k = r['scenario'], F(r['kappa'])
            needed.discard((name, k))
            h, t = previous.archived()[name]
            for field in ('scenario', 'sample', 'state', 'kappa', *COUNTS):
                self.assertEqual(r[field], saved[field])
            pairs = tuple(RawPair(s, (-H, 2*H), (-2*H, H)) for s in h)
            expected = paths.possible(previous.firsts(name), k)
            before = tuple(q for q in previous.rows('tiles') if q['scenario'] == name)
            for separate in (False, True):
                parts = proof.prepare(pairs, k, separate)
                starts = [proof.onset(parts, box(q)) for q in before]
                self.assertTrue(set(starts) <= {proof.ALWAYS, proof.NEVER})
                self.assertEqual(ids(r['tiles']), [i for i, a in enumerate(starts, 1) if a == proof.ALWAYS])
                self.assertEqual({raw.truth(t, *map(paths.mid, box(before[i-1]))) for i in ids(r['tiles'])},
                                 expected)
        self.assertFalse(needed)

    def test_same_orders_and_signed_products(self):
        previous.Inventory.test_order_identities_and_signed_products(self)

    def test_matching_and_cover_certificates(self):
        previous.Inventory.test_matching_cover_and_map_minimum_certificates(self)

    def test_scopes_and_eligibility(self):
        self.assertEqual(rows('scopes'), previous.rows('scopes'))
        previous.Inventory.test_scopes_and_eligibility(self)

    def test_limits_for_every_geometry_and_scope(self):
        geom = {r['geometry']: r for r in old.rows('geometry')}
        todo = set(product(archived(), MODES, geom))
        for r in rows('orders'):
            n = r['geometry']
            todo.remove((*model(r), n))
            cuts = limits(*model(r), (int(n),))
            for key in ('order_ids', 'known_x', 'signed_orders', 'links', *COUNTS):
                self.assertEqual(r[key], cuts[key] if key in COUNTS else geom[n][key])
        self.assertFalse(todo)
        sites = {r['scope']: r for r in rows('scopes')}
        todo = set(product(archived(), MODES, sites))
        for r in rows('onsets'):
            todo.remove((*model(r), r['scope']))
            site = sites[r['scope']]
            wanted = limits(*model(r), numbers(site), bool(int(site['eligible_orders'])))
            self.assertEqual({k: r[k] for k in wanted}, wanted)
        self.assertFalse(todo)


class Continuum(unittest.TestCase):
    def decision(self, r, bits):
        self.assertEqual(mask(r), raw.decode(bits or 0))
        for key, pool in POOLS.items():
            self.assertEqual(r[key], '' if bits is None else least(pool, bits))

    def test_tiles_against_absolute_marks_and_each_threshold(self):
        self.assertEqual({r['scenario'] for r in rows('tiles')}, set(archived()))
        for name, (_, _, t) in archived().items():
            levels = raw.target_cuts(t) | {x for r in tiles(name) for s in box(r) for x in s[:2]}
            points = list(map(paths.mid, paths.axis(levels)))
            truth = {pt: raw.truth(t, *pt) for pt in product(points, repeat=2)}
            for i, r in enumerate(tiles(name), 1):
                self.assertEqual(int(r['tile']), i)
                m, p = box(r)
                bits, = {truth.pop((x, y)) for x, y in product(points, repeat=2)
                         if raw.inside(m, x) and raw.inside(p, y)}
                self.assertEqual(answer(name, i), bits)
                self.decision(r, bits)
                self.assertEqual(r['feasible'], str(int(bits is not None)))
                for mode in MODES:
                    self.assertEqual(r[mode], condition(proof.onset(branches(name, mode), (m, p), mode)))
            self.assertFalse(truth)

    def test_all_zero_sets_from_raw_marks(self):
        pending = {}
        for name, (_, _, t) in archived().items():
            parts = branches(name, 'shared')
            def add(kind, spans, tile='', n='', k=''):
                for i, s in enumerate(spans, 1):
                    pending[name, kind, str(tile), str(n), k, str(i)] = s

            add('history', proof.ranges(parts))
            for i, r in enumerate(tiles(name), 1):
                add('tile', proof.ranges(parts, box(r)), tile=i)
            cells = [(bits, proof.ranges(parts, b)) for b, bits in paths.absolute_cells(t)
                     if bits is not None]
            add('target', proof.merged(s for _, spans in cells for s in spans))
            for n, k in product(NUMBERS, COUNTS):
                add('match', proof.merged(s for bits, spans in cells if n in graph.unpack(bits, k)
                                          for s in spans), n=n, k=k)
        for r in rows('zeros'):
            key = tuple(r[k] for k in ('scenario', 'kind', 'tile', 'geometry', 'choice', 'part'))
            self.assertEqual(pending.pop(key), span(r))
        self.assertFalse(pending)

    def test_direct_position_formula_at_fixed_edges(self):
        def radius(spans):
            return min((max(proof.ALWAYS, (a, not l), (-b, not r)) for a, b, l, r in spans),
                       default=proof.NEVER)

        points = {name: set(product((F(0), H/2, H), repeat=2)) for name in archived()}
        for r in rows('pieces'):
            points[r['scenario']].add(edges(r))
        for name, tests in points.items():
            h, k, _ = archived()[name]
            for m, p in tests:
                common = ((-H, H, True, True),)
                apart = proof.ALWAYS
                for obs in h:
                    spans = at_band(obs, k, m, p)
                    apart = max(apart, radius(spans))
                    common = proof.merged(s for a, b in product(common, spans) if (s := clip(a, b)))
                pin = paths.pin(m, p)
                joint = branches(name, 'shared')
                self.assertEqual(proof.ranges(joint, pin), common)
                self.assertEqual(proof.onset(joint, pin), radius(common))
                self.assertEqual(proof.onset(branches(name, 'separate'), pin), apart)

    def test_all_radii_and_local_lists(self):
        groups = group('ranges', model)
        for name, mode in product(archived(), MODES):
            parts = branches(name, mode)
            first = firsts(name, mode)
            starts = {i: proof.onset(parts, box(r), mode) for i, r in enumerate(tiles(name), 1)}
            levels = {x for x, _ in (*first.values(), *starts.values()) if x <= H} | {F(0), H}
            ranges = groups.pop((name, mode))
            prior = None
            for i, r in enumerate(ranges, 1):
                self.assertEqual(int(r['interval']), i)
                self.assertNotEqual(r['tiles'], prior)
                prior = r['tiles']
                a, b, left, right = span(r)
                self.assertTrue(0 <= a <= b <= H and (a < b or left and right))
                levels.update((a, b))
            for s in paths.axis(levels):
                rho = paths.mid(s)
                r, = (r for r in ranges if raw.inside(span(r), rho))
                hit = {i: answer(name, i) for i, c in starts.items() if paths.admitted(c, rho)}
                self.assertEqual(ids(r['tiles']), list(hit))
                expected = paths.possible(first, rho)
                self.assertEqual(set(hit.values()), expected)
                self.assertEqual(r['state'], state(expected))
                total = paths.union(expected)
                self.decision(r, total)
                joint = first_tile(hit, total) if total is not None else None
                self.assertEqual(r['joint'], str(joint or ''))
        self.assertFalse(groups)

    def test_by_map_lists_maxima_and_minima(self):
        sites = {r['scope']: r for r in rows('scopes')}
        groups = {(scope(r), numbers(r)): r for r in old.rows('groups')}
        intervals = {interval(r): r for r in rows('ranges') if r['state'] == 'possible'}
        todo = set(product(intervals, sites))
        for r in rows('by_map'):
            key = interval(r)
            todo.remove((key, r['scope']))
            site = sites[r['scope']]
            select = scope(site)
            local = {i: a for i in ids(intervals[key]['tiles']) if (a := answer(key[0], i)) is not None}
            union = paths.union(local.values())
            tags = [groups[select, g] for g in raw.decode(union)]
            self.assertEqual(ids(r['groups']), [int(tag['id']) for tag in tags])
            if not int(site['eligible_orders']):
                self.assertEqual(r['least'], 'no link')
                self.assertTrue(all(q['status'] == 'no link' for q in tags))
                for k in ('orders', 'disjoint', 'attainable', 'full_tiles', 'best_tiles',
                          'joint_lists', 'joint_maxima', 'local_costs'):
                    self.assertEqual(r[k], '')
                continue
            for bits in local.values():
                for g, (_, n, seq) in zip(raw.decode(bits), entries(select, bits), strict=True):
                    rec = groups[select, g]
                    self.assertEqual((rec['order_ids'] or 'none', int(rec['disjoint'])), (seq, n))
            lengths, disjoint, all_ids = zip(*entries(select, union), strict=True)
            lists, counts = {}, {}
            for i, bits in local.items():
                _, counts[i], lists[i] = zip(*entries(select, bits), strict=True)
            maximum = tuple(map(max, zip(*counts.values(), strict=True)))
            self.assertEqual(ids(r['orders']), list(lengths))
            self.assertEqual(ids(r['disjoint']), list(disjoint))
            self.assertEqual(ids(r['attainable']), list(maximum))
            self.assertEqual(ids(r['full_tiles']), [
                next((i for i, v in lists.items() if v[j] == a), 0) for j, a in enumerate(all_ids)])
            self.assertEqual(ids(r['best_tiles']), [
                next(i for i, v in counts.items() if v[j] == a) for j, a in enumerate(maximum)])
            self.assertEqual(r['joint_lists'], str(first_tile(lists, all_ids) or ''))
            self.assertEqual(r['joint_maxima'], str(first_tile(counts, maximum) or ''))
            pool = set(numbers(site))
            costs = sorted({least(pool, a) for a in local.values()})
            self.assertEqual(r['local_costs'].split(), costs)
            self.assertEqual(r['least'], costs[-1])
            self.assertEqual(r['least'], least(pool, union))
        self.assertFalse(todo)

    def test_joint_attainment_from_common_zero_contacts(self):
        supports = group('zeros', lambda r: (r['scenario'], r['kind'], r['geometry'], r['choice']))
        for r in rows('ranges'):
            if r['mode'] != 'shared' or r['state'] != 'possible':
                continue
            name = r['scenario']
            sets = [[span(q) for q in supports[name, 'target', '', '']]]
            sets.extend([span(q) for q in supports[name, 'match', n, k]]
                        for k in COUNTS for n in r[k].split())
            rho = paths.mid(span(r))
            levels = {-rho, rho} | {x for spans in sets for s in spans for x in s[:2] if abs(x) <= rho}
            probes = levels | {(a+b)/2 for a, b in pairwise(sorted(levels))}
            common = any(all(any(raw.inside(s, z) for s in ss) for ss in sets) for z in probes)
            self.assertEqual(common, bool(r['joint']))

    def test_radii_include_every_contact_and_gap(self):
        ranges = group('ranges', lambda r: r['scenario'])
        samples = group('summary', model)
        for name in archived():
            cuts = sorted({F(0), H} | {x for r in ranges[name] for x in span(r)[:2]})
            needed = set(cuts) | {(a+b)/2 for a, b in pairwise(cuts)}
            anchor = None
            for mode in MODES:
                data = samples.pop((name, mode))
                radii = [F(r['rho']) for r in data]
                self.assertEqual(sorted(set(radii)), radii)
                self.assertEqual([int(r['sample']) for r in data], list(range(1, len(data)+1)))
                self.assertTrue(needed <= set(radii))
                if anchor is None:
                    anchor = radii
                self.assertEqual(radii, anchor)
        self.assertFalse(samples)

    def test_entire_edge_regions_and_every_tile_sample(self):
        areas = group('bands', sample)
        pieces = group('pieces', sample)
        intervals = group('ranges', model)
        for r in rows('summary'):
            name, mode = model(r)
            rho = F(r['rho'])
            parts = branches(name, mode)
            zones = areas.pop(sample(r), [])
            self.assertEqual([int(q['band']) for q in zones], list(range(1, int(r['bands'])+1)))
            written = tuple(map(band, zones))
            self.assertTrue(proof.equal(written, proof.edge_sets(parts, mode, rho)), r)
            self.assertTrue(all(not proof.equal((z,), ()) for z in written))
            stage, = (q for q in intervals[name, mode] if raw.inside(span(q), rho))
            for k in ('interval', 'state', 'joint', *COUNTS):
                self.assertEqual(r[k], stage[k])
            found = pieces.pop(sample(r), [])
            self.assertEqual([int(q['tile']) for q in found], ids(stage['tiles']))
            self.assertEqual(len(found), int(r['pieces']))
            self.assertEqual(sum(int(q['feasible']) for q in found), int(r['feasible_pieces']))
            for q in found:
                i = int(q['tile'])
                m, p = edges(q)
                u, v = box(tiles(name)[i-1])
                self.assertTrue(raw.inside(u, m) and raw.inside(v, p))
                self.assertTrue(accepts(written, m, p))
                self.assertTrue(paths.admitted(proof.onset(parts, paths.pin(m, p), mode), rho))
                value = raw.truth(archived()[name][2], m, p)
                self.assertEqual(value, answer(name, i))
                self.assertEqual(q['feasible'], str(int(value is not None)))
                self.assertEqual(bool(q['zero']), mode == 'shared')
                if q['zero']:
                    self.assertTrue(any(raw.inside(s, F(q['zero'])) for s in proof.ranges(parts, paths.pin(m, p))))
        self.assertFalse(areas or pieces)


class Witnesses(unittest.TestCase):
    def test_reconstruct_endpoints_and_steps(self):
        assignments = group('assignments', point)
        radii = {sample(r): F(r['rho']) for r in rows('summary')}
        for r in physical():
            h, k, _ = archived()[r['scenario']]
            steps = []
            for i, (q, s) in enumerate(zip(assignments.pop(point(r), []), h, strict=True), 1):
                self.assertEqual(int(q['pair']), i)
                data = tuple(F(q[j]) for j in ('zero', 'x_plus', 'x_minus', 'r_plus', 'r_minus'))
                x, y = data[1:3]
                self.assertEqual(abs(x-y), F(q['difference']))
                self.assertEqual((F(q['lag_plus']), F(q['lag_minus'])), (-H if x == H else x, -y))
                self.assertEqual(F(q['error_plus']), raw.distance(x, s.step.forward.ell))
                self.assertEqual(F(q['error_minus']), raw.distance(-y, s.step.backward.ell))
                steps.append(data)
            witness = *edges(r), F(r['zero']) if r['zero'] else None, tuple(steps)
            proof.validate(h, k, radii[sample(r)], witness, r['mode'] == 'separate')
        self.assertFalse(assignments)

    def test_possible_true_offsets(self):
        parts = defaultdict(list)
        for r in rows('offsets'):
            item = parts[point(r)]
            self.assertEqual(int(r['part']), len(item)+1)
            item.append(span(r))
        for r in physical():
            t = archived()[r['scenario']][2]
            wanted = old.prior.possible_offsets(t.nu, *edges(r), t.direction, t.ell, t.eta)
            self.assertEqual(parts.pop(point(r), []), wanted)
            self.assertEqual(bool(int(r['feasible'])), bool(wanted))
        self.assertFalse(parts)

    def test_actual_marks_reversal_and_every_reference(self):
        pending, usage = {}, defaultdict(list)
        for r in physical():
            if int(r['feasible']):
                t = archived()[r['scenario']][2]
                bits = raw.truth(t, *edges(r))
                for k in COUNTS:
                    pending[point(r), k] = t, edges(r), graph.unpack(bits, k)
        for r in rows('results'):
            t, at, wanted = pending.pop((point(r), r['choice']))
            self.assertEqual(numbers(r), wanted)
            for n, i in zip(wanted, ids(r['witnesses']), strict=True):
                usage[i].append((t, at, n, r['choice']))
        self.assertFalse(pending)
        self.assertEqual(set(usage), set(range(1, len(rows('witnesses'))+1)))
        for r in rows('witnesses'):
            x, y = true_offsets(r)
            keys = set()
            for t, at, n, choice in usage.pop(int(r['id'])):
                keys.add(choice)
                self.assertEqual((int(r['geometry']), *(F(r[k]) for k in ('delta', 'a', 'b', 'lag', 'ell'))),
                                 (n, D, t.a, t.b, t.nu, t.ell))
                errors = raw.distance(x, t.ell), raw.distance(y, t.ell)
                self.assertEqual(errors, (F(r['error_a']), F(r['error_b'])))
                self.assertLessEqual(max(errors), t.eta)
                for lag in (x, y):
                    self.assertEqual(raw.direction(lag, *at), t.direction)
            verify(self, r, keys)
        self.assertFalse(usage)


if __name__ == '__main__':
    unittest.main()
