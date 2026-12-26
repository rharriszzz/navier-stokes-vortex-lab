"""Check R381 without importing the calculation, NumPy, SciPy or the plotter."""
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import cos, factorial, inf, isqrt, nextafter, pi, sin
import unittest

from tests.test_ring_gain_archive import (AXES, DOCS, FLOOR, METHODS, MID, ORIGINS, PREFIX, ROOT,
                                          SIDES, direct_margins, key, nodes, number, one, rows,
                                          signed, site, table, up)

SIGN = {'facing': 1, 'far': -1}
TICK = F(1, 10**10)


def scale(r):
    return 100*number(r, 'factor')/number(r, 'effect')


@lru_cache(None)
def crossed(case, width_mm, prefix, axis):
    # Integrate u . dl from the two components of the outward line element.
    if axis == 'x':
        return -sum(number(w, prefix+'x')*number(v, 'uz_mm_s') for w, v in nodes(case, width_mm))
    return sum(number(w, prefix+'z')*number(v, 'ux_mm_s') for w, v in nodes(case, width_mm))


def half_angle(x):
    """Independent tight rational intervals from half-angle identities."""
    t = x/2
    def series(start):
        terms = [(-1)**i*t**(start+2*i)/factorial(start+2*i) for i in range(7)]
        return sum(terms[:-1]), sum(terms)
    a, b = series(1)
    c, d = series(0)
    return (2*a*c, 2*b*d), (2*a*a, 2*b*b)


def pi_interval():
    # atan(1/2)+atan(1/3) = π/4. Avoid the study's Machin formula.
    def part(q):
        terms = [F((-1)**n, (2*n+1)*q**(2*n+1)) for n in range(51)]
        return sum(terms[:-1]), sum(terms)
    return tuple(4*(a+b) for a, b in zip(part(2), part(3), strict=True))


class Inventory(unittest.TestCase):
    def test_frozen_plan_and_inputs(self):
        path = DOCS/'r381/inputs.sha256'
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),
                         '64a7b3a47b389e570140999518af39e18fa74b911a3ec40f295898672b31d904')
        entries = [line.split() for line in path.read_text().splitlines()]
        self.assertEqual((len(entries), len({k for h, k in entries})), (161, 161))
        for digest, filename in entries:
            self.assertEqual(sha256((ROOT/filename).read_bytes()).hexdigest(), digest, filename)

    def test_ten_readings_including_four_point_repeats(self):
        original = table('direct_observations', 375)
        self.assertEqual(rows('direct_observations', 375, width_mm='0.0'),
                         table('direct_observations', 376))
        for name in ('response', 'summary'):
            for r, old in zip(table(name, 381), original, strict=True):
                for field in ['case', 'width_mm', 'release', 'phase_x', 'phase_z', 'h_mm',
                              'assumed_mm']:
                    self.assertEqual(r[field], old[field])
                self.assertEqual((r['release'], r['h_mm'], r['assumed_mm']),
                                 ('gap_high', '0.5', '0.5'))
        counts = dict(circles=12, forward=80, changes=80, uncertainty=20, refinements=480,
                      products=160, projections=40, charges=20, response=10, angles=20,
                      conditions=40, summary=10, coordinates=80, rotations=400, shifts=200)
        self.assertEqual({p.stem: len(table(p.stem, 381)) for p in (DOCS/'r381').glob('*.csv')},
                         counts)

    def test_orientations_and_all_projected_node_products(self):
        for proj in table('projections', 381):
            origin, method = proj['origin'], proj['method']
            prefix = PREFIX[origin, method]
            self.assertEqual(int(proj['nodes']), len(nodes(**site(proj))))
            self.assertEqual(proj['shared'], '0')
            for axis, field in zip(AXES, ('minus_wx_uz', 'wz_ux'), strict=True):
                q = crossed(**site(proj), prefix=prefix, axis=axis)
                self.assertEqual(F(proj[field]), q)
                terms = []
                for side in SIDES:
                    k = dict(**site(proj), side=side, origin=origin, method=method, axis=axis)
                    item = one('products', 381, **k)
                    self.assertEqual(int(item['sign']), SIGN[side])
                    self.assertLess(SIGN[side]*number(item, 'signed_area'), 0)
                    self.assertGreater(number(item, 'min_outward'), 0)
                    if (origin, method) == ('peak', 'fine'):
                        lookup = dict(**site(proj), prefix=side+'_', axis=axis)
                        self.assertEqual(F(item['normal']), signed(**lookup))
                        self.assertEqual(F(item['crossed']), crossed(**lookup))
                    terms.append(F(item['crossed']))
                    self.assertGreater(SIGN[side]*terms[-1], 0)
                    for col, record in [('normal', 'forward_normal'), ('crossed', 'forward_cross')]:
                        difference = up(abs(F(item[col])-number(item, record)))
                        self.assertEqual(difference, number(item, col+'_error'))
                        self.assertLess(difference, F(1e-8))
                self.assertEqual(terms[0]-terms[1], q)

    def test_original_component_decisions_and_measured_loops(self):
        for r in table('response', 381):
            old = one('direct_observations', 375, **site(r))
            gains = one('components', **site(r))
            for model in ('shared', 'separate'):
                self.assertEqual(one('summary', **site(r), model=model)['outcome'], 'sufficient')
            self.assertEqual(F(r['exact_normal']), F(gains['exact_x'])+F(gains['exact_z']))
            self.assertGreaterEqual(number(r, 'normal_error'), number(gains, 'response_cost'))
            self.assertEqual(float(r['scale']), float(scale(old)))
            loops = []
            for side in SIDES:
                charged = one('direct_charged', 375, **site(r), side=side)
                loops.append(number(charged, 'circulation'))
                self.assertEqual(number(charged, 'net'), number(old, side))
                self.assertLess(abs(number(r, side+'_cross')-SIGN[side]*loops[-1]), F(1e-8))
            self.assertLess(abs(F(r['exact_crossed'])-scale(old)*sum(loops)), F(1e-8))
            self.assertGreater(min(loops), 1700)
            self.assertLess(abs(loops[0]-loops[1]), 1)
            self.assertTrue(468 < abs(F(r['exact_crossed'])/F(r['exact_normal'])) < 473)


class ForwardMeasurement(unittest.TestCase):
    def test_original_refinements_and_integrals(self):
        for r in table('refinements', 381):
            setting = r['setting']
            alt = setting == 'independent'
            old = one('direct_budgets', 375, **key(r), origin=r['origin'], assumed_mm='0.5',
                      setting='fine' if alt else setting)
            for study, field, target, error in [(380, 'normal', 'net', 'net_error'),
                                                (381, 'crossed', 'circulation', 'loop_error')]:
                raw = number(old, ('alt_' if alt else '')+target)
                self.assertEqual(number(r, 'direct' if study == 380 else target), raw)
                value = sum(number(one('forward', study, **key(r), origin=r['origin'], axis=c),
                                   setting) for c in AXES)
                self.assertEqual(float(value), float(r[field]))
                if study == 381:
                    value *= SIGN[r['side']]
                self.assertEqual(up(abs(value-raw)), number(r, error))
                self.assertLess(number(r, error), F(1e-8))

    def test_circle_motions(self):
        for sign, method, angle in product((1, -1), METHODS, (0, F(-1, 16), F(1, 16))):
            r = one('circles', 381, sign=str(sign), method=method, angle=str(angle))
            area = pi*float(r['radius'])**2
            alpha, beta = float(r['radial']), float(r['tangent'])
            # Resolve radial and tangent motion at one point, then integrate by symmetry.
            q = 2*area*(alpha*cos(angle)+sign*beta*sin(angle))
            g = 2*area*(beta*cos(angle)-sign*alpha*sin(angle))
            self.assertAlmostEqual(q, float(r['net']), delta=1e-8)
            self.assertAlmostEqual(g, float(r['loop']), delta=1e-8)

    def test_rotated_coordinates_preserve_both_integrals(self):
        for r in table('coordinates', 381):
            old = one('direct_budgets', 375, **key(r), origin=r['origin'],
                      assumed_mm='0.5', setting='fine')
            prefix = 'alt_' if r['method'] == 'independent' else ''
            for k, original in [('net', 'net'), ('loop', 'circulation')]:
                self.assertEqual(number(r, k), number(old, prefix+original))
                error = up(abs(number(r, 'rotated_'+k)-number(r, k)))
                self.assertEqual(number(r, k+'_error'), error)
                self.assertLess(error, F(1e-8))

    def test_rotated_vectors_and_relabeling(self):
        for r in table('rotations', 381):
            base = one('coordinates', 381, **key(r), origin=r['origin'], method=r['method'])
            t, sign = F(r['angle']), SIGN[r['side']]
            q, g = float(base['net']), float(base['loop'])
            self.assertAlmostEqual(float(r['net']), q*cos(t)+sign*g*sin(t), delta=1e-8)
            self.assertAlmostEqual(float(r['loop']), g*cos(t)-sign*q*sin(t), delta=1e-8)
            if t:
                self.assertGreater(sign*t*(number(r, 'net')-number(base, 'net')), 0)
            self.assertLess(max(number(r, k) for k in ['net_error', 'loop_error', 'relabeled',
                                                       'drift']), F(1e-8))

    def test_contrasts_at_zero_and_both_signs(self):
        for row in table('summary', 381):
            base = one('direct_observations', 375, **site(row))
            b = F(row['sufficient_rad'])
            for origin, method in PREFIX:
                loc = dict(**site(row), origin=origin, method=method)
                cases = rows('shifts', 381, **loc)
                self.assertEqual({F(r['angle']) for r in cases}, {0, -b, b, F(-1, 16), F(1, 16)})
                for r in cases:
                    changes = []
                    t = F(r['angle'])
                    for side in SIDES:
                        before = one('coordinates', 381, **loc, side=side)
                        after = one('rotations', 381, **loc, side=side, angle=r['angle'])
                        changes.append(number(after, 'net')-number(before, 'net'))
                        self.assertEqual(float(r['delta_'+side]), float(changes[-1]))
                    points = scale(base)*(changes[0]-changes[1])
                    self.assertEqual(float(r['points']), float(points))
                    if t:
                        self.assertLess(t*points, 0)
                        self.assertLess(number(r, 'error'), number(r, 'sensitivity'))
                    self.assertLess(abs(points-number(r, 'predicted')),
                                    F(1e-8) if abs(t) <= b else F(2e-7))


class Uncertainty(unittest.TestCase):
    def test_forward_refinements_and_floors(self):
        for r in table('changes', 381):
            f = one('forward', 381, **key(r), origin=r['origin'], axis=r['axis'])
            center = number(f, 'fine')
            changes = {k: up(abs(center-number(f, f'{k}_{n}'))) for k, n in MID.items()}
            changes.update(independent=up(abs(center-number(f, 'independent'))),
                           relabeled=up(abs(center-number(f, 'relabeled'))),
                           drift=up(max(abs(center-number(f, 'shifted')),
                                   abs(number(f, 'independent')-number(f, 'shifted_spline')))))
            self.assertLess(max(changes.values()), FLOOR)
            self.assertLess(max(changes['relabeled'], changes['drift']), F(1e-8))
            for k in changes:
                self.assertEqual(changes[k], number(r, k))
            self.assertEqual(number(r, 'floor'), FLOOR)
            self.assertEqual(number(r, 'subtotal'), up(FLOOR+sum(changes.values())))

    def test_both_origins_and_node_charge(self):
        for u in table('uncertainty', 381):
            node = number(one('direct_nodes', 375, **key(u)), 'full_charge')
            total = F(0)
            for c in AXES:
                peak, line = (number(one('forward', 381, **key(u), origin=o, axis=c), 'fine')
                              for o in ORIGINS)
                coefficient = crossed(**site(u), prefix=u['side']+'_', axis=c)
                origin, residual = up(abs(peak-line)), up(abs(peak-coefficient))
                self.assertLess(origin, FLOOR)
                self.assertLess(residual, F(1e-8))
                changes = rows('changes', 381, **key(u), axis=c)
                self.assertEqual({r['origin'] for r in changes}, set(ORIGINS))
                largest = max(number(r, 'subtotal') for r in changes)
                charge = up(largest+origin+residual+node)
                total += charge
                for r in changes:
                    self.assertEqual((origin, residual, node, charge),
                                     tuple(number(r, k) for k in ('shift', 'residual', 'node', 'total')))
            self.assertEqual(number(u, 'forward_cost'), up(total))

    def test_loop_interval_and_weight_velocity_product(self):
        for r in table('uncertainty', 381):
            s = r['side']
            # A signed permutation preserves all absolute input norms.
            old = one('uncertainty', 380, **key(r))
            for name in ('norm', 'radius', 'speed', 'velocity_error', 'node', 'weight_cost',
                         'velocity_cost', 'cross_cost', 'product_cost'):
                self.assertEqual(r[name], old[name])
            n, radius = F(r['norm']), number(r, 'radius')
            v, dv, node = (number(r, k) for k in ('speed', 'velocity_error', 'node'))
            cost = up(up(radius*v)+up(max(n*dv, 2*node))+up(radius*dv))
            self.assertEqual(cost, number(r, 'product_cost'))
            self.assertGreaterEqual(cost, (n+radius)*(v+dv)-n*v)
            direct = one('direct_charged', 375, **key(r))
            loop = SIGN[s]*sum(crossed(**site(r), prefix=s+'_', axis=c) for c in AXES)
            lo, hi = (number(direct, k+'_circulation') for k in ('low', 'high'))
            self.assertTrue(lo < loop < hi)
            charge = up(max(hi-loop, loop-lo))
            self.assertEqual(charge, number(r, 'direct_cost'))
            self.assertEqual(number(r, 'total'), max(charge, cost, number(r, 'forward_cost')))
            self.assertEqual(number(r, 'total'), cost)

    def test_both_response_budgets_and_scale_corners(self):
        for r in table('response', 381):
            old = one('direct_observations', 375, **site(r))
            k, e, center = number(old, 'factor'), number(old, 'effect'), scale(old)
            lo, hi = number(r, 'low_scale'), number(r, 'high_scale')
            self.assertTrue(k > 0 > e and lo <= center <= hi < 0)
            corners = [100*number(old, i+'_factor')/number(old, j+'_effect')
                       for i, j in product(('low', 'high'), repeat=2)]
            self.assertLessEqual(lo, min(corners))
            self.assertGreaterEqual(hi, max(corners))
            for name, fn, study in [('normal', signed, 380), ('crossed', crossed, 381)]:
                q = one('charges', 381, **site(r), coefficient=name)
                magnitude, error = F(0), F(0)
                for side in SIDES:
                    pair = [fn(**site(r), prefix=side+'_', axis=c) for c in AXES]
                    self.assertEqual(sum(pair), F(q[side]))
                    magnitude += sum(map(abs, pair))
                    side_cost = number(one('uncertainty', study, **site(r), side=side), 'total')
                    self.assertEqual(side_cost, number(q, side+'_cost'))
                    error += side_cost
                contrast = F(q['facing'])-F(q['far'])
                self.assertEqual((F(q['contrast']), F(q['magnitude'])), (contrast, magnitude))
                self.assertEqual(F(r['exact_'+name]), center*contrast)
                self.assertEqual(float(r[name]), float(center*contrast))
                flux = up(abs(lo)*up(error))
                normalization = up(magnitude*max(center-lo, hi-center))
                if name == 'normal':
                    reference = 100+number(old, 'pct')
                    previous = number(one('components', **site(r)), 'response_cost')
                else:
                    reference = center*sum(number(one('direct_charged', 375, **site(r), side=s),
                                                  'circulation') for s in SIDES)
                    previous = 0
                gap = up(abs(reference-center*contrast))
                self.assertEqual((up(error), flux, normalization, gap, previous),
                    tuple(number(q, k) for k in ('flux_cost', 'scaled_flux_cost', 'scale_cost',
                                                  'identity_gap', 'prior_cost')))
                total = max(previous, up(flux+normalization+gap))
                self.assertEqual(number(q, 'total'), total)
                self.assertEqual(number(r, name+'_error'), total)
                self.assertGreater(abs(center*contrast), 4*total)
                for s, d in product(corners, (-1, 1)):
                    self.assertLessEqual(abs(s*(contrast+d*error)-center*contrast), total)


class StrictTests(unittest.TestCase):
    def test_half_angle_identities_inside_stored_intervals(self):
        for q in table('angles', 381):
            r = one('summary', 381, **site(q))
            t = F(q['radians'])
            self.assertEqual(t, F(r['sufficient_rad'])+(q['step'] == 'next')*TICK)
            self.assertLess(t, F(1, 100_000))
            for k, pair in zip(('sine', 'bend'), half_angle(t), strict=True):
                lo, hi = F(q[k+'_low']), F(q[k+'_high'])
                self.assertTrue(0 < lo <= pair[0] <= pair[1] <= hi)
                self.assertLessEqual(hi-lo, F(2, 10**36))

    def test_no_interior_extremum_missed(self):
        # For all t in [0,b], cos t ≥ 1−b²/2 and sin t ≤ b. The derivative
        # of either worst-sign loss stays positive, even at the next tick.
        for q in table('response', 381):
            a, b = abs(F(q['exact_normal'])), abs(F(q['exact_crossed']))
            t = F(one('summary', 381, **site(q))['next_rad'])
            self.assertGreater(b*(1-t*t/2)-a*t, 0)
            for r in rows('conditions', 381, **site(q)):
                self.assertEqual(r['peak'], 'endpoint')
                self.assertEqual(int(r['angle_sign']), 1 if r['margin'] == 'lower' else -1)

    def test_all_strict_comparisons_and_next_steps(self):
        checked = 0
        for r in table('summary', 381):
            q = one('response', 381, **site(r))
            original = one('direct_observations', 375, **site(r))
            self.assertEqual([r[k] for k in ('pct', 'low_pct', 'high_pct')],
                             [original[k] for k in ('pct', 'low_pct', 'high_pct')])
            a, b = F(q['exact_normal']), F(q['exact_crossed'])
            da, db = number(q, 'normal_error'), number(q, 'crossed_error')
            self.assertTrue(a > 0 > b)
            for stage, c in [('reported', 'sufficient_rad'), ('next', 'next_rad')]:
                angle = one('angles', 381, **site(r), step=stage)
                t = F(r[c])
                (s, S), (v, V) = half_angle(t)
                for name, m, low, high in direct_margins(original):
                    d = 1 if name == 'lower' else -1
                    item = one('conditions', 381, **site(r), margin=name, step=stage)
                    baseline = tuple(F(item[k]) for k in ('center', 'low', 'high'))
                    self.assertEqual((m, low, high), baseline)
                    terms = (m-4*(m-low), m-4*(high-m))
                    self.assertEqual(terms, (F(item['minus']), F(item['plus'])))
                    # Independent direct bound on the combined strict cost.
                    lower = (abs(b)+4*db)*s+min((d*a+4*da)*z for z in (v, V))
                    upper = (abs(b)+4*db)*S+max((d*a+4*da)*z for z in (v, V))
                    for end in ('low', 'high'):
                        edge = ('low' if end == 'high' else 'high') if d < 0 else end
                        expected = d*a*F(angle['bend_'+edge])+abs(b)*F(angle['sine_'+end])
                        uncertainty = da*F(angle['bend_'+end])+db*F(angle['sine_'+end])
                        self.assertEqual((expected, uncertainty),
                                         (F(item['loss_'+end]), F(item['extra_'+end])))
                    shift = F(item['loss_high'])+4*F(item['extra_high'])
                    best = F(item['loss_low'])+4*F(item['extra_low'])
                    self.assertTrue(best <= lower <= upper <= shift)
                    self.assertEqual(min(terms)-best, F(item['max_remaining']))
                    for idx, k in enumerate(('remaining_minus', 'remaining_plus')):
                        self.assertEqual(F(item[k]), terms[idx]-shift)
                        checked += 1
                    if stage == 'reported' or name == 'upper':
                        self.assertGreater(min(terms), shift)
                        self.assertEqual(item['decision'], 'sufficient')
                    else:
                        self.assertLess(min(terms), best)
                        self.assertEqual(item['decision'], 'outside sufficient bound')
                        self.assertEqual(float(r['next_remaining']),
                                         nextafter(float(min(terms)-best), inf))
                    if stage == 'reported' and name == 'lower':
                        self.assertEqual(number(r, 'deterministic'), up(F(item['loss_high'])))
                        self.assertEqual(number(r, 'added_sensitivity'), up(F(item['extra_high'])))
                        self.assertEqual(float(r['strict_room']), nextafter(float(min(terms)), -inf))
                        self.assertEqual(float(r['strict_remaining']),
                                         nextafter(float(min(terms)-shift), -inf))
        self.assertEqual(checked, 80)

    def test_independent_open_cutoffs_by_tangent_substitution(self):
        # Invert each strict condition, without sampling a reporting grid.
        # For h = tan(t/2), a loss x(1−cos t)+y sin t reaches room m
        # when (2x−m)h²+2yh−m = 0. Bound the smaller positive crossing.
        def first_crossing(m, x, y):
            square = y*y+m*(2*x-m)
            n = 10**45
            k = isqrt((square.numerator*n*n)//square.denominator)
            v, w = m/(y+F(k+1, n)), m/(y+F(k, n))
            self.assertTrue(0 < v <= w < F(1, 1000))
            lo = 2*sum((-1)**i*v**(2*i+1)/(2*i+1) for i in range(6))
            hi = 2*sum((-1)**i*w**(2*i+1)/(2*i+1) for i in range(7))
            self.assertTrue(lo < hi and hi-lo < F(1, 10**36))
            return lo, hi

        for r in table('response', 381):
            report = one('summary', 381, **site(r))
            old = one('direct_observations', 375, **site(r))
            a, b = F(r['exact_normal']), abs(F(r['exact_crossed']))
            y = b+4*number(r, 'crossed_error')
            limits = []
            for name, center, low, high in direct_margins(old):
                x = (a if name == 'lower' else -a)+4*number(r, 'normal_error')
                for room in (4*low-3*center, 5*center-4*high):
                    lo, hi = first_crossing(room, x, y)
                    self.assertGreater(b*(1-hi**2/2), abs(a)*hi)
                    limits.append((lo, hi))
            # The lower margin's first deviation is limiting in all ten.
            low, high = limits[0]
            self.assertLess(high, min(q[0] for q in limits[1:]))
            self.assertLess(F(report['sufficient_rad']), low)
            self.assertLess(high, F(report['next_rad']))
            if r['case'] == 'lower' and r['width_mm'] == '0.0':
                self.assertTrue(F('0.33055079') < low*10**6 < high*10**6 < F('0.33055080'))

    def test_reporting_grid_and_degree_rounding(self):
        pi_low, pi_high = pi_interval()
        for r in table('summary', 381):
            t, degrees = F(r['sufficient_rad']), F(r['sufficient_deg'])
            self.assertEqual((r['outcome'], r['limiting'], r['worst_sign']),
                             ('sufficient', 'lower', '1'))
            self.assertEqual(r['next_decision'], 'outside sufficient bound')
            self.assertEqual((t/TICK).denominator, 1)
            self.assertEqual(t+TICK, F(r['next_rad']))
            self.assertEqual(len(r['sufficient_rad'].split('.')[1]), 10)
            self.assertEqual(len(r['sufficient_deg'].split('.')[1]), 9)
            self.assertLessEqual(degrees*pi_high, 180*t)
            self.assertGreater((degrees+F(1, 10**9))*pi_low, 180*t)
        least = min(table('summary', 381), key=lambda r: F(r['sufficient_rad']))
        self.assertEqual((least['case'], least['width_mm'], least['sufficient_rad'],
                          least['sufficient_deg']), ('lower', '0.0', '0.0000003305', '0.000018936'))
