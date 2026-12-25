"""Rebuild the R378 reductions with the standard library and exact binary fractions."""
from collections import Counter
import csv
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from math import comb, inf, nextafter, pi
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT/'docs/physics-first'
EVIDENCE = DOCS/'r378'
LABELS = ('core_low', 'tilt_low', 'tilt_high')
SIDES = ('facing', 'far')
ORIGINS = ('peak', 'line')
AXES = ('x', 'z')
SITES = ('aligned', 'z_half', 'x_half', 'both_half')
LEVELS = (0., .25, .5, 1.)
N = 32768
TURN = F(nextafter(2*pi, inf))
FLOOR = 2e-5
TERMS = ('rate_change', 'value_shift', 'value_change', 'rate_shift', 'mixed')
MID = dict(source=256, radial=12, angular=64, digits=9, order=28)


@lru_cache(None)
def table(name, study=378):
    with (DOCS/f'r{study}'/(name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def select(name, study=378, **keys):
    return [r for r in table(name, study) if all(r[k] == str(v) for k, v in keys.items())]


def one(*args, **kwargs):
    row, = select(*args, **kwargs)
    return row


def num(row, key):
    return F(float(row[key]))


def triple(row, key):
    return tuple(num(row, p+key) for p in ('', 'low_', 'high_'))


def rounded(x):
    return nextafter(float(x), inf) if x else 0.


def enclose(m, lo, hi):
    return (F(float(m)), F(nextafter(float(lo), -inf)), F(nextafter(float(hi), inf)))


def around(x, error):
    return enclose(x, x-error, x+error)


def combine(*terms, minus=()):
    def add(i, j):
        return sum(t[i] for t in terms)-sum(t[j] for t in minus)
    return enclose(add(0, 0), add(1, 2), add(2, 1))


def multiply(a, b):
    corners = [u*v for u, v in product(a[1:], b[1:])]
    return enclose(a[0]*b[0], min(corners), max(corners))


def maximum(rows, field):
    return max(num(r, field) for r in rows)


class Provenance(unittest.TestCase):
    def test_frozen_plan_and_inputs(self):
        lines = (EVIDENCE/'inputs.sha256').read_text().splitlines()
        self.assertEqual(len(lines), 214)
        self.assertEqual(len({s.split()[1] for s in lines}), 214)
        self.assertEqual(sha256((EVIDENCE/'inputs.sha256').read_bytes()).hexdigest(),
                         'd8089551039ad6a9144885ca2d29af6929c1dcce6002014e0ab0742be4f58e35')
        for line in lines:
            digest, path = line.split()
            self.assertEqual(sha256((ROOT/path).read_bytes()).hexdigest(), digest, path)

    def test_three_release_inventory(self):
        counts = dict(recovery=23, geometry=4, lengths=24, remainder=128, refinements=52,
                      sensitivity=4, charges=8, mode_charges=480, probes=120, budgets=128,
                      uncertainty=8, reconstruction=64, integrals=16, centered=16, signed=32,
                      residual_limits=1, sectors=128, ranges=2, slopes=1, checks=40,
                      comparison=5, conditions=4, transfer=1, changes=1)
        self.assertEqual({p.stem for p in EVIDENCE.glob('*.csv')}, set(counts)|{'summary'})
        for name, count in counts.items():
            rows = table(name)
            self.assertEqual(Counter(r['release'] for r in rows), dict.fromkeys(LABELS, count))
            self.assertTrue(all(r.get('index', '2') == '2' and None not in r.values() for r in rows))
            self.assertFalse({x.lower() for r in rows for x in r.values()} & {'nan', 'inf', '-inf'})

    def test_recreated_previous_files_by_release(self):
        previous = json.loads((DOCS/'r377/controls.json').read_text())
        for label in LABELS:
            data = select('recovery', release=label)
            self.assertEqual(len(set(r['table'] for r in data)), 23)
            self.assertEqual(sum(int(r['rows']) for r in data), 711)
            for r in data:
                if r['table'] == 'controls.json':
                    value = json.dumps(previous[label], indent=2)+'\n'
                else:
                    rows = select(r['table'], 377, release=label)
                    self.assertEqual(len(rows), int(r['rows']))
                    stream = StringIO()
                    w = csv.DictWriter(stream, rows[0], lineterminator='\n')
                    w.writeheader()
                    w.writerows(rows)
                    value = stream.getvalue()
                self.assertEqual(sha256(value.encode()).hexdigest(), r['sha256'])

    def test_manufactured_and_zero_width_controls(self):
        previous = json.loads((DOCS/'r377/controls.json').read_text())
        data = json.loads((EVIDENCE/'controls.json').read_text())
        for k in ('disk', 'axes', 'modes', 'affine'):
            self.assertEqual(data[k], previous[k])
        self.assertEqual(data['reproduced'], {'r373/coefficients': 1088, 'r373/modes': 2112,
            'r373/weights': 272, 'r374/differences': 2112, 'r374/fixture': 6, 'r374/integration': 36})
        self.assertEqual(data['original_raw_outside'], [0, 1])
        for r in table('fixture', 374):
            self.assertLess(max(abs(F(r[k])) for k in ('residual', 'mixed'))+F(r['allowance']),
                            F(r['radius']))
        for r in table('integration', 374):
            self.assertLess(abs(F(r['mixed'])), F(r['radius']))

    def test_nine_decisions_preserve_six_and_all_readings(self):
        previous = table('summary', 377)
        self.assertEqual(len(previous), 9)
        self.assertEqual(sum(int(r['passes']) for r in previous), 47)
        for r, old in zip(table('summary'), previous, strict=True):
            label = old['release']
            if label not in LABELS:
                self.assertEqual(r, old)
            else:
                self.assertEqual((old['enclosure'], r['source']), ('inconclusive', 'r378'))
                allowed = {'source', 'low_all', 'high_all', 'worst', 'slack', 'enclosure'}
                self.assertTrue(all(r[k] == v for k, v in old.items() if k not in allowed))
                update = one('changes', release=label)
                for key in ('low', 'high'):
                    self.assertEqual(update['new_'+key], r[key+'_all'])
                    self.assertEqual(update['old_'+key], old[key+'_all'])
                self.assertLess(float(old['low_all']), float(r['low_all']))
                self.assertGreater(float(old['high_all']), float(r['high_all']))
            self.assertEqual((r['enclosure'], r['misses'], r['unresolved']), ('sufficient', '0', '0'))
            self.assertEqual(float(r['worst']), max(-float(r['low_all']), float(r['high_all'])))
            self.assertTrue(0 < float(r['slack']) and float(r['worst']) < 1)
        worst = max(table('summary'), key=lambda r: float(r['worst']))
        self.assertEqual(worst['release'], 'gap_high')


class Residuals(unittest.TestCase):
    def test_all_fine_center_guards_and_terms(self):
        for r in table('remainder'):
            keys = {k: r[k] for k in ('release', 'origin', 'side', 'true_index')}
            old = one('controls', 377, **keys)
            for k, prior in [('center', 'center'), ('center_guard', 'center_guard'),
                             ('mixed', 'product'), ('previous', 'radius')]:
                self.assertEqual(r[k], old[prior])
            fields = [num(r, k) for k in TERMS]
            self.assertTrue(all(v >= 0 for v in fields))
            self.assertEqual(sum(fields[:-1]) == 0, r['true_index'] == '0')
            radius = sum(fields)+num(r, 'center_guard')
            self.assertLessEqual(num(r, 'original_radius'), num(r, 'rounded_radius'))
            self.assertEqual(num(r, 'radius'), max(num(r, 'rounded_radius'), F(rounded(radius))))
            self.assertLess(num(r, 'lower'), num(r, 'center')-radius)
            self.assertGreater(num(r, 'upper'), num(r, 'center')+radius)

    def test_refinements_and_side_specific_sensitivities(self):
        self.assertEqual(sum(int(r['checks']) for r in table('refinements')), 4992)
        for label, side in product(LABELS, SIDES):
            meta = dict(release=label, side=side)
            scores = select('sensitivity', **meta)
            self.assertEqual(tuple(r['origin'] for r in scores), ORIGINS)
            for r in scores:
                key = dict(**meta, origin=r['origin'])
                old = one('uncertainty', 377, **key)
                self.assertEqual(r['previous'], old['total'])
                self.assertGreaterEqual(float(r['previous']), FLOOR)
                settings = {s['setting']: s for s in select('refinements', **key)}
                self.assertEqual(len(settings), 13)
                for name, s in settings.items():
                    prior = one('refinements', 377, **key, setting=name)
                    for k in ('samples', 'checks', 'order', 'degree'):
                        self.assertEqual(prior[k], s[k])
                    self.assertEqual(int(s['checks']), 32)
                    self.assertEqual(num(s, 'change'), rounded(max(num(s, k) for k in
                                                                   ('before', 'rounded', 'after'))))
                mid = dict(MID, samples=8192)
                for k, n in mid.items():
                    self.assertEqual(r[k], settings[f'{k}_{n}']['change'])
                self.assertEqual(r['independent'], settings['independent']['change'])
                self.assertEqual(num(r, 'subtotal'), rounded(sum(num(r, k)
                                                      for k in (*mid, 'independent'))))
                self.assertEqual(num(r, 'shift'), rounded(max(num(r, k) for k in
                                                              ('before', 'rounded', 'after'))))
                self.assertEqual(num(r, 'total'), rounded(num(r, 'previous')+
                    maximum(scores, 'subtotal')+num(r, 'shift')))
                self.assertLess(float(r['shift']), FLOOR)

    def test_pair_opposite_endpoints_at_common_true_index(self):
        for label in LABELS:
            factor = triple(one('endpoint', 377, release=label), 'scale')
            self.assertLess(factor[2], 0)
            records = select('signed', release=label)
            self.assertEqual([int(r['true_index']) for r in records], list(range(32)))
            for r in records:
                def bound(side, key):
                    meta = dict(release=label, side=side, origin='peak')
                    row = one('remainder', true_index=r['true_index'], **meta)
                    return around(num(row, key), num(one('sensitivity', **meta), 'total'))
                low = combine(bound('facing', 'lower'), minus=(bound('far', 'upper'),))
                high = combine(bound('facing', 'upper'), minus=(bound('far', 'lower'),))
                self.assertEqual(triple(r, 'minimum'), low)
                self.assertEqual(triple(r, 'maximum'), high)
                self.assertEqual(triple(r, 'lower'), multiply(factor, high))
                self.assertEqual(triple(r, 'upper'), multiply(factor, low))
            final = one('residual_limits', release=label)
            for key, op in [('lower', min), ('upper', max)]:
                extrema = tuple(map(op, zip(*(triple(r, key) for r in records), strict=True)))
                self.assertEqual(triple(final, key), extrema)


class PhaseControl(unittest.TestCase):
    def test_turns_seams_and_all_mode_contributions(self):
        modes = {(r['kind'], r['mode']): r for r in select('modes', 373, true_index=0, endpoint=1)}
        for r in table('charges'):
            meta = {k: r[k] for k in ('release', 'side', 'origin')}
            g = one('geometry', **meta)
            self.assertGreater(min(num(g, 'speed'), num(g, 'bend')), 0)
            self.assertEqual(int(g['count']), N)
            self.assertEqual(int(r['contacts']), 2*(1+int(2*(num(g, 'radius')+num(g, 'offset')))))
            self.assertEqual(r['length'], g['length'])
            self.assertGreaterEqual(num(g, 'length'), num(g, 'fast')+num(g, 'turns'))
            self.assertEqual(num(r, 'speed'), rounded(num(g, 'radius')+num(g, 'first')))
            self.assertEqual(num(r, 'acceleration'), rounded(num(g, 'radius')+num(g, 'second')))
            lengths = select('lengths', **meta, axis=r['axis'])
            self.assertEqual([v['trial'] for v in lengths], ['minimum', 'maximum', 'wrap'])
            self.assertTrue(all(0 < num(v, 'measure') <= num(v, 'limit') == num(r, 'length')
                                for v in lengths))
            group = select('mode_charges', **meta, axis=r['axis'])
            self.assertEqual([(v['kind'], int(v['mode'])) for v in group],
                             list(product(('value', 'rate'), range(2, 32))))
            speed, acc = num(r, 'speed'), num(r, 'acceleration')
            for row in group:
                ref = modes[row['kind'], row['mode']]
                u, v, w = (num(row, k) for k in ('size', 'first', 'second'))
                a, b, c, j = (num(ref, k) for k in ('radius', 'slope', 'curvature', 'jump'))
                smooth = TURN*(w*a+2*v*b*speed+u*(c*speed*speed+b*acc))
                self.assertEqual(num(row, 'smooth'), rounded(smooth))
                self.assertEqual(num(row, 'curvature'), rounded(u*c))
                self.assertEqual(num(row, 'jump'), rounded(u*j))
            for k in ('smooth', 'jump', 'curvature'):
                self.assertEqual(num(r, k), rounded(sum(num(v, k) for v in group)))
            contact = num(r, 'jump')*int(r['contacts'])*speed
            self.assertEqual(num(r, 'contact'), rounded(contact))
            self.assertGreaterEqual(num(r, 'trapezoid'), (num(r, 'smooth')+contact)*(TURN/65536)**2/8)
            self.assertGreaterEqual(num(r, 'assignment'), TURN*num(r, 'curvature')/(8*N*N))
            self.assertGreaterEqual(num(r, 'seam'), num(r, 'jump')*num(r, 'length')/(4*N))
            self.assertGreaterEqual(num(r, 'between'), num(r, 'assignment')+num(r, 'seam'))
            self.assertGreaterEqual(num(r, 'total'), sum(num(r, k)
                                    for k in ('trapezoid', 'assignment', 'between')))
            self.assertGreaterEqual(num(r, 'total'), num(r, 'original_total'))

    def test_interpolation_wrap_and_original_strict_limits(self):
        trials = {f'prior_{k}' for k in range(8)}|set(SITES)|{'wrap', 'minimum', 'maximum'}
        for c in table('charges'):
            group = select('probes', **{k: c[k] for k in ('release', 'side', 'origin', 'axis')})
            self.assertEqual({r['trial'] for r in group}, trials)
            for r in group:
                pos = N*num(r, 'phase')
                i, f = divmod(pos, 1)
                self.assertEqual((int(r['left']), num(r, 'weight')), (i % N, f))
                if r['trial'] == 'wrap':
                    self.assertEqual(i, N-1 if c['axis'] == 'x' else 0)
                    self.assertEqual(f, F(1, 2))
                v = float((1-f)*num(r, 'first'))+float(f*num(r, 'second'))
                self.assertEqual(num(r, 'prediction'), v)
                self.assertEqual(num(r, 'split'), abs(v-float(r['expected'])))
                self.assertEqual(r['limit'], c['original_total' if f else 'original_knot'])
                self.assertLess(num(r, 'split'), num(r, 'limit'))
                self.assertLess(max(num(r, k) for k in ('drift', 'period', 'combined')), 1e-8)

    def test_every_numerical_cost_on_each_axis_and_origin(self):
        for r in table('uncertainty'):
            key = {k: r[k] for k in ('release', 'side', 'axis')}
            probes = select('probes', **key, origin=r['origin'])
            settings = {v['setting']: v for v in select('budgets', **key, origin=r['origin'])}
            self.assertEqual(len(settings), 16)
            for name, v in settings.items():
                self.assertEqual(int(v['angles']), int(name[7:]) if name.startswith('angles_') else 65536)
                self.assertEqual(int(v['phases']), int(name[7:]) if name.startswith('phases_') else N)
                self.assertLess(float(v['discarded']), 1e-10)
                self.assertEqual(len(bytes.fromhex(v['digest'])), 32)
            self.assertEqual(float(r['floor']), FLOOR)
            mid = dict(MID, angles=32768, phases=16384)
            for k, n in mid.items():
                self.assertEqual(r[k], settings[f'{k}_{n}']['change'])
            self.assertEqual(r['independent'], settings['independent']['change'])
            checks = ('split', 'alternate', 'gauss', 'drift', 'period', 'combined')
            for k in checks:
                self.assertEqual(num(r, k), maximum(probes, k))
            terms = [num(r, k) for k in ('independent', *mid, *checks)]
            self.assertLess(max(terms), FLOOR)
            self.assertEqual(num(r, 'subtotal'), rounded(sum(terms)+F(FLOOR)))
            pair = select('uncertainty', **key)
            self.assertEqual(len(pair), 2)
            self.assertTrue(all(v['shift'] == r['shift'] for v in pair))
            self.assertLess(num(r, 'shift'), FLOOR)
            self.assertEqual(num(r, 'total'), rounded(maximum(pair, 'subtotal')+num(r, 'shift')))

    def test_shared_knot_extrema_and_reversed_scale(self):
        for r in table('ranges'):
            key = {k: r[k] for k in ('release', 'axis')}
            scale = triple(one('endpoint', 377, release=r['release']), 'scale')
            sectors = select('sectors', **key)
            self.assertEqual(len(sectors), 64)
            for j, s in enumerate(sectors):
                self.assertEqual(N*num(s, 'start'), 512*j)
                self.assertEqual(int(s['count']), 512)
                self.assertLessEqual(num(s, 'minimum'), num(s, 'first'))
                self.assertLessEqual(num(s, 'first'), num(s, 'maximum'))
                for tag in ('min', 'max'):
                    self.assertIn(int(s['arg'+tag]), range(512*j, 512*j+512))
                    value = num(s, 'facing_'+tag)-num(s, 'far_'+tag)
                    self.assertEqual(num(s, tag+'imum'), float(value))
                self.assertEqual(len(bytes.fromhex(s['digest'])), 32)
            for field, source in [('uncertainty', 'uncertainty'), ('charge', 'charges')]:
                pair = select(source, **key, origin='peak')
                self.assertEqual(tuple(v['side'] for v in pair), SIDES)
                self.assertEqual(num(r, field), rounded(sum(num(v, 'total') for v in pair)))
            for key, op, percent in [('minimum', min, 'high_pct'), ('maximum', max, 'low_pct')]:
                value = op(num(s, key) for s in sectors)
                limit = combine(enclose(value, value, value), around(F(0), num(r, 'uncertainty')))
                self.assertEqual(triple(r, key), limit)
                self.assertEqual(triple(r, percent), multiply(scale, limit))
            absolute = (-scale[0], -scale[2], -scale[1])
            self.assertEqual(triple(r, 'allowance'), multiply(absolute, (num(r, 'charge'),)*3))

    def test_signed_derivative_reconstructed_from_independent_ranges(self):
        for label in LABELS:
            r = one('slopes', release=label)
            old = one('slopes', 377, release=label)
            remaining = one('residual_limits', release=label)
            parts = select('ranges', release=label)
            allowance = combine(*(triple(v, 'allowance') for v in parts))
            self.assertEqual(triple(r, 'allowance'), allowance)
            for term, limit in [('low', 'lower'), ('high', 'upper')]:
                self.assertEqual(triple(r, 'previous_'+term), triple(old, limit))
                values = [triple(remaining, limit)]
                for axis, p in zip(AXES, parts, strict=True):
                    self.assertEqual(triple(p, term+'_pct'), triple(r, axis+'_'+term))
                    values.append(triple(p, term+'_pct'))
                actual = combine(*values, minus=(allowance,)) if limit == 'lower' else combine(*values, allowance)
                self.assertEqual(triple(r, limit), actual)
                self.assertGreater(actual[0], 4*max(actual[0]-actual[1], actual[2]-actual[0]))
            self.assertLess(num(old, 'low_lower'), num(r, 'low_lower'))
            self.assertGreater(num(old, 'high_upper'), num(r, 'high_upper'))


class DirectChecks(unittest.TestCase):
    def test_reconstruction_at_each_width_with_exact_bernstein_weights(self):
        weights = {t: [comb(31, k)*F(t)**k*(1-F(t))**(31-k) for k in range(32)] for t in LEVELS}
        prior = {(r['release'], r['side'], r['origin'], r['site'], float(r['lam'])): r
                 for r in table('probes', 377)}
        groups = {(label, side, origin): select('remainder', release=label, side=side, origin=origin)
                  for label, side, origin in product(LABELS, SIDES, ORIGINS)}
        keys = set()
        for r in table('reconstruction'):
            label, side, origin, site = (r[k] for k in ('release', 'side', 'origin', 'site'))
            key = (label, side, origin, site, float(r['lam']))
            keys.add(key)
            direct = prior[key]
            self.assertEqual(r['rate'], direct['rate'])
            for d in AXES:
                split = one('probes', release=label, side=side, origin=origin, trial=site, axis=d)
                self.assertEqual(r[d], split['expected'])
                self.assertEqual(split['phase'], direct['phase_'+d])
            rows = groups[label, side, origin]
            self.assertEqual([int(row['true_index']) for row in rows], list(range(32)))
            coeff = weights[key[-1]]
            value = num(r, 'rate')-num(r, 'x')-num(r, 'z')
            endpoints = [sum(w*num(v, k) for w, v in zip(coeff, rows, strict=True))
                         for k in ('lower', 'upper')]
            self.assertLess(endpoints[0], value)
            self.assertGreater(endpoints[1], value)
            self.assertLess(num(r, 'lower'), num(r, 'residual'))
            self.assertGreater(num(r, 'upper'), num(r, 'residual'))
            self.assertLess(num(r, 'predicted_low'), num(r, 'rate'))
            self.assertGreater(num(r, 'predicted_high'), num(r, 'rate'))
        self.assertEqual(keys, set(product(LABELS, SIDES, ORIGINS, SITES, LEVELS)))

    def test_zero_width_direct_products_fit_the_original_radius(self):
        for r in table('centered'):
            keys = {k: r[k] for k in ('release', 'side', 'origin')}
            src = one('remainder', **keys, true_index=0)
            self.assertEqual(r['original_radius'], src['original_radius'])
            rec = one('reconstruction', **keys, site=r['site'], lam=0.)
            self.assertEqual(num(r, 'reconstructed'), float(rec['residual'])-float(src['center']))
            values = [float(r[k]) for k in ('reconstructed', 'centered', 'independent')]
            self.assertLess(max(map(abs, values)), num(r, 'original_radius'))
            self.assertEqual(num(r, 'discrepancy'), max(values)-min(values))
            self.assertLess(num(r, 'discrepancy'), FLOOR)

    def test_integral_of_each_basis_is_one_over_32(self):
        for r in table('integrals'):
            keys = {k: r[k] for k in ('release', 'side', 'origin')}
            prior = one('integrals', 377, **keys, site=r['site'])
            controls = select('remainder', **keys)
            for key in ('lower', 'upper'):
                self.assertEqual(F(r[key]), num(r, 'x')+num(r, 'z')+
                                 sum(num(v, key) for v in controls)/32)
            self.assertEqual(num(r, 'change'), float(prior['square'])-float(prior['point']))
            for key in ('change', 'integral'):
                self.assertEqual(r[key], prior[key])
                self.assertLess(F(r['lower']), num(r, key))
                self.assertGreater(F(r['upper']), num(r, key))
            self.assertEqual(num(r, 'discrepancy'), abs(float(r['integral'])-float(r['change'])))
            self.assertLess(num(r, 'discrepancy'), 1e-9)

    def test_complete_signed_checks_including_integrals(self):
        self.assertEqual(Counter(r['kind'] for r in table('checks')), {'rate': 96, 'integral': 24})
        for r in table('checks'):
            label = r['release']
            scale = triple(one('endpoint', 377, release=label), 'scale')
            key = dict(release=label, origin=r['origin'], site=r['site'])
            for side in SIDES:
                err = num(one('sensitivity', release=label, side=side, origin=r['origin']), 'total')
                if r['kind'] == 'rate':
                    source = one('reconstruction', **key, side=side, lam=r['lam'])
                else:
                    self.assertEqual(r['lam'], '')
                    source = one('integrals', **key, side=side)
                self.assertEqual(triple(r, side), around(num(source, r['kind']), err))
            diff = combine(triple(r, 'facing'), minus=(triple(r, 'far'),))
            observed = multiply(scale, diff)
            self.assertEqual(triple(r, 'probe'), observed)
            for limit in ('lower', 'upper'):
                self.assertEqual(triple(r, limit), triple(one('slopes', release=label), limit))
            self.assertLess(num(r, 'low_lower'), observed[1])
            self.assertGreater(num(r, 'high_upper'), observed[2])


class FinalTransfer(unittest.TestCase):
    def test_one_spatial_allowance_and_separate_value_validation(self):
        for label in LABELS:
            start = one('endpoint', 377, release=label)
            old = one('transfer', 377, release=label)
            current = one('transfer', release=label)
            self.assertEqual((start['width_index'], current['assumed_mm']), ('16', '0.5'))
            for s in SIDES:
                records = select('endpoint_costs', 377, release=label, side=s)
                self.assertEqual([r['term'] for r in records if num(r, 'spatial')], ['mixed'])
                self.assertEqual(sum(num(r, 'spatial') for r in records), num(start, s+'_spatial'))
            validation = select('validation', 377, release=label)
            extra = rounded(-num(start, 'low_scale')*sum(num(v, 'total') for v in validation))
            self.assertTrue(all(num(r, 'additional_pct') == extra for r in validation))
            allowance = around(F(0), F(rounded(num(start, 'rounding_pct')+F(extra))))
            for k in ('lower', 'upper'):
                key = 'square_'+k
                self.assertEqual(triple(current, key), combine(triple(start, k), allowance))
                self.assertEqual(triple(current, key), triple(old, key))
            for term, k in [('d', 'lower'), ('e', 'upper')]:
                self.assertEqual(triple(current, term), triple(one('slopes', release=label), k))

    def test_both_strict_inequalities_at_both_ends_exactly(self):
        unresolved = {(r['release'], r['side'], r['lam']) for r in table('conditions', 377)
                      if r['resolved'] == 'False'}
        self.assertEqual(unresolved, {('core_low', 'lower', '0'), ('core_low', 'upper', '0'),
                                      ('tilt_low', 'upper', '0'), ('tilt_high', 'lower', '0')})
        for label in LABELS:
            report = one('transfer', release=label)
            slacks = {}
            for side, sign, rate in [('lower', 1, 'e'), ('upper', -1, 'd')]:
                b, v = triple(report, 'square_'+side), triple(report, rate)
                for lam in (0, 1):
                    r = one('conditions', release=label, side=side, lam=lam)
                    m = 1+sign*(b[0]-(1-lam)*v[0])
                    corners = [1+sign*(x-(1-lam)*y) for x, y in product(b[1:], v[1:])]
                    l, h = min(corners), max(corners)
                    self.assertEqual(tuple(F(r[k]) for k in ('center', 'low', 'high', 'minus', 'plus')),
                                     (m, l, h, 4*l-3*m, 5*m-4*h))
                    slack = m-4*max(m-l, h-m)
                    self.assertGreater(slack, 0)
                    self.assertEqual((float(r['slack']), r['resolved']), (float(slack), 'True'))
                    slacks[side, lam] = slack
                    if lam:
                        self.assertEqual(r, one('conditions', 377, release=label, side=side, lam=1))
            active = min(slacks, key=slacks.get)
            self.assertEqual((report['gate'], float(report['gate_true_mm'])), (active[0], active[1]/2))
            self.assertEqual(float(report['slack']), float(slacks[active]))
            summary = one('summary', release=label)
            self.assertEqual(summary['slack'], report['slack'])
            self.assertEqual(num(summary, 'low_all'), min(num(report, 'low_'+s+'_lower')
                                                         for s in ('square', 'point')))
            self.assertEqual(num(summary, 'high_all'), max(num(report, 'high_'+s+'_upper')
                                                          for s in ('square', 'point')))

    def test_each_observation_at_its_own_width(self):
        for label in LABELS:
            report = one('transfer', release=label)
            comparisons = select('comparison', release=label)
            self.assertEqual(Counter(r['width_mm'] for r in comparisons), {'0.0': 4, '0.5': 1})
            for row in comparisons:
                old = one('observations', 377, **{k: row[k] for k in
                          ('release', 'phase_x', 'phase_z', 'width_mm', 'case')})
                measured = triple(row, 'measured')
                self.assertEqual(measured, triple(old, 'pct'))
                self.assertEqual(row['decision'], 'pass')
                self.assertEqual(old['assumed_mm'], '0.5')
                t = 1-(num(row, 'width_mm')/F(1, 2))**2
                self.assertEqual(1-t, num(row, 'lam'))
                for k, slope in [('lower', 'e'), ('upper', 'd')]:
                    expected = triple(report, 'square_'+k)
                    if t:
                        expected = combine(expected, minus=(multiply((t,)*3, triple(report, slope)),))
                    self.assertEqual(triple(row, k), expected)
                    self.assertEqual(triple(report, ('point_' if t else 'square_')+k), expected)
                self.assertLess(num(row, 'low_lower'), measured[1])
                self.assertGreater(num(row, 'high_upper'), measured[2])
                margin = triple(old, 'margin')
                self.assertGreater(margin[0], 4*max(margin[0]-margin[1], margin[2]-margin[0]))
