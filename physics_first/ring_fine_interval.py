"""Directed verification on the R439 outlines. No sampling decisions in this proof."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from math import ceil, comb

from .ring_fine_geometry import quarters
from .ring_fine_rules import SATURATED
from .ring_radius import require
from .ring_square_flux import down, up
from .ring_square_interval import (
    Box, Fourier, GAP, INV_K, K, PERIOD, UNIT, VARIANCE, ZERO,
    _norm_bounds, _product4, sincos, split,
)

PANELS = 8192
BASE = ('length', 'coarse', 'fine', 'wide', 'narrow')
PRECISION = 10**18


class Doubled:
    """Apply the verified 0.500 mm grid proof to a 0.250 mm grid by scaling."""
    def __init__(self, curve):
        self.curve = curve
        self.bound = dict(p=[2*v for v in curve.bound['p']])

    def path(self, theta):
        return tuple(tuple(v.times(2) for v in pair) for pair in self.curve.path(theta))


def _distance(p, center, variance):
    return ((p[0]-center[0]).square()+(p[1]-center[1]).square()+variance).sqrt()


def gain(curve, theta, parent, child):
    """Gap d0−d1 in one quarter and its angular derivative."""
    p, dp = curve.path(theta)

    def radial(c, variance):
        d = _distance(p, c, variance)
        require(d.lo > 0, 'singular distance')
        dot = (p[0]-c[0])*dp[0]+(p[1]-c[1])*dp[1]
        return d, dot*Box.span(F(UNIT, d.hi), F(UNIT, d.lo))

    x, dx = radial(parent, VARIANCE)
    y, dy = radial(child, VARIANCE.over(4))
    return x-y, dx-dy


def rank(levels, g):
    """Rank among probes, only if the entire interval has one strict rank."""
    a, b = g.ends()
    i = bisect_left(levels, a)
    return i if bisect_right(levels, b) == i else None


def count_switches(levels, evaluate, second, a, b, depth=0):
    """Count all interior roots by interval subdivision, independently of proposals."""
    require(depth < 40 and a.hi < b.lo, 'unresolved switch or tangency')
    mid = (a+b).over(2)
    g, dg = evaluate(mid)
    r = F(b.hi-a.lo, 2*UNIT)
    lo, hi = dg.ends()
    reach = max(abs(lo), abs(hi))*r+second*r*r/2
    if rank(levels, g.widen(reach)) is not None:
        return 0
    if lo > second*r or hi < -second*r:
        left = rank(levels, evaluate(a)[0])
        right = rank(levels, evaluate(b)[0])
        require(left is not None and right is not None, 'ambiguous endpoint')
        return abs(right-left)
    return (count_switches(levels, evaluate, second, a, mid, depth+1)
            +count_switches(levels, evaluate, second, mid, b, depth+1))


def walk(curve, axes, levels, cuts):
    """Certify the full partition, including strips omitted at quarter boundaries."""
    edges, switches, indices = cuts
    require(tuple(sorted(set(levels))) == levels and levels[0] == 0
            and levels[-1] == SATURATED, 'probe order')
    require(len(switches) == len(indices), 'missing switch labels')
    scale = tuple(2*axis for axis in quarters(axes))
    grid, hits, cells, ranges = split(Doubled(curve), scale, edges)
    p = curve.bound['p']
    second = 2*p[2]+15*p[1]**2
    records = []
    k = 0
    for j, (a, b, pair) in enumerate(cells):
        c = tuple(F(float(axis[i//2])) for axis, i in zip(axes, pair, strict=True))
        d = tuple(axis[i]/2 for axis, i in zip(grid, pair, strict=True))
        require(all(abs(x-y) == F(1, 8) for x, y in zip(c, d)), 'inconsistent parent')
        parent, child = (tuple(map(Box.point, row)) for row in (c, d))

        def evaluate(theta):
            return gain(curve, theta, parent, child)

        # Both nearest-distance functions are Lipschitz through a center change.
        # Include the entire omitted strip in this test, from either endpoint.
        initial, final = [rank(levels, evaluate(t)[0].widen(4*GAP*p[1])) for t in (a, b)]
        require(None not in (initial, final), 'switch on quarter edge or seam')
        count = count_switches(levels, evaluate, second, a, b)
        start, active = a, initial
        for _ in range(count):
            require(k < len(switches), 'missing switch')
            x, i = F(float(switches[k])), int(indices[k])
            lo, hi = Box.point(x-GAP), Box.point(x+GAP)
            require(start.hi < lo.lo < hi.hi < b.lo, 'misplaced switch')
            before, after = (rank(levels, evaluate(t)[0]) for t in (lo, hi))
            require(before == active and {before, after} == {i, i+1}
                    and 0 < i < len(levels)-1, 'switch bracket')
            records.append((start, lo, c, d, active, 'switch', i))
            k += 1
            start, active = hi, after
        require(active == final, 'incomplete switch list')
        what, where = ('xz'[hits[j][0]], hits[j][1]/2) if j < len(hits) else ('seam', '')
        records.append((start, b, c, d, active, what, where))
    require(k == len(switches), 'extra switch')
    for i, record in enumerate(records):
        if record[5] != 'switch':
            require(record[4] == records[(i+1) % len(records)][4], 'edge tie')
    return records, tuple((lo/2, hi/2) for lo, hi in ranges)


def integrands(curve, theta, parent, child):
    (x, z), (dx, dz) = curve.path(theta)
    speed = (dx.square()+dz.square()).sqrt()
    d0 = _distance((x, z), parent, VARIANCE)
    d1 = _distance((x, z), child, VARIANCE.over(4))
    u, a = sincos(K*(x-curve.peak[0]))
    v, b = sincos(K*(z-curve.peak[1]))
    wide = ((v*dx-u*dz)*INV_K).times(curve.sign)
    narrow = ((v*b*dx-u*a*dz)*INV_K).times(curve.sign)
    return speed, d0*speed, d1*speed, wide, narrow


def derivatives(bounds):
    p, speed = bounds['p'], bounds['speed']
    fine = _norm_bounds(p, F(1, 10), F(21, 100))
    # k = 8π < 26 and sqrt(2)/k < 1/16. Include all harmonics of the outline.
    wave = [F(1, 16)]
    for j in range(1, 5):
        wave.append(26*sum(comb(j-1, i)*p[i+1]*wave[j-1-i] for i in range(j)))
    maximum = (p[1], bounds['envelope0'], fine[0]*p[1], bounds['wave0'], wave[0]*p[1])
    fourth = (speed[4], bounds['envelope4'], _product4(fine, speed),
              bounds['wave4'], _product4(wave, p[1:]))
    return maximum, fourth


def integrate_piece(curve, record, fourth):
    a, b, c, d, active, what, where = record
    parent, child = (tuple(map(Box.point, row)) for row in (c, d))
    width = b-a
    n = ceil(F(width.hi*PANELS, PERIOD.lo))
    sums = [ZERO]*len(BASE)
    for j in range(2*n+1):
        weight = 1 if j in (0, 2*n) else 2 if j % 2 == 0 else 4
        theta = a+width.times(j).over(2*n)
        for i, value in enumerate(integrands(curve, theta, parent, child)):
            sums[i] = sums[i]+value.times(weight)
    row = dict(start=a.ends()[0], stop=b.ends()[1], panels=n, x=c[0], z=c[1],
               fine_x=d[0], fine_z=d[1], active=active, exit=what, level=where)
    factor = F(width.hi, UNIT)**5/(2880*n**4)
    values = [(s*width).over(6*n) for s in sums]
    errors = [up(factor*v, 10**21) for v in fourth]
    for key, val, err in zip(BASE, values, errors, strict=True):
        lo, hi = val.widen(err).ends()
        row[key+'_low'], row[key+'_high'] = down(lo, PRECISION), up(hi, PRECISION)
    return row, values, errors


def enclose(rim, peak, axes, levels, cuts):
    """Integrate each piece once, even when many close thresholds are checked."""
    curve = Fourier(rim, peak)
    records, ranges = walk(curve, axes, levels, cuts)
    maximum, fourth = derivatives(curve.bound)
    pieces = [integrate_piece(curve, r, fourth) for r in records]
    strips = 2*GAP*(len(records)-1)
    results = {}

    def finish(name, value, error, bound):
        omitted = strips*bound
        low, high = value.widen(error+omitted).ends()
        require(high-low < F(2, 10**6), 'wide integral enclosure')
        results[name] = dict(low=down(low), high=up(high), quadrature=up(error, PRECISION),
                             strips=up(omitted, PRECISION),
                             rounding=up(F(value.hi-value.lo, 2*UNIT), PRECISION))

    for i, name in enumerate(BASE):
        finish(name, sum((v[i] for _, v, _ in pieces), ZERO),
               sum(e[i] for _, _, e in pieces), maximum[i])
    for i, t in enumerate(levels):
        h = length = ZERO
        err = ds_err = F(0)
        offset = Box.point(t)
        for row, v, e in pieces:
            if i < row['active']:
                h, err = h+v[2]+offset*v[0], err+e[2]+t*e[0]
                length, ds_err = length+v[0], ds_err+e[0]
            else:
                h, err = h+v[1], err+e[1]
        # The minimum never exceeds d0. Active length is exactly zero past saturation.
        finish(f'h{i}', h, err, maximum[1])
        finish(f'active{i}', length, ds_err, maximum[0] if t < SATURATED else 0)
    bounds = dict(curve.bound, ranges=ranges, fourth=fourth, maximum=maximum)
    return bounds, results, [r for r, _, _ in pieces]
