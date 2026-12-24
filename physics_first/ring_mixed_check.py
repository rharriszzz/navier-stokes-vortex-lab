"""Bound the interaction of any two grid translations, then check 192 fixed observations."""
import argparse
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_map
from .ring_calibration import Interval, interval, rates
from .ring_contour_check import FINE
from .ring_far import ORIGINS, FarSection
from .ring_grid import GAPS, TAU, TrigRim, partitions, planar_velocity, quadrature
from .ring_map_check import AXES, FLOW, SETTINGS, saved_interval
from .ring_mixed import (FLOOR, H, LOCAL, ORDER, WIDTH, Patch, bandwidth, coordinate_axis,
                         limits, mode_values, modes, rim_data, rms_table, signed_density)
from .ring_phase import AxisCuts, PHASES, info
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_sensitivity import FacingSection
from .ring_sides import SIDES
from .ring_thresholds import write_csv

COUNT = 16384
FLOORS = dict(mixed=FLOOR, interaction=4*FLOOR)
MID = {**{k: v[1] for k, v in AXES.items()}, 'order': 28, 'samples': COUNT//2}


def inputs():
    study.verify_manifest('r357', 27)
    study.verify_manifest('r356', 23)
    cases, levels, factor, exact, front = study.inputs()
    comparison = {(r['release'], float(r['phase_x']), float(r['phase_z'])): r
                  for r in read('r356/comparison.csv')}
    rims = {(r['release'], r['side'], float(r['phase_x']), float(r['phase_z'])): r
            for r in read('r356/rims.csv')}
    require(H == .5 and len(comparison) == 192 and len(rims) == 384, 'observations')
    for (label, _, _), row in comparison.items():
        require(float(row['h_mm']) == H and row['decision'] == 'pass'
                and row['sign_interaction_pct'] == 'unresolved', 'changed prior decision')
        for k in ('factor', 'effect'):
            require(saved_interval(row, k) == saved_interval(exact[label], k), k)
    return cases, levels, factor, exact, front, comparison, rims


def cuts(rim, phase, cache):
    axes = tuple(coordinate_axis(x, t) for x, t in zip(rim.center, phase, strict=True))
    return partitions(rim.knots, cache.get(rim, axes))


def manufactured():
    t = np.linspace(0., 1., 2049)
    values = mode_values(t, ORDER)
    bounds = modes()
    for j, row in enumerate(bounds):
        require(values[:, j].min() >= row['low']-1e-13 and
                values[:, j].max() <= row['high']+1e-13, 'mode enclosure')
    exact4 = -.5*t*(t+1)*(1-t)*(2-t)
    err = within(values[:, 4]-exact4, 1e-14, 'quartic mode')
    center = np.array([.061, -.017])
    phase = (.125, .625)
    n = 12
    def flow(p):
        x, z = p.T
        return np.column_stack((x**4*z**4+3*x, -.4*x**4*z**4-2*z))
    patch = Patch.sample(center, n, flow)
    cases = []
    for sign in (1, -1):
        curve = TrigRim(center, sign, np.full(64, 1.1))
        theta, w = quadrature(cuts(curve, phase, AxisCuts()), 12)
        xz, normal = rim_data(curve, theta)
        s = (xz/H-phase) % 1.
        q = H**8*np.prod((s+1)*s*(1-s)*(2-s), axis=1)*(normal @ [1., -.4])
        expected = w @ q
        require(abs(expected) > 1e-7, 'trivial manufactured interaction')
        primary = signed_density(patch, curve, theta, phase)
        other = signed_density(patch, curve, theta, phase, True)
        pointwise = within([primary-q, other-q], 1e-11, 'quartic density')
        control = limits(patch, curve, rms_table(patch, curve, 2048))
        require(abs(expected) < control['mixed'], 'polynomial bound failure')
        cases.append(dict(normal_y=sign, reference=expected, primary=w @ primary, other=w @ other,
                          discrepancy=pointwise, bound=control['mixed']))
    return dict(fourth_error=err, polynomial=cases, direct_linear=ring_map.controls())


def square_probes(center):
    """Use the nearest in-domain probe if adding an endpoint rounded outside."""
    p = np.linspace(-WIDTH, WIDTH, 17)
    xz = np.stack(np.meshgrid(p, p, indexing='ij'), axis=-1).reshape(-1, 2)+center
    outside = abs(xz-center) > WIDTH
    return np.where(outside, np.nextafter(xz, center), xz)


def patches(center, labs, curve):
    fields = {(count, ORDER): Patch.release(center, ORDER, lab) for count, lab in labs.items()}
    for n in (24, 28):
        fields[FINE.source, n] = Patch.release(center, n, labs[FINE.source])
    # Check positions covering the square, the rim and displaced stencil points.
    locations = square_probes(center)
    xz, normal = rim_data(curve, (np.arange(128)+.37)*TAU/128)
    samples = np.vstack((locations, xz, xz+[LOCAL, -LOCAL], xz+[-LOCAL, LOCAL]))
    direct = planar_velocity(labs[FINE.source], samples)
    patch = fields[FINE.source, ORDER]
    mismatch = within(patch.evaluate(samples)-direct, 1e-8, 'off-node velocities')
    discrepancy = within(patch.local(xz, normal)-patch.local(xz, normal, True), 1e-9,
                          'local polynomial')
    return fields, dict(samples=len(samples), center_mm=center.tolist(), velocity_mm_s=mismatch,
                        local_coefficient=discrepancy)


def bound_rows(curves, fields, meta, tables):
    groups = {}
    for origin in ORIGINS:
        rows = groups[origin] = {}
        def setting(name, field, curve, count, independent=False):
            rms = rms_table(field, curve, count, independent)
            values = limits(field, curve, rms)
            rows[name] = values
            tables['budgets'].append(dict(**meta, origin=origin, setting=name, order=field.n,
                                          angular_count=count, bandwidth=bandwidth(curve, field.n),
                                          **values))
            return rms

        fine = curves[origin, 'fine']
        patch = fields[FINE.source, ORDER]
        central = setting('fine', patch, fine, COUNT)
        for name, orders in SETTINGS.items():
            if name != 'fine':
                setting(name, fields[orders.source, ORDER], curves[origin, name], COUNT)
        for n in (24, 28):
            setting(f'order_{n}', fields[FINE.source, n], fine, COUNT)
        setting(f'samples_{COUNT//2}', patch, fine, COUNT//2)
        alt = setting('independent', patch, fine, COUNT//2, True)
        within(central-alt, 1e-9, 'independent RMS norm')
        if origin == 'peak':
            for i in range(4, ORDER):
                for j in range(4, ORDER):
                    a, b = modes()[i], modes()[j]
                    value = TAU*central[i, j]
                    tables['terms'].append(dict(**meta, x_mode=i, z_mode=j, rms=central[i, j],
                                                mixed=value*a['amplitude']*b['amplitude'],
                                                interaction=value*a['span']*b['span']))
    output = {}
    for key, floor in FLOORS.items():
        fine = [groups[o]['fine'][key] for o in ORIGINS]
        shift = within(fine[0]-fine[1], FLOOR, 'origin '+key)
        details = []
        for origin, rows in groups.items():
            center = rows['fine'][key]
            alt = within(rows['independent'][key]-center, FLOOR, 'independent '+key)
            last = {k: within(rows[f'{k}_{mid}'][key]-center, FLOOR, 'last '+k)
                    for k, mid in MID.items()}
            items = dict(floor=floor, independent=alt, **last)
            details.append(dict(origin=origin, **items, subtotal=sum(items.values())))
        error = max(r['subtotal'] for r in details)+shift
        output[key] = Interval.around(fine[0], error)
        for parts in details:
            tables['uncertainty'].append(dict(**meta, term=key, **parts, shift=shift, total=error))
    tables['rims'].append(dict(**meta, **study.columns(**output)))
    return output


def four(values, phase):
    p, q = phase
    return (values[p, q]-values[p, 0.])-(values[0., q]-values[0., 0.])


def observations(label, side, curves, patch, archive, result, tables):
    cache = AxisCuts()
    data = {}
    for phase in PHASES:
        group = {}
        charges = []
        for origin in ORIGINS:
            rim = curves[origin, 'fine']
            breaks = cuts(rim, phase, cache)
            def integrate(n, independent=False):
                theta, w = quadrature(breaks, n)
                return w @ signed_density(patch, rim, theta, phase, independent)
            main = integrate(12)
            earlier = within(integrate(8)-main, FLOOR, 'quadrature change')
            alt = within(integrate(12, True)-main, FLOOR, 'independent expansion')
            group[origin] = main
            group[origin+'_last'] = earlier
            group[origin+'_alt'] = alt
            charges.append(earlier+alt)
        shift = within(group['peak']-group['line'], FLOOR, 'mixed origin')
        error = FLOOR+shift+max(charges)
        data[phase] = Interval.around(group['peak'], error)
        require(abs(group['peak']) <= result['mixed'].value, 'mixed envelope')
        tables['observations'].append(dict(**info(label, phase), side=side, **group, shift=shift,
                                           **data[phase].columns('mixed')))
    direct = {phase: saved_interval(archive[label, side, *phase], 'net') for phase in PHASES}
    values = {}
    for phase in PHASES:
        mixed = values[phase] = four(data, phase)
        prior = four(direct, phase)
        diff = mixed-prior
        within(diff.value, FLOORS['interaction'], 'four-term reconstruction')
        require(diff.low <= 0 <= diff.high and abs(mixed.value) <= result['interaction'].value,
                'unverified interaction')
        tables['checks'].append(dict(**info(label, phase), side=side,
                                     **study.columns(rebuilt=mixed, direct=prior, discrepancy=diff)))
    return values


def combine(label, bounds, factor, effect, old):
    """Compare an upper allowance with the smallest of the observed margins."""
    margins = [saved_interval(old[label, *phase], 'margin') for phase in PHASES]
    min_margin = Interval(*(min(getattr(r, k) for r in margins) for k in ('value', 'low', 'high')))
    row = dict(release=label, **study.columns(factor=factor, effect=effect, observed=min_margin))
    for term in FLOORS:
        a, b = [bounds[side][term] for side in SIDES]
        allowance = study.PERCENT*(factor*(a-study.NEGATIVE*b))/abs(effect)
        space_left = min_margin-allowance
        outcome = 'room' if space_left.sign == 'positive' else 'inconclusive'
        row.update(study.columns(**{term+'_pct': allowance, term+'_left': space_left}))
        row[term+'_decision'] = outcome
    return row


def run(folder):
    cases, levels, factor, exact, front, previous, old_rims = inputs()
    back = rates(EVIDENCE/'r352', 'far.csv')
    folder.mkdir()
    checks = dict(**manufactured(), patches=[], direct=[], geometry=[])
    write_csv(folder/'modes.csv', modes())
    save_json(folder/'controls.json', checks)
    tables = {k: [] for k in ('budgets', 'uncertainty', 'terms', 'rims', 'observations',
                              'checks', 'comparison', 'interactions')}
    for label in GAPS:
        case = cases[label]
        counts = (*AXES['source'], FINE.source)
        labs = {n: FacingSection(case, True, n) for n in counts}
        far = {n: FarSection(case, True, n) for n in counts}
        checks['geometry'].append(dict(release=label, facing=case.bounds(), far=far[FINE.source].bounds))
        bounds, interactions = {}, {}
        for side, sign, sections, archive in zip(SIDES, (1, -1), (labs, far), (front, back), strict=True):
            ref = interval(archive[label, .5, 'pair'], FLOW)
            curves, _, net = study.geometry(labs, sections, label, side, sign, levels, ref,
                                             checks['direct'])
            require(saved_interval(exact[label], side) == net, 'changed direct measurement')
            meta = dict(release=label, side=side)
            patch_set, tests = patches(curves['line', 'fine'].center, labs, curves['peak', 'fine'])
            checks['patches'].append(dict(**meta, **tests))
            save_json(folder/'controls.json', checks)
            bounds[side] = bound_rows(curves, patch_set, meta, tables)
            interactions[side] = observations(label, side, curves, patch_set[FINE.source, ORDER],
                                              old_rims, bounds[side], tables)
            print(label, side, bounds[side], flush=True)
        effect = saved_interval(exact[label], 'effect')
        for phase in PHASES:
            a, b = (interactions[side][phase] for side in SIDES)
            corrected = factor*(a-b)
            prior = saved_interval(previous[label, *phase], 'interaction')
            diff = corrected-prior
            within(diff.value, 2*factor.high*FLOORS['interaction'], 'corrected interaction')
            require(diff.low <= 0 <= diff.high, 'interaction sensitivity')
            pct = study.PERCENT*corrected/effect
            tables['interactions'].append(dict(**info(label, phase), **study.columns(
                interaction=corrected, direct=prior, discrepancy=diff, pct=pct)))
        summary = combine(label, bounds, factor, effect, previous)
        print(label, summary['interaction_pct'], summary['interaction_left'],
              summary['interaction_decision'], flush=True)
        tables['comparison'].append(summary)
        for name, rows in tables.items():
            write_csv(folder/(name+'.csv'), rows)
    require(tuple(map(len, tables.values())) == (156, 24, 4704, 6, 384, 384, 3, 192), 'inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
