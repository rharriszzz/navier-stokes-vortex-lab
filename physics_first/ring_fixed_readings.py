"""Replay matched observations, then change only the inverse on those same nodes."""
from collections import defaultdict
from fractions import Fraction as F

import numpy as np

from . import ring_grid_check as grid
from .ring_contour_check import FINE
from .ring_cubic import CubicGrid
from .ring_far import ORIGINS
from .ring_fixed_endpoint import one, rows, sensitivity
from .ring_gap_point import cost
from .ring_gap_width import FULL, full_charge
from .ring_gap_width_check import interior
from .ring_grid import TAU, planar_velocity
from .ring_map_check import saved_interval
from .ring_mean_direct import grids_for, readings
from .ring_mean_transfer import CASES
from .ring_mixed import FLOOR, H, ORDER, upper
from .ring_phase import AxisCuts, reindex
from .ring_radius import require, within
from .ring_radius_check import read
from .ring_reconstruct import reconstruction, repeat_index
from .ring_reconstruct_check import digest
from .ring_sides import SIDES
from .ring_transfer import integrate_grid
from .ring_windows import add_allowance


def locations(label):
    """The changed releases reuse the vertical half-shift at two true widths."""
    if label == 'nominal':
        cases = readings(label, read('r364/sectors.csv'))
        sites = {c.name: c.phase for c in cases}
    else:
        cases = CASES
        names = ('aligned', 'z_half', 'x_half', 'both_half')
        sites = dict(zip(names, (c.phase for c in cases[:-1]), strict=True))
        require(cases[-1].phase == sites['z_half'], 'full-square site')
    require(len(set(sites.values())) == 4, 'site identity')
    return cases, sites


def match(actual, saved, name):
    """Check every computed field, including empty cells on shorter quadrature rows."""
    for key, value in actual.items():
        text = '' if value is None else str(value)
        require(saved[key] == text, f'changed {name} {key} for {saved["release"]}')
    require(all(not saved[k] for k in saved.keys()-actual.keys()), 'missing '+name+' fields')


def recover(o, source, case, cache, controls):
    """The old point estimator used Newton differences as the alternate path."""
    point = case.width == 0.
    path = 'r359/grid_' if point else ('r365/' if o.label == 'nominal' else 'r366/grid_')
    meta = dict(**o.meta(), **case.meta())
    keys = dict(side=o.side, phase_x=case.phase[0], phase_z=case.phase[1])
    grids, report = grids_for(o, source, case)
    if point:
        meta = dict(**o.meta(), **grid.properties((H, *case.phase)))
        grids = {n: CubicGrid(g.axes, g.u, g.h) for n, g in grids.items()}
        points = o.curves['peak', 'fine'].path(np.arange(128)*np.pi/64)[0]
        reindex(grids[FINE.source], case.phase,
                lambda x: planar_velocity(o.labs[FINE.source], x), points)
    else:
        match(dict(**meta, **report), one(path+'nodes', o.label, **keys), path+'nodes')
    raw = defaultdict(list)
    values = integrate_grid(o, grids, meta, cache, controls, raw)
    for name, records in raw.items():
        prior = rows(path+name, o.label, **keys)
        for r, saved in zip(records, prior, strict=True):
            match(r, saved, path+name)
    if not point:
        values = {k: add_allowance(v, report['allowance']) for k, v in values.items()}
        summary = grid.side_summary(values, o.net, o.labs[FINE.source].release)
        match(dict(**meta, allowance=report['allowance'], **summary),
              one(path+'charged', o.label, **keys), path+'charged')
    return values['net'], grids, report


def matched(refs, outlines, sources, cases, caches, controls, tables):
    """Finish all matched checks for this release before any fixed-width comparison."""
    label = outlines['facing'].label
    retained = {}
    for case in cases:
        nets = []
        for side in SIDES:
            o = outlines[side]
            net, grids, report = recover(o, sources[side][FINE.source, ORDER], case,
                                         caches[side], controls)
            retained[side, case] = grids, report
            nets.append(net)
        data = grid.compare(*nets, refs.factor, refs.exact[label])
        current = dict(release=label, **case.meta(), **data)
        path = 'r365/comparison' if label == 'nominal' else 'r366/samples'
        record = one(path, label, case=case.name, phase_x=case.phase[0], phase_z=case.phase[1])
        # R366 also contains two historical reconstructions of the matched data.
        # The measured estimate and its decomposition precede those columns.
        match(current, {k: record[k] for k in current}, path)
        if case.width == 0.:
            prior = one('r359/samples', label, phase_x=case.phase[0], phase_z=case.phase[1])
            require(all(str(v) == prior[k] for k, v in data.items()), 'point identity')
        tables['matched'].append(dict(**current, assumed_mm=case.width, source=path))
    return retained


def fixed(o, original, report, case, cache, controls, tables):
    """Bind all source orders by identity and digest, including the point samples."""
    meta = dict(**o.meta(), **case.meta(), assumed_mm=H)
    inverse = reconstruction(1.)
    grids = {n: inverse(g.axes, g.u, g.h) for n, g in original.items()}
    for n, g in grids.items():
        require(g.axes is original[n].axes and g.u is original[n].u and g.ratio == 1.
                and digest(g) == report['digest_'+str(n)], 'changed axes, nodes or inverse')
    points = o.curves['peak', 'fine'].path(np.arange(128)*TAU/128)[0]
    indexing = repeat_index(grids[FINE.source], case.phase, points)
    budget = full_charge(report)
    tables['nodes'].append(dict(**meta, **report, **budget, full_reindex=indexing))
    raw = defaultdict(list)
    values = integrate_grid(o, grids, meta, cache, controls, raw)
    for name, records in raw.items():
        tables['direct_'+name].extend(records)
    _, guard = sensitivity([r for r in raw['uncertainty'] if r['term'] == 'net'])
    allowance = cost(budget['full_charge'], guard)
    values = {k: add_allowance(v, allowance) for k, v in values.items()}
    summary = grid.side_summary(values, o.net, o.labs[FINE.source].release)
    tables['charged'].append(dict(**meta, rounding=upper(guard), allowance=allowance, **summary))
    return values['net']


def compare(refs, outlines, sources, cases, controls, tables):
    label = outlines['facing'].label
    caches = {s: AxisCuts() for s in SIDES}
    retained = matched(refs, outlines, sources, cases, caches, controls, tables)
    nets = {}
    for case, old in zip(cases, tables['matched'], strict=True):
        for s in SIDES:
            nets[s, case] = fixed(outlines[s], *retained[s, case], case, caches[s], controls, tables)
        a, b = (nets[s, case] for s in SIDES)
        result = grid.compare(a, b, refs.factor, refs.exact[label])
        if case.width == H:
            for k in ('facing', 'far', 'pct'):
                first, current = saved_interval(old, k), saved_interval(result, k)
                require(first.value == current.value and current.low <= first.low
                        and current.high >= first.high, 'lost full-square interval')
        tables['observations'].append(dict(release=label, **case.meta(), assumed_mm=H,
                                           lam=case.ratio**2, **result))
    return nets


def check_values(o, source, cases, sites, nets, tables):
    """At each existing reading compare the split polynomial with the Gaussian integral."""
    probes = {(r['origin'], r['site'], r['lam']): r for r in tables['probes']
              if r['side'] == o.side}
    for origin in ORIGINS:
        for case in cases:
            site, = [k for k, phase in sites.items() if phase == case.phase]
            lam = case.ratio**2
            if lam in (0., 1.):
                row = probes[origin, site, lam]
            else:
                row = interior(source, o.curves[origin, 'fine'], case.phase, lam)
            net = nets[o.side, case]
            delta = upper(abs(F(row['net'])-F(net.value)))
            within(delta, FLOOR, 'direct value')
            require(net.low <= row['net'] <= net.high, 'direct net outside interval')
            tables['values'].append(dict(**o.meta(), origin=origin, **case.meta(), site=site,
                index=FULL, lam=lam, net=row['net'], difference=delta,
                **{k: row[k] for k in ('net_alternate', 'net_gauss', 'net_drift')},
                **grid.columns(observed=net)))


def validation(label, scale, tables):
    """Add one value check per source of discrepancy across all sites on each side."""
    records = []
    for side in SIDES:
        values = [r for r in tables['values'] if r['side'] == side]
        combined = values+[r for r in tables['probes'] if r['side'] == side]
        errors = {k: max(r['net_'+k] for r in combined) for k in ('alternate', 'gauss', 'drift')}
        errors['direct'] = max(r['difference'] for r in values)
        records.append(dict(release=label, side=side, **errors, total=cost(*errors.values())))
    extra = upper(F(abs(scale).high)*sum(F(r['total']) for r in records))
    tables['validation'].extend(dict(**r, additional_pct=extra) for r in records)
    return extra
