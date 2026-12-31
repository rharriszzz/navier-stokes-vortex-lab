"""R435. Exact limits, attainable lists and physical position assignments."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

from .ring_lag_edges_check import span
from .ring_lag_mismatch_cases import scenarios as unrestricted_cases
from .ring_lag_mismatch_check import Catalog, axes, condition
from .ring_lag_report import contains
from .ring_lag_report_check import costs, masks_as_fields
from .ring_lag_sequence_audit import analyze, compare
from .ring_lag_sequence_cases import scenarios
from .ring_lag_sequence_inputs import recover
from .ring_lag_sequence import calibrate
from .ring_lag_steps_check import inputs_for
from .ring_lag_zero import H, ZERO, Pair
from .ring_lag_zero_audit import compare as earlier
from .ring_lag_zero_cases import scenarios as previous_cases
from .ring_lag_zero_check import VARIABLES, bounds, record, sweep
from .ring_movements_check import vector
from .ring_radius import require
from .ring_thresholds import write_csv

TERMS = {(0, 0): 'zero', **VARIABLES}


def endpoints(tables, prior):
    """Recover both physical R434 models at every archived zero radius."""
    cases = {n: (h, k, t) for n, h, k, t in previous_cases()}
    stages = {(r['scenario'], r['mode'], r['interval']): r for r in prior['ranges']}
    rows = {(r['scenario'], r['sample'], r['mode']): r for r in prior['summary']}
    for (name, i, mode), row in rows.items():
        if mode != 'shared':
            continue
        h, k, t = cases[name]
        r = row['rho']
        analysis = analyze(calibrate(h, k, r), t)
        result = dict(scenario=name, sample=i, rho=r)
        for key, delta in (('shared', ZERO), ('separate', 2*r)):
            old = rows[name, i, key]
            saved = stages[name, key, old['interval']]
            here = analysis.at(delta)
            require(here.state == old['state'] and vector(here.stage.tiles) == saved['tiles']
                    and all(old[j] == v for j, v in masks_as_fields(here.union).items()),
                    'R434 endpoint decisions')
            result[key] = saved['tiles']
        tables['endpoints'].append(result)
    require(len(cases) == 43 and len(tables['endpoints']) == 253, 'R434 endpoint inventory')


def unrestricted(tables, prior):
    """Without position information a constant zero always realizes the steps."""
    cases = {n: (tuple(map(Pair, h)), t) for n, h, t in unrestricted_cases()}
    for row in prior['unrestricted']:
        h, t = cases[row['scenario']]
        for r in (ZERO, H):
            a = analyze(calibrate(h, row['kappa'], r), t)
            stage, = a.stages
            require(vector(stage.tiles) == row['tiles'] and
                    all(row[j] == v for j, v in masks_as_fields(stage.union).items()),
                    'unrestricted steps changed')
            for d in {ZERO, 2*r}:
                require(a.at(d).state == row['state'], 'unrestricted endpoint')
        tables['unrestricted'].append(dict(row))
    require(len(cases) == 69 and len(tables['unrestricted']) == 301, 'unrestricted inventory')


def checks_at(name, checks):
    maximum = checks['ordered'].model.maximum
    cuts = {ZERO, maximum} | {s.span.lo for a in checks.values() for s in a.stages}
    values = cuts | {(x+y)/2 for x, y in pairwise(sorted(cuts))}
    if name.startswith(('A-', 'B-', 'four-')):
        values.update(map(F, ('0.005', '0.01', '0.015', '0.02', '0.03', '0.04')))
    if name in ('B-shared', 'B-relaxed', 'four-counts', 'conflict', 'half-open-from-zero'):
        values.add(F(1, 10**18))
    return sorted(x for x in values if x <= maximum)


def _physical(tables, ref, check, piece, delta, geometries, shared):
    """Re-read all marks, retaining one sequence for every match at this tile."""
    h = check.model.pairs
    point = check.target.at(piece.m, piece.p)
    start = len(tables['assignments'])
    record(tables, ref, h, point, piece, geometries, shared)
    sections = check.support((piece.tile,), delta)
    steps = piece.witness.steps
    rows = tables['assignments'][start:]
    for j, (rec, allowed, row) in enumerate(zip(steps, sections, rows, strict=True), 1):
        require(any(contains(s, rec.z) for s in allowed), 'missing actual position')
        row['change'] = rec.z-steps[j-2].z if j > 1 else None
        for n, s in enumerate(allowed, 1):
            tables['positions'].append(dict(**ref, pair=j, part=n, **span(s)))


def samples(tables, name, checks, geometries, shared):
    for i, d in enumerate(checks_at(name, checks), 1):
        for mode, a in checks.items():
            ref = dict(scenario=name, sample=i, mode=mode)
            here = a.at(d)
            tables['summary'].append(dict(**ref, change=d, interval=1+a.stages.index(here.stage),
                state=here.state, bands=len(here.bands), pieces=len(here.pieces),
                feasible_pieces=sum(p.masks is not None for p in here.pieces),
                joint=here.joint.tile if here.joint else None, **masks_as_fields(here.union)))
            for n, rows in enumerate(here.bands, 1):
                tables['bands'].append(dict(**ref, band=n, **bounds(rows)))
            for p in here.pieces:
                key = dict(**ref, tile=p.tile)
                largest = None
                if p.witness:
                    largest = max((abs(x.z-y.z) for x, y in pairwise(p.witness.steps)), default=ZERO)
                    require(largest <= d, 'change exceeds limit')
                    _physical(tables, key, a, p, d, geometries, shared)
                tables['pieces'].append(dict(**key, minus=p.m, plus=p.p,
                                             max_change=largest, feasible=int(p.masks is not None)))


def build(inputs, certificates, prior):
    tables = defaultdict(list)
    orders, geometries, _, _ = inputs
    catalog = Catalog(tables, orders, certificates)
    require(tables['scopes'] == prior['scopes'], 'R434 scopes')
    endpoints(tables, prior)
    unrestricted(tables, prior)
    shared = {}
    for name, history, k, r, t in scenarios():
        inputs_for(tables, name, tuple(o.step for o in history), t)
        tables['cases'][-1].update(kappa=k, rho=r)
        for i, obs in enumerate(history, -len(history)):
            tables['steps'][i].update(r_plus_lo=obs.plus[0], r_plus_hi=obs.plus[1],
                                      r_minus_lo=obs.minus[0], r_minus_hi=obs.minus[1])
        checks = compare(history, k, r, t)
        actual = checks['ordered']
        old = earlier(history, k, t)
        for d, mode in ((ZERO, 'shared'), (2*r, 'separate')):
            require(actual.at(d).stage.tiles == tuple(p.tile for p in old[mode].at(r).pieces),
                    'common and separate limits')
        backwards = compare(history[::-1], k, r, t)
        for mode, analysis in checks.items():
            require(analysis.stages == backwards[mode].stages, 'reversing a history changed a decision')
            sweep(tables, name, analysis, catalog, certificates)
        for i, part in enumerate(actual.model.regions, 1):
            for j, (v, w, base, rate, strict) in enumerate(part, 1):
                tables['constraints'].append(dict(scenario=name, component=i, row=j,
                    term=TERMS[v, w], base=base, rate=rate, strict=int(strict)))
        for i, (box, masks) in enumerate(actual.tiles, 1):
            starts = {mode: condition(a.cuts[i-1]) for mode, a in checks.items()}
            tables['tiles'].append(dict(scenario=name, tile=i, **axes(box), **starts,
                feasible=int(masks is not None), **masks_as_fields(masks), **costs(masks, catalog.pools)))
        samples(tables, name, checks, geometries, shared)
    require(len({r['scenario'] for r in tables['cases']}) == len(tables['cases']) == 72,
            'R435 scenario inventory')
    return tables


def run(folder: Path):
    tables = build(*recover())
    folder.mkdir()
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)
        print(name, len(records))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
