"""R324. Finite mass moments and angular momentum of a translating water patch."""
from decimal import Decimal as D
from fractions import Fraction as F
from functools import lru_cache
from typing import NamedTuple

import numpy as np

from .cell_energy import incoming, power, share
from .disk_circulation import Edges
from .flux_work import crossing, face_means
from .isobar_moments import arrays, deposit, margin
from .isobar_pair import Point, Translation, transfer
from .smooth_isobar import DEN, HOT, I, P0, Sample, midpoint, temperature

W = np.longdouble
MOMENT_LIMIT, TORQUE_LIMIT = 1.e-16, 1.e-17


def bound_shift(a: Sample, b: Sample):
    """Enclose the unrounded displacement, even for indistinguishable endpoints."""
    dr, dq = b.rho-a.rho, b.slope-a.slope
    half = (max(abs(dr.lo), abs(dr.hi))/2).next_plus()
    bracket = I(-half, half)
    if dq.lo <= 0 <= dq.hi:
        return bracket
    delta = ((a.slope+b.slope)*dr/2-(b.energy-a.energy))/dq
    return bracket.intersect(delta)


class Face(NamedTuple):
    mass: W
    energy: W
    shift: D
    bound: I


def rounded(value: F):
    return D(value.numerator)/D(value.denominator)


class Table:
    """Evaluate one exact transfer per distinct unordered pair of sampled states."""
    def __init__(self, rows):
        self.exact = {int(k): Sample(*(I(*pair) for pair in row)) for k, row in rows.items()}
        self.points = {}
        self.values = np.full((5, DEN+1), np.nan, dtype=W)
        for k in self.exact:
            source = DEN if HOT-temperature(k).lo < D('1e-15') else k
            r, g, q, pr, pe = map(midpoint, self.exact[source])
            self.points[k] = Point(F(r), F(g), F(q))
            self.values[:, k] = list(map(str, (r, g/r, pr, pe, q)))
        self.face = lru_cache(maxsize=None)(self._face)

    def _face(self, left, right):
        a, b = self.points[left], self.points[right]
        pair = transfer(a, b)
        if not min(a.rho, b.rho) <= pair.mass <= max(a.rho, b.rho):
            raise ValueError('mass outside density bracket')
        shift = rounded(pair.mass-(a.rho+b.rho)/2)
        bound = I(0) if left == right else bound_shift(self.exact[left], self.exact[right])
        return Face(W(str(rounded(pair.mass))), W(str(rounded(pair.energy))), shift, bound)

    def mass_box(self, keys, h):
        counts = np.bincount(keys.ravel())
        excess = I(0)
        for k in np.flatnonzero(counts[:DEN]):
            excess += (self.exact[k].rho-self.exact[DEN].rho)*int(counts[k])
        return excess*h*h

    def cuts(self, keys, j):
        neighbor = np.roll(keys, -1, axis=1-j)
        codes = np.minimum(keys, neighbor)*(DEN+1)+np.maximum(keys, neighbor)
        unique, index, counts = np.unique(codes.ravel(), return_inverse=True, return_counts=True)
        faces = [self.face(*divmod(int(c), DEN+1)) for c in unique]
        mass, energy = (np.array([face[i] for face in faces])[index].reshape(keys.shape)
                        for i in range(2))
        total, box, unknown = D(0), I(0), I(0)
        changed = unresolved = tails = 0
        for face, code, count in zip(faces, unique, counts):
            left, right = divmod(int(code), DEN+1)
            if left != right:
                n = int(count)
                changed += n
                total += n*face.shift
                box += n*face.bound
                if self.points[left] == self.points[right]:
                    tails += n
                if face.bound.lo <= 0 <= face.bound.hi:
                    unresolved += n
                    unknown += n*face.bound
        width = max(abs(unknown.lo), abs(unknown.hi))
        stats = dict(changed=changed, unresolved=unresolved, equal_after_rounding=tails,
                     unresolved_bound=np.nextafter(float(width), np.inf) if width else 0.)
        return mass, energy, total, box, stats


def coupled(a, speeds, h, faces):
    """R322 with precomputed face coefficients, then R301 work on R294 storage."""
    velocity = Edges(*(np.full_like(a.rho, w) for w in speeds))
    stored = Edges(*(r*w for r, w in zip(face_means(a.rho), speeds)))
    mass, internal = (Edges(*(w*f[k] for w, f in zip(speeds, faces))) for k in (0, 1))
    cuts = [[crossing(face_means(m)[i], u, 1-j) for j, m in enumerate(mass)]
            for i, u in enumerate(velocity)]
    dual = tuple(Edges(*(cut.mass for cut in row)) for row in cuts)
    momentum = tuple(Edges(*(cut.momentum for cut in row)) for row in cuts)
    dr = incoming(mass, h)
    dm = Edges(*(incoming(flux, h) for flux in momentum))
    dk = power(velocity, dm, dr)
    kinetic = Edges(*(share([row[j].kinetic for row in cuts]) for j in range(2)))
    total = kinetic+internal+Edges(*(w*P0 for w in velocity))
    dh = incoming(total, h)
    dp = a.pr*dr+a.pe*(dh-dk-a.s*dr)/a.rho
    return Translation(stored, mass, internal, dual, momentum, kinetic, total, dr, dm, dk, dh, dp)


def check(gap, limit, name):
    peak = np.max(np.abs(gap))
    if not np.isfinite(peak) or peak >= limit:
        raise ValueError(f'{name} residual {peak} exceeds {limit}')
    return float(peak)


def audit(a, field, exterior, speeds, h, paired):
    """Check finite receipts, local pressure, energy and independent global sums."""
    rho, s, _, pe, q = a
    r0, s0 = exterior[:2]
    mass0 = tuple(r0*w for w in speeds)
    k0 = sum(w*w for w in speeds)/2
    for x, base in zip(a, exterior, strict=True):
        margin(x, base)
    for x in arrays((field.dr, field.dm, field.dk, field.dh, field.dp)):
        margin(x, 0)
    checks = {}

    def inventory(name, rate, cuts, background, tol=1.e-10):
        # Use the computed exterior after checking it against the analytic one.
        outside = [f[0, 0] for f in cuts]
        check(np.subtract(outside, background), tol*h, name+' exterior')
        residual = rate-deposit(cuts, outside, h)
        checks[name] = [check(residual, tol, name), check(h*h*rate.sum(), tol, name+' sum')]

    inventory('mass', field.dr, field.mass, mass0)
    inventory('kinetic', field.dk, field.kinetic, [k0*f for f in mass0])
    inventory('internal', field.dh-field.dk, field.internal, [s0*f for f in mass0], 1.e-5)
    inventory('total', field.dh, field.total,
              [(s0+k0)*f+w*P0 for f, w in zip(mass0, speeds)], 1.e-5)

    def neighbor(x, axis, offset=1):
        # Extend by copying the edge, never a value across the opposite boundary.
        indices = np.arange(x.shape[axis])+offset
        return np.take(x, indices, axis=axis, mode='clip')

    dk = np.zeros_like(rho)
    acceleration = []
    for i, w in enumerate(speeds):
        rf = (rho+neighbor(rho, 1-i))/2
        df = (field.dr+neighbor(field.dr, 1-i))/2
        margin(field.stored[i], mass0[i])
        check(field.stored[i]-w*rf, 1.e-14, 'stored momentum')
        acceleration.append(check((field.dm[i]-w*df)/rf, 1.e-13, 'acceleration'))
        inventory(f'dual_{i}', df, field.dual[i], mass0)
        inventory(f'momentum_{i}', field.dm[i], field.momentum[i], [w*f for f in mass0])
        face_power = w*field.dm[i]-w*w*df/2
        dk += (face_power+neighbor(face_power, 1-i, -1))/2
        f, g = field.mass[i], field.internal[i]
        flux = np.zeros_like(rho)
        for k, speed in enumerate(speeds):
            ahead = neighbor(f, 1-k)
            dual = (f+ahead)/2
            check(field.dual[k][i]-dual, 1.e-14, 'dual flux')
            check(field.momentum[k][i]-speed*dual, 1.e-14, 'momentum flux')
            flux += speed**2*(neighbor(f, 1-k, -1)+2*f+ahead)/8
        check(field.kinetic[i]-flux, 1.e-14, 'kinetic cut')
        check(field.total[i]-flux-g-w*P0, 1.e-10, 'pressure work')
        if paired:
            for offset in (0, 1):
                r, G, slope = (neighbor(x, 1-i, offset) for x in (rho, rho*s, q))
                check(g-w*G-slope*(f-w*r), 1.e-9, 'face tangent')
        else:
            check(f-w*rf, 1.e-14, 'centered mass')
            check(g-w*(rho*s+neighbor(rho*s, 1-i))/2, 1.e-10, 'centered volume')
    checks['kinetic_storage'] = check(field.dk-dk, 1.e-10, 'kinetic storage')
    checks['acceleration'] = max(acceleration)
    tangent = pe*(field.dh-dk-q*field.dr)/rho
    checks['tangent_gap'] = check(field.dp-tangent, 1.e-5, 'pressure differential')
    checks['pressure_peak'] = check(field.dp, 1.e-5 if paired else np.inf, 'pressure rate')
    return checks


def moments(a, field, r0, speeds, h):
    """Use physical cell and staggered positions, then independently sum the cuts."""
    y, x = (np.indices(a.rho.shape, dtype=W)-len(a.rho)//2)*h
    area = h*h
    u, v = speeds
    mass = area*(a.rho-r0).sum()
    momentum, first, transport = (
        np.array([area*f.sum() for f in fields]) for fields in
        ([p-r0*w for p, w in zip(field.stored, speeds)],
         [p*field.dr for p in (x, y)],
         [f-r0*w for f, w in zip(field.mass, speeds)]))
    error = first-momentum
    # The half-step shifts along each momentum's own direction leave its arm fixed.
    torque = area*((x*field.dm.y).sum()-(y*field.dm.x).sum())
    cross = [area*(f-r0*u*v).sum() for f in (field.momentum[1].x, field.momentum[0].y)]
    check(momentum-mass*np.array(speeds), MOMENT_LIMIT, 'momentum sum')
    check(first-transport, MOMENT_LIMIT, 'first moment')
    check(np.subtract(cross, [v*first[0], u*first[1]]), TORQUE_LIMIT, 'cross cuts')
    check(torque-(cross[0]-cross[1]), TORQUE_LIMIT, 'torque from cuts')
    check(torque-(v*error[0]-u*error[1]), TORQUE_LIMIT, 'torque from first moments')
    if mass <= 0:
        raise ValueError('nonpositive excess')
    return dict(excess_mass=mass, momentum=list(momentum), first_rate=list(first),
                transport=list(transport), cross=cross, error=list(error), torque=torque,
                speed_error=list(error/mass), relative=list(error/momentum))
