"""Audit the saved R330 binary64 trace without a new liquid evaluation."""
import csv
from fractions import Fraction as F
import json
from math import fsum, ulp
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'


class RepackingArchiveTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = json.loads((ROOT/'r330/controls.json').read_text())
        with (ROOT/'r330/phases.csv').open() as stream:
            cls.rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(stream)]

    def test_original_failure_and_reflection(self):
        self.assertEqual([row['phase'] for row in self.rows], list(range(128)))
        failures = []
        for k, row in enumerate(self.rows):
            delta = row['packed_pressure']-row['direct_pressure']
            self.assertEqual(delta, row['change'])
            self.assertEqual(row['failed'], abs(delta) >= 1.e-5)
            if row['failed']:
                failures.append(k)
                self.assertEqual(delta, -1.2390082702040672e-05)
            for key in row.keys()-{'phase'}:
                self.assertEqual(row[key], self.rows[-k][key])
        self.assertEqual(failures, [62, 66])
        self.assertEqual(self.controls['violations'], failures)

    def test_increments_from_rational_cell_means(self):
        ambient = self.controls['ambient']
        r0, e0 = F(ambient['rho0']), F(ambient['e0'])
        with (ROOT/'r325/phases.csv').open() as stream:
            refs = [row for row in csv.DictReader(stream) if row['n'] == '128']
        for saved, ref in zip(self.rows, refs, strict=True):
            self.assertEqual(saved['phase'], int(ref['phase']))
            r = F(ref['rho'])
            de = F(ref['I'])/r
            self.assertEqual(saved['direct_dr'], float(r-r0))
            self.assertEqual(saved['direct_de'], float(de))
            self.assertEqual(saved['packed_dr'], float(r)-float(r0))
            self.assertEqual(saved['packed_de'], float(e0+de)-float(e0))

    def test_each_stored_pressure_and_midpoint(self):
        h = self.controls['heos']
        for row in self.rows:
            for prefix in ('direct_', 'packed_'):
                x = {k.removeprefix(prefix): v for k, v in row.items() if k.startswith(prefix)}
                self.assertEqual(h['rho']+x['dr']/2, x['rho_mid'])
                self.assertEqual(293.15+(x['de']-h['er']*x['dr'])/(2*h['cv']), x['temp_mid'])
                dt = (x['de']-x['er_t']*x['dr'])/x['cv']
                self.assertEqual(x['dtemp'], dt)
                self.assertEqual(x['pr_t']*x['dr']+x['pt']*dt, x['pressure'])

    def test_exact_rounding_tie(self):
        ambient = F(self.controls['heos']['rho'])
        for k in (62, 66):
            row = self.rows[k]
            lo, hi = row['packed_rho_mid'], row['direct_rho_mid']
            self.assertEqual(hi-lo, ulp(lo))
            for name, share in [('direct', F(2193, 4096)), ('packed', F(1, 2))]:
                x = ambient+F(row[name+'_dr'])/2
                self.assertEqual((x-F(lo))/F(hi-lo), share)
                self.assertEqual(float(x), row[name+'_rho_mid'])
            self.assertEqual(row['direct_temp_mid'], row['packed_temp_mid'])

    def test_individual_swaps_in_both_orders(self):
        for k in (62, 66):
            row = self.rows[k]
            cases = self.controls['exchanges'][str(k)]
            density, energy = cases['density_only'], cases['energy_only']
            for key in ('rho_mid', 'temp_mid', 'pr_t', 'pt', 'er_t', 'cv'):
                self.assertEqual(density[key], row['packed_'+key])
                self.assertEqual(energy[key], row['direct_'+key])
            for intermediate in (density, energy):
                dr, de = intermediate['dr'], intermediate['de']
                dt = (de-intermediate['er_t']*dr)/intermediate['cv']
                self.assertEqual(intermediate['pressure'], intermediate['pr_t']*dr+intermediate['pt']*dt)
            self.assertEqual(density['pressure']-row['direct_pressure'],
                             row['packed_pressure']-energy['pressure'])
            self.assertGreater(abs(density['pressure']-row['direct_pressure']), 1.e-5)
            self.assertLess(abs(energy['pressure']-row['direct_pressure']), 1.e-9)

    def test_signed_budgets_and_final_roundoff(self):
        for row in self.rows:
            parts = ('density', 'energy', 'smooth', 'location', 'evaluation', 'arithmetic')
            for keys in (parts, [k for k in row if k.startswith('swap_')]):
                self.assertLess(abs(fsum(row[k] for k in keys)-row['change']), 1.e-18)
            errors = []
            for prefix in ('direct_', 'packed_'):
                dr, de, pr, pt, er, cv, p = (F(row[prefix+k]) for k in
                                              ('dr', 'de', 'pr_t', 'pt', 'er_t', 'cv', 'pressure'))
                errors.append(p-((pr-pt*er/cv)*dr+pt*de/cv))
            self.assertEqual(float(errors[1]-errors[0]), row['arithmetic'])
