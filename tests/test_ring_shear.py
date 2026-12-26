"""Manufactured fields, sheared sampling cells and exact R382 cutoffs."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import unittest

import numpy as np

from physics_first.ring_calibration import Interval
from physics_first.ring_grid import SHIFT, TrigRim
from physics_first.ring_grid_check import ONE, PERCENT
from physics_first.ring_phase import AxisCuts
from physics_first.ring_reconstruct import reconstruction
from physics_first.ring_shear import STEPS, Products, cutoff, decide, decision, products, response
from physics_first.ring_shear_controls import CENTER, PHASE, RADIUS, circles, cubic, parallelogram_means
from physics_first.ring_shear_forward import ArcIntegral, determinant, grid_geometry, pull, push
from physics_first.ring_velocity_margins import Gain
from physics_first.ring_velocity_sites import common_values
from physics_first.ring_velocity_weights import contrast


class ProductsAndGeometry(unittest.TestCase):
    def test_single_element_covector_and_circulation(self):
        # The velocity and the directed tangent are independent choices.
        x, z, dx, dz = F(11, 3), F(-23, 8), F(-1, 5), F(7, 6)
        for sign, k in product((-1, 1), (F(0), F(2, 9), F(-3, 8))):
            nx, nz = -sign*dz, sign*dx
            q = products({0: (nx, nz)}, {0: (x, z)})
            self.assertEqual(q, (x*nx, z*nz, z*nx))
            for g in (0, k):
                net, loop = q.changes(sign, k, g)
                self.assertEqual(net, (x+k*z)*nx+z*(nz-g*nx)-(x*nx+z*nz))
                self.assertEqual(loop, (x+k*z)*(dx+g*dz)+z*dz-(x*dx+z*dz))
                if k == g:
                    self.assertEqual(net, 0)
        with self.assertRaises(ValueError):
            q.changes(0, 1, 1)

    def test_loop_alone_does_not_determine_h(self):
        # Clockwise unit square, midpoint quadrature exact for either field.
        w = {0: (0, 1), 1: (1, 0), 2: (0, -1), 3: (-1, 0)}
        tangents = [(1, 0), (0, -1), (-1, 0), (0, 1)]
        velocities = [{i: (0, -3*x) for i, (x, _) in w.items()},
                      {i: (3*z, 0) for i, (_, z) in w.items()}]
        for v in velocities:
            self.assertEqual(sum(x*v[i][0]+z*v[i][1] for i, (x, z) in enumerate(tangents)), 6)
        a, b = (products(w, v) for v in velocities)
        for k in (F(1, 7), F(-1, 7)):
            self.assertEqual(a.changes(1, k, 0), (-6*k, 0))
            self.assertEqual(b.changes(1, k, 0), (0, 0))
            self.assertEqual(a.changes(1, k, k), (0, 6*k*k))

    def test_shared_address_has_one_velocity(self):
        v = common_values({'facing': {0: (4, -2), 1: (7, 3)}, 'far': {0: (4, -2)}})
        w = contrast({0: (3, 5), 1: (2, 3)}, {0: (3, 4)})
        self.assertEqual(products(w, v), (14, 7, 6))
        with self.assertRaises(ValueError):
            products({0: (1, 0)}, v)
        with self.assertRaisesRegex(ValueError, 'shared'):
            common_values({'facing': {1: (3, 4)}, 'far': {1: (4, 3)}})

    def test_exact_identity_with_arbitrary_weight_and_velocity_errors(self):
        k = F(3189, 5_000_000_000)
        for dw, du in product((F(-1, 5), F(1, 9)), (F(2, 11), F(-1, 3))):
            a, b = F(1, 4)+dw, F(21, 2)-dw**2
            x, z = F(-10)-du, F(33, 13)+du
            self.assertEqual(a*(x+k*z)+(b-k*a)*z, a*x+b*z)
            self.assertNotEqual(a*(x+k*z)+(b-k*(a-dw))*z, a*x+b*z)

    def test_push_has_unit_area_but_changes_dot_products(self):
        a, b = np.array([[1., 2.], [-1., 3.]]), np.array([[3., 2.], [1., 1.]])
        p, q = push(a, .5), push(b, .5)
        np.testing.assert_array_equal(push(p, -.5), a)
        np.testing.assert_array_equal(determinant(p, q), determinant(a, b))
        self.assertFalse(np.array_equal(p @ q.T, a @ b.T))
        np.testing.assert_array_equal(p @ [[1., -.5], [-.5, 1.25]] @ q.T, a @ b.T)


class NativeCoordinates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = reconstruction(1.).sample(CENTER, RADIUS, (.5, *PHASE),
                                               lambda a: cubic(a, 1, .5))

    def test_mapped_points_and_all_cell_addresses(self):
        grid = self.grid
        a, b = np.meshgrid(*(x[1:-2] for x in grid.axes), indexing='ij')
        native = np.column_stack((a.ravel()+.375, b.ravel()+.125))
        for width, g in product((0., .1875, .5), (0, F(-1, 16), F(1, 3))):
            nodes, check = grid_geometry(grid, PHASE, width, g)
            xz, cells = pull(grid, nodes, push(native, g))
            np.testing.assert_allclose(xz, native, rtol=0., atol=1e-14)
            np.testing.assert_array_equal(cells, np.floor(grid.index(native)))
            self.assertLess(max(check.values()), 1e-14)

    def test_reject_wrong_pitch_correction_phase_or_width(self):
        grid = self.grid
        for width in [-.1, .501]:
            with self.assertRaises(ValueError):
                grid_geometry(grid, PHASE, width, 0)
        with self.assertRaisesRegex(ValueError, 'grid'):
            grid_geometry(grid, (.51, .25), .5, 0)
        for pitch, ratio in [(.125, 1.), (.5, .25)]:
            with self.assertRaisesRegex(ValueError, 'support'):
                grid_geometry(reconstruction(ratio)(grid.axes, grid.u, pitch), PHASE, 0., 0)

    def test_short_stencil_is_not_extrapolated(self):
        nodes, _ = grid_geometry(self.grid, PHASE, 0., .125)
        with self.assertRaisesRegex(ValueError, 'stencil'):
            pull(self.grid, nodes, nodes[0, 0].reshape(1, 2))

    def test_cubic_window_is_oblique(self):
        grid = self.grid
        for k in (-.5, .5):
            result = parallelogram_means(grid, 1, k, k)
            np.testing.assert_allclose(result, push(grid.u, k), rtol=0., atol=3e-13)
            # For X = x′−k z′ a square aligned in the image would add
            # k² w²/12 to Var(X), hence a spurious cubic mean proportional to X.
            extra = (grid.axes[0]-CENTER[0])*k*k*.5**2/4
            wrong = push(grid.u, k)[..., 1]-extra[:, None]
            self.assertGreater(np.max(np.abs(wrong-result[..., 1])), .01)

    def test_two_orientations_of_an_affine_ellipse(self):
        center = np.array([1.323, -.742])
        a, b = 1.41, 1.08
        area = np.pi*a*b
        t = np.arange(128)*2*np.pi/128
        radius = 1/np.hypot(np.cos(t)/a, np.sin(t)/b)
        grid = reconstruction(1.).sample(center, a, (.5, *PHASE),
            lambda p: (p-center) @ [[2., 7.], [-5., 3.]]+SHIFT)
        for sign in (-1, 1):
            arc = ArcIntegral(TrigRim(center, sign, radius), grid, PHASE, 0., AxisCuts(), False)
            for k in (F(1, 8), F(-1, 8)):
                for g in (0, k):
                    net = area*float(5+7*(k-g))
                    loop = sign*area*float(-12+3*k-2*g-7*k*g)
                    r = arc.measure(k, g, area, net, loop)
                    self.assertAlmostEqual(r['net'], net, delta=1e-10)
                    self.assertAlmostEqual(r['loop'], loop, delta=1e-10)
                    target = -12*sign*area if g == k else loop
                    self.assertAlmostEqual(r['metric_loop'], target, delta=1e-10)

    def test_analytic_cubic_disk(self):
        rows = circles()
        self.assertEqual(len(rows), 24)
        for r in rows:
            self.assertLess(max(r['net_error'], r['loop_error'], r['rim_area_error']), 1e-8)
            self.assertLess(r['mean_error'], 1e-10)
            if r['k'] and r['model'] == 'shared':
                self.assertGreater(abs(r['metric_loop']-r['loop']), .1)


class StrictBudgets(unittest.TestCase):
    @staticmethod
    def row(p):
        return dict(case='test', width_mm='0', **p.columns('pct'),
                    **(ONE-abs(p)).columns('margin'))

    def test_exact_decimal_tie_excludes_the_last_tick(self):
        g = Gain(F(7), .25)
        room = F(17, STEPS)*8
        self.assertEqual(cutoff(room, g), (F(17, STEPS), 16))
        self.assertEqual(cutoff(room+F(1, STEPS**3), g)[1], 17)
        self.assertEqual(decision(room-g.strict*F(17, STEPS)), 'excluded equality')

    def test_nonpositive_room_and_substep(self):
        g = Gain(F(2), 0.)
        for room in [F(0), F(-1)]:
            self.assertIsNone(cutoff(room, g)[1])
        self.assertEqual(cutoff(F(1, STEPS), g)[1], 0)
        for bad in [Gain(0, 1), Gain(-1, 1), Gain(1, -.01)]:
            with self.assertRaises(ValueError):
                cutoff(F(1), bad)

    def test_retain_an_unresolved_case(self):
        for p, slope in [(Interval.around(-.99, .01), 1),
                         (Interval.around(.99, .001), STEPS)]:
            tables = defaultdict(list)
            self.assertEqual(decide(self.row(p), {}, F(slope), 0., tables), 0)
            row, = tables['summary']
            self.assertEqual(row['outcome'], 'unresolved')
            self.assertIsNone(row['sufficient_k'])
            self.assertIsNone(row['sufficient_ppm'])

    def test_either_sign_on_either_margin(self):
        for slope, sign in product((-9, 9), (-1, 1)):
            p = Interval.around(.96*sign, .001)
            tables = defaultdict(list)
            b = decide(self.row(p), {}, F(slope), .125, tables)
            r, = tables['summary']
            self.assertGreater(b, 0)
            self.assertEqual(r['limiting'], 'lower' if sign < 0 else 'upper')
            self.assertEqual(r['worst_sign'], sign if slope > 0 else -sign)
            self.assertEqual(F(r['sufficient_k']), b)
            self.assertEqual(F(r['sufficient_ppm']), 10**6*b)
            self.assertLessEqual(r['next_remaining'], 0)
            self.assertGreater(r['strict_remaining'], 0)
            self.assertEqual(len(tables['conditions']), 6)
            for c in tables['conditions']:
                self.assertEqual(c['shared'], 'sufficient')
                self.assertEqual(c['loss'], abs(c['worst_k']*slope))
                self.assertEqual(c['extra'], abs(c['worst_k'])/8)

    def test_larger_high_deviation_can_set_the_limit(self):
        p = Interval(-.95, -.951, -.943)
        tables = defaultdict(list)
        decide(self.row(p), {}, F(1), 0., tables)
        row, = [c for c in tables['conditions'] if c['margin'] == 'lower'
                and c['step'] == 'cutoff']
        self.assertEqual(row['remaining_plus'], 0)
        self.assertGreater(row['remaining_minus'], 0)

    def test_keep_the_outward_rounding_on_original_margins(self):
        row = self.row(Interval.around(-.95, .001))
        row['low_margin'] = row['margin']
        with self.assertRaisesRegex(ValueError, 'original margin'):
            decide(row, {}, F(3), 0., defaultdict(list))

    def test_scale_times_flux_uncertainty_and_both_sections(self):
        k, e = Interval(1., .998, 1.001), Interval(-10., -10.01, -9.98)
        row = dict(case='test', width_mm='0', **k.columns('factor'), **e.columns('effect'))
        parts = {'facing': Products(0, 0, -5), 'far': Products(0, 0, 3)}
        costs = {'facing': .125, 'far': .25}
        direct = {'facing': -5, 'far': 3}
        slope, error = response(row, PERCENT*k/e, parts, costs, direct, defaultdict(list))
        self.assertEqual(slope, 80)
        for a, b, u, v in product((k.low, k.high), (e.low, e.high),
                                  (F(-1, 8), F(1, 8)), (F(-1, 4), F(1, 4))):
            shifted = 100*F(a)/F(b)*(-8+u-v)
            self.assertLessEqual(abs(shifted-slope), F(error))
        with self.assertRaisesRegex(ValueError, 'normalization'):
            response(row, PERCENT, parts, costs, direct, defaultdict(list))

    def test_sign_needs_four_times_the_cost(self):
        k, e = Interval(1., 1., 1.), Interval(-10., -10., -10.)
        row = dict(case='test', width_mm='0', **k.columns('factor'), **e.columns('effect'))
        parts = {'facing': Products(0, 0, -1), 'far': Products(0, 0, 1)}
        with self.assertRaisesRegex(ValueError, 'unresolved response'):
            response(row, PERCENT*k/e, parts, {'facing': .25, 'far': .25},
                     {'facing': -1, 'far': 1}, defaultdict(list))
