"""R426. Check every table from absolute marks, earlier records and directed cycles."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import chain, product
import unittest

from tests import ring_lag_arc_cycles as proof
from tests import ring_lag_arc_sweep as sweep
from tests import test_ring_coexist_archive as coexist
from tests import test_ring_hidden_archive as hidden
from tests.test_ring_alignment_archive import SCOPES, scope
from tests.test_ring_arrows_archive import eligible, grouped
from tests.test_ring_clearance_archive import directions
from tests.test_ring_coexist_archive import CASES, tag
from tests.test_ring_components_archive import orders
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_intervals_archive import numbers, record, verify
from tests.test_ring_lag_archive import inventory, known, selected
from tests.test_ring_order_archive import ids
from tests.test_ring_signs_archive import absolute

BASE = DOCS/'r426'
D, H = F(4, 5), F(2, 5)
MODES = ('exact', 'union', 'arc')
COST = ('0', '1', '2', '4')


def rows(name):
    with (BASE/(name+'.csv')).open(newline='') as stream:
        yield from csv.DictReader(stream)


def report(row):
    return tuple(F(row[k]) for k in ('a', 'b', 'ell', 'eta'))


def center(row):
    return F(row['a']), F(row['b'])


@cache
def totals():
    return {(numbers(r), r['measurement'], r['horizontal']): r for r in rows('groups')
            if r['case'] == 'all' and r['problem'] == 'pairs'}


def least(pool, bits):
    return next((cost for cost, key in zip(COST, proof.COUNTS, strict=True)
                 if pool.isdisjoint(proof.unpack(bits, key))), 'fail')


class Continuum(unittest.TestCase):
    def test_cycles_from_absolute_marks(self):
        self.assertEqual((len(inventory()), sum(map(len, inventory().values()))), (39, 207))
        self.assertEqual(len(proof.sources()), 208)
        self.assertEqual(len(proof.sources())*len(proof.TARGETS)**2, 16848)
        self.assertEqual(len(proof.CYCLES), 20)
        self.assertEqual(Counter(map(len, proof.local().values())), {0: 414, 2: 77, 3: 13})
        self.assertEqual((len(proof.candidates()), len(proof.clauses()), len(proof.forms())),
                         (766, 114, 72))
        for _, i, j, k in proof.forms():
            self.assertFalse(i*j)
            self.assertLessEqual(max(abs(i), abs(j), abs(k)), 1)

    def test_projected_orders(self):
        self.assertEqual(len(proof.levels()), 57)
        self.assertEqual(tuple(map(len, proof.projection())), (137, 155, 189))
        paths, cells = proof.sequences()
        self.assertEqual((len(paths), cells), (217, 24873))
        self.assertEqual(len(set().union(*paths)), 1295)
        self.assertEqual((BASE/'centers.tsv').read_bytes(), proof.centers_text().encode())
        for codes, point in paths.items():
            scale, a, b = point
            cuts = proof.track(*point)[0]
            self.assertTrue(-2*scale <= a <= b <= 2*scale)
            self.assertEqual((cuts[0], cuts[-1]), (-4*scale, 4*scale))
            exact, spans = proof.grid(codes)
            self.assertEqual(len(exact), 2*len(cuts)-1)
            for t in cuts:
                if t <= 0:
                    self.assertEqual(exact[2*cuts.index(t)], exact[2*cuts.index(t+4*scale)])
            for i, line in enumerate(spans):
                # A contact cannot introduce a new solution. A single open
                # cell cannot require two different true offsets.
                inner = exact[2*i+1]
                self.assertEqual((exact[2*i] | exact[2*i+2]) & ~inner, 0)
                self.assertEqual(line[i], (inner, inner))
                for j, (u, v) in line.items():
                    self.assertFalse(u & ~v)
                    if i != j:
                        for left, right in (line[j-1], spans[i+1][j]):
                            self.assertFalse(left & ~u or right & ~v)

    def test_all_profiles(self):
        outcomes, *sizes = sweep.outcomes()
        self.assertEqual(sizes, [217, 4383024, 85019380])
        self.assertEqual(len(outcomes), 500)
        self.assertEqual((BASE/'cases.tsv').read_bytes(), sweep.text().encode())
        self.assertEqual(Counter((e != u, u != r) for e, u, r in outcomes),
                         {(False, False): 74, (True, False): 201, (False, True): 20, (True, True): 205})
        for p, bits in zip(sweep.cases(), outcomes, strict=True):
            self.assertEqual(sweep.answers(*p), bits)
            exact, union, arc = bits
            self.assertFalse(exact & ~union or union & ~arc)
            for value in bits:
                sets = [set(proof.unpack(value, k)) for k in proof.COUNTS]
                self.assertTrue(sets[0] >= sets[1] >= sets[2] >= sets[3])
            if not p[3]:
                self.assertEqual((exact, exact), (union, arc))

    def test_first_differences(self):
        first = {}
        masks = set()
        for i, triple in enumerate(sweep.outcomes()[0], 1):
            for key in proof.COUNTS:
                x, y, z = [proof.unpack(value, key) for value in triple]
                masks.update((x, y, z))
                for n in proof.NUMBERS:
                    label = ('exact' if n in x else 'union_only' if n in y else
                             'arc_only' if n in z else 'absent')
                    first.setdefault((key, n, label), i)
        self.assertEqual(len(masks), 40)
        self.assertEqual({numbers(t) for t in rows('groups')}, masks)
        todo = set(proof.OPTIONS)
        seen = Counter()
        for row in rows('differences'):
            key = row['choice'], int(row['geometry'])
            todo.remove(key)
            for label in ('exact', 'union_only', 'arc_only', 'absent'):
                self.assertEqual(row[label], str(first.get((*key, label), '')))
                seen[label] += bool(row[label])
        self.assertFalse(todo)
        self.assertEqual(seen, {'exact': 25, 'union_only': 25, 'arc_only': 17, 'absent': 28})


class Archive(unittest.TestCase):
    def test_inputs_and_tables(self):
        for name, digest in (
            ('PLAN.md', 'bcde28dcfe2dbe7041978b6e8f085d6c0a8e2e592c95c38b51d7c8b6fb17cac9'),
            ('inputs.sha256', 'f540cc2493dd6284beb50b675e117a64003986c08888edefb883e0afad2e34b3')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for h, p in manifest})), (1189, 1189))
        for digest, path in manifest:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)
        prior = [len(table(t.stem, 425)) for t in (DOCS/'r425').glob('*.csv')]
        current = [sum(1 for _ in rows(t.stem)) for t in BASE.glob('*.csv')]
        self.assertEqual((len(prior), sum(prior)), (11, 49530))
        self.assertEqual((len(current), sum(current)), (13, 44371))

    def test_eligible_orders(self):
        self.assertEqual(Counter((r['problem'], r['group']) for r in table('readings', 395)),
                         {('pairs', 'alert'): 146, ('pairs', 'accurate'): 1023, ('pairs', 'other'): 1831,
                          ('original', 'alert'): 100, ('original', 'accurate'): 138,
                          ('original', 'open'): 2, ('original', 'unchanged'): 10})
        self.assertEqual(len(orders()), 31230)
        self.assertEqual(Counter(r['problem'] for r in orders().values() if r['circulation_link']),
                         {'pairs': 377, 'original': 49})
        todo = set().union(*(grouped()[case, 15] for case in CASES))
        self.assertEqual(len(todo), 66)
        self.assertEqual(list(rows('geometry')), table('geometry', 425))
        for r in rows('geometry'):
            n = int(r['geometry'])
            self.assertEqual(tuple(ids(r['drawings'])), hidden.geometry()[n])
            self.assertEqual(int(r['known_x']), int(n in known()))
            for i in ids(r['order_ids']):
                todo.remove(i)
                self.assertEqual(directions(orders()[i]), hidden.geometry()[n])
                self.assertEqual(orders()[i]['problem'], 'pairs')
        self.assertFalse(todo)

    def test_substitute_signed_links(self):
        self.assertEqual(list(rows('circulation')), table('circulation', 425))
        links = {13285: '76', 16435: '76', 19375: '69'}
        todo = set(product(links, ('1/1', '1/2')))
        for r in rows('circulation'):
            i = int(r['order'])
            todo.remove((i, r['product']))
            o = orders()[i]
            self.assertEqual((o['case'], o['products']), ('narrow', '1/1 1/2'))
            self.assertEqual((o['order'], o['circulation_link']), (r['orientation'], links[i]))
            for side, family in zip(('facing', 'far'), r['product'].split('/'), strict=True):
                values, = [coexist.read(line['values']) for line in coexist.block('families', tag(o), side)
                           if line['kind'] == 'joint' and line['family'] == family]
                self.assertEqual(len(values), 16)
                for value, (mid, cost) in zip(values, coexist.radii(tag(o), side), strict=True):
                    self.assertLessEqual(abs(value-mid), 4*cost)
                u, v = (coexist.reading(tag(o), int(o[k]), side, values) for k in ('alert', 'accurate'))
                self.assertEqual(F(r[side+'_mm2_s']), u)
                self.assertEqual(u, v if o['order'] == 'same' else -v)
        self.assertFalse(todo)

    def test_all_disjoint_certificates(self):
        masks = {numbers(r) for r in rows('results')}
        todo = set(product(SCOPES, masks))
        self.assertEqual(len(todo), 3520)
        old = {(*scope(r), numbers(r)): r for r in table('groups', 425)}
        for r in rows('groups'):
            key, mask = scope(r), numbers(r)
            todo.remove((key, mask))
            pool, found = eligible(*key[:3]), selected(key, mask)
            hidden.Conflicts.counts(self, r, pool, 'eligible_')
            hidden.Conflicts.counts(self, r, found)
            hidden.Conflicts.certificates(self, r, found)
            self.assertEqual(r['status'], 'no link' if not pool else 'match' if found else 'separated')
            self.assertEqual(int(r['maps']), len({tag(orders()[n]) for n in found}))
            self.assertEqual(r['orders'], r['comparisons'])
            if key[0] == 'original':
                self.assertFalse(found)
            if not pool:
                self.assertEqual((r['case'], r['measurement']), ('upper', 'combined'))
            if (*key, mask) in old:
                self.assertEqual(old[*key, mask], r)
        self.assertFalse(todo)
        self.assertEqual(Counter(r['status'] for r in rows('groups')),
                         {'match': 961, 'separated': 2239, 'no link': 320})

    def test_every_report(self):
        refs = {str(i): p for i, p in enumerate(sweep.cases(), 1)}
        seen = set()
        for r in chain(rows('results'), rows('examples')):
            p = report(r)
            key, mode = r['choice'], r['mode']
            if r['profile']:
                self.assertEqual((r['report'], p), ('profile', refs[r['profile']]))
            expected = proof.unpack(sweep.answers(*p)[MODES.index(mode)], key)
            self.assertEqual(numbers(r), expected)
            for m, h in product(('position', 'combined'), ('known', 'hidden')):
                name = h if m == 'position' else 'signed'
                group = totals()[expected, m, h]
                self.assertEqual((r[name], r[name+'_disjoint']), (group['comparisons'], group['disjoint']))
            self.assertEqual(int(r['signed']), 3 if 1425 in expected else 0)
            seen.add((r['report'], r['profile'], p, key, mode))
        samples = {t[:3] for t in seen}
        self.assertEqual(len(samples), 559)
        self.assertEqual(seen, {(*p, k, m) for p, k, m in product(samples, proof.COUNTS, MODES)})
        self.assertEqual({p[1] for p in samples if p[1]}, refs.keys())
        pools = {'hidden_x': set(proof.NUMBERS), 'known_x': known(), 'combined': {1425}}
        todo = set(product(samples, pools))
        for r in rows('minimum'):
            p = report(r)
            group = r['comparison']
            todo.remove(((r['report'], r['profile'], p), group))
            for mode, bits in zip(MODES, sweep.answers(*p), strict=True):
                self.assertEqual(r[mode], least(pools[group], bits))
        self.assertFalse(todo)

    def test_changes_by_map(self):
        # Obtain the scope's eligible geometries from the order list itself.
        first = {}
        for key in SCOPES:
            pool = selected(key, proof.NUMBERS)
            present = {int(orders()[i]['geometry']) for i in pool}
            linked = bool(eligible(*key[:3]))
            for i, (_, union, arc) in enumerate(sweep.outcomes()[0], 1):
                transition = tuple(least(present, bits) if linked else 'no link' for bits in (union, arc))
                first.setdefault((key, *transition), i)
        self.assertEqual(len(first), 306)
        for r in rows('transitions'):
            self.assertEqual(str(first.pop((scope(r), r['union'], r['arc']))), r['first_profile'])
        self.assertFalse(first)

    def test_witnesses_and_reversal(self):
        uses = defaultdict(set)
        count = 0
        for r in chain(rows('results'), rows('examples')):
            for n, i in zip(numbers(r), ids(r['witnesses']), strict=True):
                uses[i].add((report(r), r['mode'], n, r['choice']))
                count += 1
        self.assertEqual(count, 23804)
        self.assertEqual(set(uses), set(range(1, 3352)))
        different = calls = 0
        for w in rows('witnesses'):
            choices = set()
            x, y = F(w['lag_a']), F(w['lag_b'])
            self.assertEqual(max(abs(x), abs(y)), F(w['lag']))
            different += x != y
            for (a, b, ell, eta), mode, n, key in uses.pop(int(w['id'])):
                choices.add(key)
                self.assertEqual((n, D, a, b), (int(w['geometry']), F(w['delta']), *center(w)))
                for t in (x, y):
                    self.assertLessEqual(min(abs(t-ell+k*D) for k in (-1, 0, 1)), eta)
                if mode != 'arc':
                    self.assertEqual(x, y)
                if mode == 'exact':
                    self.assertEqual(x, ell)
                calls += x != y
            verify(self, w, choices)
        self.assertFalse(uses)
        self.assertEqual((different, calls), (454, 548))

    def test_old_reports(self):
        todo = {}
        for source in (423, 424, 425):
            for name in ('examples', 'results'):
                for i, old in enumerate(table(name, source), 1):
                    if F(old['delta']) == D:
                        todo[source, name, i, old['choice']] = old
        for i, old in enumerate(table('planning', 425), 1):
            if F(old['delta']) == D:
                for key in proof.COUNTS:
                    todo[425, 'planning', i, key] = old
        self.assertEqual(Counter(k[0] for k in todo), {423: 288, 424: 2260, 425: 712})
        impossible = 0
        for row in rows('controls'):
            source, name, key = int(row['source']), row['table'], row['choice']
            old = todo.pop((source, name, int(row['row']), key))
            a, b = center(old)
            v = F(old.get('lag', old.get('nu')))
            sign = 'reported' if name == 'planning' else old.get('lag_sign', '')
            label = old.get('saved', old.get('mode', 'hidden' if sign in ('', 'hidden') else 'sign'))
            self.assertEqual((*center(row), F(row['nu']), row['lag_sign'], row['test'], row['nominal']),
                             (a, b, v, sign, label, old.get('exact_lag', '')))
            invalid = not v and sign in ('negative', 'positive')
            self.assertEqual(row['impossible'], str(int(invalid)))
            impossible += invalid
            if label == 'exact':
                answer = sweep.answers(a, b, F(row['nominal']), 0)[2]
            elif label in ('hidden', 'value'):
                answer = sweep.answers(a, b, 0, v)[2 if label == 'hidden' else 1]
            elif sign == 'zero':
                answer = sweep.answers(a, b, 0, 0)[2]
            else:
                answer = 0
                for s, direction in ((-1, 'negative'), (1, 'positive')):
                    if sign in ('reported', direction):
                        answer |= sweep.answers(a, b, s*v/2, v/2)[1 if label == 'union' else 2]
            self.assertEqual(proof.unpack(answer, key), numbers(row))
            self.assertEqual(row['geometries'], old[key if name == 'planning' else 'geometries'])
        self.assertEqual(impossible, 24)
        self.assertFalse(todo)


@cache
def section(a, b, eta):
    """Move ℓ. Test every true-offset cut and its two translates by η.

    Reconstruct the displayed intervals from truth at the contacts and in
    each intervening gap. Retain a hole even if it consists of one point.
    """
    m, u, v, r = proof.scaled(a, b, eta)
    cuts, codes = proof.track(2*m, 2*u, 2*v)
    exact, spans = proof.grid(codes)
    levels = sorted({t+j for t in cuts for j in (-2*r, 0, 2*r) if abs(t+j) <= 4*m})
    values = []
    for i in range(2*len(levels)-1):
        # All levels are even, so the midpoint is integral.
        x = (levels[i//2]+levels[(i+1)//2])//2
        point = exact[bisect_left(cuts, x)+bisect_right(cuts, x)-1]
        if r:
            i, j = bisect_right(cuts, x-2*r)-1, bisect_left(cuts, x+2*r)-1
            values.append((point, *spans[i][j]))
        else:
            values.append((point,)*3)
    if values[0] != values[-1]:
        raise ValueError('two representations of half a step')
    result = {}
    for pos, option in enumerate(proof.OPTIONS):
        for k, mode in enumerate(MODES):
            hits = [bool(t[k] & (1 << pos)) for t in values]
            bands = []
            for j in range(1, len(hits), 2):
                if not hits[j]:
                    if hits[j-1] or hits[j+1]:
                        raise ValueError('isolated admission')
                    continue
                if j == 1 or not hits[j-1]:
                    bands.append(('[' if hits[j-1] else '(')+str(F(levels[j//2], 10*m)))
                if not hits[j+1] or j+2 == len(hits):
                    bands[-1] += ','+str(F(levels[j//2+1], 10*m))+')'
            result[*option, mode] = ' '.join(bands)
    return result


class Boundaries(unittest.TestCase):
    def test_each_displayed_band(self):
        points = {(*center(r), F(r['eta'])) for r in rows('minimum')}
        self.assertEqual(len(points), 369)
        todo = set(product(points, proof.OPTIONS))
        for row in rows('ranges'):
            p = (*center(row), F(row['eta']))
            key = row['choice'], int(row['geometry'])
            todo.remove((p, key))
            for mode in MODES:
                self.assertEqual(row[mode], section(*p)[*key, mode], (p, key, mode))
        self.assertFalse(todo)

    def test_segments(self):
        points = {i: (m, a, b) for i, (m, a, b) in enumerate(proof.sequences()[0].values(), 1)}
        boundaries = {i: proof.minimal(*p) for i, p in points.items()}
        todo = set(product(points, proof.OPTIONS))
        count = 0
        for row in rows('segments'):
            i = int(row['center'])
            key = row['choice'], int(row['geometry'])
            todo.remove((i, key))
            m, a, b = points[i]
            self.assertEqual(center(row), (F(a, 5*m), F(b, 5*m)))
            self.assertEqual(row['exact'], section(*center(row), 0)[*key, 'exact'])
            extra = boundaries[i][key]
            self.assertEqual(row['cross'], ' '.join(f'[{x},{y}]' for x, y in extra))
            self.assertEqual(int(row['count']), len(extra))
            count += len(extra)
        self.assertEqual(count, 1122)
        self.assertFalse(todo)

    def test_radius_onsets(self):
        points = {(*center(r), F(r['ell'])) for r in rows('minimum')}
        self.assertEqual(len(points), 325)
        todo = set(product(points, proof.OPTIONS))
        pieces = {p: sweep.changes(*p) for p in points}
        for row in rows('onsets'):
            p = (*center(row), F(row['ell']))
            key = row['choice'], int(row['geometry'])
            todo.remove((p, key))
            bit = 1 << proof.OPTIONS.index(key)
            self.assertEqual(int(row['exact']), int(bool(pieces[p][0][2][0] & bit)))
            extra = []
            for j, mode in enumerate(('union', 'arc'), 1):
                first = next(((lo, hi) for lo, hi, bits in pieces[p] if bits[j] & bit), None)
                expected = (str(first[0]), str(int(not first[1]))) if first else ('', '')
                self.assertEqual((row[mode+'_infimum'], row[mode+'_attained']), expected)
            for lo, hi, (_, shared, both) in pieces[p]:
                if both & ~shared & bit:
                    extra.append((lo, hi))
            text = f'({extra[0][0]},{extra[-1][1]}]' if extra else ''
            self.assertEqual(row['arc_only'], text)
        self.assertFalse(todo)

    def test_tie_direction_and_wrap(self):
        step = F(1, 10**20)
        for s, y in product((-H, -H/2, 0, H/2, H), (-1, 0, 1)):
            p = (y-s+H) % D
            mark = absolute(D, p, s)[y+1]
            self.assertEqual(y-s-p-mark*D, -H)
            self.assertEqual(absolute(D, p+step, s)[y+1], mark-1)
            self.assertEqual(absolute(D, p-step, s)[y+1], mark)
            self.assertEqual(tuple(((p+H+t) % D-p+H) % D-H for t in (-step, 0, step)),
                             (H-step, -H, -H+step))

    def test_arbitrarily_small_excess(self):
        w, c = H/2, F(3, 10)
        for t in (F(1, 4000), F(1, 10**12), F(1, 10**40)):
            # The same absolute marks continue to work as t tends to zero.
            for phases, offsets, counts in (
                (((0, w-t, w+t, 2*t), (0, H+t, H-t, -2*t)), (2*t, -2*t), (2, 1, 2, 1)),
                (((0, w-t, D-c/3+t, -c), (0, H+t, c/3-t, -c)), (-c+2*t, -c-2*t), (1, 1, 1, 2)),
                (((0, w-t, w+H-t, 2*t), (0, H+t, t, -2*t)), (-H, -H), (2, 1, 1, 1)),
            ):
                self.assertEqual(tuple((q-p+H) % D-H for _, p, q, _ in phases), offsets)
                if offsets[0] == -H:
                    self.assertEqual(tuple(q-p for _, p, q, _ in phases), (H, -H))
                for reverse in (False, True):
                    first, second = record(1425, D, phases, reverse)
                    for field in ('steps', 'start', 'end'):
                        self.assertEqual(first[field], second[field])
                    self.assertEqual((first['gaps'], second['gaps']), (counts, counts))

    def test_symmetric_example_minimum(self):
        """Derive the least number directly by containment. Check each cell and contact."""
        e, w = F('.001'), H/2
        # At these center bounds there are no other relevant true-offset cuts.
        m, a, b = proof.scaled(-e, e)
        cuts = [F(t, 5*m) for t in proof.track(m, a, b)[0]]
        self.assertTrue({-H, -w, e-w, -e, 0, e, w, w+e, H-e, H} <= set(cuts))
        for x in sweep.centers(m, a, b):
            ell = F(x, 20*m)
            distances = sorted({abs(t-ell) for t in cuts if abs(t-ell) <= H} | {F(0), H})
            for eta in proof.interleave(distances):
                left, right = ell-eta, ell+eta
                negative = -w <= left <= right <= 0
                small = 0 <= left <= right <= w
                high = w+e <= left <= right <= H-e
                bridge = left < e-w and right > -e
                k = '0' if negative and not bridge else ('1' if e <= left <= right <= w
                        else '2' if negative or small or high else 'fail')
                signed = '1' if negative and bridge else k
                hidden_x = ('0' if left == right == 0 else '1' if left == right == w
                            else '2' if small or high else '4' if e-w <= left <= right <= -e else 'fail')
                answer = sweep.answers(-e, e, ell, eta)[2]
                self.assertEqual(least({1425}, answer), signed)
                self.assertEqual(least(known(), answer), k)
                self.assertEqual(least(set(proof.NUMBERS), answer), hidden_x)


class IllustratedExamples(unittest.TestCase):
    def test_plotted_limits(self):
        """Check the entire plotted lines at every change of endpoint order and in between."""
        e, w, c = F('.001'), H/2, F('.3')
        for a, b in ((-e, e), (-c, -c)):
            m, u, v = proof.scaled(a, b)
            for x in sweep.centers(m, u, v):
                ell = F(x, 20*m)
                if a == -e:
                    # Distance to the end of each separating interval.
                    shared = max(w-abs(ell), w/2-e-abs(ell-c))
                    limit = min(shared, abs(ell))
                else:
                    shared = None
                    z = abs(ell)
                    limit = min(z, abs(z-c), max(w-z, z-w/2))
                pieces = sweep.changes(a, b, ell)
                for k in ('all', 'two') if a == -e else ('all',):
                    bit = 1 << proof.OPTIONS.index((k, 1425))
                    for idx, bound in ((1, shared), (2, limit)):
                        first = next(((lo, hi == 0) for lo, hi, bits in pieces if bits[idx] & bit), None)
                        self.assertEqual(first, None if bound is None else (max(0, bound), bound < 0))

    def test_maximum_positive_interval(self):
        w = H/2
        for m, u, v in proof.sequences()[0].values():
            a, b = F(u, 5*m), F(v, 5*m)
            if not -w <= a < 0 < b <= w:
                continue
            extra = proof.minimal(m, u, v)
            for n, left, right in ((1425, w-a, H-b), (177, w+b, H+a)):
                windows = f'({w},{left}) ({right},{H})' if left <= right else f'({w},{H})'
                for choice in ('two', 'all'):
                    self.assertEqual(section(a, b, 0)[choice, n, 'exact'], f'[{-H},{-w}) '+windows)
                    self.assertEqual(extra[choice, n], ((0, 0),))

    def test_published_minima(self):
        text = (DOCS/'RING_LAG_ARC.md').read_text()
        lines = text.split('| Reading ℓ (µm) |')[1].split('\n\n')[0].splitlines()[2:]
        data = defaultdict(dict)
        for r in rows('minimum'):
            data[report(r)][r['comparison']] = r['arc']
        self.assertEqual(len(lines), 14)
        for line in lines:
            x, radius, *costs = [s.strip().replace('−', '-') for s in line.split('|')[1:-1]]
            row = data[F('-.001'), F('.001'), F(x), F(radius)]
            self.assertEqual([s.lower() for s in costs], [row[k] for k in ('hidden_x', 'known_x', 'combined')])

    def test_published_marks(self):
        text = (BASE/'REPLAY.md').read_text()
        lines = text.split('| ID | Incompatible |')[1].split('\n\n')[0].splitlines()[2:]
        data = {r['id']: r for r in rows('witnesses')}
        examples = {r['report']: dict(zip(numbers(r), r['witnesses'].split(), strict=True))
                    for r in rows('examples') if r['mode'] == 'arc' and r['choice'] == 'all'}
        names = ('left-example', 'right-example', 'half', 'cross-zero', 'same-sign',
                 'positive-extra', 'negative-extra', 'fixed-past-wrap')
        for name, line in zip(names, lines, strict=True):
            i, left, right, offsets, start, steps, gaps = [s.strip().replace('−', '-')
                                                            for s in line.split('|')[1:-1]]
            self.assertEqual(examples[name][1425], i)
            row = data[i]
            for side, triple, lag in zip('ab', (left, right), offsets.split(','), strict=True):
                self.assertEqual(F(row['lag_'+side]), F(lag))
                self.assertEqual([F(row[k+'_'+side]) for k in ('facing', 'far', 'shift')],
                                 list(map(F, triple[1:-1].split(','))))
                for field, values in zip(('start', 'steps', 'gaps'), (start, steps, gaps), strict=True):
                    self.assertEqual(ids(row[field+'_'+side]), list(map(int, values.split(','))))
            verify(self, row, ['all'])
