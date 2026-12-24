"""Endpoint kernels for a fixed true square and a variable width correction."""
from fractions import Fraction as F
from functools import lru_cache
from math import comb, lcm

import numpy as np

from .ring_grid import gauss
from .ring_mean_modes import CELL, REACH, basis, envelope
from .ring_mixed import NODES, ORDER, add, derivative, multiply
from .ring_radius import require, within
from .ring_reconstruct import monomial_inverse

# Common squared assumed width on both axes. The middle control has both orders.
PAIRS = (((0, 0),), ((0, 1), (1, 0)), ((1, 1),))


def weight_polynomials(j):
    """Power coefficients in t for the point and full-cell inverse weights."""
    point = [F(1)]
    for i in NODES:
        if i != j:
            point = multiply(point, [F(-i, j-i), F(1, j-i)])
    return point, add(point, [-v/24 for v in derivative(derivative(point))])


def average(poly, ratio_squared):
    """Average p(t−s) in s, with s uniform on the true window in cell units."""
    require(isinstance(ratio_squared, F) and 0 <= ratio_squared <= 1, 'true squared width')
    out = [F(0)]*len(poly)
    for r in range((len(poly)+1)//2):
        moment = (ratio_squared/4)**r/(2*r+1)
        for i in range(2*r, len(poly)):
            out[i-2*r] += poly[i]*comb(i, 2*r)*moment
    return out


def powers(ratio_squared=F(1)):
    """Two exact endpoint polynomials per local Chebyshev mode, in cell units."""
    out = [[[F(0)] for _ in range(ORDER)] for _ in range(2)]
    for j in NODES:
        weights = weight_polynomials(j)
        linear = [F(j)/REACH, -1/REACH]
        previous, term = [F(0)], [F(1)]
        for k in range(ORDER):
            mean = average(term, ratio_squared)
            for b, p in enumerate(weights):
                out[b][k] = add(out[b][k], multiply(p, mean))
            twice = [x*(2 if k else 1) for x in linear]
            previous, term = term, add(multiply(term, twice), [-x for x in previous])
    for b, table in enumerate(out):
        for k, row in enumerate(table):
            table[k] = add(row, [-F((1, 0, -1, 0)[k % 4])])
        require(table[:4] == [[F(0)], [F(0)], [(ratio_squared-b)*F(2, 75)], [F(0)]],
                'constant, linear, quadratic or cubic mode')
    return out


def exact_row(poly):
    """Use the common cell degree even for modes that reduce to constants."""
    require(1 <= len(poly) <= CELL+1, 'cell degree')
    d = lcm(*(v.denominator*comb(CELL, i) for i, v in enumerate(poly)))
    a = [v.numerator*(d//(v.denominator*comb(CELL, i))) for i, v in enumerate(poly)]
    return d, [sum(comb(s, i)*v for i, v in enumerate(a) if i <= s) for s in range(CELL+1)]


@lru_cache(4)
def catalogue(ratio_squared=F(1)):
    limits, exact, table = [], [], np.empty((2, ORDER, CELL+1))
    for b, polynomials in enumerate(powers(ratio_squared)):
        for k, poly in enumerate(polynomials):
            d, nums = exact_row(poly)
            limits.append(dict(endpoint=b, **envelope(k, d, [nums])))
            exact.append(dict(endpoint=b, mode=k, denominator=d,
                              numerators=' '.join(str(x) for x in nums)))
            table[b, k] = [x/d for x in nums]
    table.flags.writeable = False
    return limits, exact, table


@lru_cache(16)
def mode_data(n=ORDER, ratio_squared=F(1)):
    require(4 <= n <= ORDER, 'number of modes')
    rows = catalogue(ratio_squared)[0]
    data = {key: np.array([r[key] for r in rows]).reshape(2, ORDER)[:, :n]
            for key in rows[0] if key not in ('mode', 'endpoint')}
    for x in data.values():
        x.flags.writeable = False
    return data


def values(t, n=ORDER, ratio_squared=F(1)):
    return basis(t, CELL) @ catalogue(ratio_squared)[2][:, :n].transpose(0, 2, 1)


def direct(t, n=ORDER, ratio_squared=F(1)):
    """Physical Gauss means and two independent inversions of monomial moments."""
    t = np.asarray(t)
    x, w = gauss((n+1)//2)
    reach = float(REACH)
    nodes = np.asarray(NODES)[None, :, None]-t[:, None, None]
    positions = (nodes+x*(np.sqrt(float(ratio_squared))/2))/reach
    modes = np.polynomial.chebyshev.chebvander(positions, n-1)
    averages = np.einsum('tjsk,s->tjk', modes, w/2)
    v = np.polynomial.polynomial.polyvander(t, 3)
    weights = np.stack([v @ monomial_inverse(b) for b in (0., 1.)])
    result = np.einsum('btj,tjk->btk', weights, averages)-np.resize([1., 0., -1., 0.], n)
    within(result[:, :, (0, 1, 3)], 1e-12, 'low mode means')
    return result


def combine(endpoints):
    """Convert four ordered endpoint combinations to the three common controls."""
    return np.stack([sum(endpoints[i, j] for i, j in pairs)/len(pairs) for pairs in PAIRS])
