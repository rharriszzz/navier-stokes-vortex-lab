"""Independent point-width check on the finite polynomial and rim in the R374 fixture.

The center uses rational area moments. The complete derivative uses the global
polynomial at grid nodes, with no local DCT, Bernstein derivative or phase FFT.
Only the stored source, Fourier rim and chosen centers are inputs to both.
"""
from decimal import Decimal as D, ROUND_FLOOR, localcontext
from fractions import Fraction as F
from functools import lru_cache
from math import comb, lcm

import numpy as np

from .ring_average import HALF
from .ring_mean_modes import LOCAL
from .ring_mixed import H, NODES
from .ring_radius import require

PI = D('3.141592653589793238462643383279502884197169399375105820974944592307816')
PRECISION = 60
ORDERS = (16, 24)


def weights(t):
    """Cubic interpolation and its mean correction, in either rational or decimal arithmetic."""
    w = (-t*(t-1)*(t-2)/6, (t+1)*(t-1)*(t-2)/2, -(t+1)*t*(t-2)/2, (t+1)*t*(t-1)/6)
    second = (1-t, 3*t-2, 1-3*t, t)
    return w, tuple(x-y/24 for x, y in zip(w, second, strict=True))


def cubic_identity():
    """Seven rational evaluations determine each polynomial in t of degree at most six."""
    for i in range(7):
        t = F(i, 6)
        for b, row in enumerate(weights(t)):
            for k in range(4):
                value = sum(w*(j-t)**k for j, w in zip(NODES, row, strict=True))
                rate = (sum(w*(j-t)**(k-2) for j, w in zip(NODES, row, strict=True))
                        * F(k*(k-1), 24) if k >= 2 else F(0))
                require(value == F(k == 0)-b*F(k == 2, 12) and rate == F(k == 2, 12),
                        'cubic reconstruction or slope varies with phase')


def center_maps(reference):
    """Coefficients in x of each center functional applied to T_k(x + y LOCAL/HALF)."""
    n = reference.shape[-1]
    ratio = F(LOCAL)/F(HALF)
    p = np.full((n, n), F(0))
    p[0, 0] = p[1, 1] = F(1)
    for k in range(2, n):
        p[k, 1:] = 2*p[k-1, :-1]
        p[k] -= p[k-2]
    maps = np.full((4, n, n), F(0))
    for q, row in enumerate(reference.reshape(4, n)):
        # y**j = E cos((j-2B) arccos y), B binomial with j trials and probability 1/2.
        for j in range(n):
            mean = sum(comb(j, a)*F(row[abs(j-2*a)]) for a in range(j+1))/2**j
            for i in range(j, n):
                maps[q, :, i-j] += p[:, i]*comb(i, j)*ratio**j*mean
    return maps


def normal_moments(curve, n):
    """Exact fluxes of x**i z**j divided by π in coordinates relative to the patch.

    Apply the divergence theorem in polar coordinates. Convolve the Laurent
    coefficients of r using integer real and imaginary parts with a common scale.
    """
    scale = 2*lcm(*(v.as_integer_ratio()[1] for c in curve.c for v in (c.real, c.imag)))
    radius = {0: (int(F(curve.c[0].real)*scale), 0)}
    for k, c in enumerate(curve.c[1:], 1):
        a, b = int(F(c.real)*scale/2), int(F(c.imag)*scale/2)
        if a or b:
            radius[k], radius[-k] = (a, b), (a, -b)
    power = {0: (1, 0)}
    moments = np.full((2, n, n), F(0))
    for degree in range(2*n-1):
        result = {}
        for k, (a, b) in power.items():
            for j, (c, d) in radius.items():
                u, v = result.get(k+j, (0, 0))
                result[k+j] = (u+a*c-b*d, v+a*d+b*c)
        power = result

        def integral(i, j):
            # Constant coefficient of r**(degree+1) cos**i sin**j, times two.
            total = 0
            for a in range(i+1):
                for b in range(j+1):
                    u, v = power.get(2*(a+b)-i-j, (0, 0))
                    total += comb(i, a)*comb(j, b)*(-1)**b*(u, v, -u, -v)[j % 4]
            return F(2*total*(-curve.sign)**j, scale**(degree+1)*2**(i+j))

        factor = (degree+1)*F(HALF)**degree
        for i in range(max(0, degree-n+1), min(degree+1, n)):
            j = degree-i
            if i:
                moments[0, i, j] = i*integral(i-1, j)/factor
            if j:
                moments[1, i, j] = j*integral(i, j-1)/factor
    return moments


def decimal(x):
    return D(x.numerator)/D(x.denominator) if isinstance(x, F) else D(float(x))


def area_center(source, curve, maps):
    """Integrate both endpoint orders exactly before the final conversion and π factor."""
    require(np.array_equal(source.center, curve.center), 'area origin')
    moments = normal_moments(curve, maps.shape[1])
    values = np.full((2, 2), F(0))
    for c, m in zip(source.coefficients, moments, strict=True):
        tensor = np.vectorize(F, otypes=[object])(c)
        for i in range(2):
            for j in range(2):
                poly = maps[i+2].T @ tensor @ maps[j] + maps[i].T @ tensor @ maps[j+2]
                values[i, j] += np.sum(poly*m)
    return np.array([decimal(x)*PI for x in
                     (values[0, 0], (values[0, 1]+values[1, 0])/2, values[1, 1])])


def gauss(order):
    """Refine each binary64 Legendre root and recompute its weight in the caller's context."""
    for guess in np.polynomial.legendre.leggauss(order)[0]:
        x = decimal(guess)
        for _ in range(6):
            a, b = D(1), x
            for k in range(2, order+1):
                a, b = b, ((2*k-1)*x*b-(k-1)*a)/k
            derivative = order*(a-x*b)/(1-x*x)
            if abs(b) < D('1e-54'):
                break
            x -= b/derivative
        require(abs(b) < D('1e-54'), 'Legendre root')
        yield x, 2/((1-x*x)*derivative**2)


def path(theta, harmonics, sign):
    """Position relative to the common origin, and outward normal times arc speed."""
    if theta > PI:
        theta -= 2*PI
    u, v = D(1), theta
    c, s = u, v
    for i in range(2, 100, 2):
        u *= -theta*theta/(i*(i-1))
        v *= -theta*theta/(i*(i+1))
        c += u
        s += v
        if max(abs(u), abs(v)) < D('1e-64'):
            break
    x, y, r, dr = D(1), D(0), D(0), D(0)
    for k, (a, b) in enumerate(harmonics):
        r += a*x-b*y
        dr -= k*(a*y+b*x)
        x, y = c*x-s*y, c*y+s*x
    return (r*c, -sign*r*s), (dr*s+r*c, sign*(dr*c-r*s))


def grid_rows(n, maps):
    """Use global T and T'' at stencil nodes. Derivative of the point mean is h² f''/24."""
    h, width = D(H), D(HALF)
    matrix = maps.reshape(4*n, n)

    @lru_cache(None)
    def at_node(node):
        y = node/width
        t, first, second = [D(1), y], [D(0), D(1)], [D(0), D(0)]
        for _ in range(2, n):
            second.append(4*first[-1]+2*y*second[-1]-second[-2])
            first.append(2*t[-1]+2*y*first[-1]-first[-2])
            t.append(2*y*t[-1]-t[-2])
        return np.array([t, [v*h*h/(24*width**2) for v in second]])

    def rows(offset, origin, shift):
        u = (origin+offset)/h-shift
        cell = u.to_integral_value(rounding=ROUND_FLOOR)
        basis = np.stack([at_node(h*(cell+shift+j)-origin) for j in NODES], axis=1)
        full = (np.array(weights(u-cell)) @ basis).reshape(4, n)
        powers = [D(1)]
        for _ in range(n-1):
            powers.append(powers[-1]*offset/width)
        constant = (matrix @ np.array(powers)).reshape(4, n)
        return np.vstack((full, constant, full-constant))

    return rows


def integrate(source, curve, arcs, phase, rows, order):
    """Integrate full, constant, x, z and mixed terms on the original split arcs."""
    center, shifts = tuple(map(decimal, source.center)), tuple(map(decimal, phase))
    points = [*map(decimal, arcs[:-1]), 2*PI]
    harmonics = [(decimal(c.real), decimal(c.imag)) for c in curve.c]
    fx, fz = np.vectorize(decimal, otypes=[object])(source.coefficients)
    rule = tuple(gauss(order))
    integral = np.full((12, 12), D(0))
    for a, b in zip(points[:-1], points[1:], strict=True):
        for t, w in rule:
            offset, (nx, nz) = path((a+b+t*(b-a))/2, harmonics, curve.sign)
            x, z = [rows(*args) for args in zip(offset, center, shifts, strict=True)]
            integral += ((x @ (nx*fx+nz*fz)) @ z.T)*(w*(b-a)/2)

    def term(i, j):
        v = integral[i:i+2, j+2:j+4]+integral[i+2:i+4, j:j+2]
        return v[0, 0], (v[0, 1]+v[1, 0])/2, v[1, 1]

    return np.array([term(0, 0), term(4, 4), term(8, 4), term(4, 8), term(8, 8)])


def compare(source, curve, phases, reference):
    """Return independent centers and two rule evaluations keyed by phase."""
    with localcontext() as ctx:
        ctx.prec = PRECISION
        cubic_identity()
        maps = center_maps(reference)
        exact = area_center(source, curve, maps)
        rows = grid_rows(maps.shape[1], np.vectorize(decimal, otypes=[object])(maps))
        results = {phase: [integrate(source, curve, arcs, phase, rows, order) for order in ORDERS]
                   for phase, arcs in phases.items()}
    return exact, results
