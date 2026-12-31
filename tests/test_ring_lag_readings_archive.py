"""R436. Verify the tables independently from raw positions, signed graphs and marks."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import chain, pairwise, product
import unittest

from tests import ring_lag_readings_oracle as proof
from tests import test_ring_lag_sequence_archive as ordered
from tests import test_ring_lag_mismatch_archive as previous
from tests import test_ring_lag_steps_archive as old
from tests.ring_lag_edges_reader import entries
from tests.test_ring_lag_mismatch_archive import POOLS, box, condition, state
from tests.test_ring_lag_steps_archive import (
    COUNTS, D, H, edges, graph, ids, least, mask, numbers, scope, span, step,
    target, true_offsets, verify,
)
from tests.test_ring_lag_zero_archive import (
    RawPair, accepts, at_band, band, clip, first_tile, interval, model, point, sample,
)

BASE = old.DOCS/'r436'
MODES = ('readings', 'sharp', 'closed', 'intervals')
paths, raw = proof.paths, proof.raw
NEAR = F(1, 10**6)


@cache
def rows(name):
    return old.table(name, 436)


def group(name, key):
    out = defaultdict(list)
    for r in rows(name):
        out[key(r)].append(r)
    return out


def probe(r):
    return r['scenario'], int(r['sample'])


def fit_id(r):
    return *probe(r), r['end']


@cache
def readings(name):
    return tuple(F(r['reading']) if r['reading'] else None
                 for r in rows('steps') if r['scenario'] == name)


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
    return proof.prepare(history, k, radius(name), readings(name))


@cache
def firsts(name, mode):
    return branches(name).starts(archived()[name][2], mode)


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


def direct(h, k, r, c, m, p):
    """First ε at a fixed band, by distance from c to the allowed zero intervals."""
    domain = (-r, r, True, True)
    first = proof.ALWAYS
    for q, value in zip(h, c, strict=True):
        cut = proof.NEVER
        for s in at_band(RawPair(q.step, q.plus, q.minus), k, m, p):
            t = clip(s, domain)
            if not t:
                continue
            a, b, left, right = t
            need = proof.ALWAYS if value is None else max(
                proof.ALWAYS, (a-value, not left), (value-b, not right))
            cut = min(cut, need)
        first = max(first, cut)
    return first


def constraints():
    result = defaultdict(list)
    for r in rows('constraints'):
        parts = result[r['scenario']]
        if int(r['component']) == len(parts)+1:
            parts.append([])
        if int(r['component']) != len(parts) or int(r['row']) != len(parts[-1])+1:
            raise ValueError('component or row index')
        coeffs = tuple(int(r[n]) for n in ('m', 'p', 'error'))
        if r['strict'] not in ('1', '0') or any(abs(k) > 1 for k in coeffs):
            raise ValueError('invalid inequality')
        terms = [i*v for i, v in enumerate(coeffs, 1) if v]
        if not 1 <= len(terms) <= 2:
            raise ValueError('expected one or two terms')
        parts[-1].append((terms[0], (terms+[0])[1], F(r['bound']), r['strict'] == '1'))
    return result


class Inventory(unittest.TestCase):
    def test_frozen_inputs(self):
        for name, digest in (
            ('PLAN.md', '1f22f04d5cc4cc3c16a7eb0e545fed5b01261c2b21112bf7a6679473688af38d'),
            ('inputs.sha256', '3622f93c7e182a366ed4ad92a7073bf577ec27c76f41d0a34f95b49b0dcea54f')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for _, p in manifest})), (1531, 1531))
        for digest, path in manifest:
            self.assertEqual(sha256((old.ROOT/path).read_bytes()).hexdigest(), digest, path)

    def test_all_tables(self):
        expected = dict(scopes=88, cases=98, steps=231, windows=701, endpoints=98,
            constraints=1111, profiles=395, orders=2744, onsets=34496, ranges=668,
            by_map=47168, tiles=396, motion=715, fits=1296, extremes=3532, changes=1151,
            summary=2860, bands=2834, assignments=16870, offsets=7424, witnesses=548,
            results=23628, positions=3788, pieces=6959)
        names = {p.stem for p in BASE.glob('*.csv')}
        self.assertEqual({name: len(rows(name)) for name in names}, expected)
        self.assertEqual(sum(expected.values()), 159799)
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
            self.assertEqual(len(history), len(readings(name)))
            self.assertTrue(all(v is None or abs(v) <= radius(name) for v in readings(name)))
            self.assertTrue(-H <= t.ell < H and 0 <= t.eta <= H and t.direction in raw.DIRECTIONS)
            for i, (s, plus, minus) in enumerate(history, 1):
                self.assertTrue(plus[0] <= plus[1] and minus[0] <= minus[1] and 0 <= s.lo <= s.hi <= H)
                for a in (s.forward, s.backward):
                    self.assertTrue(-H <= a.ell < H and 0 <= a.eta <= H and a.direction in raw.DIRECTIONS)
                for side, found in zip(('plus', 'minus', 'common'), raw.x_sets(s), strict=True):
                    self.assertEqual(windows.pop((name, i, side), []), list(found))
        self.assertFalse(windows)

    def test_ordered_endpoints(self):
        before = ordered.archived()
        self.assertEqual({n: archived()[n] for n in before}, before)
        saved = {r['scenario']: r for r in ordered.rows('ranges') if r['mode'] == 'ordered'}
        ends = {model(r): r for r in rows('ranges')}
        todo = set(archived())
        for r in rows('endpoints'):
            name = r['scenario']
            todo.remove(name)
            h, k, _ = archived()[name]
            rho = radius(name)
            self.assertEqual(r['archived'], str(int(name in before)))
            self.assertEqual(F(r['error']), 2*rho)
            if name in saved:
                self.assertEqual(ordered.radius(name), rho)
                self.assertEqual(readings(name), (0,)*len(h))
                for key in ('state', 'tiles', *COUNTS):
                    self.assertEqual(r[key], saved[name][key])
            actual = branches(name)
            unread = proof.prepare(h, k, rho, (None,)*len(h))
            expected = tuple(proof.ordered.edge_sets(actual.ordered, 'ordered', 2*rho))
            for mode in MODES:
                for key in ('state', 'tiles', *COUNTS):
                    self.assertEqual(r[key], ends[name, mode][key])
                self.assertTrue(proof.graph.equal(actual.bands(2*rho, mode), expected))
                self.assertTrue(proof.graph.equal(unread.bands(F(0), mode), expected))
                self.assertEqual(ids(r['tiles']), [i for i, t in enumerate(tiles(name), 1)
                    if unread.onset(box(t), mode) == proof.ALWAYS])
        self.assertFalse(todo)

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
                    self.assertEqual(r[mode], condition(branches(name).onset((m, p), mode)))
                start = proof.ordered.onset(branches(name).ordered, (m, p))
                self.assertEqual(r['r435_change'], condition(start))
            self.assertFalse(truth)

    def test_entire_band_and_error_region(self):
        written = constraints()
        for name in archived():
            parts = written.pop(name, [])
            self.assertTrue(proof.graph.equal(parts, branches(name).projected()), name)
            for q in parts:
                self.assertFalse(proof.graph.equal((q,), ()))
        self.assertFalse(written)

    def test_direct_position_formula_at_fixed_edges(self):
        points = {name: set(product((F(0), H/2, H), repeat=2)) for name in archived()}
        for r in rows('pieces'):
            points[r['scenario']].add(edges(r))
        for name, tests in points.items():
            h, k, _ = archived()[name]
            for m, p in tests:
                self.assertEqual(branches(name).onset(paths.pin(m, p)),
                                 direct(h, k, radius(name), readings(name), m, p), (name, m, p))

    def test_all_errors_and_local_lists(self):
        groups = group('ranges', model)
        for name, mode in product(archived(), MODES):
            parts = branches(name)
            first = firsts(name, mode)
            starts = {i: parts.onset(box(r), mode) for i, r in enumerate(tiles(name), 1)}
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
            for d in proof.ordered.probes(2*radius(name), levels):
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

    def test_samples_include_every_contact_and_gap(self):
        ranges = group('ranges', lambda r: r['scenario'])
        samples = group('summary', model)
        profiles = group('profiles', lambda r: r['scenario'])
        motion = group('motion', lambda r: r['scenario'])
        for name in archived():
            cuts = sorted({F(0), 2*radius(name)} | {x for r in ranges[name]+profiles[name] for x in span(r)[:2]})
            needed = set(cuts) | {(a+b)/2 for a, b in pairwise(cuts)}
            anchor = [F(r['error']) for r in motion.pop(name)]
            self.assertEqual(len(anchor), len(set(anchor)))
            for mode in MODES:
                data = samples.pop((name, mode))
                errors = [F(r['error']) for r in data]
                self.assertEqual(sorted(set(errors)), errors)
                self.assertEqual([int(r['sample']) for r in data], list(range(1, len(data)+1)))
                self.assertTrue(needed <= set(errors))
                self.assertEqual(errors, anchor)
        self.assertFalse(samples or motion)

    def test_entire_edge_regions_and_every_tile_sample(self):
        areas = group('bands', sample)
        pieces = group('pieces', sample)
        intervals = group('ranges', model)
        for r in rows('summary'):
            name, mode = model(r)
            e = F(r['error'])
            parts = branches(name)
            zones = areas.pop(sample(r), [])
            self.assertEqual([int(q['band']) for q in zones], list(range(1, int(r['bands'])+1)))
            written = tuple(map(band, zones))
            self.assertTrue(proof.graph.equal(written, parts.bands(e, mode)), r)
            self.assertTrue(all(not proof.graph.equal((z,), ()) for z in written))
            stage, = (q for q in intervals[name, mode] if raw.inside(span(q), e))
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
                self.assertTrue(paths.admitted(parts.onset(paths.pin(m, p), mode), e))
                value = raw.truth(archived()[name][2], m, p)
                self.assertEqual(value, answer(name, i))
                self.assertEqual(q['feasible'], str(int(value is not None)))
                cap, closed = parts.peak(e, mode)
                self.assertTrue(F(q['largest']) < cap or closed and F(q['largest']) == cap)
        self.assertFalse(areas or pieces)


@cache
def curves(name, kind):
    out = []
    for r in rows('profiles'):
        if (r['scenario'], r['bound']) == (name, kind):
            if int(r['piece']) != len(out)+1 or r['attained'] not in ('0', '1'):
                raise ValueError('missing piece or contact')
            out.append((span(r), (F(r['base']), int(r['rate']), r['attained'] == '0'),
                        int(r['transition']), int(r['sign'])))
    return tuple(out)


class Motion(unittest.TestCase):
    def test_continuum_of_both_upper_bounds(self):
        count = 0
        for name in archived():
            for key in ('sharp', 'intervals'):
                parts = curves(name, key)
                proof.check_profile(branches(name), parts, key == 'intervals')
                for _, (_, slope, _), _, _ in parts:
                    self.assertIn(slope, (0, 1, 2))
                count += len(parts)
        self.assertEqual(count, len(rows('profiles')))

    def test_extrema_and_all_signed_transitions(self):
        todo = {probe(r): F(r['error']) for r in rows('summary') if r['mode'] == 'readings'}
        changes = group('changes', lambda r: (probe(r), int(r['transition'])))
        for r in rows('motion'):
            n, e = r['scenario'], F(r['error'])
            self.assertEqual(todo.pop(probe(r)), e)
            oracle = branches(n)
            raw_bound, closed = proof._peak(oracle.raw, e)
            self.assertTrue(closed)
            self.assertEqual(raw_bound, F(r['independent']))
            self.assertEqual(r['smallest'], condition(oracle.lower(e)))
            peak = oracle.peak(e)
            if not peak:
                for key in ('largest', 'transition', 'sign', 'attained'):
                    self.assertEqual(r[key], '')
                continue
            self.assertEqual((F(r['largest']), r['attained']), (peak[0], str(int(peak[1]))))
            self.assertLessEqual(peak[0], raw_bound)
            s, = (q for q in curves(n, 'sharp') if raw.inside(q[0], e))
            self.assertEqual(s[2:], (int(r['transition']), int(r['sign'])))
            self.assertEqual((s[1][0]+s[1][1]*e, not s[1][2]), peak)
            for i, sets in enumerate(oracle.changes(e), 1):
                found = changes.pop((probe(r), i))
                self.assertEqual([span(q) for q in found], list(sets))
                self.assertEqual([int(q['part']) for q in found], list(range(1, len(sets)+1)))
        self.assertFalse(todo or changes)

    def test_small_and_large_change_examples(self):
        todo = {(probe(r), end): r for r in rows('motion') if r['largest']
                for end in ('smallest', 'largest')}
        examples = group('extremes', fit_id)
        for fit in rows('fits'):
            n, end = fit['scenario'], fit['end']
            r = todo.pop((probe(fit), end))
            h, k, _ = archived()[n]
            steps = []
            for i, q in enumerate(examples.pop(fit_id(fit), []), 1):
                self.assertEqual(int(q['pair']), i)
                steps.append(tuple(F(q[j]) for j in ('zero', 'x_plus', 'x_minus', 'r_plus', 'r_minus')))
            e = F(r['error'])
            m, p = edges(fit)
            self.assertTrue(0 <= m <= H and 0 <= p <= H)
            value, missed = proof.validate(h, k, radius(n), readings(n), e, (m, p, None, steps))
            self.assertFalse(missed)
            self.assertEqual(value, F(fit['largest']))
            if end == 'smallest':
                a, strict = branches(n).lower(e)
                self.assertTrue(a < value < a+NEAR if strict else a == value)
            else:
                b, included = branches(n).peak(e)
                self.assertTrue(value == b if included else b-NEAR < value < b)
                j, sign = int(r['transition']), int(r['sign'])
                if j:
                    v = sign*(steps[j][0]-steps[j-1][0])
                    self.assertTrue(v == b if included else b-NEAR < v < b)
                else:
                    self.assertTrue(len(h) < 2 and value == sign == 0)
        self.assertFalse(todo or examples)


class Witnesses(unittest.TestCase):
    def test_exact_coordinate_ranges_in_each_tile(self):
        pending = {}
        bounds = {sample(r): F(r['error']) for r in rows('summary')}
        for r in rows('pieces'):
            name, mode, _, tile = point(r)
            if mode != 'readings':
                continue
            b = box(tiles(name)[tile-1])
            sets = branches(name).sections(bounds[sample(r)], b)
            self.assertIsNotNone(sets)
            for i, spans in enumerate(sets, 1):
                for j, part in enumerate(spans, 1):
                    pending[point(r), i, j] = part
        for r in rows('positions'):
            self.assertEqual(pending.pop((point(r), int(r['pair']), int(r['part']))), span(r))
        self.assertFalse(pending)

    def test_reconstruct_endpoints_and_steps(self):
        assignments = group('assignments', point)
        bounds = {sample(r): F(r['error']) for r in rows('summary')}
        for r in rows('pieces'):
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
                c = readings(r['scenario'])[i-1]
                self.assertEqual(q['reading_error'], '' if c is None else str(abs(data[0]-c)))
                steps.append(data)
            name, mode = model(r)
            value, missed = proof.validate(h, k, radius(name), readings(name), bounds[sample(r)],
                                            (*edges(r), None, steps), keep=mode == 'readings')
            self.assertEqual(value, F(r['largest']))
            self.assertEqual(missed, ids(r['missed']))
        self.assertFalse(assignments)

    def test_possible_true_offsets(self):
        parts = defaultdict(list)
        for r in rows('offsets'):
            item = parts[point(r)]
            self.assertEqual(int(r['part']), len(item)+1)
            item.append(span(r))
        for r in rows('pieces'):
            t = archived()[r['scenario']][2]
            wanted = old.prior.possible_offsets(t.nu, *edges(r), t.direction, t.ell, t.eta)
            self.assertEqual(parts.pop(point(r), []), wanted)
            self.assertEqual(bool(int(r['feasible'])), bool(wanted))
        self.assertFalse(parts)

    def test_actual_marks_reversal_and_every_reference(self):
        pending, usage = {}, defaultdict(list)
        for r in rows('pieces'):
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
