"""R424. Absolute readings, cycle decisions and certificates without the production solver."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import unittest

from tests import ring_lag_sign_cycles as proof
from tests import test_ring_coexist_archive as coexist
from tests import test_ring_hidden_archive as hidden
from tests.test_ring_alignment_archive import SCOPES, scope
from tests.test_ring_arrows_archive import eligible, grouped
from tests.test_ring_clearance_archive import directions
from tests.test_ring_coexist_archive import CASES, tag
from tests.test_ring_components_archive import orders
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_intervals_archive import numbers, point, record, verify
from tests.test_ring_lag_archive import inventory, known, selected
from tests.test_ring_order_archive import ids
from tests.test_ring_signs_archive import absolute


@cache
def data(name):
    return table(name, 424)


@cache
def totals():
    return {(numbers(r), r['measurement'], r['horizontal']): r for r in data('groups')
            if r['case'] == 'all' and r['problem'] == 'pairs'}


def outcome(d, a, b, v, key, sign):
    return proof.expected()[proof.label(d, a, b, v), key, sign]


def direction(t):
    return 'negative' if t < 0 else 'positive' if t > 0 else 'zero'


def agrees(sign, x, y):
    return sign == 'hidden' or direction(x) == direction(y) and sign in ('reported', direction(x))


def aggregate(x, z, u, v, sign, mode):
    """Four conflict indicators in order of increasing information, in units of h."""
    if not 0 < x < 1 or not z or sign == 'zero':
        return (False,)*4
    high = z > x
    wide = u < -x or v > x
    cross = u < 0 < v
    central = wide or (cross and high)
    unknown = mode == 'hidden_x'
    signed = mode == 'combined'

    def four(a, b):
        return cross or a < x < b or b > 2*x or (a < -x and b > 2*x-2)

    def positive(a, b):
        return (a < 0 and b+z > -x) or (wide and high) or (b > x and b+z > 2-x)

    def negative(a, b):
        return b > x or (a < 0 and z-a > x)

    full = four(u, v) or (not signed and four(-v, -u))
    any_shift = u < 0 or v > 0
    if sign in ('hidden', 'reported'):
        first = u < 0 or v > x if signed else any_shift
        second = wide or cross if signed else u < -x or v > 0
        limited = sign == 'reported' and not unknown
        return first, second, central if limited else wide or cross, full and (high or not limited)
    if sign == 'negative':
        if signed:
            return negative(u, v), central, central, high and full
        if unknown:
            return any_shift, wide or (v > 0 and (u < 2-2*x or v+z > x)), wide or cross, full
        return negative(u, v) or negative(-v, -u), wide or negative(-v, -u), central, high and full
    if sign == 'positive':
        first = positive(u, v) or (not signed and positive(-v, -u))
        second = cross or (wide and high) if signed else positive(-v, -u)
        return first, second, high and (wide or cross), high and full
    raise ValueError(sign)


class Continuum(unittest.TestCase):
    def test_cycle_and_mark_inventory(self):
        self.assertEqual((len(inventory()), sum(map(len, inventory().values()))), (39, 207))
        self.assertEqual(len(proof.sources()), 208)
        self.assertEqual(len(proof.sources())*len(proof.TARGETS)**2, 16848)
        self.assertEqual(len(set(proof.CYCLES)), 20)
        self.assertEqual(len(proof.local()), 504*4)
        self.assertEqual(proof.regions()[1], {'hidden': 1412, 'negative': 886, 'positive': 708})
        self.assertEqual(proof.forms(), proof.old.forms())
        self.assertEqual(len(proof.forms()), 50)
        self.assertTrue(all(r[-1] for r in proof.forms()))
        self.assertEqual(tuple(map(len, proof.old.project(proof.forms()))), (29, 54, 29))
        states, pairs, lifted = proof.old.supports()
        self.assertEqual((pairs, lifted, len(states)), (1361, 877113, 3598))

    def test_endpoint_planes_and_new_cuts(self):
        # Each test in the short rules plus the z = 0 gate is included.
        tests = {(0, 0, 1, 0, 0), (0, -1, 1, 0, 0), (0, -2, 1, 0, 0), (2, -3, 0, 0, 0)}
        for c, m, n in ((0, 0, 0), (0, -1, 0), (0, 1, 0), (0, -2, 0),
                        (2, -2, 0), (0, 1, 1), (-2, 1, 1), (0, -1, 1), (0, 0, 1)):
            tests.update(((c, m, n, -1, 0), (c, m, n, 0, 1)))
        self.assertEqual(len(tests), 22)
        self.assertTrue(tests <= {r[:5] for r in proof.forms()})
        earlier = defaultdict(set)
        for p in proof.old.supports()[0].values():
            code = proof.flags(*p)
            earlier[proof.old.flags(*p)].add(tuple(proof.expected()[code, k, s]
                for k, s in product(proof.COUNTS, proof.ANSWERS)))
        self.assertEqual((len(earlier), sum(len(t) > 1 for t in earlier.values())), (210, 14))

    def test_every_rule_including_contacts(self):
        expected = proof.expected()
        codes = {c for c, _, _ in expected}
        self.assertEqual((len(expected), len(codes), len(set(expected.values()))), (6040, 302, 16))
        outcomes = {tuple(expected[c, k, s] for k, s in product(proof.COUNTS, proof.ANSWERS))
                    for c in codes}
        self.assertEqual(len(outcomes), 60)
        todo = set(product(hidden.geometry(), proof.COUNTS, proof.ANSWERS))
        used = set()
        for row in data('rules'):
            n, k, s = int(row['geometry']), row['choice'], row['lag_sign']
            todo.remove((n, k, s))
            clauses = [] if row['condition'] == 'never' else [
                set(t.split(' and ')) for t in row['condition'].split(' or ')]
            used.update(name for clause in clauses for name in clause)
            for code in codes:
                self.assertEqual(any(t <= code for t in clauses), n in expected[code, k, s],
                                 (n, k, s, code))
        self.assertFalse(todo)
        self.assertEqual(used, set().union(*codes))
        self.assertEqual(len(used), 21)

    def test_union_nesting_and_hidden_control(self):
        masks = proof.regions()[0]
        previous = proof.old.regions()[0]
        for n in hidden.geometry():
            for k in proof.COUNTS:
                value = masks[n, k, 'reported']
                self.assertEqual(masks[n, k, 'zero'], 0)
                self.assertEqual(value, masks[n, k, 'positive'] | masks[n, k, 'negative'])
                self.assertFalse(value & ~masks[n, k, 'hidden'])
                self.assertEqual(masks[n, k, 'hidden'], previous[n, k])
            for s in proof.ANSWERS:
                hits = [masks[n, k, s] for k in proof.COUNTS]
                for larger, smaller in zip(hits[1:], hits[:-1], strict=True):
                    self.assertFalse(larger & ~smaller)
        self.assertTrue(masks[1425, 'all', 'positive'] & masks[1425, 'all', 'negative'])

    def test_aggregate_formulas(self):
        pools = {'hidden_x': set(hidden.geometry()), 'known_x': known(), 'combined': {1425}}
        for p in proof.old.supports()[0].values():
            code = proof.flags(*p)
            for mode, group in pools.items():
                for sy in proof.ANSWERS:
                    outcomes = tuple(bool(group.intersection(proof.expected()[code, key, sy]))
                                     for key in proof.COUNTS)
                    self.assertEqual(outcomes, aggregate(*p, sy, mode), (p, sy, mode))

    def test_all_profiles_present(self):
        representatives = {}
        for row in data('profiles'):
            code = proof.label(*point(row))
            fields = {k for k in row if k not in ('profile', 'delta', 'a', 'b', 'lag')}
            self.assertEqual(len(fields), 21)
            self.assertEqual({k for k in fields if row[k] == '1'}, code)
            self.assertTrue(all(row[k] in ('0', '1') for k in fields))
            representatives[row['profile']] = (point(row), code)
        self.assertEqual(len(representatives), 302)
        todo = set(proof.expected())
        for row in data('results'):
            p, code = representatives[row['profile']]
            self.assertEqual(point(row), p)
            todo.remove((code, row['choice'], row['lag_sign']))
        self.assertFalse(todo)

    def test_r423_and_r421_controls(self):
        controls = {(423, t, j): r for t in ('results', 'examples')
                    for j, r in enumerate(table(t, 423), 1)}
        controls.update({(421, 'results', j): r for j, r in enumerate(table('results', 421), 1)
                         if r['kept'] == 'both'})
        self.assertEqual(Counter((s, t) for s, t, _ in controls),
                         {(421, 'results'): 900, (423, 'results'): 840, (423, 'examples'): 180})
        for row in data('controls'):
            source = int(row['source'])
            r = controls.pop((source, row['table'], int(row['row'])))
            d, a, b, v = point(row)
            self.assertEqual((d, v, numbers(row)), (F(r['delta']), F(r['lag']), numbers(r)))
            key, sx, sy = row['choice'], row['shift_sign'], row['lag_sign']
            if source == 423:
                self.assertEqual((a, b), point(r)[1:3])
                self.assertEqual((key, sx, sy), (r['choice'], 'hidden', 'hidden'))
            else:
                self.assertEqual((-a, b), (F(r['radius']),)*2)
                self.assertEqual((key, sx, sy), ('all' if r['gaps'] == '1' else 'none',
                                                 r['shift_sign'], r['lag_sign']))
            spans = {'hidden': [(a, b)], 'negative': [(a, 0)], 'positive': [(0, b)],
                     'zero': [(0, 0)], 'reported': [(a, 0), (0, 0), (0, b)]}
            found = set().union(*(outcome(d, l, u, v, key, sy) for l, u in spans[sx]))
            self.assertEqual(sorted(found), list(numbers(row)))
        self.assertFalse(controls)
        self.assertEqual(data('groups'), table('groups', 421))
        previous = table('groups', 423)
        keep = set(map(numbers, previous))
        self.assertEqual([r for r in data('groups') if numbers(r) in keep], previous)


class Archive(unittest.TestCase):
    def test_bound_files(self):
        base = DOCS/'r424'
        for name, digest in (
            ('PLAN.md', '7f83a3438b0a3fda581445dc7961fc372c0914e716599e7aff7865f01172f1ac'),
            ('inputs.sha256', 'fa433dc85677d2ed2dc2e8ea5466a5b9c0a04f6591d3fcecda25bdcd17f04515')):
            self.assertEqual(sha256((base/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (base/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for h, p in manifest})), (1130, 1130))
        for digest, path in manifest:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)

    def test_order_inventory_and_exclusions(self):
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
        self.assertEqual(data('geometry'), table('geometry', 423))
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

    def test_common_assignments_with_residuals(self):
        self.assertEqual(data('circulation'), table('circulation', 423))
        todo = set(product((13285, 16435, 19375), ('1/1', '1/2')))
        for r in data('circulation'):
            i = int(r['order'])
            todo.remove((i, r['product']))
            o = orders()[i]
            self.assertEqual((r['orientation'], r['link']), (o['order'], o['circulation_link']))
            self.assertEqual((o['case'], o['products']), ('narrow', '1/1 1/2'))
            for side, family in zip(('facing', 'far'), r['product'].split('/'), strict=True):
                values, = [coexist.read(line['values']) for line in coexist.block('families', tag(o), side)
                           if line['kind'] == 'joint' and line['family'] == family]
                self.assertEqual(len(values), 16)
                for value, (center, cost) in zip(values, coexist.radii(tag(o), side), strict=True):
                    self.assertLessEqual(abs(value-center), 4*cost)
                u, v = (coexist.reading(tag(o), int(o[k]), side, values) for k in ('alert', 'accurate'))
                self.assertEqual(F(r[side+'_mm2_s']), u)
                self.assertEqual(u, v if o['order'] == 'same' else -v)
        self.assertFalse(todo)

    def test_disjoint_sets_covers_and_missing_links(self):
        todo = set(product(SCOPES, set(proof.expected().values())))
        self.assertEqual(len(todo), 1408)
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
                         {'match': 369, 'separated': 911, 'no link': 128})

    def test_counts_and_choices(self):
        samples = {r['profile']: proof.label(*point(r)) for r in data('profiles')}
        todo = set()
        for row in data('results')+data('examples'):
            mask = numbers(row)
            code = samples[row['profile']]
            self.assertEqual(code, proof.label(*point(row)))
            self.assertEqual(mask, proof.expected()[code, row['choice'], row['lag_sign']])
            self.assertEqual(F(row['width']), F(row['b'])-F(row['a']))
            for m, h in product(('position', 'combined'), ('known', 'hidden')):
                key = h if m == 'position' else 'signed'
                group = totals()[mask, m, h]
                self.assertEqual((row[key], row[key+'_disjoint']),
                                 (group['comparisons'], group['disjoint']))
            self.assertEqual(int(row['signed']), 3 if 1425 in mask else 0)
            todo.add((row['report'], point(row), row['profile']))
        self.assertEqual(len(todo), 370)
        self.assertEqual(len({(r['report'], r['choice'], r['lag_sign']) for r in data('examples')}), 1360)
        pending = set(product(todo, ('hidden_x', 'known_x', 'combined')))
        for row in data('minimum'):
            mode = row['comparison']
            pending.remove(((row['report'], point(row), row['profile']), mode))
            d, a, b, v = point(row)
            for sy in proof.ANSWERS:
                hits = aggregate(2/d-2, 2*v/d, 2*a/d, 2*b/d, sy, mode)
                least = next((n for n, ok in zip(('0', '1', '2', '4'), hits, strict=True) if not ok), 'fail')
                if not v and sy in ('negative', 'positive'):
                    least = 'impossible'
                self.assertEqual(row[sy], least)
            if mode == 'hidden_x' or row['hidden'] != 'fail':
                self.assertEqual(row['reported'], row['hidden'])
        self.assertFalse(pending)

    def test_witnesses_from_absolute_marks(self):
        witnesses = {int(r['id']): r for r in data('witnesses')}
        self.assertEqual(list(witnesses), list(range(1, 8716)))
        uses = defaultdict(set)
        count = 0
        for row in data('results')+data('examples'):
            for n, i in zip(numbers(row), ids(row['witnesses']), strict=True):
                w = witnesses[i]
                self.assertEqual((n, point(row)), (int(w['geometry']), point(w)))
                self.assertTrue(agrees(row['lag_sign'], F(w['lag_a']), F(w['lag_b'])))
                uses[i].add(row['choice'])
                count += 1
        self.assertEqual(count, 21801)
        self.assertEqual(uses.keys(), witnesses.keys())
        for i, r in witnesses.items():
            verify(self, r, uses[i])


class BoundaryExamples(unittest.TestCase):
    def check_marks(self, n, d, phases, expected):
        """Recount steps, starts and all gaps in both directions from physical coordinates."""
        for reverse in (False, True):
            first, second = record(n, d, phases, reverse)
            for key in ('steps', 'start', 'end'):
                self.assertEqual(first[key], second[key])
            self.assertEqual((first['gaps'], second['gaps']), expected)

    def test_two_signs_for_any_crossing(self):
        # A central conflict survives when only the lower facing count is saved.
        for x, z, u, v in proof.old.supports()[0].values():
            if not u < 0 < v or not z:
                continue
            h = 1/(2+x)
            d, w, c = 2*h, x*h, (1-x)*h
            e = min(w, c, z*h, -u*h, v*h)/8
            first = (0, c-3*e, c-e, 4*e)
            shifted = (0, h+2*e, h+6*e, -4*e)
            self.assertEqual(tuple((q-p+h) % d-h for _, p, q, _ in (first, shifted)), (2*e, 4*e))
            self.assertLess(4*e, z*h)
            self.check_marks(1425, d, (first, shifted), ((2, 1, 2, 1), (2, 1, 1, 2)))
            # Different horizontal alignment and negative lags retain both counts on each side.
            changed = ((0, c-e, c-3*e, 4*e), (c+e, h+e, h-e, -2*e))
            self.assertEqual(tuple((q-p+h) % d-h for _, p, q, _ in changed), (-2*e, -2*e))
            self.check_marks(1577, d, changed, ((2, 1, 2, 1),)*2)
            reflected = tuple(((-xx) % d, (-q) % d, (-p) % d, -s) for xx, p, q, s in changed)
            self.assertEqual(tuple((q-p+h) % d-h for _, p, q, _ in reflected), (-2*e, -2*e))
            self.check_marks(481, d, reflected, ((1, 2, 1, 2),)*2)
            if z <= x:
                continue
            e = min(w, c, (z-x)*h, -u*h, v*h)/8
            negative = ((0, c-e, c-3*e, 2*e), (0, h+e, c-e, -2*e))
            positive = ((0, c-e, h+e, 2*e), (0, h+e, (e-c) % d, -2*e))
            for phases, lags, counts in ((negative, (-2*e, -w-2*e), (2, 1, 1, 1)),
                                         (positive, (w+2*e, w), (2, 1, 1, 2))):
                self.assertEqual(tuple((q-p+h) % d-h for _, p, q, _ in phases), lags)
                self.assertTrue(all(abs(t) < z*h for t in lags))
                self.check_marks(1425, d, phases, (counts,)*2)
                reflected = tuple((0, (-q) % d, (-p) % d, -s) for _, p, q, s in phases)
                self.check_marks(177, d, reflected, (tuple(reversed(counts)),)*2)

    def test_half_step_has_one_representative(self):
        d, e = F(4, 5), F(1, 4000)
        h, c = d/2, d/4
        phases = ((0, c-e, d-c-e, 2*e), (0, h+e, e, -2*e))
        self.assertEqual(tuple(q-p for _, p, q, _ in phases), (h, -h))
        self.assertEqual(tuple((q-p+h) % d-h for _, p, q, _ in phases), (-h, -h))
        self.check_marks(1425, d, phases, ((2, 1, 1, 1),)*2)
        for r in record(1425, d, phases):
            self.assertEqual(r['start'], (-1, 0))
            self.assertEqual(r['steps'], (0, 2, 0, -1))
        for x in (e, c, h):
            self.assertEqual(tuple(((x+h+t) % d-x+h) % d-h for t in (-e, 0, e)),
                             (h-e, -h, -h+e))

    def test_absolute_ties_at_centers_and_gap_ends(self):
        for d in map(F, ('.7', '.75', '.775', '.8', '.81', '5/6', '6/7', '.9')):
            h = d/2
            for shift, level in product((-h, d-1, 0, 1-d, h), (-1, 0, 1)):
                p = (level-shift+h) % d
                mark = absolute(d, p, shift)[level+1]
                self.assertEqual(level-shift-p-mark*d, -h)
                self.assertEqual(absolute(d, p+d/10000, shift)[level+1], mark-1)
                self.assertEqual(absolute(d, p-d/10000, shift)[level+1], mark)

    def test_worked_narrow_examples(self):
        documented = {
            7328: ('hidden', 'all', (2, 1, 2, 1), (2, 1, 2, 1)),
            7337: ('positive', 'lower', (2, 1, 2, 1), (2, 1, 1, 2)),
            8297: ('negative', 'all', (2, 1, 1, 1), (2, 1, 1, 1)),
            8313: ('positive', 'all', (2, 1, 1, 2), (2, 1, 1, 2)),
        }
        for i, (sy, key, first, second) in documented.items():
            r = data('witnesses')[i-1]
            d, a, b, lag = point(r)
            self.assertEqual((d, a, b), (F(4, 5), F(-1, 1000), F(1, 1000)))
            self.assertEqual(lag, F(1 if i < 8000 else 201, 1000))
            self.assertEqual((r['id'], r['geometry']), (str(i), '1425'))
            self.assertTrue(agrees(sy, F(r['lag_a']), F(r['lag_b'])))
            self.assertEqual((tuple(ids(r['gaps_a'])), tuple(ids(r['gaps_b']))), (first, second))
            self.assertEqual((r['start_a'], r['start_b']), ('-1 0', '-1 0'))
            self.assertIn(1425, outcome(d, a, b, lag, key, sy))
            verify(self, r, [key])
