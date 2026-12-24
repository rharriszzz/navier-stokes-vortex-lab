"""Phase responses for fixed square means and independent correction endpoints."""
from fractions import Fraction as F
from functools import lru_cache
from math import fsum

import numpy as np
from scipy.fft import irfft, rfft

from .ring_grid import TAU
from .ring_mean_bound import coefficients, geometry
from .ring_mixed import H, upper
from .ring_offsets import ANGLES, PHASES, SPECTRAL, Spectrum, assign, periodic_samples
from .ring_radius import require, within
from .ring_width_bound import vectors
from .ring_width_modes import PAIRS, combine, mode_data, values

CHARGES = ('trapezoid', 'assignment', 'between')


def spectra(source, curve, independent=False, ratio_squared=F(1)):
    """For each axis project C on each of the opposite endpoint center vectors."""
    count = SPECTRAL*(2 if independent else 1)
    degree = geometry(source, curve, count)
    radial = len(curve.c)
    n = source.coefficients.shape[1]
    b = vectors(n, ratio_squared)[2]
    theta = (np.arange(count)+(.5 if independent else 0.))*(TAU/count)
    pos = np.empty((count, 2))
    # Store [direction, theta, opposite endpoint, mode]. Include modes 2 and 3.
    series = np.empty((2, count, 2, n-2))
    for i in range(0, count, 256):
        s = slice(i, i+256)
        pos[s], c = coefficients(source, curve, theta[s], independent)
        series[0, s] = b @ c[:, 2:, :].transpose(0, 2, 1)
        series[1, s] = b @ c[:, :, 2:]
    rotate = np.exp((-1j*np.pi/count)*np.arange(count//2+1)) if independent else 1.
    coord = rfft(pos.T/H, axis=-1)/count*rotate
    result = []
    for position, functions in zip(coord, series, strict=True):
        modes = rfft(functions.transpose(1, 2, 0), axis=-1)/count*rotate
        tail = within(np.r_[position[radial+1:], modes[..., degree+1:].ravel()],
                      1e-10, 'spectral support')
        result.append(Spectrum(position[:radial+1], modes[..., :degree+1], degree, radial, tail))
    return result


@lru_cache(3)
def kernel(count, ratio_squared=F(1)):
    require(count >= 8, 'insufficient phase knots')
    d = mode_data(ratio_squared=ratio_squared)['center']
    polynomials = values(np.arange(count)/count, ratio_squared=ratio_squared)
    centered = (polynomials-d[:, None, :])[:, :, 2:]
    transform = rfft(centered.transpose(0, 2, 1), axis=-1).conj()
    transform.flags.writeable = False
    return transform


def responses(spectrum, angles=ANGLES, phases=PHASES, shifted=False, ratio_squared=F(1)):
    """Accumulate matching and crossed endpoint contractions before Fourier inversion."""
    pos = periodic_samples(spectrum.position, angles, shifted)
    n = spectrum.modes.shape[1]
    k = kernel(phases, ratio_squared)[:, :n]
    coeff = np.empty((2, 2, phases//2+1), dtype=complex)
    for j, modes in enumerate(spectrum.modes):
        f = periodic_samples(modes, angles, shifted)
        mass = rfft(assign(pos, f, phases), axis=-1)
        coeff[:, j] = np.einsum('kp,ikp->ip', mass, k)
    return (TAU/angles)*irfft(combine(coeff), n=phases, axis=-1)


def charges(curve, spectrum, angles=ANGLES, phases=PHASES, ratio_squared=F(1)):
    """Three analytic charges per pair, then average the two crossed pairs."""
    require(angles > 2*spectrum.degree and phases >= 8, 'insufficient quadrature')
    modes = mode_data(spectrum.modes.shape[1]+2, ratio_squared)
    coeff = spectrum.modes
    amp = 2*abs(coeff)
    amp[..., 0] *= .5
    freq = np.arange(coeff.shape[-1], dtype=float)
    size, first, second = (amp @ (freq**i) for i in range(3))
    rms = np.sqrt(np.sum(amp*abs(coeff), axis=-1))
    v, acc = (x/H for x in curve.speed_bounds())
    contacts = 2*(int(np.floor(2*curve.upper/H))+1)
    data = []
    for q, pairs in enumerate(PAIRS):
        pair_limits = []
        for i, j in pairs:
            a, b, c, jump = (modes[k][i, 2:] for k in ('radius', 'slope', 'curvature', 'jump'))
            smooth = TAU*np.sum(second[j]*a+2*first[j]*b*v+size[j]*(c*v*v+b*acc))
            jumps = contacts*v*(size[j] @ jump)
            lipschitz = TAU*(rms[j] @ b)
            trap = (TAU/angles)**2/8*(smooth+jumps)
            assignment = TAU*(size[j] @ c)/(8*phases**2)
            between = lipschitz/(2*phases)
            pair_limits.append(dict(smooth=smooth, jumps=jumps, lipschitz=lipschitz,
                                    trapezoid=trap, assignment=assignment, between=between))
        summary = {k: upper(fsum(a[k] for a in pair_limits)/len(pairs)) for k in pair_limits[0]}
        total = upper(fsum(summary[k] for k in CHARGES))
        data.append(dict(index=q, contacts=contacts, **summary, total=total))
    return data


def interpolation_limit(allowance, phase, phases=PHASES):
    """At a knot no additional allowance for distance to the nearest knot is needed."""
    if (phase*phases).is_integer():
        return upper(allowance['trapezoid']+allowance['assignment'])
    return allowance['total']
