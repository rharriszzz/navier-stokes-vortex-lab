"""Propagate the full-square placement bound over independent true square widths."""
import argparse
from dataclasses import dataclass, replace
from fractions import Fraction as F
import json
from math import fsum
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_joint_shifts_check as prior, ring_true_width as true
from .ring_average import SquareSource, release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import SHIFT, TrigRim
from .ring_map_check import SETTINGS, saved_interval
from .ring_mean_bound import COUNT
from .ring_mean_bound_check import probes
from .ring_mean_modes import DEGREE, basis, mode_values
from .ring_mean_range_check import minimum
from .ring_mixed import FLOOR, H, ORDER, upper
from .ring_mixed_check import MID, cuts
from .ring_offsets_check import add, fixed, maximum
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import outlines
from .ring_width_bound import moments
from .ring_width_modes import catalogue as endpoint_modes

LABEL = prior.LABEL
LEVELS = (0., .25, .5, 1.)
ASSUMED = (382, 400, 417, 418, 425, 450, 475, 500)


def inputs():
    study.verify_manifest('r373', 45)
    refs, _, sites, compared, _, _ = prior.inputs()
    endpoint = read('r372/bounds.csv')
    require(len(endpoint) == 3 and all(saved_interval(r, 'base') ==
            saved_interval(refs.exact[LABEL], 'pct') for r in endpoint), 'R372 limits')
    point = {r['side']: saved_interval(r, 'net') for r in read('r356/rims.csv')
             if r['release'] == LABEL and (float(r['phase_x']), float(r['phase_z'])) ==
             prior.SITES['original']}
    require(set(point) == set(SIDES), 'R356 point')
    return refs, endpoint, sites, compared, point


def verify_modes():
    cells, _, _, coefficients = true.catalogue()
    rows = {(r['endpoint'], r['true_index'], r['mode']): r for r in coefficients}
    def exact(r, k):
        return [F(int(a), int(r['denominator']))+(1, 0, -1, 0)[k % 4]
                for a in r['numerators'].split()]
    for i, u in [(0, F(0)), (DEGREE, F(1))]:
        for reference in endpoint_modes(u)[1]:
            k, b = reference['mode'], reference['endpoint']
            row = rows[b, i, k]
            require(exact(reference, k) == [F(int(a), row['denominator'])
                    for a in row['numerators'].split()], 'true endpoint coefficients')
    t = np.linspace(0., 1., 513)
    old_values = np.resize([1., 0., -1., 0.], ORDER)
    tests = []
    for rho in (0., .125, .375, .5, .8, .999, 1.):
        lam = rho**2
        test = true.evaluate(t, lam)
        independent = true.direct(t, lam)
        matched = (1-lam)*test[0, 0]+lam*test[0, 1]-old_values
        values = within(test[0]-independent[0], 1e-12, 'independent values')
        rates = within(test[1]-independent[1], 1e-10, 'independent derivative')
        diagonal = within(matched-mode_values(t, rho), 1e-12, 'R363 diagonal')
        tests.append(dict(ratio=rho, points=len(t), values=values, rates=rates, diagonal=diagonal))
    require(cells.raw.shape == (2, 17, ORDER, 35), 'value dimensions')
    return tests


def manufactured():
    center = np.array([.061, -.017])
    radius = 1.1
    phase = (.125, .625)
    source = SquareSource.sample(center, 10, lambda p: SHIFT+p**3*[1., -.4])
    area = np.pi*radius**2
    slope = area*.6*H**2/4
    ideal = area*3*(center[0]**2-.4*center[1]**2+.6*radius**2/4)
    results = []
    for sign in (1, -1):
        curve = TrigRim(center, sign, np.full(64, radius))
        points = cuts(curve, phase, AxisCuts())
        bounds = true.control_fields(moments(source, curve, 2048))
        for lam in LEVELS:
            expected = ideal+(lam-np.arange(3)/2)*slope
            value, rate = true.split(source, curve, points, phase, lam)
            other = true.split(source, curve, points, phase, lam, independent=True)
            error = within([value-expected, other[0]-expected], 1e-9, 'cubic disk net')
            change = within([rate-slope, other[1]-slope], 1e-9, 'cubic disk slope')
            center_error = within(bounds['center']-slope, 1e-9, 'cubic slope controls')
            radius_error = within(bounds['radius'], 1e-10, 'cubic slope variation')
            results.append(dict(normal_y=sign, lam=lam, exact=slope, value=error, rate=change,
                                center=center_error, radius=radius_error))
    return results


def probe_sites(o, curve, origin, source, controls, tables, sites=prior.SITES):
    """Integrate all three controls at each site. Keep rates separate from values."""
    meta = dict(**o.meta(), origin=origin)
    delta = source.coefficients.copy()
    delta[:, 0, 0] += SHIFT
    moved = replace(source, coefficients=delta)
    changes = np.zeros((2, 3, 3))
    theorem = np.zeros(3)
    cache = AxisCuts()
    for name, phase in sites.items():
        points = cuts(curve, phase, cache)
        values = []
        for lam in LEVELS:
            actual = true.split(source, curve, points, phase, lam)
            alternate = true.split(source, curve, points, phase, lam, independent=True)
            coarse = true.split(source, curve, points, phase, lam, order=8)
            shifted = true.split(moved, curve, points, np.array(phase)+[3., -2.], lam)
            probe = np.stack([abs(actual-v) for v in (alternate, coarse, shifted)], axis=-1)
            within(probe, FLOOR, 'true width probes')
            within(probe[..., -1], 1e-8, 'drift and relabeling')
            changes = np.maximum(changes, probe)
            values.append(actual[0])
            ranges = [controls[k] @ basis(lam, true.RATE) for k in ('lower', 'upper')]
            for q in range(3):
                lo, hi = (a[q] for a in ranges)
                require(lo <= actual[1, q] <= hi, 'derivative outside represented limits')
                tables['probes'].append(dict(**meta, site=name, index=q, phase_x=phase[0],
                    phase_z=phase[1], lam=lam, net=actual[0, q], rate=actual[1, q], lower=lo, upper=hi,
                    net_alternate=probe[0, q, 0], net_gauss=probe[0, q, 1], net_drift=probe[0, q, 2],
                    alternate=probe[1, q, 0], gauss=probe[1, q, 1], drift=probe[1, q, 2]))
        integral = true.integrate_rate(source, curve, points, phase)
        difference = values[-1]-values[0]
        discrepancy = abs(difference-integral)
        within(discrepancy, 1e-9, 'integrated true width derivative')
        theorem = np.maximum(theorem, discrepancy)
        for q in range(3):
            tables['integrals'].append(dict(**meta, site=name, index=q, point=values[0][q],
                square=values[-1][q], change=difference[q], integral=integral[q],
                discrepancy=discrepancy[q]))
    return changes, theorem


@dataclass(frozen=True)
class Slopes:
    lower: np.ndarray
    upper: np.ndarray
    errors: list

    def limit(self, q, i, upper_bound):
        data = self.upper if upper_bound else self.lower
        return Interval.around(data[q, i], self.errors[q])


def distance(a, b):
    return np.maximum.reduce([np.max(abs(a[k]-b[k]), axis=1) for k in ('lower', 'upper')])


def measure(o, sources, tables, sites=prior.SITES):
    groups, parts = {}, {}
    for origin in ORIGINS:
        source, curve = sources[FINE.source, ORDER], o.curves[origin, 'fine']
        meta = dict(**o.meta(), origin=origin)
        settings = {}

        def setting(name, patch=source, rim=curve, count=COUNT, independent=False):
            moments_table = moments(patch, rim, count, independent)
            c = settings[name] = true.control_fields(moments_table)
            delta = distance(settings['fine'], c)
            for q in range(3):
                tables['budgets'].append(dict(**meta, setting=name, index=q, samples=count,
                    order=len(moments_table.means), degree=moments_table.degree,
                    lower=c['lower'][q].min(), upper=c['upper'][q].max(), change=delta[q]))
            return moments_table

        data = setting('fine')
        if origin == 'peak' and o.meta()['release'] == LABEL:
            old = [row for row in read('r369/moments.csv') if row['side'] == o.side]
            for name, matrix in [('mean', data.means), ('rms', data.rms)]:
                require(np.array_equal(np.array([float(r[name]) for r in old]), matrix.ravel()),
                        'old moments '+name)
        for name, setup in SETTINGS.items():
            if name != 'fine':
                setting(name, sources[setup.source, ORDER], o.curves[origin, name])
        for n in (24, 28):
            setting(f'order_{n}', sources[FINE.source, n])
        setting(f'samples_{COUNT//2}', count=COUNT//2)
        alt = setting('independent', count=COUNT//2, independent=True)
        within([data.means-alt.means, data.rms-alt.rms], 1e-9, 'independent projection')
        current = groups[origin] = settings['fine']
        checks, fundamental = probe_sites(o, curve, origin, source, current, tables, sites)
        for q in range(3):
            for i in range(true.RATE+1):
                tables['controls'].append(dict(**meta, index=q, true_index=i,
                    **{k: v[q, i] for k, v in current.items()}))
            def change(name):
                return within(distance(current, settings[name])[q], FLOOR, 'true rate '+name)
            last = {k: change(f'{k}_{v}') for k, v in MID.items()}
            probed = dict(zip(('alternate', 'gauss', 'drift'), checks[1, q], strict=True))
            tests = dict(floor=FLOOR, **last, independent=change('independent'), **probed,
                         integral=fundamental[q])
            parts[origin, q] = dict(**meta, index=q, **tests, subtotal=upper(fsum(tests.values())))
    errors = []
    for q in range(3):
        shift = within(distance(groups['peak'], groups['line'])[q], FLOOR, 'origin rate')
        terms = [parts[key, q] for key in ORIGINS]
        total = upper(max(row['subtotal'] for row in terms)+shift)
        errors.append(total)
        tables['uncertainty'].extend(dict(**r, shift=shift, total=total) for r in terms)
    return Slopes(groups['peak']['lower'], groups['peak']['upper'], errors)


def slope_limits(label, scale, slopes, tables):
    require(scale.sign == 'negative', 'percentage normalization')
    f, b = (slopes[s] for s in SIDES)
    result = []
    for q in range(3):
        values = []
        for i in range(true.RATE+1):
            small = f.limit(q, i, False)-b.limit(q, i, True)
            large = f.limit(q, i, True)-b.limit(q, i, False)
            lo, hi = scale*large, scale*small
            require(lo.low <= hi.high, 'width derivative bounds')
            tables['signed'].append(dict(release=label, index=q, true_index=i, **study.columns(
                minimum=small, maximum=large, lower=lo, upper=hi)))
            values.append((lo, hi))
        lo = minimum([v[0] for v in values])
        hi = maximum(*(v[1] for v in values))
        tables['slopes'].append(dict(release=label, index=q, **study.columns(lower=lo, upper=hi)))
        result.append((lo, hi))
    return result


def endpoint_checks(sites, point, tables):
    for r in tables['integrals']:
        side, q = r['side'], r['index']
        endpoints = dict(square=saved_interval(sites[r['site'], side, q], 'direct'))
        if q == 0 and r['site'] == 'original':
            endpoints['point'] = point[side]
        for k, observed in endpoints.items():
            delta = within(r[k]-observed.value, FLOOR, 'direct endpoint '+k)
            require(observed.low <= r[k] <= observed.high, 'endpoint sensitivity '+k)
            tables['checks'].append(dict(side=side, origin=r['origin'], site=r['site'], index=q,
                endpoint=k, measured=r[k], difference=delta, **study.columns(observed=observed)))


def value_sensitivity(label, scale, tables):
    """Charge new checks on values separately from the derivative checks."""
    result = []
    for q in range(3):
        parts = []
        for side in SIDES:
            def subset(name):
                return [r for r in tables[name] if r['side'] == side and r['index'] == q]
            comparison = max(r['difference'] for r in subset('checks'))
            items = {name: max(r['net_'+name] for r in subset('probes'))
                     for name in ('alternate', 'gauss', 'drift')}
            total = upper(fsum([comparison, *items.values()]))
            parts.append(dict(release=label, side=side, index=q, endpoint=comparison,
                              **items, total=total))
        value = upper(abs(scale).high*upper(fsum(r['total'] for r in parts)))
        tables['validation'].extend(dict(**r, additional_pct=value) for r in parts)
        result.append(Interval.around(0., value))
    return result


def margins(label, endpoint, slopes, tables, validation):
    """At λ = 1−t the two safety margins are bounded below by affine functions of t."""
    for q, (row, (lo, hi)) in enumerate(zip(endpoint, slopes, strict=True)):
        lower, higher = (saved_interval(row, term) for term in ('lower', 'upper'))
        for kind, base, slope in [('lower', add(study.ONE, lower), study.NEGATIVE*hi),
                                  ('upper', study.ONE-higher, lo)]:
            tables['margins'].append(dict(release=label, index=q, side=kind,
                **study.columns(base=add(base, validation[q]), slope=slope)))


def restricted(values, mu):
    """Exact controls on [mu, 1] after right subdivision of a quadratic."""
    require(0 <= mu <= 1, 'restriction')
    a, b, c = map(F, values)
    mid = (1-mu)*b+mu*c
    return ((1-mu)*((1-mu)*a+mu*b)+mu*mid, mid, c)


def conditions(rows, a):
    """For either side of ±1, test both asymmetric sensitivities at every control."""
    mu = (a/F(H))**2
    result = []
    for kind in ('lower', 'upper'):
        group = [r for r in rows if r['side'] == kind]
        require([int(r['index']) for r in group] == [0, 1, 2], 'margin controls')
        terms = []
        for term in ['base', 'slope']:
            c, l, h = [restricted([F(float(r[prefix+term])) for r in group], mu)
                       for prefix in ('', 'low_', 'high_')]
            terms.append([(v-4*(v-u), v-4*(w-v), u) for v, u, w in zip(c, l, h)])
        for i, (u, v) in enumerate(zip(*terms)):
            for j, test in enumerate(['minus', 'plus']):
                result.append(dict(side=kind, control=i, test=test, intercept=u[j], slope=v[j],
                                   margin_low=u[2], rate_low=v[2]))
    return result


def assess(rows, w):
    """The two width endpoints and all restricted controls bound the entire rectangle."""
    require(0 <= w <= F(H), 'minimum true width')
    t = 1-(w/F(H))**2
    def slack(r):
        return r['intercept']+min(F(0), t*r['slope'])
    active = min(rows, key=slack)
    minimum_slack = slack(active)
    error = max(1-r['margin_low']-min(F(0), t*r['rate_low']) for r in rows)
    return dict(true_min_mm=float(w), gate=active['side'], control=active['control'],
        test=active['test'], slack=float(minimum_slack), largest=upper(error),
        decision='sufficient' if minimum_slack > 0 else 'inconclusive')


def rectangles(label, group, tables, assumed=ASSUMED):
    for i in assumed:
        a = F(i, 1000)
        rows = conditions(group, a)
        tables['conditions'].extend(dict(release=label, assumed_min_mm=float(a), **r) for r in rows)
        cases = [assess(rows, F(j, 1000)) for j in range(501)]
        decisions = [r['decision'] == 'sufficient' for r in cases]
        require(decisions == sorted(decisions), 'nested true intervals')
        first = decisions.index(True) if any(decisions) else None
        for j in sorted({0, 250, 375, 400, 425, 450, 475, 480, 490, 495, 499, 500} |
                        ({first, max(0, first-1)} if first is not None else set())):
            tables['rectangles'].append(dict(release=label, assumed_min_mm=float(a), **cases[j]))
        tables['summary'].append(dict(release=label, assumed_min_mm=float(a),
            first_true_mm=cases[first]['true_min_mm'] if first is not None else '',
            sufficient=sum(decisions), all_widths=cases[0]['decision'],
            full_width=cases[-1]['decision'], slack_all=cases[0]['slack'],
            slack_full=cases[-1]['slack'], largest_all=cases[0]['largest'],
            largest_full=cases[-1]['largest']))


def run(folder: Path):
    refs, endpoint, sites, _, point = inputs()
    folder.mkdir()
    checks = dict(modes=verify_modes(), disk=manufactured(), geometry=[], direct=[], patches=[])
    tables = {k: [] for k in ('controls', 'budgets', 'probes', 'integrals', 'uncertainty', 'signed',
        'slopes', 'checks', 'margins', 'conditions', 'rectangles', 'summary', 'validation')}
    limits = {}
    for o in outlines(refs, LABEL, checks):
        sources = release_patches(o, FINE.source)
        checks['patches'].append(probes(o, sources))
        limits[o.side] = measure(o, sources, tables)
        print(o.side, 'derivative and complete integrals verified', flush=True)
    old = json.loads((EVIDENCE/'r369/controls.json').read_text())
    for k in ('geometry', 'direct', 'patches'):
        require(old[k] == json.loads(json.dumps(checks[k], allow_nan=False)), 'repeated controls')
    save_json(folder/'controls.json', checks)
    scale = study.PERCENT*refs.factor/saved_interval(refs.exact[LABEL], 'effect')
    slopes = slope_limits(LABEL, scale, limits, tables)
    endpoint_checks(sites, point, tables)
    validation = value_sensitivity(LABEL, scale, tables)
    margins(LABEL, endpoint, slopes, tables, validation)
    rectangles(LABEL, tables['margins'], tables)
    require(tuple(map(len, tables.values()))[:10] == (384, 156, 144, 36, 12, 96, 3, 40, 6, 96)
            and len(tables['summary']) == len(ASSUMED) and len(tables['validation']) == 6,
            'width derivative inventory')
    write_csv(folder/'modes.csv', true.catalogue()[2])
    write_csv(folder/'coefficients.csv', true.catalogue()[3])
    write_csv(folder/'weights.csv', true.product_matrix()[1])
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)
    for r in tables['slopes']:
        print(r['index'], r['low_lower'], r['high_upper'])
    for r in tables['summary']:
        print(r['assumed_min_mm'], r['first_true_mm'], r['sufficient'], r['all_widths'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
