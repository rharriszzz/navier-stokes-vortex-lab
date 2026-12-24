"""Exact width and translation polynomials of the cubic reconstruction from square means."""
from fractions import Fraction as F
from functools import lru_cache
from math import comb, lcm

import numpy as np

from .ring_grid import gauss
from .ring_mixed import H, NODES, ORDER, add, derivative, multiply, upper
from .ring_radius import require, within
from .ring_reconstruct import corrected

REACH = F(5, 2)                         # half the local interval in grid spacings
LOCAL = H*float(REACH)                   # mm
DEGREE = 16                              # squared width ratio
CELL = ORDER+2                           # retain common degree, including zeros
DEPTH = 2


def powers():
    """Table [mode][power of λ][power of t], with λ = (w/h)^2."""
    result = [[[F(0)] for _ in range(DEGREE+1)] for _ in range(ORDER)]
    for j in NODES:
        weight = [F(1)]
        for a in NODES:
            if a != j:
                weight = multiply(weight, [F(-a, j-a), F(1, j-a)])
        inverse = [-v/24 for v in derivative(derivative(weight))]
        linear = [F(j)/REACH, -1/REACH]
        previous, term = [F(0)], [F(1)]
        for k, row in enumerate(result):
            # E[(j-t+s)^i] uses binom(i,2r)/(4^r (2r+1)) times λ^r.
            for r in range(k//2+1):
                moment = [term[i]*F(comb(i, 2*r), 4**r*(2*r+1)) for i in range(2*r, len(term))]
                row[r] = add(row[r], multiply(weight, moment))
                row[r+1] = add(row[r+1], multiply(inverse, moment))
            factor = [v*(2 if k else 1) for v in linear]
            previous, term = term, add(multiply(term, factor), [-v for v in previous])
            row[0] = add(row[0], [-F((1, 0, -1, 0)[k % 4])]) if j == NODES[-1] else row[0]
    return result


def control_net(row):
    """Exact Bernstein coefficients with a common integer denominator."""
    # Power-to-Bernstein conversion in each coordinate. Avoid rounding and
    # repeated fraction reductions during the two tensor contractions.
    denom = lcm(*(v.denominator*comb(DEGREE, r)*comb(CELL, i)
                  for r, poly in enumerate(row) for i, v in enumerate(poly)))
    values = []
    for r, poly in enumerate(row):
        scaled = [v.numerator*(denom//(v.denominator*comb(DEGREE, r)*comb(CELL, i)))
                  for i, v in enumerate(poly)]
        values.append([sum(comb(a, i)*v for i, v in enumerate(scaled) if i <= a)
                       for a in range(CELL+1)])
    return denom, [[sum(comb(q, r)*values[r][i] for r in range(q+1))
                    for i in range(CELL+1)] for q in range(DEGREE+1)]


def halves(values):
    """Midpoint de Casteljau subdivision. Both output denominators grow by 2^CELL."""
    left, right = [], []
    while values:
        shift = len(values)-1
        left.append(values[0] << shift)
        right.append(values[-1] << shift)
        values = [a+b for a, b in zip(values, values[1:])]
    return left, right[::-1]


def envelope(k, denominator, grid):
    require(all(row[0] == row[-1] for row in grid), 'periodic seam')
    jumps = max(abs(row[1]-row[0]-row[-1]+row[-2]) for row in grid)
    pieces = grid
    for _ in range(DEPTH):
        pieces = [half for p in pieces for half in halves(p)]
    d = denominator << (CELL*DEPTH)
    lo = F(min(map(min, pieces)), d)
    hi = F(max(map(max, pieces)), d)
    first = [[b-a for a, b in zip(p, p[1:])] for p in pieces]
    slope = max(max(map(abs, p)) for p in first)
    second = max(abs(b-a) for p in first for a, b in zip(p, p[1:]))
    mid = float((lo+hi)/2)
    return dict(mode=k, low=-upper(-lo), high=upper(hi), center=mid,
                radius=upper(max(F(mid)-lo, hi-F(mid))), amplitude=upper(max(-lo, hi)),
                slope=upper(F(slope*CELL*(2**DEPTH), d)),
                curvature=upper(F(second*CELL*(CELL-1)*4**DEPTH, d)),
                jump=upper(F(CELL*jumps, denominator)))


@lru_cache(1)
def catalogue():
    rows, exact, values = [], [], []
    for k, row in enumerate(powers()):
        denom, grid = control_net(row)
        bounds = envelope(k, denom, grid)
        if k < 4:
            require(all(not v for poly in row for v in poly), 'low modes')
        rows.append(bounds)
        for q, poly in enumerate(grid):
            exact.append(dict(mode=k, width_index=q, denominator=denom,
                              numerators=' '.join(str(x) for x in poly)))
        values.append([[x/denom for x in poly] for poly in grid])
    matrix = np.asarray(values)
    matrix.flags.writeable = False
    return rows, exact, matrix


def mode_data(n=ORDER):
    table = catalogue()[0][:n]
    return {key: np.array([r[key] for r in table]) for key in table[0] if key != 'mode'}


def basis(t, degree):
    t = np.asarray(t)
    k = np.arange(degree+1)
    return np.array([comb(degree, i) for i in range(degree+1)])*(t[..., None]**k)*(
        (1-t[..., None])**(degree-k))


def mode_values(t, rho, n=ORDER):
    require(0 <= rho <= 1., 'ratio')
    control = np.einsum('j,kji->ki', basis(rho**2, DEGREE), catalogue()[2][:n])
    return basis(t, CELL) @ control.T


def gauss_modes(t, rho, n=ORDER):
    """Independent direct integration of local T_k on the displaced stencil."""
    t = np.asarray(t)
    v, w = gauss((n+1)//2)
    points = (np.array(NODES)[None, :, None]-t[:, None, None]+v*(rho/2))/float(REACH)
    field = np.polynomial.chebyshev.chebvander(points, n-1)
    mean = np.einsum('ijsk,s->ijk', field, w/2)
    result = np.einsum('ij,ijk->ik', corrected(t, rho), mean)-np.resize([1, 0, -1, 0], n)
    within(result[:, :4], 1e-12, 'cubic modes')
    result[:, :4] = 0.
    return result
