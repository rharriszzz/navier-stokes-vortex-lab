"""R318. Cell power left after inviscid transport and pressure dilatation.

Uniform initial rho, shifted specific internal energy s and absolute p.
Positive flux goes right or up. Positive residual means false heating.
No step, EOS inversion or change to the R294 implementation.
"""
from fractions import Fraction as F
from itertools import product
from math import factorial
from typing import NamedTuple

import numpy as np

from . import flux_work, gradient_momentum_check as witness
from . import liquid_imex_2d as solver
from .disk_circulation import Edges
from .local_transfer_check import baseline, polynomial, shifted, step, target


class Budget(NamedTuple):
    total: np.ndarray
    kinetic: np.ndarray
    advected: np.ndarray
    compression: np.ndarray
    residual: np.ndarray


def incoming(flux, h):
    return -solver.divergence(*flux, h, h)


def share(values):
    """Give the cells on either side half of each face quantity."""
    return sum((a+np.roll(a, 1, axis=1-i))/2 for i, a in enumerate(values))


def power(field, dm, dr):
    face_dr = flux_work.face_means(dr)
    return share([u*m-u*u*r/2 for u, m, r in zip(field, dm, face_dr)])


def budget(field, h, rho, s, p, dr, kinetic, transport):
    """Direct calculation with unsplit total-energy flux on each cell face."""
    enthalpy = s+p/rho
    total = incoming([f+rho*u*enthalpy for f, u in zip(transport, field)], h)
    advected, compression = s*dr, p*incoming(field, h)
    return Budget(total, kinetic, advected, compression, total-kinetic-advected-compression)


def evaluate(field, terms, center=(0, 0)):
    """Evaluate a polynomial at all cells, including periodic seams.

    Input sites are in half spacings about center. Compact inputs must
    have sufficient padding. Fractions stay exact on object arrays.
    """
    dtype = field.x.dtype
    values = {}
    result = np.zeros_like(field.x)
    for key, coefficient in terms.items():
        if dtype != object:
            coefficient = dtype.type(coefficient.numerator)/coefficient.denominator
        term = coefficient
        for x, y in shifted(key, center):
            if (x+y) % 2 != 1:
                raise ValueError('velocity off face')
            if (x, y) not in values:
                values[x, y] = np.roll(field[y % 2], (-(y//2), -(x//2)), axis=(0, 1))
            term = term*values[x, y]
        result += term
    return result


def transports(field, rho, cuts):
    """R294 kinetic advection, R301 dual transfers and R317 addition."""
    specific = share([u*u/2 for u in field])
    original = Edges(*(rho*u*k for u, k in zip(field, flux_work.face_means(specific))))
    base, added = [], []
    for j, v in enumerate(field):
        dual = [mass*u*solver.next_cell(u, 1-j)/2
                for mass, u in zip(flux_work.face_means(rho*v), field)]
        base.append(share(dual))
        added.append(rho*evaluate(field, cuts[('kx', 'ky')[j]], step((0, 0), j)))
    return original, Edges(*base), Edges(*added)


def powers(field, rho, h, terms):
    """Cell mass derivative and the two kinetic rates from face momenta."""
    state = flux_work.rates(field, rho, h)
    q = witness.correction(field, terms)
    corrected = state.momentum + Edges(*(rho*a/h for a in q))
    return state.density, power(field, state.momentum, state.density), power(
        field, corrected, state.density)


# Exact cell polynomials below use positive and negative sides of a single
# central cell. Divide the common rho/h out of all cubic rates.
SIDES = tuple(product(range(2), (-1, 1)))


def original_rate():
    """A face transports the mean of the two adjoining specific energies."""
    products = []
    for j, sign in SIDES:
        face = step((0, 0), j, sign)
        for center in ((0, 0), step(face, j, sign)):
            for i, side in SIDES:
                r = step(center, i, side)
                products.append(((face, r, r), F(-sign, 8)))
    return polynomial(products)


def stored_rate(terms):
    """Differentiate m²/(2r) on each of the four faces, then share."""
    products = []
    for i, side in SIDES:
        face = step((0, 0), i, side)
        dm, dr = target(terms, i, face, full=True)
        products.extend(((*pair, face), c/2) for pair, c in dm)
        products.extend(((face, face, site), -c/4) for site, c in dr)
    return polynomial(products)


def cut_rate(cuts):
    """Expand the four signed R301 cuts with optional R317 contributions."""
    products = []
    for j, side in SIDES:
        name = ('kx', 'ky')[j]
        face = step((0, 0), j, side)
        for key, c in (*baseline(name), *cuts.get(name, {}).items()):
            products.append((shifted(key, face), -side*c))
    return polynomial(products)


def difference(first, second):
    return polynomial([*first.items(), *((k, -c) for k, c in second.items())])


def residuals(terms, cuts):
    """Check the matched flux and return the original residual and counts."""
    kinetic = stored_rate(terms)
    original = original_rate()
    raw = difference(original, kinetic)
    matched = difference(cut_rate(cuts), kinetic)
    if matched:
        raise ValueError('incompatible kinetic divergence')
    counts = dict(original=len(original), stored=len(kinetic),
                  residual=len(raw), matched=len(matched))
    return raw, counts


def leading(coefficients):
    """Taylor products of derivatives at the cell center through h³.

    Inversion removes even degrees. Degree one must vanish for arbitrary
    smooth staggered components before replacing face means by point values
    in the third-degree term. A key holds three (component, dx, dy) triples.
    """
    for key, c in coefficients.items():
        opposite = tuple(sorted((-x, -y) for x, y in key))
        if coefficients.get(opposite) != -c:
            raise ValueError('even moment')
    orders = [(a, n-a) for n in range(4) for a in range(n+1)]
    groups = {1: [], 3: []}
    for powers in product(orders, repeat=3):
        degree = sum(a+b for a, b in powers)
        if degree in groups:
            groups[degree].append(powers)

    def expand(degree):
        for key, c in coefficients.items():
            for powers in groups[degree]:
                factor, samples = c, []
                for (x, y), (a, b) in zip(key, powers):
                    factor *= F(x**a*y**b, 2**(a+b)*factorial(a)*factorial(b))
                    if not factor:
                        break
                    samples.append((y % 2, a, b))
                if factor:
                    yield samples, factor

    if polynomial(expand(1)):
        raise ValueError('nonzero first moment')
    return polynomial(expand(3))
