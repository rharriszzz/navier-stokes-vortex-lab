"""R396. Check all overlaps with exact rational differences and radius sums."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import unittest

from tests.test_ring_gain_archive import DOCS, ROOT, SIDES, table
from tests.test_ring_order_archive import PROBLEMS, SCOPES, ids, records, subset
from tests.test_ring_parity_archive import key
from tests.test_ring_signal_archive import pair_fields

SIGN = {'same': (1, 1), 'far': (1, -1), 'facing': (-1, 1), 'both': (-1, -1)}
METHODS = ('absolute_center', 'signed_center', 'absolute', 'signed')


def data(name):
    return table(name, 396)


@cache
def boxes(problem):
    result = {}
    for i, row in records(problem).items():
        a, b = int(row['first']), int(row['second'])
        prior = pair_fields(key(row), a, b)[0]
        result[i] = tuple((F(prior[t]), 4*F(prior[t+'_cost'])) for t in SIDES)
    return result


@cache
def fits(a, b):
    x, rx = a
    y, ry = b
    return frozenset(s for s in (-1, 1) if abs(x-s*y) <= rx+ry)


@cache
def intersections(p):
    points = boxes(p)
    result = {}
    for i, j in product(subset(p, 'alert'), subset(p, 'accurate')):
        a, b = points[i], points[j]
        front, back = fits(a[0], b[0]), fits(a[1], b[1])
        if not front or not back:
            continue
        signs = {name for name, (x, y) in SIGN.items() if x in front and y in back}
        same = {name for name in signs if all(x[0] == y[0]*s for x, y, s in zip(a, b, SIGN[name], strict=True))}
        signed = {'same'} if p == 'original' else {'same', 'both'}
        result[i, j] = dict(absolute=True, signed=bool(signs & signed), signed_center=bool(same & signed),
                            absolute_center=bool(same), signs=signs)
    return result


@cache
def group(p, scheme, site, method):
    rows = records(p)
    return {(i, j) for (i, j), r in intersections(p).items() if r[method]
            and (scheme == 'pooled' or key(rows[i]) == key(rows[j]))
            and (scheme != 'single' or key(rows[i]) == site)}


def edge(r):
    return int(r['alert']), int(r['accurate'])


def scope(r):
    return r['problem'], r['scheme'], key(r)


def shared(a, b):
    if key(a) != key(b):
        return 0
    def points(row, pos):
        return {divmod(int(row[c]), 5)[pos] for c in ('first', 'second')}
    return sum(len(points(a, c)) == 2 and points(a, c) == points(b, c) for c in (0, 1))


@cache
def contacts(p):
    return {edge(r): r for r in data('contacts') if r['problem'] == p}


class Inputs(unittest.TestCase):
    def test_manifest(self):
        root = DOCS/'r396'
        for name, digest in [('PLAN.md', '3df90faa9faa1d5e3a514175366fcd863baf28b0340db22a6f7cba1ee1986f95'),
                             ('inputs.sha256', '50bdfbab2865e91758f036e5c97b53f3512d996d5cdff051db083afbb04808bd')]:
            self.assertEqual(sha256((root/name).read_bytes()).hexdigest(), digest)
        rows = [s.split() for s in (root/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows), len({q for h, q in rows})), (540, 540))
        for h, q in rows:
            self.assertEqual(sha256((ROOT/q).read_bytes()).hexdigest(), h)

    def test_counts_and_scopes(self):
        counts = dict(certificates=96, contacts=6921, degrees=2814, examples=48, summary=96)
        self.assertEqual({q.stem: len(data(q.stem)) for q in (DOCS/'r396').glob('*.csv')}, counts)
        self.assertEqual(sum(counts.values()), 9975)
        sites = {key(r) for r in table('assignments', 394)}
        scopes = [(p, 'single', s) for p, s in product(PROBLEMS, sites)]
        scopes += [(p, x, ('all', '')) for p, x in product(PROBLEMS, SCOPES[1:])]
        for name in ('summary', 'certificates'):
            self.assertEqual({(scope(r), r['method']) for r in data(name)}, set(product(scopes, METHODS)))
        self.assertEqual({(scope(r), r['kind']) for r in data('examples')},
                         set(product(scopes, ('signed', 'removed'))))

    def test_full_rational_recovery(self):
        for p in PROBLEMS:
            for i, row in records(p).items():
                for s, (x, radius) in zip(SIDES, boxes(p)[i], strict=True):
                    self.assertEqual((F(row[s]), 4*F(row[s+'_cost'])), (x, radius))
                    self.assertEqual(F(row[s+'_low']), max(0, abs(x)-radius))
                    self.assertEqual(F(row[s+'_high']), abs(x)+radius)


class ContactTests(unittest.TestCase):
    def test_all_intersections(self):
        for p in PROBLEMS:
            expected, saved, rows = intersections(p), contacts(p), records(p)
            self.assertEqual(len(expected), sum(r['problem'] == p for r in data('contacts')))
            self.assertEqual(expected.keys(), saved.keys())
            for (i, j), audit in expected.items():
                r = saved[i, j]
                self.assertEqual(audit['signs'], set(r['orientations'].split()))
                self.assertIn(r['chosen'], audit['signs'])
                for kind in ('signed', 'absolute_center', 'signed_center'):
                    self.assertEqual(audit[kind], bool(int(r[kind])))
                self.assertEqual(int(r['same_map']), key(rows[i]) == key(rows[j]))
                self.assertEqual(int(r['reused']), shared(rows[i], rows[j]))

    def test_individual_readings(self):
        for r in data('contacts'):
            p = r['problem']
            i, j = edge(r)
            sides = boxes(p)[i], boxes(p)[j]
            signed = {'same', 'both'} if p == 'pairs' else {'same'}
            self.assertEqual(r['chosen'] in signed, r['signed']=='1')
            widths = []
            for t, (a, e), (b, d), s in zip(SIDES, *sides, SIGN[r['chosen']], strict=True):
                lo, x, hi = (F(r[t+col]) for col in ('_low', '', '_high'))
                self.assertEqual((lo, hi), (max(a-e, b*s-d), min(a+e, b*s+d)))
                self.assertEqual(x, (lo+hi)/2)
                self.assertLessEqual(abs(x-a), e)
                self.assertLessEqual(abs(x*s-b), d)
                self.assertLessEqual(abs(abs(x)-abs(b)), d)
                widths.append(hi-lo)
            self.assertEqual(F(r['width']), min(widths))
            self.assertGreaterEqual(F(r['width']), 0)

    def test_all_absolute_identical_centers(self):
        equivalent = [r for r in data('contacts') if r['absolute_center']=='1']
        self.assertEqual(len(equivalent), 71)
        for r in equivalent:
            self.assertEqual((r['problem'], r['same_map'], r['reused'], r['signed_center']),
                             ('pairs', '1', '2', '0'))
            a, b = [boxes('pairs')[x] for x in edge(r)]
            self.assertEqual(sum(x[0] == y[0] for x, y in zip(a, b, strict=True)), 1)
            self.assertEqual(sum(x[0] == -y[0] for x, y in zip(a, b, strict=True)), 1)
        self.assertEqual(sum(int(r['signed']) for r in equivalent), 18)

    def test_summary(self):
        for r in data('summary'):
            p, scheme, site = scope(r)
            links = group(p, scheme, site, r['method'])
            a, b = [subset(p, k, site if scheme=='single' else None) for k in ('alert', 'accurate')]
            n = sum(scheme == 'pooled' or key(x) == key(y) for x in a.values() for y in b.values())
            self.assertEqual((int(r['checked']), int(r['contacts']), int(r['separated'])), (n, len(links), n-len(links)))
            self.assertEqual((int(r['alerts']), int(r['accurate'])), (len(a), len(b)))
            self.assertEqual(int(r['alert_touched']), len({i for i, _ in links}))
            self.assertEqual(int(r['accurate_touched']), len({j for _, j in links}))
            self.assertEqual(int(r['reused']), sum(bool(shared(a[i], b[j])) for i, j in links))

    def test_degrees(self):
        for p, scheme in product(PROBLEMS, SCOPES[1:]):
            totals = {t: Counter(i for link in group(p, scheme, ('all', ''), t) for i in link) for t in METHODS}
            expected = set(subset(p, 'alert')) | set(subset(p, 'accurate'))
            for r in data('degrees'):
                if (r['problem'],r['scheme']) != (p,scheme):
                    continue
                i = int(r['id'])
                expected.remove(i)
                self.assertEqual(key(r), key(records(p)[i]))
                for c in ('group', 'first', 'second'):
                    self.assertEqual(r[c], records(p)[i][c])
                for name in METHODS:
                    self.assertEqual(int(r[name]), totals[name][i])
            self.assertFalse(expected)

    def test_certificates(self):
        counts = {(scope(r), r['method']): int(r['disjoint']) for r in data('summary')}
        for r in data('certificates'):
            links = group(*scope(r), r['method'])
            matches = [tuple(map(int, v.split('/'))) for v in r['matching'].split()]
            self.assertTrue(set(matches) <= links)
            self.assertEqual(len({v for e in matches for v in e}), 2*len(matches))
            left, right = set(ids(r['cover_alert'])), set(ids(r['cover_accurate']))
            self.assertEqual(len(left)+len(right), len(matches))
            self.assertTrue(all(i in left or j in right for i, j in links))
            self.assertEqual(len(matches), counts[scope(r), r['method']])

    def test_examples(self):
        for r in data('examples'):
            p, scheme, site = scope(r)
            whole, signed = [group(p, scheme, site, m) for m in ('absolute', 'signed')]
            links = signed if r['kind'] == 'signed' else whole-signed
            widths = {e: F(contacts(p)[e]['width']) for e in links}
            self.assertEqual((int(r['count']), int(r['area'])), (len(links), sum(x>0 for x in widths.values())))
            if links:
                self.assertEqual(F(r['width']), max(widths.values()))
                self.assertEqual(F(r['width']), widths[edge(r)])
            else:
                self.assertEqual(r['alert']+r['accurate']+r['width'], '')
