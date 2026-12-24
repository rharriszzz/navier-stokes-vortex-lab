"""Four-point tensor interpolation of a planar grid on known vortex rims."""
import argparse
import csv
import json
from itertools import product
from pathlib import Path

import numpy as np

from . import ring_grid_check as bilinear
from .ring_grid import (FLOORS, GAPS, GRIDS, TAU, CartesianRim, Grid, Trace, TrigRim,
                        checked_trace, directions, quadrature)
from .ring_map_check import saved_interval
from .ring_radius import require, within
from .ring_radius_check import read, save_json
from .ring_thresholds import write_csv


def weights(t):
    """Weights on nodes −1,0,1,2 for an evaluation in [0,1]."""
    return np.column_stack((-t*(t-1)*(t-2)/6, (t+1)*(t-1)*(t-2)/2,
                            -(t+1)*t*(t-2)/2, (t+1)*t*(t-1)/6))


def forward(samples, t):
    """Newton evaluation about the first of four nodes, over axis one."""
    a, b, c, d = (samples[:, i] for i in range(4))
    first = b-a
    second = (c-b)-first
    third = (d-c)-(c-b)-second
    return a+(t+1)*(first+t*(second/2+(t-1)*third/6))


class CubicGrid(Grid):
    independent_order = 12

    def field_bounds(self):
        """l1 amplification of speeds and directional differences respectively."""
        speed, jacobian = super().field_bounds()
        return (5/4)**2*speed, (5/4)*(7/4)*jacobian

    def interpolate(self, xz):
        uv = self.index(xz)
        cell = np.floor(uv).astype(int)
        require((cell >= 1).all() and (cell+2 < self.u.shape[:2]).all(), 'incomplete cubic patch')
        x, z = (uv-cell).T
        i, j = cell.T
        offsets = np.arange(-1, 3)
        samples = self.u[i[:, None, None]+offsets[:, None], j[:, None, None]+offsets]
        return np.einsum('na,nb,nabc->nc', weights(x), weights(z), samples)

    def independent(self, xz):
        # Locate the cell using physical axes, then reduce first in x, next in z.
        x, z = self.axes
        i = np.searchsorted(x, xz[:, 0], side='right')-1
        j = np.searchsorted(z, xz[:, 1], side='right')-1
        require(np.all((i >= 1) & (i+2 < len(x)) & (j >= 1) & (j+2 < len(z))),
                'incomplete Newton patch')
        s = (xz[:, 0]-x[i])/(x[i+1]-x[i])
        t = (xz[:, 1]-z[j])/(z[j+1]-z[j])
        slices = np.stack([forward(np.stack([self.u[i+a, j+b] for a in (-1, 0, 1, 2)], axis=1),
                                   s[:, None]) for b in (-1, 0, 1, 2)], axis=1)
        return forward(slices, t[:, None])


def polynomial_checks():
    center = np.array([4.06, -3.22])
    spec = (.5, .5, 0.)
    points = np.array(list(product(np.linspace(-1.9, 1.9, 15), repeat=2)))+center
    points = np.vstack((points, [[4.25, -3.5], [4.25, -3.21], [4.04, -3.5]]))
    checks = []
    for i, j in product(range(4), repeat=2):
        def monomials(p):
            x, z = (p-center).T
            return np.column_stack((x**i*z**j, z**i*x**j))
        grid = CubicGrid.sample(center, 2., spec, monomials)
        ref = monomials(points)
        first = within(grid.interpolate(points)-ref, 1e-10, 'Lagrange polynomial')
        other = within(grid.independent(points)-ref, 1e-10, 'Newton polynomial')
        checks.append(dict(i=i, j=j, lagrange=first, newton=other))

    def field(p):
        x, z = (p-center).T
        a, b = x**3*z**2, x**2*z**3
        return np.column_stack((2*a-b+x**3*z**3, 3*a+4*b-x**3*z**3))

    grid = CubicGrid.sample(center, 2., spec, field)
    area = 2*1.5*np.pi
    moment = area*(2*1.5)**2/24
    results = []
    for sign in (1, -1):
        def ellipse(n):
            return 1/np.linalg.norm(directions(np.arange(n)*TAU/n, sign)/[2., 1.5], axis=1)
        rim = TrigRim(center, sign, ellipse(128))
        alt = CartesianRim(center, sign, ellipse(512))
        net = 18*moment
        circulation = -12*sign*moment
        # The polynomial has a common x²z² factor and touches zero on both
        # axes. Test its integrals directly, then shift it to obtain simple roots.
        unshifted = []
        for curve, independent in ((rim, False), (alt, True)):
            trace = Trace(curve, grid, curve.edges(grid.axes), independent)
            theta, w = quadrature(trace.cuts, 12)
            q, g = trace.rates(theta)
            within([w @ q-net, w @ g-circulation], FLOORS['net'], 'unshifted polynomial')
            unshifted.append(dict(net=w @ q, circulation=w @ g))
        shifted = CubicGrid(grid.axes, grid.u+[60., -40.], grid.h)
        row, variants = checked_trace(rim, shifted, rim.edges(grid.axes), alt, alt.edges(grid.axes))
        for k, expected in (('net', net), ('circulation', circulation)):
            within([row[k]-expected, row['alt_'+k]-expected, variants['gauss_8'][k]-expected],
                   FLOORS[k], 'ellipse '+k)
        results.append(dict(normal_y=sign, expected_net=net, expected_circulation=circulation,
                            unshifted=unshifted, **row))
    return dict(monomials=checks, ellipse=results)


def improvements(earlier, current, targets):
    result = {}
    classes = {'positive': 'improved', 'negative': 'degraded', 'unresolved': 'unresolved'}
    for name, term in targets.items():
        before, after = (saved_interval(r, term) for r in (earlier, current))
        gain = abs(before)-abs(after)
        result.update(bilinear.columns(**{'old_'+term: before, 'new_'+term: after, name: gain}))
        result['decision_'+name] = classes[gain.sign]
    return result


def key(row):
    return row['release'], *(float(row[k]) for k in ('h_mm', 'phase_x', 'phase_z'))


def load(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def compare(folder):
    old = {key(r): r for r in read('r354/comparison.csv')}
    grids = {(label, *spec) for label, spec in product(GAPS, GRIDS)}
    require(set(old) == grids and sum(r['decision'] == 'fail' for r in old.values()) == 3 and
            old['gap_high', .5, 0., .5]['decision'] == 'unresolved', 'bilinear controls')
    pairs = []
    for row in load(folder/'comparison.csv'):
        label, *spec = key(row)
        before = old.pop(key(row))
        for term in ('factor', 'effect', 'base'):
            require(saved_interval(before, term) == saved_interval(row, term), 'changed '+term)
        gains = improvements(before, row, dict(sampling='change_pct', final='pct'))
        pairs.append(dict(release=label, **bilinear.properties(spec), old_decision=before['decision'],
                          new_decision=row['decision'], **gains))
    require(not old and len(pairs) == 36, 'incorrect grid inventory')
    write_csv(folder/'gains.csv', pairs)
    previous = {(*key(r), r['side']): r for r in read('r354/rims.csv')}
    sides = []
    for rim in load(folder/'rims.csv'):
        label, *spec = key(rim)
        side = rim['side']
        before = previous.pop((*key(rim), side))
        require(saved_interval(before, 'exact') == saved_interval(rim, 'exact'), 'changed rim')
        gains = improvements(before, rim, dict(flux='change', loop='loop_pct'))
        sides.append(dict(release=label, side=side, **bilinear.properties(spec), **gains))
    require(not previous and len(sides) == 72, 'incorrect rim inventory')
    write_csv(folder/'side_gains.csv', sides)


def run(folder):
    bilinear.verify_manifest('r355', 20)
    checks = polynomial_checks()
    bilinear.run(folder, CubicGrid)
    path = folder/'controls.json'
    save_json(path, dict(**json.loads(path.read_text()), cubic=checks))
    compare(folder)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
