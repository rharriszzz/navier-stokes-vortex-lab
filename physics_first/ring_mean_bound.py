"""Centered two-coordinate remainder for reconstruction from translated square averages."""
from dataclasses import dataclass

import numpy as np
from scipy.fft import dct

from .ring_average import HALF
from .ring_grid import TAU, quadrature
from .ring_mean_modes import LOCAL, gauss_modes, mode_data, mode_values
from .ring_mixed import H, abscissas, bandwidth, rim_data, upper
from .ring_reconstruct import norms
from .ring_radius import require

COUNT = 16384
PARTS = ('constant', 'x', 'z', 'mixed')


def translate(shift, n, independent):
    """Chebyshev coefficient translation from a 6.5 mm patch to a 2.5 mm patch."""
    if independent:
        argument = (shift[:, None]+LOCAL*abscissas(n))/HALF
        change = dct(np.polynomial.chebyshev.chebvander(argument, n-1), type=2, axis=1)/n
        change[:, 0] *= .5
        return change
    m = np.zeros((len(shift), n, n))
    m[:, 0, 0] = 1.
    m[:, 0, 1] = shift/HALF
    m[:, 1, 1] = LOCAL/HALF
    for k in range(1, n-1):
        old = m[:, :k+1, k]
        m[:, :k+1, k+1] = 2/HALF*shift[:, None]*old-m[:, :k+1, k-1]
        m[:, 1:k+2, k+1] += (LOCAL/HALF)*old
        m[:, :k, k+1] += (LOCAL/HALF)*old[:, 1:]
        m[:, 1, k+1] += (LOCAL/HALF)*old[:, 0]
    return m


@dataclass
class Expansion:
    rms: np.ndarray
    means: np.ndarray
    series: tuple
    degree: int


def coefficients(source, curve, theta, independent=False):
    xz, normal = rim_data(curve, theta)
    n = source.coefficients.shape[1]
    dx, dz = (xz-source.center).T
    x, z = (translate(shift, n, independent) for shift in (dx, dz))
    fx, fz = source.coefficients
    c = normal[:, 0, None, None]*fx+normal[:, 1, None, None]*fz
    return xz, x @ c @ z.transpose(0, 2, 1)


def geometry(source, curve, count):
    degree = bandwidth(curve, source.coefficients.shape[1])
    require(max(abs(curve.center-source.center))+curve.upper+LOCAL < HALF, 'stencil and square')
    require(count > 2*degree, 'normal bandwidth')
    return degree


def axes(c, center):
    b = center+np.resize([1., 0., -1., 0.], len(center))
    return c[:, 4:, :] @ b, b @ c[:, :, 4:]


def expand(source, curve, count=COUNT, independent=False, keep=False):
    """Exact angular means and RMS on the finite spectral support, plus optional one-axis series."""
    degree = geometry(source, curve, count)
    n = source.coefficients.shape[1]
    offset = .5 if independent else 0.
    theta = (np.arange(count)+offset)*(TAU/count)
    squared, signed = np.zeros((2, n-4, n-4))
    center = mode_data(n)['center']
    series = (np.empty((count, n-4)), np.empty((count, n-4))) if keep else ()
    for i in range(0, count, 256):
        s = slice(i, i+256)
        _, c = coefficients(source, curve, theta[s], independent)
        joint = c[:, 4:, 4:]
        squared += np.einsum('kij,kij->ij', joint, joint)
        signed += joint.sum(axis=0)
        if keep:
            series[0][s], series[1][s] = axes(c, center)
    return Expansion(np.sqrt(squared/count), signed/count, series, degree)


def terms(expansion):
    n = len(expansion.means)+4
    values = mode_data(n)
    def square(key):
        v = values[key][4:]
        return np.outer(v, v)
    rms = TAU*expansion.rms
    return dict(constant=-TAU*expansion.means*square('center'),
                zero=rms*square('amplitude'), mixed=rms*square('radius'))


def enclosure(source, curve, expansion):
    pieces = terms(expansion)
    length = upper(TAU*curve.speed_bounds()[0])
    # Apply the spatial remainder once to (tensor reconstruction - identity)
    # BEFORE splitting the polynomial error into its four centered pieces.
    charge = upper(length*(norms(1.)[0]**2+1)*source.remainder)
    return dict(length=length, velocity=source.remainder, remainder=charge,
                constant=pieces['constant'].sum(), zero_poly=pieces['zero'].sum(),
                mixed_poly=pieces['mixed'].sum(), zero=upper(pieces['zero'].sum()+charge),
                mixed=upper(pieces['mixed'].sum()+charge))


def densities(source, curve, theta, phase, rho, independent=False):
    """Four signed changes whose sum is the reconstruction error for the polynomial."""
    xz, c = coefficients(source, curve, theta, independent)
    n = c.shape[1]
    center = mode_data(n)['center']
    x, z = axes(c, center)
    t = (xz/H-phase) % 1.
    evaluate = gauss_modes if independent else mode_values
    a, b = [evaluate(s, rho, n)[:, 4:] for s in t.T]
    middle = center[4:]
    joint = c[:, 4:, 4:]
    constant = -(joint @ middle) @ middle
    mixed = np.einsum('ki,kij,kj->k', a-middle, joint, b-middle)
    return np.column_stack((constant, (x*a).sum(axis=1), (z*b).sum(axis=1), mixed))


def split(source, curve, cuts, phase, rho, order=12, independent=False):
    theta, weights = quadrature(cuts, order)
    total = np.zeros(4)
    for i in range(0, len(theta), 256):
        s = slice(i, i+256)
        total += weights[s] @ densities(source, curve, theta[s], phase, rho, independent)
    return total
