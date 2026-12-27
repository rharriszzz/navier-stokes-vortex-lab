"""R411 independent raw grid sweeps, signature grouping and coverage checks.

Standard library, the archived coordinates, the earlier signed controls
and the nearest-mark distance search. No production grid or flag logic.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import unittest

from tests.test_ring_arrows_archive import eligible, grouped, sign
from tests.test_ring_clearance_archive import CUTS, directions, raw
from tests.test_ring_coexist_archive import CASES, SITES, tag
from tests.test_ring_components_archive import ANY, events, gaps, orders, probes
from tests.test_ring_contact_archive import MODES, ends
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_order_archive import PROBLEMS, ids
from tests.test_ring_reuse_archive import ordered
from tests.test_ring_separation_archive import classes, coordinates

LAYOUTS = ('either', 'separate')
RULES = ('strict', 'inclusive')
# Each representative is checked against absolute distances, including at ties.
SAMPLES = {'000': (F(7, 10), F(0)), '001': (F(1), F(0)), '011': (F(4, 5), F(1, 2)),
           '101': (F(4, 5), F(3, 10))}
SCOPES = tuple(product(PROBLEMS, (*SITES, ANY), MODES, (0, 1), LAYOUTS))
RANGES = ((0, F(2, 3), 0, 1), (F(2, 3), F(3, 4), 0, 0),
          (F(3, 4), F(3, 4), 1, 1), (F(3, 4), 1, 0, 0), (1, 1, 1, 1))


@cache
def data(name):
    return table(name, 411)


def scope(r):
    return *tag(r), r['measurement'], int(r['keep_signs']), r['layout']


def bit(x, rule):
    twice = 2*abs(x)
    return '1' if twice > 3 or (twice == 3 and rule == 'inclusive') else '0'


def code(marks, d, rule):
    return ''.join(bit((marks[j]-marks[i])*d, rule) for i, j in ((0, 1), (1, 2), (0, 2)))


def region(d):
    return 1 if 3*d <= 2 else 2 if 4*d < 3 else 3 if 4*d == 3 else 4 if d < 1 else 5


@cache
def measured(case, i, d, z):
    """Actual marked endpoints, using an independent horizontal phase."""
    (p, site), x = case, d/2
    first, last = (coordinates()[site, str(j)] for j in ends(p, i))
    marks = (raw(d, x), raw(d, z))*2
    return tuple(m[b+1]-m[a+1] for a, b, m in zip(first, last, marks, strict=True))


def flags(movement, d, layout, rule='strict'):
    word = ''.join(bit(v*d, rule) for v in movement[1::2])
    return word if layout == 'separate' else str(int('1' in word))


def signature(case, i, orientation, keep, layout, sample):
    d, z = SAMPLES[sample]
    v = measured(case, i, d, z)
    signs = tuple(sign(x*orientation) for x in v) if keep else ()
    return signs, flags(v, d, layout)


@cache
def indexed():
    index = defaultdict(dict)
    for n, r in orders().items():
        index[tag(r)][ordered(r)] = n
    return index


@cache
def matched(case, keep, layout, sample):
    """Find agreements by grouping accurate observations on each map."""
    alerts, accurate = classes(case)
    lookup = defaultdict(list)
    for j, s in product(accurate, (1, -1) if case[0] == 'pairs' else (1,)):
        lookup[signature(case, j, s, keep, layout, sample)].append((j, s))
    return {indexed()[case][i, j, s] for i in alerts
            for j, s in lookup[signature(case, i, 1, keep, layout, sample)]}


@cache
def pool(key, sample):
    p, site, mode, keep, layout = key
    maps = SITES if site == ANY else (site,)
    all_matches = set.union(*(matched((p, m), keep, layout, sample) for m in maps))
    return all_matches & eligible(p, site, mode)


@cache
def decisions(i, rule):
    d = sum(RANGES[i-1][:2], F(0))/2
    codes = {code(raw(d, z), d, rule) for z in probes(events(d)) if z < d}
    return codes, code(raw(d, F(0)), d, rule)


class Grid(unittest.TestCase):
    def test_bindings(self):
        folder = DOCS/'r411'
        for name, digest in [('PLAN.md', 'ce0a352f25e85c7d5e174770f8a6870190676ae150fd4a2c8bfe0e0fedb4c9eb'),
                             ('inputs.sha256', '30ca6dbce1e80fc7e6b268a5784b765b1546a2e22d6b1538c94c2b3ed2565d7b')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        rows = [s.split() for s in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(rows), len({p for h, p in rows})), (844, 844))
        for h, p in rows:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(), h)

    def test_raw_phase_events(self):
        seen = set()
        for sample, (d, z) in SAMPLES.items():
            self.assertEqual(code(raw(d, z), d, 'strict'), sample)
        for rule, d in product(RULES, probes(CUTS)):
            codes = set()
            for z in probes(events(d)):
                if z == d:
                    continue
                a, b, c = m = raw(d, z)
                self.assertTrue(a < b < c)
                pattern = 'any' if 3*d <= 2 else f'{b-a} {c-b}'
                r, = [r for r in data('phases') if (r['pattern'], r['rule'], int(r['region']))
                      == (pattern, rule, region(d))]
                seen.add(int(r['cell']))
                self.assertEqual(code(m, d, rule), r['code'])
                codes.add(r['code'])
                if d > F(2, 3):
                    if z <= 3*d/2-1 or z > 1-d/2:
                        self.assertEqual(gaps(m), (1, 1))
                    else:
                        self.assertEqual(gaps(m), (2, 1) if z <= d/2 else (1, 2))
            self.assertEqual((codes, code(raw(d, 0), d, rule)), decisions(region(d), rule))
        self.assertEqual(seen, set(range(1, 23)))

    def test_smaller_increments(self):
        for d in (F(1, 25), F(17, 5000), F(1, 10**30), F(7, 10**30)):
            for z in probes(events(d)):
                if z == d:
                    continue
                marks = []
                for v in (-1, 0, 1):
                    j = (v-z)//d
                    marks.append(min((j, j+1), key=lambda k: (abs(v-z-k*d), -k)))
                for rule in RULES:
                    self.assertEqual(code(marks, d, rule), '001')
                self.assertLess(max(gaps(marks))*d, F(3, 2))
                self.assertGreater((marks[2]-marks[0])*d, F(3, 2))

    def test_cells_and_endpoint_inclusion(self):
        self.assertEqual(len(data('phases')), 22)
        for n, r in enumerate(data('phases'), 1):
            self.assertEqual(int(r['cell']), n)
            d, z = F(r['delta']), F(r['z_phase'])
            k = region(d)
            self.assertEqual(int(r['region']), k)
            self.assertEqual(tuple(F(r[c]) for c in ('lo', 'hi', 'left', 'right')), RANGES[k-1])
            pattern = gaps(raw(d, z))
            self.assertEqual(r['pattern'], 'any' if k == 1 else ' '.join(map(str, pattern)))
            lo, hi = F(r['z_lower']), F(r['z_upper'])
            self.assertEqual(z, ((lo+hi)/2) % d)
            self.assertEqual(r['code'], code(raw(d, z), d, r['rule']))
            self.assertEqual(int(r['zero']), int(gaps(raw(d, 0)) == pattern))
            for t in probes(sorted({*events(d), lo % d, hi % d})):
                if t < d:
                    included = any(lo < t+s <= hi for s in (-d, 0, d))
                    self.assertEqual(included, gaps(raw(d, t)) == pattern)


class Evidence(unittest.TestCase):
    def check_counts(self, r, found, prefix=''):
        self.assertEqual(int(r[prefix+'orders']), len(found))
        self.assertEqual(int(r[prefix+'comparisons']), len({ordered(orders()[n])[:2] for n in found}))

    def test_known_orders_and_links(self):
        self.assertEqual(sum(len(v) for v in indexed().values()), 31230)
        self.assertEqual(len(eligible('pairs', ANY, 'combined')), 377)
        self.assertEqual(len(eligible('original', ANY, 'combined')), 49)
        for case in CASES:
            self.assertEqual(set(indexed()[case].values()), grouped()[case, 0])
            for layout in LAYOUTS:
                self.assertEqual(matched(case, 1, layout, '000'), grouped()[case, 15])
                self.assertFalse(matched(case, 1, layout, '001'))

    def test_endpoints_and_routes(self):
        rows = {int(r['geometry']): r for r in data('geometry')}
        self.assertEqual(len(rows), len(data('geometry')))
        left = set(range(1, 3291))
        self.assertEqual(left, set(rows))
        for n, original in orders().items():
            t = int(original['geometry'])
            r, case = rows[t], tag(original)
            self.assertEqual(tuple(int(r[k]) for k in ('start_a', 'end_a', 'start_b', 'end_b')),
                             directions(original))
            if t not in left:
                continue
            left.remove(t)
            coords = [coordinates()[case[1], str(i)] for i in directions(original)]
            for name, p, q in [('routes_a', *coords[:2]), ('routes_b', *coords[2:])]:
                # 0 for no change, 3 for both gaps, 1 or 2 for a single gap.
                a = [0 if p[i]==q[i] else 3 if abs(p[i]-q[i])==2 else
                     1 if min(p[i], q[i])==-1 else 2 for i in (1, 3)]
                self.assertEqual(ids(r[name]), a)
            self.assertEqual(int(r['signs_agree']), int(n in grouped()[case, 15]))
            for layout in LAYOUTS:
                self.assertEqual(r[layout].split(), [s for s in SAMPLES if n in matched(case, 0, layout, s)])
        self.assertFalse(left)

    def test_counts_by_state(self):
        actual = {(scope(r), r['code']): r for r in data('states')}
        self.assertEqual(len(actual), len(data('states')))
        self.assertEqual(set(actual), set(product(SCOPES, SAMPLES)))
        for (key, s), r in actual.items():
            found = pool(key, s)
            self.check_counts(r, found)
            self.assertEqual(int(r['maps']), len({tag(orders()[n]) for n in found}))
            self.assertEqual(r['example_order'], str(min(found)) if found else '')

    def test_profiles(self):
        actual = {(scope(r), r['rule'], int(r['region'])): r for r in data('profile')}
        self.assertEqual(len(actual), len(data('profile')))
        self.assertEqual(set(actual), set(product(SCOPES, RULES, range(1, 6))))
        for (key, rule, i), r in actual.items():
            cells = [int(a['cell']) for a in data('phases') if a['rule']==rule and int(a['region'])==i]
            self.assertEqual(ids(r['cells']), cells)
            codes, zero = decisions(i, rule)
            self.assertEqual(r['codes'].split(), sorted(codes))
            self.assertEqual(r['zero_code'], zero)
            hits = [pool(key, s) for s in codes]
            union = set.union(*hits)
            self.check_counts(r, union, 'any_')
            self.check_counts(r, set.intersection(*hits), 'every_')
            self.check_counts(r, pool(key, zero), 'zero_')
            self.assertEqual(r['example_order'], str(min(union)) if union else '')

    def test_summary_and_safe_intervals(self):
        actual = {(scope(r), r['rule']): r for r in data('summary')}
        self.assertEqual(len(actual), len(data('summary')))
        self.assertEqual(set(actual), set(product(SCOPES, RULES)))
        for (key, rule), r in actual.items():
            known = eligible(*key[:3])
            total = set.union(*(pool(key, s) for s in SAMPLES))
            self.check_counts(r, known, 'eligible_')
            self.check_counts(r, pool(key, '000'), 'before_')
            self.check_counts(r, pool(key, '001'), 'true_')
            self.check_counts(r, total, 'any_')
            self.assertEqual(r['status'], 'no link' if not known else 'match' if total else 'separated')
            for prefix in ('', 'zero_'):
                if not known:
                    for field in ('limit', 'included', 'safe_regions'):
                        self.assertEqual(r[prefix+field], '')
                    continue
                safe = []
                for i in range(1, 6):
                    codes, zero = decisions(i, rule)
                    if all(not pool(key, s) for s in ([zero] if prefix else codes)):
                        safe.append(i)
                self.assertEqual(ids(r[prefix+'safe_regions']), safe)
                # Right edge and inclusion of the last connected safe piece.
                k = 0
                while k+1 in safe:
                    k += 1
                edge, included = (RANGES[k-1][1], RANGES[k-1][3]) if k else (0, 0)
                self.assertEqual((F(r[prefix+'limit']), int(r[prefix+'included'])), (edge, included))

    def test_residuals(self):
        found = {int(r['number']): r for r in data('residuals')}
        self.assertEqual(len(found), 66)
        self.assertEqual(set(found), {n for c in CASES for n in grouped()[c, 15]})
        self.assertEqual({n for n, r in found.items() if r['circulation_link']}, {13285, 16435, 19375})
        for n, r in found.items():
            for k in set(r)-set(LAYOUTS):
                self.assertEqual(orders()[n][k], r[k])
            for layout in LAYOUTS:
                self.assertEqual(r[layout].split(), [s for s in SAMPLES if n in matched(tag(r), 1, layout, s)])

    def test_narrow_example(self):
        case = tag(orders()[13285])
        i, j, s = ordered(orders()[13285])
        seen = set()
        for r in data('narrow'):
            d, z = F(r['delta']), F(r['z_phase'])
            self.assertTrue(0 <= z < d)
            rule, layout = r['rule'], r['layout']
            seen.add((d, z, rule, layout))
            self.assertEqual(int(r['region']), region(d))
            marks = raw(d, z)
            self.assertEqual((int(r['minus']), int(r['plus'])), gaps(marks))
            self.assertEqual(r['code'], code(marks, d, rule))
            a, b = measured(case, i, d, z), tuple(s*x for x in measured(case, j, d, z))
            self.assertEqual(tuple(map(sign, a)), tuple(map(sign, b)))
            for name, v in [('a', a), ('b', b)]:
                for side, x in zip(('facing', 'far'), v[1::2], strict=True):
                    self.assertEqual(F(r[side+'_'+name]), abs(x)*d)
                self.assertEqual(r['flags_'+name], flags(v, d, layout, rule))
            self.assertEqual(int(r['matched']), int(r['flags_a']==r['flags_b']))
        self.assertEqual(len(seen), len(data('narrow')))
        self.assertEqual(len(seen), 56)
        self.assertEqual({d for d, *_ in seen}, {F(1, 2), F(2, 3), F(7, 10), F(3, 4), F(4, 5), F(1)})

    def test_unions_across_phases(self):
        for mode, layout, expected in [('position', 'either', (66, 56, 56, 66)),
                                       ('position', 'separate', (66, 20, 16, 36)),
                                       ('combined', 'either', (3, 3, 3, 3)),
                                       ('combined', 'separate', (3, 3, 0, 3))]:
            key = ('pairs', ANY, mode, 1, layout)
            a, b, c = (pool(key, s) for s in ('000', '011', '101'))
            self.assertEqual((len(a), len(b), len(c), len(b|c)), expected)


if __name__ == '__main__':
    unittest.main()
