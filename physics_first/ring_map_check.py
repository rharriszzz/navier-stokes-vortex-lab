"""Measure one planar map on two known outlines per release and check against isolation."""
import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import product
from pathlib import Path

from . import axis_ring
from .ring_calibration import Interval, interval, rates
from .ring_contour_check import FINE, VARIATIONS
from .ring_far import ORIGINS, FarSection, inputs
from .ring_map import FLOORS, controls, measure
from .ring_radius import FRACTIONS, require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_sensitivity import FacingSection
from .ring_sides import SIDES, TOTAL
from .ring_strain import RADIUS
from .ring_thresholds import write_csv

AXES = {k: v for k, v in VARIATIONS.items() if k != 'divisor'}
SETTINGS = {'fine': FINE, **{f'{k}_{v}': replace(FINE, **{k: v})
                             for k, values in AXES.items() for v in values}}
FLOW = 'flow_mm2_s'
VISCOUS = 'viscous_mm2_s'


def load_inputs():
    manifest = (EVIDENCE/'r353/inputs.sha256').read_text().splitlines()
    require(len(manifest) == 29, 'missing inputs')
    for line in manifest:
        digest, path = line.split()
        require(sha256(Path(path).read_bytes()).hexdigest() == digest, path)
    cases = inputs()
    levels = {}
    for side, source in zip(SIDES, ('r349', 'r352'), strict=True):
        for row in read(source+'/budgets.csv'):
            if row['case'] != 'pair' or row['resolution'] not in SETTINGS:
                continue
            key = row['release'], side, float(row['fraction']), row['origin'], row['resolution']
            require(key not in levels, 'duplicate outline')
            levels[key] = row
    require(set(levels) == set(product(cases, SIDES, FRACTIONS, ORIGINS, SETTINGS)), 'outlines')
    fixed = {(r['release'], float(r['fraction'])): r for r in read('r352/comparison.csv')}
    require(set(fixed) == set(product(cases, FRACTIONS)), 'R352 inventory')
    factor = saved_interval(fixed['nominal', .5], 'factor')
    require(factor.sign == 'positive' and all(saved_interval(r, 'factor') == factor
                                              for r in fixed.values()), 'frozen factor')
    return cases, levels, factor, fixed


def saved_interval(row, key):
    return Interval(*(float(row[p+key]) for p in ('', 'low_', 'high_')))


def summarize(groups, reference):
    peak, line = (groups[o]['fine'] for o in ORIGINS)
    require(peak['crossings'] == line['crossings'], 'origin crossing count')
    values, charges = {}, []
    for key, floor in FLOORS.items():
        shift = within(peak[key]-line[key], floor, 'origin '+key)
        parts = {}
        for origin, rows in groups.items():
            fine = rows['fine']
            check = within(fine[key]-fine['alt_'+key], floor, 'independent '+key)
            last = {axis: within(fine[key]-rows[f'{axis}_{mid}'][key], floor, 'last '+axis)
                    for axis, (_, mid) in AXES.items()}
            extra = fine['drift'] if key == 'net' else fine['root_charge']
            items = dict(floor=floor, independent=check, drift_or_roots=extra, **last)
            parts[origin] = dict(**items, subtotal=sum(items.values()))
        error = shift+max(p['subtotal'] for p in parts.values())
        for origin, part in parts.items():
            charges.append(dict(origin=origin, term=key, **part, shift=shift, total=error))
        values[key] = Interval.around(peak[key], error)

    net = values['net']
    difference = net-reference
    require(difference.low <= 0 <= difference.high, 'archived flow disagreement')
    out, inward = values['outward'], values['inward']
    gross = Interval.enclose(out.value+inward.value, out.low+inward.low, out.high+inward.high)
    values.update(gross=gross, flow=reference, discrepancy=difference)
    result = {}
    for key, number in values.items():
        result.update(number.columns(key))
    if net.sign == 'unresolved':
        result.update(dict.fromkeys(net.columns('gross_to_net')))
    else:
        result.update((gross/abs(net)).columns('gross_to_net'))
    return net, result, charges


def compare(facing, far, factor, effect, calibration_error, viscous):
    """The estimated effect uses only the first three arguments."""
    contrast = facing-far
    estimate = factor*contrast
    residual = estimate-effect
    omitted = factor*viscous
    reconstructed = calibration_error-omitted
    closure = residual-reconstructed
    within(closure.value, 2*FLOORS['net']*factor.high, 'signed identity')
    require(closure.low <= 0 <= closure.high, 'identity outside sensitivity')
    percent = Interval(100., 100., 100.)
    pct = percent*residual/effect
    calibration_pct = percent*calibration_error/effect
    omission_pct = Interval(-100., -100., -100.)*omitted/effect
    margin = Interval(1., 1., 1.)-abs(pct)
    decisions = {'positive': 'pass', 'negative': 'fail', 'unresolved': 'unresolved'}
    result = dict(decision=decisions[margin.sign])
    for key, number in dict(factor=factor, facing=facing, far=far, contrast=contrast,
                            estimate=estimate, effect=effect, residual=residual,
                            calibration_error=calibration_error, viscous=viscous,
                            omitted=omitted, reconstructed=reconstructed, closure=closure,
                            calibration_pct=calibration_pct, omission_pct=omission_pct,
                            pct=pct, abs_pct=abs(pct), margin=margin).items():
        result.update(number.columns(key))
    return result


def run(folder: Path):
    cases, levels, factor, fixed = load_inputs()
    folder.mkdir()
    checks = dict(linear=controls(), geometry=[])
    save_json(folder/'controls.json', checks)
    front = rates(EVIDENCE/'r349', 'rates.csv')
    back = rates(EVIDENCE/'r352', 'far.csv')
    budgets, errors, rims, results = [], [], [], []
    for label, case in cases.items():
        counts = (*AXES['source'], FINE.source)
        labs = {n: FacingSection(case, True, n) for n in counts}
        far = {n: FarSection(case, True, n) for n in counts}
        scale = RADIUS*axis_ring.release(RADIUS, 0., case.core)*case.gamma/axis_ring.GAMMA
        checks['geometry'].append(dict(release=label, gamma=case.gamma, scale_s=scale,
                                       facing=case.bounds(), far=far[FINE.source].bounds))
        save_json(folder/'controls.json', checks)
        for f in FRACTIONS:
            nets = {}
            for side, sign, sections, archive in (('facing', 1, labs, front), ('far', -1, far, back)):
                meta = dict(release=label, fraction=f, side=side)
                groups = {}
                for origin in ORIGINS:
                    rows = groups[origin] = {}
                    for name, orders in SETTINGS.items():
                        saved = levels[label, side, f, origin, name]
                        geometry = {k: saved[k] for k in ('level_s', 'area_mm2',
                                                         'low_residual', 'high_residual')}
                        row = measure(labs[orders.source], sections[orders.source], sign,
                                      origin, f, orders, dict(geometry, scale=scale), name == 'fine')
                        rows[name] = row
                        budgets.append(dict(**meta, origin=origin, resolution=name, **row))
                        if name == 'fine':
                            write_csv(folder/'budgets.csv', budgets)
                            within(row['net']-float(saved[FLOW]), FLOORS['net'], 'archived flow')
                            within(row['alt_net']-float(saved[FLOW]), FLOORS['net'], 'Cartesian flow')
                reference = interval(archive[label, f, 'pair'], FLOW)
                net, summary, charges = summarize(groups, reference)
                nets[side] = net
                rims.append(dict(**meta, **summary))
                errors.extend(dict(**meta, **row) for row in charges)

            a, b = front[label, f, 'pair'], back[label, f, 'pair']
            effect = interval(a, TOTAL)-interval(front[label, f, 'isolated'], TOTAL)
            viscous = interval(a, VISCOUS)-interval(b, VISCOUS)
            old = fixed[label, f]
            saved_effect = saved_interval(old, 'effect')
            within([effect.low-saved_effect.low, effect.high-saved_effect.high,
                    effect.value-saved_effect.value], 1e-11, 'effect reconstruction')
            residual = saved_interval(old, 'corrected_error')
            result = compare(nets['facing'], nets['far'], factor, effect, residual, viscous)
            results.append(dict(release=label, fraction=f, role=old['role'], **result))
            print(label, f, result['decision'], result['pct'], result['error_pct'], flush=True)
        for name, data in (('budgets', budgets), ('uncertainty', errors),
                           ('rims', rims), ('comparison', results)):
            write_csv(folder/(name+'.csv'), data)
    require(tuple(map(len, (budgets, errors, rims, results))) == (972, 324, 54, 27),
            'incomplete measurement')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
