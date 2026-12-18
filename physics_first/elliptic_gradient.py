"""R316. The fixed R315 correction and its predictions at one instant (SI)."""
from collections import defaultdict
from fractions import Fraction

import numpy as np

from . import disk_circulation as finite
from . import elliptic_face_rates as exact
from . import elliptic_reconstruction as loops
from . import elliptic_torque as ellipse
from . import elliptic_transport as transport
from . import flux_work
from .disk_circulation import Edges
from .elliptic_enstrophy import interior
from .elliptic_torque_check import ROUNDOFF
from .gradient_momentum_check import cell_offset
from .isolated_torque import moment, require_margin

FACE_LIMIT = 1.e-9


def gap(actual, expected, limit=FACE_LIMIT):
    error = float(np.max(np.abs(actual-expected)))
    if not error < limit:
        raise ValueError(f'discrepancy {error} exceeds bound {limit}')
    return error


def paired_terms(terms):
    """Pair each product with its negative under a half-turn, exactly."""
    pairs = []
    for (a, b), weight in terms.items():
        c, d = sorted([(-x, -y) for x, y in (a, b)])
        if terms.get((c, d)) != -weight:
            raise ValueError('broken half-turn pair')
        if (a, b) < (c, d):
            pairs.append((a, b, c, d, weight))
    if len(pairs)*2 != len(terms) or not pairs:
        raise ValueError('incomplete pairing')
    return pairs


def correction(field, pairs):
    """Evaluate both components of Q, with zero roundoff on constant fields.

    The input has matching positive-face arrays. Wrapping is used only for
    periodic controls or across a checked, constant exterior.
    """
    result = []
    for i in (0, 1):
        total = np.zeros_like(field[i])
        padded = [np.pad(a, 2, mode='wrap') for a in field]
        ny, nx = total.shape

        def view(r):
            j, dy, dx = cell_offset(i, r)
            return padded[j][2+dy:2+dy+ny, 2+dx:2+dx+nx]

        for a, b, c, d, weight in pairs:
            if total.dtype != object:
                weight = total.dtype.type(weight.numerator)/weight.denominator
            total += weight*(view(a)*view(b)-view(c)*view(d))
        result.append(total)
    return Edges(*result)


def translation_identity(terms):
    """Collect ΔQ/U exactly on arbitrary corner values of ψ/h, for both faces."""
    counts = []
    for i in (0, 1):
        actual, expected = defaultdict(Fraction), defaultdict(Fraction)

        def stream_pair(table, j, y, x, scale):
            # u = −backward_y ψ/h, v = backward_x ψ/h.
            table[y, x] += (2*j-1)*scale
            table[y-1+j, x-j] -= (2*j-1)*scale

        constant = 0
        for (a, b), weight in terms.items():
            j, y, x = cell_offset(i, a)
            k, z, w = cell_offset(i, b)
            if j == 0:
                stream_pair(actual, k, z, w, weight)
            if k == 0:
                stream_pair(actual, j, y, x, weight)
            if j == k == 0:
                constant += weight
        for shift, value in ((-2, -1), (-1, 2), (1, -2), (2, 1)):
            stream_pair(expected, i, 0, shift, Fraction(value, 12))
        if constant or any(actual[k] != expected[k] for k in actual.keys() | expected.keys()):
            raise ValueError('translation identity failed')
        counts.append(sum(v != 0 for v in actual.values()))
    return counts


def increment(field, speed, h):
    """Predicted Δ(Q/h) and full transport change, on each component."""
    def delta(n):
        return np.roll(field, -n, axis=1)-np.roll(field, n, axis=1)
    near, far = delta(1), delta(2)
    return speed*(far-2*near)/(12*h), speed*(far-8*near)/(12*h)


def determinant_derivative(d, i):
    """∂ᵢ det(∇U) by differentiating the four velocity factors."""
    return (d(0, 0, i)*d(1, 1)+d(0, 0)*d(1, 1, i)
            - d(0, 1, i)*d(1, 0)-d(0, 1)*d(1, 0, i))


def face_sites(core, h, angle, dtype=float):
    """R312 distinct faces. Check the radial form against the local polynomial."""
    half = round(ellipse.HALF_SIDE/h)
    h = dtype(h)
    H = xx, xy, yy = exact.hessian(angle, dtype)
    for i in (0, 1):
        used = np.zeros((2*half+1-i, 2*half+i), bool)
        used[core['j'], core['i']] = True
        used[core['j']+1-i, core['i']+i] = True
        row, col = np.nonzero(used)
        x = (col.astype(dtype)-half+(1-i)/2)*h
        y = (row.astype(dtype)-half+i/2)*h
        g = xx*x+xy*y, xy*x+yy*y
        q = (x*g[0]+y*g[1])/2
        scale = h*h/6*(8*dtype(ellipse.C))**2*(xx*yy-xy*xy)
        lead = scale*(1-q)**12*(210*q-28)*g[i]
        d = transport.velocity_derivatives(loops.derivatives(x, y, H))
        discrepancy = gap(lead, h*h/6*determinant_derivative(d, i))
        yield (row, col), x, y, lead, discrepancy


def stationary(field, q, stress, rho, nu, h):
    """Complete finite momentum and power budgets per depth, with two origins."""
    for a in field:
        require_margin(a, 4)
    base = flux_work.rates(field, rho, h)
    dm = Edges(*(m+rho*b/h for m, b in zip(base.momentum, q)))
    for a in (*dm, *base.face_density, *stress):
        require_margin(a, 1)
    # Restore the duplicate zero faces only for the full sums.
    visc = Edges(rho*np.pad(stress.x, ((0, 0), (0, 1))),
                 rho*np.pad(stress.y, ((0, 1), (0, 0))))
    work = flux_work.power(field, base._replace(momentum=dm), h)
    edges = interior(field)
    dissipation = -rho*nu*h*h*(np.sum(finite.curl(edges, h)**2)
                                + 4*np.sum(finite.divergence(edges, h)**2)/3)
    viscous_work = h*h*field.dot(visc)
    a = ellipse.MAJOR
    force_scale = rho*ellipse.PEAK**2*a
    power_scale = force_scale*ellipse.PEAK
    checks = [abs(work['net'])/power_scale, abs(viscous_work-dissipation)/power_scale]
    result = dict(transport_power=work, viscous_power=viscous_work,
                  dissipation=dissipation, net_power=work['net']+viscous_work)
    for name, load in [('transport', dm), ('total', dm+visc)]:
        force = [h*h*m.sum() for m in load]
        torque = [moment(load, h, o) for o in ((ellipse.HALF_SIDE,)*2, (0., 0.))]
        checks.extend((max(map(abs, force))/force_scale, max(map(abs, torque))/(force_scale*a)))
        result[name] = dict(force=force, torque=torque)
    result['max_scaled'] = max(checks)
    if not (all(v < ROUNDOFF for v in checks) and viscous_work < 0):
        raise ValueError(f'finite support budget {result}')
    return result
