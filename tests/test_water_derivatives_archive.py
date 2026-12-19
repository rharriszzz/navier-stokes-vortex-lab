"""Reconstruct the R331 evidence from the two signed archives, without HEOS."""
import csv
from fractions import Fraction as F
import json
from math import fsum, isfinite, ulp
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'
ROUTES = ('direct_', 'packed_')
COLUMNS = ('pr_t', 'pt', 'er_t', 'cv')


def load(name):
    base = ROOT/name
    with (base/'phases.csv').open() as stream:
        rows = [{key: float(v) for key, v in row.items()} for row in csv.DictReader(stream)]
    return rows, json.loads((base/'controls.json').read_text())


def exact_pressure(dr, de, values):
    pr, pt, er, cv = values
    return (pr-pt*er/cv)*dr+(pt/cv)*de


class ArchiveTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.production = load('r330')
        cls.rows, cls.control = load('r331')

    def test_failure_is_preserved_and_new_limits_are_strict(self):
        self.assertEqual(self.control['limit_Pa'], 1.e-5)
        self.assertEqual(self.control['original_violations'], [62, 66])
        self.assertTrue(self.control['passed'])
        self.assertEqual([r['phase'] for r in self.rows], list(range(128)))
        bad = []
        for k, (old, row) in enumerate(zip(self.old, self.rows, strict=True)):
            self.assertTrue(all(map(isfinite, row.values())))
            self.assertEqual(old['change'], row['original_change'])
            if abs(old['change']) >= 1.e-5:
                bad.append(k)
                self.assertEqual(old['change'], -1.2390082702040672e-05)
            self.assertEqual(row['change'], row['packed_pressure']-row['direct_pressure'])
            self.assertLess(abs(row['change']), 1.e-5)
            for key in row.keys()-{'phase', 'direct_raw_error', 'packed_raw_error'}:
                self.assertEqual(row[key], self.rows[-k][key])
            self.assertEqual(row['unrounded'], old['unrounded'])
            for name in ROUTES:
                p = row[name+'pressure']
                self.assertEqual(row[name+'decimal'], old[name+'decimal'])
                for error, ref in [('error', name+'decimal'), ('raw_error', 'unrounded')]:
                    self.assertLess(abs(row[name+error]), 1.e-5)
                    self.assertLessEqual(abs(p-old[ref]-row[name+error]), ulp(old[ref]))
        self.assertEqual(bad, [62, 66])

    def test_raw_residuals_retain_decimal_asymmetry(self):
        control = self.control['reflection']
        self.assertLess(control['decimal_gap_Pa'], 1.e-18)
        for name in ('direct', 'packed'):
            key = name+'_raw_error'
            values = [r[key] for r in self.rows]
            affected = [k for k, v in enumerate(values) if v != values[-k]]
            self.assertEqual(affected, control['different_raw_errors'][name])
            for k in affected:
                self.assertLessEqual(abs(values[k]-values[-k]),
                                     control['decimal_gap_Pa']+ulp(values[k]))

    def test_rational_contraction_and_roundoff(self):
        for old, row in zip(self.old, self.rows, strict=True):
            for name in ROUTES:
                dr, de = old[name+'dr'], old[name+'de']
                pr, pt, er, cv = values = [row[name+k] for k in COLUMNS]
                dt = (de-er*dr)/cv
                p = pr*dr+pt*dt
                self.assertEqual((dt, p), (row[name+'dtemp'], row[name+'pressure']))
                q = exact_pressure(F(dr), F(de), list(map(F, values)))
                self.assertEqual(float(F(p)-q), row[name+'arithmetic'])
                # Recover four analytic values from the signed rounding errors.
                series = [F(row[name+k])-F(row[name+k+'_error']) for k in COLUMNS]
                effect = q-exact_pressure(F(dr), F(de), series)
                self.assertLess(abs(float(effect)-row[name+'coefficients']), 1.e-18)
                parts = ('location', 'series', 'coefficients', 'arithmetic')
                self.assertLess(abs(fsum(row[name+s] for s in parts)-row[name+'error']), 1.e-18)

    def test_derivative_errors_and_repeated_coordinates(self):
        seen = {}
        for old, row in zip(self.old, self.rows, strict=True):
            for name in ROUTES:
                key = old[name+'rho_mid'], old[name+'temp_mid']
                binary = tuple(row[name+k] for k in COLUMNS)
                self.assertEqual(seen.setdefault(key, binary), binary)
                for col in COLUMNS:
                    k = name+col
                    self.assertLessEqual(abs(row[k+'_error']), ulp(row[k])/2)
                    difference = row[k+'_original_error']-row[k+'_error']
                    self.assertLessEqual(abs((old[k]-row[k])-difference), 2*ulp(difference))
        self.assertEqual(len(seen)+2, self.control['locations_including_ambient'])

    def test_extrema_and_all_ties(self):
        for group in ('worst_Pa', 'derivative_peaks'):
            for key, data in self.control[group].items():
                peak = max(abs(r[key]) for r in self.rows)
                phases = [k for k, r in enumerate(self.rows) if abs(r[key]) == peak]
                self.assertEqual(data['phases'], phases)
                self.assertEqual(data['signed'], [self.rows[k][key] for k in phases])

    def test_both_single_input_changes(self):
        for k in (62, 66):
            a, b = (self.rows[k][n+'pressure'] for n in ROUTES)
            for key, name in [('density_only', 'packed_'), ('energy_only', 'direct_')]:
                case = self.control['exchanges'][str(k)][key]
                tr = self.production['exchanges'][str(k)][key]
                pr, pt, er, cv = [self.rows[k][name+c] for c in COLUMNS]
                dt = (tr['de']-er*tr['dr'])/cv
                p = pr*tr['dr']+pt*dt
                self.assertEqual(p, case['reading']['pressure'])
                self.assertEqual((p-a, b-p), (case['first_Pa'], case['second_Pa']))
                self.assertEqual(case['first_Pa']+case['second_Pa'], b-a)
