"""Independent R337 reconstruction from decimal tables. Standard library only."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from hashlib import sha256
import json
import math
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'
SOURCE = ROOT/'r337'
GRIDS = (64, 128, 256)
SPEEDS = D(1)/16, D(1)/32
PI = D('3.14159265358979323846264338327950288419716939937510582097494459')
BALANCE = D('1e-18')


def read(stage):
    with (ROOT/stage/'phases.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if [(int(r['n']), int(r['phase'])) for r in rows] != [(n, k) for n in GRIDS for k in range(n)]:
        raise ValueError('incomplete phase join')
    return {n: [{k: D(v) for k, v in r.items()} for r in rows if int(r['n']) == n] for n in GRIDS}


def floor(key):
    return D('1e-11') if 'rho' in key.split('_') else D('1e-5')


def signs(x, y, eps):
    s = [a*b for a, b in zip(x, y, strict=True) if min(abs(a), abs(b)) > eps]
    return dict(same=sum(v > 0 for v in s), opposite=sum(v < 0 for v in s),
                unresolved=len(x)-len(s))


def roots():
    """Build sin and cos on the 256 phases by half angles and rotations."""
    c = D(0)
    for _ in range(6):
        c = ((1+c)/2).sqrt()
    s = (1-c*c).sqrt()
    x, y = D(1), D(0)
    for _ in range(256):
        yield x, y
        x, y = c*x-s*y, s*x+c*y


def fourier(table):
    """Differentiate the even extension using an independent cosine transform."""
    c, s = zip(*roots())

    def differentiate(values, order):
        modes = [(values[0]+(-1)**m*values[-1]
                  +2*sum(c[k*m % 256]*values[k] for k in range(1, 128)))/128
                 for m in range(1, 129)]
        modes[-1] /= 2
        trig = s if order % 2 else c
        sign = (-1)**((order+1)//2)
        return [sign*sum(m**order*t*trig[m*k % 256] for m, t in enumerate(modes, 1))
                for k in range(129)]

    columns = {k: [r[k] for r in table] for k in ('rho', 'J', 'p_R', 'p_J')}
    series = {(k, j): differentiate(v, j) for k, v in columns.items()
              for j in (range(2, 6) if k in ('rho', 'J') else (1, 2))}
    a = D(5)/24
    # Direct square moments for x+2y. The mean fourth power includes 6 x²(2y)².
    b = (D(17)/80+D(24)/144)/24
    weight = (5*a+D(17)/6)/12
    coeff = []
    for k, r in enumerate(table):
        x, y = series['rho', 2][k], series['J', 2][k]
        value = -a*a*(r['rr']*x*x+2*r['rj']*x*y+r['jj']*y*y)/2
        for q, p in (('rho', 'p_R'), ('J', 'p_J')):
            value += (b*r[p]*series[q, 4][k]+weight*series[p, 1][k]*series[q, 3][k]
                      +a*a*series[p, 2][k]*series[q, 2][k])
        coeff.append(value)
    return series['rho', 5], series['J', 5], differentiate(coeff, 1)


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((SOURCE/'controls.json').read_text())
        cls.mean, cls.flux, cls.h, cls.old, cls.rows = map(read, ('r325', 'r326', 'r335', 'r336', 'r337'))
        with (SOURCE/'points.csv').open() as stream:
            cls.points = [{k: D(v) for k, v in r.items()} for r in csv.DictReader(stream)]

    def setUp(self):
        self.enterContext(localcontext()).prec = 64

    def close(self, a, b):
        self.assertTrue(math.isclose(a, float(b), rel_tol=1.e-12, abs_tol=1.e-18), (a, b))

    def test_bindings(self):
        for file, key in [('points.csv', 'point'), ('phases.csv', 'phases')]:
            self.assertEqual(sha256((SOURCE/file).read_bytes()).hexdigest(), self.data[key+'_sha256'])
        self.assertEqual([g['n'] for g in self.data['grids']], list(GRIDS))
        self.assertEqual([p['phase'] for p in self.points], list(range(129)))
        self.assertEqual(self.data['digits'], [56, 72])
        self.assertEqual(D(self.data['step']), D('1e-10'))
        self.assertEqual(self.data['rate_floor'], 1.e-5)
        self.assertEqual(self.data['pressure_floor'], 1.e-7)
        self.assertEqual(self.data['scalar_floors'], dict(rho=1.e-11, J=1.e-5, total=1.e-5))
        for g in self.data['grids']:
            self.assertEqual(g['distinct'], len({(r['rho'], r['I']) for r in self.mean[g['n']]}))

    def test_exact_moments(self):
        with (ROOT/'r320/isobar.csv').open() as stream:
            rho = [F(r['rho']) for r in csv.DictReader(stream)]
        water = (rho[128]+rho[64]-2*rho[0])/10000
        for key, mass, speed in [('water', water, F(1, 16)), ('cubic', F(-5), F(1))]:
            group = self.data['moments'][key]
            self.assertLess(F(group['rejected_torque']), 0)
            self.assertEqual(len(group), 9)
            for label, record in group.items():
                if label == 'rejected_torque':
                    continue
                self.assertEqual(record['error'], ['0', '0'])
                self.assertEqual(record['torque'], '0')
                self.assertEqual(record['first_rate'], record['momentum'])
                self.assertEqual(record['cross'][0], record['cross'][1])
            base = group['horizontal']
            self.assertEqual(F(base['excess_mass']), mass)
            self.assertEqual(list(map(F, base['first_rate'])), [mass*speed, mass*speed/2])
            self.assertEqual(F(base['cross'][0]), mass*speed*speed/2)
            self.assertEqual(base, group['translated'])
        self.assertEqual(F(self.data['moments']['cubic']['rejected_torque']), F(-8, 45))

    def test_shared_cuts_and_both_scalar_rates(self):
        for n in GRIDS:
            for k, row in enumerate(self.rows[n]):
                m, f = self.mean[n][k], self.flux[n][k]
                for name, src in [('rho', 'rho'), ('J', 'I')]:
                    rates = []
                    for step, speed, axis in ((1, SPEEDS[0], '_x'), (2, SPEEDS[1], '_y')):
                        def cut(i):
                            return sum(w*self.mean[n][(i+j*step) % n][src]
                                       for j, w in zip((-1, 0, 1, 2), (-1, 7, 7, -1)))/12
                        v = speed*(cut(k-step)-cut(k))*10*n
                        exact = m[src+'_rate']/2
                        centered = f[src+'_rate'+axis]
                        for rule, value in [('fourth', v), ('added', v-exact), ('exact', exact),
                                            ('centered', centered), ('baseline', centered-exact)]:
                            self.assertLess(abs(value-row[rule+'_'+name+axis]), BALANCE)
                        rates.append(v)
                    self.assertLess(abs(sum(rates)-row['fourth_'+name]), BALANCE)
                for rule in ('fourth', 'added', 'exact', 'centered', 'baseline'):
                    kinetic = sum(w*w for w in SPEEDS)*row[rule+'_rho']/2
                    self.assertLess(abs(row[rule+'_total']-row[rule+'_J']-kinetic), BALANCE)

    def test_full_and_adjusted_derivative(self):
        for n in GRIDS:
            for k, row in enumerate(self.rows[n]):
                h, d, s = self.h[n][k], self.old[n][k], self.flux[n][k]
                for name, source in [('exact', 'exact'), ('centered', 'centered'), ('baseline', 'transport')]:
                    for part in ('full', 'hessian', 'gradient', 'estimate', 'adjusted'):
                        self.assertEqual(row[name+'_'+part], d[source+'_'+part])
                for key, axis in [('fourth', ''), ('added', ''), ('added', '_x'), ('added', '_y')]:
                    def rates(i):
                        return tuple(self.rows[n][i][key+'_'+name+axis] for name in ('rho', 'J'))
                    r, j = rates(k)
                    full = s['p_R']*r+s['p_J']*j
                    prefix = key+axis+'_'
                    self.assertLess(abs(row[prefix+'full']-full), BALANCE)
                    result = full
                    for step, direction in ((1, 'x'), (2, 'y')):
                        i, l = (k+step) % n, (k-step) % n
                        x, y = (self.mean[n][i][q]-self.mean[n][l][q] for q in ('rho', 'I'))
                        dx, dy = (a-b for a, b in zip(rates(i), rates(l)))
                        L = (r*(d['rrr']*x*x+2*d['rrj']*x*y+d['rjj']*y*y)
                             +j*(d['rrj']*x*x+2*d['rjj']*x*y+d['jjj']*y*y))/96
                        M = (h['rr']*x*dx+h['rj']*(x*dy+y*dx)+h['jj']*y*dy)/48
                        if not axis:
                            self.assertLess(abs(row[prefix+'hessian_'+direction]-L), BALANCE)
                            self.assertLess(abs(row[prefix+'gradient_'+direction]-M), BALANCE)
                        result += L+M
                    self.assertLess(abs(row[prefix+'adjusted']-result), BALANCE)
                    if not axis:
                        for part in ('full', 'hessian', 'gradient', 'estimate', 'adjusted'):
                            self.assertLess(abs(row[prefix+part]-row[prefix+'secant_'+part]), D('1e-5'))
                self.assertLess(abs(row['added_density']-s['p_R']*row['added_rho']), BALANCE)
                self.assertLess(abs(row['added_energy']-s['p_J']*row['added_J']), BALANCE)

    def test_point_coefficients(self):
        for key, values in zip(('rho5', 'J5', 'change'), fourier(self.points)):
            for p, v in zip(self.points, values, strict=True):
                self.assertLess(abs(p[key]-v), BALANCE)
        with (ROOT/'r320/isobar.csv').open() as stream:
            for p, row in zip(self.points, csv.DictReader(stream), strict=True):
                r, j = p['rho'], p['J']
                self.assertLess(abs(r-D(row['rho'])), D('1e-12'))
                self.assertLess(abs(j-D(row['rho'])*D(row['s'])), D('1e-6'))
                self.assertLess(abs(p['p_J']*r/D(row['pe'])-1), D('1e-8'))
                self.assertLess(abs((p['p_R']+p['p_J']*j/r)/D(row['pr'])-1), D('1e-8'))

    def test_leading_errors(self):
        for n in GRIDS:
            for k, row in enumerate(self.rows[n]):
                p = self.points[min(k, n-k)*(256//n)]
                factor = (1 if k <= n//2 else -1)*(2*PI/n)**4
                coefficient = factor*(20*PI)*SPEEDS[0]/30
                for key in ('rho', 'J'):
                    x = coefficient*p[key+'5']
                    for axis, mult in [('_x', 1), ('_y', 16), ('', 17)]:
                        self.assertLess(abs(row['leading_added_'+key+axis]-mult*x), BALANCE)
                x = coefficient*(p['p_R']*p['rho5']+p['p_J']*p['J5'])
                average = -factor*(20*PI)/8*p['change']
                for key, value in [('added_x_full', x), ('added_y_full', 16*x),
                                   ('added_full', 17*x), ('added_adjusted', 17*x),
                                   ('exact_adjusted', average), ('fourth_adjusted', average+17*x)]:
                    self.assertLess(abs(row['leading_'+key]-value), BALANCE)

    def test_signs_closure_and_cancellation(self):
        for g in self.data['grids']:
            n = g['n']
            rows = self.rows[n]
            self.assertEqual(len(g['budgets']), 37)
            for pair, item in g['budgets'].items():
                a, b = pair.split('+')
                x, y, z = ([r[k] for r in rows] for k in (a, b, item['total']))
                self.assertLess(max(abs(u+v-w) for u, v, w in zip(x, y, z)), BALANCE)
                eps = floor(item['total'])
                for name, left, right in [('contributions', x, y), ('first_vs_sum', x, z),
                                         ('second_vs_sum', y, z)]:
                    self.assertEqual(item[name], signs(left, right, eps))
                cross = 2*sum(u*v for u, v in zip(x, y))/n
                self.close(item['cross'], cross)
                self.assertLess(abs(sum(w*w-u*u-v*v for u, v, w in zip(x, y, z))/n-cross), BALANCE)
            for key, relative in g['relative'].items():
                x, y, z = ([r[k] for r in rows] for k in (key, 'leading_'+key, 'gap_'+key))
                self.assertLess(max(abs(u-v-w) for u, v, w in zip(x, y, z)), BALANCE)
                self.assertEqual(g['prediction_signs'][key], signs(x, y, floor(key)))
                self.close(relative, (sum(w*w for w in z)/sum(u*u for u in x)).sqrt())

    def test_rms_extrema_orders_and_counts(self):
        previous = {}
        for g in self.data['grids']:
            rows = self.rows[g['n']]
            self.assertEqual(set(g['stats']), set(rows[0])-{'phase', 'n'})
            for key, v in g['stats'].items():
                a = [r[key] for r in rows]
                eps = floor(key)
                rms = (sum(x*x for x in a)/len(a)).sqrt()
                self.close(v['rms'], rms)
                self.close(v['minimum'], min(a))
                self.close(v['maximum'], max(a))
                self.close(v['minimum'], a[v['argmin']])
                self.close(v['maximum'], a[v['argmax']])
                self.assertEqual(v['positive'], sum(x > eps for x in a))
                self.assertEqual(v['negative'], sum(x < -eps for x in a))
                self.assertEqual(v['unresolved'], sum(abs(x) <= eps for x in a))
                if min(previous.get(key, D(0)), rms) > eps:
                    self.close(v['order'], math.log2(previous[key]/rms))
                else:
                    self.assertIsNone(v['order'])
                previous[key] = rms
            for key, ratio in g['transport_over_averaging'].items():
                self.close(ratio, previous['added_'+key]/previous['exact_'+key])

    def test_decisions(self):
        d = self.data['decision']
        grids = self.data['grids']
        for key, accepted in d['orders'].items():
            target = 2 if key.startswith('baseline') or key in ('fourth_full', 'centered_adjusted') else 4
            if key == 'added_estimate':
                target = 6
            orders = [g['stats'][key]['order'] for g in grids[1:]]
            self.assertEqual(accepted, all(o is not None and abs(o-target) <= .25 for o in orders))
        self.assertEqual(d['same_fourth_order'], d['orders']['added_adjusted'] and d['orders']['exact_adjusted'])
        self.assertEqual(d['close'], {k: v < .01 for k, v in grids[-1]['relative'].items()})
        for key, labels in d['larger_rms'].items():
            for g, label in zip(grids, labels, strict=True):
                ratio = g['transport_over_averaging'][key]
                self.assertEqual(label, 'transport' if ratio > 1 else 'averaging' if ratio < 1 else 'equal')
