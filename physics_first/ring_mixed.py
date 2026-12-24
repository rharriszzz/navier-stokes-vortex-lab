"""Uniform bounds for mixed cubic interpolation errors on a known trigonometric rim.

Use mm, mm/s and radians. Polynomial identities are exact. Estimates of the field
coefficients and their RMS norms use floating point with separate checks.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from math import comb, factorial, gamma, inf, nextafter, pi

import numpy as np
from scipy.fft import dct, dctn

from .ring_cubic import weights
from .ring_grid import TAU, planar_velocity
from .ring_radius import require, within
from .ring_strain import RADIUS

WIDTH = 3.                 # Half width of the spatial polynomial patch, mm.
LOCAL = 1.                 # Furthest sample in either coordinate, 2h, mm.
H = LOCAL/2
ORDER = 32
FLOOR = 2.e-5              # mm²/s per measured net.
NODES = (-1, 0, 1, 2)


def add(*polys):
    terms = [F(0)]*max(map(len, polys))
    for poly in polys:
        for k, value in enumerate(poly):
            terms[k] += value
    while len(terms) > 1 and not terms[-1]:
        terms.pop()
    return terms


def multiply(a, b):
    out = [F(0)]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


def exact_modes(n):
    """Power coefficients of each cubic error on T_k((node-t)/2)."""
    result = [[F(0)] for _ in range(n)]
    for j in NODES:
        weight = [F(1)]
        for other in NODES:
            if other != j:
                weight = multiply(weight, [F(-other, j-other), F(1, j-other)])
        previous, current = [F(0)], [F(1)]
        for k in range(n):
            result[k] = add(result[k], multiply(weight, current))
            factor = [F(j), F(-1)] if k else [F(j, 2), F(-1, 2)]
            previous, current = current, add(multiply(factor, current), [-v for v in previous])
    return [add(p, [-F((1, 0, -1, 0)[k % 4])]) for k, p in enumerate(result)]


def bernstein(power):
    degree = len(power)-1
    return [sum(F(comb(i, k), comb(degree, k))*power[k] for k in range(i+1))
            for i in range(degree+1)]


def subdivide(coeffs):
    """Restrict a Bernstein polynomial to the two halves of its interval exactly."""
    left, right = [], []
    row = coeffs
    while row:
        left.append(row[0])
        right.append(row[-1])
        row = [(a+b)/2 for a, b in zip(row, row[1:])]
    return left, right[::-1]


def hull(poly, depth=3):
    parts = [bernstein(poly)]
    for _ in range(depth):
        parts = [half for p in parts for half in subdivide(p)]
    return min(map(min, parts)), max(map(max, parts))


def derivative(poly):
    return [i*v for i, v in enumerate(poly) if i] or [F(0)]


def upper(x):
    return nextafter(float(x), inf) if x else 0.


@lru_cache(None)
def modes(n=ORDER):
    require(5 <= n <= ORDER, 'polynomial order')
    polynomials = exact_modes(n)
    require(all(p == [0] for p in polynomials[:4]), 'cubic reproduction')
    fourth = [F(0), F(-1), F(1, 2), F(1), F(-1, 2)]
    require(polynomials[4] == fourth, 'fourth order error')
    rows = []
    for k, poly in enumerate(polynomials):
        require(poly[0] == sum(poly) == 0, 'nonzero node error')
        lo, hi = hull(poly)
        # The weight l1 norm is at most 5/4 and T_k lies in [-1,1].
        center = F((1, 0, -1, 0)[k % 4])
        lo, hi = max(lo, -F(5, 4)-center), min(hi, F(5, 4)-center)
        first = derivative(poly)
        rows.append(dict(mode=k, low=-upper(-lo), high=upper(hi),
                         amplitude=upper(max(-lo, hi)), span=upper(hi-lo),
                         slope=upper(max(map(abs, hull(first)))),
                         curvature=upper(max(map(abs, hull(derivative(first))))),
                         jump=upper(abs(first[0]-sum(first)))))
    return rows


def mode_values(t, n):
    """Direct samples of m_k(t) from shifted cubic weights, without power coefficients."""
    t = np.asarray(t)
    nodes = (np.array(NODES)-t[:, None])/2
    values = np.polynomial.chebyshev.chebvander(nodes, n-1)
    zero = np.resize([1., 0., -1., 0.], n)
    result = np.einsum('ij,ijk->ik', weights(t), values)-zero
    within(result[:, :4], 2e-14, 'low mode error')
    result[:, :4] = 0.
    return result


def velocity_remainder(n, case, width=WIDTH):
    """Uniform vector error from interpolating Gaussian-smoothed line velocities."""
    strength = case.gamma*1e6
    length = 4*pi*RADIUS*1000
    core = case.core*1000
    derivative_bound = (strength*length/(4*pi*pi*(n+1))*(2/core)**(n+2)*gamma((n+2)/2))
    one = derivative_bound*(2*(width/2)**n)/factorial(n)
    # First coordinate interpolation operator norm <= 1+2(n-1).
    return upper(2*n*one*(1+1e-13))


def abscissas(n):
    return np.cos((np.arange(n)+.5)*(pi/n))


def local_matrix(shift, n):
    """Translate global T_i into local T_k by multiplying the recurrence by the argument."""
    m = np.zeros((len(shift), n, n))
    m[:, 0, 0] = 1
    m[:, 0, 1] = shift/WIDTH
    m[:, 1, 1] = LOCAL/WIDTH
    for j in range(1, n-1):
        prev = m[:, :j+1, j]
        m[:, :j+1, j+1] = 2/WIDTH*shift[:, None]*prev-m[:, :j+1, j-1]
        m[:, 1:j+2, j+1] += LOCAL/WIDTH*prev
        m[:, :j, j+1] += LOCAL/WIDTH*prev[:, 1:]
        m[:, 1, j+1] += LOCAL/WIDTH*prev[:, 0]
    return m


def local_dct(shift, n):
    """Independent coordinate change by evaluating and projecting at local roots."""
    x = (shift[:, None]+LOCAL*abscissas(n))/WIDTH
    m = dct(np.polynomial.chebyshev.chebvander(x, n-1), type=2, axis=1)/n
    m[:, 0] *= .5
    return m


@dataclass(frozen=True)
class Patch:
    center: np.ndarray
    coefficients: np.ndarray
    remainder: float

    @classmethod
    def sample(cls, center, n, velocity, remainder=0.):
        grid = WIDTH*abscissas(n)
        xz = center+np.stack(np.meshgrid(grid, grid, indexing='ij'), axis=-1).reshape(-1, 2)
        samples = velocity(xz).reshape(n, n, 2)
        c = dctn(samples, type=2, axes=(0, 1))/n**2
        c[0, :] *= .5
        c[:, 0] *= .5
        return cls(np.asarray(center), np.ascontiguousarray(c.transpose(2, 0, 1)), remainder)

    @classmethod
    def release(cls, center, n, lab):
        return cls.sample(center, n, lambda xz: planar_velocity(lab, xz),
                          velocity_remainder(n, lab.release))

    @property
    def n(self):
        return self.coefficients.shape[1]

    def evaluate(self, xz):
        p = (xz-self.center)/WIDTH
        require(np.max(abs(p)) <= 1., 'outside patch')
        x, z = (np.polynomial.chebyshev.chebvander(a, self.n-1) for a in p.T)
        return np.column_stack([np.sum((x @ c)*z, axis=1) for c in self.coefficients])

    def local(self, xz, normal, independent=False):
        shift = xz-self.center
        require(abs(shift).max()+LOCAL < WIDTH, 'node coverage')
        matrix = local_dct if independent else local_matrix
        x, z = (matrix(axis, self.n) for axis in shift.T)
        fx, fz = self.coefficients
        c = normal[:, 0, None, None]*fx+normal[:, 1, None, None]*fz
        return x @ c @ z.transpose(0, 2, 1)


def rim_data(curve, theta):
    xz, tangent = curve.path(theta)
    normal = tangent[:, ::-1]*[-curve.sign, curve.sign]
    return xz, normal


def bandwidth(curve, n):
    """Maximum mode of velocity times a Cartesian line element."""
    return (2*(n-1)+1)*(len(curve.c))


def rms_table(patch, curve, count, independent=False):
    """RMS of each angular coefficient by exact-bandwidth periodic summation."""
    require(count > 2*bandwidth(curve, patch.n), 'unresolved squared polynomial')
    require(max(abs(curve.center-patch.center))+curve.upper+LOCAL < WIDTH, 'rim coverage')
    samples = (np.arange(count)+(.5 if independent else 0.))*TAU/count
    total = np.zeros((patch.n, patch.n))
    for i in range(0, count, 256):
        xz, normal = rim_data(curve, samples[i:i+256])
        c = patch.local(xz, normal, independent)
        total += np.einsum('kij,kij->ij', c, c)
    return np.sqrt(total/count)


def limits(patch, curve, rms):
    rows = modes()[:patch.n]
    length = TAU*curve.speed_bounds()[0]
    row = dict(max_length_mm=length, velocity_remainder=patch.remainder)
    for key, name, norm in (('amplitude', 'mixed', (9/4)**2), ('span', 'interaction', (5/2)**2)):
        strength = np.array([r[key] for r in rows])
        pieces = TAU*rms*np.outer(strength, strength)
        tail = length*norm*patch.remainder
        row.update({name+'_44': pieces[4, 4], name+'_poly': pieces.sum(),
                    name+'_tail': tail, name: upper(pieces.sum()+tail)})
    return row


def signed_density(patch, curve, theta, phase, independent=False):
    """Mixed term only. A shift of either phase by an integer has no effect."""
    xz, normal = rim_data(curve, theta)
    c = patch.local(xz, normal, independent)
    x, z = (xz/H-phase).T % 1.
    a = mode_values(x, patch.n)[:, 4:]
    b = mode_values(z, patch.n)[:, 4:]
    return np.einsum('ki,kij,kj->k', a, c[:, 4:, 4:], b)


def coordinate_axis(center, phase):
    lo, hi = (int(np.floor((center+d)/H-phase)) for d in (-WIDTH, WIDTH))
    return H*(np.arange(lo, hi+2)+phase)
