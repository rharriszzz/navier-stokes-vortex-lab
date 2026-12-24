"""Tighten between-knot control without changing the R370 knot data or removing errors."""
import argparse
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
import json
from math import acos, fsum
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_phase_chord as chord, ring_width_range_check as prior
from .ring_average import release_patches
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import SHIFT, TrigRim
from .ring_map_check import saved_interval
from .ring_mean_bound_check import probes
from .ring_mixed import FLOOR, H, ORDER, upper
from .ring_mixed_check import cuts
from .ring_offsets import DIRECTIONS, PHASES
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_thresholds import write_csv
from .ring_transfer import outlines
from .ring_width_bound import split
from .ring_width_range import charges, interpolation_limit, responses, spectra

LABEL = prior.LABEL
TRIALS = ('minimum', 'maximum', 'wrap')


def circle_length(center, radius, phase, count=PHASES):
    """Angular measure under x = center + radius cos θ across translated bins."""
    lo = int(np.floor((center-radius)/H-phase))-1
    hi = int(np.ceil((center+radius)/H-phase))+1
    def angle(t):
        return acos(max(-1., min(1., (H*t-center)/radius)))
    return fsum(2*(angle(i+phase)-angle(i+phase+1/count)) for i in range(lo, hi+1))


def manufactured():
    center = np.array([.061, -.017])
    data = []
    for sign, radius in product((1, -1), (1.1, 1.7)):
        c = TrigRim(center, sign, np.full(64, radius))
        guard = chord.projection_guard(c)
        for name, p in zip(TRIALS, chord.phases_near_turns(c), strict=True):
            for d, t in enumerate(p):
                phase = np.floor(t*PHASES)/PHASES
                measured = chord.angular_length(c, d, phase)
                analytic = circle_length(center[d], radius, phase)
                discrepancy = within(measured-analytic, 1e-9, 'circular projection')
                require(0 < analytic <= guard['length'], 'circle bin length')
                data.append(dict(normal_y=sign, radius=radius, axis=DIRECTIONS[d], bin=name,
                                 phase=phase, direct=measured, analytic=analytic,
                                 discrepancy=discrepancy, bound=guard['length']))
    return data


def verify_results(old, names):
    for key in names:
        expected = read('r370/'+key+'.csv')
        require(len(expected) == len(old[key]), 'previous inventory '+key)
        for r, ref in zip(old[key], expected, strict=True):
            require({k: '' if v is None else str(v) for k, v in r.items()} == ref, 'changed R370 '+key)


def independent(source, curve, grids, bounds, meta, tables):
    delta = source.coefficients.copy()
    delta[:, 0, 0] += SHIFT
    moved = replace(source, coefficients=delta)
    worst = np.zeros((2, 3, 4))
    extras = chord.phases_near_turns(curve)
    names = [f'prior_{i}' for i in range(len(prior.POINTS))]+list(TRIALS)
    cache = AxisCuts()
    for name, phase in zip(names, (*prior.POINTS, *extras), strict=True):
        knots = cuts(curve, phase, cache)
        def measure(patch, location, order=12, alternate=True):
            return split(patch, curve, knots, location, order, alternate)[:, 1:3].T
        direct = measure(source, phase)
        gauss = abs(direct-measure(source, phase, 8))
        alt = abs(direct-measure(source, phase, alternate=False))
        drift = abs(direct-measure(moved, np.array(phase)+[3., -2.]))
        within(drift, 1e-8, 'periodic drift')
        for d, t in enumerate(phase):
            estimates = chord.interpolate(grids[d], t)
            left = int(t*PHASES) % PHASES
            weight = t*PHASES-left
            for q in range(3):
                limit = interpolation_limit(bounds[d][q], t)
                diff = within(estimates[q]-direct[d, q], limit, 'phase chord')
                components = [diff, gauss[d, q], alt[d, q], drift[d, q]]
                within(components, FLOOR, 'chord numerical controls')
                worst[d, q] = np.maximum(worst[d, q], components)
                tables['probes'].append(dict(**meta, axis=DIRECTIONS[d], index=q, trial=name,
                    phase=t, left=left, weight=weight, first=grids[d][q, left],
                    second=grids[d][q, (left+1) % PHASES], estimate=estimates[q], direct=direct[d, q],
                    difference=diff, limit=limit, gauss=gauss[d, q], alternate=alt[d, q],
                    drift=drift[d, q]))
    return worst


def sharpen(o, sources, previous, tables):
    old = prior.two_axes(o, sources, previous)
    source = sources[FINE.source, ORDER]
    allowance, probes_by_origin = {}, {}
    changes = {(r['origin'], r['axis'], r['index']): r for r in previous['uncertainty']
               if r['side'] == o.side}
    for origin in ORIGINS:
        meta = dict(**o.meta(), origin=origin)
        curve = o.curves[origin, 'fine']
        guard = chord.projection_guard(curve)
        tables['geometry'].append(dict(**meta, **guard))
        for k, v in enumerate(curve.c):
            tables['harmonics'].append(dict(**meta, k=k, real=v.real, imag=v.imag))
        for name, phase in zip(TRIALS, chord.phases_near_turns(curve), strict=True):
            for d, t in enumerate(phase):
                start = np.floor(t*PHASES)/PHASES
                length = chord.angular_length(curve, d, start)
                require(0 < length <= guard['length'], 'angular projection bin')
                tables['lengths'].append(dict(**meta, axis=DIRECTIONS[d], trial=name, phase=start,
                    measure=length, limit=guard['length']))
        spec = spectra(source, curve)
        arrays = [responses(v) for v in spec]
        limits = allowance[origin] = []
        for d, axis in enumerate(DIRECTIONS):
            if origin == 'peak':
                require(np.array_equal(arrays[d], old[d].values), 'phase samples changed')
            earlier = charges(curve, spec[d])
            rows = chord.charges(spec[d], guard, earlier)
            limits.append(rows)
            for row in rows:
                tables['charges'].append(dict(**meta, axis=axis, **row))
        probes_by_origin[origin] = independent(source, curve, arrays, limits, meta, tables)

    updated = []
    for d, axis in enumerate(DIRECTIONS):
        errors = []
        for q in range(3):
            details = []
            for origin in ORIGINS:
                old_row = changes[origin, axis, q]
                split_error, gauss, alt, drift = probes_by_origin[origin][d, q]
                extra = dict(split=max(0., split_error-old_row['split']),
                             gauss=max(0., gauss-old_row['gauss']),
                             drift=max(0., drift-old_row['drift']), alternate=alt)
                subtotal = upper(fsum([old_row['subtotal'], *extra.values()]))
                details.append(dict(**o.meta(), origin=origin, axis=axis, index=q,
                    previous=old_row['subtotal'], **extra, subtotal=subtotal))
            shift = changes['peak', axis, q]['shift']
            total = upper(max(r['subtotal'] for r in details)+shift)
            require(total >= old[d].error[q], 'lost numerical sensitivity')
            tables['uncertainty'].extend(dict(**r, shift=shift, total=total) for r in details)
            errors.append(total)
        updated.append(prior.Response(old[d].values, allowance['peak'][d], errors))
    return old, updated


def run(folder: Path):
    study.verify_manifest('r371', 147)
    refs, interaction, sites, compared, matched = prior.inputs()
    folder.mkdir()
    previous = {k: [] for k in ('budgets', 'charges', 'probes', 'uncertainty', 'sectors', 'ranges',
                                 'bounds', 'crossings', 'decisions')}
    tables = {k: [] for k in ('geometry', 'harmonics', 'lengths', 'charges', 'probes', 'uncertainty',
        'ranges', 'bounds', 'crossings', 'decisions', 'axis_checks', 'rims', 'checks', 'endpoints',
        'matched', 'comparison', 'sectors')}
    checks = dict(disk=prior.manufactured(), geometry=[], direct=[], patches=[])
    circles = manufactured()
    old, axes = {}, {}
    for o in outlines(refs, LABEL, checks):
        sources = release_patches(o, FINE.source)
        checks['patches'].append(probes(o, sources))
        old[o.side], axes[o.side] = sharpen(o, sources, previous, tables)
        print(o.side, 'verified lengths and all interpolations', flush=True)
    require(json.dumps(checks, allow_nan=False, indent=2)+'\n' ==
            (EVIDENCE/'r370/controls.json').read_text(), 'previous controls')
    save_json(folder/'controls.json', dict(circles=circles, repeated='r370/controls.json'))
    base = refs.exact[LABEL]
    scale = study.PERCENT*refs.factor/saved_interval(base, 'effect')
    for data, output in [(old, previous), (axes, tables)]:
        contributions = [prior.contrast(LABEL, d, data, scale, output) for d in (0, 1)]
        controls = prior.enclose(LABEL, base, interaction, contributions, output)
        prior.decisions_for(controls, output)
    verify_results(previous, previous)
    require(tables.pop('sectors') == previous['sectors'], 'changed phase extrema')
    prior.verify_sites(refs, sites, compared, axes, controls, tables)
    prior.verify_endpoints(controls, matched, tables)
    for a, b in zip(previous['decisions'], tables['decisions'], strict=True):
        m = saved_interval(a, 'margin')
        n = saved_interval(b, 'margin')
        tables['comparison'].append(dict(assumed_mm=a['assumed_mm'], previous=a['decision'],
            current=b['decision'], **study.columns(old=m, new=n, difference=n-m)))
    require(tuple(map(len, tables.values())) ==
            (4, 260, 24, 24, 264, 24, 6, 3, 3, 501, 36, 18, 9, 10, 1, 501), 'chord inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)
    for name in ('lengths', 'charges', 'probes'):
        key = dict(lengths='measure', charges='between', probes='difference')[name]
        print(name, max(r[key] for r in tables[name]))
    for r in tables['crossings']:
        print(r['test'], r['lower_mm'], r['upper_mm'], r['boundary'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
