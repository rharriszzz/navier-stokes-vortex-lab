"""Rebuild the R375 maps and join them to the signed R379 node weights."""
from dataclasses import dataclass
from fractions import Fraction as F
import json

import numpy as np

from .ring_average import square_rule
from .ring_contour_check import FINE
from .ring_gain import AXES, components
from .ring_gap_readings import trials
from .ring_gap_width import LABEL, selected, single
from .ring_gap_width_check import inputs
from .ring_grid import planar_velocity
from .ring_grid_check import verify_manifest
from .ring_map_check import saved_interval
from .ring_mixed import H, upper
from .ring_radius import require
from .ring_radius_check import EVIDENCE, read
from .ring_reconstruct import reconstruction
from .ring_reconstruct_check import digest
from .ring_sides import SIDES
from .ring_transfer import outlines
from .ring_velocity_margins import outward
from .ring_velocity_sites import common_values
from .ring_velocity_weights import contrast, gather, node_keys


@dataclass(frozen=True)
class Patch:
    """One side. The velocity radius bounds either component in mm/s."""
    grids: dict
    weights: dict
    velocity: dict
    flux: tuple
    nodes: dict
    radius: float

    @property
    def fine(self):
        return self.grids[FINE.source]


def frozen():
    """Recheck the two outlines and all ten identities before splitting components."""
    verify_manifest('r380', 138)
    refs, cases, endpoint = inputs()
    checks = dict(geometry=[], direct=[])
    rims = {o.side: o for o in outlines(refs, LABEL, checks)}
    old = json.loads((EVIDENCE/'r379/controls.json').read_text())
    require(all(json.loads(json.dumps(v)) == old[k] for k, v in checks.items()), 'outlines')
    rows = selected('r375/direct_observations')
    require([r for r in rows if float(r['width_mm']) == 0.] == selected('r376/direct_observations'),
            'point checks')
    samples = [s for case in cases for s in trials(case)]
    require(len(samples) == len(rows) == 10, 'reading count')
    for sample, row, saved in zip(samples, rows, selected('r379/summary'), strict=True):
        require(all(row[k] == str(v) for k, v in sample.meta().items()) and
                float(row['assumed_mm']) == H and row['decision'] == 'pass', 'observation')
        for key in ('case', 'phase_x', 'phase_z', 'width_mm', 'assumed_mm', 'decision',
                    'pct', 'low_pct', 'high_pct'):
            require(row[key] == saved[key], 'changed R379 '+key)
        for key in ('effect', 'factor'):
            require(saved_interval(row, key) == saved_interval(endpoint, key), key)
    return rims, saved_interval(endpoint, 'scale'), list(zip(samples, rows, strict=True))


def source_grid(outline, sample, source: int):
    """Use the original line quadrature, always with the full-square inverse."""
    lab = outline.labs[source]

    def velocity(xz):
        return square_rule(xz, sample.width, 8, lambda p: planar_velocity(lab, p))

    return reconstruction(1.).sample(outline.center, outline.extent, (H, *sample.phase), velocity)


def velocity_change(fine, other) -> float:
    require(fine.shape == other.shape, 'velocity layout')
    return upper(max(abs(F(a)-F(b)) for a, b in zip(fine.flat, other.flat, strict=True)))


def side_map(outline, sample, weights, tables) -> Patch:
    meta = dict(case=sample.name, width_mm=sample.width, side=outline.side)
    raw = single('r375/direct_nodes', **meta)
    grids = {n: source_grid(outline, sample, n) for n in (128, 256, 512)}
    hashes = {'digest_'+str(n): digest(grid) for n, grid in grids.items()}
    require(all(raw[k] == v for k, v in hashes.items()), 'changed source grid')
    fine = grids[FINE.source]
    keys = node_keys(fine, sample.phase)
    require(len(keys) == int(raw['nodes']) and set(keys) == weights.keys(), 'patch addresses')
    velocity = gather(keys, fine.u)
    errors = {k: float(raw[k]) for k in ('refinement', 'primitive', 'projected', 'remainder',
                                          'full_reindex')}
    coarse = velocity_change(fine.u, grids[128].u)
    last = velocity_change(fine.u, grids[256].u)
    radius = outward(last, *errors.values())
    require(radius < 1e-8, 'node sensitivity')
    tables['nodes'].append(dict(**meta, count=len(keys), coarse=coarse, last=last, **errors,
                                radius=radius, **hashes))
    return Patch(grids, weights, velocity, components(weights, velocity), raw, radius)


def addresses(rows: list, sample) -> dict:
    """Index each node once and require the original laboratory coordinates."""
    result = {}
    for r in rows:
        key = int(r['i']), int(r['j'])
        require(key not in result and r['case'] == sample.name, 'duplicate or wrong node')
        for axis, i, phase in zip(AXES, key, sample.phase, strict=True):
            require(float(r[axis+'_mm']) == H*(i+phase), 'changed phase')
        result[key] = r
    return result


def maps(rims: dict, sample, tables) -> tuple[dict, dict]:
    """Recover both patches and contrasts by origin and integration method."""
    weights = addresses([r for r in read('r379/weights.csv') if r['case'] == sample.name], sample)
    readings = addresses([r for r in read('r379/velocities.csv')
                          if r['case'] == sample.name and float(r['width_mm']) == sample.width],
                         sample)
    parts = {}
    for side in SIDES:
        local = {key: tuple(float(w[side+'_'+a]) for a in AXES)
                 for key, w in weights.items() if w[side] == 'True'}
        parts[side] = side_map(rims[side], sample, local, tables)
    u = common_values({s: p.velocity for s, p in parts.items()})
    w = contrast(*(parts[s].weights for s in SIDES))
    require(u.keys() == w.keys() == readings.keys() == weights.keys(), 'map inventory')
    for key in w:
        for c, axis in enumerate(AXES):
            require(float(w[key][c]) == float(weights[key]['w'+axis]) and
                    u[key][c] == float(readings[key]['u'+axis+'_mm_s']), 'changed map')
    combined = components(w, u)
    f, b = (parts[s].flux for s in SIDES)
    require(combined == (f[0]-b[0], f[1]-b[1]), 'address subtraction')
    projections = {('peak', 'fine'): combined}
    for key, prefix in [(('line', 'fine'), 'line_'), (('peak', 'independent'), 'spline_'),
                        (('line', 'independent'), 'line_spline_')]:
        vector = {k: tuple(float(r[prefix+a]) for a in AXES) for k, r in weights.items()}
        projections[key] = components(vector, u)
    return parts, projections
