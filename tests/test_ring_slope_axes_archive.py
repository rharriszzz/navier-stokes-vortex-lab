"""Check the R374 signed slope enclosure and the transfer to all true square widths."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
import math
import unittest

from tests.test_ring_assumed_width_archive import upward
from tests.test_ring_grid_archive import BASE, ORIGINS, SIDES, bounds, combine, magnitude, outward, read, times
from tests.test_ring_offsets_archive import AXES, P, T, plus
from tests.test_ring_true_width_archive import index, limit_conditions
from tests.test_ring_width_range_archive import SCALE, key


def rows(name, n=374):
    return read(BASE/f'r{n}'/(name+'.csv'))


def up(x):
    return upward(float(x)) if x else 0.


def quarter_weights():
    """Blossom a degree 34 Bernstein polynomial at the two ends of each quarter.

    The coefficient of X^k is the weight on control k after division by 4^34.
    Expanding independently avoids repeating the two midpoint subdivisions.
    """
    for a, j in product(range(4), range(35)):
        weights = [1]
        for endpoint in [a]*(34-j)+[a+1]*j:
            weights = [(4-endpoint)*v+endpoint*u for u, v in
                       zip([0]+weights, weights+[0], strict=True)]
        yield weights


class SignedSlopeEvidence(unittest.TestCase):
    def test_difference_hulls(self):
        # Evaluate exact rational differences at every sixteenth of a cell.
        source = {(int(r['endpoint']), int(r['mode']), int(r['true_index'])):
                  (int(r['denominator']), list(map(int, r['numerators'].split())))
                  for r in rows('coefficients', 373)}
        def tag(r):
            return r['kind'], int(r['endpoint']), int(r['mode']), int(r['true_index'])
        centers = {tag(r): F(float(r['center'])) for r in rows('modes', 373)}
        differences = rows('differences')
        self.assertEqual(len(differences), 2112)
        basis = [[math.comb(34, i)*t**i*(16-t)**(34-i) for i in range(35)] for t in range(17)]
        quarters = list(quarter_weights())
        self.assertEqual(set(map(tag, differences)), set(centers))
        for r in differences:
            kind, b, k, j = tag(r)
            change = centers[tag(r)]-centers[kind, b, k, 0]
            self.assertEqual(F(r['change']), change)
            self.assertEqual(float(r['shift']), up(abs(change)))
            den, a = source[b, k, j]
            p = [x-y for x, y in zip(a, source[b, k, 0][1])]
            if kind == 'rate':
                p = [16*(x-y-z) for x, y, z in zip(source[b, k, j+1][1], source[b, k, 1][1], p)]
            lo, hi = map(lambda f: F(float(r[f])), ('low', 'high'))
            coeff = [sum(a*b for a, b in zip(v, p, strict=True)) for v in quarters]
            self.assertEqual(lo, -up(F(-min(coeff), den*4**34)))
            self.assertEqual(hi, up(F(max(coeff), den*4**34)))
            self.assertEqual(float(r['radius']), up(max(hi-change, change-lo)))
            if not j:
                self.assertEqual(float(r['radius']), 0.)
            for v in basis:
                x = F(sum(a*b for a, b in zip(v, p)), den*16**34)
                self.assertTrue(lo <= x <= hi)

    def test_reference_budgets_and_chords(self):
        settings = {(*key(r), r['setting']): r for r in rows('budgets')}
        charges = {key(r): r for r in rows('charges')}
        errors = {key(r): r for r in rows('uncertainty')}
        self.assertEqual(set(errors), set(product(SIDES, ORIGINS, AXES, range(3))))
        self.assertEqual(set(errors), set(charges))
        self.assertEqual(len(settings), 384)
        self.assertEqual(len(rows('probes')), 336)
        for r in settings.values():
            self.assertLess(float(r['discarded']), 1e-10)
            self.assertGreater(int(r['angles']), 2*int(r['degree']))
            self.assertEqual(len(r['digest']), 64)
            self.assertIn(int(r['angles']), (T, T//2, T//4))
            self.assertIn(int(r['phases']), (P, P//2, P//4))
        disk = json.loads((BASE/'r374/controls.json').read_text())['disk']
        self.assertEqual(len(disk), 24)
        for r in disk:
            self.assertLess(r['fourth'], 1e-10)
            self.assertLess(r['discrepancy'], 1e-9)
            self.assertLess(r['error'], r['limit'])
        levels = dict(source=256, radial=12, angular=64, digits=9, order=28, angles=T//2, phases=P//2)
        for k, c in charges.items():
            self.assertEqual(int(c['contacts']), 14)
            jumps = int(c['contacts'])*float(c['speed'])*float(c['jump'])
            trapezoid = (math.tau/T)**2*(float(c['smooth'])+jumps)/8
            self.assertAlmostEqual(float(c['trapezoid']), trapezoid, delta=1e-18)
            seam = float(c['length'])*float(c['jump'])/(4*P)
            self.assertAlmostEqual(float(c['seam']), seam, delta=1e-18)
            self.assertEqual(float(c['between']), upward(float(c['assignment'])+float(c['seam'])))
            err = math.fsum(float(c[f]) for f in ('trapezoid', 'assignment', 'between'))
            self.assertEqual(float(c['total']), upward(err))
            probes = [r for r in rows('probes') if key(r) == k]
            self.assertEqual(len(probes), 14)
            self.assertEqual({p['trial'] for p in probes}, {'lower', 'upper', 'original',
                             'minimum', 'maximum', 'wrap', *(f'prior_{i}' for i in range(8))})
            for p in probes:
                self.assertLess(float(p['drift']), 1e-8)
                on_grid = (float(p['phase'])*P).is_integer()
                lim = upward(float(c['assignment'])+float(c['trapezoid'])) if on_grid else float(c['total'])
                self.assertEqual(lim, float(p['limit']))
                self.assertEqual(float(p['difference']), abs(float(p['prediction'])-float(p['expected'])))
                self.assertLess(float(p['difference']), lim)
            changes = {f: float(settings[*k, f'{f}_{n}']['change']) for f, n in levels.items()}
            changes['independent'] = float(settings[*k, 'independent']['change'])
            for f in ('split', 'alternate', 'gauss', 'drift'):
                changes[f] = max(float(r['difference' if f == 'split' else f]) for r in probes)
            r = errors[k]
            for f, x in changes.items():
                self.assertEqual(float(r[f]), x)
            self.assertLess(max(changes.values()), 2e-5)
            self.assertEqual(float(r['floor']), 2e-5)
            self.assertEqual(float(r['subtotal']), upward(math.fsum([2e-5, *changes.values()])))
            highest = max(float(errors[k[0], o, *k[2:]]['subtotal']) for o in ORIGINS)
            self.assertLess(float(r['shift']), 2e-5)
            self.assertEqual(float(r['shift']), float(errors[k[0], 'peak', *k[2:]]['shift']))
            self.assertEqual(float(r['total']), upward(highest+float(r['shift'])))

    def test_all_remainders_and_sensitivity(self):
        previous = {(*index(r), int(r['true_index'])): r for r in rows('controls', 373)}
        data = {(*index(r), int(r['true_index'])): r for r in rows('remainder')}
        self.assertEqual(len(data), 384)
        self.assertEqual(set(data), set(previous))
        for k, r in data.items():
            old = previous[k]
            for a, b in [('center', 'center'), ('previous', 'radius'), ('mixed', 'product')]:
                self.assertEqual(r[a], old[b])
            values = [float(r[f]) for f in
                      ('rate_change', 'value_shift', 'value_change', 'rate_shift', 'mixed')]
            self.assertGreaterEqual(min(values), 0.)
            if k[-1] == 0:
                self.assertEqual(sum(values[:-1]), 0.)
            # The five arrays were added left to right. Python's compensated
            # float sum differs. Check both the operation and the exact target.
            a, b, d, e, m = values
            c, radius = float(r['center']), upward(a+b+d+e+m)
            self.assertEqual(float(r['radius']), radius)
            exact = sum(map(F, values))
            self.assertLess(F(float(r['lower'])), F(c)-exact)
            self.assertGreater(F(float(r['upper'])), F(c)+exact)
            self.assertLess(radius, float(r['previous']))
            self.assertEqual((c, float(r['lower']), float(r['upper'])), outward(c, c-radius, c+radius))
        levels = dict(source=256, radial=12, angular=64, digits=9, order=28, samples=8192)
        changes = {(*index(r), r['setting']): r for r in rows('refinements')}
        self.assertEqual(len(changes), 156)
        for r in changes.values():
            self.assertGreater(int(r['samples']), 2*int(r['degree']))
        old = {index(r): r for r in rows('uncertainty', 373)}
        errors = {index(r): r for r in rows('sensitivity')}
        self.assertEqual(set(errors), set(product(SIDES, ORIGINS, range(3))))
        for k, r in errors.items():
            side, origin, q = k
            fine = changes[*k, 'fine']
            for target, f, op in [('minimum', 'lower', min), ('maximum', 'upper', max)]:
                self.assertEqual(float(fine[target]), op(float(data[*k, i][f]) for i in range(32)))
            terms = {f: float(changes[*k, f'{f}_{n}']['change']) for f, n in levels.items()}
            terms['independent'] = float(changes[*k, 'independent']['change'])
            self.assertLess(max(terms.values()), 2e-5)
            for f, v in terms.items():
                self.assertEqual(v, float(r[f]))
            self.assertEqual(float(r['subtotal']), upward(math.fsum(terms.values())))
            shift = max(abs(float(data[side, 'peak', q, i][f])-float(data[side, 'line', q, i][f]))
                        for i, f in product(range(32), ('lower', 'upper')))
            self.assertLess(shift, 2e-5)
            self.assertEqual(float(r['shift']), shift)
            self.assertEqual(r['previous'], old[k]['total'])
            largest = max(float(errors[side, o, q]['subtotal']) for o in ORIGINS)
            self.assertEqual(float(r['total']), upward(math.fsum([float(r['previous']), largest, shift])))

    def test_signed_residual_and_both_direction_extrema(self):
        data = {(*index(r), int(r['true_index'])): r for r in rows('remainder')}
        errors = {index(r): float(r['total']) for r in rows('sensitivity')}
        signed = rows('signed')
        self.assertEqual(len(signed), 96)
        for r in signed:
            q, i = int(r['index']), int(r['true_index'])
            def limit(side, field):
                k = (side, 'peak', q)
                v, e = float(data[*k, i][field]), errors[k]
                return outward(v, v-e, v+e)
            for label, a, b in [('minimum', 'lower', 'upper'), ('maximum', 'upper', 'lower')]:
                net = combine(limit('facing', a), limit('far', b))
                self.assertEqual(net, bounds(r, label))
                self.assertEqual(times(SCALE, net), bounds(r, b))
        ranges = {(r['axis'], int(r['index'])): r for r in rows('ranges')}
        self.assertEqual(set(ranges), set(product(AXES, range(3))))
        self.assertEqual(len(rows('sectors')), 384)
        charges = {key(r): r for r in rows('charges')}
        sensitivity = {key(r): r for r in rows('uncertainty')}
        for (d, q), r in ranges.items():
            groups = [a for a in rows('sectors') if a['axis'] == d and int(a['index']) == q]
            self.assertEqual(len(groups), 64)
            for i, g in enumerate(groups):
                self.assertEqual(int(g['count']), P//64)
                self.assertEqual(float(g['start']), i/64)
                self.assertTrue(float(g['minimum']) <= float(g['first']) <= float(g['maximum']))
                for k in ('argmin', 'argmax'):
                    self.assertEqual(int(g[k])//(P//64), i)
            def total(table, field):
                return upward(sum(float(table[s, 'peak', d, q][field]) for s in SIDES))
            e = total(sensitivity, 'total')
            self.assertEqual(e, float(r['uncertainty']))
            for k in ('trapezoid', 'assignment', 'between'):
                self.assertEqual(total(charges, k), float(r[k]))
            charge = total(charges, 'total')
            self.assertEqual(charge, float(r['charge']))
            self.assertEqual(times(magnitude(SCALE), (charge,)*3), bounds(r, 'allowance'))
            for k, op, pct in [('minimum', min, 'high_pct'), ('maximum', max, 'low_pct')]:
                value = op(float(a[k]) for a in groups)
                endpoint = outward(value, value-e, value+e)
                self.assertEqual(endpoint, bounds(r, k))
                self.assertEqual(times(SCALE, endpoint), bounds(r, pct))
        slopes = rows('slopes')
        self.assertEqual([int(r['index']) for r in slopes], [0, 1, 2])
        for q, r in enumerate(slopes):
            group = [a for a in signed if int(a['index']) == q]
            self.assertEqual([int(a['true_index']) for a in group], list(range(32)))
            extra = plus(*(bounds(ranges[d, q], 'allowance') for d in AXES))
            self.assertEqual(extra, bounds(r, 'allowance'))
            for k, name, op in [('lower', 'low', min), ('upper', 'high', max)]:
                residual = tuple(map(op, zip(*(bounds(a, k) for a in group))))
                self.assertEqual(residual, bounds(rows('residual_limits')[q], k))
                self.assertEqual(residual, bounds(r, 'residual_'+name))
                old = bounds(rows('slopes', 373)[q], k)
                self.assertEqual(old, bounds(r, 'previous_'+name))
                directions = [bounds(ranges[d, q], name+'_pct') for d in AXES]
                for d, value in zip(AXES, directions, strict=True):
                    self.assertEqual(value, bounds(r, d+'_'+name))
                subtotal = plus(residual, *directions)
                value = combine(subtotal, extra) if k == 'lower' else plus(subtotal, extra)
                self.assertEqual(value, bounds(r, k))
                c, lo, hi = value
                self.assertGreater(c, 4*max(c-lo, hi-c))
                self.assertEqual(r['sign_'+k], 'positive')
            self.assertLess(float(r['low_previous_low']), float(r['low_lower']))
            self.assertGreater(float(r['high_previous_high']), float(r['high_upper']))

    def test_144_observed_derivatives_and_36_centered_integrals(self):
        def tag(r):
            return (*index(r), r['site'], float(r['lam']))
        observed = {tag(r): r for r in rows('probes', 373)}
        axes = {(*key(r), r['trial']): float(r['expected']) for r in rows('probes')}
        remainders = {(*index(r), int(r['true_index'])): r for r in rows('remainder')}
        data = {tag(r): r for r in rows('reconstruction')}
        self.assertEqual(set(data), set(observed))
        self.assertEqual(len(data), 144)
        for k, r in data.items():
            s, o, q, site, u = k
            self.assertEqual(r['rate'], observed[k]['rate'])
            x, z = [axes[s, o, d, q, site] for d in AXES]
            self.assertEqual((x, z), (float(r['x']), float(r['z'])))
            measured = float(r['rate'])-(x+z)
            self.assertEqual(measured, float(r['residual']))
            for f in ('lower', 'upper'):
                v = [F(float(remainders[s, o, q, i][f])) for i in range(32)]
                # Independent de Casteljau evaluation at the true width.
                while len(v) > 1:
                    v = [a+(b-a)*F(u) for a, b in zip(v, v[1:])]
                self.assertAlmostEqual(float(v[0]), float(r[f]), delta=1e-17)
                self.assertTrue(F(measured) > v[0] if f == 'lower' else F(measured) < v[0])
        centered = rows('centered')
        self.assertEqual({(*index(r), r['site'], 0.) for r in centered}, {k for k in data if k[-1] == 0})
        for r in centered:
            b = remainders[*index(r), 0]
            self.assertEqual(r['radius'], b['radius'])
            v = float(data[*index(r), r['site'], 0.]['residual'])-float(b['center'])
            self.assertEqual(v, float(r['reconstructed']))
            values = [v, float(r['centered']), float(r['independent'])]
            self.assertLess(max(map(abs, values)), float(r['radius']))
            self.assertEqual(max(values)-min(values), float(r['discrepancy']))
            self.assertLess(float(r['discrepancy']), 2e-5)
        errors = {index(r): float(r['total']) for r in rows('sensitivity')}
        self.assertEqual(len(rows('checks')), 36)
        for r in rows('checks'):
            q, site, lam = int(r['index']), r['site'], float(r['lam'])
            for side in SIDES:
                k = (side, 'peak', q)
                value, e = float(data[*k, site, lam]['rate']), errors[k]
                self.assertEqual(outward(value, value-e, value+e), bounds(r, side))
            p = times(SCALE, combine(bounds(r, 'facing'), bounds(r, 'far')))
            self.assertEqual(p, bounds(r, 'probe'))
            for f in ('lower', 'upper'):
                self.assertEqual(bounds(r, f), bounds(rows('slopes')[q], f))
            self.assertTrue(float(r['low_lower']) < p[1] <= p[2] < float(r['high_upper']))

    def test_4008_rectangles_and_the_prior_value_budget(self):
        margins = rows('margins')
        self.assertEqual(len(margins), 6)
        for r in margins:
            q = int(r['index'])
            old = rows('bounds', 372)[q]
            slope = rows('slopes')[q]
            extra = float(rows('validation', 373)[2*q]['additional_pct'])
            if r['side'] == 'upper':
                base = combine((1.,)*3, bounds(old, 'upper'))
                rate = bounds(slope, 'lower')
            else:
                base = plus((1.,)*3, bounds(old, 'lower'))
                rate = times((-1.,)*3, bounds(slope, 'upper'))
            self.assertEqual(bounds(r, 'base'), plus(base, outward(0., -extra, extra)))
            self.assertEqual(bounds(r, 'slope'), rate)
        self.assertEqual(len(rows('conditions')), 96)
        self.assertEqual(len(rows('rectangles')), 96)
        summary = rows('summary')
        self.assertEqual([F(r['assumed_min_mm'])*1000 for r in summary],
                         [382, 400, 417, 418, 425, 450, 475, 500])
        for r, old in zip(summary, rows('summary', 373), strict=True):
            a = F(r['assumed_min_mm'])
            self.assertEqual(old['assumed_min_mm'], r['assumed_min_mm'])
            limits = limit_conditions(margins, a)
            recorded = {(p['side'], int(p['control']), p['test']):
                        tuple(F(p[k]) for k in ('intercept', 'slope', 'margin_low', 'rate_low'))
                        for p in rows('conditions') if F(p['assumed_min_mm']) == a}
            self.assertEqual(recorded, limits)
            data = {F(p['true_min_mm']): p for p in rows('rectangles') if F(p['assumed_min_mm']) == a}
            self.assertEqual(len(data), 12)
            passes = []
            for j in range(501):
                w = F(j, 1000)
                t = (F(0), 1-4*w*w)
                slacks = {k: min(c+d*u for u in t) for k, (c, d, _, _) in limits.items()}
                slack = min(slacks.values())
                if slack > 0:
                    passes.append(w)
                if w in data:
                    p = data[w]
                    self.assertEqual(slacks[p['gate'], int(p['control']), p['test']], slack)
                    self.assertEqual(float(p['slack']), float(slack))
                    self.assertEqual(p['decision'], 'sufficient' if slack > 0 else 'inconclusive')
                    ceiling = max(1-m-d*u for _, _, m, d in limits.values() for u in t)
                    self.assertEqual(float(p['largest']), upward(float(ceiling)))
            self.assertEqual(int(r['sufficient']), len(passes))
            self.assertEqual(len(passes), 501 if a >= F(418, 1000) else 0)
            self.assertEqual(r['first_true_mm'], '0.0' if passes else '')
            self.assertEqual(old['full_width'], r['full_width'])
            for w, case, suffix in [(F(0), 'all_widths', 'all'), (F(1, 2), 'full_width', 'full')]:
                self.assertEqual(r[case], data[w]['decision'])
                for field in ('slack', 'largest'):
                    self.assertEqual(r[f'{field}_{suffix}'], data[w][field])

    def test_original_snapshot_and_numerical_error_accounting(self):
        folder = BASE/'r374'
        original = (folder/'interrupted/original-manifest.txt').read_text().splitlines()
        current = (folder/'partial.sha256').read_text().splitlines()
        self.assertEqual(len(current), 29)
        for a, b in zip(original, current, strict=True):
            digest, path = a.split()
            if path.startswith('tests/'):
                path = str(folder/'interrupted'/(path.split('/')[-1]+'.txt'))
            self.assertEqual(b.split(), [digest, path])
            self.assertEqual(sha256((BASE.parents[1]/path).read_bytes()).hexdigest(), digest)
        self.assertIn('FAILED (failures=1)', (folder/'interrupted/before_test.txt').read_text())

        def key_of(r):
            return float(r['phase_x']), float(r['phase_z']), int(r['index'])
        controls = {key_of(r): r for r in rows('fixture')}
        self.assertEqual(set(controls), {(x, z, q) for x, z in [(.03125, .875), (.566, .999)]
                                         for q in range(3)})
        measurements = rows('integration')
        self.assertEqual(len(measurements), 36)
        failed = set()
        with localcontext() as ctx:
            ctx.prec = 80
            for k, v in controls.items():
                center, original, shift = [D(v[f]) for f in ('center', 'original', 'shift')]
                self.assertLess(abs(center-original-shift), D('1e-54'))
                self.assertLess(abs(shift), D('1e-10'))
                delta = D(v['full'])-D(v['x'])-D(v['z'])-center
                self.assertLess(abs(delta-D(v['residual'])), D('1e-54'))
                cost = sum(D(v[f]) for f in ('change', 'area_error', 'closure'))
                self.assertLess(abs(cost-D(v['allowance'])), D('1e-54'))
                self.assertLess(cost, D('1e-24'))
                self.assertLess(max(abs(D(v['mixed'])), abs(delta))+cost, D(v['radius']))
                self.assertLess(abs(delta-D(v['mixed'])), D('1e-24'))
                group = [r for r in measurements if key_of(r) == k]
                self.assertEqual({(int(r['order']), r['independent']) for r in group},
                                 set(product((8, 12, 16), ('False', 'True'))))
                for r in group:
                    self.assertEqual(r['radius'], v['radius'])
                    self.assertLess(abs(D(r['mixed']))+cost, D(r['radius']))
                    terms = [D(r[f]) for f in ('full_error', 'x_error', 'z_error', 'rounding')]
                    self.assertLess(max(map(abs, terms)), D('1e-10'))
                    net, x, z, rounding = terms
                    prediction = delta+shift+net-x-z+rounding
                    self.assertLess(abs(prediction-D(r['raw_difference'])), D('1e-54'))
                    c, radius = float(original), float(v['radius'])
                    _, lo, hi = outward(c, c-radius, c+radius)
                    inside = lo < D(r['raw_difference'])+original < hi
                    self.assertEqual(r['raw_inside'], str(inside))
                    if not inside and r['order'] == '12' and r['independent'] == 'True':
                        failed.add(k)
        self.assertEqual(failed, {(.03125, .875, 0), (.03125, .875, 1)})
