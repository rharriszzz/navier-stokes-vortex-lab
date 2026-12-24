"""End-to-end checks of the signed estimates at predicted extrema and off both meshes."""
import argparse
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_mean_range_check as prior
from .ring_average import SquareSource
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import GAPS, analytic
from .ring_map_check import saved_interval
from .ring_mean_bound import PARTS, split
from .ring_mean_direct import grids_for, readings
from .ring_mixed import FLOOR, ORDER
from .ring_mixed_check import cuts
from .ring_offsets import DIRECTIONS
from .ring_offsets_check import add
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_radius_check import read, save_json
from .ring_reconstruct import controls, reconstruction
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import integrate_grid, outlines
from .ring_transfer_check import agreement
from .ring_windows import add_allowance


def inputs():
    study.verify_manifest('r365', 60)
    refs = prior.inputs()[0]
    old = {r['release']: r for r in read('r364/comparison.csv')}
    parts = {(r['release'], r['side']): r for r in read('r363/rims.csv')}
    axes = {(r['release'], r['axis']): r for r in read('r364/ranges.csv')
            if r['width_index'] == '16'}
    widths = {r['release']: r for r in read('r364/widths.csv') if r['width_index'] == '16'}
    require(tuple(old) == GAPS and len(parts) == len(axes) == 6, 'range inventory')
    cases = {k: readings(k, read('r364/sectors.csv')) for k in GAPS}
    for label in GAPS:
        ref = old[label]
        require(ref['decision'] == 'sufficient' and
                saved_interval(ref, 'base') == saved_interval(refs.exact[label], 'pct'),
                'R364 reference')
        for key in ('lower', 'upper'):
            require(saved_interval(ref, key) == saved_interval(widths[label], key), 'end widths')
    return refs, cases, old, parts, axes, widths


def components(o, source, case, cache, meta, raw, old, tables):
    # The alternate path integrates means of modes directly. Its integration
    # points are on the rim rather than on the physical measurement grid.
    values, changes = [], []
    for origin in ORIGINS:
        curve = o.curves[origin, 'fine']
        knots = cuts(curve, case.phase, cache)
        def evaluate(n, separate):
            return split(source, curve, knots, case.phase, case.ratio, n, separate)
        final = evaluate(12, True)
        order = abs(final-evaluate(8, True))
        alternate = abs(final-evaluate(12, False))
        within([order, alternate], FLOOR, 'independent split')
        values.append(final)
        changes.append(FLOOR+order+alternate)
        for i, name in enumerate(PARTS):
            tables['terms'].append(dict(**meta, origin=origin, term=name, value=final[i],
                refinement=order[i], alternate=alternate[i], subtotal=changes[-1][i]))
    shift = abs(values[0]-values[1])
    within(shift, FLOOR, 'split origins')
    charge = np.maximum(*changes)+shift
    result = {k: Interval.around(v, c) for k, v, c in zip(PARTS, values[0], charge, strict=True)}
    agreement(result['constant'], saved_interval(old, 'constant'), FLOOR, 'R363 constant')
    require(abs(result['mixed']).high <= float(old['high_mixed']), 'R363 mixed bound')
    rebuilt = add(o.net, *result.values())
    difference = agreement(rebuilt, raw, 6*FLOOR, 'independent net')
    tables['sides'].append(dict(**meta, **study.columns(base=o.net, **result, rebuilt=rebuilt,
                                                        direct=raw, discrepancy=difference)))
    return result, rebuilt


def measure(o, cases, old, tables, checks):
    source = SquareSource.release(o.center, ORDER, o.labs[FINE.source])
    cache = AxisCuts()
    result = {}
    for case in cases:
        meta = dict(**o.meta(), **case.meta())
        grids, record = grids_for(o, source, case)
        tables['nodes'].append(dict(**meta, **record))
        raw = integrate_grid(o, grids, meta, cache, checks, tables)
        extra = record['allowance']
        values = {k: add_allowance(x, extra) for k, x in raw.items()}
        summary = study.side_summary(values, o.net, o.labs[FINE.source].release)
        tables['charged'].append(dict(**meta, allowance=extra, **summary))
        net = values['net']
        pieces, rebuilt = components(o, source, case, cache, meta, net, old, tables)
        result[case.name] = net, pieces, rebuilt
    return result


def compare(refs, label, case, nets, old, axes, width, tables):
    meta = dict(release=label, **case.meta())
    (a, first, left), (b, second, right) = [nets[k][case.name] for k in SIDES]
    reference = refs.exact[label]
    row = study.compare(a, b, refs.factor, reference)
    tables['comparison'].append(dict(**meta, **row))
    corrected = refs.factor*(left-right)
    observed = saved_interval(row, 'estimate')
    diff = agreement(corrected, observed, 12*FLOOR*refs.factor.high, 'corrected measurement')
    pct = saved_interval(row, 'pct')
    lower = saved_interval(old, 'lower')
    upper = saved_interval(old, 'upper')
    require(pct.low >= lower.low and pct.high <= upper.high, 'outside R364')
    scale = study.PERCENT*refs.factor/saved_interval(row, 'effect')
    change = {k: scale*(first[k]-second[k]) for k in PARTS}
    rebuilt = add(saved_interval(old, 'base'), *change.values())
    delta = agreement(rebuilt, pct, 12*FLOOR*abs(scale).high, 'percentage')
    tables['checks'].append(dict(**meta, **study.columns(rebuilt=corrected, observed=observed,
        discrepancy=diff, **change, rebuilt_pct=rebuilt, direct_pct=pct, closure=delta,
        lower=lower, upper=upper, above=pct-lower, below=upper-pct),
        clearance_low=pct.low-lower.low, clearance_high=upper.high-pct.high))
    if case.ratio == 1.:
        high = case.name == 'upper'
        for axis in DIRECTIONS:
            limits = axes[label, axis]
            prediction = saved_interval(limits, 'minimum' if high else 'maximum')
            measured = first[axis]-second[axis]
            allowance = float(limits['trapezoid'])+float(limits['assignment'])
            padded = add_allowance(prediction, allowance)
            gap = agreement(measured, padded, allowance+float(limits['uncertainty']), 'axis extremum')
            tables['extrema'].append(dict(**meta, axis=axis, allowance=allowance,
                **study.columns(knot=prediction, padded=padded, actual=measured, discrepancy=gap)))
        target = saved_interval(width, 'high_knots' if high else 'low_knots')
        combined = add(target, change['mixed'])
        closure = agreement(combined, pct, 12*FLOOR*abs(scale).high, 'signed prediction')
        tables['predicted'].append(dict(**meta, **study.columns(prediction=target, mixed=change['mixed'],
            combined=combined, observed=pct, closure=closure)))


def run(folder: Path):
    refs, cases, old, parts, axes, widths = inputs()
    folder.mkdir()
    tables = {k: [] for k in ('nodes', 'budgets', 'uncertainty', 'rims', 'charged', 'terms', 'sides',
                              'comparison', 'checks', 'extrema', 'predicted')}
    checks = dict(geometry=[], direct=[], max_relative_level=0., polynomial=controls(),
                  affine=[analytic(reconstruction(w)) for w in (3/8, 15/16, 1.)])
    save_json(folder/'controls.json', checks)
    for label in GAPS:
        nets = {}
        for o in outlines(refs, label, checks):
            nets[o.side] = measure(o, cases[label], parts[label, o.side], tables, checks)
            print(label, o.side, 'direct and independent', flush=True)
            save_json(folder/'controls.json', checks)
        for case in cases[label]:
            compare(refs, label, case, nets, old[label], axes, widths[label], tables)
            r = tables['comparison'][-1]
            print(label, case.name, r['decision'], r['pct'], r['high_abs_pct'], flush=True)
        for name, rows in tables.items():
            write_csv(folder/(name+'.csv'), rows)
    require(tuple(map(len, tables.values())) == (24, 528, 192, 24, 24, 192, 24, 12, 12, 12, 6),
            'direct inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
