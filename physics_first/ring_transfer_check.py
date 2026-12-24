"""All-translation enclosures and paired direct checks for six archived single changes."""
import argparse
from pathlib import Path

from . import ring_grid_check as study, ring_mixed_check as joint, ring_offsets_check as axis
from .ring_calibration import Interval, interval
from .ring_contour_check import FINE
from .ring_cubic import CubicGrid, polynomial_checks
from .ring_far import ORIGINS
from .ring_grid import GAPS, PLACEMENTS, analytic, quadrature
from .ring_map_check import FLOW, VISCOUS, saved_interval
from .ring_mixed import FLOOR, H, LOCAL, ORDER, WIDTH, modes, signed_density
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_radius_check import read, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import CHANGES, RELEASES, outlines, point_grid, references


def inputs():
    study.verify_manifest('r359', 37)
    refs = references()
    for a, b in zip(modes(), read('r357/modes.csv'), strict=True):
        require(all(v == float(b[k]) for k, v in a.items()), 'mode bounds')
    old = {}
    for row in read('r358/comparison.csv'):
        label = row['release']
        require(saved_interval(row, 'base') == saved_interval(refs.exact[label], 'pct')
                and row['decision'] == 'sufficient', 'previous envelope')
        old[label] = {k: (v if k.startswith('sign_') or k in ('decision', 'release') else float(v))
                      for k, v in row.items()}
    require(tuple(old) == GAPS, 'gap rows')
    return refs, old


def measured_mixed(outline, patch, phase, cache, bound):
    results, charges = {}, []
    for origin in ORIGINS:
        curve = outline.curves[origin, 'fine']
        points = joint.cuts(curve, phase, cache)

        def flux(order, independent=False):
            theta, weights = quadrature(points, order)
            return weights @ signed_density(patch, curve, theta, phase, independent)

        fine = results[origin] = flux(12)
        last = results[origin+'_last'] = within(flux(8)-fine, FLOOR, 'quadrature')
        other = results[origin+'_alt'] = within(flux(12, True)-fine, FLOOR, 'mixed expansion')
        charges.append(last+other)
    shift = within(results['peak']-results['line'], FLOOR, 'origin')
    value = Interval.around(results['peak'], FLOOR+shift+max(charges))
    require(abs(value.value) < bound.value, 'mixed value outside bound')
    return value, dict(**results, shift=shift)


def agreement(first, second, limit, name):
    diff = first-second
    within(diff.value, limit, name)
    require(diff.low <= 0 <= diff.high, name+' sensitivity')
    return diff


def at_positions(outline, patch, contributions, bound, direct, controls, checks):
    cache = AxisCuts()
    table = {}
    for phase in PLACEMENTS:
        net = point_grid(outline, phase, cache, controls, direct)
        mixed, details = measured_mixed(outline, patch, phase, cache, bound)
        x, z = (contributions[outline.side, i].at(p) for i, p in enumerate(phase))
        rebuilt = axis.add(outline.net, x, z, mixed)
        diff = agreement(rebuilt, net, 5*FLOOR, 'side measurement')
        table[phase] = net, rebuilt, mixed
        checks.append(dict(**outline.meta(), **study.properties((H, *phase)), **details,
                           **study.columns(base=outline.net, x=x, z=z, mixed=mixed,
                                           rebuilt=rebuilt, direct=net, discrepancy=diff)))
    return table


def verify_samples(label, positions, factor, reference, result, samples):
    for phase in PLACEMENTS:
        front, back = (positions[side][phase] for side in SIDES)
        comp = study.compare(front[0], back[0], factor, reference)
        estimate = factor*(front[1]-back[1])
        delta = agreement(estimate, saved_interval(comp, 'estimate'), 10*FLOOR*factor.high,
                          'corrected measurement')
        require(result['low_lower'] <= comp['low_pct'] and comp['high_pct'] <= result['high_upper'],
                'observed interval outside bound')
        samples.append(dict(release=label, **study.properties((H, *phase)), **comp,
                            **study.columns(rebuilt=estimate, discrepancy=delta)))


def scaling(label, refs, positions, ranges, records):
    """Check velocity linearity independently of the additive contribution from viscosity."""
    ratio = refs.cases[label].gamma/refs.cases['nominal'].gamma

    def compare(name, measured, previous, scale=ratio, limit=5*FLOOR):
        predicted = axis.fixed(scale)*previous
        delta = agreement(measured, predicted, limit, 'known scaling '+name)
        records.append(dict(release=label, quantity=name, scale=scale, limit=limit, **study.columns(
            measured=measured, nominal=previous, predicted=predicted, discrepancy=delta)))

    for term, scale in ((FLOW, ratio), (VISCOUS, 1.)):
        def effect(k):
            return (interval(refs.front[k, .5, 'pair'], term)
                    -interval(refs.front[k, .5, 'isolated'], term))
        compare(term, effect(label), effect('nominal'), scale, 10*FLOOR)
    for side in SIDES:
        compare(side, *(saved_interval(refs.exact[k], side) for k in (label, 'nominal')))
    old = {r['axis']: r for r in read('r358/ranges.csv') if r['release'] == 'nominal'}
    for row in ranges:
        if row['release'] == label:
            for k in ('minimum', 'maximum'):
                compare(f"{row['axis']}_{k}", saved_interval(row, k), saved_interval(old[row['axis']], k),
                        ratio, 10*FLOOR)
    for i, fn, key in ((0, 'r355/rims.csv', 'net'), (2, 'r357/observations.csv', 'mixed')):
        previous = {(r['side'], float(r['phase_x']), float(r['phase_z'])): saved_interval(r, key)
                    for r in read(fn) if r['release'] == 'nominal' and float(r['h_mm']) == H}
        for side in SIDES:
            for p, q in PLACEMENTS:
                compare(f'{key}_{side}_{p}_{q}', positions[side][p, q][i], previous[side, p, q])


def solve_label(label, refs, tables, checks):
    effect = saved_interval(refs.exact[label], 'effect')
    factor = refs.factor
    bounds, contributions, positions = {}, {}, {}
    for o in outlines(refs, label, checks):
        fields, probes = joint.patches(o.center, o.labs, o.curves['peak', 'fine'])
        checks['patches'].append(dict(**o.meta(), extent=o.extent, clearance=WIDTH-LOCAL-o.extent,
                                      **probes))
        mixed = joint.bound_rows(o.curves, fields, o.meta(), tables['joint'])['mixed']
        bounds[o.side] = mixed
        for d, key in enumerate(axis.DIRECTIONS):
            meta = dict(**o.meta(), axis=key)
            contributions[o.side, d] = axis.one_axis(fields, o.curves, d, meta, tables['axis'])
        positions[o.side] = at_positions(o, fields[FINE.source, ORDER], contributions, mixed,
                                         tables['grid'], checks, tables['checks'])
        print(label, o.side, 'verified', mixed.value, flush=True)

    changes = [axis.contrast(label, d, contributions['facing', d], contributions['far', d],
                             factor, effect, tables['axis']) for d in (0, 1)]
    mixed = study.PERCENT*(factor*axis.add(*(bounds[s] for s in SIDES)))/abs(effect)
    result = axis.enclose(refs.exact[label], *changes, mixed)
    verify_samples(label, positions, factor, refs.exact[label], result, tables['samples'])
    if label.startswith('gamma_'):
        scaling(label, refs, positions, tables['axis']['ranges'], tables['scaling'])
    print(label, result['decision'], result['low_lower'], result['high_upper'], flush=True)
    return dict(release=label, **result)


def summary(refs, results):
    rows = []
    for label, (gap, core, gamma, tilt) in RELEASES.items():
        row = refs.exact[label]
        results_row = results[label]
        role = row['role']
        source = 'r358' if label in GAPS else 'r359'
        observed = saved_interval(row, 'pct')
        require(saved_interval(results_row, 'base') == observed, 'direct discrepancy')
        rows.append(dict(role=role, source=source, gap_mm=gap, core_mm=core, gamma_mm2_s=gamma,
                         tilt_deg=tilt, **study.columns(factor=refs.factor,
                                                        effect=saved_interval(row, 'effect')),
                         **results_row))
    return rows


def run(folder: Path):
    refs, results = inputs()
    folder.mkdir()
    tests = dict(mixed=joint.manufactured(), axes=axis.controls(), cubic=polynomial_checks(),
                 linear=analytic(CubicGrid), patches=[], direct=[], geometry=[], reindex=[],
                 max_relative_level=0.)
    save_json(folder/'controls.json', tests)
    tables = dict(joint={k: [] for k in ('budgets', 'rims', 'uncertainty', 'terms')},
                  axis={k: [] for k in ('budgets', 'uncertainty', 'ranges', 'charges', 'probes',
                                        'sectors')},
                  grid={k: [] for k in ('budgets', 'uncertainty', 'rims')},
                  scaling=[], checks=[], samples=[])
    for label in CHANGES:
        results[label] = solve_label(label, refs, tables, tests)
        save_json(folder/'controls.json', tests)
        for k, values in tables.items():
            if isinstance(values, list):
                if values:
                    write_csv(folder/(k+'.csv'), values)
            else:
                for kind, rows in values.items():
                    write_csv(folder/(k+'_'+kind+'.csv'), rows)
    write_csv(folder/'comparison.csv', summary(refs, results))
    for name, counts in [('joint', (312, 12, 48, 9408)), ('axis', (768, 48, 12, 48, 576, 1536)),
                         ('grid', (1056, 384, 48))]:
        require(tuple(map(len, tables[name].values())) == counts, name+' inventory')
    require(tuple(len(tables[k]) for k in ('scaling', 'checks', 'samples')) == (48, 48, 24),
            'sample inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
