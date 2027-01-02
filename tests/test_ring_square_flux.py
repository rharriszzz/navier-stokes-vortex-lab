"""Synthetic geometry, invisible fields, directed rounding and open limits for R439."""
from fractions import Fraction as F
from itertools import product
from math import factorial, pi, sqrt
from types import SimpleNamespace
import unittest

import numpy as np
from scipy.special import j1, roots_legendre

from physics_first.ring_calibration import Interval
from physics_first.ring_gap_width import selected, single
from physics_first.ring_grid import CartesianRim, TrigRim
from physics_first.ring_square_flux import (
    ARC, EPSILON, HEIGHT, IMPROVED, PHASE, Coefficient, arc_check, down, local_certificate,
    reference, thresholds, up, wave_certificate,
)
from physics_first.ring_square_flux_check import area_integral, bisectors, integrate, labels, search
from physics_first.ring_square_interval import (
    GAP, INV_K, K, ONE, PI, UNIT, ZERO, Box, Fourier, bounds, enclose, sincos, split,
)
from physics_first.ring_velocity_margins import Margin


class DirectedArithmetic(unittest.TestCase):
    def assertContains(self, box, value):
        lo, hi = box.ends()
        self.assertLessEqual(lo, value)
        self.assertLessEqual(value, hi)

    def test_intervals_across_zero(self):
        spans = [(F(a, 7), F(b, 5)) for a in (-4, 0, 2) for b in (-2, 0, 4) if 5*a <= 7*b]
        for (a, b), (c, d) in product(spans, repeat=2):
            x, y = Box.span(a, b), Box.span(c, d)
            for u, v in product((a, b, (a+b)/2), (c, d, (c+d)/2)):
                for box, value in [(x+y, u+v), (x-y, u-v), (x*y, u*v),
                                   (-x, -u), (x.over(3), u/3), (x.times(-5), -5*u),
                                   (x.square(), u*u), (x.square().sqrt(), abs(u)),
                                   (x.widen(F(1, 19)), u+F(1, 19))]:
                    self.assertContains(box, value)
            if a <= 0 <= b:
                self.assertEqual(x.square().lo, 0)

    def test_square_root_and_reciprocal(self):
        for a in [0, 1, F(1, UNIT), 2, 4, F(103, 8), 2500]:
            x = Box.point(a).sqrt()
            lo, hi = x.ends()
            self.assertLessEqual(lo**2, a)
            self.assertLessEqual(a, hi**2)
            self.assertLessEqual(x.hi-x.lo, 1)
        self.assertContains(INV_K*K, 1)

    def test_reject_invalid_boxes(self):
        for bad in [lambda: Box(1, 0), lambda: Box.span(F(2, UNIT*8), F(1, UNIT*8)),
                    lambda: (-ONE).sqrt(), lambda: ONE.over(0), lambda: ONE.widen(-1),
                    lambda: sincos(Box.span(-2, 2))]:
            with self.assertRaises(ValueError):
                bad()

    def test_independent_constant_and_trigonometric_series(self):
        # π from a different Machin identity, π/4 = arctan(1/2) + arctan(1/3).
        approximate = sum(F(4*(-1)**i, (2*i+1)*k**(2*i+1))
                          for k in (2, 3) for i in range(96))
        self.assertContains(PI, approximate)
        self.assertLess(PI.hi-PI.lo, 32)
        for j in range(-16, 17):
            a, b = sincos(PI.times(j).over(2))
            self.assertContains(a, (0, 1, 0, -1)[j % 4])
            self.assertContains(b, (1, 0, -1, 0)[j % 4])
        for x in (F(-19, 4), F(-1, 13), F(2, 3), F(9, 2)):
            sin, cos = sincos(Box.point(x))
            for j, result in enumerate((cos, sin)):
                series = sum((-1)**i*x**(2*i+j)/factorial(2*i+j) for i in range(48))
                self.assertContains(result, series)
                self.assertLess(result.hi-result.lo, 250)

    def test_signed_decimal_rounding(self):
        for x in (F(0), F(-2, 7), F(4, 5), F(25, 10**15)):
            self.assertLessEqual(down(x), x)
            self.assertLessEqual(x, up(x))
            self.assertLessEqual(up(x)-down(x), F(1, 10**12))

    def test_high_modes_charge_position_and_derivative(self):
        coeff = [2+0j]+[0j]*31+[1.e-5-2.e-5j]
        curve = Fourier(SimpleNamespace(center=[0, 0], c=coeff, sign=1), [0, 0])
        self.assertEqual(curve.bound['tail'], 3*F(1e-5))
        self.assertEqual(curve.bound['tail_derivative'], 96*F(1e-5))
        (x, _), (dx, _) = curve.path(ZERO)
        self.assertContains(x, 2+F(1e-5))
        self.assertContains(dx, 32*F(2e-5))

    def test_convexity_and_radius_gate(self):
        for c in ([1.4+0j], [2+1j], [2+0j, 0j, .5j]):
            with self.assertRaises(ValueError):
                bounds(c)


class Binding(unittest.TestCase):
    def setUp(self):
        choice = dict(case='lower', width_mm=.5)
        self.row = single('r375/direct_observations', **choice)
        self.endpoint = single('r375/endpoint')
        self.conditions = selected('r379/conditions', **choice)

    def test_mismatched_width_phase_or_placement(self):
        for key, changed in [('width_mm', '0.0'), ('assumed_mm', '0.25'), ('h_mm', '0.25'),
                             ('release', 'gap_low'), ('case', 'upper'), ('phase_x', '0.52'),
                             ('phase_z', '0.98'), ('decision', 'unresolved')]:
            with self.assertRaisesRegex(ValueError, 'reference row'):
                reference(dict(self.row, **{key: changed}), self.endpoint, self.conditions)

    def test_changed_interval_or_scale(self):
        for key in ('factor', 'effect', 'scale'):
            endpoint = dict(self.endpoint, **{'low_'+key: '-99.0'})
            with self.assertRaises(ValueError):
                reference(self.row, endpoint, self.conditions)
        with self.assertRaises(ValueError):
            reference(dict(self.row, low_pct='-0.94'), self.endpoint, self.conditions)

    def test_both_sides_required(self):
        for rows in [self.conditions[:1], self.conditions*2,
                     [dict(self.conditions[0], plus='0.058'), self.conditions[1]]]:
            with self.assertRaises(ValueError):
                reference(self.row, self.endpoint, rows)


class Geometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.center = np.array([.041, -.152])
        cls.radius = 1.625
        cls.axes = tuple((np.arange(-6, 7)+float(t))*.5 for t in PHASE)
        cls.nodes = np.stack(np.meshgrid(*cls.axes, indexing='ij'), axis=-1).reshape(-1, 2)
        cls.circle = TrigRim(cls.center, 1, np.full(64, cls.radius))
        cls.edges = cls.circle.edges(bisectors(cls.axes))
        cls.fourier = Fourier(cls.circle, cls.center)

    def test_circle_enclosure_and_bulk(self):
        r = self.radius
        expected = 4*pi*r*j1(4*pi*r)/(4*pi)
        _, cert, arcs = enclose(self.circle, self.center, self.axes, self.edges)
        self.assertEqual(len(arcs), len(self.edges)+1)
        for key, value in [('wave', expected), ('length', 2*pi*r)]:
            self.assertLess(cert[key]['low'], value)
            self.assertGreater(cert[key]['high'], value)
        for sign in (1, -1):
            rim = CartesianRim(self.center, sign, np.full(1024, r))
            self.assertAlmostEqual(area_integral(rim, self.center), expected, places=9)
            v = integrate(rim, self.axes, self.center, 12, self.nodes)
            self.assertAlmostEqual(v['area'], pi*r*r, places=9)
            self.assertAlmostEqual(v['wave'], expected, places=9)
            self.assertAlmostEqual(v['circulation'], 0., places=12)
            self.assertAlmostEqual(v['envelope'], float(cert['envelope']['high']), places=7)

    def test_signed_arc_control(self):
        for n in (16, 32):
            data = arc_check(self.circle, n)
            self.assertAlmostEqual(data['arc_mm'], float(ARC), places=8)
            self.assertAlmostEqual(data['circulation'], 0., places=14)

    def test_both_origins_of_integer_labels(self):
        p = self.circle.path(np.linspace(0, 2*pi, 1025))[0]
        all_centers = search(self.nodes, p)
        for shift in (False, True):
            np.testing.assert_array_equal(labels(self.axes, p, shift), all_centers)

    def test_exact_tie_has_same_distance(self):
        a, b = self.nodes[:2]
        t = np.array([(a+b)/2])
        for choice in (labels(self.axes, t)[0], search(self.nodes, t)[0]):
            self.assertEqual(np.linalg.norm(choice-t[0]), .25)

    def test_missing_support(self):
        with self.assertRaisesRegex(ValueError, 'missing square'):
            labels(self.axes, np.array([[5., 5.]]))
        for row in (self.axes[0][:4], np.delete(self.axes[0], 3)):
            with self.assertRaises(ValueError):
                split(self.fourier, (row, self.axes[1]), self.edges)

    def test_crossing_mutations(self):
        changes = [self.edges[1:], np.insert(self.edges, 0, self.edges[0]),
                   self.edges+float(5*GAP), self.edges[::-1], [0., *self.edges]]
        for wrong in changes:
            with self.assertRaises(ValueError):
                split(self.fourier, self.axes, wrong)

    def test_seam_tangency_cannot_be_skipped(self):
        circle = TrigRim(np.zeros(2), 1, np.full(64, 1.75))
        axes = (np.arange(-6, 7)*.5, self.axes[1])
        with self.assertRaisesRegex(ValueError, 'missing nearest-center change'):
            split(Fourier(circle, circle.center), axes, circle.edges(bisectors(axes)))

    def test_arc_must_be_inside_the_selected_facing_square(self):
        center = (F(self.center[0])-F(self.radius), F(self.center[1]))
        self.assertGreater(local_certificate(self.circle, center)['clearance'], 0)
        with self.assertRaisesRegex(ValueError, 'edge'):
            local_certificate(self.circle, (center[0]+F(1, 8), center[1]))
        wrong = TrigRim(self.center, -1, np.full(64, self.radius))
        with self.assertRaisesRegex(ValueError, 'facing'):
            local_certificate(wrong, center)

    def test_disjoint_tapers_and_flat_region(self):
        p, q = np.array([0., 0.]), np.array([30., 0.])
        a, b = (np.arange(-1, 2)*.5,)*2, (30+np.arange(-1, 2)*.5, np.arange(-1, 2)*.5)
        self.assertGreater(wave_certificate([p, q], [a, b])['slope'], 1)
        with self.assertRaises(ValueError):
            wave_certificate([p, p], [a, a])
        with self.assertRaises(ValueError):
            wave_certificate([p, q], [a, (np.array([35.]), b[1])])


class AnalyticExamples(unittest.TestCase):
    def test_improvement_on_every_covering_square(self):
        # Var(R²)/w⁴ = 1/90+u/3, u = distance to center squared in units of w².
        for i in range(513):
            u = F(i, 1024)
            d2 = u+F(1, 6)
            variance = F(1, 90)+u/3
            self.assertEqual(variance-F(2, 5)*d2**2, u*(1-2*u)/5)
            self.assertGreaterEqual(variance, F(2, 5)*d2**2)
            # sqrt(u) + 1/sqrt(2) <= 2d, squared twice.
            self.assertGreater(4*d2-u-F(1, 2), 0)
            self.assertEqual((4*d2-u-F(1, 2))**2-2*u, (3*u-F(1, 6))**2)
        self.assertEqual(IMPROVED, 1-F(2, 5)/18)

    def test_square_moments_including_corner(self):
        x, w = roots_legendre(8)
        points = np.stack(np.meshgrid(x/2, x/2), axis=-1)
        for a, b in [(0., 0.), (.5, .5), (-.5, 0.), (.27, -.34)]:
            r2 = np.sum((points-[a, b])**2, axis=-1)
            mean = w @ r2 @ w/4
            self.assertAlmostEqual(mean, a*a+b*b+1/6)
            self.assertAlmostEqual(w @ (r2-mean)**2 @ w/4, 1/90+(a*a+b*b)/3)
            self.assertLess(w @ np.sqrt(r2) @ w/4, float(IMPROVED)*sqrt(mean))

    def test_normal_profile_moments_and_support(self):
        t = [F(0), F(1, 16), F(11, 16), F(1)]
        v = [1, 1, F(-4, 5), 0]
        segments = list(zip(t, t[1:], v, v[1:]))
        self.assertEqual(sum((b-a)*(l+r)/2 for a, b, l, r in segments), 0)
        self.assertEqual(max(abs((l-r)/(b-a)) for a, b, l, r in segments), F(72, 25))
        self.assertEqual(t[1]+F(1, 2)*F(25, 72), F(17, 72))
        self.assertLess(EPSILON, t[1])
        self.assertEqual(HEIGHT*(1+EPSILON), F(627, 3200))
        self.assertEqual(ARC*(1+EPSILON), F(33, 200))

    def test_convolved_profiles_independent_quadrature(self):
        # Integrate each translated piece first. Even convolution leaves f odd,
        # integral f' = integral a f' = integral f = 0, and integral q = 1.
        nodes, weights = roots_legendre(64)
        kernel = weights*np.exp(-1/(1-nodes**2))
        kernel /= kernel.sum()
        m = np.zeros(4)
        for delta, k in zip(nodes*float(EPSILON), kernel, strict=True):
            for lo, hi in zip([0., 1/16, .5, 11/16], [1/16, .5, 11/16, 1.]):
                t = (lo+hi+(hi-lo)*nodes)/2
                w = (hi-lo)*weights*k/2
                v = np.interp(t, [0., 1/16, 11/16, 1.], [1., 1., -.8, 0.])
                f = np.where(t <= 1/16, t, np.where(t <= 11/16, t-36/25*(t-1/16)**2,
                                                    32/25*(1-t)**2))
                q = np.where(t < .5, 1-2*t*t, 2*(1-t)**2)
                for sign in (1, -1):
                    m += [w @ v, w @ ((sign*t+delta)*v), w @ (sign*f), w @ q]
        np.testing.assert_allclose(m, [0., 0., 0., 1.], atol=2e-14, rtol=0.)

    def test_hessian_of_a_gradient_has_zero_normal_curl(self):
        # Generic orthonormal frame for the local potential. Differentiate
        # N f' q + T f q'/D in both directions including the frame derivative.
        for angle, a, k in product([.1, .8, 2.5], [-.19, .13], [.57, .61]):
            n = np.array([np.cos(angle), np.sin(angle)])
            t = np.array([n[1], -n[0]])
            f, df, ddf, q, dq, ddq, dk = .04, -.8, 15., .2, 12., -156., 1.3
            d = 1+a*k
            dn = n*ddf*q+t*dq*(df/d-f*k/d**2)
            ds = (k*t*df*q+n*df*dq-k*n*f*dq/d+t*f*(ddq/d-a*dk*dq/d**2))/d
            h = np.outer(dn, n)+np.outer(ds, t)
            self.assertAlmostEqual(h[1, 0]-h[0, 1], 0., places=12)
            self.assertLess(np.linalg.norm(h, 2), 29.81)


class StrictDecisions(unittest.TestCase):
    def setUp(self):
        self.sides = dict(lower=Margin(F(1), F(1), F(1)), upper=Margin(F(2), F(2), F(2)))
        self.scale = Interval(-2., -2., -2.)
        self.unit = Coefficient(F(1), F(0), F(1), F(1))

    def test_open_even_on_a_reporting_tick(self):
        for label in ('mean', 'rms', 'arc', 'wave'):
            lower, upper = thresholds(label, self.unit, self.scale, self.sides)
            step = F(1 if label in ('arc', 'wave') else -1, 10**9)
            for row, contact, sign in [(lower, F(1, 2), 1), (upper, F(1), -1)]:
                self.assertEqual(row['contact'], contact)
                self.assertEqual(row['room']-row['strict_rate']*contact, 0)
                self.assertEqual(F(row['slope_s']), contact+step)
                self.assertEqual(row['sign_J'], sign)
                self.assertEqual(row['remaining_plus'], -2*step)
                self.assertEqual(row['remaining_minus'], -2*step)

    def test_charge_includes_product(self):
        c = Coefficient(F(2), F(1, 100), F(199, 100), F(2))
        s = Interval(-2., -2.25, -1.875)
        for kind, sign in [('mean', 1), ('wave', -1)]:
            lower, _ = thresholds(kind, c, s, self.sides)
            charge = F(9, 400)+F(1, 2)
            self.assertEqual(lower['gain_cost'], charge)
            self.assertEqual(lower['strict_rate'], 4+4*sign*charge)

    def test_distinct_one_sided_costs(self):
        self.sides['lower'] = Margin(F(1), F(9, 10), F(6, 5))
        lower, _ = thresholds('rms', self.unit, self.scale, self.sides)
        self.assertEqual((lower['minus'], lower['plus']), (F(3, 5), F(1, 5)))
        self.assertEqual(lower['contact'], F(1, 10))

    def test_invalid_certificate_fails_closed(self):
        with self.assertRaises(ValueError):
            Coefficient(F(1), F(0), F(1), F(2))
        with self.assertRaises(ValueError):
            self.unit.multiple(-1)
        wide = Coefficient(F(1), F(1, 4), F(1), F(1))
        for args in [('wave', wide, self.scale, self.sides),
                     ('rms', self.unit, self.scale, dict(lower=self.sides['lower'])),
                     ('unknown', self.unit, self.scale, self.sides),
                     ('mean', self.unit, Interval(1., 1., 1.), self.sides)]:
            with self.assertRaises(ValueError):
                list(thresholds(*args))
