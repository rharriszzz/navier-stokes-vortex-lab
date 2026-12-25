"""Bound point readings at every common shift for the fixed 0.500 mm inverse."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
import json
from pathlib import Path

from . import ring_gap_point_axes as axes, ring_gap_point_readings as direct
from . import ring_gap_width_check as prior, ring_grid_check as grid
from .ring_average import release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_gap_point import cost, strict_test, total, width_limits
from .ring_gap_point_control import manufactured
from .ring_gap_width import FULL, LABEL, selected, single
from .ring_map_check import saved_interval
from .ring_mean_bound_check import probes
from .ring_mixed import FLOOR, H, ORDER, upper
from .ring_offsets import DIRECTIONS
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import outlines
from .ring_transfer_check import agreement
from .ring_width_bound import PARTS


def check_values(o, cases, moments, series, nets, tables):
    """Check the complete signed flux three ways at the four prior positions."""
    parts = {(r['trial'], r['origin'], r['part']): r for r in tables['parts']
             if r['side'] == o.side}
    archived = {(r['case'], r['origin']): float(r['net'])
                for r in selected('r375/values', side=o.side, lam=0., index=FULL)}
    result = {}
    for case in cases:
        name = case.name
        observed = nets[name]
        for origin in ORIGINS:
            rows = [parts[name, origin, k] for k in PARTS]
            center = sum((F(row['direct']) for row in rows), F(o.net.value))
            diff = upper(abs(center-F(observed.value)))
            previous = upper(abs(center-F(archived[name, origin])))
            require(F(observed.low) <= center <= F(observed.high), 'direct net outside sensitivity')
            changes = {key: cost(*(r[key] for r in rows)) for key in axes.CHECKS}
            within([diff, previous, *changes.values()], FLOOR, 'complete split comparison')
            tables['values'].append(dict(**o.meta(), case=name, origin=origin, value=float(center),
                difference=diff, previous=previous, **changes, **grid.columns(observed=observed)))
        split = {}
        for k in PARTS:
            a, b = (parts[name, origin, k] for origin in ORIGINS)
            shift = within(a['direct']-b['direct'], FLOOR, 'split origins')
            error = cost(max(a['subtotal'], b['subtotal']), shift)
            split[k] = Interval.around(a['direct'], error)
        agreement(split['constant'], moments['constant'], FLOOR, 'constant check')
        require(abs(split['mixed']).high <= moments['mixed'].high, 'mixed check')
        x, z = [s.at(t) for s, t in zip(series, case.phase, strict=True)]
        for key, v in zip(DIRECTIONS, (x, z), strict=True):
            agreement(v, split[key], FLOOR, 'check '+key)
        integrated = total(o.net, *split.values())
        predicted = total(o.net, moments['constant'], x, z, split['mixed'])
        agreement(integrated, observed, 6*FLOOR, 'integrated flux')
        delta = agreement(predicted, observed, 6*FLOOR, 'predicted flux')
        tables['components'].append(dict(**o.meta(), case=name, **grid.columns(
            base=o.net, **split, from_x=x, from_z=z, integrated=integrated,
            predicted=predicted, observed=observed, discrepancy=delta)))
        result[name] = predicted
    return result


def validation(scale, old, tables):
    """Retain the R375 check and add the new value discrepancies separately."""
    rows = []
    for side in SIDES:
        values = [r for r in tables['values'] if r['side'] == side]
        charges = {k: max(r[k] for r in values) for k in ('difference', 'previous', *axes.CHECKS)}
        rows.append(dict(release=LABEL, side=side, **charges, subtotal=cost(*charges.values())))
    require(old.value == 0., 'invalid validation interval')
    new = upper(F(abs(scale).high)*sum(F(r['subtotal']) for r in rows))
    extra = cost(old.error, new)
    tables['validation'].extend(dict(**r, prior_pct=old.error, new_pct=new, total_pct=extra)
                                for r in rows)
    return Interval.around(0., extra)


def point_limits(refs, rims, series, old, tables):
    reference = refs.exact[LABEL]
    base = saved_interval(reference, 'pct')
    effect = saved_interval(reference, 'effect')
    scale = grid.PERCENT*refs.factor/effect
    require(effect.sign == scale.sign == 'negative' and refs.factor.sign == 'positive',
            'physical references')
    front, back = (rims[k] for k in SIDES)
    constant = scale*(front['constant']-back['constant'])
    mixed = abs(scale)*total(front['mixed'], back['mixed'])
    raw = abs(scale)*total(front['uncentered'], back['uncentered'])
    x, z = [axes.contrast(d, series, scale, tables) for d in (0, 1)]
    left, right = [total(base, constant, x[j], z[j]) for j in (0, 1)]
    allowance = total(mixed, x[2], z[2])
    extra = validation(scale, old, tables)
    lo = total(left, extra, subtract=(allowance,))
    hi = total(right, extra, allowance)
    tables['bounds'].append(dict(release=LABEL, true_mm=0., assumed_mm=H, **grid.columns(
        factor=refs.factor, effect=effect, scale=scale, base=base, constant=constant, raw=raw,
        mixed=mixed, x_charge=x[2], z_charge=z[2], low_knots=left, high_knots=right,
        allowance=allowance, validation=extra, lower=lo, upper=hi)))
    return lo, hi


def decide(refs, rule, point, rebuilt, tables):
    square = rule.limits(1.)
    rates = (rule.d, rule.e)
    old = rule.limits(0.)
    all_widths = width_limits(point, square, rates)
    prior_sites = selected('r375/direct_observations')
    for sample in prior_sites:
        observation = saved_interval(sample, 'pct')
        require(all_widths[0].low <= observation.low <= observation.high <= all_widths[1].high,
                'earlier observation outside overall limits')
    for sample in tables['direct_observations']:
        name = sample['case']
        pct = saved_interval(sample, 'pct')
        estimate = refs.factor*(rebuilt['facing'][name]-rebuilt['far'][name])
        raw = saved_interval(sample, 'estimate')
        delta = agreement(estimate, raw, 12*FLOOR*refs.factor.high, 'corrected contrast')
        effect = saved_interval(sample, 'effect')
        signed = grid.PERCENT*(estimate-effect)/effect
        agreement(signed, pct, 12*FLOOR*abs(grid.PERCENT*refs.factor/effect).high,
                  'rebuilt point error')
        require(point[0].low <= pct.low <= pct.high <= point[1].high, 'outside point bound')
        tables['comparison'].append(dict(release=LABEL, case=name, phase_x=sample['phase_x'],
            phase_z=sample['phase_z'], decision=sample['decision'], above=pct.low-point[0].low,
            below=point[1].high-pct.high, **grid.columns(estimate=estimate, direct=raw,
                discrepancy=delta, predicted=signed, measured=pct, lower=point[0], upper=point[1])))
    for name, limits in [('previous', old), ('point', point), ('square', square), ('all', all_widths)]:
        conditions = [strict_test(name, side, v)
                      for side, v in zip(('lower', 'upper'), limits, strict=True)]
        tables['conditions'].extend(conditions)
        sufficient = all(r['resolved'] for r in conditions)
        subset = [r for r in prior_sites if name == 'all' or
                  float(r['lam']) == (1. if name == 'square' else 0.)]
        misses = sum(r['decision'] == 'fail' for r in subset)
        require(not (sufficient and misses), 'measured miss inside sufficient bound')
        tables['summary'].append(dict(release=LABEL, scope=name, assumed_mm=H,
            enclosure='sufficient' if sufficient else 'inconclusive', controls=len(subset),
            measured_misses=misses, slack=min(r['slack'] for r in conditions),
            **grid.columns(lower=limits[0], upper=limits[1], d=rule.d, e=rule.e)))


def run(folder: Path):
    refs, cases, rule, extra = direct.inputs()
    folder.mkdir()
    tables = defaultdict(list)
    tables['modes'], tables['coefficients'], controls = manufactured()
    phases = {v.name: v.phase for v in cases}
    readings = {k: [] for k in direct.TABLES}
    rims, series, nets, rebuilt = {}, {}, {}, {}
    for o in outlines(refs, LABEL, controls):
        side = o.side
        prior.geometry(o, tables)
        sources = release_patches(o, FINE.source)
        source = sources[FINE.source, ORDER]
        controls['patches'].append(probes(o, sources))
        nets[side] = direct.measure(o, source, cases, controls, readings)
        rims[side], groups = axes.moments(o, sources, tables)
        require(groups['peak']['spatial'] >= float(single('r375/endpoint')[side+'_spatial']),
                'lost spatial charge')
        print(side, 'point readings, constant and mixed allowance checked', flush=True)
        series[side] = axes.two_axes(o, sources, groups, phases, tables)
        rebuilt[side] = check_values(o, cases, rims[side], series[side], nets[side], tables)
        print(side, 'phase responses and direct fluxes checked', flush=True)
    old = json.loads((EVIDENCE/'r375/controls.json').read_text())
    for key in ('geometry', 'direct', 'patches', 'affine'):
        require(json.loads(json.dumps(controls[key], allow_nan=False)) == old[key],
                'changed R375 '+key)
    for key in ('geometry', 'lengths'):
        direct.same_rows(tables[key], selected('r375/'+key), key)
    direct.compare(refs, cases, nets, readings)
    tables.update({'direct_'+key: rows for key, rows in readings.items()})
    point = point_limits(refs, rims, series, extra, tables)
    decide(refs, rule, point, rebuilt, tables)
    expected = dict(modes=32, coefficients=32, geometry=4, lengths=24, harmonics=260,
        moment_budgets=52, moments=4096, projection=4, moment_uncertainty=12, rims=2,
        charges=8, mode_charges=240, parts=240, probes=120, budgets=128, uncertainty=8,
        sectors=128, ranges=2, values=16, components=8, validation=2, bounds=1,
        comparison=4, conditions=8, summary=4, direct_nodes=8, direct_budgets=176,
        direct_uncertainty=64, direct_rims=8, direct_charged=8, direct_observations=4)
    require({key: len(v) for key, v in tables.items()} == expected, 'R376 inventory')
    for key, rows in tables.items():
        write_csv(folder/(key+'.csv'), rows)
    save_json(folder/'controls.json', controls)
    for row in tables['summary']:
        print(row['scope'], row['low_lower'], row['high_upper'], row['slack'], row['enclosure'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
