"""R425. Recompute contacts, unions, archived records and disjoint certificates."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import chain, product
import unittest

from tests import ring_exact_lag_cycles as proof
from tests import ring_exact_lag_rules as rules
from tests import ring_exact_lag_sweep as sweep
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
from tests.test_ring_lag_sign_archive import direction
from tests.test_ring_order_archive import ids
from tests.test_ring_signs_archive import absolute

MODES = ('exact', 'union', 'sign')
BASE = DOCS/'r425'


def rows(name):
    with (BASE/(name+'.csv')).open(newline='') as stream:
        yield from csv.DictReader(stream)


def report(row):
    return tuple(F(row[k]) for k in ('delta', 'a', 'b', 'exact_lag', 'nu'))


def center(row):
    return tuple(F(row[k]) for k in ('delta', 'a', 'b'))


def decode(value):
    return tuple(ids(value))


@cache
def totals():
    return {(numbers(r), r['measurement'], r['horizontal']): r for r in rows('groups')
            if r['case'] == 'all' and r['problem'] == 'pairs'}


class Continuum(unittest.TestCase):
    def test_cells_and_cycles(self):
        self.assertEqual((len(inventory()), sum(map(len, inventory().values()))), (39, 207))
        self.assertEqual(len(proof.sources()), 208)
        self.assertEqual(len(proof.sources())*len(proof.TARGETS)**2, 16848)
        self.assertEqual(len(proof.CYCLES), 20)
        self.assertEqual(Counter(map(len, proof.local().values())), {0: 802, 1: 204, 2: 2})
        self.assertEqual(proof.regions()[1], {'negative': 576, 'positive': 390})
        self.assertEqual((len(proof.forms()), len(proof.bound.forms()), len(proof.planes())), (59, 50, 71))
        roots, lines, levels = proof.old.project([(*row, True) for row in proof.planes()])
        self.assertEqual((len(roots), len(lines), len(levels)), (29, 58, 31))
        self.assertEqual(tuple(map(len, sweep.projection())), (120, 129, 70, 39))
        # The cuts used by the short rules, including reflection and half shifts.
        self.assertIn(F(1, 2), roots)
        self.assertTrue({(0, 1), (2, -2), (1, -1)} <= set(lines))
        for c, m, z in ((0, 0, 0), (0, 1, 0), (2, -2, 0), (0, 0, 1),
                        (0, -1, 1), (0, 1, 1), (0, 2, -1), (2, -1, -1), (2, -2, -1)):
            self.assertIn((c, m, z), levels)
            self.assertIn((-c, -m, -z), levels)

    def test_sweep_contacts(self):
        states, strata, count = proof.supports()
        self.assertEqual((strata, count, len(states)), (1361, 877113, 11195))
        for code, (x, z, a, b) in states.items():
            self.assertTrue(0 < x < 1 and 0 <= z <= 1 and -1 <= a <= b <= 1)
            h = 1/(2+x)
            self.assertEqual(proof.classify(2*h, a*h, b*h, z*h), code)
            exact, prior = proof.decisions()[code]
            if not z or a == b == 0:
                self.assertEqual((exact, prior), (0, 0))
            if z == 1:
                self.assertEqual(exact >> proof.WIDTH, exact & proof.MASK)
                exact &= proof.MASK
            self.assertFalse(exact & ~prior)
        regions = proof.regions()[0]
        for n, sy in product(proof.NUMBERS, proof.DIRECTIONS):
            masks = [regions[n, key, sy] for key in proof.COUNTS]
            for more, less in zip(masks[1:], masks[:-1], strict=True):
                self.assertFalse(more & ~less)

    def test_short_rules(self):
        self.assertEqual(rules.verify(), (23472, 1036928, 1362, 1361, 70))

    def test_joint_outcomes(self):
        paths, reports, lifted = sweep.sequences()
        self.assertEqual((len(paths), reports, lifted), (36645, 806153, 18964529))
        profiles, count = sweep.outcomes()
        self.assertEqual((len(profiles), count), (1016, 17593127))
        self.assertEqual(Counter(k[0] for k in profiles), {'negative': 624, 'positive': 392})
        self.assertEqual((BASE/'cases.tsv').read_bytes(), sweep.text().encode())
        for p, (sy, *answers) in zip(sweep.cases(), profiles, strict=True):
            self.assertEqual(direction(p[3]), sy)
            self.assertEqual(sweep.answers(*p), tuple(answers))
        # Retain the smaller set of outcomes after comparison, freeing the full lift.
        sweep.sequences.cache_clear()

    def test_every_strict_inclusion(self):
        examples = {}
        masks = set()
        for i, ((sy, exact, union, prior), p) in enumerate(zip(sweep.outcomes()[0], sweep.cases(),
                                                               strict=True), 1):
            self.assertTrue(abs(p[3]) <= p[4] <= p[0]/2 and -p[0]/2 <= p[3] < p[0]/2)
            for key in proof.COUNTS:
                x, u, s = (proof.unpack(m, key) for m in (exact, union, prior))
                self.assertTrue(set(x) <= set(u) <= set(s))
                masks.update((x, u, s))
                for n in proof.NUMBERS:
                    label = 'exact' if n in x else 'union_only' if n in u else 'sign_only' if n in s else 'absent'
                    examples.setdefault((sy, key, n, label), i)
        self.assertEqual(len(masks), 43)
        self.assertEqual({numbers(t) for t in rows('groups')}, masks)
        todo = set(proof.OPTIONS)
        seen = Counter()
        for row in rows('differences'):
            key = row['lag_sign'], row['choice'], int(row['geometry'])
            todo.remove(key)
            for k in ('exact', 'union_only', 'sign_only', 'absent'):
                self.assertEqual(row[k], str(examples.get((*key, k), '')))
                seen[k] += bool(row[k])
        self.assertFalse(todo)
        self.assertEqual(seen, {'exact': 51, 'union_only': 51, 'sign_only': 20, 'absent': 56})


class Archive(unittest.TestCase):
    def test_files_and_inputs(self):
        for name, digest in (
            ('PLAN.md', '52b4bf02dd06f9414d4e22ded561f76344cb5af72f456ad293d8329082a07b81'),
            ('inputs.sha256', '2b690ffb26c1433e3f7c6e64acf5d483712d4968a96a7a1aad9f81aebe1f5812')):
            self.assertEqual(sha256((BASE/name).read_bytes()).hexdigest(), digest)
        manifest = [r.split() for r in (BASE/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(manifest), len({p for h, p in manifest})), (1157, 1157))
        for digest, path in manifest:
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest)
        self.assertEqual(sum(len(table(t.stem, 424)) for t in (DOCS/'r424').glob('*.csv')), 21008)
        self.assertEqual(sum(sum(1 for _ in rows(t.stem)) for t in BASE.glob('*.csv')), 49530)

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
        self.assertEqual(list(rows('geometry')), table('geometry', 424))
        for r in rows('geometry'):
            n = int(r['geometry'])
            self.assertEqual(decode(r['drawings']), hidden.geometry()[n])
            self.assertEqual(int(r['known_x']), int(n in known()))
            for i in ids(r['order_ids']):
                todo.remove(i)
                self.assertEqual(directions(orders()[i]), hidden.geometry()[n])
                self.assertEqual(orders()[i]['problem'], 'pairs')
        self.assertFalse(todo)

    def test_substitute_signed_links(self):
        self.assertEqual(list(rows('circulation')), table('circulation', 424))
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
        self.assertEqual(len(todo), 3784)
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
        self.assertFalse(todo)
        self.assertEqual(Counter(r['status'] for r in rows('groups')),
                         {'match': 1027, 'separated': 2413, 'no link': 344})

    def test_before_reading_the_offset(self):
        self.assertEqual((BASE/'plans.tsv').read_bytes(), sweep.plan_text().encode())
        profiles = {str(i): (p, bits) for i, (p, bits) in enumerate(
                    zip(sweep.plan_cases(), sweep.advance(), strict=True), 1)}
        self.assertEqual(len(profiles), 23)
        seen = set()
        pools = {'hidden_x': set(proof.NUMBERS), 'known_x': known(), 'combined': {1425}}
        for r in rows('planning'):
            d, a, b = center(r)
            v = F(r['nu'])
            sy = r['saved']
            idx = ('value', 'sign').index(sy)
            negative, positive = (sweep.answers(d, a, b, s*v/2, v) for s in (-1, 1))
            mask = negative[idx+1] | positive[idx+1]
            if r['profile']:
                p, answers = profiles[r['profile']]
                self.assertEqual((p, answers[idx]), ((d, a, b, v), mask))
            seen.add((r['profile'], r['report'], sy))
            for key in proof.COUNTS:
                self.assertEqual(proof.unpack(mask, key), decode(r[key]))
            for group, numbers in pools.items():
                expected = next((n for n, key in zip(('0', '1', '2', '4'), proof.COUNTS, strict=True)
                                 if not numbers.intersection(proof.unpack(mask, key))), 'fail')
                self.assertEqual(r[group], expected)
        self.assertEqual(len(seen), 66)

    def test_controls(self):
        todo = {(t, j): r for t in ('results', 'examples')
                for j, r in enumerate(table(t, 424), 1)}
        self.assertEqual(len(todo), 7400)
        for r in rows('controls'):
            old = todo.pop((r['table'], int(r['row'])))
            d, a, b, v = point(old)
            key, sy = r['choice'], r['lag_sign']
            self.assertEqual((*center(r), F(r['nu'])), (d, a, b, v))
            self.assertEqual((key, sy), (old['choice'], old['lag_sign']))
            self.assertEqual(decode(r['previous']), numbers(old))
            common = set()
            for label, s in proof.DIRECTIONS.items():
                if sy in ('reported', 'hidden', label):
                    answers = sweep.answers(d, a, b, s*v/2, v)
                    common.update(proof.unpack(answers[1], key))
            self.assertEqual(sorted(common), ids(r['common']))
            self.assertTrue(common.issubset(numbers(old)))
        self.assertFalse(todo)
        # R425 may need additional group masks. Reuse every old certificate that applies.
        old = {(*scope(r), numbers(r)): r for r in table('groups', 424)}
        for r in rows('groups'):
            key = (*scope(r), numbers(r))
            if key in old:
                self.assertEqual(old[key], r)

    def test_every_report(self):
        refs = {str(i): p for i, p in enumerate(sweep.cases(), 1)}
        seen = set()
        for r in chain(rows('results'), rows('examples')):
            p = report(r)
            key, mode = r['choice'], r['mode']
            self.assertEqual(r['lag_sign'], direction(p[3]))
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
        self.assertEqual(len(samples), 1059)
        self.assertEqual(seen, {(*p, k, m) for p, k, m in product(samples, proof.COUNTS, MODES)})
        self.assertEqual({p[1] for p in samples if p[1]}, refs.keys())
        pools = {'hidden_x': set(proof.NUMBERS), 'known_x': known(), 'combined': {1425}}
        todo = set(product(samples, pools))
        transitions = defaultdict(set)
        for r in rows('minimum'):
            p = report(r)
            group = r['comparison']
            todo.remove(((r['report'], r['profile'], p), group))
            self.assertEqual(direction(p[3]), r['lag_sign'])
            for mode, mask in zip(MODES, sweep.answers(*p), strict=True):
                least = next((n for n, k in zip(('0', '1', '2', '4'), proof.COUNTS, strict=True)
                              if not pools[group].intersection(proof.unpack(mask, k))), 'fail')
                self.assertEqual(r[mode], least)
            if r['profile'] and r['exact'] != r['sign']:
                transitions[r['lag_sign'], group].add((r['sign'], r['exact']))
        self.assertFalse(todo)
        for key in pools:
            self.assertEqual({v for k, v in transitions['positive', key] if k == 'fail'}, set('0124'))
            self.assertEqual({v for k, v in transitions['negative', key] if k == 'fail'},
                             set('24') if key == 'hidden_x' else set('0124'))

    def test_witnesses_and_reversal(self):
        uses = defaultdict(set)
        count = 0
        for r in chain(rows('results'), rows('examples')):
            p = report(r)
            for n, i in zip(numbers(r), ids(r['witnesses']), strict=True):
                uses[i].add((p, r['mode'], n, r['choice']))
                count += 1
        self.assertEqual(count, 49707)
        self.assertEqual(set(uses), set(range(1, 13647)))
        for w in rows('witnesses'):
            choices = set()
            x, y = F(w['lag_a']), F(w['lag_b'])
            self.assertEqual(max(abs(x), abs(y)), F(w['lag']))
            for (d, a, b, lag, bound), mode, n, key in uses.pop(int(w['id'])):
                choices.add(key)
                self.assertEqual((n, d, a, b), (int(w['geometry']), *center(w)))
                self.assertTrue(direction(x) == direction(y) == direction(lag))
                self.assertTrue(max(abs(x), abs(y)) <= bound)
                if mode != 'sign':
                    self.assertEqual(x, y)
                if mode == 'exact':
                    self.assertEqual(x, lag)
            verify(self, w, choices)
        self.assertFalse(uses)

    def test_ranges_and_thresholds(self):
        centers = {center(r) for r in rows('minimum')}
        self.assertEqual(len(centers), 310)
        todo = set(product(centers, proof.COUNTS, proof.NUMBERS))
        for r in rows('ranges'):
            d, a, b = p = center(r)
            key, n = r['choice'], int(r['geometry'])
            todo.remove((p, key, n))
            h = d/2
            if not F(2, 3) < d < 1:
                self.assertFalse(r['bands'])
                self.assertTrue(all(F(r[sy+'_'+k]) == h for sy in proof.DIRECTIONS for k in MODES[1:]))
                continue
            cuts, values = sweep.track(d, a, b)
            found = {}
            for k, sy in enumerate(proof.DIRECTIONS):
                bit = 1 << (proof.NUMBERS.index(n)+7*proof.COUNTS.index(key)+proof.WIDTH*k)
                yes = [bool(obs[0] & bit) for obs in values]
                found[sy] = yes
                for j in (1, 2):
                    start = next((i for i, obs in enumerate(values) if obs[j] & bit), None)
                    if start is not None:
                        self.assertEqual(start % 2, 1)
                    self.assertEqual(F(r[sy+'_'+MODES[j]]), h if start is None else cuts[start//2])
            # Read alternately a contact and the following open piece.
            levels = [-t for t in reversed(cuts[1:])]+cuts
            active = found['negative'][::-1]+found['positive'][1:]
            spans = []
            for j in range(1, len(active), 2):
                if not active[j]:
                    continue
                if not active[j-1] or j == 1:
                    spans.append(('[' if active[j-1] else '(')+str(levels[j//2]))
                if not active[j+1]:
                    spans[-1] += ','+str(levels[j//2+1])+')'
            self.assertEqual(' '.join(spans), r['bands'])
        self.assertFalse(todo)


class BoundaryExamples(unittest.TestCase):
    def check_readings(self, n, d, phases, lag, counts):
        for _, p, q, s in phases:
            self.assertTrue(-d/2 <= s <= d/2)
            self.assertEqual((q-p+d/2) % d-d/2, lag)
        for reverse in (False, True):
            first, second = record(n, d, phases, reverse)
            for k in ('start', 'end', 'steps'):
                self.assertEqual(first[k], second[k])
            self.assertEqual((first['gaps'], second['gaps']), (counts, counts))

    def test_crossings_as_small_as_desired(self):
        # The positive common offset approaches w from above. A hidden-x
        # conflict has a negative common offset arbitrarily close to zero.
        for x, z, a, b in proof.supports()[0].values():
            if not a < 0 < b or not z:
                continue
            h = 1/(2+x)
            d, w, c = 2*h, x*h, (1-x)*h
            e = min(w, c, -a*h, b*h, z*h)/8
            hidden = ((0, c-e, c-3*e, 4*e), (c+e, h+e, h-e, -2*e))
            self.check_readings(1577, d, hidden, -2*e, (2, 1, 2, 1))
            if x < z:
                r = min(e, (z-x)*h/2)
                signed = ((0, c-r/2, h+r/2, r), (0, h+r/4, h+w+5*r/4, -3*r/2))
                self.assertLess(w+r, z*h)
                self.check_readings(1425, d, signed, w+r, (2, 1, 1, 2))

    def test_ties_and_wrap(self):
        for d in map(F, ('.7', '.75', '.775', '.8', '.81', '5/6', '6/7', '.9')):
            h, step = d/2, d/10000
            for s, y in product((-h, d-1, 0, 1-d, h), (-1, 0, 1)):
                p = (y-s+h) % d
                mark = absolute(d, p, s)[y+1]
                self.assertEqual(y-s-p-mark*d, -h)
                self.assertEqual(absolute(d, p+step, s)[y+1], mark-1)
                self.assertEqual(absolute(d, p-step, s)[y+1], mark)
                self.assertEqual(tuple(((p+h+t) % d-p+h) % d-h for t in (-step, 0, step)),
                                 (h-step, -h, -h+step))
        d, e = F(4, 5), F(1, 4000)
        phases = ((0, d/4-e, 3*d/4-e, 2*e), (0, d/2+e, e, -2*e))
        self.assertEqual(tuple(q-p for _, p, q, _ in phases), (d/2, -d/2))
        self.check_readings(1425, d, phases, -d/2, (2, 1, 1, 1))

    def test_narrow_records(self):
        examples = {
            13099: ('-.4', '-.4', '2 1 1 1'),
            13205: ('.001', '.001', '1 1 1 1'),
            13214: ('.0005', '.0005', '2 1 2 1'),
            13248: ('.2005', '.2005', '2 1 1 2'),
            13272: ('.2005', '.2', '2 1 1 2'),
            13360: ('.3995', '.3995', '2 1 1 1'),
            13477: ('.35', '.2', '1 1 2 1'),
            13497: ('.2', '.2', '1 1 1 1'),
            13591: ('-.05', '-.305', '2 1 1 1'),
        }
        for w in rows('witnesses'):
            i = int(w['id'])
            if i == 13454:
                prior = table('witnesses', 424)[7495]
                self.assertEqual(prior['id'], '7496')
                self.assertEqual({**prior, 'id': w['id'], 'lag': w['lag']}, w)
                verify(self, prior, ['all'])
            if i not in examples:
                continue
            x, y, first = examples.pop(i)
            self.assertEqual((F(w['lag_a']), F(w['lag_b'])), (F(x), F(y)))
            self.assertEqual((w['geometry'], w['steps_a'], w['gaps_a']), ('1425', '0 2 0 -1', first))
            self.assertEqual(w['start_a'], '-1 -1' if i in (13477, 13497) else '-1 0')
            if i in (13205, 13214):
                self.assertEqual(w['gaps_b'], '2 1 1 2')
            verify(self, w, ['none' if i == 13205 else 'lower' if i == 13214 else 'all'])
        self.assertFalse(examples)


class PublishedExamples(unittest.TestCase):
    """Compare the numbers readers see with the checked data, including every display tie."""
    def test_report_minima(self):
        document = (DOCS/'RING_EXACT_LAG.md').read_text()
        section = document.split('| Exact λ in µm |')[1].split('\n\n')[0]
        examples = {r['report']: r for r in rows('examples')
                    if r['mode'] == 'exact' and r['choice'] == 'all'}
        result = defaultdict(dict)
        for r in rows('minimum'):
            if not r['profile']:
                result[r['report']][r['comparison']] = r['exact']
        labels = ('half', 'minus-w', 'small-cut', 'small-negative', 'zero', 'small-positive',
                  'plus-w', 'above-w', 'lower-contact')
        for line, name in zip(section.splitlines()[2:], labels, strict=True):
            value, *cells = [s.strip() for s in line.split('|')[1:-1]]
            row = examples[name]
            self.assertEqual(F(value.replace('−', '-')), F(row['exact_lag']))
            self.assertEqual(center(row), (F('.8'), F('-.001'), F('.001')))
            for item, group, key in zip(cells, ('hidden_x', 'known_x', 'combined'),
                                        ('hidden', 'known', 'signed'), strict=True):
                count = result[name][group]
                self.assertEqual(item, 'Fail ('+row[key]+')' if count == 'fail' else count)

    def test_narrow_table(self):
        proof_text = (BASE/'REPLAY.md').read_text()
        section = proof_text.split('| ID | Incompatible |')[1].split('\n\n')[0]
        listed = {}
        for line in section.splitlines()[2:]:
            cells = [s.strip().replace('−', '-') for s in line.split('|')[1:-1]]
            listed[int(cells[0])] = cells[1:]
        self.assertEqual(len(listed), 7)
        for r in rows('witnesses'):
            i = int(r['id'])
            if i not in listed:
                continue
            first, second, lag, gaps = listed.pop(i)
            for tag, displayed in zip('ab', (first, second), strict=True):
                values = tuple(map(F, displayed[1:-1].split(',')))
                self.assertEqual(values, tuple(F(r[k+'_'+tag]) for k in ('facing', 'far', 'shift')))
            for value, key in ((lag, 'lag'), (gaps, 'gaps')):
                both = [value.split()[0]]*2 if value.endswith('twice') else value.split(' and ')
                actual = [r[key+'_'+tag].replace(' ', '') for tag in 'ab']
                self.assertEqual(list(map(F, both)), list(map(F, actual)))
        self.assertFalse(listed)
