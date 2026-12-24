"""Check the fixed full-cell correction at the existing 9 mm gap, at release only."""
import argparse
from dataclasses import replace
import json
from pathlib import Path

import numpy as np

from . import ring_gap_readings as direct, ring_grid_check as grid
from . import ring_mean_direct_check as archived, ring_phase_chord as chord
from . import ring_slope_axes as axis, ring_slope_axes_check as signed
from . import ring_true_width as true, ring_true_width_check as initial
from .ring_average import release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_gap_remainder import check_sums, measure
from .ring_gap_width import FULL, LABEL, Transfer, endpoint, phase_value, validation
from .ring_grid import SHIFT, analytic
from .ring_map_check import saved_interval
from .ring_mean_bound_check import probes
from .ring_mean_modes import basis
from .ring_mixed import FLOOR, H, ORDER
from .ring_mixed_check import cuts
from .ring_offsets import DIRECTIONS, PHASES
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_reconstruct import reconstruction
from .ring_sides import SIDES
from .ring_slope_verify import centered
from .ring_thresholds import write_csv
from .ring_transfer import outlines


def inputs():
    grid.verify_manifest('r375', 58)
    refs, cases, *_ = archived.inputs()
    start = endpoint(refs)
    require([case.name for case in cases[LABEL]] == ['lower', 'upper', 'narrow', 'wide'],
            'R365 inventory')
    for path, data in [('r373/modes', true.catalogue()[2]),
                       ('r373/coefficients', true.catalogue()[3]),
                       ('r373/weights', true.product_matrix()[1]),
                       ('r374/differences', axis.differences()[1])]:
        for row, old in zip(data, read(path+'.csv'), strict=True):
            require({k: str(v) for k, v in row.items()} == old, 'changed '+path)
    return refs, cases[LABEL], start


def manufactured():
    checks = dict(modes=initial.verify_modes(), disk=initial.manufactured(),
                  axes=signed.manufactured(), affine=analytic(reconstruction(1.)),
                  geometry=[], direct=[], patches=[], max_relative_level=0.)
    old = json.loads((EVIDENCE/'r373/controls.json').read_text())
    latest = json.loads((EVIDENCE/'r374/controls.json').read_text())
    require(checks['modes'] == old['modes'] and checks['disk'] == old['disk']
            and checks['axes'] == latest['disk'], 'manufactured controls')
    return checks


def geometry(o, tables):
    """Check how much angle can touch the periodic seam, including at tangencies."""
    for origin in ORIGINS:
        curve = o.curves[origin, 'fine']
        guard = chord.projection_guard(curve)
        meta = dict(**o.meta(), origin=origin)
        tables['geometry'].append(dict(**meta, **guard))
        for name, phase in zip(('minimum', 'maximum', 'wrap'),
                               chord.phases_near_turns(curve), strict=True):
            for d, t in enumerate(phase):
                start = np.floor(t*PHASES)/PHASES
                length = chord.angular_length(curve, d, start)
                require(0 < length <= guard['length'], 'angular projection')
                tables['lengths'].append(dict(**meta, axis=DIRECTIONS[d], trial=name,
                    phase=start, measure=length, limit=guard['length']))


def centered_checks(o, source, groups, sites, tables):
    """Directly integrate the centered product instead of relying on subtraction alone."""
    raw = {(r['origin'], r['site']): r['residual'] for r in tables['reconstruction']
           if r['side'] == o.side and r['index'] == FULL and r['lam'] == 0.}
    for origin in ORIGINS:
        curve, cache = o.curves[origin, 'fine'], AxisCuts()
        center, radius = (groups[origin][k][FULL, 0] for k in ('center', 'radius'))
        for site, phase in sites.items():
            points = cuts(curve, phase, cache)
            a, b = [centered(source, curve, points, phase, 12, alt)[FULL] for alt in (False, True)]
            value = raw[origin, site]-center
            error = within([a-b, a-value, b-value], FLOOR, 'centered integration')
            within([a, b, value], radius, 'zero-width interaction')
            tables['centered'].append(dict(**o.meta(), origin=origin, site=site, radius=radius,
                reconstructed=value, centered=a, independent=b, discrepancy=error))


def interior(source, curve, phase, lam):
    """Independent split values for the two intermediate widths recorded in R365."""
    points = cuts(curve, phase, AxisCuts())
    delta = source.coefficients.copy()
    delta[:, 0, 0] += SHIFT
    moved = replace(source, coefficients=delta)

    def value(patch=source, position=phase, order=12, alternate=False):
        return true.split(patch, curve, points, position, lam, order, alternate)[0, FULL]

    v = value()
    return dict(net=v, net_alternate=within(v-value(alternate=True), FLOOR, 'value projection'),
        net_gauss=within(v-value(order=8), FLOOR, 'value quadrature'),
        net_drift=within(v-value(moved, np.array(phase)+[3., -2.]), 1e-8, 'drift and periodicity'))


def check_values(o, source, cases, measurements, raw, tables):
    split = {(r['origin'], r['site'], r['lam']): r for r in raw['probes']
             if r['side'] == o.side and r['index'] == FULL}
    for origin in ORIGINS:
        for case in cases:
            for sample in direct.trials(case):
                lam = sample.ratio**2
                if lam in (0., 1.):
                    row = split[origin, case.name, lam]
                else:
                    row = interior(source, o.curves[origin, 'fine'], sample.phase, lam)
                actual = measurements[case.name, sample.width]
                diff = within(row['net']-actual.value, FLOOR, 'direct net')
                require(actual.low <= row['net'] <= actual.high, 'outside direct sensitivity')
                tables['values'].append(dict(**o.meta(), origin=origin, **sample.meta(),
                    index=FULL, lam=lam, net=row['net'], difference=diff,
                    **{k: row[k] for k in ('net_alternate', 'net_gauss', 'net_drift')},
                    **grid.columns(observed=actual)))


def check_rates(scale, sites, slopes, axes, limits, raw, tables):
    """Check the signed rates on each common grid, including the two off-knot sites."""
    measured = {(r['side'], r['site'], r['lam']): r['rate'] for r in raw['probes']
                if r['origin'] == 'peak' and r['index'] == FULL}
    for site, phase in sites.items():
        for lam in initial.LEVELS:
            rates = []
            for side in SIDES:
                x, z = [phase_value(a, t) for a, t in zip(axes[side], phase, strict=True)]
                r = limits[side]
                lo, hi = [data[FULL] @ basis(lam, true.RATE) for data in (r.lower, r.upper)]
                v = measured[side, site, lam]
                error = r.errors[FULL]
                require(x.low+z.low+lo-error <= v <= x.high+z.high+hi+error,
                        'signed independent rate')
                rates.append(Interval.around(v, error))
            contrast = scale*(rates[0]-rates[1])
            low, high = slopes
            require(low.low <= contrast.low <= contrast.high <= high.high, 'signed slope range')
            tables['checks'].append(dict(release=LABEL, site=site, index=FULL, lam=lam,
                **grid.columns(facing=rates[0], far=rates[1], probe=contrast,
                               lower=low, upper=high)))


def compare_values(rule, observations):
    result = []
    for r in observations:
        lo, hi = rule.limits(r['lam'])
        measured = saved_interval(r, 'pct')
        require(lo.low <= measured.low <= measured.high <= hi.high, 'direct interval outside limits')
        result.append(dict(release=LABEL, case=r['case'], width_mm=r['width_mm'], lam=r['lam'],
            decision=r['decision'], above=measured.low-lo.low, below=hi.high-measured.high,
            **grid.columns(lower=lo, upper=hi, measured=measured)))
    return result


def run(folder: Path):
    refs, cases, start = inputs()
    sites = {case.name: case.phase for case in cases}
    scale = saved_interval(start, 'scale')
    folder.mkdir()
    controls = manufactured()
    raw, tables = signed.original_tables(), signed.new_tables()
    measurements = {k: [] for k in direct.TABLES}
    tables.update(geometry=[], lengths=[], centered=[], values=[], original_sums=[])
    earlier, limits, axes, nets = {}, {}, {}, {}
    for o in outlines(refs, LABEL, controls):
        geometry(o, tables)
        sources = release_patches(o, FINE.source)
        source = sources[FINE.source, ORDER]
        controls['patches'].append(probes(o, sources))
        earlier[o.side] = initial.measure(o, sources, raw, sites)
        limits[o.side], groups = measure(o, sources, earlier[o.side], tables)
        print(o.side, 'two residual enclosures and derivative integrals verified', flush=True)
        axes[o.side] = signed.reference_axes(o, sources, tables, sites)
        signed.validate(o, groups, raw, tables)
        centered_checks(o, source, groups, sites, tables)
        print(o.side, 'signed phase responses and centered products verified', flush=True)
        nets[o.side] = direct.measure(o, source, cases, controls, measurements)
        check_values(o, source, cases, nets[o.side], raw, tables)
        print(o.side, 'direct and split measurements verified', flush=True)

    old = json.loads((EVIDENCE/'r364/controls.json').read_text())
    for k in ('geometry', 'direct', 'patches'):
        prior = [r for r in old[k] if r['release'] == LABEL]
        require(json.loads(json.dumps(controls[k], allow_nan=False)) == prior, 'changed R364 '+k)
    direct.compare(refs, cases, nets, measurements)
    coarse = initial.slope_limits(LABEL, scale, earlier, raw)
    slopes = signed.finish_slopes(LABEL, scale, limits, axes, coarse, tables)[FULL]
    check_rates(scale, sites, slopes, axes, limits, raw, tables)
    # R373 and R374 process a vector of three controls internally. Only 11
    # enters this comparison. No interpolation or search in assumed width.
    for name, group in raw.items():
        if group:
            tables['initial_'+name] = group
    for name, group in list(tables.items()):
        if group and 'index' in group[0]:
            tables[name] = [r for r in group if r['index'] == FULL]
    controls['intermediate_shortfalls'] = check_sums(tables['remainder'])
    tables['validation'], extra = validation(scale, tables['values'],
                                             tables['initial_probes']+tables['values'])
    rate, = tables['slopes']
    rule = Transfer.from_rows(start, rate, extra)
    tables['endpoint'] = [start]
    tables['conditions'] = rule.conditions()
    tables['comparison'] = compare_values(rule, measurements['observations'])
    summary = rule.summary(measurements['observations'])
    tables['summary'] = [summary]
    tables.update({'direct_'+k: v for k, v in measurements.items()})
    expected = dict(initial_controls=128, initial_probes=64, initial_integrals=16,
                    initial_budgets=52, initial_uncertainty=4, initial_signed=32, initial_slopes=1,
                    original_sums=128, remainder=128, refinements=52, sensitivity=4, budgets=128, charges=8, probes=120,
                    uncertainty=8, reconstruction=64, signed=32, residual_limits=1, sectors=128,
                    ranges=2, slopes=1, checks=16, geometry=4, lengths=24, centered=16, values=40,
                    endpoint=1, validation=2, conditions=4, comparison=10, summary=1,
                    direct_nodes=20, direct_budgets=528, direct_uncertainty=192, direct_rims=24,
                    direct_charged=20, direct_matched=4, direct_observations=10)
    nonempty = {name: len(rows) for name, rows in tables.items() if rows}
    require(nonempty == expected, 'R375 inventory '+str(nonempty))
    for name in expected:
        write_csv(folder/(name+'.csv'), tables[name])
    save_json(folder/'controls.json', controls)
    print('tables', len(expected), 'rate', rule.d.low, rule.e.high, rule.d.sign, rule.e.sign)
    for row in tables['conditions']:
        print(row['side'], row['true_mm'], row['slack'], row['resolved'])
    print('all positions', summary['low_all'], summary['high_all'], summary['enclosure'])
    print('observations', summary['controls'], 'measured misses', summary['measured_misses'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
