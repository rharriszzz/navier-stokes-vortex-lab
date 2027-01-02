"""R439. Reopen one R379 measurement and check its full signed provenance."""
from fractions import Fraction as F
from hashlib import sha256
import json

import numpy as np

from .ring_far import ORIGINS
from .ring_gap_width import LABEL, selected, single
from .ring_grid import TAU
from .ring_grid_check import verify_manifest
from .ring_map_check import saved_interval
from .ring_mean_direct import Reading
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, read
from .ring_sides import SIDES
from .ring_square_flux import PHASE, reference
from .ring_transfer import outlines, references
from .ring_velocity_controls import product
from .ring_velocity_readings import original_grid
from .ring_velocity_weights import integrated, node_keys, projected

PLAN = '0644a804a903f4cd07f206fb2fb544043d7bd5fa7b70390e9a53f5445f4c0de1'
INPUTS = '1e21e3facf96a6596335e49f147979be22686c905a2600bd14d1fd7aba28d61e'
SAMPLE = Reading('lower', 1., (17082, 32254))
SELECT = dict(case='lower', width_mm=.5)
WEIGHTS = {('peak', 'fine'): 'w', ('line', 'fine'): 'line_',
           ('peak', 'independent'): 'spline_', ('line', 'independent'): 'line_spline_'}


def _rows(name):
    return [r for r in read(f'r379/{name}.csv')
            if r['case'] == SAMPLE.name and float(r.get('width_mm', '.5')) == SAMPLE.width]


def _indices(rows):
    by_key = {(int(r['i']), int(r['j'])): r for r in rows}
    require(len(by_key) == len(rows) == 220, 'address inventory')
    for (i, j), row in by_key.items():
        require(((i+PHASE[0])/2, (j+PHASE[1])/2) == (F(row['x_mm']), F(row['z_mm'])),
                'lab address')
    return by_key


def _check_grid(o, velocities, weights, tables):
    prior = single('r375/direct_nodes', side=o.side, **SELECT)
    require(int(prior['nodes']) == 110 and int(prior['order']) == 8, 'grid size or order')
    grid = original_grid(o, SAMPLE, dict(prior, nodes=int(prior['nodes'])))
    keys = node_keys(grid, SAMPLE.phase)
    require(set(keys) == {k for k, r in weights.items() if r[o.side] == 'True'}, 'patch support')
    for key, u in zip(keys, grid.u.reshape(-1, 2), strict=True):
        row = velocities[key]
        require(tuple(u) == (float(row['ux_mm_s']), float(row['uz_mm_s'])), 'changed sample')
    table = _rows('products')
    for origin in ORIGINS:
        for method in ('fine', 'independent'):
            alt = method == 'independent'
            curve = o.alternate[origin] if alt else o.curves[origin, 'fine']
            edges = curve.edges(grid.axes)
            require(curve.sign == o.sign and len(edges) == 26, 'changed traversal or stencil')
            w = (projected if alt else integrated)(curve, grid, edges)
            prefix = WEIGHTS[origin, method]
            contrast_sign = 1 if o.side == 'facing' else -1
            for key, vector in zip(keys, w.reshape(-1, 2), strict=True):
                saved = weights[key]
                if prefix == 'w':
                    require(tuple(vector) == tuple(float(saved[o.side+'_'+c]) for c in 'xz'),
                            'changed side vector')
                require(tuple(vector*contrast_sign) == tuple(float(saved[prefix+c]) for c in 'xz'),
                        'changed signed vector')
            value = product(w, grid.u)
            old, = (r for r in table if (r['side'], r['origin'], r['method']) ==
                    (o.side, origin, method))
            require(value == float(old['flux']) and float(old['low']) < value < float(old['high']),
                    'changed R379 product')
            direct = single('r375/direct_budgets', **SELECT, side=o.side,
                            origin=origin, setting='fine', assumed_mm=.5)
            direct_key = 'alt_net' if alt else 'net'
            require(float(direct[direct_key]) == float(old['original']), 'R375 direct flux')
            within(value-float(old['original']), 1e-10, 'direct and weighted flux')
            tables['recovery'].append(dict(side=o.side, sign=o.sign, origin=origin, method=method,
                nodes=len(keys), digest=prior['digest_512'], edges=len(edges),
                area_mm2=o.levels[origin]['area_mm2'], level_s=o.levels[origin]['level_s'],
                direct=old['original'], weighted=value, low=old['low'], high=old['high']))
    return grid, keys


def recover(tables):
    for name, digest in [('PLAN.md', PLAN), ('inputs.sha256', INPUTS)]:
        require(sha256((EVIDENCE/'r439'/name).read_bytes()).hexdigest() == digest, name)
    verify_manifest('r439', 1672)
    require(LABEL == 'gap_high' and SAMPLE.phase == PHASE and SAMPLE.width == .5, 'sample')
    row = single('r375/direct_observations', **SELECT)
    fields, limits = reference(row, single('r375/endpoint'), selected('r379/conditions', **SELECT))
    for key, value in fields.items():
        tables['reference'].append(dict(quantity=key, center=value.value,
                                        low=value.low, high=value.high, error=value.error))
    summary = single('r379/summary', **SELECT)
    require(saved_interval(summary, 'pct') == fields['pct']
            and float(summary['strict_room']) == np.nextafter(float(min(limits['lower'].tests)),
                                                              -np.inf), 'strict decision')
    refs = references()
    require(refs.factor == fields['factor']
            and saved_interval(refs.exact[LABEL], 'effect') == fields['effect'], 'K or E')
    controls = dict(geometry=[], direct=[])
    rims = list(outlines(refs, LABEL, controls))
    require(tuple(o.side for o in rims) == SIDES and tuple(o.sign for o in rims) == (1, -1),
            'sides or traversals')
    saved = json.loads((EVIDENCE/'r379/controls.json').read_text())
    for key, value in controls.items():
        require(json.loads(json.dumps(value, allow_nan=False)) == saved[key], 'R379 '+key)
    weights, velocities = _indices(_rows('weights')), _indices(_rows('velocities'))
    grids, seen = [], set()
    for o in rims:
        grid, keys = _check_grid(o, velocities, weights, tables)
        require(seen.isdisjoint(keys), 'shared address')
        seen.update(keys)
        grids.append(grid)
        fine = o.curves['peak', 'fine']
        points = fine.path(np.linspace(0., TAU, 257))[0]
        archived = [r for r in read('r379/outlines.csv') if r['side'] == o.side]
        for i, (p, r) in enumerate(zip(points, archived, strict=True)):
            require(int(r['index']) == i and tuple(p) == (float(r['x_mm']), float(r['z_mm'])),
                    'R379 outline')
        for origin in ORIGINS:
            curve = o.curves[origin, 'fine']
            for k, c in enumerate(curve.c):
                tables['geometry'].append(dict(side=o.side, origin=origin, sign=o.sign,
                    x_mm=curve.center[0], z_mm=curve.center[1], mode=k, real=c.real, imag=c.imag))
    require(seen == weights.keys() == velocities.keys(), 'grid union')
    contrast = sum(F(float(w['w'+c]))*F(float(velocities[key]['u'+c+'_mm_s']))
                   for key, w in weights.items() for c in 'xz')
    pct = 100*(F(fields['factor'].value)*contrast/F(fields['effect'].value)-1)
    old, = _rows('contrast')
    require(float(contrast) == float(old['weighted']) and float(pct) == float(old['weighted_pct'])
            and fields['pct'].low <= pct <= fields['pct'].high, 'exact contrast')
    return fields['scale'], limits, rims, grids
