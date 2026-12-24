"""A fixed 8 by 8 translation table for the coarsest known-rim cubic measurement."""
import argparse
from itertools import product
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_map
from .ring_calibration import interval, rates
from .ring_contour_check import FINE
from .ring_cubic import CubicGrid, polynomial_checks
from .ring_far import ORIGINS, FarSection
from .ring_grid import (FLOORS, GAPS, analytic, checked_trace, planar_velocity, separation, space)
from .ring_map_check import AXES, FLOW, SETTINGS, saved_interval
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_sensitivity import FacingSection
from .ring_sides import SIDES
from .ring_thresholds import write_csv

H = .5
OFFSETS = tuple(i/8 for i in range(8))
PHASES = tuple(product(OFFSETS, repeat=2))
ORIGINAL = tuple(product((0., .5), repeat=2))


def info(label, phase):
    return dict(release=label, **study.properties((H, *phase)),
                subset='repeat' if phase in ORIGINAL else 'added')


class AxisCuts:
    """Each intersection depends only on one axis of a fixed grid and the curve."""

    def __init__(self):
        self.cache = {}

    def get(self, curve, axes):
        parts = []
        for j, lines in enumerate(axes):
            key = (curve, j, tuple(lines))
            if key not in self.cache:
                selected = [np.array([]), np.array([])]
                selected[j] = lines
                self.cache[key] = curve.edges(selected)
            parts.append(self.cache[key])
        return np.sort(np.concatenate(parts))


def reindex(grid, phase, velocity, xz):
    """Shift the integer labeling on both axes while preserving physical coordinates."""
    axes = []
    for vector, fraction, moved in zip(grid.axes, phase, (3, -2), strict=True):
        first = round(vector[0]/grid.h-fraction)
        indices = np.arange(first, first+len(vector))-moved
        axis = grid.h*(indices+(fraction+moved))
        require(np.array_equal(axis, vector), 'integer phase period')
        axes.append(axis)
    points = np.stack(np.meshgrid(*axes, indexing='ij'), axis=-1)
    data = velocity(points.reshape(-1, 2)).reshape(points.shape)
    other = CubicGrid(tuple(axes), data, grid.h)
    return within(grid.interpolate(xz)-other.independent(xz), 1e-9, 'reindexed velocities')


def same(current, older, limit):
    discrepancy = current-older
    require(discrepancy.low <= 0 <= discrepancy.high, 'repeat outside combined sensitivity')
    return within(discrepancy.value, limit, 'repeat discrepancy')


def side(labs, sections, label, name, sign, levels, exact, flow, previous, tables, checks):
    curves, alternate, net = study.geometry(labs, sections, label, name, sign, levels, flow,
                                             checks['direct'])
    require(net == exact, 'exact net changed')
    center = curves['line', 'fine'].center
    extent = max(c.upper+max(abs(c.center-center)) for c in curves.values())
    cuts = AxisCuts()
    result = {}
    fine_lab = labs[FINE.source]
    for phase in PHASES:
        meta = dict(**info(label, phase), side=name)
        grids = {n: CubicGrid.sample(center, extent, (H, *phase), lambda x: planar_velocity(lab, x))
                 for n, lab in labs.items()}
        if phase in ORIGINAL:
            points = curves['peak', 'fine'].path(np.arange(128)*np.pi/64)[0]
            delta = reindex(grids[FINE.source], phase, lambda x: planar_velocity(fine_lab, x), points)
            checks['reindex'].append(dict(**meta, velocity_mm_s=delta))
        groups = {}
        for origin in ORIGINS:
            rows = groups[origin] = {}
            control = levels[label, name, .5, origin, 'fine']

            def verify(xz, area):
                w = sign*fine_lab.vorticity(space(xz))[:, 1]
                require(xz[:, 0].max() < 0, 'midplane')
                within(area-float(control['area_mm2']), 1e-9, 'quadrature area')
                err = within(w/float(control['level_s'])-1., 1e-10, 'level at quadrature')
                checks['max_relative_level'] = max(checks['max_relative_level'], err)

            other = alternate[origin]
            for setting, orders in SETTINGS.items():
                curve = curves[origin, setting]
                grid = grids[orders.source]
                edges = cuts.get(curve, grid.axes)
                fine = setting == 'fine'
                edge_check = cuts.get(other, grid.axes) if fine else None
                if fine and phase == (0., 0.):
                    delta = max(separation(edges, curve.edges(grid.axes)),
                                separation(edge_check, other.edges(grid.axes)))
                    within(delta, 1e-12, 'cut cache')
                    checks['cache'].append(dict(**meta, origin=origin, angle_rad=delta))
                rows[setting], variants = checked_trace(curve, grid, edges, other, edge_check,
                                                        not fine, verify)
                rows.update(variants)
            for setting, row in rows.items():
                tables['budgets'].append(dict(**meta, origin=origin, setting=setting, **row))
        values, errors = study.charges(groups)
        result[phase] = values['net']
        if phase in ORIGINAL:
            ref = previous[label, name, *phase]
            deltas = {k: same(values[k], saved_interval(ref, k), floor) for k, floor in FLOORS.items()}
            checks['repeat_rims'].append(dict(**meta, **deltas))
        tables['rims'].append(dict(**meta, **study.side_summary(values, exact, fine_lab.release)))
        tables['uncertainty'].extend(dict(**meta, **r) for r in errors)
    checks['cached_axes'].append(dict(release=label, side=name, entries=len(cuts.cache)))
    return result


def interaction(estimates, phase, effect):
    """Subtract the two x shifts at z=q and z=0. Charge all four measurements."""
    p, q = phase
    both = estimates[p, q]
    x, z, base = estimates[p, 0.], estimates[0., q], estimates[0., 0.]
    joint = (both-x)-(z-base)
    return study.columns(interaction=joint, interaction_pct=study.PERCENT*joint/effect)


def run(folder):
    study.verify_manifest('r356', 23)
    cases, levels, factor, exact, front = study.inputs()
    back = rates(EVIDENCE/'r352', 'far.csv')
    previous = {(r['release'], r['side'], float(r['phase_x']), float(r['phase_z'])): r
                for r in read('r355/rims.csv') if float(r['h_mm']) == H}
    old = {(r['release'], float(r['phase_x']), float(r['phase_z'])): r
           for r in read('r355/comparison.csv') if float(r['h_mm']) == H}
    require(len(previous) == 24 and len(old) == 12, 'R355 grid inventory')
    folder.mkdir()
    checks = dict(direct_linear=ring_map.controls(), grid_linear=analytic(CubicGrid),
                  cubic=polynomial_checks(), geometry=[], direct=[], max_relative_level=0.,
                  reindex=[], cache=[], cached_axes=[], repeat_rims=[], repeat_estimates=[])
    save_json(folder/'controls.json', checks)
    tables = {k: [] for k in ('budgets', 'rims', 'uncertainty', 'comparison')}
    for label in ('gap_low', 'gap_high', 'nominal'):
        case = cases[label]
        counts = (*AXES['source'], FINE.source)
        labs = {n: FacingSection(case, True, n) for n in counts}
        far = {n: FarSection(case, True, n) for n in counts}
        checks['geometry'].append(dict(release=label, facing=case.bounds(), far=far[FINE.source].bounds))
        nets = {}
        for name, sign, sections, archive in zip(SIDES, (1, -1), (labs, far), (front, back), strict=True):
            flow = interval(archive[label, .5, 'pair'], FLOW)
            ref = saved_interval(exact[label], name)
            nets[name] = side(labs, sections, label, name, sign, levels, ref, flow, previous,
                              tables, checks)
            print(label, name, 'verified', flush=True)
            save_json(folder/'controls.json', checks)
        rows = {}
        for phase in PHASES:
            row = study.compare(nets['facing'][phase], nets['far'][phase], factor, exact[label])
            if phase in ORIGINAL:
                ref = old[label, *phase]
                for k in ('factor', 'effect'):
                    require(saved_interval(row, k) == saved_interval(ref, k), 'changed '+k)
                require(row['decision'] == ref['decision'], 'repeat decision')
                err = same(saved_interval(row, 'estimate'), saved_interval(ref, 'estimate'),
                           2*FLOORS['net']*factor.high)
                checks['repeat_estimates'].append(dict(**info(label, phase), discrepancy=err))
            rows[phase] = row
        estimates = {phase: saved_interval(r, 'estimate') for phase, r in rows.items()}
        for phase, row in rows.items():
            mixed = interaction(estimates, phase, saved_interval(row, 'effect'))
            tables['comparison'].append(dict(**info(label, phase), **row, **mixed))
        pct = [float(r['pct']) for r in rows.values()]
        print(label, min(pct), max(pct), sum(r['decision'] == 'pass' for r in rows.values()), flush=True)
        save_json(folder/'controls.json', checks)
        for name, values in tables.items():
            write_csv(folder/(name+'.csv'), values)
    require(tuple(map(len, tables.values())) == (8448, 384, 3072, 192), 'translation inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
