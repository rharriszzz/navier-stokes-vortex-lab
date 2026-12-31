"""R435. Read the archived rows independently from positions and absolute marks."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import chain, pairwise, product
import unittest

from tests import ring_lag_sequence_oracle as proof
from tests import ring_lag_sequence_regions as regions
from tests import test_ring_lag_mismatch_archive as previous
from tests import test_ring_lag_steps_archive as old
from tests import test_ring_lag_zero_archive as shared
from tests.ring_lag_edges_reader import entries
from tests.test_ring_lag_mismatch_archive import POOLS, box, condition, state
from tests.test_ring_lag_steps_archive import (
    COUNTS, D, H, edges, graph, ids, least, mask, numbers, scope, span, step,
    target, true_offsets, verify,
)
from tests.test_ring_lag_zero_archive import (
    RawPair, accepts, at_band, band, clip, first_tile, interval, model, point, sample,
)

BASE = old.DOCS/'r435'
MODES = ('ordered', 'tight', 'closed')
paths, raw = proof.paths, proof.raw
TERMS = dict(shared.TERMS, zero=(0, 0))


@cache
def rows(name):
    return old.table(name, 435)


def group(name, key):
    out = defaultdict(list)
    for r in rows(name):
        out[key(r)].append(r)
    return out


def physical():
    return (r for r in rows('pieces') if r['mode'] == 'ordered')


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


@cache
def radius(name):
    item, = (r for r in rows('cases') if r['scenario'] == name)
    return F(item['rho'])


def branches(name):
    history, k, _ = archived()[name]
    return proof.prepare(history, k, radius(name))


@cache
def firsts(name, mode):
    return proof.starts(branches(name), archived()[name][2], mode)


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


@cache
def tiles(name):
    return tuple(r for r in rows('tiles') if r['scenario'] == name)


@cache
def answer(name, i):
    return raw.truth(archived()[name][2], *map(paths.mid, box(tiles(name)[i-1])))


def direct(h, k, r, m, p):
    """First Δ for known edges, using all pairs of interval ends, including distant ones."""
    domain = (-r, r, True, True)
    pairs = (RawPair(q.step, q.plus, q.minus) for q in h)
    options = [tuple(t for s in at_band(q, k, m, p) if (t := clip(s, domain))) for q in pairs]
    first = proof.NEVER
    for choice in product(*options):
        cut = proof.ALWAYS
        for i, (a, _, left, _) in enumerate(choice):
            for j, (_, b, _, right) in enumerate(choice):
                cut = max(cut, paths.limit(a-b, abs(i-j), not (left and right)))
        first = min(first, cut)
    return first if paths.admitted(first, 2*r) else proof.NEVER


def constraints():
    result = defaultdict(list)
    for r in rows('constraints'):
        parts = result[r['scenario']]
        if int(r['component']) == len(parts)+1:
            parts.append([])
        if int(r['component']) != len(parts) or int(r['row']) != len(parts[-1])+1:
            raise ValueError('component or row index')
        rate = F(r['rate'])
        if r['strict'] not in ('1', '0') or rate < 0:
            raise ValueError('invalid inequality')
        parts[-1].append((*TERMS[r['term']], F(r['base']), rate, r['strict'] == '1'))
    return result


class Inventory(unittest.TestCase):
    def test_frozen_inputs(self):
        for name, digest in (
            ('PLAN.md', '139f77d69b58ff8dcfb624b935eb2b9ee423ac747126e7379888f796fe8f8db8'),
            ('inputs.sha256', 'd0f275d06aaaa79c1f3b668e598451575a5e06541442524371e0b99b2d48aa4a')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for _, p in manifest})), (1490, 1490))
        for digest, path in manifest:
            self.assertEqual(sha256((old.ROOT/path).read_bytes()).hexdigest(), digest, path)

    def test_all_tables(self):
        expected = dict(scopes=88, endpoints=253, unrestricted=301, cases=72, steps=155,
            windows=471, constraints=613, tiles=280, orders=1512, onsets=19008, ranges=318,
            by_map=22792, summary=1281, bands=1200, pieces=3174, positions=2264,
            assignments=2217, offsets=1024, witnesses=312, results=3336)
        names = {p.stem for p in BASE.glob('*.csv')}
        self.assertEqual({name: len(rows(name)) for name in names}, expected)
        self.assertEqual(sum(expected.values()), 60671)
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
            self.assertTrue(0 <= radius(name) <= H)
            self.assertTrue(-H <= t.ell < H and 0 <= t.eta <= H and t.direction in raw.DIRECTIONS)
            for i, (s, plus, minus) in enumerate(history, 1):
                self.assertTrue(plus[0] <= plus[1] and minus[0] <= minus[1] and 0 <= s.lo <= s.hi <= H)
                for a in (s.forward, s.backward):
                    self.assertTrue(-H <= a.ell < H and 0 <= a.eta <= H and a.direction in raw.DIRECTIONS)
                for side, found in zip(('plus', 'minus', 'common'), raw.x_sets(s), strict=True):
                    self.assertEqual(windows.pop((name, i, side), []), list(found))
        self.assertFalse(windows)

    def test_old_endpoints(self):
        old_data = shared.archived()
        self.assertEqual({n: archived()[n] for n in old_data}, old_data)
        ranges = {interval(q): q for q in shared.rows('ranges')}
        before = {sample(q): q for q in shared.rows('summary') if q['mode'] in ('shared', 'separate')}
        for r in rows('endpoints'):
            name, i = r['scenario'], int(r['sample'])
            h, k, _ = old_data[name]
            rho = F(r['rho'])
            parts = proof.prepare(h, k, rho)
            for mode, d in (('shared', F(0)), ('separate', 2*rho)):
                row = before.pop((name, mode, i))
                self.assertEqual(F(row['rho']), rho)
                self.assertEqual(r[mode], ranges[interval(row)]['tiles'])
                hit = [j for j, t in enumerate(shared.tiles(name), 1)
                       if paths.admitted(proof.onset(parts, box(t)), d)]
                self.assertEqual(ids(r[mode]), hit)
                self.assertTrue(proof.graph.equal(proof.edge_sets(parts, 'ordered', d),
                    proof.graph.edge_sets(shared.branches(name, mode), mode, rho)))
        self.assertFalse(before)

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
            for rho in (F(0), H):
                parts = proof.prepare(pairs, k, rho)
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
                    self.assertEqual(r[mode], condition(proof.onset(branches(name), (m, p), mode)))
            self.assertFalse(truth)

    def test_all_changes_and_edges_by_vertex_intersection(self):
        written = constraints()
        for name in archived():
            alt = [tuple(p.project()) for p in branches(name)]
            parts = written.pop(name, [])
            self.assertTrue(regions.equal(parts, alt, 2*radius(name)), name)
            for q in parts:
                self.assertFalse(regions.equal((q,), (), 2*radius(name)))
        self.assertFalse(written)

    def test_direct_position_formula_at_fixed_edges(self):
        points = {name: set(product((F(0), H/2, H), repeat=2)) for name in archived()}
        for r in rows('pieces'):
            points[r['scenario']].add(edges(r))
        for name, tests in points.items():
            h, k, _ = archived()[name]
            for m, p in tests:
                self.assertEqual(proof.onset(branches(name), paths.pin(m, p)),
                                 direct(h, k, radius(name), m, p), (name, m, p))

    def test_all_changes_and_local_lists(self):
        groups = group('ranges', model)
        for name, mode in product(archived(), MODES):
            parts = branches(name)
            first = firsts(name, mode)
            starts = {i: proof.onset(parts, box(r), mode) for i, r in enumerate(tiles(name), 1)}
            levels = {x for x, _ in (*first.values(), *starts.values()) if x <= 2*radius(name)}
            ranges = groups.pop((name, mode))
            prior = None
            for i, r in enumerate(ranges, 1):
                self.assertEqual(int(r['interval']), i)
                self.assertNotEqual(r['tiles'], prior)
                prior = r['tiles']
                a, b, left, right = span(r)
                self.assertTrue(0 <= a <= b <= 2*radius(name) and (a < b or left and right))
                levels.update((a, b))
            for d in proof.probes(2*radius(name), levels):
                r, = (r for r in ranges if raw.inside(span(r), d))
                hit = {i: answer(name, i) for i, c in starts.items() if paths.admitted(c, d)}
                self.assertEqual(ids(r['tiles']), list(hit))
                expected = paths.possible(first, d)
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

    def test_changes_include_every_contact_and_gap(self):
        ranges = group('ranges', lambda r: r['scenario'])
        samples = group('summary', model)
        for name in archived():
            cuts = sorted({F(0), 2*radius(name)} | {x for r in ranges[name] for x in span(r)[:2]})
            needed = set(cuts) | {(a+b)/2 for a, b in pairwise(cuts)}
            anchor = None
            for mode in MODES:
                data = samples.pop((name, mode))
                changes = [F(r['change']) for r in data]
                self.assertEqual(sorted(set(changes)), changes)
                self.assertEqual([int(r['sample']) for r in data], list(range(1, len(data)+1)))
                self.assertTrue(needed <= set(changes))
                if anchor is None:
                    anchor = changes
                self.assertEqual(changes, anchor)
        self.assertFalse(samples)

    def test_entire_edge_regions_and_every_tile_sample(self):
        areas = group('bands', sample)
        pieces = group('pieces', sample)
        intervals = group('ranges', model)
        for r in rows('summary'):
            name, mode = model(r)
            delta = F(r['change'])
            parts = branches(name)
            zones = areas.pop(sample(r), [])
            self.assertEqual([int(q['band']) for q in zones], list(range(1, int(r['bands'])+1)))
            written = tuple(map(band, zones))
            self.assertTrue(proof.graph.equal(written, proof.edge_sets(parts, mode, delta)), r)
            self.assertTrue(all(not proof.graph.equal((z,), ()) for z in written))
            stage, = (q for q in intervals[name, mode] if raw.inside(span(q), delta))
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
                self.assertTrue(paths.admitted(proof.onset(parts, paths.pin(m, p), mode), delta))
                value = raw.truth(archived()[name][2], m, p)
                self.assertEqual(value, answer(name, i))
                self.assertEqual(q['feasible'], str(int(value is not None)))
                self.assertEqual(bool(q['max_change']), mode == 'ordered')
        self.assertFalse(areas or pieces)


class Witnesses(unittest.TestCase):
    def test_exact_coordinate_ranges_in_each_tile(self):
        pending = {}
        bounds = {sample(r): F(r['change']) for r in rows('summary')}
        for r in physical():
            name, _, _, tile = point(r)
            h, _, _ = archived()[name]
            b = box(tiles(name)[tile-1])
            sets = proof.sections(branches(name), len(h), bounds[sample(r)], b)
            self.assertIsNotNone(sets)
            for i, spans in enumerate(sets, 1):
                for j, part in enumerate(spans, 1):
                    pending[point(r), i, j] = part
        for r in rows('positions'):
            self.assertEqual(pending.pop((point(r), int(r['pair']), int(r['part']))), span(r))
        self.assertFalse(pending)

    def test_reconstruct_endpoints_and_steps(self):
        assignments = group('assignments', point)
        bounds = {sample(r): F(r['change']) for r in rows('summary')}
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
                self.assertEqual(q['change'], str(data[0]-steps[-1][0]) if steps else '')
                steps.append(data)
            largest = max((abs(a[0]-b[0]) for a, b in pairwise(steps)), default=F(0))
            self.assertEqual(largest, F(r['max_change']))
            proof.validate(h, k, radius(r['scenario']), bounds[sample(r)], *edges(r), steps)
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
