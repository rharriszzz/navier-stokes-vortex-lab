"""R439. Enclose the ambiguity on one measured pair of outlines. Run from repo root."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from math import fsum
from pathlib import Path

import numpy as np
from scipy.special import roots_legendre

from .ring_far import ORIGINS
from .ring_grid import partitions, quadrature, separation
from .ring_grid_check import MID
from .ring_map_check import SETTINGS
from .ring_radius import require, within
from .ring_square_flux import (
    ARC, FLOOR, IMPROVED, PHASE, WIDTH, Coefficient, arc_check, down,
    local_certificate, thresholds, up, wave_certificate,
)
from .ring_square_interval import CHORDS, NAMES, enclose
from .ring_square_reading import recover
from .ring_thresholds import write_csv


def bisectors(axes):
    """For full squares these are edges of the averaging windows, not cubic knots."""
    return tuple((x[1:]+x[:-1])/2 for x in axes)


def labels(axes, points, relabel=False):
    """Fast path by rounding. Check the actual patch even for the controls."""
    origin = np.array([float(v) for v in PHASE])
    if relabel:
        origin += [3, -2]
    starts = np.array([round(v[0]/float(WIDTH)-t) for v, t in zip(axes, origin, strict=True)])
    ij = np.floor(points/float(WIDTH)-origin+.5).astype(int)-starts
    require((ij >= 0).all() and (ij < [len(v) for v in axes]).all(), 'missing square')
    return np.column_stack([v[i] for v, i in zip(axes, ij.T, strict=True)])


def search(nodes, points):
    """Minimize explicitly over all measured centers, even those on the other patch."""
    parts = []
    for start in range(0, len(points), 256):
        d = points[start:start+256, None, :]-nodes
        parts.append(nodes[np.argmin(np.sum(d*d, axis=-1), axis=1)])
    return np.concatenate(parts)


def area_integral(curve, peak):
    """Independent bulk integral of the divergence, using a fan from the curve center."""
    a, q = roots_legendre(12)
    dt = np.diff(curve.knots)[:, None]/2
    theta = curve.knots[:-1, None]+dt*(1+a)
    x, t = curve.path(theta.ravel())
    dr = x-curve.center
    det = curve.sign*(dr[:, 1]*t[:, 0]-dr[:, 0]*t[:, 1])
    require(min(det) > 0, 'spline orientation')
    r, wr = roots_legendre(32)
    r = (1+r)/2
    p = curve.center-peak+r[None, :, None]*dr[:, None, :]
    div = np.cos(4*np.pi*p).sum(axis=2)
    return fsum(det*(dt*q).ravel()*(div @ (wr*r/2)))


def integrate(curve, axes, peak, order, nodes=None, relabel=False):
    """Split Gauss quadrature. Spline path uses independent roots, rule and lookup."""
    edges = curve.edges(bisectors(axes))
    cuts = partitions(curve.knots, edges)
    if nodes is None:
        theta, weights = quadrature(cuts, order)
    else:
        t, w = roots_legendre(order)
        mid, h = (cuts[1:]+cuts[:-1])/2, np.diff(cuts)/2
        theta = (mid[:, None]+h[:, None]*t).ravel()
        weights = (h[:, None]*w).ravel()
    p, t = curve.path(theta)
    centers = labels(axes, p, relabel) if nodes is None else search(nodes, p)
    require(np.array_equal(centers.reshape(-1, order, 2),
                           np.repeat(centers[::order, None], order, axis=1)),
            'missed nearest-center change')
    d = p-centers
    require(np.max(np.abs(d)) <= .25, 'outline leaves support')
    ds = np.linalg.norm(t, axis=1)*weights
    distance = np.sqrt(np.sum(d*d, axis=1)+1/24)
    n = curve.sign*t[:, ::-1]*[-1., 1.]
    wave = np.sin(4*np.pi*(p-peak))/(4*np.pi)
    area = fsum(weights*np.sum((p-curve.center)*n, axis=1))/2
    require(area > 0, 'wrong orientation')
    return dict(changes=len(edges), length=fsum(ds), envelope=fsum(ds*distance),
                wave=fsum(weights*np.sum(wave*n, axis=1)),
                circulation=fsum(weights*np.sum(wave*t, axis=1)), area=area)


def controls(rim, origin, grid, nodes, tables):
    peak = rim.curves['peak', 'fine'].center
    fine, other = rim.curves[origin, 'fine'], rim.alternate[origin]
    axes = grid.axes
    edges = fine.edges(bisectors(axes))
    bound, verified, arcs = enclose(fine, peak, axes, edges)
    meta = dict(side=rim.side, origin=origin)
    for axis, centers, (lo, hi) in zip('xz', axes, bound['ranges'], strict=True):
        tables['support'].append(dict(**meta, axis=axis, first=centers[0], last=centers[-1],
            nodes=len(centers), chords=CHORDS, second=up(bound['p'][2]),
            low=down(lo), high=up(hi), crossings=sum(a['exit_axis'] == axis for a in arcs)))
    for arc in arcs:
        tables['arcs'].append(dict(**meta, **arc))

    # Recover the two independently ordered walks through the measured grid.
    alternate = other.edges(bisectors(axes))
    change = separation(edges, alternate)
    require(len(edges) == len(alternate) == len(arcs)-1, 'different edge counts')
    within(change, 1e-7, 'spline change of split angle')
    mid = (np.r_[0., alternate]+np.r_[alternate, 2*np.pi])/2
    actual = search(nodes, other.path(mid)[0])
    require(np.array_equal(actual, [[float(row[k]) for k in ('x_mm', 'z_mm')] for row in arcs]),
            'different ordered centers')

    values = {name: integrate(rim.curves[origin, name], axes, peak, 12) for name in SETTINGS}
    for order in (4, 8):
        values[f'gauss_{order}'] = integrate(fine, axes, peak, order)
    values['relabel'] = integrate(fine, axes, peak, 12, relabel=True)
    values['spline'] = integrate(other, axes, peak, 12, nodes)
    bulk = area_integral(other, peak)
    within(values['spline']['wave']-bulk, 1e-9, 'wave bulk check')
    for name, record in values.items():
        tables['refinements'].append(dict(**meta, setting=name, **record))
        if name in ('fine', 'spline', 'relabel'):
            within(record['circulation'], 1e-9, 'wave circulation')
            within(record['area']-float(rim.levels[origin]['area_mm2']), 1e-8, 'rim area')
            require(record['changes'] == len(edges), 'edge count')
    results = {}
    for key in NAMES:
        proof = verified[key]
        v = F(values['fine'][key])
        require(proof['low'] <= v <= proof['high'], 'Gauss outside '+key+' enclosure')
        require(v > 0, 'unresolved coefficient direction')
        table = dict(**meta, quantity=key, center=float(v), low=down(proof['low']),
                     high=up(proof['high']), fourth=up(proof['fourth']),
                     quadrature=up(proof['quadrature'], 10**18),
                     strips=up(proof['crossings'], 10**18),
                     rounding=up(proof['rounding'], 10**18), edge_shift=change, edges=len(edges),
                     panels=sum(a['panels'] for a in arcs), bulk=bulk if key == 'wave' else '',
                     r_min=down(bound['lower']), r_max=up(bound['r'][0]),
                     radius_tail=up(bound['tail'], 10**18),
                     derivative_tail=up(bound['tail_derivative'], 10**18))
        tables['enclosures'].append(table)
        delta = {k: abs(F(d[key])-v) for k, d in values.items()}
        costs = {k: up(delta[f'{k}_{mid}']) for k, mid in MID.items()}
        costs.update(independent=up(delta['spline']), relabel=up(delta['relabel']),
                     area_check=up(abs(v-F(bulk))) if key == 'wave' else F(0),
                     integral=up(max(v-table['low'], table['high']-v)))
        require(max(costs.values()) < FLOOR, 'unresolved last change in '+key)
        total = sum(costs.values(), FLOOR)
        tables['costs'].append(dict(**meta, quantity=key, floor=FLOOR, **costs, subtotal=total))
        results[key] = Coefficient(v, total, table['low'], table['high'])
    return results


def side_checks(rim, grid, nodes, tables):
    values = {origin: controls(rim, origin, grid, nodes, tables) for origin in ORIGINS}
    combined = {}
    for key in NAMES:
        a, b = values['peak'][key], values['line'][key]
        shift = up(abs(a.center-b.center))
        require(shift < FLOOR, 'origin sensitivity')
        error = shift+max(a.error, b.error)
        combined[key] = Coefficient(a.center, error, min(a.low, b.low), max(a.high, b.high))
        tables['sides'].append(dict(side=rim.side, quantity=key, peak=float(a.center),
            line=float(b.center), shift=shift, sensitivity=error,
            low=combined[key].low, high=combined[key].high))
    return combined


def examples(tables, rims, grids, results):
    peaks = [rim.curves['peak', 'fine'].center for rim in rims]
    patches = [g.axes for g in grids]
    wave = wave_certificate(peaks, patches)
    tables['taper'].append(wave)
    facing = rims[0].curves['peak', 'fine']
    cell = tuple(F(float(c)) for c in labels(patches[0], facing.path([np.pi])[0])[0])
    require(cell == ((-13+PHASE[0])/2, (-16+PHASE[1])/2), 'unexpected local square')
    local = local_certificate(facing, cell)
    tables['local'].append(local)
    for order in (16, 32):
        tables['arclength'].append(arc_check(facing, order))
    # The same amplitude multiplies the two waves with opposite signs.
    # The local amplitude is a speed. The wave amplitude is an inverse time.
    arc = local['per_slope']
    total = results[0]['wave']+results[1]['wave']
    for name, rate, front, back in (
        ('arc', local['slope'], ARC, F(0)),
        ('wave', wave['slope'], results[0]['wave'].center, -results[1]['wave'].center),
    ):
        for sign in (-1, 0, 1):
            weight = sign/rate
            tables['examples'].append(dict(kind=name, sign=sign, amplitude=weight,
                slope_limit=abs(sign), facing=front*weight, far=back*weight,
                difference=(front-back)*weight))
    return Coefficient(arc, F(0), arc, arc), total.multiple(1/wave['slope'])


def run(folder: Path):
    tables = defaultdict(list)
    scale, limits, rims, grids = recover(tables)
    print('Matched K, E, both traversals and origins, two node digests and 220 vectors.')
    nodes = np.concatenate([np.stack(np.meshgrid(*g.axes, indexing='ij'), axis=-1).reshape(-1, 2)
                            for g in grids])
    results = []
    for rim, grid in zip(rims, grids, strict=True):
        results.append(side_checks(rim, grid, nodes, tables))
        print(rim.side, 'integrals independently checked.')
    envelope = results[0]['envelope']+results[1]['envelope']
    arc, wave = examples(tables, rims, grids, results)
    require(max(arc.high, wave.high) <= envelope.low*IMPROVED, 'witness contradicts bound')
    for name, c in [('rms', envelope), ('mean', envelope.multiple(IMPROVED)),
                    ('arc', arc), ('wave', wave)]:
        tables['decisions'].extend(thresholds(name, c, scale, limits))
    for row in tables['decisions']:
        print(row['kind'], row['side'], float(row['room']), row['slope_s'], '/s')
    folder.mkdir()
    for name, values in tables.items():
        write_csv(folder/(name+'.csv'), values)
        print(name, len(values))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
