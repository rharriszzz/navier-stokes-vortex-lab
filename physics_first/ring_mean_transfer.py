"""Apply the common-width reconstruction to the six remaining frozen releases."""
import argparse
from itertools import product
from pathlib import Path

from . import ring_grid_check as study, ring_mean_bound_check as joint
from . import ring_mean_range_check as axis, ring_mean_direct_check as direct
from .ring_average import release_patches
from .ring_calibration import interval
from .ring_contour_check import FINE
from .ring_grid import GAPS, PLACEMENTS, analytic
from .ring_map_check import FLOW, VISCOUS, saved_interval
from .ring_mean_direct import Reading
from .ring_mixed import FLOOR, ORDER
from .ring_offsets import DIRECTIONS, PHASES
from .ring_offsets_check import add, fixed
from .ring_phase import AxisCuts
from .ring_radius import require
from .ring_radius_check import read, save_json
from .ring_reconstruct import controls, reconstruction
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import CHANGES, RELEASES, outlines
from .ring_transfer_check import agreement

FULL = Reading('full', 1., (0, PHASES//2))
POINT = tuple(Reading('point', 0., (p*PHASES, q*PHASES)) for p, q in PLACEMENTS)
CASES = (*POINT, FULL)


def inputs():
    study.verify_manifest('r366', 72)
    refs, _, old, *_ = direct.inputs()
    points = {(r['release'], float(r['phase_x']), float(r['phase_z'])): r
              for r in read('r359/samples.csv')}
    require(set(points) == {(k, *p) for k, p in product(CHANGES, PLACEMENTS)}, 'point inventory')
    for (label, _, _), r in points.items():
        require(r['decision'] == 'pass', 'previous point decision')
        for k in ('factor', 'effect'):
            require(saved_interval(r, k) == saved_interval(refs.exact[label], k), 'previous '+k)
    for r in read('r359/comparison.csv'):
        require(r['decision'] == 'sufficient' and saved_interval(r, 'base') ==
                saved_interval(refs.exact[r['release']], 'pct'), 'point enclosure')
    return refs, points, old


def signed_limits(factor, effect, limits):
    require(factor.sign == 'positive' and effect.sign == 'negative', 'percentage scale')
    records = {}
    for name in joint.LIMITS:
        a, b = (limits[side][name] for side in SIDES)
        value = a-b if name == 'constant' else add(a, b)
        denom = effect if name == 'constant' else abs(effect)
        records[name] = study.PERCENT*(factor*value)/denom
    return study.columns(factor=factor, effect=effect, **records)


def scale_check(label, refs, tables):
    ratio = refs.cases[label].gamma/refs.cases['nominal'].gamma

    def check(name, current, nominal, scale=ratio):
        predicted = fixed(scale)*nominal
        delta = agreement(current, predicted, 10*FLOOR, 'strength scaling '+name)
        tables['scaling'].append(dict(release=label, quantity=name, scale=scale, **study.columns(
            measured=current, nominal=nominal, predicted=predicted, discrepancy=delta)))

    for term, scale in ((FLOW, ratio), (VISCOUS, 1.)):
        def effect(k):
            return interval(refs.front[k, .5, 'pair'], term)-interval(refs.front[k, .5, 'isolated'], term)
        check(term, effect(label), effect('nominal'), scale)
    nominal = {r['side']: r for r in read('r363/rims.csv') if r['release'] == 'nominal'}
    current = {r['side']: r for r in tables['joint']['rims'] if r['release'] == label}
    new = next(r for r in tables['samples'] if r['release'] == label and r['case'] == 'full')
    old = next(r for r in read('r362/comparison.csv') if r['release'] == 'nominal' and
               (float(r['width_mm']), float(r['phase_x']), float(r['phase_z'])) == (.5, *FULL.phase))
    for side in SIDES:
        check(side, *(saved_interval(refs.exact[g], side) for g in (label, 'nominal')))
        check('full_'+side, saved_interval(new, side), saved_interval(old, side))
        for k in ('constant', 'mixed'):
            check(k+'_'+side, saved_interval(current[side], k), saved_interval(nominal[side], k))
    ref = {(r['axis'], int(r['width_index'])): r for r in read('r364/ranges.csv')
           if r['release'] == 'nominal'}
    for r in tables['axis']['ranges']:
        if r['release'] == label:
            d, q = r['axis'], int(r['width_index'])
            for key in ('minimum', 'maximum'):
                check(f'{d}_{q}_{key}', saved_interval(r, key), saved_interval(ref[d, q], key))


def verify_sides(o, sources, responses, points, limit, checks, tables):
    grid = tables['grid']
    full = direct.measure(o, (FULL,), limit, grid, checks)[FULL.name]
    source = sources[FINE.source, ORDER]
    cache = AxisCuts()
    results = {}
    for case in CASES:
        meta = dict(**o.meta(), **case.meta())
        if case == FULL:
            net, pieces, independent = full
        else:
            net = saved_interval(points[o.label, *case.phase], o.side)
            pieces, independent = direct.components(o, source, case, cache, meta, net, limit, grid)
        contributions = {}
        tests = {}
        for d, a, p in zip(DIRECTIONS, responses, case.phase, strict=True):
            value = a.at(p, case.ratio)
            tests['difference_'+d] = agreement(value, pieces[d], FLOOR, 'signed '+d)
            contributions[d] = value
        c = saved_interval(limit, 'constant')
        total = add(o.net, c, *contributions.values(), pieces['mixed'])
        delta = agreement(total, net, 6*FLOOR, 'rebuilt flux')
        tables['checks'].append(dict(**meta, **study.columns(base=o.net, constant=c, **contributions,
            mixed=pieces['mixed'], **tests, rebuilt=total, direct=net, independent=independent,
            discrepancy=delta)))
        results[case] = (net, total, independent)
    return results


def verify_estimates(refs, label, sides, points, envelope, tables):
    ends = {r['width_index']: r for r in tables['axis']['widths'] if r['release'] == label}
    for case in CASES:
        (a, x, m), (b, y, n) = (sides[s][case] for s in SIDES)
        comp = study.compare(a, b, refs.factor, refs.exact[label])
        measured = saved_interval(comp, 'estimate')
        if case != FULL:
            old = points[label, *case.phase]
            for key in ('estimate', 'pct', 'margin'):
                require(saved_interval(comp, key) == saved_interval(old, key), 'R359 '+key)
        rebuilt = refs.factor*(x-y)
        independent = refs.factor*(m-n)
        diff = agreement(rebuilt, measured, 12*FLOOR*refs.factor.high, 'rebuilt estimate')
        other = agreement(independent, measured, 12*FLOOR*refs.factor.high, 'split estimate')
        endpoint = ends[16 if case == FULL else 0]
        for bounds in (endpoint, envelope):
            require(bounds['low_lower'] <= comp['low_pct'] and comp['high_pct'] <= bounds['high_upper'],
                    'outside enclosure')
        tables['samples'].append(dict(release=label, **case.meta(), **comp,
            **study.columns(rebuilt=rebuilt, independent=independent, discrepancy=diff, difference=other)))


def solve(refs, label, points, tables, tests):
    limits, responses, sides = {}, {}, {}
    for o in outlines(refs, label, tests):
        sources = release_patches(o, FINE.source)
        tests['patches'].append(joint.probes(o, sources))
        limits[o.side] = joint.bound(o, sources, tables['joint'])
        response = responses[o.side] = axis.two_axes(o, sources, tables['axis'])
        row = tables['joint']['rims'][-1]
        sides[o.side] = verify_sides(o, sources, response, points, row, tests, tables)
        print(label, o.side, 'verified', flush=True)
    effect = saved_interval(refs.exact[label], 'effect')
    common = signed_limits(refs.factor, effect, limits)
    tables['limits'].append(dict(release=label, **common))
    scale = study.PERCENT*refs.factor/effect
    changes = [axis.contrast(label, d, responses, scale, tables['axis']) for d in (0, 1)]
    result = axis.enclose(label, refs.exact[label], common, changes, tables['axis'])
    verify_estimates(refs, label, sides, points, result, tables)
    if label.startswith('gamma_'):
        scale_check(label, refs, tables)
    print(label, result['decision'], result['low_lower'], result['high_upper'], flush=True)
    return result


def summary(refs, results):
    rows = []
    for label, (gap, core, gamma, tilt) in RELEASES.items():
        ideal = refs.exact[label]
        row = results[label]
        require(saved_interval(row, 'base') == saved_interval(ideal, 'pct'), 'reference')
        rows.append(dict(role=ideal['role'], source='r364' if label in GAPS else 'r366',
                         gap_mm=gap, core_mm=core, gamma_mm2_s=gamma, tilt_deg=tilt,
                         **study.columns(factor=refs.factor, effect=saved_interval(ideal, 'effect')),
                         **row))
    return rows


def run(folder: Path):
    refs, points, results = inputs()
    folder.mkdir()
    tests = dict(geometry=[], direct=[], max_relative_level=0., patches=[], **joint.manufactured(),
                 response=axis.manufactured(), polynomial=controls(), affine=analytic(reconstruction(1.)))
    save_json(folder/'controls.json', tests)
    names = dict(joint='budgets uncertainty terms rims',
                 axis='budgets uncertainty probes charges sectors ranges widths comparison',
                 grid='nodes budgets uncertainty rims charged terms sides')
    tables = {k: {n: [] for n in v.split()} for k, v in names.items()}
    for k in ('checks', 'limits', 'samples', 'scaling'):
        tables[k] = []
    for label in CHANGES:
        results[label] = solve(refs, label, points, tables, tests)
        save_json(folder/'controls.json', tests)
        for k, v in tables.items():
            if k in names:
                for name, rows in v.items():
                    write_csv(folder/(k+'_'+name+'.csv'), rows)
            else:
                write_csv(folder/(k+'.csv'), v)
    write_csv(folder/'comparison.csv', summary(refs, results))
    expected = dict(joint=(312, 72, 9408, 12), axis=(768, 48, 384, 48, 13056, 204, 102, 6),
                    grid=(12, 264, 96, 12, 12, 480, 60))
    for name, counts in expected.items():
        require(tuple(map(len, tables[name].values())) == counts, name+' inventory')
    require([len(tables[k]) for k in ('checks', 'limits', 'samples', 'scaling')] ==
            [60, 6, 30, 156], 'comparison inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
