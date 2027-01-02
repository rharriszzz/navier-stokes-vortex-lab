"""Audit R439 from the archived binary64 inputs and exact fractions."""
from collections import Counter
import csv
from decimal import localcontext
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import ceil, cos, floor, fsum, inf, nextafter, pi, sin, sqrt
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
import unittest

from physics_first import ring_square_flux_query as reader
from tests.check_ring_square_flux import audit, point

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT/'docs/physics-first'
HERE = DOCS/'r439'
SITE = dict(case='lower', width_mm='0.5')
SIDES = ('facing', 'far')
ORIGINS = ('peak', 'line')
CHANGES = dict(source='source_256', radial='radial_12', angular='angular_64', digits='digits_9',
               gauss='gauss_8', independent='spline', relabel='relabel')
STUDIES = ('rms', 'mean', 'arc', 'wave')
TERMS = ('length', 'envelope', 'wave')
STEP = F(1, 10**12)
FLOOR = F(1, 50000)


@lru_cache(None)
def table(name, n=439):
    with (DOCS/f'r{n}'/(name+'.csv')).open(newline='') as stream:
        return list(csv.DictReader(stream))


def select(name, n=439, **kw):
    return [row for row in table(name, n) if all(row[k] == v for k, v in kw.items())]


def single(*args, **kw):
    row, = select(*args, **kw)
    return row


def q(value):
    return F(float(value))


def pair(row):
    return tuple(F(row[k+'_mm']) for k in 'xz')


def mass(side, origin):
    return [abs(q(r['real']))+abs(q(r['imag'])) for r in
            select('geometry', side=side, origin=origin)]


def exact_center(side):
    row = single('geometry', side=side, origin='peak', mode='0')
    return tuple(q(row[c+'_mm']) for c in 'xz')


class InputRecovery(unittest.TestCase):
    def test_bound_plan_and_inputs(self):
        path = HERE/'inputs.sha256'
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),
                         '1e21e3facf96a6596335e49f147979be22686c905a2600bd14d1fd7aba28d61e')
        lines = [line.split('  ') for line in path.read_text().splitlines()]
        self.assertEqual(len(lines), 1672)
        self.assertEqual(len(set(name for _, name in lines)), len(lines))
        for expected, name in lines:
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), expected, name)

    def test_inventory(self):
        counts = dict(reference=9, recovery=8, geometry=260, support=8, arcs=108,
                      refinements=52, enclosures=12, costs=12, sides=6, taper=1, local=1,
                      arclength=2, examples=6, decisions=8)
        self.assertEqual({p.stem: len(table(p.stem)) for p in HERE.glob('*.csv')}, counts)
        self.assertEqual(sum(counts.values()), 493)

    def test_original_numbers(self):
        old = single('direct_observations', 375, **SITE)
        self.assertEqual(old['release'], 'gap_high')
        self.assertEqual((F(old['phase_x']), F(old['phase_z'])), (F(17082, 32768), F(32254, 32768)))
        self.assertEqual({F(old[k]) for k in ('width_mm', 'assumed_mm', 'h_mm')}, {F(1, 2)})
        for r in table('reference'):
            key = r['quantity']
            source = single('endpoint', 375) if key == 'scale' else old
            for col, prefix in [('low', 'low_'), ('high', 'high_'), ('center', ''), ('error', 'error_')]:
                self.assertEqual(r[col], source[prefix+key])
        f, b, k, e = (float(old[c]) for c in ('facing', 'far', 'factor', 'effect'))
        self.assertEqual(100*(k*(f-b)-e)/e, float(old['pct']))
        self.assertEqual(100*k/e, float(single('reference', quantity='scale')['center']))
        self.assertLess(100*k/e, 0)

    def test_binary_digests_and_eight_products(self):
        samples = {(v['i'], v['j']): v for v in select('velocities', 379, **SITE)}
        self.assertEqual(len(samples), 220)
        consumed = set()
        for side in SIDES:
            sign = 1 if side == 'facing' else -1
            weights = select('weights', 379, case='lower', **{side: 'True'})
            self.assertEqual(len(weights), 110)
            keys = [(w['i'], w['j']) for w in weights]
            self.assertFalse(consumed.intersection(keys))
            consumed.update(keys)
            raw = sha256()
            for axis in 'xz':
                values = sorted({float(samples[k][axis+'_mm']) for k in keys})
                raw.update(pack('<'+'d'*len(values), *values))
            for k, w in zip(keys, weights, strict=True):
                v = samples[k]
                self.assertEqual(pair(v), ((int(k[0])+F(17082, 32768))/2,
                                           (int(k[1])+F(32254, 32768))/2))
                self.assertEqual(pair(v), pair(w))
                raw.update(pack('<dd', float(v['ux_mm_s']), float(v['uz_mm_s'])))
                for a in 'xz':
                    self.assertEqual(sign*q(w[side+'_'+a]), q(w['w'+a]))
            for r in select('recovery', side=side):
                self.assertEqual(raw.hexdigest(), r['digest'])
                self.assertEqual(int(r['sign']), sign)
                self.assertEqual(int(r['nodes']), 110)
                self.assertEqual(int(r['edges']), 26)
                prefix = {('peak', 'fine'): 'w', ('line', 'fine'): 'line_',
                          ('peak', 'independent'): 'spline_', ('line', 'independent'):
                          'line_spline_'}[r['origin'], r['method']]
                total = sign*fsum(float(w[prefix+a])*float(samples[k]['u'+a+'_mm_s'])
                                  for k, w in zip(keys, weights, strict=True) for a in 'xz')
                self.assertEqual(total, float(r['weighted']))
                self.assertLess(abs(q(r['weighted'])-q(r['direct'])), F(1, 10**10))
                for key in ('weighted', 'direct'):
                    self.assertTrue(q(r['low']) < q(r[key]) < q(r['high']))
        self.assertEqual(consumed, set(samples))

    def test_four_signed_limits(self):
        old = single('direct_observations', 375, **SITE)
        p, l, u = (float(old[k]) for k in ('pct', 'low_pct', 'high_pct'))
        for side, center, lo, hi in [('lower', 1+F(p), 1+l, 1+u), ('upper', 1-F(p), 1-u, 1-l)]:
            a, b = F(nextafter(lo, -inf)), F(nextafter(hi, inf))
            checks = [center, a, b, 4*a-3*center, 5*center-4*b]
            self.assertGreater(min(checks), 0)
            for r in [single('conditions', 379, **SITE, side=side), *select('decisions', side=side)]:
                self.assertEqual([F(r[k]) for k in ('center', 'low', 'high', 'minus', 'plus')], checks)
            self.assertEqual(len(select('decisions', side=side)), 4)
        point = single('summary', 379, case='lower', width_mm='0.0')
        self.assertLess(float(point['strict_room']), .016)
        self.assertGreater(F(single('decisions', kind='mean', side='lower')['room']), F('.058'))


class GeometryAudit(unittest.TestCase):
    def test_reject_altered_scientific_values(self):
        # Work only on private copies. The alternate center is measured but
        # belongs to the adjacent square. It must fail the distance integral.
        nodes = {point(r) for r in select('velocities', 379, **SITE)}
        neighbor = str(F(table('arcs')[0]['x_mm'])-F(1, 2))
        cases = [('arcs', 'exit_mm', 0, '-1', 'edge bracket'),
                 ('arcs', 'start', 1, '0', 'strip width'),
                 ('arcs', 'x_mm', 0, '0', 'unmeasured square'),
                 ('arcs', 'x_mm', 0, neighbor, 'arc envelope'),
                 ('arcs', 'wave_low', 1, '100', 'arc wave'),
                 ('geometry', 'sign', 10, '-1', 'origin or sign'),
                 ('geometry', 'mode', 11, '12', 'mode list'),
                 ('enclosures', 'center', 1, '0.0', 'central integral'),
                 ('enclosures', 'low', 2, '1', 'total enclosure'),
                 ('recovery', 'area_mm2', 0, '9.0', 'area')]
        with TemporaryDirectory() as temp, localcontext() as ctx:
            ctx.prec = 50
            folder = Path(temp)
            for name in {case[0] for case in cases}:
                (folder/(name+'.csv')).write_bytes((HERE/(name+'.csv')).read_bytes())
            original = audit(folder, 'facing', 'peak', nodes)
            for name, field, i, replacement, reason in cases:
                destination = folder/(name+'.csv')
                records = [row.copy() for row in table(name)]
                self.assertNotEqual(records[i][field], replacement)
                records[i][field] = replacement
                with destination.open('w', newline='') as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator='\n')
                    writer.writeheader()
                    writer.writerows(records)
                with self.assertRaisesRegex(ValueError, reason):
                    audit(folder, 'facing', 'peak', nodes)
                destination.write_bytes((HERE/destination.name).read_bytes())
            self.assertEqual(audit(folder, 'facing', 'peak', nodes), original)

    def test_fourier_path_and_tails(self):
        for side, origin in product(SIDES, ORIGINS):
            modes = select('geometry', side=side, origin=origin)
            self.assertEqual([int(m['mode']) for m in modes], list(range(65)))
            b = mass(side, origin)
            minimum = b[0]-sum(b[1:])
            self.assertGreater(minimum, max(F(3, 2), sum(i*i*v for i, v in enumerate(b))))
            for r in select('enclosures', side=side, origin=origin):
                self.assertLessEqual(F(r['r_min']), minimum)
                self.assertGreaterEqual(F(r['r_max']), sum(b))
                self.assertGreaterEqual(F(r['radius_tail']), sum(b[17:]))
                self.assertGreaterEqual(F(r['derivative_tail']), sum(i*v for i, v in enumerate(b) if i > 16))
            if origin != 'peak':
                continue
            x, z = exact_center(side)
            for p in select('outlines', 379, side=side):
                t = 2*pi*int(p['index'])/256
                radius = fsum(float(m['real'])*cos(i*t)-float(m['imag'])*sin(i*t)
                              for i, m in enumerate(modes))
                self.assertAlmostEqual(float(x)+radius*cos(t), float(p['x_mm']), places=12)
                self.assertAlmostEqual(float(z)-int(modes[0]['sign'])*radius*sin(t),
                                       float(p['z_mm']), places=12)

    def test_support_and_adjacency(self):
        for side, origin in product(SIDES, ORIGINS):
            cols = dict(side=side, origin=origin)
            arcs = select('arcs', **cols)
            self.assertEqual(pair(arcs[0]), pair(arcs[-1]))
            self.assertEqual(arcs[-1]['exit_axis'], 'seam')
            self.assertEqual(F(arcs[0]['start']), 0)
            self.assertAlmostEqual(float(F(arcs[-1]['stop'])), 2*pi)
            for a, b in zip(arcs, arcs[1:]):
                self.assertLess(F(a['start']), F(a['stop']))
                self.assertEqual(F(b['start'])-F(a['stop']), F(1, 2**37))
                j = 'xz'.index(a['exit_axis'])
                x, y = pair(a), pair(b)
                self.assertEqual(x[1-j], y[1-j])
                self.assertEqual(abs(x[j]-y[j]), F(1, 2))
                self.assertEqual((x[j]+y[j])/2, F(a['exit_mm']))
            for j, axis in enumerate('xz'):
                row = single('support', axis=axis, **cols)
                centers = sorted({pair(w)[j] for w in
                                  select('weights', 379, case='lower', **{side: 'True'})})
                self.assertEqual((centers[0], centers[-1], len(centers)),
                                 (F(row['first']), F(row['last']), int(row['nodes'])))
                lo, hi = F(row['low']), F(row['high'])
                self.assertTrue(centers[0]-F(1, 4) < lo < hi < centers[-1]+F(1, 4))
                edges = [x+F(1, 4) for x in centers[:-1] if lo <= x+F(1, 4) <= hi]
                hits = [F(a['exit_mm']) for a in arcs if a['exit_axis'] == axis]
                self.assertEqual(Counter(hits), Counter(2*edges))
                self.assertEqual(len(hits), int(row['crossings']))
                self.assertEqual(int(row['chords']), 64)
                b = mass(side, origin)
                self.assertGreaterEqual(F(row['second']), sum((i+1)**2*v for i, v in enumerate(b)))


    def test_arc_sums_cover_each_complete_integral(self):
        for r in table('enclosures'):
            key = r['quantity']
            arcs = select('arcs', side=r['side'], origin=r['origin'])
            self.assertEqual(len(arcs)-1, int(r['edges']))
            self.assertEqual(sum(int(a['panels']) for a in arcs), int(r['panels']))
            self.assertEqual(len(arcs), 27)
            a, b = F(r['low']), F(r['high'])
            self.assertTrue(a < q(r['center']) < b)
            self.assertLess(b-a, F(2, 10**6))
            lo = sum(F(arc[key+'_low']) for arc in arcs)
            hi = sum(F(arc[key+'_high']) for arc in arcs)
            strips = F(r['strips'])
            self.assertLessEqual(a, lo-strips+F(2, 10**18))
            self.assertGreaterEqual(b, hi+strips-F(2, 10**18))
            radius = sum(F(r[k]) for k in ('quadrature', 'strips', 'rounding'))
            self.assertLessEqual(b-a, 2*(radius+STEP))
            fourth = F(r['fourth'])
            err = 0
            for arc in arcs:
                width = F(arc['stop'])-F(arc['start'])
                n = int(arc['panels'])
                self.assertLess(float(width/n), 2*pi/4096)
                err += fourth*width**5/(2880*n**4)
            self.assertLess(abs(err-F(r['quadrature'])), F(2, 10**18))

    def test_all_changes_and_costs(self):
        for r in table('costs'):
            term = r['quantity']
            which = dict(side=r['side'], origin=r['origin'])
            records = {v['setting']: v for v in select('refinements', **which)}
            self.assertEqual(len(records), 13)
            v = q(records['fine'][term])
            proof = single('enclosures', quantity=term, **which)
            self.assertEqual(v, q(proof['center']))
            self.assertEqual(F(r['floor']), FLOOR)
            charges = {k: abs(q(records[s][term])-v) for k, s in CHANGES.items()}
            charges['integral'] = max(v-F(proof['low']), F(proof['high'])-v)
            charges['area_check'] = abs(v-q(proof['bulk'])) if term == 'wave' else 0
            for k, amount in charges.items():
                self.assertLess(amount, FLOOR)
                self.assertTrue(amount <= F(r[k]) < amount+STEP, k)
            self.assertEqual(F(r['subtotal']), sum((F(r[k]) for k in charges), FLOOR))
            for k in ('fine', 'relabel', 'spline'):
                self.assertLess(abs(q(records[k]['circulation'])), F('1e-9'))
                self.assertEqual(int(records[k]['changes']), 26)
        for r in table('sides'):
            pair = dict(side=r['side'], quantity=r['quantity'])
            a = abs(q(r['peak'])-q(r['line']))
            self.assertTrue(a <= F(r['shift']) < a+STEP)
            certs = select('enclosures', **pair)
            self.assertEqual(F(r['low']), min(F(a['low']) for a in certs))
            self.assertEqual(F(r['high']), max(F(a['high']) for a in certs))
            self.assertEqual(F(r['sensitivity']), F(r['shift'])+
                             max(F(c['subtotal']) for c in select('costs', **pair)))


class SmoothExamples(unittest.TestCase):
    def test_local_clearance_and_slope(self):
        row = {k: F(v) for k, v in single('local').items()}
        modes = select('geometry', side='facing', origin='peak')
        r = sum((-1)**i*q(m['real']) for i, m in enumerate(modes))
        x, z = exact_center('facing')
        dx, dz = abs(x-r-row['x_mm']), abs(z-row['z_mm'])
        self.assertLessEqual(dx, row['dx'])
        self.assertLessEqual(dz, row['dz'])
        b = mass('facing', 'peak')
        m = 2*b[0]-sum(b)
        p2, p3 = (sum(v*(i+1)**j for i, v in enumerate(b)) for j in (2, 3))
        k, ks = row['curvature'], row['curvature_s']
        self.assertGreaterEqual(k, p2/m**2)
        self.assertGreaterEqual(ks, p3/m**3+3*p2**2/m**4)
        t = sum(v*i for i, v in enumerate(b))/m
        h, w = F(19, 100), F(4, 25)
        a, s = h*F(33, 32), w*F(33, 32)
        self.assertEqual((a, s), (row['half_normal'], row['half_arc']))
        d = 1-a*k
        self.assertEqual(d, row['min_metric'])
        self.assertGreater(d, F(4, 5))
        self.assertGreaterEqual(row['x_radius'], dx+t*s+k*s**2/2+a)
        self.assertGreaterEqual(row['z_radius'], dz+s+a*(t+k*s))
        self.assertEqual(row['clearance'], F(1, 4)-max(row['x_radius'], row['z_radius']))
        self.assertGreater(row['clearance'], F('.023'))
        keys = (row['x_mm'], row['z_mm'])
        for r in select('velocities', 379, **SITE):
            if pair(r) == keys:
                continue
            self.assertGreater(max(abs(x-y)-u for x, y, u in
                                   zip(pair(r), keys, [row['x_radius'], row['z_radius']])), F(1, 4))
        f = h*F(17, 72)
        nn, nt = F(72, 25)/h, 2*(d+f*k)/(w*d**2)
        tt = (k+f*(4/w+2*a*ks/d)/(w*d))/d
        self.assertTrue(max(nn, tt)+nt <= row['slope'] < max(nn, tt)+nt+STEP)
        self.assertEqual(row['per_slope']*row['slope'], w)
        for r in table('arclength'):
            self.assertLess(abs(q(r['arc_mm'])-w), F('1e-8'))
            self.assertLess(abs(q(r['circulation'])), F('1e-12'))

    def test_wave_taper(self):
        r = {k: F(v) for k, v in single('taper').items()}
        p, q0 = map(exact_center, SIDES)
        self.assertTrue(24**2 < r['separation2'] <= sum((x-y)**2 for x, y in zip(p, q0)))
        self.assertLess(r['patch_radius2'], 5**2)
        for side, peak in zip(SIDES, (p, q0)):
            for row in select('weights', 379, case='lower', **{side: 'True'}):
                corner = sum((abs(x-y)+F(1, 4))**2 for x, y in zip(pair(row), peak))
                self.assertLessEqual(corner, r['patch_radius2'])
        self.assertGreaterEqual(r['gradient'], F(4, 13))
        self.assertGreaterEqual(r['hessian'], max(F(16, 169), F(4, 65)))
        k = 4*pi
        self.assertGreater(float(r['height']), 2/k**2)
        self.assertGreater(float(r['speed']), sqrt(2)/k)
        exact = 1+8/13*sqrt(2)/k+16/169*2/k**2
        self.assertTrue(exact < float(r['slope']) < exact+1e-11)

    def test_wave_means_two_components(self):
        # Antiderivatives on all 440 component intervals, plus an independent
        # midpoint sum on every interval. The off-diagonal derivatives vanish.
        k = 4*pi
        count = 0
        for side in SIDES:
            peak = exact_center(side)
            for r in select('weights', 379, case='lower', **{side: 'True'}):
                for x, p in zip(pair(r), peak):
                    a, b = float(x-p)-.25, float(x-p)+.25
                    self.assertLess(abs(cos(k*a)-cos(k*b)), 2e-14)
                    mean = fsum(sin(k*(a+(j+.5)/128)) for j in range(64))/(64*k)
                    self.assertLess(abs(mean), 1e-15)
                    count += 1
        self.assertEqual(count, 440)
        for side in SIDES:
            for r in select('enclosures', side=side, quantity='wave'):
                self.assertGreater(F(r['low']), F('.28'))
                self.assertLess(abs(q(r['bulk'])-q(r['center'])), F('1e-9'))

    def test_both_wave_signs_on_both_signed_curves(self):
        # A periodic trapezoidal sum on unsplit angles. Evaluate the signed
        # normal and tangent directly, without using the reconstruction.
        n = 1024
        for side, origin in product(SIDES, ORIGINS):
            sigma = 1 if side == 'facing' else -1
            c = select('geometry', side=side, origin=origin)
            delta = [float(q(c[0][k+'_mm'])-y) for k, y in zip('xz', exact_center(side))]
            flux, circ = [], []
            for j in range(n):
                t = 2*pi*j/n
                a = [complex(float(r['real']), float(r['imag']))*complex(cos(i*t), sin(i*t))
                     for i, r in enumerate(c)]
                r = fsum(x.real for x in a)
                dr = -fsum(i*x.imag for i, x in enumerate(a))
                x, z = delta[0]+r*cos(t), delta[1]-sigma*r*sin(t)
                dx, dz = dr*cos(t)-r*sin(t), -sigma*(dr*sin(t)+r*cos(t))
                u, v = sin(4*pi*x)/(4*pi), sin(4*pi*z)/(4*pi)
                # u depends only on x and v only on z, so the normal curl
                # vanishes even though du/dx + dv/dz can be nonzero.
                flux.append(sigma*(v*dx-u*dz))
                circ.append(u*dx+v*dz)
            for r in select('examples', kind='wave'):
                a = float(F(r['amplitude']))*(1 if side == 'facing' else -1)
                self.assertAlmostEqual(a*fsum(flux)*2*pi/n, float(F(r[side])), places=12)
                self.assertLess(abs(a*fsum(circ)*2*pi/n), 1e-12)

    def test_finite_difference_scale_of_wave_example(self):
        # Bound both the largest vector difference and the largest one
        # component on either measured patch at the reported slope.
        slope = F(single('decisions', kind='wave', side='lower')['slope_s'])
        ratio = slope/F(single('taper')['slope'])
        self.assertLess(ratio*F(single('taper')['speed']), F('.000898'))
        self.assertLess(float(ratio)/(4*pi), .000635)
        l = F(single('decisions', kind='mean', side='lower')['slope_s'])
        self.assertEqual(l/2, F('.0003884305'))

    def test_signs_and_zero(self):
        for kind, denominator in [('arc', 'local'), ('wave', 'taper')]:
            rate = F(single(denominator)['slope'])
            for sign in (-1, 0, 1):
                row = single('examples', kind=kind, sign=str(sign))
                a, b, c, amplitude = map(F, (row[k] for k in ('facing', 'far', 'difference', 'amplitude')))
                self.assertEqual(rate*amplitude, sign)
                self.assertEqual(a-b, c)
                self.assertEqual(F(row['slope_limit']), abs(sign))
                if kind == 'arc':
                    self.assertEqual((a, b), (amplitude*F(4, 25), 0))
                else:
                    for value, side in zip((a, -b), SIDES):
                        self.assertEqual(value, amplitude*q(single('sides', side=side, quantity='wave')['peak']))
                self.assertEqual(c, sign*F(single('decisions', kind=kind, side='lower')['coefficient']))


class DecisionAudit(unittest.TestCase):
    def test_coefficients(self):
        for r in table('decisions'):
            source = 'wave' if r['kind'] == 'wave' else 'envelope'
            fields = select('sides', quantity=source)
            if r['kind'] == 'arc':
                c = F(single('local')['per_slope'])
                expected = (c, 0, c, c)
            else:
                factor = {'rms': F(1), 'mean': F(44, 45),
                          'wave': 1/F(single('taper')['slope'])}[r['kind']]
                expected = tuple(factor*sum((q if col == 'peak' else F)(s[col]) for s in fields)
                                 for col in ('peak', 'sensitivity', 'low', 'high'))
            self.assertEqual(tuple(F(r[k]) for k in ('coefficient', 'sensitivity', 'coeff_low',
                                                      'coeff_high')), expected)

    def test_signed_contacts_and_rounding(self):
        scale = single('reference', quantity='scale')
        s, hi, lo = [-q(scale[k]) for k in ('center', 'low', 'high')]
        tick = F(1, 10**9)
        for r in table('decisions'):
            upper = r['kind'] in ('rms', 'mean')
            self.assertEqual(int(r['sign_J']), 1 if r['side'] == 'lower' else -1)
            c, e = F(r['coefficient']), F(r['sensitivity'])
            gain, cost = s*c, hi*e+max(hi-s, s-lo)*c
            self.assertEqual((gain, cost), (F(r['gain']), F(r['gain_cost'])))
            for x, y in product((lo, hi), (c-e, c+e)):
                self.assertLessEqual(abs(x*y-gain), cost)
            rate = gain+(4 if upper else -4)*cost
            bound = hi*F(r['coeff_high']) if upper else lo*F(r['coeff_low'])
            self.assertTrue(rate > bound if upper else 0 < rate < bound)
            room = min(F(r['minus']), F(r['plus']))
            self.assertEqual(F(r['room']), room)
            self.assertEqual(F(r['central_contact'])*gain, room)
            self.assertEqual(F(r['with_scale_endpoints'])*bound, room)
            contact = F(r['contact'])
            self.assertEqual(contact*rate, room)
            self.assertEqual(F(r['strict_rate']), rate)
            slope = F(r['slope_s'])
            self.assertEqual(slope, tick*(ceil(contact/tick)-1 if upper else floor(contact/tick)+1))
            self.assertEqual(F(r['change']), gain*slope)
            self.assertEqual(F(r['cost']), cost*slope)
            for key in ('minus', 'plus'):
                remaining = F(r[key])-rate*slope
                self.assertEqual(remaining, F(r['remaining_'+key]))
            self.assertTrue(rate*slope < room if upper else rate*slope > room)

    def test_guarded_slopes_and_gap(self):
        for side, values in [('lower', ['0.000759598', '0.000776861', '0.839002080', '0.008540364']),
                             ('upper', ['0.025163754', '0.025735658', '27.794223599', '0.282922737'])]:
            actual = {r['kind']: r['slope_s'] for r in select('decisions', side=side)}
            self.assertEqual(actual, dict(zip(STUDIES, values, strict=True)))
            ratio = F(actual['wave'])/F(actual['mean'])
            self.assertTrue(F('10.99') < ratio < 11)

    def test_reader_contact_and_both_neighbors(self):
        rates = reader.read()
        for index, side in enumerate(('lower', 'upper')):
            a = F(rates['mean', side]['contact'])
            b = F(rates['wave', side]['contact'])
            for level in [F(0), a-F('1e-16'), a, a+F('1e-16'), b-F('1e-16'), b, b+F('1e-16')]:
                _, state, room, amounts = list(reader.compare(level, rates))[index]
                expected = 'protected' if level < a else ('unresolved' if level < b
                                                          else 'wave reaches the limit')
                self.assertEqual(state, expected)
                self.assertGreaterEqual(amounts['rms'], amounts['mean'])
                self.assertGreaterEqual(amounts['mean'], amounts['wave'])
                self.assertGreaterEqual(amounts['wave'], amounts['arc'])
                self.assertEqual(amounts['wave'] >= room, level >= b)

    def test_reader_rounding(self):
        for x in ('0', '3/4000', '.001', '.009', '.29', '2'):
            slope = F(x)
            answer = reader.report(slope, reader.read()).splitlines()
            _, _, _, a = next(reader.compare(slope, reader.read()))
            bounds = [F(answer[2].split()[4]), F(answer[2].split()[8][:-1]),
                      F(answer[3].split()[6][:-1]), F(answer[3].split()[10])]
            for kind, printed in zip(('mean', 'rms', 'wave', 'arc'), bounds):
                error = (printed-a[kind])*(1 if kind in ('rms', 'mean') else -1)
                self.assertTrue(0 <= error < F('1e-9'))
            self.assertIn('J +  lower', answer[4])
            self.assertIn('J -  upper', answer[5])

    def test_invalid_readings(self):
        with self.assertRaises(ValueError):
            reader.report(F('-0.01'), reader.read())
        with TemporaryDirectory() as d:
            path = Path(d)/'decisions.csv'
            raw = reader.TABLE.read_bytes()
            for changed in (raw[:-1], raw+raw, raw.replace(b'lower', b'upper')):
                path.write_bytes(changed)
                with self.assertRaisesRegex(ValueError, 'changed'):
                    reader.read(path)
