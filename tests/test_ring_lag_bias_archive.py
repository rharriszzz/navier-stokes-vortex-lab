"""R437. Verify the tables independently from raw positions, signed graphs and marks."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import chain, pairwise, product
import unittest

from tests import ring_lag_bias_oracle as proof
from tests import test_ring_lag_readings_archive as prior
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

BASE = old.DOCS/'r437'
MODES = proof.MODES
paths, raw = proof.paths, proof.raw
NEAR = F(1, 10**6)


@cache
def rows(name):
    return old.table(name, 437)


def group(name, key):
    out = defaultdict(list)
    for r in rows(name):
        out[key(r)].append(r)
    return out


def fit_id(r):
    return *sample(r), r['end']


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


@cache
def epsilon(name):
    item, = (r for r in rows('cases') if r['scenario'] == name)
    return F(item['epsilon'])


@cache
def source(name):
    item, = (r for r in rows('cases') if r['scenario'] == name)
    return item['source']


@cache
def branches(name, mode):
    history, k, _ = archived()[name]
    return proof.prepare(history, k, radius(name), readings(name), epsilon(name), mode)


@cache
def firsts(name, mode):
    return branches(name, mode).starts(archived()[name][2])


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


def direct(h, k, r, c, e, mode, m, p):
    """At a fixed band intersect unions of possible u directly from raw intervals."""
    domain = (-r, r, True, True)
    all_u = ((-2*r, 2*r, True, True),)
    current = all_u
    first = proof.ALWAYS
    for q, value in zip(h, c, strict=True):
        possible = at_band(RawPair(q.step, q.plus, q.minus), k, m, p)
        zs = [t for s in possible if (t := clip(s, domain))]
        if not zs:
            return proof.NEVER
        if value is None:
            continue
        wide = [(a-value-e, b-value+e, left, right) for a, b, left, right in zs]
        base = all_u if mode == 'separate' else current
        current = proof.graph.merged(t for u, v in product(base, wide) if (t := clip(u, v)))
        if not current:
            return proof.NEVER
        first = max(first, min(max((a, not left), (-b, not right))
                               for a, b, left, right in current))
    return first


def constraints(table='constraints'):
    result = defaultdict(list)
    for r in rows(table):
        parts = result[r['scenario'] if table == 'joint' else model(r)]
        if int(r['component']) == len(parts)+1:
            parts.append([])
        if int(r['component']) != len(parts) or int(r['row']) != len(parts[-1])+1:
            raise ValueError('component or row index')
        coeffs = tuple(int(r[n]) for n in ('m', 'p', 'u' if table == 'joint' else 'beta'))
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
            ('PLAN.md', '05f7f50ae117790007a7fb39a7c3f29ed2d729e172e4901239d6b32c0e441155'),
            ('inputs.sha256', 'c018d688fcba0fd977a9083dad601b4a2db67f51771ad7076709f558da00f95f')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for _, p in manifest})), (1575, 1575))
        for digest, path in manifest:
            self.assertEqual(sha256((old.ROOT/path).read_bytes()).hexdigest(), digest, path)

    def test_all_tables(self):
        expected = dict(scopes=88, cases=267, steps=646, windows=1978, constraints=6253,
            joint=3467, profiles=850, orders=3738, onsets=46992, ranges=861, by_map=63008,
            tiles=1088, comparison=1873, motion=4352, fits=7836, extremes=20962, changes=6853,
            corrections=6361, summary=4352, bands=4290, assignments=22705, offsets=10019,
            witnesses=771, results=32108, pieces=9498, positions=23057)
        names = {p.stem for p in BASE.glob('*.csv')}
        self.assertEqual({name: len(rows(name)) for name in names}, expected)
        self.assertEqual(sum(expected.values()), 284273)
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

    def test_fixed_readings_and_allowances(self):
        extra = {'A-middle', 'B-middle', 'B-shared', 'B-shared-line', 'four-counts',
                 'B-open-limit', 'B-open-reverse', 'displaced-band', 'A-isolated',
                 'B-isolated', 'B-singleton', 'full-change-swap'}
        pending = set()
        for base in prior.archived():
            r = prior.radius(base)
            errors = {F(0), F('.01')} if r else {F(0)}
            if base in extra:
                errors.update(map(F, ('.005', '.015', '.02', '.03', '1e-18', 2*r)))
            pending.update((base, e) for e in errors)
        for name, data in archived().items():
            base, e = source(name), epsilon(name)
            pending.remove((base, e))
            self.assertEqual(name, base+('@'+str(e) if e else ''))
            self.assertTrue(0 <= e <= 2*radius(name))
            self.assertEqual(data, prior.archived()[base])
            self.assertEqual((radius(name), readings(name)), (prior.radius(base), prior.readings(base)))
        self.assertFalse(pending)

    def test_beta_zero_and_separate_reduction(self):
        for name in archived():
            e, limit = epsilon(name), 2*radius(name)
            a, d = (branches(name, mode) for mode in MODES)
            old = prior.branches(source(name))
            for t in [proof.SQUARE, *map(box, tiles(name))]:
                v, s = old.onset(t)
                wanted = (proof.NEVER if (v, s) == proof.NEVER else
                          max(proof.ALWAYS, (v-e, s)))
                self.assertEqual(d.onset(t), wanted)
                self.assertGreaterEqual(a.onset(t), wanted)
                self.assertEqual(a.onset(t) == proof.ALWAYS, wanted == proof.ALWAYS)
            for b in (F(0), limit-e, limit):
                effective = min(limit, e+b)
                self.assertTrue(proof.graph.equal(d.bands(b), old.bands(effective)))
                self.assertEqual(d.changes(b), old.changes(effective))
                self.assertEqual(d.peak(b), old.peak(effective))
                if not b or e == limit or sum(v is not None for v in readings(name)) <= 1:
                    self.assertTrue(proof.graph.equal(a.bands(b), d.bands(b)))
                    self.assertEqual(a.sections(b), d.sections(b))
                    self.assertEqual(a.changes(b), d.changes(b))
                    self.assertEqual(a.lower(b), d.lower(b))
            self.assertTrue(proof.graph.equal(a.bands(limit-e), a.bands(limit)))
            self.assertEqual(a.sections(limit-e), a.sections(limit))
            self.assertEqual(a.changes(limit-e), a.changes(limit))
            self.assertEqual(a.lower(limit-e), a.lower(limit))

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
                    self.assertEqual(r[mode], condition(branches(name, mode).onset((m, p))))
                start = prior.branches(source(name)).onset((m, p))
                self.assertEqual(r['r436_error'], condition(start))
            self.assertFalse(truth)

    def test_entire_band_and_beta_region(self):
        written = constraints()
        for key in product(archived(), MODES):
            parts = written.pop(key, [])
            self.assertTrue(proof.graph.equal(parts, branches(*key).projected()), key)
            for q in parts:
                self.assertFalse(proof.graph.equal((q,), ()))
        self.assertFalse(written)

    def test_entire_band_and_common_correction_region(self):
        written = constraints('joint')
        for name in archived():
            parts = written.pop(name, [])
            self.assertTrue(proof.graph.equal(parts, branches(name, 'shared').joint()), name)
            for q in parts:
                self.assertFalse(proof.graph.equal((q,), ()))
        self.assertFalse(written)

    def test_direct_position_formula_at_fixed_edges(self):
        points = {name: set(product((F(0), H/2, H), repeat=2)) for name in archived()}
        for r in rows('pieces'):
            points[r['scenario']].add(edges(r))
        for name, tests in points.items():
            h, k, _ = archived()[name]
            for mode, (m, p) in product(MODES, tests):
                self.assertEqual(branches(name, mode).onset(paths.pin(m, p)),
                                 direct(h, k, radius(name), readings(name), epsilon(name), mode, m, p),
                                 (name, mode, m, p))

    def test_all_bounds_and_local_lists(self):
        groups = group('ranges', model)
        for name, mode in product(archived(), MODES):
            parts = branches(name, mode)
            first = firsts(name, mode)
            starts = {i: parts.onset(box(r)) for i, r in enumerate(tiles(name), 1)}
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
            for d in proof.prior.ordered.probes(2*radius(name), levels):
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

    def test_comparison_cells_and_all_contacts(self):
        by_name = group('comparison', lambda r: r['scenario'])
        ranges = group('ranges', model)
        samples = group('summary', model)
        for name in archived():
            cells = by_name.pop(name)
            ends = {F(0), 2*radius(name), 2*radius(name)-epsilon(name)}
            for mode in MODES:
                ends.update(x for r in ranges[name, mode] for x in span(r)[:2])
                ends.update(x for q in curves(name, mode) for x in q[0][:2])
            for (s, (a, v, _), *_), (t, (c, w, _), *_) in product(*(curves(name, x) for x in MODES)):
                if v != w:
                    b = (c-a)/(v-w)
                    if raw.inside(s, b) and raw.inside(t, b):
                        ends.add(b)
            pieces = [(x, x, True, True) for x in ends]
            pieces.extend((a, b, False, False) for a, b in pairwise(sorted(ends)))
            self.assertEqual([span(r) for r in cells], sorted(pieces))
            for i, r in enumerate(cells, 1):
                self.assertEqual(int(r['cell']), i)
                b = paths.mid(span(r))
                stages = []
                for mode in MODES:
                    stage, = (q for q in ranges[name, mode] if raw.inside(span(q), b))
                    stages.append(stage)
                    for key in ('interval', *POOLS):
                        self.assertEqual(r[mode+'_'+key], stage[key])
                    j = [str(j) for j, q in enumerate(curves(name, mode), 1) if raw.inside(q[0], b)]
                    self.assertEqual(j, [r[mode+'_profile']] if r[mode+'_profile'] else [])
                a, d = (branches(name, x).peak(b) for x in MODES)
                if a:
                    self.assertTrue(d and a <= d)
                kind = ('neither' if not d else 'only separate' if not a else 'same' if a == d
                        else 'contact' if a[0] == d[0] else 'larger')
                self.assertEqual(r['motion'], kind)
                left, right = (set(ids(g['tiles'])) for g in stages)
                self.assertTrue(left <= right)
                self.assertEqual(ids(r['added_tiles']), sorted(right-left))
                union = [paths.union(answer(name, j) for j in idx) for idx in (left, right)]
                self.assertEqual(r['same_union'], str(int(union[0] == union[1])))
            needed = {paths.mid(s) for s in pieces}
            probes = []
            for mode in MODES:
                data = samples.pop((name, mode))
                values = [F(r['beta']) for r in data]
                self.assertEqual(sorted(set(values)), values)
                self.assertEqual([int(r['sample']) for r in data], list(range(1, len(data)+1)))
                self.assertTrue(needed <= set(values))
                probes.append(values)
            self.assertEqual(*probes)
        self.assertFalse(samples or by_name)

    def test_entire_edge_regions_and_every_tile_sample(self):
        areas = group('bands', sample)
        pieces = group('pieces', sample)
        intervals = group('ranges', model)
        for r in rows('summary'):
            name, mode = model(r)
            e = F(r['beta'])
            parts = branches(name, mode)
            zones = areas.pop(sample(r), [])
            self.assertEqual([int(q['band']) for q in zones], list(range(1, int(r['bands'])+1)))
            written = tuple(map(band, zones))
            self.assertTrue(proof.graph.equal(written, parts.bands(e)), r)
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
                self.assertTrue(paths.admitted(parts.onset(paths.pin(m, p)), e))
                value = raw.truth(archived()[name][2], m, p)
                self.assertEqual(value, answer(name, i))
                self.assertEqual(q['feasible'], str(int(value is not None)))
                cap, closed = parts.peak(e)
                self.assertTrue(F(q['largest']) < cap or closed and F(q['largest']) == cap)
        self.assertFalse(areas or pieces)


@cache
def curves(name, kind):
    out = []
    for r in rows('profiles'):
        if (r['scenario'], r['mode']) == (name, kind):
            if int(r['piece']) != len(out)+1 or r['attained'] not in ('0', '1'):
                raise ValueError('missing piece or contact')
            out.append((span(r), (F(r['base']), int(r['rate']), r['attained'] == '0'),
                        int(r['transition']), int(r['sign'])))
    return tuple(out)


def validate_path(test, fit, records, b, detailed=False):
    name, mode = model(fit)
    h, k, _ = archived()[name]
    m, p = edges(fit)
    u = F(fit['u']) if fit['u'] else None
    steps, shifts = [], []
    for i, (q, s, c) in enumerate(zip(records, h, readings(name), strict=True), 1):
        test.assertEqual(int(q['pair']), i)
        data = tuple(F(q[j]) for j in ('zero', 'x_plus', 'x_minus', 'r_plus', 'r_minus'))
        x, y = data[1:3]
        if detailed:
            test.assertEqual(abs(x-y), F(q['difference']))
            test.assertEqual((F(q['lag_plus']), F(q['lag_minus'])), (-H if x == H else x, -y))
            test.assertEqual(F(q['error_plus']), raw.distance(x, s.step.forward.ell))
            test.assertEqual(F(q['error_minus']), raw.distance(-y, s.step.backward.ell))
        test.assertEqual(q['change'], str(data[0]-steps[-1][0]) if steps else '')
        v = F(q['correction']) if q['correction'] else None
        test.assertEqual(q['residual'], '' if c is None else str(data[0]-c-v))
        steps.append(data)
        shifts.append(v)
    value, spread, need, common = proof.validate(h, k, radius(name), readings(name),
                                                 epsilon(name), b, mode, (m, p, u, steps, shifts))
    test.assertEqual((value, spread, need), tuple(F(fit[key]) for key in
                                                 ('largest', 'spread', 'need_separate')))
    test.assertEqual(fit['need_shared'], '' if common is None else str(common))
    test.assertLessEqual(need, b)
    if mode == 'shared':
        test.assertEqual(common, need)
        test.assertTrue(any(raw.inside(s, u) for s in
                            branches(name, mode).offsets(b, paths.pin(m, p))))
    return value, steps


class Motion(unittest.TestCase):
    def test_continuum_of_both_upper_bounds(self):
        count = 0
        for name, mode in product(archived(), MODES):
            parts = curves(name, mode)
            proof.check_profile(branches(name, mode), parts)
            for _, (_, slope, _), _, _ in parts:
                self.assertIn(slope, (0, 1, 2))
            count += len(parts)
        self.assertEqual(count, len(rows('profiles')))

    def test_extrema_and_all_signed_transitions(self):
        todo = {sample(r): F(r['beta']) for r in rows('summary')}
        changes = group('changes', lambda r: (sample(r), int(r['transition'])))
        for r in rows('motion'):
            n, e = r['scenario'], F(r['beta'])
            self.assertEqual(todo.pop(sample(r)), e)
            oracle = branches(*model(r))
            self.assertEqual(r['smallest'], condition(oracle.lower(e)))
            peak = oracle.peak(e)
            if not peak:
                for key in ('largest', 'transition', 'sign', 'attained'):
                    self.assertEqual(r[key], '')
                continue
            self.assertEqual((F(r['largest']), r['attained']), (peak[0], str(int(peak[1]))))
            self.assertLessEqual(peak[0], 2*radius(n))
            s, = (q for q in curves(*model(r)) if raw.inside(q[0], e))
            self.assertEqual(s[2:], (int(r['transition']), int(r['sign'])))
            self.assertEqual((s[1][0]+s[1][1]*e, not s[1][2]), peak)
            for i, sets in enumerate(oracle.changes(e), 1):
                found = changes.pop((sample(r), i))
                self.assertEqual([span(q) for q in found], list(sets))
                self.assertEqual([int(q['part']) for q in found], list(range(1, len(sets)+1)))
        self.assertFalse(todo or changes)

    def test_small_and_large_change_examples(self):
        todo = {(sample(r), end): r for r in rows('motion') if r['largest']
                for end in ('smallest', 'largest')}
        examples = group('extremes', fit_id)
        for fit in rows('fits'):
            n, end = fit['scenario'], fit['end']
            r = todo.pop((sample(fit), end))
            e = F(r['beta'])
            value, steps = validate_path(self, fit, examples.pop(fit_id(fit), []), e)
            oracle = branches(*model(fit))
            if end == 'smallest':
                a, strict = oracle.lower(e)
                self.assertTrue(a < value < a+NEAR if strict else a == value)
            else:
                b, included = oracle.peak(e)
                self.assertTrue(value == b if included else b-NEAR < value < b)
                j, sign = int(r['transition']), int(r['sign'])
                if j:
                    v = sign*(steps[j][0]-steps[j-1][0])
                    self.assertTrue(v == b if included else b-NEAR < v < b)
                else:
                    self.assertTrue(len(steps) < 2 and value == sign == 0)
        self.assertFalse(todo or examples)


class Witnesses(unittest.TestCase):
    def test_common_correction_before_and_after_the_target(self):
        found = group('corrections', point)
        for r in rows('summary'):
            if r['mode'] == 'separate':
                continue
            name, _, _ = sample(r)
            oracle = branches(name, 'shared')
            b = F(r['beta'])
            for i, rect in enumerate((proof.SQUARE, *map(box, tiles(name)))):
                got = found.pop((*sample(r), i), [])
                self.assertEqual(tuple(span(q) for q in got), oracle.offsets(b, rect))
                self.assertEqual([int(q['part']) for q in got], list(range(1, len(got)+1)))
        self.assertFalse(found)

    def test_exact_coordinate_ranges_in_each_tile(self):
        pending = {}
        bounds = {sample(r): F(r['beta']) for r in rows('summary')}
        for r in rows('pieces'):
            name, mode, _, tile = point(r)
            b = box(tiles(name)[tile-1])
            sets = branches(name, mode).sections(bounds[sample(r)], b)
            self.assertIsNotNone(sets)
            for i, spans in enumerate(sets, 1):
                for j, part in enumerate(spans, 1):
                    pending[point(r), i, j] = part
        for r in rows('positions'):
            self.assertEqual(pending.pop((point(r), int(r['pair']), int(r['part']))), span(r))
        self.assertFalse(pending)

    def test_reconstruct_endpoints_and_steps(self):
        assignments = group('assignments', point)
        bounds = {sample(r): F(r['beta']) for r in rows('summary')}
        for r in rows('pieces'):
            validate_path(self, r, assignments.pop(point(r), []), bounds[sample(r)], detailed=True)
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
