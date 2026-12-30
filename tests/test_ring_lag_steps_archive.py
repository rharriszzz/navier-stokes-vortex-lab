"""R432. Test saved answers against raw steps and absolute marks, without the solver."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import chain, pairwise, product
from typing import NamedTuple
import unittest

from tests import ring_lag_steps_oracle as direct
from tests import test_ring_hidden_archive as hidden
from tests import test_ring_lag_edges_archive as prior
from tests import test_ring_lag_report_archive as old
from tests.test_ring_alignment_archive import SCOPES, scope
from tests.test_ring_arrows_archive import eligible
from tests.test_ring_coexist_archive import tag
from tests.test_ring_components_archive import orders
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_intervals_archive import numbers, verify
from tests.test_ring_lag_archive import known, selected
from tests.test_ring_lag_joint_archive import true_offsets
from tests.test_ring_lag_plan_archive import COUNTS, D, H, NUMBERS, least
from tests.test_ring_lag_report_archive import mask, span
from tests.test_ring_order_archive import ids

BASE = DOCS/'r432'
MODES = ('paired', 'separate', 'bounds', 'closed')
COSTS = ('0', '1', '2', '4', 'fail')
graph = direct.graph


class Answer(NamedTuple):
    direction: str
    ell: F
    eta: F


class Step(NamedTuple):
    lo: F
    hi: F
    forward: Answer
    backward: Answer


class Record(NamedTuple):
    a: F
    b: F
    nu: F
    direction: str
    ell: F
    eta: F


@cache
def rows(name):
    return table(name, 432)


def target(r):
    return Record(*(F(r[k]) for k in ('a', 'b', 'nu')), r['direction'], F(r['ell']), F(r['eta']))


def step(r):
    return Step(F(r['lo']), F(r['hi']),
                Answer(r['forward'], F(r['ell_plus']), F(r['eta_plus'])),
                Answer(r['backward'], F(r['ell_minus']), F(r['eta_minus'])))


def zone(r):
    return *prior.box(r), r['relation']


def edges(r):
    return F(r['minus']), F(r['plus'])


def point(r):
    return r['scenario'], r['mode'], int(r.get('piece', 0))


def examples():
    yield from rows('pieces')
    yield from (r for r in rows('summary') if r['state'] == 'possible')


@cache
def archived():
    out = {}
    steps = defaultdict(list)
    for r in rows('steps'):
        h = steps[r['scenario']]
        if int(r['pair']) != len(h)+1:
            raise ValueError('pair index')
        h.append(step(r))
    for r in rows('cases'):
        name = r['scenario']
        h = tuple(steps.pop(name, ()))
        if int(r['pairs']) != len(h) or name in out:
            raise ValueError('history')
        out[name] = h, target(r)
    if steps:
        raise ValueError('unexpected history')
    return out


def projection(values, cuts):
    """Infer the actual limits and inclusion from the probes, including ordered gaps."""
    x, y = min(values), max(values)
    return max(t for t in cuts if t <= x), min(t for t in cuts if t >= y), x in cuts, y in cuts


def expected(steps, t):
    """Use all raw changes of the two tests and every absolute target cut."""
    cuts = direct.target_cuts(t).union(*(direct.cuts_of(s) for s in steps))
    cells = tuple(direct.probes(cuts))
    answers = {pt: direct.truth(t, *pt) for pt in cells}
    regions = {k: set() for k in MODES}
    for pt in cells:
        data = [direct.x_sets(s, pt) for s in steps]
        if all(both for _, _, both in data):
            regions['paired'].add(pt)
        if all(x and y for x, y, _ in data):
            regions['separate'].add(pt)
    if regions['paired']:
        axes = [projection(a, cuts) for a in zip(*regions['paired'], strict=True)]
        for pt in cells:
            if all(lo <= x <= hi for (lo, hi, _, _), x in zip(axes, pt, strict=True)):
                regions['closed'].add(pt)
            if all(direct.inside(s, x) for s, x in zip(axes, pt, strict=True)):
                regions['bounds'].add(pt)
    return cuts, answers, regions


@cache
def profiles():
    """Associate each R431 number with its actual bit vector from the target itself."""
    result = {}
    for r in prior.rows('minimum'):
        if r['report'] == 'profile':
            t = target(r)
            bits = direct.truth(t, *edges(r))
            if bits is None or (t.direction, bits) in result:
                raise ValueError('invalid profile', r)
            result[t.direction, bits] = r['profile']
    return result


class Inventory(unittest.TestCase):
    def test_inputs(self):
        for name, digest in (
            ('PLAN.md', 'c855be1843df0dccad66c976dc003db5b2873ca66d7b576866f3f2e00a4940a3'),
            ('inputs.sha256', 'a5cdfc9fc25a379044010c8ee8e2fb63e97adcbf41f2986aa490877c7a844ac7')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for _, p in manifest})), (1381, 1381))
        for digest, path in manifest:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest, path)

    def test_order_inventory_and_signed_products(self):
        for name in ('geometry', 'circulation'):
            self.assertEqual(rows(name), prior.rows(name))
            self.assertEqual(rows(name), old.rows(name))
        old.Inventory.test_same_orders_and_exclusions(self)
        old.Inventory.test_signed_products(self)

    def test_all_profiles_and_shared_lists(self):
        keep = {}
        self.assertEqual(len(profiles()), 189)
        for ((d, bits), i), r, source in zip(profiles().items(), rows('profiles'),
                                              prior.rows('profiles'), strict=True):
            self.assertEqual((r['direction'], r['profile'], mask(r)), (d, i, direct.decode(bits)))
            self.assertEqual(r['pattern'], keep.setdefault(bits, str(len(keep)+1)))
            for k in ('direction', 'profile', *COUNTS):
                self.assertEqual(r[k], source[k])
            self.assertTrue(all(set(u) >= set(v) for u, v in pairwise(mask(r))))
        self.assertEqual(len(keep), 102)
        self.assertEqual(len({m for bits in keep for m in direct.decode(bits)}), 38)

    def test_matchings_and_covers_of_the_actual_order_lists(self):
        sets = {m for _, bits in profiles() for m in direct.decode(bits)}
        todo = set(product(SCOPES, sets))
        prior_rows = [r for r in prior.rows('groups') if numbers(r) in sets]
        inputs = {k: eligible(*k[:3]) for k in SCOPES}
        expected_sizes = {k: (len(pool), len({hidden.ordered(orders()[i])[:2] for i in pool}))
                          for k, pool in inputs.items()}
        for i, (r, source) in enumerate(zip(rows('groups'), prior_rows, strict=True), 1):
            self.assertEqual(int(r['id']), i)
            self.assertEqual({k: r[k] for k in source}, source)
            key, m = scope(r), numbers(r)
            todo.remove((key, m))
            any_link, found = bool(inputs[key]), selected(key, m)
            self.assertEqual(ids(r['order_ids']), sorted(found))
            self.assertEqual((int(r['eligible_orders']), int(r['eligible_comparisons'])), expected_sizes[key])
            hidden.Conflicts.counts(self, r, found)
            hidden.Conflicts.certificates(self, r, found)
            self.assertEqual(r['status'], 'no link' if not any_link else 'match' if found else 'separated')
            self.assertEqual(int(r['maps']), len({tag(orders()[i]) for i in found}))
            self.assertEqual(int(r['disjoint']), len({(tag(orders()[i]), orders()[i]['accurate'])
                                                     for i in found}))
            self.assertEqual(r['orders'], r['comparisons'])
            if key[0] == 'original':
                self.assertFalse(found)
            if not any_link:
                self.assertEqual((r['case'], r['measurement']), ('upper', 'combined'))
        self.assertFalse(todo)
        self.assertEqual(Counter(r['status'] for r in rows('groups')),
                         {'match': 909, 'separated': 2131, 'no link': 304})

    def test_all_totals_and_minima(self):
        patterns = {r['profile']: r['pattern'] for r in rows('profiles')}
        bits = {patterns[i]: b for (_, b), i in profiles().items()}
        pools = {key: {int(orders()[i]['geometry']) for i in selected(key, NUMBERS)}
                 for key in SCOPES}
        ref = {(scope(r), numbers(r)): r for r in rows('groups')}
        todo = set(product(bits, SCOPES))
        saved = {}
        for r in rows('by_map'):
            i, key = r['pattern'], scope(r)
            todo.remove((i, key))
            saved[i, key] = r
            ok = bool(eligible(*key[:3]))
            self.assertEqual(r['least'], least(pools[key], bits[i]) if ok else 'no link')
            for k in COUNTS:
                group = ref[key, graph.unpack(bits[i], k)]
                self.assertEqual(r['group_'+k], group['id'])
                self.assertEqual(r[k], group['comparisons']+'/'+group['disjoint'] if ok else '')
        self.assertFalse(todo)
        for r in prior.rows('by_map'):
            matched = saved[patterns[r['profile']], scope(r)]
            self.assertEqual({k: matched[k] for k in (*COUNTS, 'least')},
                             {k: r[k] for k in (*COUNTS, 'least')})

    def test_known_edge_limits(self):
        for i, (r, source) in enumerate(zip(rows('known'), prior.rows('minimum'), strict=True), 1):
            self.assertEqual(int(r['row']), i)
            for k in ('grid', 'report', 'minus', 'plus', 'feasible', 'profile', 'hidden', 'known', 'signed'):
                self.assertEqual(r[k], source[k])
            t = target(source)
            bits = direct.truth(t, *edges(r))
            self.assertEqual(mask(r), direct.decode(bits or 0))
            self.assertEqual(bool(r['profile']), bits is not None)
            if bits is not None:
                self.assertEqual(r['profile'], profiles()[t.direction, bits])


class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pools = {'hidden': set(NUMBERS), 'known': known(), 'signed': {1425}}

    def check_decision(self, r, t, bits):
        self.assertEqual(mask(r), direct.decode(bits or 0))
        self.assertEqual(r['profile'], '' if bits is None else profiles()[t.direction, bits])
        for name, pool in self.pools.items():
            self.assertEqual(r[name], '' if bits is None else least(pool, bits))

    def test_reading_windows_including_the_brackets(self):
        found = defaultdict(list)
        for r in rows('windows'):
            parts = found[r['scenario'], int(r['pair']), r['side']]
            self.assertEqual(int(r['part']), len(parts)+1)
            parts.append(span(r))
        self.assertEqual(len(archived()), 51)
        for name, (steps, t) in archived().items():
            self.assertTrue(-H <= t.a <= t.b <= H and 0 <= t.nu <= H)
            for i, s in enumerate(steps, 1):
                self.assertTrue(0 <= s.lo <= s.hi <= H)
                for ans in (s.forward, s.backward, t):
                    self.assertIn(ans.direction, direct.DIRECTIONS)
                    self.assertTrue(-H <= ans.ell < H and 0 <= ans.eta <= H)
                for side, parts in zip(('plus', 'minus', 'common'), direct.x_sets(s), strict=True):
                    self.assertEqual(found.pop((name, i, side), []), list(parts))
        self.assertFalse(found)

    def partition(self, records, cuts, answers, area, field):
        """Check disjointness, both projections, every strict face and total coverage."""
        seen = {}
        for i, r in enumerate(records, 1):
            self.assertEqual(i, int(r[field]))
            z = zone(r)
            for start, stop, l, h in z[:2]:
                self.assertTrue({start, stop} <= cuts)
                self.assertTrue(start < stop or start == stop and l and h)
            inside = {pt for pt in answers if direct.accepts(z, *pt)}
            self.assertTrue(inside)
            self.assertTrue(inside.isdisjoint(seen))
            self.assertEqual(z[:2], tuple(projection(x, cuts) for x in zip(*inside, strict=True)))
            seen.update(dict.fromkeys(inside, i))
        self.assertEqual(set(seen), area)
        return seen

    def test_entire_calibration_and_target_partitions(self):
        bands, pieces, totals = defaultdict(list), defaultdict(list), {}
        for table_name, out in (('bands', bands), ('pieces', pieces)):
            for r in rows(table_name):
                out[r['scenario'], r['mode']].append(r)
        for r in rows('summary'):
            key = r['scenario'], r['mode']
            self.assertNotIn(key, totals)
            totals[key] = r
        for name, (steps, t) in archived().items():
            cuts, answers, regions = expected(steps, t)
            for mode in MODES:
                key = name, mode
                area = regions[mode]
                q, v, total = bands.pop(key, []), pieces.pop(key, []), totals.pop(key)
                self.assertEqual((int(total['bands']), int(total['pieces'])), (len(q), len(v)))
                outer = self.partition(q, cuts, answers, area, 'band')
                inner = self.partition(v, cuts, answers, area, 'piece')
                values = defaultdict(set)
                for pt, i in inner.items():
                    self.assertEqual(int(v[i-1]['band']), outer[pt])
                    values[i].add(answers[pt])
                costs = defaultdict(set)
                union, count = None, 0
                for i, r in enumerate(v, 1):
                    b, = values[i]
                    self.assertTrue(direct.accepts(zone(r), *edges(r)))
                    self.assertEqual(direct.truth(t, *edges(r)), b)
                    self.assertEqual(r['feasible'], str(int(b is not None)))
                    self.check_decision(r, t, b)
                    if b is not None:
                        count += 1
                        union = (union or 0) | b
                        for tab, pool in self.pools.items():
                            costs[tab].add(least(pool, b))
                state = 'impossible history' if not area else 'impossible target' if not count else 'possible'
                self.assertEqual(total['state'], state)
                self.assertEqual(int(total['feasible_pieces']), count)
                self.check_decision(total, t, union)
                for tab in self.pools:
                    found = [c for c in COSTS if c in costs[tab]]
                    self.assertEqual(total[tab+'_costs'].split(), found)
                    self.assertEqual(total[tab], found[-1] if found else '')
                if union is None:
                    self.assertEqual((total['minus'], total['plus']), ('', ''))
                else:
                    self.assertEqual(sum(direct.accepts(zone(r), *edges(total)) for r in v), 1)
                    self.assertEqual(direct.truth(t, *edges(total)), union)
        self.assertFalse(bands or pieces or totals)

    def test_all_calibration_assignments(self):
        pending = {}
        for r in examples():
            if r['mode'] in ('paired', 'separate'):
                for i, s in enumerate(archived()[r['scenario']][0], 1):
                    key = point(r), i
                    self.assertNotIn(key, pending)
                    pending[key] = s, edges(r)
        for r in rows('assignments'):
            s, pair = pending.pop((point(r), int(r['pair'])))
            self.assertEqual(edges(r), pair)
            x, y = F(r['x_plus']), F(r['x_minus'])
            if r['mode'] == 'paired':
                self.assertEqual(x, y)
            for raw, side, ans in ((x, 'plus', s.forward), (-y, 'minus', s.backward)):
                self.assertTrue(s.lo <= (raw if side == 'plus' else -raw) <= s.hi)
                self.assertEqual(F(r['lag_'+side]), -H if raw == H else raw)
                self.assertEqual(direct.direction(raw, *pair), ans.direction)
                error = direct.distance(raw, ans.ell)
                self.assertEqual(error, F(r['error_'+side]))
                self.assertLessEqual(error, ans.eta)
        self.assertFalse(pending)

    def test_possible_true_offsets(self):
        found = defaultdict(list)
        for r in rows('offsets'):
            parts = found[point(r)]
            self.assertEqual(int(r['part']), len(parts)+1)
            parts.append(span(r))
        for r in examples():
            _, t = archived()[r['scenario']]
            expected_parts = prior.possible_offsets(t.nu, *edges(r), t.direction, t.ell, t.eta)
            self.assertEqual(found.pop(point(r), []), expected_parts)
            self.assertEqual(bool(r['profile']), bool(expected_parts))
        self.assertFalse(found)

    def test_each_use_of_a_witness_and_its_reverse(self):
        pending, usage = {}, defaultdict(list)
        for r in examples():
            if r['profile']:
                _, t = archived()[r['scenario']]
                bits = direct.truth(t, *edges(r))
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
                errors = direct.distance(x, t.ell), direct.distance(y, t.ell)
                self.assertEqual(errors, (F(r['error_a']), F(r['error_b'])))
                self.assertLessEqual(max(errors), t.eta)
                for lag in (x, y):
                    self.assertEqual(direct.direction(lag, *edges_here), t.direction)
            verify(self, r, keys)
        self.assertFalse(usage)

    def test_order_changes_at_strict_limits(self):
        items = {(r['scenario'], r['mode']): r for r in rows('summary')}
        for n in (22, 1893):
            name = 'fixed-'+str(n)
            original = mask(items[name, 'paired'])
            changed = mask(items[name+'-above', 'paired'])
            self.assertEqual(set(changed[0])-set(original[0]), {n})
            self.assertTrue(set(original[0]) < set(changed[0]))
            self.assertEqual(changed[1:], original[1:])
            self.assertEqual(mask(items[name, 'closed']), original)
        for key in ('A-paired', 'B-paired'):
            exact = items[key, 'paired']
            self.assertEqual(exact['signed'], '2' if key == 'A-paired' else '1')
            self.assertEqual(items[key, 'separate']['signed'], 'fail' if key == 'A-paired' else '4')
            self.assertEqual((exact['hidden'], exact['known']),
                             ('4', '4') if key == 'A-paired' else ('2', '1'))

    def test_cases_with_changed_pointwise_answers(self):
        items = {(r['scenario'], r['mode']): r for r in rows('summary')}
        self.assertEqual(Counter(r['state'] for r in rows('summary') if r['mode'] == 'paired'),
                         {'possible': 39, 'impossible history': 8, 'impossible target': 4})
        for name in archived():
            a, b = items[name, 'paired'], items[name, 'bounds']
            self.assertEqual((a['state'], mask(a)), (b['state'], mask(b)))
            if a['state'] == 'possible':
                for mode in ('separate', 'closed'):
                    relaxed = items[name, mode]
                    self.assertEqual(relaxed['state'], 'possible')
                    for x, y in zip(mask(a), mask(relaxed), strict=True):
                        self.assertLessEqual(set(x), set(y))
        self.assertEqual(items['B-ordered', 'paired']['signed_costs'], '1 4')
        self.assertEqual(items['B-ordered', 'bounds']['signed_costs'], '0 1 4')
        self.assertEqual(items['B-impossible', 'closed']['signed'], '0')
        self.assertEqual(items['B-exact', 'closed']['signed'], '4')

    def test_all_rows_accessible(self):
        expected_rows = dict(geometry=7, circulation=6, profiles=189, groups=3344, by_map=8976, known=348,
                             cases=51, steps=76, windows=231, bands=181, pieces=424, assignments=414,
                             offsets=640, results=2080, witnesses=203, summary=204)
        names = {p.stem for p in BASE.glob('*.csv')}
        self.assertEqual({name: len(rows(name)) for name in names}, expected_rows)
        self.assertEqual(sum(expected_rows.values()), 17374)
        self.assertEqual(sum(len(ids(r['witnesses'])) for r in rows('results')), 5883)
        for r in chain.from_iterable(rows(name) for name in names):
            self.assertNotIn(None, r)
            self.assertNotIn(None, r.values())


if __name__ == '__main__':
    unittest.main()
