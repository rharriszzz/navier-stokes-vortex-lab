"""Fixed-width miscalibration on the two preselected R365 grids at 7 mm."""
import argparse
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np

from . import ring_assumed_width as model, ring_assumed_width_check as prior
from . import ring_grid_check as study, ring_width_sites as decision
from .ring_average import release_patches
from .ring_contour_check import FINE
from .ring_grid import FLOORS, TAU, analytic
from .ring_map_check import saved_interval
from .ring_mean_direct import grids_for, readings
from .ring_mixed import FLOOR, H, ORDER, upper
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_radius_check import read, save_json
from .ring_reconstruct import controls, norms, reconstruction, repeat_index
from .ring_reconstruct_check import digest
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import integrate_grid, outlines
from .ring_transfer_check import agreement
from .ring_windows import add_allowance, grid_set

LABEL = 'gap_low'
WIDTHS = (0., .375, .380, .400, H)
SOURCES = ('direct', 'polynomial')
SITES = {'lower': (17144, 31758), 'upper': (956, 15608)}
TABLES = ('nodes', 'polynomial_nodes', 'identity', 'settings', 'sensitivity', 'integrals',
          'budgets', 'uncertainty', 'rims', 'charged', 'checks', 'powers', 'bernstein',
          'comparison', 'probes')


def archived(name, sample, side=None):
    rows = [r for r in read('r365/'+name+'.csv') if r['release'] == LABEL and
            r['case'] == sample.name and r.get('side') == side]
    require(len(rows) == 1, 'missing or duplicate R365 row')
    row = rows[0]
    require(all(float(row[k]) == v for k, v in sample.meta().items() if k != 'case'),
            'changed placement or square width')
    return row


def inputs():
    study.verify_manifest('r368', 77)
    refs = prior.inputs()
    cases = readings(LABEL, read('r364/sectors.csv'))[:2]
    require(len(cases) == 2 and {s.name: s.knots for s in cases} == SITES and
            all(s.width == H == .5 for s in cases), 'unplanned grids')
    for sample in cases:
        row = archived('comparison', sample)
        require(row['decision'] == 'pass', 'R365 full-width decision')
        for k in ('factor', 'effect', 'base_pct'):
            term = 'pct' if k == 'base_pct' else k
            require(saved_interval(row, k) == saved_interval(refs.exact[LABEL], term),
                    'changed reference '+k)
    return refs, cases


def checked_grids(o, fields, sample, tables):
    """Repeat R365 and independently compute all polynomial averages and charges."""
    meta = dict(**o.meta(), **sample.meta())
    direct, report = grids_for(o, fields[FINE.source, ORDER], sample)
    saved = archived('nodes', sample, o.side)
    require(all(saved[k] == v if isinstance(v, str) else float(saved[k]) == v
                for k, v in report.items()), 'R365 node identity')
    tables['nodes'].append(dict(**meta, **report))
    grid_tables = {'nodes': tables['polynomial_nodes']}
    polynomial, _ = grid_set(o, fields, H, sample.phase, meta, grid_tables)
    row = grid_tables['nodes'][-1]
    require(row['count'] == report['nodes'] and row['length'] == report['length'],
            'node count or length')
    weight = norms(1.)[0]
    scale = row['length']*weight**2
    numerical = upper(scale*sum(row[k] for k in ('direct', 'refinement', 'primitive', 'order')))
    tail = upper(scale*row['velocity_remainder'])
    charge = upper(numerical+tail)
    combined = upper(charge+report['allowance'])
    require(combined < FLOOR, 'sum of node charges')
    proof = dict(**meta, weight=weight, numerical=numerical, tail=tail, allowance=charge,
                 direct_allowance=report['allowance'], combined=combined)
    require(set(direct) == set(polynomial) == {128, 256, 512}, 'source counts')
    for n, g in polynomial.items():
        ref = direct[n]
        require(all(np.array_equal(a, b) for a, b in zip(g.axes, ref.axes, strict=True)),
                'grid coordinates')
        proof[f'digest_{n}'] = digest(g)
        proof[f'max_delta_{n}'] = within(np.linalg.norm(ref.u-g.u, axis=2), 1e-8, 'node means')
    tables['identity'].append(proof)
    return dict(direct=direct, polynomial=polynomial), dict(direct=report['allowance'],
                                                            polynomial=charge)


def full(o, sample, arrays, charges, cache, signed, checks, tables):
    """Measure each width on unchanged arrays with the full split-arc reconstruction."""
    points = o.curves['peak', 'fine'].path(np.arange(128)*TAU/128)[0]
    previous = archived('charged', sample, o.side)
    nets = {}
    for source, a in product(SOURCES, WIDTHS):
        meta = dict(**o.meta(), **sample.meta(), readings=source, assumed_mm=a)
        kind = reconstruction(a/H)
        grids = {n: kind(g.axes, g.u, g.h) for n, g in arrays[source].items()}
        require(all(g.u is arrays[source][n].u and g.axes is arrays[source][n].axes
                    for n, g in grids.items()), 'mean data changed')
        index = repeat_index(grids[FINE.source], sample.phase, points)
        raw = integrate_grid(o, grids, meta, cache, checks, tables)
        values = {k: add_allowance(v, charges[source]) for k, v in raw.items()}
        summary = study.side_summary(values, o.net, o.labs[FINE.source].release)
        tables['charged'].append(dict(**meta, reindex=index, allowance=charges[source], **summary))
        if a == H:
            for k, v in values.items():
                original = saved_interval(previous, k)
                agreement(v, original, FLOORS[k], 'R365 '+k)
                require(source != 'direct' or v == original, 'direct R365 '+k)
        for term in model.TERMS:
            controls0 = [signed['bernstein', term, i] for i in range(3)]
            predicted = model.evaluate(controls0, a)
            diff = agreement(predicted, values[term], FLOORS[term], term)
            tables['checks'].append(dict(**meta, term=term, **study.columns(
                predicted=predicted, measured=values[term], discrepancy=diff)))
        nets[source, a] = values['net']
    return nets


def signed_controls(refs, integrals, tables):
    reference = refs.exact[LABEL]
    effect = saved_interval(reference, 'effect')
    for i in range(3):
        f, b = [integrals[s]['power', 'net', i] for s in SIDES]
        estimate = refs.factor*(f-b)
        residual = estimate if i else estimate-effect
        pct = study.PERCENT*residual/effect
        tables['powers'].append(dict(index=i, **study.columns(facing=f, far=b, estimate=estimate,
                                                               residual=residual, pct=pct)))
        f, b = [integrals[s]['bernstein', 'net', i] for s in SIDES]
        tables['bernstein'].append(dict(index=i, **study.compare(f, b, refs.factor, reference)))
    _, slope, curve = [saved_interval(r, 'pct') for r in tables['powers']]
    require(slope.high+2*max(0., curve.high) < 0., 'power derivative unresolved')


def columns_for(rows, key):
    require([int(r['index']) for r in rows] == [0, 1, 2], 'control order')
    return tuple(saved_interval(r, key) for r in rows)


def tests_for(rows):
    return decision.inequalities(columns_for(rows, 'pct'), columns_for(rows, 'margin'))


def compare(refs, sample, nets, tables):
    rows = tables['bernstein']
    tests = tests_for(rows)
    base = refs.exact[LABEL]
    old = archived('comparison', sample)
    effect = saved_interval(base, 'effect')
    for source, a in product(SOURCES, WIDTHS):
        meta = dict(release=LABEL, **sample.meta(), readings=source, assumed_mm=a)
        f, b = [nets[s][source, a] for s in SIDES]
        row = study.compare(f, b, refs.factor, base)
        tables['comparison'].append(dict(**meta, **row))
        projected = {k: model.evaluate(columns_for(rows, k), a)
                     for k in ('estimate', 'pct', 'margin', 'change_pct')}
        check = {}
        for k, multiplier in [('estimate', 1.), ('pct', 100/abs(effect).low),
                              ('change_pct', 100/abs(effect).low)]:
            tolerance = 2*FLOOR*refs.factor.high*multiplier
            measured = saved_interval(row, k)
            check['delta_'+k] = agreement(projected[k], measured, tolerance, k)
            if a == H:
                original = saved_interval(old, k)
                agreement(measured, original, tolerance, 'archived '+k)
                require(source != 'direct' or measured == original, 'direct estimate '+k)
        outcome = decision.classify(tests, Fraction(str(a)))['decision']
        require(outcome == row['decision'] == study.DECISIONS[projected['margin'].sign],
                'different finite and continuous decisions')
        tables['probes'].append(dict(**meta, decision=outcome, **study.columns(**projected, **check)))
    return tests


def intersection(sites, tables):
    old = read('r367/crossings.csv')
    rows = [dict(site=k, **r) for k, t in sites.items() for r in decision.boundaries(t)]
    original = [r for r in rows if r['site'] == 'original']
    require(len(original) == len(old) == 5 and
            all(all(str(r[k]) == v for k, v in ref.items())
                for r, ref in zip(original, old, strict=True)), 'R367 decision boundaries')
    tables['crossings'] = rows
    tables['common'] = [decision.common_pass(sites, rows)]
    tables['decisions'] = []
    for j in range(501):
        a = Fraction(j, 1000)
        for name, tests in sites.items():
            tables['decisions'].append(dict(site=name, assumed_mm=float(a),
                                             **decision.classify(tests, a)))


def run(folder: Path):
    refs, cases = inputs()
    folder.mkdir()
    tables = {name: [] for name in TABLES}
    checks = dict(geometry=[], direct=[], max_relative_level=0., polynomial=controls(),
                  coefficients=model.manufactured(),
                  affine=[analytic(reconstruction(a/H)) for a in WIDTHS])
    sites = {'original': tests_for(read('r367/bernstein.csv'))}
    local = {c.name: {name: [] for name in TABLES} for c in cases}
    integrals, nets = ({c.name: {} for c in cases} for _ in range(2))
    for o in outlines(refs, LABEL, checks):
        fields = release_patches(o, FINE.source)
        cache = AxisCuts()
        for sample in cases:
            name = sample.name
            group = local[name]
            arrays, charges = checked_grids(o, fields, sample, group)
            signed = prior.signed(o, arrays['direct'], upper(sum(charges.values())),
                                  cache, checks, group)
            integrals[name][o.side] = signed
            nets[name][o.side] = full(o, sample, arrays, charges, cache, signed, checks, group)
            print(o.side, name, 'verified readings and signed integrals', flush=True)
            save_json(folder/'controls.json', checks)
    for sample in cases:
        name = sample.name
        group = local[name]
        signed_controls(refs, integrals[name], group)
        sites[name] = compare(refs, sample, nets[name], group)
        require(tuple(map(len, group.values())) ==
                (2, 2, 2, 288, 48, 24, 440, 160, 20, 20, 40, 3, 3, 10, 10), 'inventory')
        for key, values in group.items():
            tables[key].extend(dict(site=name, **r) for r in values)
    intersection(sites, tables)
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)
    for r in tables['decisions']:
        if r['assumed_mm'] in WIDTHS:
            print(r['site'], r['assumed_mm'], r['decision'], r['pass_slack'])
    print(tables['common'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
