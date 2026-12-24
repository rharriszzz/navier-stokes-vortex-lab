"""Two-direction interactions for a known true square and a common assumed width."""
from dataclasses import dataclass
from fractions import Fraction as F

import numpy as np

from .ring_grid import TAU, quadrature
from .ring_mean_bound import COUNT, coefficients, geometry
from .ring_mixed import H, upper
from .ring_reconstruct import norms
from .ring_width_modes import combine, direct, mode_data, values

PARTS = ('constant', 'x', 'z', 'mixed')


def vectors(n, ratio_squared=F(1)):
    v = np.resize([1., 0., -1., 0.], n)
    d = mode_data(n, ratio_squared)['center']
    return v, d, v+d


@dataclass
class Moments:
    means: np.ndarray
    rms: np.ndarray
    degree: int


def moments(source, curve, count=COUNT, independent=False):
    """Compute angular means and RMS, retaining low modes for a wrong correction."""
    degree = geometry(source, curve, count)
    n = source.coefficients.shape[1]
    theta = (np.arange(count)+(.5 if independent else 0.))*(TAU/count)
    signed, square = np.zeros((2, n, n))
    for i in range(0, count, 256):
        _, c = coefficients(source, curve, theta[i:i+256], independent)
        signed += c.sum(axis=0)
        square += np.einsum('tij,tij->ij', c, c)
    return Moments(signed/count, np.sqrt(square/count), degree)


def terms(expansion, ratio_squared=F(1)):
    """Return three signed constants and two choices of interaction bound by mode pair."""
    n = len(expansion.means)
    data = mode_data(n, ratio_squared)
    v, d, _ = vectors(n, ratio_squared)

    def outer(x):
        return combine(np.einsum('ik,jl->ijkl', x, x))

    # Use the expanded difference to avoid cancellation of the ideal tensor.
    linear = np.einsum('ik,l->ikl', d, v)
    symmetric = linear+linear.transpose(0, 2, 1)
    delta = outer(d)+np.stack([symmetric[0], symmetric.mean(axis=0), symmetric[1]])
    return dict(constant=TAU*expansion.means*delta,
                uncentered=TAU*expansion.rms*outer(data['amplitude']),
                mixed=TAU*expansion.rms*outer(data['radius']))


def enclosure(source, curve, expansion, ratio_squared=F(1)):
    length = upper(TAU*curve.speed_bounds()[0])
    tail = upper(length*(norms(1.)[0]**2+1)*source.remainder)
    sums = {k: a.sum(axis=(1, 2)) for k, a in terms(expansion, ratio_squared).items()}
    return [dict(length=length, velocity=source.remainder, remainder=tail,
                 constant=sums['constant'][q], mixed_poly=sums['mixed'][q],
                 uncentered_poly=sums['uncentered'][q],
                 mixed=upper(sums['mixed'][q]+tail),
                 uncentered=upper(sums['uncentered'][q]+tail)) for q in range(3)]


def densities(source, curve, theta, phase, independent=False, ratio_squared=F(1)):
    """Return the four terms for every width control along the signed rim."""
    xz, c = coefficients(source, curve, theta, independent)
    n = c.shape[1]
    v, d, b = vectors(n, ratio_squared)
    evaluate = direct if independent else values
    mx, mz = [evaluate(t, n, ratio_squared)-d[:, None, :] for t in ((xz/H-phase) % 1.).T]
    center = np.broadcast_to(b[:, None, :], mx.shape)

    def pair(x, z):
        return np.einsum('itk,tkl,jtl->ijt', x, c, z, optimize=True)

    ideal = np.einsum('k,tkl,l->t', v, c, v)
    return np.stack([combine(part) for part in (pair(center, center)-ideal,
                      pair(mx, center), pair(center, mz), pair(mx, mz))], axis=2)


def split(source, curve, cuts, phase, order=12, independent=False, ratio_squared=F(1)):
    theta, weights = quadrature(cuts, order)
    total = np.zeros((3, len(PARTS)))
    for i in range(0, len(theta), 256):
        s = slice(i, i+256)
        flux = densities(source, curve, theta[s], phase, independent, ratio_squared)
        total += weights[s] @ flux
    return total
