"""R317 exact local balances, boundary signs and damaged transfers."""
from fractions import Fraction as F
import json
import unittest
from unittest.mock import patch

import numpy as np

from physics_first import local_transfer as build
from physics_first import local_transfer_check as check


class LocalTransferTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.products = build.inputs()
        cls.data = build.construct(cls.products)
        cls.terms = check.reference.unpack(dict(products=cls.products))
        cls.cuts = check.unpack(cls.data)
        cls.report = check.check(cls.data, cls.terms)

    def test_saved_tables_and_checks(self):
        archived = build.ROOT/'r317'
        self.assertEqual(json.loads((archived/'cuts.json').read_text()),
                         json.loads(json.dumps(self.data)))
        self.assertEqual(json.loads((archived/'controls.json').read_text()),
                         json.loads(json.dumps(self.report, default=str)))

    def test_changed_input(self):
        with patch.dict(build.INPUTS, {'r315/witness.json': '0'*64}):
            with self.assertRaisesRegex(ValueError, 'witness'):
                build.inputs()

    def test_translated_sources_and_product_order(self):
        self.assertEqual(len(build.loads(self.products)), 24)
        self.assertEqual(len(build.loads(self.products, kinetic=True)), 80)
        swapped = [(b, a, c) for a, b, c in reversed(self.products)]
        self.assertEqual(self.data, build.construct(swapped))

    def test_prefix_sign_and_gap(self):
        self.assertEqual(build.primitive({-2: -3, 2: 3}), {-1: 3, 1: 3})
        self.assertEqual(build.primitive({}), {})
        with self.assertRaisesRegex(ValueError, 'line'):
            build.primitive({-1: 3, 1: -2})

    def test_transverse_moment_and_ties(self):
        self.assertEqual(build.midpoint_weights(-1, 1), {-1: F(1, 2), 1: F(1, 2)})
        self.assertEqual(build.midpoint_weights(-3, 0), {-1: 1})
        pair = ((0, 1), (1, 0))
        load = {(1, 0): -1, (1, 2): 1, (0, 1): -1, (2, 1): 1}
        self.assertEqual(list(build.momentum(pair, load)), [('xy', (1, 1), 1)])
        with self.assertRaisesRegex(ValueError, 'moment'):
            list(build.momentum(pair, {(1, 0): -1, (1, 2): 1}))

    def test_two_routes_and_intermediate_deposits(self):
        cuts = list(build.kinetic({(2, 0): F(-2), (0, 2): F(2)}))
        self.assertCountEqual(cuts, [('kx', (1, 0), -1), ('ky', (0, 1), 1),
                                     ('ky', (2, 1), 1), ('kx', (1, 2), -1)])
        with self.assertRaisesRegex(ValueError, 'work'):
            list(build.kinetic({(2, 0): F(-2), (0, 2): F(1)}))

    def test_cut_reach_and_placement(self):
        self.assertEqual([(v['products'], v['reach_half_steps'])
                          for v in self.report['stencils'].values()],
                         [(48, [2, 3]), (32, [3, 3]), (48, [3, 2]),
                          (236, [3, 4]), (236, [4, 3])])
        for message, point in [('reach', (7, 0)), ('off face', (0, 0))]:
            with self.assertRaisesRegex(ValueError, message):
                check.unpack(dict(self.data, xx=[[point, point, '1/3']]))
        with self.assertRaisesRegex(ValueError, 'product'):
            check.unpack(dict(self.data, kx=self.data['kx']*2))

    def test_signed_symmetry_and_uniform_flow(self):
        check.symmetry(self.cuts)
        damaged = dict(self.cuts, xy=self.cuts['xy'].copy())
        damaged['xy'].pop(next(iter(damaged['xy'])))
        with self.assertRaisesRegex(ValueError, 'reflected|exchanged'):
            check.symmetry(damaged)
        field = check.Edges(np.full((3, 4), F(-3)), np.full((3, 4), F(2)))
        self.assertFalse(any(a.any() for a in check.evaluate(self.cuts, field, True).values()))

    def test_missing_cut_is_visible_in_divergence(self):
        for cut, label in [('xx', 'mx'), ('yy', 'my'), ('ky', 'kinetic')]:
            damaged = dict(self.cuts)
            damaged[cut] = self.cuts[cut].copy()
            damaged[cut].pop(next(iter(damaged[cut])))
            with self.assertRaisesRegex(ValueError, label):
                check.verify(damaged, self.terms)

    def test_coefficients_include_changing_mass(self):
        for key in ('Q', 'R301_plus_Q'):
            self.assertEqual(self.report[key]['coefficients'], dict(mx=90, my=90, kinetic=284))
        actual = check.target
        with patch.object(check, 'target', side_effect=lambda *args: (actual(*args)[0], [])):
            with self.assertRaisesRegex(ValueError, 'kinetic'):
                check.verify(check.combined(self.cuts), self.terms, full=True)

    def test_compact_reflection_and_origins(self):
        for key in ('Q', 'R301_plus_Q'):
            rows = self.report[key]['fields']
            for name in ('stream', 'general', 'pair'):
                self.assertEqual(rows[name]['singletons'], 195)
                self.assertEqual(rows[name]['unions'], 4)
                self.assertEqual(rows[name]['torque'], [0]*3)
                self.assertEqual(rows[name]['force'], [0]*2)
                self.assertEqual(rows[name]['cross_totals'],
                                 [-t for t in rows[name+'_reflected']['cross_totals']])
            self.assertEqual(rows['stream']['cross_totals'], [F(-1, 8)]*2)

    def test_divergent_mass_power_and_exchange(self):
        rows = self.report['R301_plus_Q']['fields']
        self.assertEqual(rows['general']['power'], dict(
            momentum=[F(-1, 8), F(-5, 8)], density=[F(3, 8)]*2, net=0))
        self.assertEqual(self.report['Q']['fields']['pair']['power']['momentum'],
                         [F(-3, 16), F(3, 16)])
        self.assertEqual(rows['pair']['power']['density'], [F(3, 4), F(3, 2)])

    def test_patch_boundary_and_component_signs(self):
        example = self.report['Q']['fields']['pair']
        self.assertEqual(example['region']['kinetic'],
                         dict(sides=[F(-3, 64), 0, 0, F(-3, 64)], rate=F(-3, 32)))
        self.assertEqual(example['region']['mx']['rate'], F(-9, 16))
        self.assertEqual(example['region']['my']['rate'], F(3, 32))
        self.assertEqual(example['map']['cells'], [[6, 5, F(-3, 32)], [5, 6, F(3, 32)]])

    def test_periodic_aliases_and_seam(self):
        for key in ('Q', 'R301_plus_Q'):
            for shape in ('3x2', '7x9'):
                row = self.report[key]['fields']['periodic_'+shape]
                self.assertEqual(row['force'], [0, 0])
                self.assertEqual(row['torque'], [])
                self.assertEqual(row['power']['net'], 0)
        small = self.report['R301_plus_Q']['fields']['periodic_3x2']
        self.assertEqual(small['region']['kinetic']['rate'], F(31, 40))
        self.assertEqual(sum(small['power']['density']), F(681, 250))

    def test_compact_support_required(self):
        field = check.isolated_torque_check.examples()['general']
        field.x[0, 0] = F(1)
        with self.assertRaisesRegex(ValueError, 'margin'):
            check.field_case(self.cuts, field, self.terms, False, False)

    def test_internal_cut_cancels_and_sign_error_fails(self):
        mask = np.array([[True, True, False]])
        fx = np.array([[F(10), F(1), F(-1)]])
        rate = np.array([[F(-22), F(18), F(4)]])
        self.assertEqual(check.boundary(mask, (fx, 0*fx), rate)['sides'], [F(-1, 2)]*2+[0, 0])
        with self.assertRaisesRegex(ValueError, 'boundary'):
            check.boundary(mask, (-fx, 0*fx), rate)
