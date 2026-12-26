"""R383. Five common outline offsets on the ten existing 9 mm readings."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

import numpy as np

from .ring_direction_forward import AGREE
from .ring_gain import components
from .ring_gain_forward import discrepancy
from .ring_gain_inputs import frozen, maps
from .ring_grid_check import verify_manifest
from .ring_outline import decision
from .ring_outline_forward import circles
from .ring_outline_geometry import OFFSETS, ZERO, labels
from .ring_outline_measure import measure
from .ring_outline_weights import resolve
from .ring_radius import require
from .ring_shear_inputs import saved
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_velocity_sites import common_values, response
from .ring_velocity_weights import contrast, node_keys


def recover(rims, sample, row):
    """Match every prior decision, source array and width-independent patch."""
    site = dict(case=sample.name, width_mm=sample.width)
    for stage, extra in [('r379', {}), ('r380', dict(model='shared')),
                         ('r380', dict(model='separate')), ('r381', {}), ('r382', {})]:
        old = saved(stage+'/summary', **site, **extra)
        require(old['outcome'] == 'sufficient' and
                all(old[k] == row[k] for k in ('pct', 'low_pct', 'high_pct', 'phase_x',
                                               'phase_z', 'assumed_mm')), 'changed '+stage)
    tables = dict(nodes=[])
    patches, original = maps(rims, sample, tables)
    for current in tables['nodes']:
        prior = saved('r380/nodes', **site, side=current['side'])
        require({k: str(v) for k, v in current.items()} == prior, 'source data changed')
    for patch in patches.values():
        keys = node_keys(patch.fine, sample.phase)
        for grid in patch.grids.values():
            require(node_keys(grid, sample.phase) == keys and np.isfinite(grid.u).all(),
                    'source moved or incomplete')
    return patches, original


def contrasts(sample, sections, patches, original, off, row, tables):
    """Join all node addresses before testing each signed difference."""
    fields = dict(case=sample.name, width_mm=sample.width, **labels(off))
    values = common_values({s: p.velocity for s, p in patches.items()})
    scale = 100*F(float(row['factor']))/F(float(row['effect']))
    front, back = (sections[s][off] for s in SIDES)
    for key, previous in original.items():
        weights = contrast(front.weights[key], back.weights[key])
        baseline = contrast(*(sections[s][ZERO].weights[key] for s in SIDES))
        require(components(baseline, values) == previous, 'zero contrast')
        delta = {k: tuple(a-b for a, b in zip(w, baseline[k], strict=True))
                 for k, w in weights.items()}
        net = response(weights, values)
        change = response(delta, values)
        require(net == front.net[key]-back.net[key] and change == net-sum(previous),
                'node subtraction')
        direct = F(front.direct[key])-F(back.direct[key])
        common = F(front.common[key])-F(back.common[key])
        shared = F(front.shared[key])-F(back.shared[key])
        shared_error = discrepancy(scale*shared, scale*sum(previous), AGREE)
        tables['projections'].append(dict(**fields, origin=key[0], method=key[1], nodes=len(values),
            net=net, delta=change, direct=float(direct), common=float(common),
            net_error=discrepancy(net, direct, AGREE), delta_error=discrepancy(change, common, AGREE),
            shared_contrast=float(shared), shared_error_points=shared_error))


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r383', 218)
    tables = defaultdict(list)
    tables['circles'] = circles()
    rims, scale, readings = frozen()
    data, geometries = {}, {}
    for sample, row in readings:
        patches, original = recover(rims, sample, row)
        data[sample] = patches, original
        if sample.width == 0.:
            geometries[sample.name] = {s: p.fine for s, p in patches.items()}
        for side, p in patches.items():
            grid = geometries[sample.name][side]
            require(all(np.array_equal(a, b) for a, b in zip(grid.axes, p.fine.axes, strict=True)),
                    'layout changed with sampling width')
    for case, grids in geometries.items():
        observations = [(s, r) for s, r in readings if s.name == case]
        forms = {s: resolve(rims[s], observations[0][0], grid, tables) for s, grid in grids.items()}
        for sample, row in observations:
            patches, original = data[sample]
            sections = {s: measure(forms[s], s, sample, patches[s], row, tables) for s in SIDES}
            for off in OFFSETS:
                contrasts(sample, sections, patches, original, off, row, tables)
                result = [decision(row, scale, sample, sections, off, model, tables)
                          for model in ('paired', 'separate', 'shared')]
                require(result[2] == 'pass' and not {'pass', 'fail'} <= set(result[:2]),
                        'inconsistent translation decisions')
                print(case, sample.width, off, *result, flush=True)
    expected = dict(circles=160, support=960, shared_weights=160, refinements=1872,
                    moments=432, weight_costs=144, weights=4510, identities=832, windows=100,
                    forward=2400, integrals=400, changes=200, uncertainty=100, projections=200,
                    conditions=300, response=150, summary=150)
    require({k: len(v) for k, v in tables.items()} == expected, 'R383 inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
