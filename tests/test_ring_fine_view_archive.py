"""R440. Reconstruct the evidence and signed decisions independently from saved inputs."""
from collections import Counter
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from functools import partial
from hashlib import sha256
from itertools import product
from math import ceil, comb, cos, floor, fsum, pi, sin, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from physics_first import ring_fine_view_query as reader
from tests.check_ring_fine_view import BASE, audit, means, point, rational
from tests.test_ring_square_flux_archive import (
    CHANGES, DOCS, FLOOR, ORIGINS, ROOT, SIDES, SITE, STEP,
    exact_center, mass, pair, q, select, single, table,
)

HERE = DOCS/'r440'
all_rows = partial(table, n=440)
matching = partial(select, n=440)
one = partial(single, n=440)
SLOPES = F('.001'), F('.009')
A, ALLOWANCE = F(44, 45), F('.0000402')
PROBES = tuple(F(row['t']) for row in all_rows('nodes'))
SIDES_OF_TEST = ('lower', 'upper')
REF = single('reference', quantity='scale')
S, SMALL, LARGE = (-q(REF[k]) for k in ('center', 'high', 'low'))
DS = max(S-SMALL, LARGE-S)
PASSES = [dict(side=s, origin=o) for s, o in product(SIDES, ORIGINS)]


def up(value):
    return ceil(value/STEP)*STEP


def terms(side):
    r = single('decisions', kind='mean', side=side)
    m, l, u = (F(r[k]) for k in ('center', 'low', 'high'))
    return dict(minus=4*l-3*m, plus=5*m-4*u)


def charge(h, slope):
    return slope*A*(S*h+4*(LARGE*ALLOWANCE+DS*h))


def derivative_check(side, origin):
    b = mass(side, origin)
    p = [sum((n+1)**i*x for n, x in enumerate(b)) for i in range(6)]

    def norm(v, minimum, maximum):
        out = [maximum]
        for i in range(1, 5):
            correction = sum(comb(i, j)*(v[j]*v[i-j]+out[j]*out[i-j]) for j in range(1, i))
            out.append(v[i]+correction/(2*minimum))
        return out

    def fourth(v, w):
        return v[0]*w[4]+4*v[1]*w[3]+6*v[2]*w[2]+4*v[3]*w[1]+v[4]*w[0]

    speed = norm(p[1:], b[0]-sum(b[1:]), p[1])
    result = {'length': (speed[4], p[1])}
    for name, size in [('coarse', 1), ('fine', 2)]:
        d = norm(p, F(1, 5*size), F(41 if size == 1 else 21, 100))
        result[name] = (fourth(d, speed), d[0]*p[1])
    for name, k in [('wide', 13), ('narrow', 26)]:
        v = [F(13, 8*k)]
        for i in range(4):
            v.append(k*sum(comb(i, j)*v[j]*p[i+1-j] for j in range(i+1)))
        result[name] = (fourth(v, p[1:]), v[0]*p[1])
    return result, 2*p[2]+15*p[1]**2


class Recovery(unittest.TestCase):
    def test_plan_and_inputs(self):
        path = HERE/'inputs.sha256'
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),
                         '89339965900f8bf14a5e5624e4bc31ad04dbeb5af3a9ea1b8a6f7037a9304fce')
        lines = [line.split('  ') for line in path.read_text().splitlines()]
        self.assertEqual(len(lines), 1702)
        self.assertEqual(len(set(name for _, name in lines)), 1702)
        for expected, name in lines:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), expected, name)

    def test_table_counts(self):
        expected = dict(arcs=1284, support=8, derivatives=20, refinements=52, enclosures=124,
                        costs=124, sides=62, nodes=13, cutoffs=3, comparison=28, means=880,
                        waves=2, contacts=4, examples=12)
        self.assertEqual({f.stem: len(all_rows(f.stem)) for f in HERE.glob('*.csv')}, expected)
        self.assertEqual(sum(expected.values()), 2616)

    def test_addresses_and_patches(self):
        velocities = {pair(r) for r in select('velocities', 379, **SITE)}
        self.assertEqual(len(velocities), 220)
        for tag in PASSES:
            axes = []
            for r in matching('support', **tag):
                c, d, n = q(r['first']), q(r['last']), int(r['parents'])
                self.assertEqual((n-1, 2*n), (2*(d-c), int(r['children'])))
                self.assertTrue(c-F(1, 4) < F(r['low']) < F(r['high']) < d+F(1, 4))
                self.assertEqual(int(r['chords']), 64)
                old = single('support', axis=r['axis'], **tag)
                for k in ('first', 'last', 'low', 'high', 'second'):
                    self.assertEqual(r[k], old[k])
                axes.append([c+F(j, 2) for j in range(n)])
            actual = {(F(r['x']), F(r['z'])) for r in matching('means', side=tag['side'])}
            self.assertEqual(actual, set(product(*axes)))
            self.assertEqual(len(actual), 110)
            self.assertTrue(actual <= velocities)

    def test_walk_and_events(self):
        for tag in PASSES:
            arcs = matching('arcs', **tag)
            self.assertEqual([int(r['index']) for r in arcs], list(range(len(arcs))))
            self.assertEqual([arcs[0][k] for k in ('x', 'z', 'fine_x', 'fine_z', 'active')],
                             [arcs[-1][k] for k in ('x', 'z', 'fine_x', 'fine_z', 'active')])
            self.assertEqual(F(arcs[0]['start']), 0)
            self.assertEqual(arcs[-1]['exit'], 'seam')
            self.assertAlmostEqual(float(F(arcs[-1]['stop'])), 2*pi, places=14)
            events = Counter()
            for a, b in zip(arcs, arcs[1:]):
                self.assertEqual(F(b['start'])-F(a['stop']), F(1, 2**37))
                self.assertLess(F(a['start']), F(a['stop']))
                for k in 'xz':
                    self.assertEqual(abs(F(a[k])-F(a['fine_'+k])), F(1, 8))
                e = a['exit']
                events[e, a['level']] += 1
                if e in ('x', 'z'):
                    self.assertEqual(a['active'], b['active'])
                    left, right = F(a['fine_'+e]), F(b['fine_'+e])
                    self.assertEqual(abs(left-right), F(1, 4))
                    self.assertEqual(left+right, 2*F(a['level']))
                    axis = 'fine_z' if e == 'x' else 'fine_x'
                    self.assertEqual(a[axis], b[axis])
                else:
                    self.assertEqual(e, 'switch')
                    j = int(a['level'])
                    self.assertEqual({int(a['active']), int(b['active'])}, {j, j+1})
            for r in matching('support', **tag):
                cuts = [n for (key, _), n in events.items() if key == r['axis']]
                self.assertEqual(cuts, [2]*13)
                self.assertEqual(sum(cuts), int(r['edges']))
            fine = one('refinements', setting='fine', **tag)
            for i in range(len(PROBES)):
                self.assertEqual(events['switch', str(i)], int(fine[f'changes{i}']))
                self.assertEqual(events['switch', str(i)] % 2, 0)

    def test_derivative_limits(self):
        for tag in PASSES:
            d, g = derivative_check(**tag)
            b = mass(**tag)
            for r in matching('derivatives', **tag):
                v, maximum = d[r['quantity']]
                self.assertEqual((F(r['fourth']), F(r['maximum']), F(r['gain_second'])),
                                 (up(v), up(maximum), up(g)))
                self.assertGreaterEqual(F(r['radius_tail']), sum(b[17:]))
                self.assertGreaterEqual(F(r['derivative_tail']), sum(i*b[i] for i in range(17, 65)))

    def test_simpson_charges(self):
        for tag in PASSES:
            arcs = matching('arcs', **tag)
            factor = F(0)
            for row in arcs:
                h = F(row['stop'])-F(row['start'])
                n = int(row['panels'])
                self.assertEqual(n, ceil(8192*float(h)/(2*pi)))
                factor += h**5/(2880*n**4)
            d, _ = derivative_check(**tag)
            for key, (fourth, maximum) in d.items():
                e = one('enclosures', quantity=key, **tag)
                self.assertEqual(int(e['panels']), sum(int(r['panels']) for r in arcs))
                self.assertTrue(0 <= F(e['quadrature'])-factor*fourth < F(2, 10**18))
                self.assertTrue(0 <= F(e['strips'])-F(len(arcs)-1, 2**37)*maximum < F(1, 10**18))

    def test_reassemble_all_integrals(self):
        for tag in PASSES:
            arcs = matching('arcs', **tag)
            for name, sign in [('low', -1), ('high', 1)]:
                totals = Counter()
                for r in arcs:
                    length, coarse, fine, wide, narrow = [F(r[k+'_'+name]) for k in BASE]
                    for key, v in zip(BASE, (length, coarse, fine, wide, narrow)):
                        totals[key] += v
                    for i, t in enumerate(PROBES):
                        child = i < int(r['active'])
                        totals[f'h{i}'] += fine+t*length if child else coarse
                        totals[f'active{i}'] += length if child else 0
                for e in matching('enclosures', **tag):
                    key = e['quantity']
                    delta = sign*(F(e[name])-totals[key])-F(e['strips'])
                    self.assertTrue(-F(2, 10**15) < delta < F(2, 10**12), (tag, key, delta))

    def test_independent_changes(self):
        for tag in PASSES:
            ref = {r['setting']: r for r in matching('refinements', **tag)}
            self.assertEqual(len(ref), 13)
            for key in ('fine', 'spline', 'relabel'):
                r = ref[key]
                old = single('recovery', method='fine', **tag)
                self.assertAlmostEqual(float(r['area']), float(old['area_mm2']), places=8)
                for kind in ('wide', 'narrow'):
                    self.assertLess(abs(q(r[kind+'_tangent'])), F(1, 10**9))
            for e in matching('enclosures', **tag):
                k, value = e['quantity'], q(e['center'])
                self.assertEqual(value, q(ref['fine'][k]))
                self.assertTrue(F(e['low']) <= value <= F(e['high']))
                self.assertLess(F(e['high'])-F(e['low']), F(2, 10**6))
                self.assertLess(max(q(e['edge_shift']), q(e['switch_shift'])), F(1, 10**7))
                if k in ('wide', 'narrow'):
                    self.assertLess(abs(q(e['bulk'])-q(ref['spline'][k])), F(1, 10**9))

    def test_charges_and_floor(self):
        for tag in PASSES:
            ref = {r['setting']: r for r in matching('refinements', **tag)}
            for row in matching('costs', **tag):
                k = row['quantity']
                v = q(ref['fine'][k])
                e = one('enclosures', quantity=k, **tag)
                errors = {j: abs(v-q(ref[m][k])) for j, m in CHANGES.items()}
                errors['area_check'] = abs(v-q(e['bulk'])) if e['bulk'] else F(0)
                errors['integral'] = max(v-F(e['low']), F(e['high'])-v)
                self.assertEqual(F(row['floor']), FLOOR)
                for j, x in errors.items():
                    self.assertTrue(x <= F(row[j]) < min(x+STEP, FLOOR))
                self.assertEqual(F(row['subtotal']), FLOOR+sum(up(x) for x in errors.values()))

    def test_combine_origins(self):
        for row in all_rows('sides'):
            tag = dict(side=row['side'], quantity=row['quantity'])
            vals = matching('enclosures', **tag)
            self.assertEqual([e['origin'] for e in vals], list(ORIGINS))
            for e in vals:
                self.assertEqual(q(e['center']), q(row[e['origin']]))
            shift = up(abs(q(row['peak'])-q(row['line'])))
            self.assertTrue(shift == F(row['shift']) < FLOOR)
            prior = dict(length='length', wide='wave', coarse='envelope')
            old = 0
            if row['quantity'] in prior:
                r = single('sides', side=row['side'], quantity=prior[row['quantity']])
                old = F(r['sensitivity'])+up(abs(q(r['peak'])-q(row['peak'])))
            cost = shift+max(F(r['subtotal']) for r in matching('costs', **tag))
            self.assertEqual(F(row['retained']), old)
            self.assertEqual(F(row['sensitivity']), max(old, cost))
            self.assertEqual(F(row['low']), min(F(r['low']) for r in vals))
            self.assertEqual(F(row['high']), max(F(r['high']) for r in vals))
            if row['quantity'].startswith('h'):
                self.assertLessEqual(cost, ALLOWANCE/2)


class Waves(unittest.TestCase):
    def test_taper_geometry_and_slope(self):
        old = single('taper')
        for r in all_rows('waves'):
            for k in ('patch_radius2', 'separation2', 'gradient', 'hessian'):
                self.assertEqual(r[k], old[k])
            self.assertLess(F(r['patch_radius2']), 5**2)
            self.assertGreater(F(r['separation2']), 24**2)
            k = 2*pi/float(F(r['period_mm']))
            for name, exact in [('speed', sqrt(2)/k), ('height', 2/k**2)]:
                self.assertTrue(0 < float(F(r[name]))-exact < 1e-12)
            self.assertEqual(F(r['slope']), up(1+F(8, 13)*F(r['speed'])+F(16, 169)*F(r['height'])))
            if r['wave'] == 'wide':
                self.assertEqual(F(old['slope']), F(r['slope']))

    def test_all_parent_sums(self):
        quarters = {}
        for row in all_rows('means'):
            address = tuple(F(row[k]) for k in ('x', 'z'))
            d = tuple(F(row[k]) for k in ('dx', 'dz'))
            qmap = quarters.setdefault(address, {})
            self.assertNotIn(d, qmap)
            qmap[d] = row
            self.assertLess(max(abs(q(row['narrow_'+k])) for k in 'xz'), F(1, 10**14))
        self.assertEqual(len(quarters), 220)
        for qmap in quarters.values():
            self.assertEqual(set(qmap), set(product((F(-1, 8), F(1, 8)), repeat=2)))
            for i, k in enumerate('xz'):
                for d in qmap:
                    other = tuple(-x if j == i else x for j, x in enumerate(d))
                    self.assertEqual(F(qmap[d][k+'_low']), -F(qmap[other][k+'_high']))
                self.assertLess(abs(sum(q(r['wide_'+k]) for r in qmap.values())), F('1e-14'))

    def test_extreme_quarter_means(self):
        wide, narrow = all_rows('waves')
        for key in ('low', 'high'):
            for s in SIDES:
                values = [F(r['norm_'+key]) for r in matching('means', side=s)]
                self.assertEqual(F(wide[s+'_'+key]), max(values))
                self.assertEqual(F(narrow[s+'_'+key]), 0)
            self.assertEqual(F(wide['max_'+key]), F(wide['far_'+key]))
            self.assertEqual(F(narrow['max_'+key]), 0)

    def test_signed_wave_integrals_without_splits(self):
        # Independent periodic rule using the saved full Fourier geometry.
        for tag in PASSES:
            geometry = select('geometry', **tag)
            x0, z0 = map(float, exact_center(tag['side']))
            sign = 1 if tag['side'] == 'facing' else -1
            x, z = (float(geometry[0][k+'_mm']) for k in 'xz')
            modes = [complex(float(r['real']), float(r['imag'])) for r in geometry]
            n = 2048
            samples = []
            for i in range(n):
                t = 2*pi*(i+.5)/n
                v = complex(cos(t), sin(t))
                a, b = 0j, 0j
                for m in reversed(modes):
                    a, b = v*a+m, v*b+a
                dr = -(b*v).imag
                samples.append((x-x0+a.real*cos(t), z-z0-sign*a.real*sin(t),
                                dr*cos(t)-a.real*sin(t), -sign*(dr*sin(t)+a.real*cos(t))))
            for key, k in [('wide', 4*pi), ('narrow', 8*pi)]:
                flux = sign*2*pi/(n*k)*fsum(dx*sin(k*b)-dz*sin(k*a) for a, b, dx, dz in samples)
                row = one('enclosures', **tag, quantity=key)
                self.assertAlmostEqual(float(row['center']), flux, places=12)
                self.assertTrue(F(row['low']) < flux < F(row['high']))

    def test_signed_contacts(self):
        for r in all_rows('contacts'):
            w = one('waves', wave=r['kind'])
            sides = matching('sides', quantity=r['kind'])
            total = sum(q(s['peak']) for s in sides)
            sign = 1 if total > 0 else -1
            self.assertEqual(int(w['positive_J_amplitude_sign']), sign)
            b = F(w['slope'])
            c = abs(total)/b
            err = sum(F(s['sensitivity']) for s in sides)/b
            lo, hi = sorted(sign*sum(F(s[k]) for s in sides)/b for k in ('low', 'high'))
            gain, cost = S*c, DS*c+LARGE*err
            guarded = gain-4*cost
            room = min(terms(r['side']).values())
            contact = room/guarded
            self.assertTrue(0 < guarded <= SMALL*lo)
            slope = F(floor(contact*10**9)+1, 10**9)
            expected = dict(coefficient=c, sensitivity=err, coeff_low=lo, coeff_high=hi,
                            gain=gain, gain_cost=cost, strict_rate=guarded, room=room,
                            contact=contact, central_contact=room/gain, slope_s=slope,
                            with_scale_endpoints=room/(SMALL*lo), change=slope*gain, cost=slope*cost,
                            eta_low=contact*F(w['max_low'])/b, eta_high=contact*F(w['max_high'])/b)
            for key, value in terms(r['side']).items():
                expected[key] = value
                expected['remaining_'+key] = value-slope*guarded
            for k, v in expected.items():
                self.assertEqual(F(r[k]), v, k)
            self.assertEqual(contact*guarded, room)

    def test_all_examples(self):
        spent = []
        for r in all_rows('examples'):
            wave, slope, sign = r['wave'], F(r['slope']), int(r['sign_A'])
            w = one('waves', wave=wave)
            c = one('contacts', kind=wave, side='lower')
            front, back = (q(s['peak']) for s in matching('sides', quantity=wave))
            amplitude = sign*slope/F(w['slope'])
            J = amplitude*(front+back)
            guard = abs(sign)*slope*F(c['strict_rate'])
            side = 'lower' if J > 0 else 'upper' if J < 0 else 'none'
            self.assertEqual(r['side'], side)
            expected = dict(J=J, amplitude=amplitude, facing=front*amplitude, far=-back*amplitude,
                            scaled=-S*J, guarded_magnitude=guard, eta_low=abs(amplitude)*F(w['max_low']),
                            eta_high=abs(amplitude)*F(w['max_high']))
            for k, v in expected.items():
                self.assertEqual(F(r[k]), v)
            remains = {d+'_'+key: t-(guard if d == side else 0)
                       for d in SIDES_OF_TEST for key, t in terms(d).items()}
            for k, v in remains.items():
                self.assertEqual(F(r[k]), v)
            self.assertEqual(r['spends'], str(min(remains.values()) <= 0))
            if r['spends'] == 'True':
                spent.append((wave, slope, sign))
        self.assertEqual(spent, [('wide', SLOPES[1], 1)])

    def test_fine_wave_and_remaining_room(self):
        for row in all_rows('examples'):
            if row['wave'] == 'narrow':
                self.assertEqual(F(row['eta_high']), 0)
                self.assertLess(abs(F(row['scaled'])), min(terms('lower').values())/9)
        full = one('examples', wave='wide', slope='9/1000', sign_A='1')
        reduced = one('contacts', kind='wide', side='lower')
        self.assertTrue(0 < F(reduced['eta_high']) < F('.00048') < F(full['eta_low']))
        self.assertLess(F(reduced['contact']), F(full['slope']))


class Decisions(unittest.TestCase):
    def test_integral_nodes(self):
        self.assertEqual(tuple(sorted(set(PROBES))), PROBES)
        self.assertTrue({F(i, 100) for i in (0, 4, 8, 12, 16, 20, 21)} <= set(PROBES))
        for i, r in enumerate(all_rows('nodes')):
            self.assertEqual(i, int(r['index']))
            for prefix, output in [('h', ''), ('active', 'active_')]:
                data = matching('sides', quantity=prefix+str(i))
                self.assertEqual(sum(q(d['peak']) for d in data), F(r['active' if output else 'center']))
                for key in ('low', 'high'):
                    self.assertEqual(sum(F(d[key]) for d in data), F(r[output+key]))
                if not output:
                    self.assertEqual(sum(F(d['sensitivity']) for d in data), F(r['sensitivity']))
                    self.assertTrue(F(r['sensitivity']) <= F(r['budget']) == ALLOWANCE)
            self.assertEqual(F(r['tangent_high']), min(
                F(t['high'])+(PROBES[i]-F(t['t']))*F(t['active_high' if i > j else 'active_low'])
                for j, t in enumerate(all_rows('nodes'))))

    def test_concavity_and_endpoints(self):
        nodes = all_rows('nodes')
        self.assertEqual(F(nodes[0]['center']), sum(q(s['peak']) for s in matching('sides', quantity='fine')))
        self.assertEqual(F(nodes[-1]['center']), sum(q(s['peak']) for s in matching('sides', quantity='coarse')))
        self.assertEqual(F(nodes[0]['active']), sum(q(s['peak']) for s in matching('sides', quantity='length')))
        self.assertEqual(F(nodes[-1]['active_high']), 0)
        for a, b in zip(nodes, nodes[1:]):
            h = F(b['t'])-F(a['t'])
            self.assertGreater(F(b['low']), F(a['high']))
            self.assertGreater(F(a['active_low']), F(b['active_high']))
            # For close contact probes retain the full endpoint uncertainty.
            self.assertLessEqual(F(b['low'])-F(a['high']), h*F(a['active_high']))
            self.assertGreaterEqual(F(b['high'])-F(a['low']), h*F(b['active_low']))

    def test_four_margins_on_all_rows(self):
        for r in all_rows('comparison'):
            l = F(r['slope'])
            old = single('decisions', kind='mean', side='lower')
            cap = l*F(old['strict_rate'])
            bound = l*F(old['coeff_high'])
            if r['eta'] == 'none':
                self.assertEqual(r['t'], 'none')
                lo = hi = cap
                central = l*F(old['gain'])
            else:
                self.assertEqual(F(r['eta']), A*l*F(r['t']))
                p = one('nodes', t=r['t'])
                bound = min(bound, l*A*F(p['tangent_high']))
                lo, hi = (min(cap, charge(F(p[k]), l)) for k in ('low', 'tangent_high'))
                central = S*l*A*F(p['center'])
            self.assertEqual((lo, hi, central, bound), tuple(F(r[k]) for k in
                             ('guarded_low', 'guarded_high', 'central', 'abs_J_high')))
            self.assertGreaterEqual(hi, LARGE*bound)
            for side in SIDES_OF_TEST:
                for k, t in terms(side).items():
                    self.assertEqual(F(r[side+'_'+k]), t-hi)
                room = min(terms(side).values())
                self.assertEqual(r[side], 'protected' if hi < room else 'insufficient')
                self.assertFalse(lo < room <= hi)

    def test_cutoff_brackets(self):
        cutoffs = all_rows('cutoffs')
        self.assertEqual({(r['guarded'], r['test']) for r in cutoffs},
                         {('True', 'minus'), ('True', 'plus'), ('False', 'minus')})
        for r in cutoffs:
            l, room = F(r['slope']), F(r['room'])
            self.assertEqual(l, SLOPES[0])
            self.assertEqual(r['side'], 'lower')
            self.assertEqual(room, terms(r['side'])[r['test']])
            f = charge if r['guarded'] == 'True' else (lambda h, slope: slope*A*S*h)
            self.assertEqual(f(F(r['target']), l), room)
            p, q0 = (one('nodes', t=r[k]) for k in ('left', 'right'))
            a, b = F(p['t']), F(q0['t'])
            self.assertEqual((F(r['eta_left']), F(r['eta_right'])), (a*l*A, b*l*A))
            self.assertTrue((b-a)*l*A <= F(1, 10**9))
            self.assertEqual((r['left_high'], r['right_low']), (p['high'], q0['low']))
            u, v = (F(r[k])/(l*A) for k in ('eta_safe', 'eta_insufficient'))
            self.assertTrue(a < u < v < b)
            self.assertLess(f(F(p['high'])+(u-a)*F(p['active_high']), l), room)
            self.assertGreater(f(((v-a)*F(q0['low'])+(b-v)*F(p['low']))/(b-a), l), room)
            self.assertLess((v-u)*l*A, F('6e-13'))
            self.assertGreater(F(q0['active_low']), 0)
        first, second, third = sorted(cutoffs, key=lambda r: F(r['eta_safe']))
        self.assertEqual([r['test'] for r in (first, second, third)], ['minus', 'plus', 'minus'])
        self.assertTrue(F(first['eta_insufficient']) < F(second['eta_safe'])
                        < F(second['eta_insufficient']) < F(third['eta_safe']))

    def test_no_other_crossing(self):
        for l, side in product(SLOPES, SIDES_OF_TEST):
            if l == SLOPES[0] and side == 'lower':
                continue
            for room in terms(side).values():
                if side == 'upper':
                    self.assertGreater(room, charge(F(all_rows('nodes')[-1]['high']), l))
                else:
                    self.assertLess(room, S*l*A*F(all_rows('nodes')[0]['low']))


class Reader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = reader.read()

    def test_protected_and_unresolved_at_zero(self):
        for slope in SLOPES:
            flow, high, full, attained, status = reader.compare(slope, 0, self.data)
            self.assertEqual(full, dict(wide='excluded', narrow='admitted'))
            self.assertTrue(attained['wide'] == 0 < attained['narrow'] < high)
            self.assertEqual(status['lower'][1], 'protected' if slope == SLOPES[0] else 'unresolved')
            self.assertEqual(status['upper'][1], 'protected')
            self.assertGreater(flow, 0)

    def test_reader_at_all_nodes_and_no_view(self):
        for r in all_rows('comparison'):
            slope = F(r['slope'])
            eta = None if r['eta'] == 'none' else F(r['eta'])
            j, guard, full, witness, margins = reader.compare(slope, eta, self.data)
            self.assertEqual(j, F(r['abs_J_high']))
            self.assertEqual(guard, F(r['guarded_high']))
            for side, (room, status) in margins.items():
                self.assertEqual(room, min(terms(side).values()))
                self.assertEqual(status == 'protected', r[side] == 'protected')
                self.assertEqual('reaches' in status, max(witness.values()) >= room)
                self.assertEqual(full['narrow'], 'admitted')
            if eta is None:
                # Same coarse integral, independently enclosed. Keep the old
                # upper endpoint for no view and intersect the two at saturation.
                old = single('decisions', kind='mean', side='lower')
                last = all_rows('nodes')[-1]
                self.assertLess(max(F(old['coeff_low']), A*F(last['low'])),
                                min(F(old['coeff_high']), A*F(last['high'])))
                saturated = reader.compare(slope, F(1), self.data)
                self.assertEqual(saturated[0], min(j, slope*A*F(last['high'])))
                self.assertEqual(saturated[1:], (guard, full, witness, margins))

    def test_reader_between_probes(self):
        rows = all_rows('nodes')
        for l in SLOPES:
            previous = 0
            for j in range(301):
                eta = F(j, 1000)*l
                t = min(eta/(A*l), PROBES[-1])
                tangent = min(F(r['high'])+(t-F(r['t']))*F(r['active_high' if t >= F(r['t'])
                              else 'active_low']) for r in rows)
                prior = single('decisions', kind='mean', side='upper')
                expected = min(l*F(prior['strict_rate']), charge(tangent, l))
                _, guard, _, witness, margins = reader.compare(l, eta, self.data)
                self.assertTrue(previous <= guard == expected)
                self.assertTrue(max(witness.values()) <= guard < margins['upper'][0])
                previous = guard

    def test_strict_neighbors(self):
        row = one('cutoffs', test='minus', guarded='True')
        a, b = F(row['eta_safe']), F(row['eta_insufficient'])
        for eta, expected in [(a, 'protected'), ((a+b)/2, 'unresolved within cutoff bracket'),
                              (b, 'unresolved')]:
            status = reader.compare(SLOPES[0], eta, self.data)[-1]
            self.assertEqual(status['lower'][1], expected)

    def test_contact_and_reduced_wave(self):
        l = SLOPES[1]
        contact = F(one('contacts', kind='wide', side='lower')['eta_high'])
        for eta in (contact, F('.00048')):
            _, _, full, attained, margins = reader.compare(l, eta, self.data)
            self.assertEqual(full['wide'], 'excluded')
            self.assertEqual(margins['lower'][1], 'wide wave reaches the limit')
            self.assertGreaterEqual(attained['wide'], margins['lower'][0])
            if eta == contact:
                self.assertEqual(attained['wide'], margins['lower'][0])
        self.assertEqual(reader.compare(l, contact-F(1, 10**26), self.data)[-1]['lower'][1],
                         'unresolved')

    def test_full_wave_boundary(self):
        e = one('examples', wave='wide', slope='9/1000', sign_A='1')
        lo, hi = F(e['eta_low']), F(e['eta_high'])
        for eta, label in [(lo-F(1, 10**26), 'excluded'), (lo, 'at numerical boundary'),
                           (hi, 'admitted')]:
            self.assertEqual(reader.compare(SLOPES[1], eta, self.data)[2]['wide'], label)

    def test_reader_rejects_unsupported_inputs(self):
        for l, eta in [(-1, None), (0, 0), (F(1, 200), 0), (SLOPES[1], -1),
                       (SLOPES[0], 'nan'), ('inf', '3')]:
            with self.assertRaises((ValueError, OverflowError)):
                reader.compare(l, eta, self.data)

    def test_reader_rejects_each_changed_table(self):
        paths = list(reader.DIGESTS)+['r439/decisions']
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            for name in paths:
                target = folder/(name+'.csv')
                target.parent.mkdir(exist_ok=True)
                target.write_bytes((DOCS/(name+'.csv')).read_bytes())
            for name in paths:
                target = folder/(name+'.csv')
                saved = target.read_bytes()
                target.write_bytes(saved+b'\n')
                with self.assertRaisesRegex(ValueError, 'changed'):
                    reader.read(folder)
                target.write_bytes(saved)
                self.assertEqual(reader.read(folder), self.data)


class AlteredCopies(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.parents = {point(r) for r in select('velocities', 379, **SITE)}
        self.children = {(x+a, z+b) for x, z in self.parents
                         for a, b in product((-D('.125'), D('.125')), repeat=2)}

    def rewrite(self, name, field=None, value=None, index=0):
        target = self.folder/(name+'.csv')
        if field is None:
            target.write_bytes((HERE/target.name).read_bytes())
            return
        rows = [dict(r) for r in all_rows(name)]
        self.assertNotEqual(rows[index][field], value)
        rows[index][field] = value
        with target.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)

    def test_six_changed_means(self):
        self.rewrite('means')
        cases = [('side', 'far', 'patch'), ('dx', '0', 'address'), ('x_low', '1', 'mean x'),
                 ('z_high', '-1', 'mean z'), ('narrow_x', '.00001', 'quadrature'),
                 ('norm_high', '0', 'vector norm')]
        with localcontext() as ctx:
            ctx.prec = 50
            means(self.folder, self.parents, self.children)
            for field, value, reason in cases:
                self.rewrite('means', field, value)
                with self.assertRaisesRegex(ValueError, reason):
                    means(self.folder, self.parents, self.children)
            self.rewrite('means')
            means(self.folder, self.parents, self.children)

    def test_ten_changed_arc_fields(self):
        self.rewrite('arcs')
        self.rewrite('enclosures')
        cases = [('index', '1', 0, 'arc index'), ('level', '10', 0, 'branch transition'),
                 ('level', '1', 1, 'edge bracket'), ('active', '9', 0, 'branch transition'),
                 ('fine_x', '0', 0, 'switch label'), ('stop', '0', 0, 'switch bracket'),
                 ('coarse_low', '1', 0, 'trimmed coarse'), ('fine_high', '-1', 0, 'trimmed fine'),
                 ('wide_low', '1', 0, 'trimmed wide'), ('narrow_high', '-1', 0, 'trimmed narrow')]
        with localcontext() as ctx:
            ctx.prec = 50
            levels = [rational(t) for t in PROBES]

            def run():
                return audit(self.folder, 'facing', 'peak', self.parents, self.children, levels)

            before = run()
            for field, value, i, reason in cases:
                self.rewrite('arcs', field, value, i)
                with self.assertRaisesRegex(ValueError, reason):
                    run()
            self.rewrite('arcs')
            self.assertEqual(run(), before)


if __name__ == '__main__':
    unittest.main()
