"""Width sensitivity at the single R361 miss, retaining the true square means."""
import argparse
from itertools import product
from math import fsum
from pathlib import Path

import numpy as np

from . import ring_assumed_width as model, ring_grid_check as study, ring_reconstruct_check as old
from .ring_average import release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import FLOORS, TAU, analytic, separation
from .ring_map_check import SETTINGS, saved_interval
from .ring_mean_direct import Reading, grids_for
from .ring_mixed import FLOOR, H, ORDER, upper
from .ring_offsets import PHASES
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_radius_check import read, save_json
from .ring_reconstruct import controls, reconstruction, repeat_index
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import integrate_grid, outlines, verify_level
from .ring_transfer_check import agreement
from .ring_windows import add_allowance, grid_set

LABEL = 'gap_low'
PHASE = (0., .5)
KEY = (LABEL, H, *PHASE)
WIDTHS = (0., .125, .25, .3125, .34375, .375, .4375, H)
SOURCES = ('original', 'direct')
META = dict(release=LABEL, true_mm=H, **study.properties((H, *PHASE)))


def archived(name, side=None):
    rows = [r for r in read(name+'.csv') if old.index(r) == KEY and r.get('side') == side]
    require(len(rows) == 1 and float(rows[0]['h_mm']) == H, 'missing or duplicate '+name)
    return rows[0]


def inputs():
    study.verify_manifest('r367', 58)
    refs = old.inputs()[0]
    for name, decision in [('r361', 'fail'), ('r362', 'pass')]:
        row = archived(name+'/comparison')
        require(row['decision'] == decision, 'endpoint identity')
        for term in ('effect', 'factor'):
            require(saved_interval(row, term) == saved_interval(refs.exact[LABEL], term), term)
    return refs


def readings(o, tables):
    fields = release_patches(o, FINE.source)
    meta = dict(**o.meta(), width_mm=H, **study.properties((H, *PHASE)))
    original, _ = grid_set(o, fields, H, PHASE, meta, tables)
    report = tables['nodes'][-1]
    saved = archived('r362/nodes', o.side)
    require(all(float(saved[k]) == v for k, v in report.items() if k not in ('release', 'side')),
            'changed R362 node checks')
    _, proof = old.reconstruct(o, original, report, archived('r361/charged', o.side), H, PHASE)
    identity = archived('r362/identity', o.side)
    sample = Reading('full', 1., (0, PHASES//2))
    require(sample.phase == PHASE and sample.width == H, 'direct grid')
    direct, check = grids_for(o, fields[FINE.source, ORDER], sample)
    for n, grid in original.items():
        require(proof[f'digest_{n}'] == identity[f'digest_{n}'], 'changed readings')
        require(all(np.array_equal(a, b) for a, b in zip(grid.axes, direct[n].axes, strict=True)),
                'different direct axes')
        diff = np.linalg.norm(grid.u-direct[n].u, axis=2)
        proof[f'max_delta_{n}'] = within(diff, 1e-8, 'every direct node')
    require(proof['allowance'] == float(identity['allowance']), 'changed node allowance')
    tables['identity'].append(dict(**meta, **proof))
    tables['direct_nodes'].append(dict(**meta, **check))
    return dict(original=original, direct=direct), dict(original=proof['allowance'],
                                                       direct=check['allowance'])


def settings(o, grids, cache, checks, tables):
    """Compute the power and Bernstein representations at every signed refinement."""
    groups = {}
    for origin in ORIGINS:
        rows = groups[origin] = {}
        for name, orders in SETTINGS.items():
            rim = o.curves[origin, name]
            grid = grids[orders.source]
            edges = cache.get(rim, grid.axes)
            verify = verify_level(o, origin, checks) if name == 'fine' else None
            rows[name] = model.integrate(rim, grid, edges, verify=verify)
            if name == 'fine':
                for count in (4, 8):
                    rows[f'gauss_{count}'] = model.integrate(rim, grid, edges, count)
                alt = o.alternate[origin]
                other = cache.get(alt, grid.axes)
                separation(edges, other)
                rows['independent'] = model.integrate(alt, grid, other, independent=True)
                within(rows['fine'][2]-rows['independent'][2], 1e-8, 'area')
        for name, (values, drift, area) in rows.items():
            for b, basis in enumerate(model.BASES):
                for i in range(3):
                    tables['settings'].append(dict(side=o.side, origin=origin, setting=name,
                        area_mm2=area, basis=basis, index=i, net=values[b, i, 0],
                        circulation=values[b, i, 1], net_drift=drift[b, i, 0],
                        circulation_drift=drift[b, i, 1]))
    return groups


def signed(o, grids, allowance, cache, checks, tables):
    groups = settings(o, grids, cache, checks, tables)
    result = {}
    for b, i, t in product(range(2), range(3), range(2)):
        term = model.TERMS[t]
        basis = model.BASES[b]
        key = dict(side=o.side, term=term, basis=basis, index=i)
        floor = FLOORS[term]
        centers, budgets = [], []
        for origin, rows in groups.items():
            def value(setting, component=0):
                return rows[setting][component][b, i, t]

            fine = value('fine')
            centers.append(fine)
            delta = {k: within(fine-value(f'{k}_{n}'), floor, k) for k, n in study.MID.items()}
            items = dict(floor=floor, **delta,
                         independent=within(fine-value('independent'), floor, 'moments'),
                         drift=max(value('fine', 1), value('independent', 1)))
            budgets.append(dict(origin=origin, **items, subtotal=upper(fsum(items.values()))))
        shift = within(centers[0]-centers[1], floor, 'origin')
        error = upper(shift+max(r['subtotal'] for r in budgets))
        charged = add_allowance(Interval.around(centers[0], error), allowance)
        result[basis, term, i] = charged
        tables['sensitivity'].extend(dict(**key, **r, shift=shift, sensitivity=error,
                                            allowance=allowance) for r in budgets)
        tables['integrals'].append(dict(**key, **charged.columns('integral')))
    return result


def full(o, arrays, charges, cache, signed_values, checks, tables):
    """Reconstruct afresh, including sign cuts, on original and direct readings."""
    pts = o.curves['peak', 'fine'].path(np.arange(128)*TAU/128)[0]
    nets = {}
    for source, a in product(SOURCES, WIDTHS):
        meta = dict(**META, side=o.side, readings=source, assumed_mm=a)
        kind = reconstruction(a/H)
        grids = {n: kind(g.axes, g.u, g.h) for n, g in arrays[source].items()}
        require(all(g.u is arrays[source][n].u and g.axes is arrays[source][n].axes
                    for n, g in grids.items()), 'reading identity')
        index = repeat_index(grids[FINE.source], PHASE, pts)
        raw = integrate_grid(o, grids, meta, cache, checks, tables)
        values = {k: add_allowance(v, charges[source]) for k, v in raw.items()}
        summary = study.side_summary(values, o.net, o.labs[FINE.source].release)
        tables['charged'].append(dict(**meta, reindex=index, allowance=charges[source], **summary))
        for term in model.TERMS:
            controls0 = [signed_values['bernstein', term, i] for i in range(3)]
            predicted = model.evaluate(controls0, a)
            diff = agreement(predicted, values[term], FLOORS[term], term)
            tables['checks'].append(dict(**meta, term=term, **study.columns(
                predicted=predicted, measured=values[term], discrepancy=diff)))
        if a in (0., H):
            prior = archived(('r361' if a == 0. else 'r362')+'/charged', o.side)
            for k, v in values.items():
                agreement(v, saved_interval(prior, k), FLOORS[k], 'endpoint '+k)
        nets[source, a] = values['net']
    return nets


def compare(refs, integrals, nets, tables):
    base = refs.exact[LABEL]
    factor, effect = refs.factor, saved_interval(base, 'effect')
    for i in range(3):
        f, b = [integrals[s]['power', 'net', i] for s in SIDES]
        estimate = factor*(f-b)
        residual = estimate if i else estimate-effect
        pct = study.PERCENT*residual/effect
        tables['powers'].append(dict(index=i, **study.columns(facing=f, far=b, estimate=estimate,
                                                               residual=residual, pct=pct)))
        f, b = [integrals[s]['bernstein', 'net', i] for s in SIDES]
        tables['bernstein'].append(dict(index=i, **study.compare(f, b, factor, base)))

    def controls_for(term):
        return [saved_interval(row, term) for row in tables['bernstein']]

    tables['crossings'] = model.boundaries(controls_for('pct'), controls_for('margin'))
    for source, a in product(SOURCES, WIDTHS):
        meta = dict(**META, readings=source, assumed_mm=a)
        f, b = [nets[s][source, a] for s in SIDES]
        row = study.compare(f, b, factor, base)
        tables['comparison'].append(dict(**meta, **row))
        projected = {k: model.evaluate(controls_for(k), a) for k in ('estimate', 'pct', 'margin')}
        check = {}
        for k, multiplier in [('estimate', 1.), ('pct', 100/abs(effect).low)]:
            tolerance = 2*FLOOR*factor.high*multiplier
            measured = saved_interval(row, k)
            check['delta_'+k] = agreement(projected[k], measured, tolerance, k)
            if a in (0., H):
                prior = archived(('r361' if a == 0. else 'r362')+'/comparison')
                agreement(measured, saved_interval(prior, k), tolerance, 'archived '+k)
        decision = study.DECISIONS[projected['margin'].sign]
        require(decision == row['decision'], 'probe decision mismatch')
        tables['probes'].append(dict(**meta, decision=decision, **study.columns(**projected, **check)))


def run(folder: Path):
    refs = inputs()
    folder.mkdir()
    tables = {k: [] for k in ('nodes', 'identity', 'direct_nodes', 'settings', 'sensitivity',
                              'integrals', 'budgets', 'uncertainty', 'rims', 'charged', 'checks',
                              'powers', 'bernstein', 'crossings', 'comparison', 'probes')}
    checks = dict(geometry=[], direct=[], max_relative_level=0., polynomial=controls(),
                  coefficients=model.manufactured(),
                  affine=[analytic(reconstruction(a/H)) for a in WIDTHS])
    save_json(folder/'controls.json', checks)
    integrals, nets = {}, {}
    for o in outlines(refs, LABEL, checks):
        cache = AxisCuts()
        arrays, charges = readings(o, tables)
        print(o.side, 'verified all node arrays', flush=True)
        values = signed(o, arrays['original'], upper(sum(charges.values())), cache, checks, tables)
        integrals[o.side] = values
        nets[o.side] = full(o, arrays, charges, cache, values, checks, tables)
        save_json(folder/'controls.json', checks)
        print(o.side, 'verified signed coefficients and full reconstructions', flush=True)
    compare(refs, integrals, nets, tables)
    require(tuple(map(len, tables.values())) ==
            (2, 2, 2, 288, 48, 24, 704, 256, 32, 32, 64, 3, 3, 5, 16, 16), 'inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)
    for r in tables['crossings']:
        print(r['test'], r['lower_mm'], r['upper_mm'], r['boundary'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
