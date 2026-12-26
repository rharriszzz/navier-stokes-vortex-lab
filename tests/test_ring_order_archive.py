"""R395. Independent integer orders and checks of each matching and cover without SciPy."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from math import lcm
from types import SimpleNamespace
import unittest

from tests.test_ring_gain_archive import DOCS, ROOT, SIDES, number, table
from tests.test_ring_parity_archive import key
from tests.test_ring_signal_archive import PAIR, SITE, one, pair_fields

PROBLEMS = ('pairs', 'original')
TESTS = ('guaranteed', 'central', 'possible')
SCOPES = ('single', 'by_map', 'pooled')


def data(name):
    return table(name, 395)


def ids(values):
    return list(map(int, values.split()))


@cache
def records(problem):
    return {int(r['id']): r for r in data('readings') if r['problem'] == problem}


def subset(problem, label, site=None):
    return {i: r for i, r in records(problem).items()
            if r['group'] == label and (site is None or key(r) == site)}


def row_id(r):
    return r['problem'], r['scheme'], key(r), r.get('test')


def limits(x, e):
    a, b = x-4*e, x+4*e
    return (min(abs(a), abs(b)) if a*b > 0 else 0, abs(x), max(abs(a), abs(b)))


@cache
def integer_boxes(p):
    """One common denominator, obtained from the stored signed readings and costs."""
    source = records(p)
    d = 1
    for r in source.values():
        for s in SIDES:
            d = lcm(d, F(r[s]).denominator, F(r[s+'_cost']).denominator)
    result = {}
    for i, r in source.items():
        x, y = [divmod(int(r[v]), 5) for v in ('first', 'second')]
        box = []
        for s, a, b in zip(SIDES, x, y, strict=True):
            value, e = F(r[s])*d, F(r[s+'_cost'])*d
            if value.denominator != 1 or e.denominator != 1:
                raise ValueError('integer scale')
            low, center, high = limits(int(value), int(e))
            box.append(SimpleNamespace(edge=(key(r), s, frozenset((a, b))), fixed=a == b,
                                       low=low, center=center, high=high))
        result[i] = box
    return d, result


@cache
def audit(problem):
    """Work from accurate cases back to alerts and accumulate all integer relations."""
    d, coords = integer_boxes(problem)
    result = {t: set() for t in TESTS}
    gaps = {}
    for j in subset(problem, 'accurate'):
        g = coords[j]
        for i in subset(problem, 'alert'):
            bad = coords[i]
            both = list(zip(bad, g, strict=True))
            if any(a.low > b.high for a, b in both):
                continue
            result['possible'].add((i, j))
            if any(a.center > b.center for a, b in both):
                continue
            result['central'].add((i, j))
            if any(a.high >= b.low and not a.fixed and a.edge != b.edge for a, b in both):
                continue
            result['guaranteed'].add((i, j))
            gaps[i, j] = tuple(b.low-a.high for a, b in both)
    return result, gaps, d


@cache
def links(problem, scheme, site, test):
    records_ = records(problem)
    pairs = audit(problem)[0][test]
    if scheme == 'pooled':
        return pairs
    return {(i, j) for i, j in pairs if key(records_[i]) == key(records_[j])
            and (scheme == 'by_map' or key(records_[i]) == site)}


class Inputs(unittest.TestCase):
    def test_manifest(self):
        p = DOCS/'r395'
        for name, digest in [('PLAN.md', '97758184420cd448be7627a1b3b1296b4894592d46b2026dc81aeeeca2c9bfe4'),
                             ('inputs.sha256', 'e162004e9ad43e4e4af05e913a85dc83d66dc71b6fab95a649abd436afe75ea4')]:
            self.assertEqual(sha256((p/name).read_bytes()).hexdigest(), digest)
        inputs = [s.split() for s in (p/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(inputs), len({k for h, k in inputs})), (521, 521))
        for h, name in inputs:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), h)

    def test_inventory(self):
        expected = dict(readings=3250, orders=246, degrees=1407, summary=72, certificates=72, examples=24)
        self.assertEqual({p.stem: len(data(p.stem)) for p in (DOCS/'r395').glob('*.csv')}, expected)
        self.assertEqual(sum(expected.values()), 5071)
        sites = list(dict.fromkeys(key(r) for r in table('assignments', 394)))
        scopes = [('single', s) for s in sites]+[(s, ('all', '')) for s in SCOPES[1:]]
        all_rows = {(p, t, k, m) for p, (t, k), m in product(PROBLEMS, scopes, TESTS)}
        for name in ('summary', 'certificates'):
            self.assertEqual({row_id(r) for r in data(name)}, all_rows)
        self.assertEqual({row_id(r) for r in data('examples')}, {(p, s, k, None) for p, s, k, t in all_rows})

    def test_both_groups_and_all_readings(self):
        sites = list(dict.fromkeys(key(r) for r in table('assignments', 394)))
        for p in PROBLEMS:
            a = records(p)
            order = list(combinations(range(25), 2)) if p == 'pairs' else [(0, j) for j in range(25)]
            expected = list(product(sites, order))
            self.assertEqual(list(a), list(range(1, len(expected)+1)))
            counts = Counter()
            for n, (site, (i, j)) in enumerate(expected, 1):
                r = a[n]
                self.assertEqual((key(r), int(r['first']), int(r['second'])), (site, i, j))
                f, b = [one('assignments', SITE+' index', (*site, str(k)), 394) for k in (i, j)]
                self.assertEqual((r['first_result'], r['second_result']), (f['decision'], b['decision']))
                if p == 'original':
                    label = 'unchanged' if not j else {'pass':'accurate', 'fail':'alert', 'unresolved':'open'}[b['decision']]
                    self.assertEqual((r['band'], r['points'], F(r['percent'])), ('', '', number(b, 'pct')))
                else:
                    original = one('comparisons', PAIR, (*site, str(i), str(j)), 394)
                    self.assertEqual((r['band'], r['points'], r['percent']),
                                     (original['band'], original['two_points'], original['delta_pct']))
                    label = ('alert' if number(original, 'low_percent') > 1 else
                             'accurate' if f['decision'] == b['decision'] == 'pass' else 'other')
                counts[label] += 1
                self.assertEqual(r['group'], label)
                source = pair_fields(site, i, j)[0]
                for s in SIDES:
                    v, e = source[s], source[s+'_cost']
                    self.assertEqual((F(r[s]), F(r[s+'_cost']), r[s+'_sign']), (v, e, source[s+'_sign']))
                    self.assertEqual(tuple(F(r[s+k]) for k in ('_low', '_abs', '_high')), limits(v, e))
            self.assertEqual(counts, dict(alert=146, accurate=1023, other=1831) if p == 'pairs' else
                             dict(alert=100, accurate=138, open=2, unchanged=10))


class Relations(unittest.TestCase):
    def test_all_orders(self):
        for p in PROBLEMS:
            raw = [r for r in data('orders') if r['problem'] == p]
            self.assertEqual([int(r['alert']) for r in raw], list(subset(p, 'alert')))
            computed = audit(p)[0]
            for name in TESTS:
                stored = set()
                for row in raw:
                    good = ids(row[name])
                    self.assertEqual(good, sorted(set(good)))
                    stored.update((int(row['alert']), j) for j in good)
                self.assertEqual(stored, computed[name])
            self.assertTrue(computed['guaranteed'] <= computed['central'] <= computed['possible'])

    def test_degrees(self):
        for p in PROBLEMS:
            raw = [r for r in data('degrees') if r['problem'] == p]
            eligible = set(subset(p, 'alert')) | set(subset(p, 'accurate'))
            self.assertEqual(Counter(int(r['id']) for r in raw), Counter(eligible))
            for scheme, t in product(SCOPES[1:], TESTS):
                scores = Counter(j for link in links(p, scheme, ('all',''), t) for j in link)
                for r in raw:
                    n = int(r['id'])
                    self.assertEqual(int(r[scheme+'_'+t]), scores[n])
                    item = records(p)[n]
                    for field in ('case', 'width_mm', 'first', 'second', 'group'):
                        self.assertEqual(r[field], item[field])

    def test_counts(self):
        for r in data('summary'):
            p, scheme, site, t = row_id(r)
            scope = site if scheme == 'single' else None
            bad, good = (subset(p, label, scope) for label in ('alert', 'accurate'))
            pairs = links(p, scheme, site, t)
            eligible = sum(scheme == 'pooled' or key(a) == key(b) for a in bad.values() for b in good.values())
            self.assertEqual((int(r['alerts']), int(r['accurate']), int(r['checked'])),
                             (len(bad), len(good), eligible))
            self.assertEqual((int(r['links']), int(r['forced']), int(r['missed'])),
                             (len(pairs), len({j for i, j in pairs}), len({i for i, j in pairs})))

    def test_disjoint_and_cover(self):
        n = {row_id(r): int(r['disjoint']) for r in data('summary')}
        for r in data('certificates'):
            pairs = links(*row_id(r))
            matching = [tuple(map(int, x.split('/'))) for x in r['matching'].split()]
            unique = {v for pair in matching for v in pair}
            self.assertEqual(len(unique), 2*len(matching))
            self.assertTrue(set(matching) <= pairs)
            excluded = set(ids(r['cover_alert']))
            flagged = set(ids(r['cover_accurate']))
            self.assertEqual(len(excluded)+len(flagged), len(matching))
            self.assertTrue(all(i in excluded or j in flagged for i, j in pairs))
            self.assertTrue(excluded <= {i for i, _ in pairs})
            self.assertTrue(flagged <= {j for _, j in pairs})
            self.assertEqual(n[row_id(r)], len(matching))

    def test_examples_and_strict_gaps(self):
        for r in data('examples'):
            p, scheme, site, _ = row_id(r)
            _, gaps, d = audit(p)
            pairs = links(p, scheme, site, 'guaranteed')
            self.assertEqual(int(r['links']), len(pairs))
            self.assertEqual(int(r['both_strict']), sum(min(gaps[k]) > 0 for k in pairs))
            self.assertGreater(int(r['both_strict']), 0)
            m = int(r['alert']), int(r['accurate'])
            self.assertIn(m, pairs)
            self.assertEqual(min(gaps[m]), max(min(gaps[k]) for k in pairs))
            for side, gap in zip(SIDES, gaps[m], strict=True):
                self.assertEqual(F(r[side+'_gap']), F(gap, d))
                self.assertGreater(gap, 0)
                self.assertIn(r[side], ('strict', 'zero'))

    def test_total_lower_bounds(self):
        expected = {('pairs','by_map'): (279,141,121), ('pairs','pooled'): (474,146,146),
                    ('original','by_map'): (93,67,58), ('original','pooled'): (116,100,62)}
        fields = ['forced', 'missed', 'disjoint']
        values = {(r['problem'],r['scheme']):tuple(int(r[f]) for f in fields)
                  for r in data('summary') if r['test']=='guaranteed' and r['scheme']!='single'}
        self.assertEqual(values, expected)
