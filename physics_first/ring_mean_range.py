"""One-axis enclosures at common Bernstein width indices for the centered decomposition."""
from functools import lru_cache

import numpy as np
from scipy.fft import irfft, rfft

from .ring_grid import TAU
from .ring_mean_bound import expand
from .ring_mean_modes import CELL, DEGREE, basis, catalogue, mode_data
from .ring_mixed import H, ORDER, upper
from .ring_offsets import (ANGLES, PHASES, SPECTRAL, Spectrum, assign, periodic_samples)
from .ring_radius import require, within

COUNT = DEGREE+1
CHARGES = ('trapezoid', 'assignment', 'between')


def spectra(source, curve, independent=False):
    count = SPECTRAL*(2 if independent else 1)
    local = expand(source, curve, count, independent, keep=True)
    m = len(curve.c)
    theta = (np.arange(count)+(.5 if independent else 0.))*(TAU/count)
    position = rfft(curve.path(theta)[0].T/H, axis=1)/count
    rotate = np.exp((-1j*np.pi/count)*np.arange(count//2+1)) if independent else 1.
    result = []
    for axis, f in enumerate(local.series):
        series = rfft(f.T, axis=1)/count*rotate
        p = position[axis]*rotate
        d = local.degree
        tail = within(np.r_[p[m+1:], series[:, d+1:].ravel()], 1e-10, 'spectral support')
        result.append(Spectrum(p[:m+1], series[:, :d+1], d, m, tail))
    return result


def charges(curve, spectrum, angles=ANGLES, phases=PHASES):
    """Integration and shift errors, uniform over all width controls. R363 covers velocity."""
    coefficients = spectrum.modes
    freq = np.arange(coefficients.shape[1])
    amplitude = 2*abs(coefficients)
    amplitude[:, 0] *= .5
    f, first, second = (amplitude @ (freq**i) for i in range(3))
    rms = np.sqrt(np.sum(amplitude*abs(coefficients), axis=1))
    modes = mode_data(len(f)+4)
    a, b, c, jump = (modes[k][4:] for k in ('amplitude', 'slope', 'curvature', 'jump'))
    v, acc = (value/H for value in curve.speed_bounds())
    contacts = 2*(int(np.floor(2*curve.upper/H))+1)
    smooth = TAU*np.sum(second*a+2*first*b*v+f*(c*v**2+b*acc))
    jumps = contacts*v*np.sum(f*jump)
    lipschitz = TAU*(rms @ b)
    trap = upper((TAU/angles)**2/8*(smooth+jumps))
    assign_error = upper(TAU*(f @ c)/(8*phases**2))
    between = upper(lipschitz/(2*phases))
    return dict(contacts=contacts, smooth=smooth, jumps=jumps, lipschitz=lipschitz,
                trapezoid=trap, assignment=assign_error, between=between,
                total=upper(trap+assign_error+between))


@lru_cache(3)
def kernel(count):
    """Common cell polynomials, evaluated at every knot for all 17 width controls."""
    require(count >= 8, 'insufficient knots')
    weights = basis(np.arange(count)/count, CELL).T
    net = catalogue()[2]
    spectra = np.empty((ORDER-4, COUNT, count//2+1), dtype=complex)
    for k in range(4, ORDER):
        spectra[k-4] = rfft(net[k] @ weights, axis=1).conj()
    spectra.flags.writeable = False
    return spectra


def responses(spectrum, angles=ANGLES, phases=PHASES, shifted=False):
    pos = periodic_samples(spectrum.position, angles, shifted)
    f = periodic_samples(spectrum.modes, angles, shifted)
    weights = assign(pos, f, phases)
    transforms = rfft(weights, axis=1)
    total = np.einsum('ki,kqi->qi', transforms, kernel(phases)[:len(f)])
    return (TAU/angles)*irfft(total, n=phases, axis=1)


def value(values, phase, ratio):
    n = values.shape[1]
    require(values.shape[0] == COUNT and 0. <= ratio <= 1., 'width representation')
    index = round(phase*n) % n
    return basis(ratio**2, DEGREE) @ values[:, index]
