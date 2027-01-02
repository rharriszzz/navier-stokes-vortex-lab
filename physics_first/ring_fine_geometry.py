"""Two nested lattices. Propose switches and integrate on smooth subarcs."""
from fractions import Fraction as F
from math import fsum

import numpy as np
from scipy.optimize import brentq
from scipy.special import roots_legendre

from .ring_fine_rules import A, LEVELS, SLOPES, TESTS
from .ring_grid import TAU, partitions, quadrature
from .ring_radius import require
from .ring_square_flux_check import bisectors, labels, search


def quarters(axes):
    return tuple((axis[:, None]+[-.125, .125]).ravel() for axis in axes)


def addresses(grids):
    def collect(fine):
        groups = [quarters(g.axes) if fine else g.axes for g in grids]
        return np.concatenate([np.stack(np.meshgrid(*v, indexing='ij'), axis=-1).reshape(-1, 2)
                               for v in groups])
    return collect(False), collect(True)


def centers(axes, p, nodes=None, relabel=False):
    if nodes is None:
        c = labels(axes, p, relabel)
        d = c+np.where(p >= c, .125, -.125)
    else:
        c, d = (search(m, p) for m in nodes)
    require(np.all(abs(d-c) == .125) and np.max(abs(d-p)) <= .125, 'outside nested squares')
    return c, d


def distances(p, c, d):
    return (np.sqrt(np.sum((p-c)**2, axis=-1)+1/24),
            np.sqrt(np.sum((p-d)**2, axis=-1)+1/96))


def proposals(rims, grids, scale, limits):
    """Unsplit midpoints only for placing probes. Prove both ends afterwards."""
    gains, weights = [], []
    h0 = 0.
    n = 2**18
    for rim, grid in zip(rims, grids, strict=True):
        curve = rim.curves['peak', 'fine']
        for i in range(0, n, 4096):
            p, v = curve.path((np.arange(i, i+4096)+.5)*(TAU/n))
            c, d = distances(p, *centers(grid.axes, p))
            gains.append(c-d)
            weights.append(np.linalg.norm(v, axis=1)*(TAU/n))
            h0 += np.sum(d*weights[-1])
    g, ds = map(np.concatenate, (gains, weights))
    order = np.argsort(g)
    g, ds = g[order], ds[order]
    saved = np.r_[0., np.cumsum(g*ds)]
    lengths = np.r_[np.cumsum(ds[::-1])[::-1], 0.]

    def estimate(t):
        j = np.searchsorted(g, t)
        return h0+saved[j]+t*lengths[j]

    levels, brackets = set(LEVELS), []
    for slope in SLOPES:
        for side, m in limits.items():
            for test, room in zip(TESTS, m.tests, strict=True):
                for guarded in (True, False):
                    if not guarded and room != min(m.tests):
                        continue
                    h = scale.target(room, slope, guarded)
                    if not h0 < float(h) < estimate(.21):
                        continue
                    root = brentq(lambda t: estimate(t)-float(h), 0., .21)
                    tick = F(1, 10**12)
                    eta = round(root*float(slope*A/tick))*tick
                    lo, hi = (eta-10*tick)/(slope*A), (eta+10*tick)/(slope*A)
                    levels.update((lo, hi))
                    brackets.append(dict(slope=slope, side=side, test=test, guarded=guarded,
                                         room=room, target=h, left=lo, right=hi))
    return tuple(sorted(levels)), brackets


def switches(curve, axes, levels, nodes=None, relabel=False):
    """All candidate crossings inside each open quarter, in angular order."""
    edges = curve.edges(bisectors(quarters(axes)))
    a, b = np.r_[0., edges], np.r_[edges, TAU]
    c, d = centers(axes, curve.path((a+b)/2)[0], nodes, relabel)
    n = 128 if nodes is None else 257
    angles = np.linspace(a, b, n+1, axis=1)
    p = curve.path(angles.ravel())[0].reshape(len(a), n+1, 2)
    x, y = distances(p, c[:, None], d[:, None])
    t = np.array(levels, dtype=float)
    signs = (x-y)[:, :, None] > t
    cell, j, index = np.nonzero(signs[:, :-1] != signs[:, 1:])
    lo, hi = angles[cell, j], angles[cell, j+1]
    if nodes is None:
        rising = ~signs[cell, j, index]
        for _ in range(44):
            mid = (lo+hi)/2
            u, v = distances(curve.path(mid)[0], c[cell], d[cell])
            move = ((u-v) < t[index]) == rising
            lo, hi = np.where(move, mid, lo), np.where(move, hi, mid)
        roots = (lo+hi)/2
    else:
        # Independently solve (|dx|+|dz|)/4 = t (d0+d1) on the Cartesian spline.
        def gap(theta, k, h):
            q = curve.path([theta])[0][0]
            u, v = distances(q, c[k], d[k])
            return abs(q-c[k]).sum()/4-h*(u+v)
        roots = np.array([brentq(gap, l, r, args=(k, t[i]), xtol=1e-15)
                          for l, r, k, i in zip(lo, hi, cell, index, strict=True)])
    order = np.argsort(roots)
    return edges, roots[order], index[order]


def integrate(curve, axes, peak, levels, order, cuts, nodes=None, relabel=False):
    """Separate signed normal and tangential calculations on the same walk."""
    edges, changes, indices = cuts
    boundaries = partitions(curve.knots, edges, changes)
    if nodes is None:
        theta, w = quadrature(boundaries, order)
    else:
        t, wt = roots_legendre(order)
        mid, h = (boundaries[1:]+boundaries[:-1])/2, np.diff(boundaries)/2
        theta = (mid[:, None]+h[:, None]*t).ravel()
        w = (h[:, None]*wt).ravel()
    p, v = curve.path(theta)
    coarse, fine = centers(axes, p, nodes, relabel)
    x, y = distances(p, coarse, fine)
    for c in (coarse, fine):
        require(np.all(c.reshape(-1, order, 2) == c[::order, None]), 'missed center')
    ds = w*np.linalg.norm(v, axis=1)
    normal = curve.sign*v[:, ::-1]*[-1., 1.]
    area = fsum(w*np.sum((p-curve.center)*normal, axis=1))/2
    require(area > 0, 'reversed normal')
    result = dict(edges=len(edges), switches=len(indices), area=area, length=fsum(ds),
                  coarse=fsum(x*ds), fine=fsum(y*ds))
    for name, k in [('wide', 4*np.pi), ('narrow', 8*np.pi)]:
        velocity = np.sin(k*(p-peak))/k
        result[name] = fsum(w*np.sum(velocity*normal, axis=1))
        result[name+'_tangent'] = fsum(w*np.sum(velocity*v, axis=1))
    for i, t in enumerate(levels):
        use = x > y+float(t)
        require(np.all(use.reshape(-1, order) == use[::order, None]), 'missed switch')
        result[f'h{i}'] = fsum(np.minimum(x, y+float(t))*ds)
        result[f'active{i}'] = fsum(ds[use])
        result[f'changes{i}'] = int(np.count_nonzero(indices == i))
    return result


def bulk(curve, peak):
    """Integrate both divergences over the spline interior using a radial fan."""
    a, q = roots_legendre(12)
    dt = np.diff(curve.knots)[:, None]/2
    x, v = curve.path((curve.knots[:-1, None]+dt*(1+a)).ravel())
    d = x-curve.center
    jac = curve.sign*(d[:, 1]*v[:, 0]-d[:, 0]*v[:, 1])
    require(min(jac) > 0, 'spline orientation')
    r, wr = roots_legendre(48)
    r = (1+r)/2
    p = curve.center-peak+r[None, :, None]*d[:, None, :]
    return {name: fsum(jac*(dt*q).ravel()*(np.cos(k*p).sum(axis=2) @ (wr*r/2)))
            for name, k in [('wide', 4*np.pi), ('narrow', 8*np.pi)]}
