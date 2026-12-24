"""Re-use each R361 grid, changing only the reconstruction from the given averages."""
import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_windows as prior
from .ring_average import WINDOWS, release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_cubic import improvements
from .ring_far import ORIGINS
from .ring_grid import FLOORS, GAPS, PLACEMENTS, TAU, Trace, analytic, quadrature
from .ring_map_check import saved_interval
from .ring_mixed import FLOOR, H, upper
from .ring_phase import AxisCuts
from .ring_radius import require
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_reconstruct import controls, norms, reconstruction, repeat_index
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import integrate_grid, outlines
from .ring_transfer_check import agreement


def index(r):
    return (r['release'], float(r['width_mm']), float(r['phase_x']), float(r['phase_z']))


def inputs():
    study.verify_manifest('r362', 43)
    refs = prior.inputs()[0]
    previous = {index(r): r for r in read('r361/comparison.csv')}
    charged = {(*index(r), r['side']): r for r in read('r361/charged.csv')}
    require(set(previous) == {(k, w, *p) for k, w, p in product(GAPS, WINDOWS, PLACEMENTS)}
            and set(charged) == {(*k, s) for k, s in product(previous, SIDES)}, 'grid inventory')
    for k, old in previous.items():
        expected = 'fail' if k == ('gap_low', .5, 0., .5) else 'pass'
        require(old['decision'] == expected, 'previous result')
        for term in ('factor', 'effect'):
            require(saved_interval(old, term) == saved_interval(refs.exact[k[0]], term), term)
    return refs, previous, charged


def digest(grid):
    buffer = sha256()
    for data in (*grid.axes, grid.u):
        buffer.update(data.astype('<f8').tobytes())
    return buffer.hexdigest()


def reconstruct(o, grids, row, old, width, phase):
    rho = width/H
    kind = reconstruction(rho)
    new = {n: kind(grid.axes, grid.u, grid.h) for n, grid in grids.items()}
    values = {}
    for n, grid in new.items():
        require(grid.axes is grids[n].axes and grid.u is grids[n].u, 'different readings')
        values['digest_'+str(n)] = digest(grid)
    pts = o.curves['peak', 'fine'].path(np.arange(128)*np.pi/64)[0]
    values['reindex'] = repeat_index(new[FINE.source], phase, pts)
    # Reconstruct the uncorrected signed net and circulation on the same data.
    # For the repeat, integrate the full signed density without splitting at its zeros.
    previous = grids[FINE.source]
    for origin in ORIGINS:
        curve = o.curves[origin, 'fine']
        path = Trace(curve, previous, curve.edges(previous.axes))
        theta, w = quadrature(path.cuts, 12)
        for term, v in zip(('net', 'circulation'), path.rates(theta), strict=True):
            number = Interval.around(w @ v, FLOOR)
            diff = agreement(number, saved_interval(old, term), FLOOR, 'unchanged '+term)
            values[origin+'_'+term] = diff.value
    a, b = norms(rho)
    length = row['length']
    numerical = upper(length*a**2*sum(row[k] for k in ('direct', 'refinement', 'primitive', 'order')))
    remainder = upper(length*a**2*row['velocity_remainder'])
    limit = upper(numerical+remainder)
    require(limit < FLOOR, 'node sensitivity')
    return new, dict(**values, ratio=rho, weight=a, derivative=b, numerical=numerical,
                     remainder=remainder, allowance=limit)


def measure(o, archived, tables, tests):
    sources = release_patches(o, FINE.source)
    cache = AxisCuts()
    result = {}
    for width, phase in product(WINDOWS, PLACEMENTS):
        meta = dict(**o.meta(), width_mm=width, **study.properties((H, *phase)))
        old = archived[o.label, width, *phase, o.side]
        grids, _ = prior.grid_set(o, sources, width, phase, meta, tables)
        new, proof = reconstruct(o, grids, tables['nodes'][-1], old, width, phase)
        tables['identity'].append(dict(**meta, **proof))
        raw = integrate_grid(o, new, meta, cache, tests, tables)
        extra = proof['allowance']
        values = {k: prior.add_allowance(x, extra) for k, x in raw.items()}
        row = study.side_summary(values, o.net, o.labs[FINE.source].release)
        tables['charged'].append(dict(**meta, allowance=extra, **row))
        if width == 0.:
            for k, floor in FLOORS.items():
                agreement(values[k], saved_interval(old, k), floor, 'zero '+k)
        gains = improvements(old, row, dict(flux='change', circulation='loop_pct'))
        tables['side_gains'].append(dict(**meta, **gains))
        result[width, *phase] = values['net']
    return result


def compare(label, nets, refs, previous, tables):
    for width, phase in product(WINDOWS, PLACEMENTS):
        meta = dict(release=label, width_mm=width, **study.properties((H, *phase)))
        front, back = (nets[k][width, *phase] for k in SIDES)
        old = previous[label, width, *phase]
        row = study.compare(front, back, refs.factor, refs.exact[label])
        if width == 0.:
            agreement(saved_interval(row, 'estimate'), saved_interval(old, 'estimate'),
                      2*FLOOR*refs.factor.high, 'zero-width estimate')
        gains = improvements(old, row, dict(sampling='change_pct', final='pct'))
        change = saved_interval(row, 'estimate')-saved_interval(old, 'estimate')
        tables['comparison'].append(dict(**meta, **row))
        tables['gains'].append(dict(**meta, old_decision=old['decision'], new_decision=row['decision'],
                                    **gains, **study.columns(shift=change)))


def run(folder: Path):
    refs, previous, archived = inputs()
    folder.mkdir()
    tables = {k: [] for k in ('budgets', 'uncertainty', 'rims', 'charged', 'nodes', 'identity',
                              'comparison', 'gains', 'side_gains')}
    checks = dict(geometry=[], direct=[], max_relative_level=0., polynomial=controls(),
                  affine=[analytic(reconstruction(w/H)) for w in WINDOWS])
    save_json(folder/'controls.json', checks)
    for label in GAPS:
        nets = {}
        for o in outlines(refs, label, checks):
            nets[o.side] = measure(o, archived, tables, checks)
            print(label, o.side, 'verified', flush=True)
            save_json(folder/'controls.json', checks)
        compare(label, nets, refs, previous, tables)
        for name, rows in tables.items():
            write_csv(folder/(name+'.csv'), rows)
        for w in WINDOWS:
            rows = [r for r in tables['comparison'] if r['release'] == label and r['width_mm'] == w]
            print(label, w, [r['decision'] for r in rows], max(r['high_abs_pct'] for r in rows),
                  flush=True)
    require((folder/'nodes.csv').read_bytes() == (EVIDENCE/'r361/nodes.csv').read_bytes(),
            'changed node checks')
    require(tuple(map(len, tables.values())) == (2112, 768, 96, 96, 96, 96, 48, 48, 96),
            'mean inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
