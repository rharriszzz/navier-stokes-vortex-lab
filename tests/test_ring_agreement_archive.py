"""Recover R388 decisions directly from signed nodal readings, standard library only."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import unittest

from tests.test_ring_gain_archive import (DOCS, METHODS, ORIGINS, ROOT, SIDES, number, site,
                                          table, up)
from tests.test_ring_outline_archive import OFFSETS, below, get, velocities, weights
from tests.test_ring_retrace_archive import edge, lookup, offset

MODELS = ('paired', 'separate')


def data(name):
    return table(name, 388)


def key(r):
    return r['case'], r['width_mm']


@lru_cache(None)
def records():
    return {(*key(r), r['index']): r for r in data('readings')}


def pair(r):
    return [records()[*key(r), r[k]] for k in ('first', 'second')]


@lru_cache(None)
def nodal(case, width, side, index):
    dx, dz = OFFSETS[index]
    v = velocities(case, width)
    w = weights(case, side, dx, dz)
    net = sum(a*v[j][0]+b*v[j][1] for j, (a, b, _, _) in w.items())
    loop = sum(b*v[j][0]-a*v[j][1] for j, (a, b, _, _) in w.items())
    return net, loop if side == 'facing' else -loop


def by_ratio(h, l):
    # Compare positive larger and smaller readings. No calibrated estimate.
    return 100*(1-l/h)/(1+l/h)


def classify(lo, hi):
    return 'incompatible' if lo > 1 else 'compatible' if hi < 1 else 'open'


def ident(r):
    return {k: r[k] for k in ('case', 'width_mm', 'first', 'second', 'model')}


class OriginalInputs(unittest.TestCase):
    def test_frozen_inputs(self):
        p = DOCS/'r388'
        for f, checksum in [
                ('PLAN.md', '77de42bdb5019d48791c95674bf12c737a51398ca126d35ecab3096c12d4b0ae'),
                ('inputs.sha256', '8a8b65f1995e32f93bc2d72aaeebb11e5ee3cdd88dc7da130c48627815fd7752')]:
            self.assertEqual(sha256((p/f).read_bytes()).hexdigest(), checksum)
        entries = [line.split() for line in (p/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(entries), len(set(n for h, n in entries))), (351, 351))
        for h, n in entries:
            self.assertEqual(sha256((ROOT/n).read_bytes()).hexdigest(), h, n)

    def test_complete_pairs(self):
        sites = [key(r) for r in table('scales', 387)]
        self.assertEqual(len(set(sites)), 10)
        self.assertEqual(list(records()), [(*k, str(i)) for k in sites for i in range(25)])
        self.assertEqual([(*key(r), r['first'], r['second'], r['model']) for r in data('comparisons')],
                         [(*k, str(i), str(j), m) for k in sites for i, j in combinations(range(25), 2)
                          for m in MODELS])
        self.assertEqual(len(data('readings')), 250)

    def test_all_signed_node_products_and_costs(self):
        for r in data('readings'):
            values = []
            for side, i in zip(SIDES, divmod(int(r['index']), 5), strict=True):
                value, _ = nodal(*key(r), side, i)
                self.assertEqual(value, F(r[side]))
                c = get('uncertainty', **site(r), side=side, **offset(i))
                self.assertEqual(number(r, side+'_cost'), number(c, 'endpoint'))
                values.append(value)
            x = values[1]-values[0]
            radius = number(r, 'facing_cost')+number(r, 'far_cost')
            self.assertEqual((F(r['value']), F(r['radius'])), (x, radius))
            self.assertEqual(number(r, 'strict_low'), below(x-4*radius))
            self.assertGreater(x-4*radius, F('7.525'))
            self.assertEqual((F(r['lower'])*101, F(r['upper'])*99), (100*x, 100*x))

    def test_projection_controls(self):
        for r in data('readings'):
            errors = []
            for o, p in product(ORIGINS, METHODS):
                parts = []
                for s, i in zip(SIDES, divmod(int(r['index']), 5), strict=True):
                    t = get('integrals', **site(r), side=s, **offset(i), origin=o, method=p)
                    parts.append(F(t['x'])+F(t['z']))
                errors.append(abs(parts[1]-parts[0]-F(r['value'])))
            self.assertEqual(number(r, 'path_error'), up(max(errors)))
            self.assertLess(max(errors), F('5e-10'))

    def test_known_verdict_only_afterwards(self):
        old = {(*key(r), r['dx_um'], r['dz_um'], r['far_dx_um'], r['far_dz_um'], r['model']): r
               for r in table('summary', 385)}
        for r in data('readings'):
            f, g = divmod(int(r['index']), 5)
            for m in MODELS:
                p = old[*key(r), *OFFSETS[f], *OFFSETS[g], m]
                q = lookup('assignments', **site(r), index=r['index'], model=m)
                self.assertEqual(p['decision'], q['decision'])
                self.assertLess(abs(F(r['value'])+number(p, 'contrast')), F('1e-8'))
                self.assertEqual(-number(p, 'estimate'), number(q, 'slowing'))

    def test_adjusted_readings(self):
        for r in data('comparisons'):
            x, y = pair(r)
            a, b = F(x['value']), F(y['value'])
            c = F(x['radius'])+F(y['radius'])
            self.assertEqual((F(r['total']), F(r['change']), F(r['sum_cost'])), (b+a, b-a, c))
            self.assertEqual(F(r['best']), (a+b)/2)
            self.assertEqual(F(r['lower']), max(F(x['lower']), F(y['lower'])))
            self.assertEqual(F(r['upper']), min(F(x['upper']), F(y['upper'])))
            self.assertEqual(float(r['percent']), float(by_ratio(max(a, b), min(a, b))))

    def test_all_section_changes_and_loop_counts(self):
        for r in data('comparisons'):
            positions = [divmod(int(r[k]), 5) for k in ('first', 'second')]
            clear = fixed = 0
            for side, (i, j) in zip(SIDES, zip(*positions), strict=True):
                old, new = nodal(*key(r), side, i), nodal(*key(r), side, j)
                for k, kind in enumerate(('net', 'loop')):
                    delta, _, e, _ = edge(r, side, kind)
                    self.assertEqual(new[k]-old[k], delta)
                    if k:
                        clear += abs(delta) > 4*e
                    else:
                        self.assertEqual(number(r, side+'_cost'), e)
                fixed += i == j
            self.assertEqual((clear, fixed), (int(r['resolved']), int(r['fixed'])))
            ref = lookup('comparisons', **ident(r))
            for k in ('two_points', 'outcomes', 'resolved', 'fixed'):
                self.assertEqual(r[k], ref[k])


class IntervalTests(unittest.TestCase):
    def test_distances(self):
        for r in data('comparisons'):
            x, y = pair(r)
            u = F(y['lower'])-F(x['upper'])
            v = F(x['lower'])-F(y['upper'])
            self.assertEqual((u*9999, v*9999), (100*F(r['forward']), 100*F(r['reverse'])))
            c = number(r, 'facing_cost')+number(r, 'far_cost')
            e = 100*c+F(x['radius'])+F(y['radius'])
            self.assertEqual((F(r['change_cost']), F(r['radius'])), (c, e))
            l, h = [max(u, v)*9999/100+s*4*e for s in (-1, 1)]
            self.assertEqual((number(r, 'strict_low'), number(r, 'strict_high')), (below(l), up(h)))
            self.assertEqual(r['decision'], classify(l+1, h+1))

    def test_direct_ratio_corners_and_interior(self):
        for r in data('comparisons'):
            s, d, a, b = [F(r[k]) for k in ('total', 'change', 'sum_cost', 'change_cost')]
            ratios = []
            for k, t in product((-4, 4), repeat=2):
                x, y = sorted(((s+k*a+d+t*b)/2, (s+k*a-d-t*b)/2))
                self.assertGreater(x, 0)
                ratios.append(by_ratio(y, x))
                self.assertEqual(101*x < 99*y, ratios[-1] > 1)
            if abs(d) <= 4*b:
                ratios.append(F(0))
            self.assertEqual((number(r, 'low_percent'), number(r, 'high_percent')),
                             (below(min(ratios)), up(max(ratios))))
            self.assertEqual(classify(min(ratios), max(ratios)), r['decision'])

    def test_examples(self):
        self.assertEqual(len(data('examples')), 36)
        for r in data('examples'):
            x, y = F(r['x']), F(r['y'])
            m = 99*max(x, y)-101*min(x, y)
            e = 4*F(r['radius'])
            expected = 'incompatible' if m > e else 'compatible' if m < -e else 'open'
            self.assertEqual(r['decision'], expected)
            self.assertEqual(float(by_ratio(max(x, y), min(x, y))), float(r['percent']))

    def test_unchanged_sign_under_scale(self):
        for r in data('comparisons'):
            k = F(97, 61)
            a, b = sorted(k*F(w['value']) for w in pair(r))
            worst = 4*k*F(r['radius'])
            self.assertEqual(r['decision'] == 'incompatible', 99*b > 101*a+worst)
            self.assertEqual(r['decision'] == 'compatible', 101*a > 99*b+worst)

    def test_report_groups(self):
        groups = {(s, p, m) for s, p, m in product(('incompatible', 'compatible', 'open'),
                   ('above', 'below', 'unresolved'), MODELS)}
        for row in data('summary'):
            k = ('decision', 'two_points', 'model')
            groups.remove(tuple(row[x] for x in k))
            rows = [r for r in data('comparisons') if all(r[x] == row[x] for x in k)]
            quiet = [r for r in rows if r['resolved'] == '0']
            counts = Counter(r['outcomes'] for r in rows)
            expected = [len(rows), len(quiet), sum(r['resolved'] == '1' for r in rows),
                        sum(r['resolved'] == '2' for r in rows), counts['pass_pass'], counts['pass_fail'],
                        counts['fail_fail'], sum('unresolved' in r['outcomes'] for r in rows),
                        sum(r['fixed'] == '0' for r in quiet), len(set(map(key, rows))),
                        len(set(map(key, quiet)))]
            self.assertEqual(list(map(int, list(row.values())[3:])), expected)
        self.assertFalse(groups)

    def test_totals_and_known_outcomes(self):
        for m, wanted in zip(MODELS, ((145, 2850, 5, 87, 450), (0, 2200, 800, 0, 52)), strict=True):
            rows = [r for r in data('comparisons') if r['model'] == m]
            counts = Counter(r['decision'] for r in rows)
            bad = [r for r in rows if r['decision'] == 'incompatible']
            self.assertTrue(all(r['outcomes'] == 'pass_fail' for r in bad))
            self.assertEqual((counts['incompatible'], counts['compatible'], counts['open'],
                              sum(r['resolved'] == '0' for r in bad),
                              sum(r['decision'] == 'compatible' and r['outcomes'] == 'fail_fail'
                                  for r in rows)), wanted)

    def test_original_is_not_required(self):
        quiet = [r for r in data('comparisons') if r['model'] == 'paired'
                 and r['resolved'] == '0' and r['decision'] == 'incompatible']
        self.assertEqual(len(set(map(key, quiet))), 10)
        self.assertTrue(all(r['first'] != '0' and r['fixed'] == '0' for r in quiet))
        self.assertEqual(sum(r['two_points'] == 'unresolved' for r in quiet), 2)
