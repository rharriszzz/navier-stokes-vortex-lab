"""R390. Recover physical scales, measured changes, strict decisions and counts from CSV."""
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import cos, radians, sin, sqrt
import unittest

from tests.test_ring_agreement_archive import nodal
from tests.test_ring_gain_archive import DOCS, ROOT, SIDES, number, site, table, up
from tests.test_ring_outline_archive import OFFSETS
from tests.test_ring_retrace_archive import lookup
from tests.test_ring_secant_archive import fetch, sign

MODELS = ('direct', 'paired', 'separate')
SETS = ('sections', 'assignments', 'comparisons')


def data(name):
    return table(name, 390)


def shift(i, j):
    return tuple(int(b)-int(a) for a, b in zip(OFFSETS[i], OFFSETS[j], strict=True))


def edges(group, r):
    i, j = int(r['first']), int(r['second'])
    if group == 'sections':
        return [(r['side'], i, j, 1)]
    return [('facing', i//5, j//5, -1), ('far', i%5, j%5, 1)]


def costs(r, side, i, j):
    if i == j:
        return 0, 0, 0
    a, b = sorted((i, j))
    fields = dict(**site(r), side=side, first=str(a), second=str(b), quantity='net')
    original = lookup('sections', **fields)
    paired = number(original, 'paired')
    direct = number(fetch('sections', **fields), 'direct') if a else paired
    return direct, paired, number(original, 'separate')


def records():
    for group in SETS:
        for r in data(group):
            yield group, r


def radical():
    with localcontext() as ctx:
        ctx.prec = 80
        return F(Decimal(3).sqrt())


ROOT3 = radical()


def prediction(r):
    return F(r['a'])+F(r['b'])*ROOT3


def residual_sign(x, e):
    return 'positive' if x > 4*e else 'negative' if x < -4*e else 'unresolved'


class Inputs(unittest.TestCase):
    def test_plan_and_manifest(self):
        path = DOCS/'r390'
        for name, h in [('PLAN.md', '06907fc99bb75a8ab3744bca732e19d0807699132ac7fdb9b7bcc6bff658b716'),
                        ('inputs.sha256', 'f392dbb5deee50498bfe6ada4d0ff5ed9eede04d05c992c8538032e8cc1db7bd')]:
            self.assertEqual(sha256((path/name).read_bytes()).hexdigest(), h)
        entries = [s.split() for s in (path/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(entries), len(set(p for h, p in entries))), (393, 393))
        for h, p in entries:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(), h, p)

    def test_positions(self):
        maps = [(r['case'], r['width_mm']) for r in table('scales', 387)]
        for group, expected in [('sections', list(combinations(range(5), 2))),
                                ('assignments', [(0, i) for i in range(25)]),
                                ('comparisons', list(combinations(range(25), 2)))]:
            sides = SIDES if group == 'sections' else (None,)
            self.assertEqual([(r['case'], r['width_mm'], r.get('side'), int(r['first']),
                               int(r['second'])) for r in data(group)],
                             [(*k, s, i, j) for k in maps for s in sides for i, j in expected])

    def test_axes_and_units(self):
        self.assertEqual(len(data('geometry')), 2)
        for r in data('geometry'):
            side = 1 if r['side'] == 'facing' else -1
            self.assertEqual(float(r['tangent_y']), side)
            # Find the unit flight vector by the cross product radial × tangent.
            x, z = float(r['radial_x']), float(r['radial_z'])
            self.assertAlmostEqual(x*x+z*z, 1., places=14)
            self.assertAlmostEqual(-side*z, float(r['flight_x']), places=14)
            self.assertAlmostEqual(side*x, float(r['flight_z']), places=14)
            self.assertAlmostEqual(-side*z, .5, places=14)
            self.assertAlmostEqual(side*x, sqrt(.75), places=14)
            self.assertEqual(number(r, 'speed_mm_s'), F('0.0036')*1000/(4*F('.015')))
            self.assertEqual(number(r, 'enclosed_mm2_s'), 1800)
            self.assertEqual(number(r, 'radius_mm'), 15)

    def test_controls(self):
        self.assertEqual(len(data('circles')), 192)
        for r in data('circles'):
            t = radians(float(r['degrees']))
            v = -float(r['circulation'])/30
            self.assertAlmostEqual(float(r['axial']), v, places=11)
            self.assertAlmostEqual(float(r['radial']), 0., places=11)
            self.assertAlmostEqual(float(r['x']), v*sin(t), places=11)
            self.assertAlmostEqual(float(r['z']), v*cos(t), places=11)
            self.assertLess(float(r['error']), 1e-10)


class Measurements(unittest.TestCase):
    def test_every_original_product_and_numerical_allowance(self):
        for group, r in records():
            observed = 0
            terms = []
            dx = dz = 0
            for side, i, j, s in edges(group, r):
                data_at = lambda k: nodal(r['case'], r['width_mm'], side, k)[0]
                observed += s*(data_at(j)-data_at(i))
                terms.append(costs(r, side, i, j))
                x, z = shift(i, j)
                dx -= s*x
                dz -= s*z
            self.assertEqual(F(r['observed']), observed)
            multiplier = -1 if group == 'sections' else 1
            self.assertEqual((int(r['dx_um']), int(r['dz_um'])), (multiplier*dx, multiplier*dz))
            self.assertEqual((F(r['a']), F(r['b'])), (F(3*dx, 100), F(3*dz, 100)))
            for k, charges in zip(MODELS, zip(*terms, strict=True), strict=True):
                self.assertEqual(F(r[k]), sum(charges))
                self.assertEqual(r[k+'_sign'], sign(observed, sum(charges)))

    def test_independent_irrational_and_sign(self):
        for group, r in records():
            x, z = int(r['dx_um']), int(r['dz_um'])
            a, b = (x, z) if group != 'sections' else (-x, -z)
            dominant = a if a*a > 3*b*b else b
            direction = 'zero' if not dominant else 'negative' if dominant < 0 else 'positive'
            self.assertEqual(r['model_sign'], direction)
            p = prediction(r)
            self.assertEqual(float(r['predicted']), float(p))
            self.assertEqual(float(r['residual']), float(F(r['observed'])-p))
            self.assertEqual(number(r, 'root_cost'), up(abs(F(r['b']))/(2*10**24)))

    def test_all_residuals_and_ratios(self):
        for _, r in records():
            p, x = prediction(r), F(r['observed'])
            for k in MODELS:
                e = F(r[k])
                state = 'fixed' if not e else residual_sign(x-p, e)
                self.assertEqual(r[k+'_residual'], state)
            bound = 4*F(r['direct'])
            self.assertLessEqual(number(r, 'low_abs'), max(0, abs(x-p)-bound))
            self.assertGreaterEqual(number(r, 'high_abs'), abs(x-p)+bound)
            if p:
                a, b = sorted(((x-bound)/p, (x+bound)/p))
                self.assertLessEqual(number(r, 'low_ratio'), a)
                self.assertGreaterEqual(number(r, 'high_ratio'), b)
                self.assertEqual(float(r['ratio']), float(x/p))
            else:
                self.assertEqual((r['low_ratio'], r['high_ratio'], r['ratio']), ('', '', ''))

    def test_assignment_change_and_decision(self):
        raw = {(r['case'], r['width_mm'], r['index']): F(r['value']) for r in table('readings', 388)}
        for r in data('assignments'):
            key = (r['case'], r['width_mm'])
            self.assertEqual(raw[*key, r['second']]-raw[*key, '0'], F(r['observed']))
            previous = lookup('assignments', **site(r), index=r['second'], model='paired')
            self.assertEqual(r['decision'], previous['decision'])

    def test_scale_and_cross_labels(self):
        for r, prev in zip(data('comparisons'), table('comparisons', 389), strict=True):
            for k in ('case', 'width_mm', 'first', 'second', 'band', 'resolved', 'outcomes', 'two_points'):
                self.assertEqual(r[k], prev[k])
            scale = lookup('scales', **site(r))
            v, e = number(scale, 'factor'), -number(scale, 'effect')
            self.assertEqual(float(r['forecast_slowing']), float(v*prediction(r)))
            self.assertEqual(float(r['forecast_points']), float(100*v*prediction(r)/e))
            self.assertEqual(float(r['observed_points']), float(100*v*F(r['observed'])/e))
            self.assertEqual(prev['delta_pct'], r['observed_points'])


class Interpretation(unittest.TestCase):
    def test_summary(self):
        keys = set(product(SETS, MODELS, ('nonzero', 'zero', 'identity')))
        for r in data('summary'):
            name, m, group = r['table'], r['model'], r['prediction']
            keys.remove((name, m, group))
            def expected(w):
                if not F(w[m]):
                    return 'identity'
                return 'zero' if not F(w['a']) and not F(w['b']) else 'nonzero'
            rows = [w for w in data(name) if expected(w) == group]
            self.assertEqual(int(r['total']), len(rows))
            counts = Counter(w[m+'_sign'] for w in rows)
            for k in ['unresolved', 'fixed']:
                self.assertEqual(int(r[k]), counts[k])
            self.assertEqual(int(r['clear']), counts['positive']+counts['negative'])
            self.assertEqual(int(r['same']), sum(w[m+'_sign'] == w['model_sign'] for w in rows))
            self.assertEqual(int(r['opposite']), sum({w[m+'_sign'], w['model_sign']} ==
                                                    {'positive', 'negative'} for w in rows))
            self.assertEqual(int(r['clear_residual']), sum(w[m+'_residual'] in
                             ('negative', 'positive') for w in rows))
            if rows:
                self.assertEqual(float(r['max_difference']), max(abs(float(w['residual'])) for w in rows))
            else:
                self.assertFalse(r['max_difference'])
        self.assertFalse(keys)

    def test_all_eighty_individual_moves(self):
        rows = [r for r in data('sections') if r['first'] == '0']
        self.assertEqual(len(rows), 80)
        for r in rows:
            if r['side'] == 'facing':
                self.assertGreater(float(r['low_ratio']), 1.)
            else:
                self.assertLess(float(r['high_ratio']), 1.)
            self.assertEqual(r['model_sign'], r['direct_sign'])

    def test_zero_and_nonzero(self):
        rows = data('comparisons')
        nonzero = [r for r in rows if r['model_sign'] != 'zero']
        self.assertEqual(len(nonzero), 2820)
        self.assertTrue(all(r['model_sign'] == r['direct_sign'] for r in nonzero))
        self.assertEqual(sum(r['direct_residual'] != 'unresolved' for r in nonzero), 2339)
        zero = [r for r in rows if r['model_sign'] == 'zero']
        self.assertEqual((len(zero), sum(r['direct_sign'] != 'unresolved' for r in zero)), (180, 140))

    def test_signs_of_diagonal_changes(self):
        for sign_, expected in [(1, 'incompatible'), (-1, 'compatible')]:
            rows = [r for r in data('comparisons') if abs(int(r['dx_um'])) == 2
                    and int(r['dx_um'])*int(r['dz_um']) == 4*sign_]
            self.assertEqual(len(rows), 60)
            self.assertTrue(all(r['band'] == expected for r in rows))
            for r in rows:
                self.assertAlmostEqual(abs(float(r['predicted'])), .06*(sqrt(3)+sign_), places=14)
