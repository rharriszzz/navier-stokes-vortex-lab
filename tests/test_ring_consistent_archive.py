"""R397. Independent sparse expressions, marginal costs and extremal substitutions."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
import unittest

from tests.test_ring_ambiguity_archive import SIGN, contacts, edge, intersections
from tests.test_ring_gain_archive import DOCS, ROOT, SIDES, table
from tests.test_ring_order_archive import PROBLEMS, ids, records, subset
from tests.test_ring_parity_archive import key


def data(name):
    return table(name, 397)


@cache
def bank():
    result = {}
    for r in table('slope_uncertainty', 394):
        result[key(r), r['side'], r['axis']] = (-F(r['response'])/1000, F(r['full_cost'])/1000)
    for r in table('moves', 394):
        result[key(r), r['side'], 'r'+r['position']] = (F(r['remainder']), F(r['full_cost']))
    for r in table('sections', 394):
        result[key(r), r['side'], 'e'+r['first']+r['second']] = (F(0), F(r['residual']))
    return result


@cache
def coefficients(i, j):
    # Each nonzero endpoint contributes one directional slope and one remainder.
    out = Counter()
    if i != j:
        out['e'+str(min(i, j))+str(max(i, j))] = 1 if i < j else -1
        for direction, v in [(-1, i), (1, j)]:
            if v:
                out['r'+str(v)] += direction
                out['x' if v in (1, 2) else 'z'] += direction*(-1 if v % 2 else 1)
    return out


def form(p, i, side):
    r = records(p)[i]
    return coefficients(*(divmod(int(r[x]), 5)[SIDES.index(side)] for x in ('first', 'second')))


def value(parts, values):
    return sum((n*values[k] for k, n in parts.items()), F(0))


def terms(p, i, j, side, direction):
    site = key(records(p)[i])
    a, b = form(p, i, side), form(p, j, side)
    names = set(a) | set(b)
    centers = {k: bank()[site, side, k][0] for k in names}
    costs = {k: bank()[site, side, k][1] for k in names}
    gain = [F(0)]*3
    low, high = {}, {}
    for k in names:
        # Equal signs cancel twice the smaller coefficient in the sum of the two budgets.
        u, v = a[k], b[k]*direction
        if u*v > 0:
            gain[0 if len(k)==1 else 1 if k.startswith('r') else 2] += 2*min(abs(u), abs(v))*costs[k]
        ends = (centers[k]-4*costs[k], centers[k]+4*costs[k])
        low[k], high[k] = ends if u > v else ends[::-1] if u < v else (centers[k], centers[k])
    def error(x):
        return value(a, x)-direction*value(b, x)
    d, lo, hi = error(centers), error(low), error(high)
    if lo+hi != 2*d or lo > hi:
        raise ValueError('corner values')
    q = (hi-lo)/8
    factor = None if q == 0 and d else F(0) if q == 0 else abs(d)/q
    reading = None
    if lo <= 0 <= hi:
        # Interpolate along the segment between opposite extremizers.
        mix = -lo/(hi-lo) if hi != lo else F(1, 2)
        at = {k: (1-mix)*low[k]+mix*high[k] for k in names}
        if error(at) or any(abs(at[k]-centers[k]) > 4*costs[k] for k in names):
            raise ValueError('shared reading')
        reading = value(a, at)
    return d, q+sum(gain), q, *gain, max(lo, -hi), factor, reading


def allowed(p):
    return {'same', 'both'} if p == 'pairs' else {'same'}


@cache
def options(p):
    return {(edge(r), r['orientation']): r for r in data('orientations') if r['problem']==p}


@cache
def links(p):
    return {edge(r): r for r in data('links') if r['problem']==p}


def site_links(p, site, method):
    return {e for e, r in links(p).items() if r[method]=='1' and (site[0]=='all' or key(r)==site)}


class Archives(unittest.TestCase):
    def test_frozen(self):
        ev = DOCS/'r397'
        for path, expected in [('PLAN.md', '5d5a731cf58a67d52e3c4294bb22e1344f33d12a6e0893ad2e4a15deacd38e40'),
                               ('inputs.sha256', '2fe142aea049ded9fea21ab2a800b1f413c3e473be82433c18f5aebd731b4ec6')]:
            self.assertEqual(sha256((ev/path).read_bytes()).hexdigest(), expected)
        files = [line.split() for line in (ev/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(files), len({n for h, n in files})), (557, 557))
        for h, n in files:
            self.assertEqual(sha256((ROOT/n).read_bytes()).hexdigest(), h)

    def test_inventory(self):
        expected = dict(terms=320, orientations=1479, links=1080, summary=44, certificates=44)
        self.assertEqual({p.stem: len(data(p.stem)) for p in (DOCS/'r397').glob('*.csv')}, expected)
        sites = {key(r) for r in table('assignments', 394)} | {('all', '')}
        for name in ('summary', 'certificates'):
            self.assertEqual({(r['problem'], key(r), r['method']) for r in data(name)},
                             set(product(PROBLEMS, sites, ('signed', 'absolute'))))

    def test_terms(self):
        saved = {(key(r), r['side'], r['term']): (F(r['center']), F(r['cost'])) for r in data('terms')}
        self.assertEqual(saved, bank())
        self.assertEqual(len(saved), 320)

    def test_all_marginals(self):
        for r in table('sections', 394):
            i, j = int(r['first']), int(r['second'])
            for sign, (u, v) in ((1, (i, j)), (-1, (j, i))):
                a = coefficients(u, v)
                items = {k: bank()[key(r), r['side'], k] for k in a}
                self.assertEqual(sum(t*items[k][0] for k, t in a.items()), sign*F(r['observed']))
                self.assertEqual(sum(abs(t)*items[k][1] for k, t in a.items()), F(r['cost']))
        for i in range(5):
            self.assertFalse(coefficients(i, i))

    def test_recover_all_choices(self):
        for p in PROBLEMS:
            expected = {e: d for e, d in intersections(p).items()
                        if key(records(p)[e[0]]) == key(records(p)[e[1]])}
            self.assertEqual(set(links(p)), set(expected))
            self.assertEqual(set(options(p)), {(e, s) for e, d in expected.items() for s in d['signs']})
            for e, d in expected.items():
                self.assertEqual(set(links(p)[e]['separate'].split()), d['signs'])
                self.assertEqual(int(links(p)[e]['signed_prior']), d['signed'])
                self.assertEqual(key(links(p)[e]), key(records(p)[e[0]]))

    def test_every_orientation(self):
        columns = 'difference separate cost slope position edge gap multiplier reading'.split()
        for p in PROBLEMS:
            for ((i, j), name), r in options(p).items():
                self.assertEqual(key(r), key(records(p)[i]))
                self.assertEqual(int(r['signed']), name in allowed(p))
                fits = True
                for side, sign in zip(SIDES, SIGN[name], strict=True):
                    expected = terms(p, i, j, side, sign)
                    for field, val in zip(columns, expected, strict=True):
                        v = r[side+'_'+field]
                        self.assertEqual(F(v) if v else None, val)
                    self.assertLessEqual(expected[2], expected[1])
                    fits &= expected[-1] is not None
                self.assertEqual(int(r['possible']), fits)

    def test_link_decisions(self):
        for p in PROBLEMS:
            for e, r in links(p).items():
                before = {s: options(p)[e, s] for s in r['separate'].split()}
                after = {s for s, v in before.items() if v['possible']=='1'}
                self.assertEqual(set(r['consistent'].split()), after)
                for method, valid in [('signed', allowed(p)), ('absolute', set(SIGN))]:
                    old, keep = before.keys() & valid, after & valid
                    self.assertEqual(int(r[method+'_prior']), bool(old))
                    self.assertEqual(int(r[method]), bool(keep))
                    gaps = [max(F(before[k][s+'_gap']) for s in SIDES) for k in old]
                    self.assertEqual(r[method+'_gap'], str(min(gaps)) if old else '')
                    if keep:
                        factors = {k: max(F(before[k][s+'_multiplier']) for s in SIDES) for k in keep}
                        self.assertEqual(F(r[method+'_factor']), min(factors.values()))
                        self.assertEqual(factors[r[method+'_choice']], min(factors.values()))
                        self.assertLessEqual(min(factors.values()), 4)
                    else:
                        self.assertEqual(r[method+'_choice']+r[method+'_factor'], '')
                        self.assertTrue(all(g > 0 for g in gaps))

    def test_summary(self):
        for r in data('summary'):
            p, site, method = r['problem'], key(r), r['method']
            use = site if site[0] != 'all' else None
            a, b = subset(p, 'alert', use), subset(p, 'accurate', use)
            n = sum(key(x) == key(y) for x in a.values() for y in b.values())
            self.assertEqual((int(r['alerts']), int(r['accurate']), int(r['checked'])), (len(a), len(b), n))
            old = {e for e, d in contacts(p).items() if e[0] in a and e[1] in b and d['same_map']=='1'
                   and (method=='absolute' or d['signed']=='1')}
            current = site_links(p, site, method)
            self.assertTrue(current <= old)
            self.assertEqual((int(r['separate']), int(r['consistent']), int(r['excluded'])),
                             (len(old), len(current), len(old-current)))
            self.assertEqual(int(r['alert_touched']), len({i for i, j in current}))
            self.assertEqual(int(r['accurate_touched']), len({j for i, j in current}))
            for label, scale in [('central', 0), ('boundary', 4)]:
                self.assertEqual(int(r[label]), sum(F(links(p)[e][method+'_factor'])==scale for e in current))

    def test_matchings_and_covers(self):
        sizes = {(r['problem'], key(r), r['method']): int(r['disjoint']) for r in data('summary')}
        for r in data('certificates'):
            row = r['problem'], key(r), r['method']
            keep = site_links(*row)
            matches = [tuple(map(int, x.split('/'))) for x in r['matching'].split()]
            self.assertTrue(set(matches) <= keep)
            self.assertEqual(len(matches), sizes[row])
            self.assertEqual(len({i for e in matches for i in e}), 2*len(matches))
            a, b = set(ids(r['cover_alert'])), set(ids(r['cover_accurate']))
            self.assertEqual(len(a)+len(b), sizes[row])
            self.assertTrue(all(i in a or j in b for i, j in keep))

    def test_effect_of_slopes(self):
        for p, method in product(PROBLEMS, ('absolute', 'signed')):
            keep = set()
            for (e, name), r in options(p).items():
                if method=='signed' and name not in allowed(p):
                    continue
                if all(abs(F(r[s+'_difference'])) <= 4*(F(r[s+'_separate'])-F(r[s+'_slope'])) for s in SIDES):
                    keep.add(e)
            self.assertEqual(keep, site_links(p, ('all', ''), method))

    def test_two_original_examples_and_one_survivor(self):
        result = links('pairs')
        self.assertEqual(result[1489, 1485]['consistent'], 'far')
        self.assertEqual(result[1392, 1428]['consistent'], '')
        self.assertEqual(result[1392, 1278]['signed_choice'], 'same')
        r = options('pairs')[(1392, 1428), 'both']
        self.assertGreater(F(r['facing_gap']), F(11, 10**6))
        self.assertLess(F(r['far_gap']), 0)
