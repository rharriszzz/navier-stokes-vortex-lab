"""Independently reconstruct the fixed phase table and its numerical decisions."""
import math
import operator
from itertools import product
import unittest

from tests.test_ring_grid_archive import (AXES, BASE, FLOORS, GAPS, ORIGINS, SIDES, SamplingChecks,
                                          bounds, classification, combine, key, read, times)


class PhaseArchive(SamplingChecks, unittest.TestCase):
    study = 'r356'

    def test_inventory(self):
        self.assertEqual(tuple(map(len, (self.c, self.r, self.b, self.u))), (192, 384, 8448, 3072))
        settings = ['fine']+[f'{k}_{n}' for k, levels in AXES.items() for n in levels]
        phases = [i/8 for i in range(8)]
        axes = (GAPS, [.5], phases, phases)
        self.assertEqual(set(map(key, self.c)), set(product(*axes)))
        self.assertEqual(set(self.rims), set(product(*axes, SIDES)))
        self.assertEqual(set(self.budgets), set(product(*axes, SIDES, ORIGINS, settings)))
        self.assertEqual({(*key(r), r['side'], r['origin'], r['term']) for r in self.u},
                         set(product(*axes, SIDES, ORIGINS, FLOORS)))

    def test_earlier_rows_and_controls(self):
        compare = {key(r): r for r in read(BASE/'r355/comparison.csv') if float(r['h_mm']) == .5}
        rims = {(*key(r), r['side']): r for r in read(BASE/'r355/rims.csv') if float(r['h_mm']) == .5}
        for rows, old in ((self.c, compare), (self.r, rims)):
            for row in rows:
                k = key(row)+(row['side'],) if 'side' in row else key(row)
                if row['subset'] == 'repeat':
                    reference = old.pop(k)
                    for name, x in reference.items():
                        self.assertEqual(row[name], x)
                else:
                    self.assertEqual(row['subset'], 'added')
                    self.assertTrue(any(v not in (0., .5) for v in k[2:4]))
            self.assertFalse(old)
        for k, n in [('repeat_estimates', 12), ('repeat_rims', 24), ('reindex', 24), ('cache', 12)]:
            self.assertEqual(len(self.controls[k]), n)
        self.assertLess(max(r['velocity_mm_s'] for r in self.controls['reindex']), 1e-9)
        self.assertEqual(max(r['angle_rad'] for r in self.controls['cache']), 0.)

    def test_four_term_bounds(self):
        table = {key(r): bounds(r, 'estimate') for r in self.c}
        for row in self.c:
            gap, h, x, z = key(row)
            a = combine(table[gap, h, x, z], table[gap, h, x, 0.])
            b = combine(table[gap, h, 0., z], table[gap, h, 0., 0.])
            mixed = combine(a, b)
            pct = combine(times((100.,)*3, mixed), bounds(row, 'effect'), operator.truediv)
            for name, triple in (('interaction', mixed), ('interaction_pct', pct)):
                self.assertEqual(bounds(row, name), triple)
                error = max(triple[0]-triple[1], triple[2]-triple[0])
                self.assertEqual(float(row['error_'+name]), error)
                self.assertEqual(row['sign_'+name], classification(triple[0], error))
                self.assertEqual(row['sign_'+name], 'unresolved')
            self.assertLess(max(map(abs, pct)), .00545)

    def test_phase_report(self):
        report = (BASE/'RING_PHASE.md').read_text()
        for gap, label in enumerate(GAPS, 7):
            c = [r for r in self.c if r['release'] == label]
            self.assertEqual(sum(r['decision'] == 'pass' for r in c), 64)
            vals = [float(r['pct']) for r in c]
            old = [float(r['pct']) for r in c if r['subset'] == 'repeat']
            self.assertEqual((min(vals), max(vals)), (min(old), max(old)))
            self.assertEqual(len(old), 4)
            worst = math.ceil(max(float(r['high_abs_pct']) for r in c)*1e4)/1e4
            line = f'| {gap} mm | {min(vals):+.4f}% | {max(vals):+.4f}% | {worst:.4f}% | 4/4 | 60/60 |'
            self.assertIn(line.replace('-', '−'), report)
