"""R332 preflight, no wave measurement."""
import unittest
from decimal import Decimal as D, localcontext
from math import nextafter

import numpy as np

from physics_first import water_force as force, water_midpoint_force_check as check
from physics_first.water_averages import LENGTH


class MidpointForceTests(unittest.TestCase):
    def setUp(self):
        ctx = localcontext()
        ctx.__enter__().prec = check.DIGITS
        self.addCleanup(ctx.__exit__, None, None, None)
        self.rho = np.array([D(1000)+D(x)/10 for x in (1, 2, 1, 0, -1, 0, 1, 2)])
        self.p = np.array([D(x) for x in (4, 1, 0, -1, -2, -1, 0, 1)])

    def test_bindings(self):
        check.inputs()

    def test_two_routes_and_datum(self):
        ref = dict(rho=self.rho, I=self.rho*self.p)
        (r, e), direct, packed, checks = check.routes(ref, D(1000), D(80000))
        np.testing.assert_array_equal(r, self.rho-1000)
        np.testing.assert_array_equal(e, self.p)
        self.assertNotEqual(direct[0][0], packed[0][0])
        self.assertEqual(checks['datum'], 0.)

    def test_reflection_refused(self):
        self.rho[1] += D('1e-12')
        with self.assertRaisesRegex(ValueError, 'independent check'):
            check.routes(dict(rho=self.rho, I=self.rho*self.p), D(1000), D(80000))

    def test_full_table_round_trip_and_last_bit(self):
        saved = [dict(phase='0', pressure='1.25')]
        row = dict(pressure=1.25, phase=0)
        check.verify_table([row], saved)
        row['pressure'] = nextafter(1.25, 0.)
        self.assertRaises(ValueError, check.verify_table, [row], saved)
        self.assertRaises(ValueError, check.verify_table, [], saved)
        self.assertRaises(ValueError, check.verify_table, [dict(phase=0)], saved)

    def test_wrong_phase_order(self):
        rows = [dict(phase=1), dict(phase=0)]
        self.assertRaises(ValueError, check.verify_table, rows, rows)

    def test_five_strict_checks(self):
        row = dict(phase=0, change=0., direct_error=0., direct_raw_error=0.,
                   packed_error=0., packed_raw_error=0., direct_pressure=1., packed_pressure=1.)
        self.assertTrue(check.require_pressure([row], [D(1)])['passed'])
        for key in ('change', 'direct_error', 'packed_error', 'direct_raw_error', 'packed_raw_error'):
            for bad in (1.e-5, -1.e-5):
                with self.assertRaisesRegex(ValueError, key):
                    check.require_pressure([{**row, key: bad}], [D(1)])

    def test_pressure_gate_before_mechanics(self):
        readings = (None, None, (None, None), None, None, dict(passed=False))
        self.assertRaisesRegex(ValueError, 'pressure prerequisite',
                               check.compare, None, None, readings, None, None)

    def test_signed_faces_and_independent_rounding(self):
        n = len(self.rho)
        ref = dict(rho=self.rho, bias=self.p)
        saved = force.measure(self.rho, self.p, LENGTH/n)
        midpoint = -self.p/2
        binary = dict(direct=midpoint+D('1e-9')*self.p,
                      packed=midpoint-D('1e-9')*self.p)
        readings = (midpoint, midpoint, (self.rho-1000, self.p), 0*self.p,
                    binary, dict(passed=True))
        modes = np.array([[D(1000), D(0)], [D(1), D(1)]])
        grid, rows = check.compare(ref, saved, readings, modes, {})
        for k, row in enumerate(rows):
            self.assertNotIn('production', row)
            self.assertEqual(row['offline_direct'], binary['direct'][k])
            self.assertEqual(row['offline_packed'], binary['packed'][k])
            self.assertEqual(row['repacking'], -D('2e-9')*self.p[k])
            self.assertEqual(row['midpoint_pressure'], -self.p[k]/2)
            self.assertEqual(row['added_force_y'], -D('1.5')*saved['force_y'][k])
        budget = grid['budget']['accel_x']
        self.assertLess(budget['cross'], 0.)
        self.assertEqual(budget['full_vs_midpoint']['opposite'], n)
        self.assertGreater(grid['checks']['precision']['packed_implementation']['accel_x'], 0.)

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            check.generate(check.ROOT)
