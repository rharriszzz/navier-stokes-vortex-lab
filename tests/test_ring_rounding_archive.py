"""R406 independent checks from the earlier signed records and a sweep of phase.

Only the standard library and independent archive readers. No production
ruler, elimination, projection, or rounding code enters the calculation.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, pairwise, product
from math import gcd
import unittest

from tests.test_ring_coexist_archive import CASES, SITES, tag
from tests.test_ring_contact_archive import MODES, ORDERS, ends, lookup, products
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_order_archive import PROBLEMS, ids, records
from tests.test_ring_reuse_archive import ordered, path
from tests.test_ring_separation_archive import D, R, classes, coordinates, rebuild


ROOTS = (R, R+1)
START, HALF, STOP = F(1, 4), F(1, 2), F(2)
ANY = ('all', '')
ENDPOINTS = ('first_a', 'second_a', 'first_b', 'second_b')


@cache
def data(name, stage=406):
    return table(name, stage)


def length(r, name, root):
    x, z, d = (r[name+s] for s in ('_x', '_z', '_den'))
    return F(int(x)*D+int(z)*root, int(d)*D) if d else None


def marks(r):
    return tuple(ids(r['marks']))


def positions(root):
    # Obtain the five shifts from the actual paired readings.
    return tuple(F(D*x+root*z, 2*D) for i in range(5)
                 for x, z in [coordinates()[SITES[0], str(i)][2:]])


def raw(q, delta, phase):
    return tuple((x-phase+delta/2)//delta for x in q)


def normalized(v):
    return tuple(t-v[0] for t in v)


def walls(q):
    # For ¼ ≤ δ ≤ 2 and 0 ≤ φ ≤ δ the floor argument stays in (-4,4).
    # Add the two sides of the phase strip to the lines φ = a + bδ.
    lines = [(F(0), F(0)), (F(0), F(1))]
    lines.extend((x, HALF-n) for x in q for n in range(-4, 5))
    return lines


def events(lines):
    """Crossings of the raw floor boundaries, including the phase cut."""
    cuts, sides = defaultdict(set), []
    for i, j in combinations(range(len(lines)), 2):
        (a, b), (c, d) = lines[i], lines[j]
        if b == d:
            continue
        delta = (a-c)/(d-b)
        y = a+b*delta
        # Check the side of every edge even for rejected crossings.
        signs = tuple((v > 0)-(v < 0) for v in (delta-START, STOP-delta, y, delta-y))
        sides.append(signs)
        if min(signs) >= 0:
            cuts[delta].add((i, j))
    for d in (START, HALF, STOP):
        cuts.setdefault(d, set())
    return sorted(cuts.items()), sides


def probes(values):
    """Check every boundary and one interior point of every open interval."""
    for a, b in pairwise(values):
        yield a
        yield (a+b)/2
    yield values[-1]


def level(lines, d):
    knots = defaultdict(list)
    for i, (a, b) in enumerate(lines):
        x = a+b*d
        if 0 <= x <= d:
            knots[x].append(i)
    return sorted(knots.items())


@cache
def inventory():
    return {int(b['band']): b for b in data('bands')}


@cache
def phase_rows(n):
    return [r for r in data('phases') if int(r['band']) == n]


def on_band(r, d, root):
    hi = length(r, 'hi', root)
    return length(r, 'lo', root) < d and (hi is None or d < hi)


def covers(r, d, root):
    lo, hi = length(r, 'lo', root), length(r, 'hi', root)
    return lo == hi == d if r['kind'] == 'point' else lo < d < hi


def arc(row, q, m, d):
    i, j = ids(row['lower_by'])[0], ids(row['upper_by'])[0]
    return q[i]-(m[i]+HALF)*d, q[j]-(m[j]-HALF)*d


def contains(lo, hi, d, phi):
    return lo < phi <= hi or lo < phi-d <= hi


class Source(unittest.TestCase):
    def test_plan_and_every_input(self):
        folder = DOCS/'r406'
        for name, digest in [('PLAN.md', '0a354e0456bd32dba37d6343ebe9ce90fba31f2dffa8ecf38664d5811b2196af'),
                             ('inputs.sha256', '6dd3c8ff0310e2791f0684e446a13f4e4fe4d4bbb7d8016c68d74b424bf244d8')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        lines = [l.split() for l in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(lines), len({path for h, path in lines})), (742, 742))
        for digest, path in lines:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)

    def test_displacements_on_every_map(self):
        self.assertTrue(R**2 < 3*D**2 < (R+1)**2)
        self.assertEqual(len(coordinates()), 250)
        for root in ROOTS:
            q = positions(root)
            self.assertEqual(q, (0, -HALF, HALF, F(-root, 2*D), F(root, 2*D)))
            for (_, t), (x, z, w, v) in coordinates().items():
                f, b = divmod(int(t), 5)
                self.assertEqual((q[f], q[b]), (F(D*x+root*z, 2*D), F(D*w+root*v, 2*D)))
            self.assertEqual(raw(q, STOP, 0), (0,)*5)

    def test_every_exact_and_displayed_value(self):
        for name in ('bands', 'phases', 'geometry', 'summary', 'ties', 'half', 'wide'):
            for r in data(name):
                for prefix in (k[:-4] for k in r if k.endswith('_den')):
                    x, z, d, text = (r[prefix+t] for t in ('_x', '_z', '_den', '_um'))
                    if not d:
                        self.assertFalse(x or z or text)
                        continue
                    self.assertGreater(int(d), 0)
                    self.assertEqual(gcd(int(x), int(z), int(d)), 1)
                    self.assertRegex(text, r'^-?\d+\.\d{9}$')
                    for root in ROOTS:
                        n = length(r, prefix, root)*10**9+HALF
                        self.assertEqual(F(text)*10**9, n//1)

    def test_groups_and_signed_circulation_products(self):
        groups = defaultdict(list)
        for n, r in enumerate(data('orders', 405), 1):
            self.assertEqual(int(r['number']), n)
            groups[tag(r)].append(r)
        self.assertEqual(set(groups), set(CASES))
        for case in CASES:
            signs = (1, -1) if case[0] == 'pairs' else (1,)
            todo = set(product(*classes(case), signs))
            signed = rebuild(case)[1]  # exact ranges over all common numerical terms
            assignments = dict(products(case, 'combined'))
            for r in groups[case]:
                i, j, s = ordered(r)
                todo.remove((i, j, s))
                allowed = signed.get((i, j)) == s
                self.assertEqual(r['circulation_link'], str(lookup(case)[i, j]) if allowed else '')
                if allowed:
                    matches = ['/'.join(pair) for pair, f in assignments.items()
                               if f[i] == tuple(s*x for x in f[j])]
                    self.assertTrue(matches)
                    self.assertEqual(r['products'].split(), matches)
                else:
                    self.assertEqual(r['products'], '')
            self.assertFalse(todo)
        for p, groups_expected, links in [
                ('pairs', dict(alert=146, accurate=1023, other=1831), 377),
                ('original', dict(alert=100, accurate=138, unchanged=10, open=2), 49)]:
            self.assertEqual(Counter(r['group'] for r in records(p).values()), groups_expected)
            self.assertEqual(sum(len(rebuild(c)[1]) for c in CASES if c[0] == p), links)
        self.assertEqual({i for i, r in records('original').items() if r['group'] == 'open'}, {7, 19})


class PhaseSweep(unittest.TestCase):
    def test_raw_boundaries_and_both_sides(self):
        # Bin assignments, including wall ties, must agree at both rational
        # bounds of √3. Between events the same affine lines stay in order.
        visits = []
        for root in ROOTS:
            q = positions(root)
            lines = walls(q)
            crossings, sides = events(lines)
            cuts = [x for x, _ in crossings]
            trace = []
            for d in probes(cuts):
                levels = level(lines, d)
                knots = [x for x, _ in levels]
                self.assertEqual((knots[0], knots[-1]), (0, d))
                active = {}
                for n, b in inventory().items():
                    parts = [r for r in phase_rows(n) if covers(r, d, root)]
                    self.assertEqual(len(parts), int(on_band(b, d, root)))
                    if parts:
                        bounds = arc(parts[0], q, marks(b), d)
                        self.assertTrue(-d/2 <= bounds[0] < bounds[1] <= d/2)
                        active[n] = bounds
                self.assertEqual(sum(h-l for l, h in active.values()), d)
                signature = []
                for phi in probes(knots):
                    if phi == d:
                        continue
                    v = raw(q, d, phi)
                    self.assertTrue(-4 <= min(v) <= max(v) <= 3)
                    for mark, x in zip(v, q, strict=True):
                        self.assertTrue(2*abs(phi+d*mark-x) <= d)
                        # Strict against the higher neighbor, weak against the lower.
                        self.assertLess(abs(phi+d*mark-x), abs(phi+d*(mark+1)-x))
                        self.assertLessEqual(abs(phi+d*mark-x), abs(phi+d*(mark-1)-x))
                    n, = [k for k, (l, h) in active.items() if contains(l, h, d, phi)]
                    self.assertEqual(marks(inventory()[n]), normalized(v))
                    signature.append((n, v))
                trace.append(([indices for _, indices in levels], signature))
            visits.append((sides, [pairs for _, pairs in crossings], trace))
        self.assertEqual(*visits)

    def test_exact_arcs_throughout_the_open_intervals(self):
        # Verify the entire proposed phase partition, including changes of
        # active line that would be invisible at a single sample.
        self.assertEqual({int(r['band']) for r in data('phases')}, set(inventory()))
        for root in ROOTS:
            q = positions(root)
            for n, b in inventory().items():
                m = marks(b)
                parts = phase_rows(n)
                lo, hi = length(b, 'lo', root), length(b, 'hi', root)
                start = max(START, lo)
                stop = min(STOP, hi) if hi is not None else STOP
                self.assertLess(start, stop)
                current, point = start, lo < start
                for r in parts:
                    a, c = length(r, 'lo', root), length(r, 'hi', root)
                    self.assertEqual(a, current)
                    self.assertEqual(r['kind'], 'point' if point else 'open')
                    if point:
                        self.assertEqual(a, c)
                    else:
                        self.assertLess(a, c)
                    current, point = c, not point
                    # A straight line winning at both ends wins throughout.
                    for d in {a, (a+c)/2, c}:
                        lower, upper = arc(r, q, m, d)
                        low = [x-(k+HALF)*d for x, k in zip(q, m, strict=True)]
                        high = [x-(k-HALF)*d for x, k in zip(q, m, strict=True)]
                        self.assertEqual((lower, upper), (max(low), min(high)))
                        if d == (a+c)/2:
                            self.assertLess(lower, upper)
                            self.assertEqual(ids(r['lower_by']), [i for i in range(5) if low[i] == lower])
                            self.assertEqual(ids(r['upper_by']), [i for i in range(5) if high[i] == upper])
                            self.assertEqual(r['wrap'], 'add' if upper < 0 else
                                             'direct' if lower >= 0 else 'split')
                        elif r['wrap'] == 'direct':
                            self.assertGreaterEqual(lower, 0)
                        elif r['wrap'] == 'add':
                            self.assertLessEqual(upper, 0)
                        else:
                            self.assertTrue(lower <= 0 <= upper)
                self.assertEqual(current, stop)
                self.assertEqual(point, not on_band(b, stop, root))

    def test_band_endpoints_and_unbounded_bands(self):
        self.assertEqual(len(inventory()), len(data('bands')))
        self.assertEqual(len({marks(r) for r in data('bands')}), len(inventory()))
        self.assertEqual(list(inventory()), list(range(1, len(inventory())+1)))
        for root in ROOTS:
            q = positions(root)
            for b in data('bands'):
                m = marks(b)
                lo, hi = length(b, 'lo', root), length(b, 'hi', root)
                for d in (lo, hi):
                    if d is None:
                        self.assertLessEqual(max(m)-min(m), 1)
                        continue
                    phi = [(x+d/2) % d for x in q]
                    self.assertLess(len(set(phi)), 5)
                    for p in probes(sorted({F(0), d, *phi})):
                        self.assertNotEqual(normalized(raw(q, d, p)), m)
                phase = length(b, 'limit_phase', root)
                self.assertTrue(0 <= phase < lo)
                # All five closed mark cells touch there, with both extreme
                # errors represented. Their opposite tie requirements conflict.
                y = phase if phase <= lo/2 else phase-lo
                errors = [y+k*lo-x for k, x in zip(m, q, strict=True)]
                if min(errors) != -lo/2 and y == lo/2:
                    errors = [e-lo for e in errors]
                self.assertEqual((min(errors), max(errors)), (-lo/2, lo/2))

    def test_each_stored_example_and_endpoint(self):
        for root in ROOTS:
            q = positions(root)
            for name in ('bands', 'phases', 'wide'):
                for r in data(name):
                    b = inventory()[int(r['band'])]
                    m = marks(b)
                    d, lo, hi, phi = (length(r, k, root) for k in ('delta', 'lower', 'upper', 'phase'))
                    self.assertTrue(on_band(b, d, root) and 0 <= phi < d)
                    if name == 'phases':
                        self.assertEqual(d, (length(r, 'lo', root)+length(r, 'hi', root))/2)
                    if name == 'wide':
                        self.assertEqual(d, HALF)
                    self.assertEqual(phi, ((lo+hi)/2) % d)
                    self.assertEqual(tuple(ids(r['raw'])), raw(q, d, phi))
                    self.assertEqual(normalized(raw(q, d, phi)), m)
                    self.assertEqual(normalized(raw(q, d, hi % d)), m)
                    self.assertNotEqual(normalized(raw(q, d, lo % d)), m)
                    for a, c in ((lo, hi), (hi, lo+d)):
                        self.assertLess(a, c)
                        self.assertEqual(normalized(raw(q, d, ((a+c)/2) % d)) == m, a == lo)


def moved(case, i, m):
    """Use the archived dx,dz,far_dx,far_dz to recover both mark differences."""
    f, b, g, c = path(case, i)
    values = m+m
    return values[g]-values[f], values[c]-values[b]


@cache
def regroup():
    """Group the original readings by their two signed steps before pairing them."""
    groups = defaultdict(dict)
    for r in data('orders', 405):
        groups[tag(r)][ordered(r)] = int(r['number'])
    result = defaultdict(list)
    for n, b in inventory().items():
        m = marks(b)
        for case in CASES:
            alert, accurate = classes(case)
            by_move = defaultdict(list)
            for j in accurate:
                x, z = moved(case, j, m)
                by_move[x, z].append((j, 1))
                if case[0] == 'pairs':
                    by_move[-x, -z].append((j, -1))
            for i in alert:
                for j, s in by_move[moved(case, i, m)]:
                    result[groups[case][i, j, s]].append(n)
    return result


def possible(r, d, root):
    return [k for k in regroup()[int(r['number'])] if on_band(inventory()[k], d, root)]


@cache
def costs(root):
    lows = {k: length(r, 'lo', root) for k, r in inventory().items()}
    result = {}
    for n, matches in regroup().items():
        first = min(lows[k] for k in matches)
        result[n] = first, [k for k in matches if lows[k] == first]
    return result


def detail_key(r):
    return int(r['number']), int(r['band'])


class Matching(unittest.TestCase):
    def test_every_order_and_earlier_lower_bound(self):
        self.assertEqual(set(regroup()), set(range(1, 31231)))
        geom = data('geometry')
        self.assertEqual(len(geom), 3290)
        for n, (g, old) in enumerate(zip(geom, data('bounds', 405), strict=True), 1):
            self.assertEqual(int(g['geometry']), n)
            for key in ('problem', 'order', 'geometry', *ENDPOINTS):
                self.assertEqual(g[key], old[key])
            for root in ROOTS:
                self.assertEqual(length(g, 'zero_h', root), length(old, 'zero_h', root))
                self.assertGreaterEqual(length(g, 'zero_h', root), START)
                self.assertGreaterEqual(length(g, 'inf', root), length(g, 'zero_h', root))
        seen = set()
        for r in data('orders', 405):
            n, k = int(r['number']), int(r['geometry'])
            g = geom[k-1]
            seen.add(k)
            i, j, s = ordered(r)
            self.assertEqual((g['problem'], g['order']), (r['problem'], ORDERS[s]))
            self.assertEqual(tuple(int(g[key]) for key in ENDPOINTS),
                             ends(r['problem'], i)+ends(r['problem'], j))
            self.assertEqual(ids(g['bands']), regroup()[n])
            for root in ROOTS:
                first, tied = costs(root)[n]
                self.assertEqual(length(g, 'inf', root), first)
                self.assertEqual(ids(g['first_bands']), tied)
                self.assertEqual(ids(g['half_bands']), possible(r, HALF, root))
                self.assertFalse(possible(r, first, root))
                self.assertTrue(possible(r, STOP, root))
        self.assertEqual(seen, set(range(1, 3291)))

    def test_map_and_overall_limits_all_ties_and_exclusions(self):
        todo = set(product(PROBLEMS, (*SITES, ANY), MODES))
        ties = defaultdict(list)
        for r in data('ties'):
            site = ANY if r['scope'] == 'all' else tag(r)[1]
            self.assertIn(r['scope'], ('all', r['case']))
            ties[r['problem'], site, r['measurement']].append(r)
        source = {(tag(r), r['measurement']): r for r in data('summary', 405)}
        for r in data('summary'):
            p, site = tag(r)
            mode = r['measurement']
            key = p, site, mode
            todo.remove(key)
            group = [e for e in data('orders', 405)
                     if e['problem'] == p and (site == ANY or tag(e)[1] == site)]
            pool = [e for e in group if mode == 'position' or e['circulation_link']]
            self.assertEqual(len(group), int(r['orders']))
            self.assertEqual(len({ordered(e)[:2] for e in group}), int(r['comparisons']))
            self.assertEqual(len(pool), int(r['eligible']))
            self.assertEqual(bool(pool), mode != 'combined' or site[0] != 'upper')
            self.assertEqual(r['attained'], 'no' if pool else 'no link')
            saved = ties.pop(key, [])
            for root in ROOTS:
                self.assertEqual(length(r, 'zero_h', root), length(source[(p, site), mode], 'zero_h', root))
                limit = min((costs(root)[int(e['number'])][0] for e in pool), default=None)
                self.assertEqual(length(r, 'inf', root), limit)
                winners = [e for e in pool if costs(root)[int(e['number'])][0] == limit]
                self.assertEqual(len(winners), int(r['first_orders']))
                self.assertEqual(len({tag(e) for e in winners}), int(r['first_maps']))
                self.assertEqual(len({ordered(e)[:2] for e in winners}), int(r['first_comparisons']))
                expected = {(n, k) for n in (int(e['number']) for e in winners) for k in costs(root)[n][1]}
                self.assertCountEqual(map(detail_key, saved), expected)
                self.assertEqual(ids(r['first_bands']), sorted({k for n, k in expected}))
                self.assertTrue(all(length(e, 'inf', root) == limit for e in saved))
                at_half = [possible(e, HALF, root) for e in pool]
                self.assertEqual(int(r['half_orders']), sum(map(bool, at_half)))
                self.assertEqual(ids(r['half_bands']), sorted({k for ks in at_half for k in ks}))
        self.assertFalse(todo or ties)

    def test_every_half_step_match(self):
        for root in ROOTS:
            expected = {(int(r['number']), k) for r in data('orders', 405)
                        for k in possible(r, HALF, root)}
            self.assertCountEqual(map(detail_key, data('half')), expected)

    def test_signed_readings_in_all_examples(self):
        for name in ('ties', 'half', 'wide'):
            for r in data(name):
                n, k = detail_key(r)
                old = data('orders', 405)[n-1]
                for field in ('geometry', 'problem', 'case', 'width_mm', 'alert', 'accurate',
                              'order', 'circulation_link'):
                    self.assertEqual(r[field], old[field])
                case = tag(r)
                i, j, s = ordered(r)
                m = marks(inventory()[k])
                a = moved(case, i, m)
                b = tuple(s*x for x in moved(case, j, m))
                if name == 'wide':
                    self.assertEqual(a, (int(r['facing_a']), int(r['far_a'])))
                    self.assertEqual(b, (int(r['facing_b']), int(r['far_b'])))
                    continue
                self.assertEqual(tuple(int(r[key]) for key in ENDPOINTS),
                                 ends(case[0], i)+ends(case[0], j))
                self.assertEqual(r['products'], old['products'])
                self.assertEqual(a, b)
                self.assertEqual(a, (int(r['facing_steps']), int(r['far_steps'])))

    def test_wide_half_step_all_phases(self):
        chosen = [e for e in data('orders', 405) if int(e['geometry']) == 1216 and e['case'] == 'wide']
        self.assertEqual({e['width_mm'] for e in chosen}, {'0.0', '0.46875', '0.5'})
        self.assertEqual(len(chosen), 3)
        for e in chosen:
            self.assertTrue(e['circulation_link'])
            i, j, s = ordered(e)
            self.assertEqual((ends('pairs', i), ends('pairs', j), s), ((13, 17), (12, 23), -1))
        for root in ROOTS:
            patterns = {n for n, b in inventory().items() if on_band(b, HALF, root)}
            self.assertEqual(len(patterns), 3)
            expected = {(int(e['number']), k) for e in chosen for k in patterns}
            self.assertCountEqual(map(detail_key, data('wide')), expected)
        for r in data('wide'):
            self.assertEqual(r['far_a'], r['far_b'])
            self.assertLess(int(r['facing_a']), int(r['facing_b']))
        self.assertEqual({int(r['facing_a'])-int(r['facing_b']) for r in data('wide')}, {-3, -2, -1})

    def test_exclusions_by_pattern(self):
        expected = defaultdict(Counter)
        for n, patterns in regroup().items():
            r = data('orders', 405)[n-1]
            for k in patterns:
                expected[k][r['problem']+'_position'] += 1
                if r['circulation_link']:
                    expected[k][r['problem']+'_combined'] += 1
        for k, b in inventory().items():
            for p, mode in product(PROBLEMS, MODES):
                key = p+'_'+mode
                self.assertEqual(int(b[key]), expected[k][key])
        self.assertTrue(all(not expected[k]['pairs_position'] for k in range(1, 23)))
        self.assertEqual([expected[k]['pairs_position'] for k in (23, 24)], [60, 58])
        self.assertEqual([expected[k]['pairs_combined'] for k in (23, 24)], [3, 0])

    def test_first_patterns_and_signed_orders(self):
        for p, mode, by_band in [
                ('pairs', 'position', {23: 60, 24: 58}),
                ('pairs', 'combined', {23: 3}),
                ('original', 'position', {14: 28, 15: 30}),
                ('original', 'combined', {25: 6, 26: 3})]:
            winners = [r for r in data('ties') if r['scope'] == 'all'
                       and r['problem'] == p and r['measurement'] == mode]
            self.assertEqual(Counter(int(r['band']) for r in winners), by_band)
            if mode == 'combined' and p == 'original':
                self.assertEqual({(r['facing_steps'], r['far_steps']) for r in winners}, {('0', '0')})
        self.assertEqual({r['problem'] for r in data('half')}, {'original'})
        self.assertFalse(any(r['circulation_link'] for r in data('half')))
