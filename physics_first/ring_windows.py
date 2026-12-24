"""Cubic interpolation of centered square averages on four shared translated grids."""
import argparse
from itertools import product
from pathlib import Path

import numpy as np

from . import ring_average_check as smooth, ring_grid_check as study
from .ring_average import WINDOWS, release_patches, square_rule
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_cubic import CubicGrid, polynomial_checks
from .ring_far import ORIGINS
from .ring_grid import (FLOORS, GAPS, PLACEMENTS, SHIFT, TAU, Trace, TrigRim, analytic,
                        planar_velocity, quadrature)
from .ring_map_check import saved_interval
from .ring_mixed import FLOOR, H, ORDER, WIDTH, upper
from .ring_offsets_check import add
from .ring_phase import AxisCuts, reindex
from .ring_radius import require, within
from .ring_radius_check import read, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import integrate_grid, outlines
from .ring_transfer_check import agreement

WEIGHT_BOUND = (5/4)**2


def inputs():
    study.verify_manifest('r361', 37)
    refs = smooth.inputs()
    means = {(r['release'], float(r['width_mm'])): r for r in read('r360/comparison.csv')}
    require(set(means) == set(product(GAPS, WINDOWS)), 'mean references')
    point, sides = {}, {}
    for source, store in (('r355/comparison.csv', point), ('r355/rims.csv', sides)):
        for r in read(source):
            if float(r['h_mm']) != H:
                continue
            index = (r['release'], float(r['phase_x']), float(r['phase_z']))
            store[(*index, r['side']) if 'side' in r else index] = r
    require(set(point) == {(k, *p) for k, p in product(GAPS, PLACEMENTS)}
            and set(sides) == {(*k, side) for k, side in product(point, SIDES)}, 'point grids')
    for row in (*point.values(), *means.values()):
        base = refs.exact[row['release']]
        for k in ('factor', 'effect'):
            require(saved_interval(row, k) == saved_interval(base, k), 'reference '+k)
        require(row['decision'] == 'pass', 'previous control')
    return refs, means, point, sides


def manufactured():
    center = np.array([2.117, -.386])
    radius = 1.24
    result = []
    for w in WINDOWS:
        def field(p):
            x, z = (p-center).T
            return SHIFT+np.column_stack((x**3+3*x-2*z**3, z**3+2*z+x**3))
        def mean(p):
            x, z = (p-center).T
            return field(p)+w*w/4*np.column_stack((x-2*z, z+x))
        for phase in PLACEMENTS:
            grid = CubicGrid.sample(center, radius, (H, *phase),
                                    lambda p: square_rule(p, w, 4, field))
            for sign in (1, -1):
                c = TrigRim(center, sign, np.full(64, radius))
                expected = np.pi*radius**2*np.array([5+2*(3*radius**2+w**2)/4,
                                                     -sign*3*(3*radius**2+w**2)/4])
                error = velocity = 0.
                for alt in (False, True):
                    trace = Trace(c, grid, c.edges(grid.axes), alt)
                    theta, weights = quadrature(trace.cuts, 12)
                    actual = np.array([weights @ q for q in trace.rates(theta)])
                    xz = c.path(theta)[0]
                    data = grid.independent(xz) if alt else grid.interpolate(xz)
                    error = max(error, within(actual-expected, 1e-9, 'manufactured integral'))
                    velocity = max(velocity, within(data-mean(xz), 1e-10, 'manufactured velocity'))
                result.append(dict(width_mm=w, **study.properties((H, *phase)), normal_y=sign,
                                   net=expected[0], circulation=expected[1], error=error,
                                   velocity=velocity))
    return result


def node_error(values, expected, name):
    return within(np.linalg.norm(values-expected, axis=1), 1e-8, name)


def grid_set(o, sources, width, phase, meta, tables):
    fields = {key: raw.average(width) for key, raw in sources.items()}
    spec = (H, *phase)
    grids = {n: CubicGrid.sample(o.center, o.extent, spec, fields[n, ORDER].evaluate)
             for n in o.labs}
    grid = grids[FINE.source]
    xz = np.stack(np.meshgrid(*grid.axes, indexing='ij'), axis=-1).reshape(-1, 2)
    clearance = WIDTH-abs(xz-o.center).max()
    require(clearance > 0, 'node coverage')
    actual = grid.u.reshape(-1, 2)
    ref = fields[FINE.source, ORDER]
    alt = sources[FINE.source, ORDER].average(width, True)
    def direct(n):
        return square_rule(xz, width, n, lambda x: planar_velocity(o.labs[FINE.source], x))
    early = direct(4)
    fine = direct(6)
    pts = o.curves['peak', 'fine'].path(np.arange(128)*np.pi/64)[0]
    index = reindex(grid, phase, ref.evaluate, pts)
    coarse = np.linalg.norm(fields[FINE.source, 24].evaluate(xz)-actual, axis=1).max()
    errors = dict(direct=node_error(fine, actual, 'full-field average'),
                  refinement=node_error(fine, early, 'mean quadrature'),
                  primitive=node_error(alt.evaluate(xz), actual, 'primitive'),
                  order=node_error(fields[FINE.source, 28].evaluate(xz), actual, 'spatial order'))
    length = TAU*max(o.curves[name, 'fine'].speed_bounds()[0] for name in ORIGINS)
    numerical = upper(length*WEIGHT_BOUND*sum(errors.values()))
    remainder = upper(length*WEIGHT_BOUND*ref.remainder)
    allowance = upper(numerical+remainder)
    require(allowance < FLOOR, 'uncertain grid velocities')
    tables['nodes'].append(dict(**meta, count=len(xz), clearance=clearance, reindexed=index,
                                coarse=coarse, **errors, length=length, weight=WEIGHT_BOUND,
                                velocity_remainder=ref.remainder, numerical=numerical,
                                remainder=remainder, allowance=allowance))
    return grids, allowance


def add_allowance(value, allowance):
    require(0 <= allowance < FLOOR, 'invalid node charge')
    return value-Interval.around(0., allowance)


def measure(o, old, tables, controls):
    cache = AxisCuts()
    sources = release_patches(o, FINE.source)
    result = {}
    for w, phase in product(WINDOWS, PLACEMENTS):
        meta = dict(**o.meta(), width_mm=w, **study.properties((H, *phase)))
        grids, extra = grid_set(o, sources, w, phase, meta, tables)
        raw = integrate_grid(o, grids, meta, cache, controls, tables)
        values = {k: add_allowance(v, extra) for k, v in raw.items()}
        tables['charged'].append(dict(**meta, allowance=extra,
                                     **study.side_summary(values, o.net, o.labs[FINE.source].release)))
        result[w, *phase] = values['net']
        if w == 0:
            prior = old[o.label, *phase, o.side]
            diff = {k: agreement(values[k], saved_interval(prior, k), floor, 'point '+k)
                    for k, floor in FLOORS.items()}
            tables['repeats'].append(dict(**meta, **study.columns(**diff)))
    return result


def decompose(total, point, mean, raw):
    """Two independent changes against the ideal point reading and their joint remainder."""
    grid = point-raw
    averaging = mean-raw
    interaction = (total-point)-averaging
    rebuilt = add(raw, grid, averaging, interaction)
    discrepancy = agreement(rebuilt, total, 1e-9, 'change decomposition')
    return dict(raw=raw, point=point, mean=mean, combined=total, grid=grid, averaging=averaging,
                interaction=interaction, rebuilt=rebuilt, discrepancy=discrepancy)


def compare(label, nets, refs, means, previous, tables):
    factor = refs.factor
    base = refs.exact[label]
    effect = saved_interval(base, 'effect')
    for phase in PLACEMENTS:
        estimates = {}
        for w in WINDOWS:
            meta = dict(release=label, width_mm=w, **study.properties((H, *phase)))
            positions = [nets[k][w, *phase] for k in SIDES]
            result = study.compare(*positions, factor, base)
            total = estimates[w] = saved_interval(result, 'estimate')
            delta = agreement(estimates[0.], saved_interval(previous[label, *phase], 'estimate'),
                              2*FLOOR*factor.high, 'point estimate')
            tables['comparison'].append(dict(**meta, **result, **study.columns(point_check=delta)))
            pieces = {}
            for k in (*SIDES, 'estimate'):
                a, b = (saved_interval(means[label, v], k) for v in (w, 0.))
                vals = estimates if k == 'estimate' else {v: nets[k][v, *phase] for v in (w, 0.)}
                parts = pieces[k] = decompose(vals[w], vals[0.], a, b)
                tables['changes'].append(dict(**meta, quantity=k, **study.columns(**parts)))
            corrected = pieces['estimate']
            for k in ('grid', 'averaging', 'interaction'):
                reconstructed = factor*(pieces['facing'][k]-pieces['far'][k])
                agreement(reconstructed, corrected[k], 1e-9, 'side closure '+k)
            def pct(amount):
                return study.PERCENT*amount/effect
            bias = pct(corrected['raw']-effect)
            grid = pct(corrected['grid'])
            averaging = pct(corrected['averaging'])
            joint = pct(corrected['interaction'])
            separate = add(bias, grid, averaging)
            combined = saved_interval(result, 'pct')
            closure = agreement(add(separate, joint), combined, 1e-9, 'percentage closure')
            tables['effects'].append(dict(**meta, decision=result['decision'], **study.columns(
                bias=bias, grid=grid, averaging=averaging, interaction=joint,
                separate=separate, combined=combined, closure=closure)))


def run(folder: Path):
    refs, means, prior, old = inputs()
    folder.mkdir()
    tests = dict(geometry=[], direct=[], max_relative_level=0., averages=manufactured(),
                 linear=analytic(CubicGrid), cubic=polynomial_checks(), square=smooth.manufactured())
    save_json(folder/'controls.json', tests)
    tables = {k: [] for k in ('budgets', 'uncertainty', 'rims', 'charged', 'nodes', 'repeats',
                              'comparison', 'changes', 'effects')}
    for label in GAPS:
        net = {}
        for o in outlines(refs, label, tests):
            net[o.side] = measure(o, old, tables, tests)
            print(label, o.side, 'verified', flush=True)
            save_json(folder/'controls.json', tests)
        compare(label, net, refs, means, prior, tables)
        for name, rows in tables.items():
            write_csv(folder/(name+'.csv'), rows)
        for w in WINDOWS:
            vals = [r for r in tables['comparison'] if r['release'] == label and r['width_mm'] == w]
            print(label, w, [(r['decision'], r['pct']) for r in vals], flush=True)
    require(tuple(map(len, tables.values())) == (2112, 768, 96, 96, 96, 24, 48, 144, 48),
            'grid inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
