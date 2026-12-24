"""Audit R350 against the two release archives without calling its calculation."""
import csv
from itertools import product
import json
import math
from pathlib import Path
import unittest


DATA = Path('docs/physics-first')
FRACTIONS = ('0.25', '0.5', '0.75')
INSIDE = {'core_low', 'gap_high', 'tilt_low'}


def read(path):
    with (DATA/path).open() as stream:
        return list(csv.DictReader(stream))


def indexed(file, *keys):
    result = {}
    for row in read('r350/'+file+'.csv'):
        key = tuple(row[k] for k in keys)
        if key in result:
            raise ValueError(key)
        result[key] = row
    return result


def sign(value, error):
    if abs(value) <= 4*error:
        return 'unresolved'
    return 'positive' if value > 0 else 'negative'


class OnsetArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prior = json.loads((DATA/'r349/controls.json').read_text())
        cls.checks = json.loads((DATA/'r350/checks.json').read_text())
        cls.rates = {(r['release'], r['fraction']): r for r in read('r349/rates.csv')
                     if r['case'] == 'pair'}
        cls.shapes = [k for k, v in cls.prior['geometry'].items() if v['gamma'] == .0036]
        cls.zeros = indexed('zeros', 'geometry', 'target')
        cls.compared = indexed('comparison', 'geometry', 'fraction')
        cls.samples = indexed('samples', 'release', 'fraction')

    def test_coverage(self):
        self.assertEqual(len(self.shapes), 7)
        self.assertEqual(set(self.checks), set(self.prior['geometry']))
        self.assertEqual(set(self.zeros), set(product(self.shapes, (*FRACTIONS, 'peak'))))
        self.assertEqual(set(self.compared), set(product(self.shapes, FRACTIONS)))
        self.assertEqual(set(self.samples), set(product(self.checks, FRACTIONS)))

    def test_peak_derivatives_and_charges(self):
        for name, check in self.checks.items():
            old = self.prior['peaks'][name]['pair']
            coarse, middle, fine = check['sources']
            self.assertEqual([coarse['count'], middle['count'], fine['count']], [128, 256, 512])
            self.assertEqual(check['divisors'], [32, 64, 128])
            for source, rate in zip(check['sources'], old['source_peak_s'], strict=True):
                self.assertLess(math.dist(source['offset_a'], old['offset_a']), 1e-6)
                self.assertLess(abs(sum(source['terms_s'])-rate), 1e-6)
                self.assertGreater(source['w_s'], 0)
            self.assertLess(math.dist(check['original_offset_a'], fine['offset_a']), 1e-6)
            terms = fine['terms_s']
            charges = check['charges_s']
            for j, value in enumerate(terms):
                expected = dict(floor=1e-6, source=abs(value-middle['terms_s'][j]),
                                position=abs(value-check['original_position_s'][j]),
                                preparation=abs(sum(terms)-old['saved_peak_s']),
                                r349=abs(sum(terms)-old['rates_s'][1]))
                for order, key in [(2, 'second_s'), (4, 'fourth_s')]:
                    estimates = [pair[j] for pair in check[key]]
                    self.assertLess(max(abs(x-value) for x in estimates), .02)
                    expected[f'fd{order}'] = abs(estimates[2]-value)
                    expected[f'step{order}'] = abs(estimates[2]-estimates[1])
                self.assertEqual(expected, {k: v[j] for k, v in charges.items()})
                if name in self.shapes:
                    row = self.zeros[name, 'peak']
                    column = ('flow', 'viscous')[j]
                    self.assertEqual(float(row[column]), value)
                    self.assertAlmostEqual(float(row[column+'_error']), math.fsum(expected.values()), places=17)
            self.assertGreaterEqual(sum(map(sum, charges.values())), old['error_s'])

    def test_area_coefficients_match_split_errors(self):
        for key in self.compared:
            row, prior = self.zeros[key], self.rates[key]
            for k in ('flow', 'viscous'):
                self.assertEqual(float(row[k]), float(prior[k+'_mm2_s']))
                self.assertEqual(float(row[k+'_error']), float(prior['error_'+k+'_mm2_s']))

    def test_all_extreme_ratios_and_zero_closure(self):
        for (name, target), row in self.zeros.items():
            flow, visc, ef, ev = [float(row[k]) for k in ('flow', 'viscous', 'flow_error', 'viscous_error')]
            self.assertEqual(float(row['reference']), 3600.)
            self.assertGreater(flow if target == 'peak' else -flow, 4*ef)
            self.assertGreater(-visc if target == 'peak' else visc, 4*ev)
            roots = [-3600*v/f for v, f in product((visc-ev, visc+ev), (flow-ef, flow+ef))]
            z = float(row['value'])
            self.assertAlmostEqual(z*flow/3600+visc, 0., places=12)
            self.assertEqual(min(roots), float(row['lower']))
            self.assertEqual(max(roots), float(row['upper']))
            self.assertEqual(max(abs(x-z) for x in roots), float(row['error']))
            self.assertLess(float(row['error']), .50)

    def test_all_original_signed_rates(self):
        for (name, fraction), row in self.samples.items():
            shape = 'nominal' if name.startswith('gamma_') else name
            self.assertEqual(row['geometry'], shape)
            gamma = self.prior['geometry'][name]['gamma']*1e6
            self.assertEqual(float(row['gamma']), gamma)
            old = self.prior['peaks'][name]['pair']
            area = self.rates[name, fraction]
            for kind, target, saved, decision in [
                ('area', fraction, float(area['area_rate_mm2_s']), area['sign_area_rate_mm2_s']),
                ('peak', 'peak', old['rates_s'][1], old['sign'])
            ]:
                z = self.zeros[shape, target]
                self.assertEqual(float(row[kind+'_saved']), saved)
                k = gamma/3600
                v = float(z['flow'])*k+float(z['viscous'])
                error = float(z['flow_error'])*k+float(z['viscous_error'])
                self.assertEqual(float(row[kind+'_value']), v)
                self.assertEqual(float(row[kind+'_error']), error)
                self.assertEqual(row[kind+'_sign'], sign(v, error))
                self.assertEqual(sign(v, error), decision)
                self.assertLess(abs(v-saved), 1e-12)
                for term in ('flow', 'viscous'):
                    self.assertLess(abs(float(row[f'{kind}_{term}_delta'])), 1e-12)
                delta = float(row[kind+'_zero'])-float(z['value'])
                self.assertLess(abs(delta), float(z['error'])+float(row[kind+'_zero_error']))

    def test_order_and_clipping(self):
        for (name, f), row in self.compared.items():
            p, a = self.zeros[name, 'peak'], self.zeros[name, f]
            delta = float(p['value'])-float(a['value'])
            error = float(p['error'])+float(a['error'])
            self.assertEqual(float(row['separation']), delta)
            self.assertEqual(float(row['separation_error']), error)
            self.assertEqual(row['order'], sign(delta, error))
            self.assertGreater(delta, 4*error)
            for kind, z in [('area', a), ('peak', p)]:
                self.assertEqual(row[kind], z['value'])
                self.assertEqual(row[kind+'_error'], z['error'])
                for edge, value in [('low', 3240), ('high', 3960)]:
                    distance = float(z['value'])-value
                    key = kind+'_minus_'+edge
                    self.assertEqual(float(row[key]), distance)
                    self.assertEqual(row[key+'_sign'], sign(distance, float(z['error'])))
                    self.assertGreater(abs(distance), 4*float(z['error']))
            start, end = max(float(a['value']), 3240), min(float(p['value']), 3960)
            self.assertEqual(float(row['clipped_width']), end-start)
            self.assertEqual(float(row['clipped_error']), error if name in INSIDE else float(p['error']))
            self.assertGreater(abs(end-start), 4*float(row['clipped_error']))
            if name in INSIDE:
                self.assertEqual(row['intersection'], 'overlap')
                self.assertEqual((float(row['start']), float(row['end'])), (start, end))
                self.assertEqual((start, end), (float(a['value']), float(p['value'])))
            else:
                self.assertLess(end, start)
                self.assertEqual(row['intersection'], 'empty')
                self.assertEqual(row['start']+row['end']+row['midpoint']+row['midpoint_sign'], '')

    def test_midpoint_margins_and_rate_envelopes(self):
        for name, f in product(INSIDE, FRACTIONS):
            row = self.compared[name, f]
            m = (float(row['start'])+float(row['end']))/2
            em = float(row['clipped_error'])/2
            self.assertEqual((m, em), (float(row['midpoint']), float(row['midpoint_error'])))
            self.assertEqual(row['midpoint_sign'], 'negative')
            for kind, target, unit in [('peak', 'peak', 's'), ('area', f, 'mm2_s')]:
                z = self.zeros[name, target]
                margin = m-float(z['value'])
                error = em+float(z['error'])
                self.assertEqual(margin, float(row[kind+'_margin']))
                self.assertEqual(error, float(row[kind+'_margin_error']))
                self.assertGreater(abs(margin), 4*error)
                flow, visc, ef, ev = [float(z[k]) for k in ('flow', 'viscous', 'flow_error', 'viscous_error')]
                corners = [x*u/3600+v for x, u, v in product((m-em, m+em), (flow-ef, flow+ef),
                                                             (visc-ev, visc+ev))]
                rate, charge = [float(row[f'{kind}_{k}_{unit}']) for k in ('rate', 'error')]
                self.assertAlmostEqual(rate, m*flow/3600+visc, places=12)
                self.assertAlmostEqual(charge, max(abs(x-rate) for x in corners), places=12)
                self.assertLess(rate, -4*charge)

    def test_published_tables(self):
        lines = (DATA/'RING_ONSET.md').read_text().splitlines()
        rows = [[x.strip() for x in line.strip('|').split('|')] for line in lines
                if line.startswith('| ') and not line.startswith('| Geometry')]
        labels = ['Nominal', 'Core 1.8 mm', 'Core 2.2 mm', 'Gap 7 mm', 'Gap 9 mm', 'Tilt 25°', 'Tilt 35°']
        expected, examples = [], []
        for name, label in zip(self.shapes, labels, strict=True):
            row = self.compared[name, '0.5']
            values = [float(self.zeros[name, k]['value']) for k in (*FRACTIONS, 'peak')]
            values.append(float(row['separation']))
            expected.append([label, *(f'{v:,.1f}' for v in values), 'Inside' if name in INSIDE else 'Below'])
            self.assertLess(float(row['separation_error']), .52)
            if name in INSIDE:
                rates = [float(row[k]) for k in ('area_rate_mm2_s', 'peak_rate_s')]
                examples.append([label, f"{float(row['midpoint']):,.1f}",
                                 *(f'{v:.5f}'.replace('-', '−') for v in rates)])
                self.assertLess(float(row['area_error_mm2_s']), .00065)
                self.assertLess(float(row['peak_error_s']), .00025)
        self.assertEqual(rows, expected+examples)
