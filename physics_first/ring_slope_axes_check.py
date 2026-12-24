"""Can the R373 limits be transferred to arbitrary true square widths?"""
import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
from math import fsum
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_slope_axes as axis, ring_true_width as true
from . import ring_true_width_check as prior, ring_width_range_check as series
from .ring_average import SquareSource, release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import SHIFT, TrigRim, quadrature
from .ring_map_check import SETTINGS, saved_interval
from .ring_mean_bound import COUNT
from .ring_mean_bound_check import probes
from .ring_mean_modes import basis
from .ring_mixed import FLOOR, H, ORDER, rim_data, upper
from .ring_mixed_check import MID as REMAINDER, cuts
from .ring_offsets import ANGLES, DIRECTIONS, PHASES
from .ring_offsets_check import MID, add
from .ring_phase import AxisCuts
from .ring_phase_chord import interpolate, phases_near_turns
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import outlines
from .ring_width_bound import moments
from .ring_width_range import interpolation_limit

LABEL = prior.LABEL
SITES = prior.prior.SITES


def inputs():
    study.verify_manifest('r374', 41)
    refs, endpoint, sites, _, point = prior.inputs()
    return refs, endpoint, sites, point


def manufactured():
    """At zero true width the derivative for x⁶ contains a single varying fourth power."""
    center = np.array([.061, -.017])
    fourth = SquareSource.sample(center, 10, lambda p: SHIFT+p**4)
    sixth = SquareSource.sample(center, 10, lambda p: SHIFT+p**6)
    results = []
    for sign in (1, -1):
        curve = TrigRim(center, sign, np.full(64, 1.1))
        signals = axis.spectra(sixth, curve)
        null = within([axis.response(v) for v in axis.spectra(fourth, curve)], 1e-10, 'fourth power')
        arrays = [axis.response(v) for v in signals]
        limits = [axis.charges(curve, v) for v in signals]
        for phase in [(.125, .625), (.3472, .6111)]:
            points = cuts(curve, phase, AxisCuts())
            theta, weights = quadrature(points, 12)
            pos, normal = rim_data(curve, theta)
            measured = axis.split(sixth, curve, points, phase)
            for d, t in enumerate(((pos/H-phase) % 1.).T):
                p = (1+t)*t*(1-t)*(2-t)
                second = 12*t**2-12*t-2
                pred = interpolate(arrays[d], phase[d])
                for q in range(3):
                    expected = (5*H**6/4)*(weights @ (normal[:, d]*(-p+q*second/48)))
                    require(abs(expected) > 1e-8, 'sixth power probe')
                    diff = within(measured[d, q]-expected, 1e-9, 'sixth power formula')
                    limit = interpolation_limit(limits[d][q], phase[d])
                    error = within(pred[q]-expected, limit, 'sixth power interpolation')
                    results.append(dict(normal_y=sign, axis=DIRECTIONS[d], index=q, phase=phase[d],
                        expected=expected, split=measured[d, q], discrepancy=diff, estimated=pred[q],
                        error=error, limit=limit, fourth=null))
    return results


def direct_checks(source, curve, fine, limits, meta, tables, sites=SITES):
    phases = {f'prior_{j}': p for j, p in enumerate(series.POINTS)}
    phases.update(zip(('minimum', 'maximum', 'wrap'), phases_near_turns(curve), strict=True))
    phases.update(sites)
    cache = AxisCuts()
    delta = source.coefficients.copy()
    delta[:, 0, 0] += SHIFT
    moved = replace(source, coefficients=delta)
    worst = np.zeros((2, 3, 4))
    for label, phase in phases.items():
        knots = cuts(curve, phase, cache)
        value = axis.split(source, curve, knots, phase)
        alt = axis.split(source, curve, knots, phase, independent=False)
        coarse = axis.split(source, curve, knots, phase, order=8)
        drift = axis.split(moved, curve, knots, np.array(phase)+[3., -2.])
        within(drift-value, 1e-8, 'shifted derivative')
        for d, t in enumerate(phase):
            prediction = interpolate(fine[d], t)
            for q in range(3):
                limit = interpolation_limit(limits[d][q], t)
                difference = within(prediction[q]-value[d, q], limit, 'reference interpolation')
                checks = [difference]+[abs(value[d, q]-v[d, q]) for v in (alt, coarse, drift)]
                within(checks, FLOOR, 'axis probes')
                worst[d, q] = np.maximum(worst[d, q], checks)
                tables['probes'].append(dict(**meta, axis=DIRECTIONS[d], index=q, trial=label,
                    phase=t, expected=value[d, q], prediction=prediction[q], difference=difference,
                    limit=limit, alternate=checks[1], gauss=checks[2], drift=checks[3]))
    return worst


def reference_axes(o, sources, tables, sites=SITES):
    groups, budgets, analytic = {}, {}, {}
    for origin in ORIGINS:
        source, curve = sources[FINE.source, ORDER], o.curves[origin, 'fine']
        meta = dict(**o.meta(), origin=origin)
        primary = axis.spectra(source, curve)
        fine = groups[origin] = [axis.response(s) for s in primary]
        bounds = analytic[origin] = [axis.charges(curve, s) for s in primary]
        worst = direct_checks(source, curve, fine, bounds, meta, tables, sites)
        changes = {}

        def setting(name, pair, angles=ANGLES, phases=PHASES, shifted=False):
            result = changes[name] = np.zeros((2, 3))
            for d, s in enumerate(pair):
                grid = fine[d] if name == 'fine' else axis.response(s, angles, phases, shifted)
                result[d] = np.max(abs(fine[d][:, ::PHASES//phases]-grid), axis=1)
                for q, v in enumerate(grid):
                    tables['budgets'].append(dict(**meta, axis=DIRECTIONS[d], index=q, setting=name,
                        angles=angles, phases=phases, degree=s.degree, discarded=s.discarded,
                        minimum=v.min(), maximum=v.max(), change=result[d, q],
                        digest=sha256(v.astype('<f8').tobytes()).hexdigest()))

        setting('fine', primary)
        for name, setup in SETTINGS.items():
            if name != 'fine':
                setting(name, axis.spectra(sources[setup.source, ORDER], o.curves[origin, name]))
        for n in (24, 28):
            setting(f'order_{n}', axis.spectra(sources[FINE.source, n], curve))
        for n in (ANGLES//4, ANGLES//2):
            setting(f'angles_{n}', primary, angles=n)
        for n in (PHASES//4, PHASES//2):
            setting(f'phases_{n}', primary, phases=n)
        setting('independent', axis.spectra(source, curve, True), shifted=True)
        for d, q in product(range(2), range(3)):
            tables['charges'].append(dict(**meta, axis=DIRECTIONS[d], **bounds[d][q]))
            last = {k: within(changes[f'{k}_{n}'][d, q], FLOOR, 'phase '+k) for k, n in MID.items()}
            check = dict(zip(('split', 'alternate', 'gauss', 'drift'), worst[d, q], strict=True))
            alt = within(changes['independent'][d, q], FLOOR, 'independent phase')
            terms = dict(floor=FLOOR, independent=alt, **last, **check)
            budgets[origin, d, q] = dict(**meta, axis=DIRECTIONS[d], index=q, **terms,
                                         subtotal=upper(fsum(terms.values())))
    result = []
    for d in range(2):
        errors = []
        for q in range(3):
            shift = within(groups['peak'][d][q]-groups['line'][d][q], FLOOR, 'reference origin')
            details = [budgets[k, d, q] for k in ORIGINS]
            total = upper(max(row['subtotal'] for row in details)+shift)
            errors.append(total)
            tables['uncertainty'].extend(dict(**r, shift=shift, total=total) for r in details)
        result.append(series.Response(groups['peak'][d], analytic['peak'][d], errors))
    return result


def remain(o, sources, previous, tables):
    groups, parts = {}, {}
    for origin in ORIGINS:
        source, curve = sources[FINE.source, ORDER], o.curves[origin, 'fine']
        meta = dict(**o.meta(), origin=origin)
        settings = {}

        def setting(name, patch=source, rim=curve, count=COUNT, independent=False):
            data = moments(patch, rim, count, independent)
            current = settings[name] = axis.remainder(data)
            change = prior.distance(settings['fine'], current)
            for q in range(3):
                tables['refinements'].append(dict(**meta, index=q, setting=name, samples=count,
                    order=len(data.rms), degree=data.degree, minimum=current['lower'][q].min(),
                    maximum=current['upper'][q].max(), change=change[q]))

        setting('fine')
        current = groups[origin] = settings['fine']
        for name, setup in SETTINGS.items():
            if name != 'fine':
                setting(name, sources[setup.source, ORDER], o.curves[origin, name])
        for n in (24, 28):
            setting(f'order_{n}', sources[FINE.source, n])
        setting(f'samples_{COUNT//2}', count=COUNT//2)
        setting('independent', count=COUNT//2, independent=True)
        for q in range(3):
            for i in range(true.RATE+1):
                if origin == 'peak':
                    old = previous
                    center = current['center'][q, i]
                    radius = current['previous'][q, i]
                    require(np.nextafter(center-radius, -np.inf) == old.lower[q, i] and
                            np.nextafter(center+radius, np.inf) == old.upper[q, i], 'R373 limits')
                tables['remainder'].append(dict(**meta, index=q, true_index=i,
                    **{k: v[q, i] for k, v in current.items()}))
            def change(k):
                return within(prior.distance(current, settings[k])[q], FLOOR, 'remainder '+k)
            changes = {k: change(f'{k}_{v}') for k, v in REMAINDER.items()}
            terms = dict(**changes, independent=change('independent'))
            parts[origin, q] = dict(**meta, index=q, **terms, subtotal=upper(fsum(terms.values())))
    errors = []
    for q in range(3):
        shift = within(prior.distance(groups['peak'], groups['line'])[q], FLOOR, 'residual origin')
        details = [parts[k, q] for k in ORIGINS]
        old_error = previous.errors[q]
        require(old_error >= FLOOR, 'missing previous sensitivity')
        total = upper(fsum([old_error, max(v['subtotal'] for v in details), shift]))
        errors.append(total)
        tables['sensitivity'].extend(dict(**v, previous=old_error, shift=shift, total=total)
                                     for v in details)
    result = prior.Slopes(groups['peak']['lower'], groups['peak']['upper'], errors)
    return result, groups


def validate(o, groups, original, tables):
    """Check the remainder against independently observed integrals on both origins."""
    direct = {(r['origin'], r['axis'], r['trial'], r['index']): r for r in tables['probes']
              if r['side'] == o.side and r['release'] == o.label}
    for row in original['probes']:
        if row['side'] != o.side or row['release'] != o.label:
            continue
        origin, trial, q = (row[k] for k in ('origin', 'site', 'index'))
        x, z = [direct[origin, d, trial, q]['expected'] for d in DIRECTIONS]
        residual = row['rate']-(x+z)
        candidate = groups[origin]
        lo, hi = [candidate[k][q] @ basis(row['lam'], true.RATE) for k in ('lower', 'upper')]
        require(lo <= residual <= hi, 'observed residual outside bound')
        tables['reconstruction'].append(dict(**o.meta(), origin=origin, site=trial, index=q,
            lam=row['lam'], rate=row['rate'], x=x, z=z, residual=residual, lower=lo, upper=hi))


def finish_slopes(label, scale, remainders, axes, old, tables):
    remainder = dict(signed=[], slopes=[])
    controls = prior.slope_limits(label, scale, remainders, remainder)
    tables['signed'].extend(remainder['signed'])
    tables['residual_limits'].extend(remainder['slopes'])
    directions = [series.contrast(label, d, axes, scale, tables) for d in range(2)]
    result = []
    for q, ((lower, upper_bound), x, z) in enumerate(zip(controls, *directions, strict=True)):
        extra = add(x[2], z[2])
        low = add(lower, x[0], z[0])-extra
        high = add(upper_bound, x[1], z[1], extra)
        require(low.low <= high.high and low.low <= old[q][1].high and high.high >= old[q][0].low,
                'derivative enclosures disjoint')
        tables['slopes'].append(dict(release=label, index=q, **study.columns(previous_low=old[q][0],
            previous_high=old[q][1], residual_low=lower, residual_high=upper_bound,
            x_low=x[0], x_high=x[1], z_low=z[0], z_high=z[1], allowance=extra, lower=low, upper=high)))
        result.append((low, high))
    return result


def verify_direct(label, scale, slopes, original, axes, remainders, tables, sites=SITES):
    rows = {(r['side'], r['site'], r['index'], r['lam']): r['rate'] for r in original['probes']
            if r['origin'] == 'peak' and r['release'] == label}
    for (site, phase), q, lam in product(sites.items(), range(3), prior.LEVELS):
        rates = []
        for side in SIDES:
            x, z = [axes[side][d].at(t, q) for d, t in enumerate(phase)]
            r = remainders[side]
            lo, hi = [data[q] @ basis(lam, true.RATE) for data in (r.lower, r.upper)]
            value = rows[side, site, q, lam]
            require(x.low+z.low+lo-r.errors[q] <= value <= x.high+z.high+hi+r.errors[q],
                    'independent signed series')
            rates.append(Interval.around(value, r.errors[q]))
        observed = scale*(rates[0]-rates[1])
        lo, hi = slopes[q]
        require(lo.low <= observed.low <= observed.high <= hi.high, 'site derivative enclosure')
        tables['checks'].append(dict(release=label, site=site, index=q, lam=lam, **study.columns(
            facing=rates[0], far=rates[1], probe=observed, lower=lo, upper=hi)))


def repeat(original):
    for name, data in original.items():
        for row, previous in zip(data, read('r373/'+name+'.csv'), strict=True):
            require({k: str(v) for k, v in row.items()} == previous, 'changed R373 '+name)


def original_tables():
    return {k: [] for k in ('controls', 'budgets', 'uncertainty', 'probes', 'integrals',
        'checks', 'validation', 'slopes', 'signed', 'margins', 'conditions', 'rectangles', 'summary')}


def new_tables():
    return {k: [] for k in ('remainder', 'refinements', 'sensitivity', 'budgets', 'charges',
        'probes', 'uncertainty', 'reconstruction', 'signed', 'residual_limits', 'sectors', 'ranges',
        'slopes', 'checks', 'margins', 'conditions', 'rectangles', 'summary')}


def run(folder: Path):
    refs, endpoint, sites, point = inputs()
    folder.mkdir()
    checks = dict(modes=prior.verify_modes(), disk=prior.manufactured(), geometry=[], direct=[], patches=[])
    tests = manufactured()
    original, tables = original_tables(), new_tables()
    previous, limits, axes = {}, {}, {}
    for o in outlines(refs, LABEL, checks):
        sources = release_patches(o, FINE.source)
        checks['patches'].append(probes(o, sources))
        previous[o.side] = prior.measure(o, sources, original)
        limits[o.side], groups = remain(o, sources, previous[o.side], tables)
        print(o.side, 'residual controls verified', flush=True)
        axes[o.side] = reference_axes(o, sources, tables)
        validate(o, groups, original, tables)
        print(o.side, 'reference axes verified', flush=True)
    require(json.dumps(checks, allow_nan=False, indent=2)+'\n' ==
            (EVIDENCE/'r373/controls.json').read_text(), 'previous derivative checks')
    save_json(folder/'controls.json', dict(disk=tests, repeated='r373/controls.json'))
    scale = study.PERCENT*refs.factor/saved_interval(refs.exact[LABEL], 'effect')
    old = prior.slope_limits(LABEL, scale, previous, original)
    prior.endpoint_checks(sites, point, original)
    validation = prior.value_sensitivity(LABEL, scale, original)
    prior.margins(LABEL, endpoint, old, original, validation)
    prior.rectangles(LABEL, original['margins'], original)
    repeat(original)
    slopes = finish_slopes(LABEL, scale, limits, axes, old, tables)
    verify_direct(LABEL, scale, slopes, original, axes, limits, tables)
    prior.margins(LABEL, endpoint, slopes, tables, validation)
    prior.rectangles(LABEL, tables['margins'], tables)
    require(tuple(map(len, tables.values()))[:16] ==
        (384, 156, 12, 384, 24, 336, 24, 144, 96, 3, 384, 6, 3, 36, 6, 96)
        and len(tables['summary']) == len(prior.ASSUMED), 'slope inventory')
    write_csv(folder/'differences.csv', axis.differences()[1])
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)
    for r in tables['slopes']:
        print(r['index'], r['low_lower'], r['high_upper'], r['sign_lower'], r['sign_upper'])
    for r in tables['summary']:
        print(r['assumed_min_mm'], r['first_true_mm'], r['sufficient'], r['all_widths'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
