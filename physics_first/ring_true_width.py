"""Differentiate the represented square mean while keeping the assumed width fixed."""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from math import comb

import numpy as np
from numpy.polynomial import chebyshev as cheb

from .ring_grid import TAU, gauss, quadrature
from .ring_mean_bound import coefficients
from .ring_mean_modes import CELL, DEGREE, REACH, basis, control_net, envelope
from .ring_mixed import H, NODES, ORDER, add, multiply
from .ring_radius import require
from .ring_reconstruct import monomial_inverse
from .ring_width_modes import combine, weight_polynomials

RATE = 2*DEGREE-1


def powers(endpoint):
    """Power net [mode][true squared ratio][cell position]. Include the ideal value."""
    require(endpoint in (0, 1), 'assumed endpoint')
    net = [[[F(0)] for _ in range(DEGREE+1)] for k in range(ORDER)]
    for j in NODES:
        weight = weight_polynomials(j)[endpoint]
        linear = [F(j)/REACH, -1/REACH]
        previous, term = [F(0)], [F(1)]
        for k, row in enumerate(net):
            for r in range(k//2+1):
                a = [v*F(comb(i, 2*r), 4**r*(2*r+1)) for i, v in enumerate(term) if i >= 2*r]
                row[r] = add(row[r], multiply(weight, a))
            twice = [v*(2 if k else 1) for v in linear]
            previous, term = term, add(multiply(term, twice), [-v for v in previous])
    for k, row in enumerate(net[:4]):
        reference = [[F((1, 0, -1, 0)[k])]]+[[F(0)]]*DEGREE
        if k == 2:
            reference[0] = [F(-1)-F(2, 75)*endpoint]
            reference[1] = [F(2, 75)]
        require(row == reference, 'cubic identity')
    return net


@dataclass(frozen=True)
class Cells:
    raw: np.ndarray
    centers: np.ndarray
    radii: np.ndarray


@lru_cache(1)
def catalogue():
    """Exact differences before conversion. Hulls apply separately on each row."""
    arrays = {}
    for name, d in [('value', DEGREE), ('rate', DEGREE-1)]:
        shape = (2, d+1, ORDER)
        arrays[name] = Cells(np.empty((*shape, CELL+1)), np.empty(shape), np.empty(shape))
    bounds, exact = [], []
    for endpoint in (0, 1):
        for k, row in enumerate(powers(endpoint)):
            denom, cells = control_net(row)
            diff = [[DEGREE*(b-a) for a, b in zip(u, v, strict=True)]
                    for u, v in zip(cells[:-1], cells[1:], strict=True)]
            for name, rows in [('value', cells), ('rate', diff)]:
                for t, nums in enumerate(rows):
                    i = (endpoint, t, k)
                    meta = dict(endpoint=endpoint, true_index=t)
                    hull = envelope(k, denom, [nums])
                    arrays[name].raw[i] = [x/denom for x in nums]
                    arrays[name].centers[i] = hull['center']
                    arrays[name].radii[i] = hull['radius']
                    bounds.append(dict(kind=name, **meta, **hull))
                    if name == 'value':
                        exact.append(dict(**meta, mode=k, denominator=denom,
                                          numerators=' '.join(str(x) for x in nums)))
    for obj in arrays.values():
        obj.raw.flags.writeable = obj.centers.flags.writeable = obj.radii.flags.writeable = False
    return arrays['value'], arrays['rate'], bounds, exact


def evaluate(t, lam, n=ORDER):
    """All assumed-width endpoints, for the supplied true squared ratio."""
    require(0 <= lam <= 1 and 4 <= n <= ORDER, 'evaluation domain')
    t = np.asarray(t)
    require(t.ndim == 1 and np.all((0 <= t) & (t <= 1)), 'cell positions')
    v = basis(t, CELL)
    def apply(obj, degree):
        control = np.einsum('i,bikt->bkt', basis(lam, degree), obj.raw[:, :, :n])
        return v @ control.transpose(0, 2, 1)
    a, d = catalogue()[:2]
    return np.stack([apply(a, DEGREE), apply(d, DEGREE-1)])


def direct(t, lam, n=ORDER):
    """Independent derivative from the weighted second derivative inside the mean."""
    require(0 <= lam <= 1 and 4 <= n <= ORDER, 'direct domain')
    t = np.asarray(t)
    nodes, weights = gauss((n+1)//2)
    reach = float(REACH)
    points = (np.array(NODES)[None, :, None]-t[:, None, None]
              +nodes*(np.sqrt(lam)/2))/reach
    # Each column contains one polynomial in the Chebyshev basis.
    expansion = cheb.chebvander(points, n-1)
    second = cheb.chebder(np.eye(n), m=2, axis=0)
    value = np.einsum('ijsk,s->ijk', expansion, weights/2)
    derivative = np.einsum('ijsk,s->ijk', expansion[..., :-2],
                            weights*(1-nodes**2)/(32*reach**2)) @ second
    v = np.polynomial.polynomial.polyvander(t, 3)
    w = np.stack([v @ monomial_inverse(b) for b in (0., 1.)])
    return np.einsum('bij,cijk->cbik', w, np.stack([value, derivative]))


@lru_cache(1)
def product_matrix():
    """Weights for degree 15 times degree 16 on the shared true squared width."""
    matrix = np.zeros((RATE+1, DEGREE, DEGREE+1))
    rows = []
    counts = [0]*(RATE+1)
    for j in range(DEGREE):
        for k in range(DEGREE+1):
            u = j+k
            numerator = comb(DEGREE-1, j)*comb(DEGREE, k)
            denominator = comb(RATE, u)
            matrix[u, j, k] = numerator/denominator
            rows.append(dict(index=u, derivative=j, value=k, numerator=numerator,
                             denominator=denominator))
            counts[u] += numerator
    require(counts == [comb(RATE, i) for i in range(RATE+1)], 'width product weights')
    matrix.flags.writeable = False
    return matrix, rows


def control_fields(data):
    """Signed center integral and a symmetric residual bound for each common control."""
    n = len(data.means)
    a, d = catalogue()[:2]
    va, ra = a.centers[:, :, :n], a.radii[:, :, :n]
    vd, rd = d.centers[:, :, :n], d.radii[:, :, :n]
    def contract(x, matrix, z):
        # Derivative hits each axis. Symmetrize the matrix on center terms only.
        # For variations use RMS(C) + RMS(C)^T, summing both unsigned bounds.
        product = np.einsum('axk,kl,bzl->abxz', x, matrix+matrix.T, z, optimize=True)
        return TAU*np.einsum('qxz,ixz->iq', product_matrix()[0], combine(product))
    central = contract(vd, data.means, va)
    dterm = contract(rd, data.rms, abs(va))
    aterm = contract(abs(vd), data.rms, ra)
    mixed = contract(rd, data.rms, ra)
    radius = np.nextafter(dterm+aterm+mixed, np.inf)
    lo = np.nextafter(central-radius, -np.inf)
    hi = np.nextafter(central+radius, np.inf)
    return dict(center=central, derivative=dterm, value=aterm, product=mixed,
                radius=radius, lower=lo, upper=hi)


def split(source, curve, cuts, phase, lam, order=12, independent=False):
    """Direct value and derivative at all three common assumed-width controls."""
    theta, w = quadrature(cuts, order)
    values = np.zeros((2, 3))
    n = source.coefficients.shape[1]
    for i in range(0, len(theta), 128):
        s = slice(i, i+128)
        xz, c = coefficients(source, curve, theta[s], independent)
        function = direct if independent else evaluate
        (x, dx), (z, dz) = [function(t, lam, n) for t in ((xz/H-phase) % 1.).T]
        def pair(left, right):
            return combine(np.einsum('itk,tkl,jtl,t->ij', left, c, right, w[s], optimize=True))
        values[0] += pair(x, z)
        values[1] += pair(dx, z)+pair(x, dz)
    return values


def integrate_rate(source, curve, cuts, phase):
    """Integrate in λ by a Gauss rule exact through degree 31."""
    u, w = gauss(DEGREE)
    values = np.stack([split(source, curve, cuts, phase, (1+x)/2)[1] for x in u])
    return (w/2) @ values
