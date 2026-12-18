"""R313. Integrated transport budgets on the R312 face locations.

Vectors of integrals are (x force, y force, power[, torque]). Periodic
quantities are means. Compact quantities are SI integrals per unit depth.
"""
from functools import cache

import numpy as np

from . import elliptic_face_rates as exact
from . import elliptic_reconstruction as loops
from . import elliptic_torque as ellipse
from . import elliptic_transport as expansion
from . import flux_work
from .disk_circulation import Edges
from .isolated_torque import require_margin, stream
from .transport_moments import WEIGHTS

TRIAD = ((1, 2, 1.), (3, 1, .5), (4, 3, .25))
MODE_WORK = ((-40, 25, 15), (-35, 75, -40))  # rows x,y in units of 1/32
TERMS = ('averaging', 'interpolation', 'short', 'long', 'curvature', 'covariance',
         'R301', 'R302')


def integrals(velocity, force, area, arms=None):
    """Contract two components at their own locations, with scalar or array weights."""
    fx, fy = force
    result = [np.sum(area*fx), np.sum(area*fy),
              sum(np.sum(area*w*f) for w, f in zip(velocity, force))]
    if arms is not None:
        x, y = arms
        result.append(np.sum(area*x*fy)-np.sum(area*y*fx))
    return np.array(result)


def combine(components):
    return {k: Edges(*(c[k] for c in components)) for k in TERMS}


def grid_budget(w, exact_rate, lead, rho, h, *, arms=None):
    """Measure each signed difference on faces before summing. Keep mass terms."""
    area = h*h if arms is not None else 1/w.x.size

    def integrate(vec):
        return integrals(w, Edges(*(rho*f for f in vec)), area, arms)

    def subtract(left, right):
        return Edges(*(a-b for a, b in zip(left, right)))

    sample = integrate(exact_rate)
    result = dict(sample=sample)
    for term, values in lead.items():
        result[term] = integrate(values)*h**2
    for method, weight in WEIGHTS:
        state = flux_work.rates(w, rho, h, weight=weight)
        if arms is not None:
            for a in (*state.momentum, *state.face_density, state.density):
                require_margin(a, 1)
        raw = integrals(w, state.momentum, area, arms)
        mass = Edges(*(u*r for u, r in zip(w, state.face_density)))
        density = integrals(w, mass, area, arms)
        density[2] /= 2
        raw[2] -= density[2]
        difference = subtract(state.acceleration, exact_rate)
        residual = subtract(difference, [h*h*c for c in lead[method]])
        for key, values in (('grid', raw), ('density', density),
                            ('error', integrate(difference)), ('remainder', integrate(residual))):
            result[method+'_'+key] = values
    return result, np.max(abs(state.density))/rho


def spectral_work(h, sign=1):
    """Independent sum over the three resonant modes, per unit area."""
    dtype = type(h)
    total = dtype(0)
    for i, row in enumerate(MODE_WORK):
        for k, multiple in zip(TRIAD, row):
            z = k[1-i]*h/2
            total += multiple*(np.sin(z)/z)**2
    return sign*total/32


def waves(x, y, h, i, modes, sign):
    """Analytic transverse means and point derivatives of a real Fourier series."""
    phases = []
    for a, b, amplitude in modes:
        angle = a*x+b*y
        phases.append(((a, b), (b*amplitude*sign, -a*amplitude*sign),
                       np.sin(angle), np.cos(angle)))

    @cache
    def derivative(component, *axes):
        order = len(axes)
        return sum(d[component]*k[0]**axes.count(0)*k[1]**axes.count(1)
                   * (-1)**(order//2)*(c if order % 2 else s) for k, d, s, c in phases)

    def sinc(k):
        z = k*h/2
        return np.sin(z)/z if k else 1

    t = 1-i
    mean = acceleration = point_acc = 0
    for k, d, s, c in phases:
        mean += d[i]*s*sinc(k[t])
        for q, e, u, v in phases:
            scale = -(d[0]*q[0]+d[1]*q[1])*e[i]
            point_acc += scale*s*v
            acceleration += (scale/2)*((s*v+c*u)*sinc(k[t]+q[t])
                                       + (s*v-c*u)*sinc(k[t]-q[t]))
    return mean, acceleration, derivative(i), point_acc, expansion.coefficients(derivative, i)


def periodic(n, case, dtype=np.float64):
    """No lever arms. Signed mean power at unit density on a 2π square."""
    if case not in ('shear', 'triad', 'reverse'):
        raise ValueError('unknown wave case')
    modes = TRIAD[:1] if case == 'shear' else TRIAD
    sign = -1 if case == 'reverse' else 1
    if n <= 3*max(max(abs(a), abs(b)) for a, b, _ in modes):
        raise ValueError('possible alias of a cubic product')
    h = 2*np.arccos(dtype(-1))/n
    axis = h*np.arange(n, dtype=dtype)
    x, y = axis[None, :], axis[:, None]
    fields = [waves(x+h/2, y, h, 0, modes, sign), waves(x, y+h/2, h, 1, modes, sign)]
    w, exact_rate, u, true, terms = (Edges(*values) for values in zip(*fields))
    lead = combine(terms)
    point = {k: integrals(u, vec, 1/n**2) for k, vec in dict(lead, continuum=true).items()}
    grid, div = grid_budget(w, exact_rate, lead, dtype(1), h)
    expected = spectral_work(h, sign) if case != 'shear' else dtype(0)
    return point, grid, dict(divergence=div, spectral=expected, h=h,
                             reduced_max=max(np.max(abs(v)) for k in ('curvature', 'covariance')
                                             for v in lead[k]))


def disk(degrees, rho, dtype=np.float64):
    """Integrate the actual R312 products by quadrature over the full tilted ellipse."""
    nr, nt = (24, 64) if dtype == np.float64 else (32, 96)
    z, weights = np.polynomial.legendre.leggauss(nr)
    r = (1+z.astype(dtype)[:, None])/2
    step = 2*np.arccos(dtype(-1))/nt
    phi = step*np.arange(nt, dtype=dtype)
    X, Y = ellipse.MAJOR*r*np.cos(phi), ellipse.MINOR*r*np.sin(phi)
    angle = np.deg2rad(dtype(degrees))
    c, s = np.cos(angle), np.sin(angle)
    x, y = c*X-s*Y, s*X+c*Y
    d = expansion.velocity_derivatives(loops.derivatives(x, y, exact.hessian(degrees, dtype)))
    terms = combine([expansion.coefficients(d, i) for i in (0, 1)])
    area = dtype(rho)*ellipse.MAJOR*ellipse.MINOR*step*r*weights.astype(dtype)[:, None]/2
    return {k: integrals((d(0), d(1)), v, area, (x, y)) for k, v in terms.items()}


def segment(p, t, h, H, i, order):
    """Mean over a whole face, integrating only its intersection with q < 1.

    p is the coordinate along component i and t the transverse center.
    Completing the square in t also covers faces with both endpoints outside.
    """
    a, b, c = H if i == 0 else H[::-1]
    center = -b*p/c
    span = np.sqrt(np.maximum(0, (2-(a-b*b/c)*p*p)/c))
    lo = np.maximum(t-h/2, center-span)
    hi = np.minimum(t+h/2, center+span)
    active = hi > lo
    start, end, along = lo[active], hi[active], p[active]
    mean, rate = np.zeros_like(p), np.zeros_like(p)
    u, acc = np.zeros_like(along), np.zeros_like(along)
    nodes, weights = np.polynomial.legendre.leggauss(order)
    for z, weight in zip(nodes.astype(p.dtype), weights.astype(p.dtype)):
        cross = (start+end+(end-start)*z)/2
        g = b*along+c*cross
        r = 1-(along*(a*along+b*cross)+cross*g)/2
        r2 = r*r
        slope = 8*ellipse.C*(r2*r2)*r2*r
        u += weight*slope*g*(2*i-1)
        acc += weight*slope*slope*(a*c-b*b)*along
    mean[active] = u*((end-start)/(2*h))
    rate[active] = acc*((end-start)/(2*h))
    return mean, rate


def compact(h, degrees, rho, dtype=np.float64):
    """Use the full R305 box with its positive faces and finite moment arms."""
    half = round(ellipse.HALF_SIDE/h)
    if not np.isclose(half*h, ellipse.HALF_SIDE, rtol=1e-14, atol=0):
        raise ValueError('spacing must divide the half side')
    h, rho = dtype(h), dtype(rho)
    axis = np.arange(-half, half+1, dtype=dtype)*h
    x, y = np.meshgrid(axis, axis)
    H = exact.hessian(degrees, dtype)
    xx, xy, yy = H
    if dtype == np.float64:
        psi = ellipse.corners(float(h), degrees)
    else:
        a, b = x+h/2, y+h/2
        psi = -ellipse.C*np.maximum(0, 1-(xx*a*a+2*xy*a*b+yy*b*b)/2)**8
    w = stream(psi, h)
    components, rates = [], []
    mismatch = dtype(0)
    for i, (a, b) in enumerate(((x+h/2, y), (x, y+h/2))):
        require_margin(w[i], loops.MARGIN)
        mean, acc = segment(a if i == 0 else b, b if i == 0 else a, h, H, i,
                            exact.ORDER if dtype == np.float64 else exact.WIDE_ORDER)
        require_margin(acc, 1)
        mismatch = max(mismatch, np.max(abs(mean-w[i])))
        rates.append(acc)
        # R311 differentiates the interior polynomial. The exterior is identically zero.
        mask = (xx*a*a+2*xy*a*b+yy*b*b) < 2
        p = loops.derivatives(a[mask], b[mask], H)
        coeff = expansion.coefficients(expansion.velocity_derivatives(p), i)
        values = {k: np.zeros_like(a) for k in TERMS}
        for k in TERMS:
            values[k][mask] = coeff[k]
            require_margin(values[k], 1)
        components.append(values)
    budget, div = grid_budget(w, Edges(*rates), combine(components), rho, h, arms=(x, y))
    return budget, dict(velocity_error=mismatch, divergence=div)
