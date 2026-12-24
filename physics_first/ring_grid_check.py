"""Compare sampled and exact maps at three fixed gaps, with two independent integrations."""
import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np

from . import axis_ring, ring_map, ring_map_check as direct
from .ring_calibration import Interval, interval, rates
from .ring_contour_check import FINE
from .ring_far import ORIGINS, FarSection
from .ring_grid import (FLOORS, GAPS, GRIDS, CartesianRim, Grid, TrigRim, analytic,
                        checked_trace, known_origin, planar_velocity, radii, space)
from .ring_map_check import SETTINGS, saved_interval
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_sensitivity import FacingSection
from .ring_sides import SIDES, TOTAL
from .ring_strain import RADIUS
from .ring_thresholds import write_csv

MID = {**{k: v[1] for k, v in direct.AXES.items()}, 'gauss': 8}
PERCENT = Interval(100., 100., 100.)
ONE = Interval(1., 1., 1.)
NEGATIVE = Interval(-1., -1., -1.)
DECISIONS = {'positive': 'pass', 'negative': 'fail', 'unresolved': 'unresolved'}


def verify_manifest(study, count):
    lines = (EVIDENCE/study/'inputs.sha256').read_text().splitlines()
    require(len(lines) == len(set(lines)) == count, 'missing or duplicate input')
    for line in lines:
        digest, path = line.split()
        require(sha256(Path(path).read_bytes()).hexdigest() == digest, path)


def inputs():
    verify_manifest('r354', 21)
    cases, levels, factor, _ = direct.load_inputs()
    saved = read('r353/comparison.csv')
    require(len(saved) == 27 and any(r['release'] == 'gap_low' and r['fraction'] == '0.75'
                                    and r['decision'] == 'fail' for r in saved), 'outer miss lost')
    exact = {r['release']: r for r in saved if float(r['fraction']) == .5}
    archive = rates(EVIDENCE/'r349', 'rates.csv')
    for label, gap in zip(GAPS, (7, 8, 9), strict=True):
        case = cases[label]
        require(1000*case.gap == gap and case.gamma == .0036 and case.core == .002
                and case.tilt == np.pi/6, 'changed release')
        effect = interval(archive[label, .5, 'pair'], TOTAL)-interval(
            archive[label, .5, 'isolated'], TOTAL)
        row = exact[label]
        require(saved_interval(row, 'factor') == factor and saved_interval(row, 'effect') == effect
                and effect.sign == 'negative', 'reference changed')
        estimate = factor*(saved_interval(row, 'facing')-saved_interval(row, 'far'))
        require(estimate-effect == saved_interval(row, 'residual'), 'exact residual')
    return cases, levels, factor, exact, archive


def properties(spec):
    return dict(zip(('h_mm', 'phase_x', 'phase_z'), spec, strict=True))


def columns(**intervals):
    return {name: item for key, val in intervals.items() for name, item in val.columns(key).items()}


def charges(groups):
    """Keep integration sensitivity separate from sampling bias."""
    peak, line = (groups[o]['fine'] for o in ORIGINS)
    require(peak['edges'] == line['edges'] and peak['crossings'] == line['crossings'],
            'origin changes crossing counts')
    results, errors = {}, []
    for key, floor in FLOORS.items():
        shift = within(peak[key]-line[key], floor, 'origin '+key)
        parts = {}
        for origin, rows in groups.items():
            fine = rows['fine']
            independent = within(fine[key]-fine['alt_'+key], floor, 'independent '+key)
            last = {axis: within(fine[key]-rows[f'{axis}_{mid}'][key], floor, 'last '+axis+' '+key)
                    for axis, mid in MID.items()}
            if key in ('net', 'circulation'):
                extra = max(fine['drift'], fine['alt_drift'])
            else:
                extra = fine['root_charge']
            items = dict(floor=floor, independent=independent, drift_or_roots=extra, **last)
            parts[origin] = dict(**items, subtotal=sum(items.values()))
        total = shift+max(p['subtotal'] for p in parts.values())
        for origin, part in parts.items():
            errors.append(dict(origin=origin, term=key, **part, shift=shift, total=total))
        results[key] = Interval.around(peak[key], total)
    return results, errors


def side_summary(values, exact, case):
    half = .5e6*case.gamma
    target = Interval(half, half, half)
    circulation_change = values['circulation']-target
    net = values['net']
    gross = values['outward']-NEGATIVE*values['inward']
    out = columns(**values, gross=gross, exact=exact, change=net-exact,
                  loop_change=circulation_change, loop_pct=PERCENT*circulation_change/target)
    if net.sign == 'unresolved':
        out.update(dict.fromkeys(net.columns('gross_to_net')))
    else:
        out.update((gross/abs(net)).columns('gross_to_net'))
    return out


def compare(facing, far, factor, reference):
    """Estimate from two sampled fluxes, then compare to the exact and isolated controls."""
    estimate = factor*(facing-far)
    effect = saved_interval(reference, 'effect')
    residual = estimate-effect
    pct = PERCENT*residual/effect
    margin = ONE-abs(pct)
    base = saved_interval(reference, 'residual')
    front = factor*(facing-saved_interval(reference, 'facing'))
    back = NEGATIVE*factor*(far-saved_interval(reference, 'far'))
    change = estimate-saved_interval(reference, 'estimate')
    closure = residual-base-front-back
    within([closure.value, (change-front-back).value], 2*FLOORS['net']*factor.high, 'decomposition')
    require(closure.low <= 0 <= closure.high and (change-front-back).low <= 0 <=
            (change-front-back).high, 'decomposition sensitivity')
    return dict(decision=DECISIONS[margin.sign],
                **columns(facing=facing, far=far, factor=factor, estimate=estimate, effect=effect,
                          residual=residual, base=base, front=front, back=back, change=change,
                          closure=closure, base_pct=PERCENT*base/effect, front_pct=PERCENT*front/effect,
                          back_pct=PERCENT*back/effect, change_pct=PERCENT*change/effect, pct=pct,
                          abs_pct=abs(pct), margin=margin))


def geometry(labs, sections, label, side, sign, levels, reference, controls):
    """Repeat R353 against archived geometry and flow. Construct new lab-oriented rims."""
    case = labs[FINE.source].release
    scale = RADIUS*axis_ring.release(RADIUS, 0., case.core)*case.gamma/axis_ring.GAMMA
    groups, rims, alt = {}, {}, {}
    for origin in ORIGINS:
        rows = groups[origin] = {}
        for name, orders in SETTINGS.items():
            lab, section = labs[orders.source], sections[orders.source]
            row = levels[label, side, .5, origin, name]
            saved = {k: row[k] for k in ('area_mm2', 'level_s', 'low_residual', 'high_residual')}
            test = ring_map.measure(lab, section, sign, origin, .5, orders, dict(saved, scale=scale),
                                    name == 'fine')
            rows[name] = test
            center = known_origin(section, origin, sign)
            level = float(saved['level_s'])
            radii_mm = radii(lab, center, sign, level, orders.angular)
            curve = TrigRim(center, sign, radii_mm)
            rims[origin, name] = curve
            if name == 'fine':
                within([test[key]-float(row[direct.FLOW]) for key in ('net', 'alt_net')],
                       FLOORS['net'], 'archived flow')
                controls.append(dict(release=label, side=side, origin=origin, **test,
                                     xz_mm=center.tolist(), convexity_mm=curve.convexity))
                alt[origin] = CartesianRim(center, sign, radii(lab, center, sign, level, 512))
    net, _, _ = direct.summarize(groups, reference)
    return rims, alt, net


def side_measurement(labs, sections, label, side, sign, levels, exact, flow, tables, controls,
                     grid_type=Grid):
    case = labs[FINE.source].release
    curves, alternate, net = geometry(labs, sections, label, side, sign, levels, flow,
                                      controls['direct'])
    require(net == exact, 'R353 net changed')
    center = curves['line', 'fine'].center
    extent = max(c.upper+max(abs(c.center-center)) for c in curves.values())
    result = {}
    for spec in GRIDS:
        meta = dict(release=label, side=side, **properties(spec))
        grids = {n: grid_type.sample(center, extent, spec, lambda x: planar_velocity(lab, x))
                 for n, lab in labs.items()}
        groups = {}
        for origin in ORIGINS:
            rows = groups[origin] = {}
            control = levels[label, side, .5, origin, 'fine']
            def verify(xz, area):
                w = sign*labs[FINE.source].vorticity(space(xz))[:, 1]
                require(xz[:, 0].max() < 0, 'midplane')
                within(area-float(control['area_mm2']), 1e-9, 'quadrature area')
                err = within(w/float(control['level_s'])-1., 1e-10, 'level at quadrature')
                controls['max_relative_level'] = max(controls['max_relative_level'], err)
            for name, orders in SETTINGS.items():
                grid = grids[orders.source]
                curve = curves[origin, name]
                edges = curve.edges(grid.axes)
                other = alternate[origin]
                check_edges = other.edges(grid.axes) if name == 'fine' else None
                row, variants = checked_trace(curve, grid, edges, other, check_edges,
                                              name != 'fine', verify)
                rows[name] = row
                rows.update(variants)
            for name, row in rows.items():
                tables['budgets'].append(dict(**meta, origin=origin, setting=name, **row))
        values, errors = charges(groups)
        result[spec] = values['net']
        tables['rims'].append(dict(**meta, **side_summary(values, exact, case)))
        tables['uncertainty'].extend(dict(**meta, **r) for r in errors)
    return result


def run(folder: Path, grid_type=Grid):
    cases, levels, factor, exact, front = inputs()
    back = rates(EVIDENCE/'r352', 'far.csv')
    folder.mkdir()
    controls = dict(direct_linear=ring_map.controls(), grid_linear=analytic(grid_type), direct=[],
                    geometry=[], max_relative_level=0.)
    save_json(folder/'controls.json', controls)
    tables = {k: [] for k in ('budgets', 'rims', 'uncertainty', 'comparison')}
    for label in ('gap_low', 'gap_high', 'nominal'):
        case = cases[label]
        counts = (*direct.AXES['source'], FINE.source)
        labs = {n: FacingSection(case, True, n) for n in counts}
        far = {n: FarSection(case, True, n) for n in counts}
        controls['geometry'].append(dict(release=label, facing=case.bounds(), far=far[FINE.source].bounds))
        nets = {}
        for side, sign, sections, archive in zip(SIDES, (1, -1), (labs, far), (front, back), strict=True):
            flow = interval(archive[label, .5, 'pair'], direct.FLOW)
            ref = saved_interval(exact[label], side)
            nets[side] = side_measurement(labs, sections, label, side, sign, levels, ref, flow,
                                         tables, controls, grid_type)
            print(label, side, 'verified', flush=True)
            save_json(folder/'controls.json', controls)
        for spec in GRIDS:
            result = compare(nets['facing'][spec], nets['far'][spec], factor, exact[label])
            tables['comparison'].append(dict(release=label, **properties(spec), **result))
            print(label, *spec, result['decision'], result['pct'], result['error_pct'], flush=True)
        for name, rows in tables.items():
            write_csv(folder/(name+'.csv'), rows)
    require(tuple(map(len, tables.values())) == (1584, 72, 576, 36), 'sampling inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
