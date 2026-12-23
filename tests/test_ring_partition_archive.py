"""Audit the R346 map, rates and decisions without replaying the measurement."""
import json
import math
import unittest

import numpy as np

from physics_first.ring_partition import FLOORS, L, SCALE, T_ERR, W_ERR
from physics_first.ring_partition_check import AXES, RESOLUTIONS, inputs
from physics_first.ring_radius_check import EVIDENCE, read


def index(name, *extra):
    result = {}
    rows = read('r346/'+name+'.csv')
    for r in rows:
        key = (float(r.pop('gap_mm')), r.pop('case'), float(r.pop('fraction')),
               *(r.pop(k) for k in extra))
        result[key] = {k: v if k.startswith('sign_') else float(v) for k, v in r.items() if v}
    assert len(rows) == len(result)
    return result


class PartitionArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved, cls.rates = inputs()
        cls.budget = index('budgets', 'origin', 'resolution')
        cls.errors = index('uncertainty', 'origin', 'quantity')
        cls.shares = index('shares')
        cls.checks = index('checks', 'origin')
        cls.controls = json.loads((EVIDENCE/'r346/controls.json').read_text())
        rows = json.loads((EVIDENCE/'r346/curves.json').read_text())
        cls.curves = {(r['gap_mm'], r['case'], r['fraction'], r['origin'], r['curve']):
                      np.array(r['xy_mm']) for r in rows}

    def test_all_partitions_and_matching_levels(self):
        self.assertEqual(len(self.budget), 24*len(RESOLUTIONS))
        for (*tag, label), b in self.budget.items():
            name = 'fine' if label.startswith('degree') else label
            prior = self.saved[*tag, name]
            self.assertEqual(b['level'], prior['level'])
            self.assertLess(b['loss'], 0)
            self.assertGreater(b['gain'], 0)
            for key, suffix in [('area', '_area'), ('flux', '_flux'), ('tendency', '')]:
                self.assertAlmostEqual(b[key], b['gain'+suffix]+b['loss'+suffix], places=8)
                has_check = label == 'fine' or label.startswith('divisor')
                self.assertEqual('green_'+key in b, has_check)
                if has_check:
                    self.assertAlmostEqual(b['green_'+key],
                                           b['green_gain'+suffix]+b['green_loss'+suffix], places=8)
            if label == 'fine':
                self.assertAlmostEqual(b['flux'], tag[2]*3600, places=6)
                self.assertAlmostEqual(b['gain']+b['loss']+b['weight'], prior['flux_rate'], places=6)
                self.assertAlmostEqual(b['area_rate'], prior['area_rate'], places=7)
                self.assertAlmostEqual(b['mean'], prior['interior_mean'], places=8)
                for key, floor in FLOORS.items():
                    if 'green_'+key in b:
                        self.assertLess(abs(b['green_'+key]-b[key]), floor)

    def test_geometry_and_map(self):
        self.assertEqual((len(self.checks), len(self.curves)), (24, 48))
        for tag, checks in self.checks.items():
            for key, limit in dict(contact=1e-5, drift=1e-7, level=1e-10, zero=T_ERR,
                                   w=W_ERR, t=T_ERR, fd_w=W_ERR, fd_t=T_ERR).items():
                self.assertLess(checks[key], limit)
            line, rim = (self.curves[*tag, name] for name in ('zero', 'rim'))
            self.assertEqual((len(line), len(rim)), (129, 256))
            self.assertTrue(np.all(np.diff(line[:, 0]) > 0))
            peak = self.budget[*tag[:3], 'peak', 'fine']
            pos = 2*peak['center_x'], 2*peak['center_y']
            offset = pos[1]-np.interp(pos[0], *line.T)
            self.assertGreater(offset*self.saved[*tag, 'fine']['peak_rate'], 0)
            # Each contact lies on the recorded rim up to the arc sampling error.
            center = np.array([self.budget[*tag, 'fine']['center_'+k] for k in ('x', 'y')])*2
            phi = np.arctan2(*(line[[0, -1]]-center).T[::-1])
            radius = np.linalg.norm(rim-center, axis=1)
            estimate = np.interp(phi, np.arange(256)*np.pi/128, radius, period=2*np.pi)
            np.testing.assert_allclose(estimate, np.linalg.norm(line[[0, -1]]-center, axis=1),
                                       rtol=0, atol=1e-5)

    def test_band_bounds(self):
        self.assertEqual(len(self.controls['fields']), 4)
        self.assertEqual(len(self.controls['isolated']), 3)
        for field in self.controls['fields']:
            for k in ('bounds', 'independent_bounds'):
                self.assertGreater(field[k]['slope'], 0)
                self.assertGreater(field[k]['transverse'], 0)
            dt = T_ERR+field['drift']+sum(v[1] for v in field['changes'].values())
            self.assertAlmostEqual(field['sensitivity'][1], dt)
            self.assertAlmostEqual(field['sign'], SCALE*4*L*dt/field['bounds']['slope'])
            self.assertGreater(field['boundary'], 0.)
            for tag, e in self.errors.items():
                if tag[:2] != (field['gap_mm'], field['case']):
                    continue
                if tag[-1] in ('gain_area', 'loss_area'):
                    self.assertEqual(e['band'], field['sign'])
                    self.assertEqual(e['rim'], field['boundary'])
                if tag[-1] in ('gain_flux', 'loss_flux'):
                    self.assertGreater(e['band'], field['sign']*field['bounds']['max_w'])

    def test_every_uncertainty(self):
        self.assertEqual(len(self.errors), 24*len(FLOORS))
        for (*tag, origin, key), e in self.errors.items():
            row = self.budget[*tag, origin, 'fine']
            other = self.errors[*tag, 'line' if origin == 'peak' else 'peak', key]
            self.assertEqual(e['floor'], FLOORS[key])
            for axis, (_, n) in AXES.items():
                mid = self.budget[*tag, origin, f'{axis}_{n}']
                col = 'green_'+key if axis == 'divisor' and 'green_'+key in mid else key
                self.assertEqual(e[axis], abs(row[col]-mid[col]))
            self.assertEqual(e['archive'], abs(row.get('saved_'+key, 0)))
            self.assertEqual(e['green'], abs(row[key]-row.get('green_'+key, row[key])))
            subtotal = math.fsum(e[k] for k in ('floor', 'archive', 'green', *AXES))
            self.assertEqual(e['subtotal'], subtotal)
            total = max(subtotal, other['subtotal'])+e['shift']+e['rim']+e['band']+e['integrand']
            self.assertAlmostEqual(e['total'], total, places=14)
            self.assertEqual(self.shares[tuple(tag)]['error_'+key], e['total'])

    def test_majorities_and_matching(self):
        self.assertEqual(len(self.shares), 18)
        for (gap, case, f), row in self.shares.items():
            for name, decision in row.items():
                if name.startswith('sign_'):
                    key = name[5:]
                    value, error = row[key], row['error_'+key]
                    expected = 'unresolved' if abs(value) <= 4*error else (
                        'positive' if value > 0 else 'negative')
                    self.assertEqual(decision, expected)
                    if case == 'difference':
                        p, i = (self.shares[gap, c, f] for c in ('pair', 'isolated'))
                        self.assertEqual(value, p[key]-i[key])
                        self.assertEqual(error, p['error_'+key]+i['error_'+key])
            for key in ('area', 'flux'):
                if case == 'difference':
                    self.assertEqual(row['sign_'+key+'_share'], 'positive')
                    continue
                share = row['gain_'+key]/row[key]
                error = ((row['error_gain_'+key]+share*row['error_'+key]) /
                         (row[key]-row['error_'+key]))
                self.assertEqual(row[key+'_share'], share)
                self.assertEqual(row[key+'_vs_half'], share-.5)
                self.assertEqual(row['error_'+key+'_vs_half'], error)
                self.assertEqual(row['sign_'+key+'_vs_half'],
                                 'positive' if case == 'pair' else 'negative')
            if case != 'difference':
                self.assertAlmostEqual(row['parcel'], (row['gain']+row['loss'])/row['flux'])
                self.assertAlmostEqual(row['reweight'],
                                       row['weight']/row['flux']-row['area_rate']/row['area'])
                self.assertAlmostEqual(row['marked'], float(self.rates[gap, case, f]['marked']))
                self.assertEqual(row['sign_mean_residual'], 'unresolved')
