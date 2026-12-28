"""R428. Independent archive and proof checks. No production imports."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import chain, product
import unittest

from tests import ring_lag_joint_cycles as proof
from tests import test_ring_coexist_archive as coexist
from tests import test_ring_hidden_archive as hidden
from tests.test_ring_alignment_archive import SCOPES, scope
from tests.test_ring_arrows_archive import eligible
from tests.test_ring_clearance_archive import directions
from tests.test_ring_coexist_archive import tag
from tests.test_ring_components_archive import orders
from tests.test_ring_consistent_archive import coefficients
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_intervals_archive import numbers, verify
from tests.test_ring_lag_archive import known, selected
from tests.test_ring_lag_plan_archive import COUNTS, D, H, NUMBERS, W, least, report
from tests.test_ring_order_archive import ids, records

BASE = DOCS/'r428'
MODES = ('value', 'reading', 'sign', 'joint', 'hidden')
OPTIONS = proof.graph.OPTIONS
unpack = proof.graph.unpack


def rows(name):
    with (BASE/(name+'.csv')).open(newline='') as stream:
        yield from csv.DictReader(stream)


def direction(t):
    return 'zero' if not t else 'positive' if t > 0 else 'negative'


def true_offsets(row):
    return F(row['lag_a']), F(row['lag_b'])


def distance(x, y):
    return min(abs(x-y+k*D) for k in (-1, 0, 1))


class Continuum(unittest.TestCase):
    def test_all_rank_changes_are_covered(self):
        prior = proof.prior
        self.assertEqual((len(prior.levels()), len(prior.lines()), len(prior.roots()),
                          len(prior.centers())), (41, 32, 9, 217))
        self.assertEqual((DOCS/'r427/bounds.tsv').read_text(), prior.bounds_text())
        # p + q = 3w where the two candidate widths exchange order.
        self.assertTrue({(3, 1, 1), (-3, 1, 1), (0, -1, 1)} <= set(prior.lines()))
        levels = set(prior.levels())
        for fixed in range(-2, 3):
            self.assertIn((fixed, 0, 0), levels)
        # Every relevant lag endpoint and its negative in units of w.
        for i, j in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            for k in range(-3, 4):
                self.assertIn((k, i, j), levels)

    def test_point_cells_keep_an_inward_neighbor(self):
        for a, b, v in proof.prior.triples():
            scale, u, z, bound = proof.graph.scaled(a, b, v)
            atoms = proof.prior.atoms(scale, u, z, bound)
            self.assertEqual(atoms[0].lo, -bound)
            self.assertEqual(atoms[-1].hi, bound)
            self.assertEqual(atoms[-1].point, v < H)
            self.assertEqual(sum(t.sign == 0 for t in atoms), 1)
            for i, cell in enumerate(atoms):
                if not cell.point or not cell.sign:
                    continue
                near = atoms[i-cell.sign]
                self.assertFalse(near.point)
                self.assertEqual(near.sign, cell.sign)
                self.assertFalse(cell.first & ~near.first or cell.second & ~near.second)

    def test_all_contacts_and_infima(self):
        stats, states = Counter(), Counter()
        for point in proof.prior.triples():
            t = proof.solve(*point)
            stats.update(triples=1, pairs=t.previous.pairs, same=t.same_sign_pairs,
                         feasible=t.feasible_pairs, radii=len(t.pieces()))
            states['absent'] += 28-t.previous.sign.bit_count()
            used = 0
            for r, closed, bits in t.changes:
                self.assertFalse(used & bits)
                self.assertTrue(0 <= r <= W/4)
                self.assertFalse(r and closed)
                states[r > 0, closed] += bits.bit_count()
                used |= bits
            self.assertEqual(used, t.previous.sign)
            self.assertEqual(t.decisions(0)[3], t.previous.value)
            for radius in (point[2]/2, H):
                self.assertEqual(t.decisions(radius)[3], t.previous.sign)
            if not point[2]:
                self.assertFalse(t.previous.hidden)
        self.assertEqual(stats, dict(triples=3221, pairs=701296, same=339141,
                                     feasible=333386, radii=9967))
        self.assertEqual(states, {'absent': 39920, (False, True): 50208,
                                  (False, False): 20, (True, False): 40})

    def test_every_minimal_gap_by_rank(self):
        expected = set()
        for i, (a, b, v) in enumerate(proof.prior.triples(), 1):
            t = proof.solve(a, b, v)
            self.assertEqual(t.previous.sign ^ t.previous.value,
                             sum({bit for bit, _, _ in t.gaps}))
            # Predictions use only edge order and comparison with the bound.
            gaps = set()
            for n, p, q in ((1425, -a, -b), (177, b, a)):
                if v <= W or not W < q <= p < H or p != q and (v > q or v > 3*W-p):
                    continue
                bit = 1 << OPTIONS.index(('all', n))
                limits = [(-W, q-H), (p-W, W)]
                if p == q and v > 3*W-p:
                    limits.append((p-3*W, p-3*W))
                if p == q and v > p:
                    limits.append((p, p))
                r = min(y-x for x, y in limits)/2
                self.assertIn((r, False, bit), t.changes)
                for x, y in limits:
                    gaps.add((bit, x, y))
                    expected.add((i, a, b, v, n, 'all', direction(x), x, y, (y-x)/2, int(y-x == 2*r)))
            self.assertEqual(set(t.gaps), gaps)
        self.assertEqual(len(expected), 152)
        self.assertEqual(Counter((e[6], e[7] == e[8]) for e in expected),
                         {(s, b): 16 if b else 60 for s, b in product(('negative', 'positive'), (0, 1))})
        for row in rows('gaps'):
            expected.remove((int(row['bound']), F(row['a']), F(row['b']), F(row['nu']),
                             int(row['geometry']), row['choice'], row['direction'], F(row['left']),
                             F(row['right']), F(row['half_gap']), int(row['shortest'])))
        self.assertFalse(expected)

    def test_onset_table_and_earlier_limits(self):
        points = list(proof.prior.triples())
        pending = set(product(range(1, len(points)+1), COUNTS))
        for row in rows('onsets'):
            i, k = int(row['bound']), row['choice']
            pending.remove((i, k))
            point = tuple(F(row[f]) for f in ('a', 'b', 'nu'))
            self.assertEqual(point, points[i-1])
            t = proof.solve(*point)
            for n in NUMBERS:
                expect = next((('≥' if c else '>')+str(r) for r, c, bits in t.changes
                               if n in unpack(bits, k)), 'never')
                self.assertEqual(row[f'g{n}'], expect)
            for label in ('value', 'sign', 'hidden'):
                self.assertEqual(tuple(ids(row[label])), unpack(getattr(t.previous, label), k))
        self.assertFalse(pending)

    def test_five_instruments_and_intersection(self):
        totals = Counter()
        for a, b, v in proof.prior.triples():
            t = proof.solve(a, b, v)
            for eta in t.pieces():
                x, r, s, j, h = t.decisions(eta)
                self.assertFalse(x & ~j or j & ~(r & s) or (r | s) & ~h)
                self.assertEqual(r & s, s if eta else x)
                self.assertIn(j, (s, x))
                if v <= W:
                    self.assertEqual(x, s)
                else:
                    self.assertEqual(s, h)
                # Both true offsets must work simultaneously. Compare against
                # the two inequalities on the original center endpoints.
                extra = tuple(n for n, lo, hi in ((177, -b, -a), (1425, a, b))
                              if eta > 0 and W < v and lo >= max(v-3*W, 2*eta-H)
                              and hi <= min(-v, -W-2*eta))
                self.assertEqual((s & r) ^ j, sum(1 << OPTIONS.index(('all', n)) for n in extra))
                totals.update(reading=(r ^ j).bit_count(), sign=(s ^ j).bit_count(),
                              intersection=len(extra), exact=(j ^ x).bit_count())
        self.assertEqual(totals, dict(reading=8008, sign=140, intersection=80, exact=120))

    def test_profiles_and_nesting(self):
        self.assertEqual((BASE/'cases.tsv').read_text(), proof.cases_text())
        self.assertEqual(len(proof.profiles()), 35)
        masks = set()
        for bits in proof.profiles():
            for mask in bits:
                choices = [unpack(mask, k) for k in COUNTS]
                self.assertTrue(all(set(m) >= set(n) for m, n in zip(choices, choices[1:])))
                masks.update(choices)
        self.assertEqual(len(masks), 11)
        self.assertEqual(masks, {numbers(r) for r in rows('groups')})
        self.assertEqual(masks, {numbers(r) for r in rows('results') if r['mode'] == 'joint'})


class Inventory(unittest.TestCase):
    def test_inputs_and_tables(self):
        for name, digest in (
            ('PLAN.md', '1a22c321bf9bd040bd74775bf17d047cb85ba7b1d1e033e5d2ab3a9ff2820683'),
            ('inputs.sha256', 'da69bd7d5bcbf4f51e8825c3726435e473c45ae811da08034402ee0791ee3add')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for _, p in manifest})), (1254, 1254))
        for digest, path in manifest:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)
        prior = [len(table(p.stem, 427)) for p in (DOCS/'r427').glob('*.csv')]
        new = [sum(1 for _ in rows(p.stem)) for p in BASE.glob('*.csv')]
        self.assertEqual((len(prior), sum(prior), len(new), sum(new)), (13, 25039, 13, 19711))

    def test_same_orders_and_exclusions(self):
        self.assertEqual(Counter((r['problem'], r['group']) for r in table('readings', 395)),
                         {('pairs', 'alert'): 146, ('pairs', 'accurate'): 1023, ('pairs', 'other'): 1831,
                          ('original', 'alert'): 100, ('original', 'accurate'): 138,
                          ('original', 'open'): 2, ('original', 'unchanged'): 10})
        self.assertEqual(len(orders()), 31230)
        self.assertEqual(Counter(r['problem'] for r in orders().values() if r['circulation_link']),
                         {'pairs': 377, 'original': 49})
        self.assertEqual(list(rows('geometry')), table('geometry', 427))
        retained = set()
        for row in rows('geometry'):
            n = int(row['geometry'])
            self.assertEqual(tuple(ids(row['drawings'])), hidden.geometry()[n])
            self.assertEqual(int(row['known_x']), int(n in known()))
            for i in ids(row['order_ids']):
                self.assertEqual(directions(orders()[i]), hidden.geometry()[n])
                self.assertEqual(orders()[i]['problem'], 'pairs')
                retained.add(i)
        self.assertEqual(len(retained), 66)
        self.assertEqual({i for i in retained if orders()[i]['circulation_link']},
                         {13285, 16435, 19375})

    def test_signed_products_and_reversal(self):
        self.assertEqual(list(rows('circulation')), table('circulation', 427))
        todo = set(product((13285, 16435, 19375), ('1/1', '1/2')))
        for row in rows('circulation'):
            order = int(row['order'])
            todo.remove((order, row['product']))
            o = orders()[order]
            self.assertEqual((o['case'], o['order'], o['geometry']), ('narrow', 'same', '1425'))
            self.assertEqual(o['circulation_link'], row['link'])
            for k, side in enumerate(('facing', 'far')):
                family = row['product'].split('/')[k]
                values, = [coexist.read(t['values']) for t in coexist.block('families', tag(o), side)
                           if t['kind'] == 'joint' and t['family'] == family]
                self.assertEqual(len(values), 16)
                for x, (base, cost) in zip(values, coexist.radii(tag(o), side), strict=True):
                    self.assertLessEqual(abs(x-base), 4*cost)
                target = F(row[side+'_mm2_s'])
                for group in ('alert', 'accurate'):
                    source = records('pairs')[int(o[group])]
                    i, j = (divmod(int(source[t]), 5)[k] for t in ('first', 'second'))
                    for u, v, change in ((i, j, target), (j, i, -target)):
                        weights = coefficients(u, v)
                        self.assertEqual(coexist.dot([weights[t] for t in coexist.NAMES], values), change)
        self.assertFalse(todo)

    def test_all_prior_selections(self):
        todo = {(name, i): r for name in ('results', 'examples')
                for i, r in enumerate(table(name, 427), 1)}
        self.assertEqual(len(todo), 1344)
        stats = Counter()
        for row in rows('controls'):
            src = todo.pop((row['source'], int(row['row'])))
            point = report(row)
            key, mode = row['choice'], row['mode']
            self.assertEqual((point, key, mode, row['earlier']),
                             (report(src), src['choice'], src['mode'], src['geometries']))
            answers = proof.solve(*point[:3]).decisions(point[3])
            self.assertEqual(unpack(answers[MODES.index(mode)], key), numbers(src))
            joint = unpack(answers[3], key)
            self.assertEqual(tuple(ids(row['joint'])), joint)
            if joint == numbers(src):
                label = 'equal'
            elif mode == 'value':
                self.assertLess(set(numbers(src)), set(joint))
                label = 'superset'
            else:
                self.assertLess(set(joint), set(numbers(src)))
                label = 'subset'
            self.assertEqual(row['joint_relative_to_earlier'], label)
            stats[label] += 1
        self.assertFalse(todo)
        self.assertEqual(stats, dict(equal=1187, subset=151, superset=6))

    def test_all_matchings_and_covers(self):
        self.assertEqual(list(rows('groups')), table('groups', 427))
        todo = set(product(SCOPES, {numbers(r) for r in rows('results')}))
        self.assertEqual(len(todo), 968)
        for row in rows('groups'):
            key, mask = scope(row), numbers(row)
            todo.remove((key, mask))
            pool, found = eligible(*key[:3]), selected(key, mask)
            hidden.Conflicts.counts(self, row, pool, 'eligible_')
            hidden.Conflicts.counts(self, row, found)
            hidden.Conflicts.certificates(self, row, found)
            self.assertEqual(row['status'], 'no link' if not pool else 'match' if found else 'separated')
            self.assertEqual(int(row['maps']), len({tag(orders()[i]) for i in found}))
            self.assertEqual(row['orders'], row['comparisons'])
            if key[0] == 'original':
                self.assertFalse(found)
            if not pool:
                self.assertEqual((row['case'], row['measurement']), ('upper', 'combined'))
        self.assertFalse(todo)
        self.assertEqual(Counter(r['status'] for r in rows('groups')),
                         {'match': 231, 'separated': 649, 'no link': 88})


class Archive(unittest.TestCase):
    def test_selections_and_minima(self):
        refs = {str(i): p for i, p in enumerate(proof.profiles().values(), 1)}
        seen = set()
        for row in chain(rows('results'), rows('examples')):
            p, key, mode = report(row), row['choice'], row['mode']
            if row['profile']:
                self.assertEqual((row['report'], p), ('profile', refs[row['profile']]))
            bits = proof.solve(*p[:3]).decisions(p[3])
            self.assertIn(bits, proof.profiles())
            self.assertEqual(numbers(row), unpack(bits[MODES.index(mode)], key))
            seen.add((row['report'], row['profile'], p, key, mode))
        samples = {t[:3] for t in seen}
        self.assertEqual(len(samples), 108)
        self.assertEqual(seen, {(*p, k, m) for p, k, m in product(samples, COUNTS, MODES)})
        self.assertEqual({p[1] for p in samples if p[1]}, refs.keys())
        pools = {'hidden_x': set(NUMBERS), 'known_x': known(), 'combined': {1425}}
        todo = set(product(samples, pools))
        for row in rows('minimum'):
            p, label = report(row), row['comparison']
            todo.remove(((row['report'], row['profile'], p), label))
            bits = proof.solve(*p[:3]).decisions(p[3])
            for k, mask in zip((*MODES, 'intersection'), (*bits, bits[1] & bits[2]), strict=True):
                self.assertEqual(row[k], least(pools[label], mask))
        self.assertFalse(todo)

    def test_first_costs_by_map_and_overall(self):
        first = {}
        for key in SCOPES:
            present = {int(orders()[i]['geometry']) for i in selected(key, NUMBERS)}
            have_link = bool(eligible(*key[:3]))
            for i, bits in enumerate(proof.profiles(), 1):
                costs = tuple(least(present, m) if have_link else 'no link' for m in bits)
                first.setdefault((key, *costs), i)
        self.assertEqual(len(first), 329)
        for row in rows('transitions'):
            key = scope(row), *(row[m] for m in MODES)
            self.assertEqual(str(first.pop(key)), row['first_profile'])
        self.assertFalse(first)

    def test_first_differences(self):
        first = {}
        for i, (x, r, s, j, h) in enumerate(proof.profiles(), 1):
            tests = dict(value=x, joint_not_value=j & ~x, reading_not_joint=r & ~j,
                         sign_not_joint=s & ~j, intersection_not_joint=r & s & ~j,
                         hidden_not_joint=h & ~j, absent=~h)
            for label, bits in tests.items():
                for pos, option in enumerate(OPTIONS):
                    if bits & (1 << pos):
                        first.setdefault((*option, label), str(i))
        todo = set(OPTIONS)
        for row in rows('differences'):
            option = row['choice'], int(row['geometry'])
            todo.remove(option)
            for label in tests:
                self.assertEqual(row[label], first.pop((*option, label), ''))
        self.assertFalse(todo or first)

    def test_all_witnesses_and_each_use(self):
        usage = defaultdict(list)
        for row in chain(rows('results'), rows('examples')):
            for n, i in zip(numbers(row), ids(row['witnesses']), strict=True):
                usage[i].append((report(row), row['mode'], n, row['choice']))
        self.assertEqual(sum(map(len, usage.values())), 9523)
        self.assertEqual(set(usage), set(range(1, 1494)))
        counts = Counter()
        for row in rows('witnesses'):
            x, y = true_offsets(row)
            keys = set()
            for (a, b, v, r), mode, n, key in usage.pop(int(row['id'])):
                keys.add(key)
                self.assertEqual((int(row['geometry']), *(F(row[t]) for t in ('delta', 'a', 'b', 'lag'))),
                                 (n, D, a, b, v))
                if mode in ('value', 'reading', 'joint'):
                    ell = F(row['ell'])
                    self.assertTrue(-H <= ell < H)
                    self.assertLessEqual(max(distance(x, ell), distance(y, ell)), 0 if mode == 'value' else r)
                else:
                    self.assertEqual(row['ell'], '')
                if mode in ('sign', 'joint'):
                    self.assertEqual(direction(x), direction(y))
                if x != y:
                    counts[mode] += 1
            verify(self, row, keys)
        self.assertFalse(usage)
        self.assertEqual(counts, dict(sign=1041, hidden=145, reading=96, joint=15))

    def test_worked_records(self):
        prior = {r['report']: r for r in table('worked', 427)}
        seen = set()
        for row in rows('worked'):
            name = row['report']
            seen.add(name)
            if name in prior:
                previous = prior.pop(name)
                self.assertEqual(previous, {k: row[k] for k in previous})
            verify(self, row, {row['choice']})
            x, y = true_offsets(row)
            ell, eta, v = map(F, (row['ell'], row['eta'], row['lag']))
            self.assertTrue(-H <= ell < H)
            self.assertLessEqual(max(distance(x, ell), distance(y, ell)), eta)
            self.assertEqual((row['sign_a'], row['sign_b'], row['reading_sign']),
                             tuple(map(direction, (x, y, ell))))
            joint = direction(x) == direction(y)
            self.assertEqual(int(row['joint']), int(joint))
            if joint:
                bits = proof.solve(F(row['a']), F(row['b']), v).decisions(eta)[3]
                self.assertIn(int(row['geometry']), unpack(bits, row['choice']))
            if name == 'outside-opposite':
                self.assertTrue(ell > v and max(x, y) < 0)
            if name == 'seam':
                self.assertEqual([F(row[f'far_{k}'])-F(row[f'facing_{k}']) for k in 'ab'], [H, -H])
                self.assertEqual((x, y, distance(x, ell)), (-H, -H, eta))
        self.assertFalse(prior)
        self.assertEqual(len(seen), 16)


class Report(unittest.TestCase):
    def test_all_map_joint_rule(self):
        for a, b, v in proof.prior.triples():
            t = proof.solve(a, b, v)
            for eta in t.pieces():
                joint = t.decisions(eta)[3]
                for label, pool in (('hidden', set(NUMBERS)), ('known', known()), ('combined', {1425})):
                    signed = label == 'combined'
                    refine = label != 'hidden' and 0 < v <= W
                    extra = False
                    if label != 'hidden' and v > W:
                        for lo, hi in (((a, b),) if signed else ((a, b), (-b, -a))):
                            if not eta and -H < lo == hi < -W:
                                extra = True
                            if v-3*W <= lo and hi <= -v and 2*eta-H <= lo and hi <= -W-2*eta:
                                extra = True
                    if not v or a == b == 0 or signed and 0 <= a <= b <= W:
                        result = '0'
                    elif -W <= a <= b <= 0:
                        result = '1'
                    elif 0 <= a <= b <= W or refine and -W <= a <= b <= W:
                        result = '2'
                    elif a == b and abs(a) == H or signed and a >= W or refine or extra:
                        result = '4'
                    else:
                        result = 'fail'
                    self.assertEqual(least(pool, joint), result, (label, a, b, v, eta))

    def test_two_examples_and_outer_endpoints(self):
        # Value, reading, sign, joint, hidden, separate intersection.
        expected = dict(outer_exact='44x4x4', outer_below='4xx4xx', outer_equal='4xx4xx',
                        outer_above='4xxxxx', outer_both='4xxxxx', outer_looser='xxxxxx',
                        central_zero='000000', central_exact='2222x2', central_positive='2x22x2',
                        central_full='2x22x2', central_above='xxxxxx', largest_equal='4xx4xx',
                        largest_above='4xxxxx', both_touches='4xxxxx')
        for r in rows('minimum'):
            name = r['report'].replace('-', '_')
            if name in expected and r['comparison'] == 'combined':
                costs = ''.join(r[k] for k in (*MODES, 'intersection')).replace('fail', 'x')
                self.assertEqual(costs, expected.pop(name))
        self.assertFalse(expected)

    def test_illustrated_gap_and_exact_counts(self):
        data = {r['report']: r for r in rows('worked')}
        t = proof.solve(F('-.35'), F('-.25'), F('.25'))
        self.assertEqual({(x, y) for _, x, y in t.gaps}, {(-W, F('-.15')), (F('.15'), W)})
        for name, x, y in (('negative', '-.1495', '-.2005'), ('positive', '.2005', '.1495')):
            r = data[name]
            self.assertEqual(true_offsets(r), (F(x), F(y)))
            self.assertEqual((F(x)+F(y))/2, F(r['ell']))
            self.assertEqual(abs(F(x)-F(y))/2, F('.0255'))
            self.assertEqual((r['steps_a'], r['gaps_a']), ('0 2 0 -1', '1 1 1 1'))
        self.assertEqual(data['negative']['start_a'], '-1 0')
        lower = data['central-lower']
        self.assertEqual(true_offsets(lower), (F('.0005'),)*2)
        self.assertEqual((lower['gaps_a'], lower['gaps_b']), ('2 1 2 1', '2 1 1 2'))
        self.assertEqual((data['two-exact']['gaps_a'], data['two-exact']['gaps_b']),
                         ('1 2 2 1', '1 1 1 1'))

    def test_unseen_horizontal_position(self):
        # The reflected geometry occurs on only six maps. Check both residual sets.
        expected = {'outer-equal': ((1425, 1577), (1577,)), 'reflected-equal': ((177, 481), (481,))}
        groups = {numbers(r): r for r in rows('groups') if r['case'] == 'all'
                  and r['horizontal'] == 'hidden' and r['measurement'] == 'position'
                  and r['problem'] == 'pairs'}
        for row in rows('examples'):
            name, mode = row['report'], row['mode']
            if name in expected and row['choice'] == 'all' and mode in ('sign', 'joint'):
                mask = expected[name][mode == 'joint']
                self.assertEqual(numbers(row), mask)
                count = sum(6 if n == 177 else 10 for n in mask)
                for key in ('comparisons', 'disjoint'):
                    self.assertEqual(int(groups[mask][key]), count)
