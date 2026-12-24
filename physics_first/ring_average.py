"""Uniform square averages on a plane, with independent boundary and area integrals.

The Gaussian line velocity and the polynomial patches use mm and seconds. A
window is specified by its full width. These operations do not move the rim.
"""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from numpy.polynomial import chebyshev as cheb
from scipy.fft import dct, dctn

from .ring_grid import PITCHES, SHIFT, TAU, gauss, planar_velocity
from .ring_mixed import (ORDER, WIDTH, Patch, abscissas, bandwidth, rim_data, upper,
                         velocity_remainder)
from .ring_radius import require
from .ring_strain import dot

WINDOWS = (0., *PITCHES)
HALF = WIDTH+max(WINDOWS)/2
ANGLES = 16384


def square_rule(points, width, order, velocity):
    """Direct normalized tensor Gauss rule in physical coordinates."""
    require(width >= 0 and order > 0, 'invalid square')
    if width == 0:
        return velocity(points)
    t, w = gauss(order)
    offsets = width/2*np.stack(np.meshgrid(t, t, indexing='ij'), axis=-1).reshape(-1, 2)
    weights = (np.outer(w, w)/4).ravel()
    xz = points[:, None, :]+offsets
    values = velocity(xz.reshape(-1, 2)).reshape(len(points), len(weights), 2)
    return np.einsum('k,nkc->nc', weights, values)


@lru_cache(64)
def averaging_matrix(n, width, primitive=False):
    """Map T_i(x/HALF) to the averaged polynomial in T_j(x/WIDTH)."""
    require(n >= 3 and 0 <= width <= 2*(HALF-WIDTH), 'window coverage')
    x = (WIDTH/HALF)*abscissas(n)
    radius = width/(2*HALF)
    if not width:
        values = cheb.chebvander(x, n-1)
    elif primitive:
        integral = cheb.chebint(np.eye(n), axis=0)
        difference = cheb.chebvander(x+radius, n)-cheb.chebvander(x-radius, n)
        values = (difference @ integral)/(2*radius)
    else:
        t, w = gauss((n+1)//2)
        modes = cheb.chebvander(x[:, None]+radius*t, n-1)
        values = np.einsum('b,abi->ai', w/2, modes)
    change = dct(values, type=2, axis=0)/n
    change[0] *= .5
    # Averaging cannot increase degree or change parity.
    j, i = np.indices((n, n))
    change[(j > i) | ((i-j) % 2 != 0)] = 0.
    change.flags.writeable = False
    return change


@dataclass(frozen=True)
class SquareSource:
    center: np.ndarray
    coefficients: np.ndarray
    remainder: float

    @classmethod
    def sample(cls, center, n, velocity, remainder=0.):
        x = HALF*abscissas(n)
        grid = np.stack(np.meshgrid(x, x, indexing='ij'), axis=-1)
        samples = velocity(center+grid.reshape(-1, 2)).reshape(n, n, 2)
        c = dctn(samples, type=2, axes=(0, 1))/n**2
        c[0, :] *= .5
        c[:, 0] *= .5
        return cls(np.asarray(center), np.ascontiguousarray(c.transpose(2, 0, 1)), remainder)

    @classmethod
    def release(cls, center, n, lab):
        return cls.sample(center, n, lambda x: planar_velocity(lab, x),
                          velocity_remainder(n, lab.release, HALF))

    def average(self, width, primitive=False):
        a = averaging_matrix(self.coefficients.shape[1], width, primitive)
        return Patch(self.center, a @ self.coefficients @ a.T, self.remainder)


def derivative(coefficients, axis, order=1):
    values = cheb.chebder(coefficients, order, scl=1/WIDTH, axis=axis)
    result = np.zeros_like(coefficients)
    result[tuple(slice(0, n) for n in values.shape)] = values
    return result


def leading(patch, width):
    """w² Δ_xz/24 of the represented velocity, not a derivative error estimate."""
    require(0 <= width <= max(WINDOWS), 'leading width')
    c = patch.coefficients
    terms = derivative(c, 1, 2)+derivative(c, 2, 2)
    return Patch(patch.center, terms*(width**2/24), 0.)


def interior_field(patch, sign):
    require(sign in (-1, 1), 'normal')
    dx, dz = (derivative(patch.coefficients, k) for k in (1, 2))
    return Patch(patch.center, np.stack((dx[0]+dz[1], sign*(dz[0]-dx[1]))), 0.)


def line(curve, patch, count=ANGLES, shifted=False):
    """Return flux and oriented circulation on the represented rim."""
    degree = bandwidth(curve, patch.n)
    require(count > degree, 'line bandwidth')
    require(max(abs(curve.center-patch.center))+curve.upper < WIDTH, 'rim coverage')
    theta = (np.arange(count)+(.5 if shifted else 0.))*(TAU/count)
    xz, normal = rim_data(curve, theta)
    tangent = curve.sign*normal[:, ::-1]*[1., -1.]
    velocity = patch.evaluate(xz)
    def integrals(u):
        return TAU*np.array([np.mean(dot(u, v)) for v in (normal, tangent)])
    values = integrals(velocity)
    drift = abs(integrals(velocity+SHIFT)-values)
    remainder = upper(TAU*curve.speed_bounds()[0]*patch.remainder)
    return dict(net=values[0], circulation=values[1], drift_net=drift[0],
                drift_circulation=drift[1], angles=count, degree=degree, order=patch.n,
                velocity_remainder=patch.remainder, integral_remainder=remainder)


def area(curve, patch, count=ANGLES//2):
    """Integrate planar divergence and signed curl over interior rays by polynomial exactness."""
    require(count > bandwidth(curve, patch.n), 'area bandwidth')
    field = interior_field(patch, curve.sign)
    t, w = gauss(patch.n)
    t = (1.+t)/2
    w = w*t/2
    theta = (np.arange(count)+.375)*(TAU/count)
    rims = curve.path(theta)[0]-curve.center
    result = np.zeros(2)
    for start in range(0, count, 128):
        r = rims[start:start+128]
        positions = curve.center+t[None, :, None]*r[:, None, :]
        terms = field.evaluate(positions.reshape(-1, 2)).reshape(len(r), len(t), 2)
        result += np.einsum('i,j,ijc->c', dot(r, r), w, terms)
    return result*(TAU/count)


def release_patches(outline, source):
    fields = {(n, ORDER): SquareSource.release(outline.center, ORDER, lab)
              for n, lab in outline.labs.items()}
    for n in (24, 28):
        fields[source, n] = SquareSource.release(outline.center, n, outline.labs[source])
    return fields
