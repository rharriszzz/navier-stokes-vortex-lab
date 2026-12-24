"""A shared laboratory grid on known signed rims. Lengths in mm, time in s."""
from dataclasses import dataclass
from functools import cached_property, lru_cache
from itertools import product
from typing import NamedTuple

import numpy as np
from scipy.interpolate import CubicSpline, RegularGridInterpolator
from scipy.optimize import brentq

from .ring_exchange import TAU, root_shift
from .ring_map import PLANAR
from .ring_radius import DRIFT, require, within
from .ring_strain import dot

GAPS = ('gap_low', 'nominal', 'gap_high')
PITCHES = (.5, .25, .125)
PLACEMENTS = tuple(product((0., .5), repeat=2))
GRIDS = tuple((h, p, q) for h in PITCHES for p, q in PLACEMENTS)
FLOORS = dict(net=2e-5, circulation=2e-5, outward=.001, inward=.001)
SHIFT = 1000*DRIFT[PLANAR]


def space(xz):
    """Put planar positions in the y=0 symmetry plane and convert to metres."""
    return .001*np.column_stack((xz[:, 0], np.zeros(len(xz)), xz[:, 1]))


def planar_velocity(lab, xz):
    velocity = np.concatenate([lab.velocity(space(xz[i:i+96])) for i in range(0, len(xz), 96)])
    within(velocity[:, 1], 1e-12, 'out of plane at node')
    return 1000*velocity[:, PLANAR]


def known_origin(section, origin, sign):
    require(origin in ('peak', 'line') and sign in (-1, 1), 'rim identity')
    rotate = np.eye(3) if sign == 1 else section.rotation
    center = (section.peak if origin == 'peak' else section.origin) @ rotate
    line = section.origin @ rotate
    a = section.release.core
    require(np.linalg.norm(center-line) <= .04*a and center[1] == 0 and
            center[0]+1.40*a < 0, 'lost section')
    return 1000*center[PLANAR]


def directions(theta, sign):
    return np.column_stack((np.cos(theta), -sign*np.sin(theta)))


def radii(lab, center, sign, level, count):
    """Bisect the signed Bessel field on lab rays, in the positive loop direction."""
    rays = directions(np.arange(count)*(TAU/count), sign)
    a = 1000*lab.release.core

    def w(radius):
        return sign*lab.vorticity(space(center+radius[:, None]*rays))[:, 1]

    lo, hi = (np.full(count, t*a) for t in (.30, 1.40))
    require(w(lo).min() > level > w(hi).max(), 'missing signed bracket')
    for _ in range(49):
        mid = (lo+hi)/2
        inside = w(mid) > level
        lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
    return (lo+hi)/2


class TrigRim:
    """Interpolate radius, certify convexity of that interpolant and split at grid lines."""

    def __init__(self, center, sign, radius):
        self.center = np.asarray(center)
        self.sign = sign
        require(sign in (-1, 1) and len(radius) % 2 == 0 and len(radius) >= 16, 'rim')
        c = 2*np.fft.rfft(radius)/len(radius)
        c[[0, -1]] *= .5
        self.c = c
        self.k = np.arange(len(c))
        self.lower = c[0].real-sum(abs(c[1:]))
        self.upper = c[0].real+sum(abs(c[1:]))
        # r^2 + 2 r'^2 - r r'' > 0. Each axis then has exactly two extrema.
        # Bound min(r-r'') by a sampled minimum minus a uniform derivative
        # bound times half the sampling interval. A large negative r'' is safe.
        m = max(1024, len(c))
        coeff = c*(1+self.k**2)
        self.convexity = np.fft.fft(coeff, m).real.min()-np.pi/m*sum(abs(coeff)*self.k)
        require(self.convexity > 0, 'unverified convexity')

    def speed_bounds(self):
        # ||p'||, ||p''|| from p = c + r e, differentiating each factor.
        first = sum(abs(self.c)*self.k)
        second = sum(abs(self.c)*self.k**2)
        return self.upper+first, self.upper+2*first+second

    def path(self, theta):
        phase = np.exp(1j*np.outer(theta, self.k))
        r = (phase @ self.c).real
        dr = (phase @ (self.c*(1j*self.k))).real
        e = directions(theta, self.sign)
        turn = e[:, ::-1]*[self.sign, -self.sign]
        return self.center+r[:, None]*e, dr[:, None]*e+r[:, None]*turn

    @cached_property
    def turns(self):
        out = []
        for j in (0, 1):
            def slope(theta):
                return self.path([theta])[1][0, j]

            first = j*np.pi/2-np.pi/2
            a, b = (brentq(slope, t, t+np.pi, xtol=1e-14) for t in (first, first+np.pi))
            va, vb = self.path([a, b])[0][:, j]
            require(abs(va-vb) > self.lower, 'degenerate axis')
            out.append((a, b, va, vb))
        return out

    def edges(self, axes):
        cuts = []
        for j, (a, b, va, vb) in enumerate(self.turns):
            lines = axes[j]
            levels = lines[(lines > min(va, vb)) & (lines < max(va, vb))]
            if not len(levels):
                continue
            target = np.tile(levels, 2)
            lo, hi = (np.repeat(pair, len(levels)) for pair in ((a, b), (b, a+TAU)))
            rising = np.repeat([va < vb, vb < va], len(levels))
            for _ in range(49):
                mid = (lo+hi)/2
                left = (self.path(mid)[0][:, j] < target) == rising
                lo, hi = np.where(left, mid, lo), np.where(left, hi, mid)
            angles = ((lo+hi)/2) % TAU
            within(self.path(angles)[0][:, j]-target, 1e-11, 'missed grid line')
            cuts.extend(angles)
        return np.sort(cuts)

    @property
    def knots(self):
        return np.linspace(0, TAU, 33)


class CartesianRim:
    """Independent periodic cubic traces in x and z, with polynomial grid intersections."""

    def __init__(self, center, sign, radius):
        self.center = np.asarray(center)
        self.sign = sign
        self.knots = np.linspace(0, TAU, len(radius)+1)
        xz = center+radius[:, None]*directions(self.knots[:-1], sign)
        self.xz = tuple(CubicSpline(self.knots, np.r_[axis, axis[0]], bc_type='periodic')
                        for axis in xz.T)

    def path(self, theta):
        return tuple(np.column_stack([p(theta, j) for p in self.xz]) for j in (0, 1))

    def edges(self, axes):
        cuts = []
        for p, lines in zip(self.xz, axes, strict=True):
            for line in lines:
                roots = p.solve(line, extrapolate=False)
                require(np.isfinite(roots).all(), 'degenerate polynomial intersection')
                # Adjacent polynomial pieces can each return the same knot. Merge
                # per grid line so a simultaneous x and z crossing still counts twice.
                roots = np.sort(roots % TAU)
                if len(roots):
                    roots = roots[np.diff(np.r_[-1., roots]) > 2e-13]
                    if roots[0]+TAU-roots[-1] <= 2e-13:
                        roots = roots[:-1]
                    within(p(roots)-line, 1e-11, 'Cartesian grid intersection')
                    cuts.extend(roots)
        return np.sort(cuts)


@dataclass
class Grid:
    axes: tuple
    u: np.ndarray
    h: float

    independent_order = 6

    def field_bounds(self):
        # Inside a cell the velocity is a convex combination of four values,
        # each partial derivative a convex combination of two first differences.
        speed = np.linalg.norm(self.u, axis=2).max()
        partials = [np.linalg.norm(np.diff(self.u, axis=j), axis=2).max()/self.h for j in (0, 1)]
        return speed, np.hypot(*partials)

    @classmethod
    def sample(cls, center, extent, spec, velocity, padding=1):
        h, p, q = spec
        require(h > 0 and 0 <= p < 1 and 0 <= q < 1 and padding >= 0, 'grid definition')
        axes = []
        for x, phase in zip(center, (p, q), strict=True):
            low = np.floor((x-extent)/h-phase)-padding
            high = np.ceil((x+extent)/h-phase)+padding
            axes.append(h*(np.arange(low, high+1)+phase))
        xz = np.stack(np.meshgrid(*axes, indexing='ij'), axis=-1)
        u = velocity(xz.reshape(-1, 2)).reshape(xz.shape)
        require(np.isfinite(u).all(), 'nonfinite node')
        return cls(tuple(axes), u, h)

    def index(self, xz):
        return (xz-[axis[0] for axis in self.axes])/self.h

    def interpolate(self, xz):
        fractional = self.index(xz)
        ij = np.floor(fractional).astype(int)
        require((ij >= 0).all() and (ij+1 < self.u.shape[:2]).all(), 'missing node')
        i, j = ij.T
        x, z = (fractional-ij).T[:, :, None]
        return ((1-x)*((1-z)*self.u[i, j]+z*self.u[i, j+1]) +
                x*((1-z)*self.u[i+1, j]+z*self.u[i+1, j+1]))

    @cached_property
    def independent(self):
        return RegularGridInterpolator(self.axes, self.u, method='linear')


def partitions(*groups):
    """Merge coincident cuts at corners and the seam, keeping the exact endpoints."""
    angles = np.sort(np.concatenate(groups))
    require(np.isfinite(angles).all() and angles[0] >= 0 and angles[-1] <= TAU, 'invalid cuts')
    keep = angles[(angles > 2e-13) & (angles < TAU-2e-13)]
    return np.r_[0., keep[np.diff(np.r_[0., keep]) > 2e-13], TAU]


@lru_cache(None)
def gauss(order):
    return np.polynomial.legendre.leggauss(order)


def quadrature(cuts, order):
    x, w = gauss(order)
    widths = .5*np.diff(cuts)[:, None]
    return (cuts[:-1, None]+widths*(1+x)).ravel(), (widths*w).ravel()


class Changes(NamedTuple):
    roots: np.ndarray
    slopes: np.ndarray


class Trace:
    """Evaluate signed normal and tangential line elements, without isolation data."""

    def __init__(self, rim, grid, edges, independent=False):
        self.rim = rim
        self.grid = grid
        self.independent = independent
        self.velocity = grid.independent if independent else grid.interpolate
        self.cuts = partitions(rim.knots, edges)
        self.edge_count = len(edges)

    def rates(self, theta):
        xz, dl = self.rim.path(theta)
        v = self.velocity(xz)
        return self.rim.sign*(v[:, 1]*dl[:, 0]-v[:, 0]*dl[:, 1]), dot(v, dl)

    def crossings(self, subdivisions, tolerance):
        # Check signs inside each smooth arc and retain any zero on a boundary.
        sample = np.linspace(self.cuts[:-1], self.cuts[1:], subdivisions, endpoint=False)
        t = np.r_[sample.T.ravel(), TAU]
        q = self.rates(t)[0]
        q[-1] = q[0]
        brackets = np.flatnonzero((q[1:] > 0) != (q[:-1] > 0))
        def normal(angle):
            return self.rates([angle])[0][0]

        roots = np.array([brentq(normal, t[i], t[i+1], xtol=tolerance) for i in brackets]) % TAU
        roots.sort()
        slopes = (self.rates(roots+1e-6)[0]-self.rates(roots-1e-6)[0])/2e-6
        if len(roots):
            require(len(roots) % 2 == 0 and np.min(np.diff(np.r_[roots, roots[0]+TAU])) > 2e-6
                    and np.all(abs(slopes) > 1e-5), 'unresolved flow crossing')
        return Changes(roots, slopes)

    def integrate(self, order, changes, drift=False):
        cuts = partitions(self.cuts, changes.roots)
        theta, weights = quadrature(cuts, order)
        xz, dl = self.rim.path(theta)
        # Verify that all nodes on a split arc stay in its midpoint cell.
        mid = self.rim.path(.5*(cuts[1:]+cuts[:-1]))[0]
        cell = np.floor(self.grid.index(mid)).astype(int)
        local = self.grid.index(xz)-np.repeat(cell, order, axis=0)
        require(local.min() >= -1e-10 and local.max() <= 1+1e-10, 'missed edge')
        v = self.velocity(xz)
        if self.independent:
            normal = dl[:, ::-1]*[-self.rim.sign, self.rim.sign]
            q = dot(v, normal)
            area = .5*weights @ dot(xz-self.rim.center, normal)
        else:
            q = self.rim.sign*(v[:, 1]*dl[:, 0]-v[:, 0]*dl[:, 1])
            area = .5*weights @ dot(xz-self.rim.center, xz-self.rim.center)
        flow = q.reshape(-1, order)
        require(np.all((flow.min(axis=1) >= -1e-8) | (flow.max(axis=1) <= 1e-8)),
                'missed flux sign change')
        net = weights @ q
        circulation = weights @ dot(v, dl)
        outward = weights @ np.maximum(q, 0)
        inward = weights @ np.maximum(-q, 0)
        closure = within(outward-inward-net, 1e-8, 'one-way closure')
        change = None
        if drift:
            shifted = type(self.grid)(self.grid.axes, self.grid.u+SHIFT, self.grid.h)
            moved = shifted.independent(xz) if self.independent else shifted.interpolate(xz)
            normal = dl[:, ::-1]*[-self.rim.sign, self.rim.sign]
            change = within([weights @ dot(moved, normal)-net, weights @ dot(moved, dl)-circulation],
                            1e-8, 'drift')
        return dict(edges=self.edge_count, arcs=len(cuts)-1, area_mm2=area,
                    crossings=len(changes.roots), net=net, circulation=circulation, outward=outward,
                    inward=inward, closure=closure, drift=change)


def separation(a, b):
    """Cyclic maximum distance for two independent lists of line crossings."""
    require(len(a) == len(b), 'different numbers of grid cuts')
    if not len(a):
        return 0.
    k = np.argmin(abs((b-a[0]+np.pi) % TAU-np.pi))
    return within((a-np.roll(b, -k)+np.pi) % TAU-np.pi, 2e-5, 'independent grid cuts')


def checked_trace(rim, grid, edges, cartesian, alternate_edges, coarse=False, verify=None):
    """Return direct, refined and independent measurements at one grid placement."""
    primary = Trace(rim, grid, edges)
    roots = primary.crossings(8, 1e-12)
    row = primary.integrate(12, roots, not coarse)
    row.update(alt_net=None, alt_circulation=None, alt_outward=None, alt_inward=None,
               alt_area=None, alt_drift=None, edge_shift=None, root_shift=None, root_change=None,
               root_charge=None, derivative_bound=None)
    if coarse:
        return row, {}
    if verify is not None:
        theta, _ = quadrature(partitions(primary.cuts, roots.roots), 12)
        verify(rim.path(theta)[0], row['area_mm2'])
    variants = {f'gauss_{n}': primary.integrate(n, roots) for n in (4, 8)}
    row['edge_shift'] = separation(edges, alternate_edges)
    alt = Trace(cartesian, grid, alternate_edges, True)
    other = alt.crossings(2, 1e-12)
    comparison = alt.integrate(grid.independent_order, other, True)
    for key in FLOORS:
        row['alt_'+key] = comparison[key]
    row['alt_area'] = comparison['area_mm2']
    row['alt_drift'] = comparison['drift']
    within(row['area_mm2']-row['alt_area'], 1e-8, 'Cartesian area')
    row['root_shift'] = within(root_shift(roots, other), 2e-5, 'independent flow crossings')
    loose = primary.crossings(2, 1e-6)
    row['root_change'] = within(root_shift(roots, loose), 2e-5, 'root refinement')
    # A continuous piecewise smooth normal integrand has the same Lipschitz
    # bound across a grid edge. A displaced simple zero costs at most B d²/2.
    delta = max(row['root_shift'], row['root_change'])+1e-12
    v, jacobian = grid.field_bounds()
    first, second = rim.speed_bounds()
    bound = row['derivative_bound'] = jacobian*first**2+v*second
    require(np.all(abs(roots.slopes) <= bound), 'invalid derivative bound')
    strips = .5*len(roots.roots)*bound*delta**2
    row['root_charge'] = within(strips, .001, 'crossing sensitivity')
    return row, variants


def analytic(grid_type=Grid):
    """Check both normals against an ellipse in a displaced laboratory grid."""
    center = np.array([4.06, -3.22])
    area = np.pi*2*1.5
    spec = (.5, .5, 0.)
    rows = []
    for sign in (1, -1):
        def ellipse(n):
            ray = directions(np.arange(n)*(TAU/n), sign)
            return 1/np.linalg.norm(ray/[2., 1.5], axis=1)
        rim = TrigRim(center, sign, ellipse(128))
        alt = CartesianRim(center, sign, ellipse(512))
        for dilation, spin, a, b in ((3., 0., 0., 0.), (-2., 0., 0., 0.),
                                      (0., 12., 0., 0.), (2., -3., .6, -.2)):
            def field(xz):
                return (dilation*xz+spin*xz[:, ::-1]*[1., -1.]
                        + (xz[:, 0]*xz[:, 1])[:, None]*[a, b])
            grid = grid_type.sample(center, 2., spec, field)
            row, variants = checked_trace(rim, grid, rim.edges(grid.axes), alt, alt.edges(grid.axes))
            net = (2*dilation+a*center[1]+b*center[0])*area
            loop = sign*(2*spin+a*center[0]-b*center[1])*area
            for key, expected in (('net', net), ('circulation', loop)):
                within([v[key]-expected for v in (row, variants['gauss_8'])]+
                       [row['alt_'+key]-expected], FLOORS[key], 'polynomial control '+key)
            rows.append(dict(normal_y=sign, dilation=dilation, spin=spin, xz_x=a, xz_z=b,
                             expected_net=net, expected_circulation=loop, **row))
    return rows
