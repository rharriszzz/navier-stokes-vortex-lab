"""Continuous phase enclosures for one-axis cubic interpolation on signed vortex rims."""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.fft import irfft, rfft

from .ring_cubic import forward
from .ring_grid import TAU, partitions, quadrature
from .ring_mixed import (H, LOCAL, NODES, WIDTH, bandwidth, coordinate_axis, local_dct,
                         local_matrix, mode_values, modes, rim_data, upper)
from .ring_radius import require, within
from .ring_strain import dot

ANGLES = 65536
PHASES = 32768
SPECTRAL = 8192
DIRECTIONS = ('x', 'z')
CHARGES = ('velocity', 'trapezoid', 'assignment', 'between')


def mode_normal(patch, xz, normal, axis, independent=False):
    """Local T_k coefficient with the other coordinate held at the actual rim."""
    require(axis in (0, 1), 'axis')
    p = xz-patch.center
    require(np.max(abs(p))+LOCAL < WIDTH, 'coverage')
    other = np.polynomial.chebyshev.chebvander(p[:, 1-axis]/WIDTH, patch.n-1)
    cx, cz = patch.coefficients
    if axis == 0:
        cx, cz = cx.T, cz.T
    linear = (other @ cx)*normal[:, :1]+(other @ cz)*normal[:, 1:]
    translate = local_dct if independent else local_matrix
    change = translate(p[:, axis], patch.n)
    return np.einsum('ki,kji->kj', linear, change[:, 4:])


@dataclass
class Spectrum:
    """Positive Fourier coefficients (constant included) and their exact degree bounds."""
    position: np.ndarray
    modes: np.ndarray
    degree: int
    radial_degree: int
    discarded: float


def expand(patch, curve, axis, independent=False, count=SPECTRAL):
    degree = bandwidth(curve, patch.n)
    rdeg = len(curve.c)
    require(count > 2*degree, 'angular alias')
    require(max(abs(curve.center-patch.center))+curve.upper+LOCAL < WIDTH, 'rim coverage')
    theta = np.arange(count)*(TAU/count)
    xz, normal = rim_data(curve, theta)
    coeff = np.empty((count, patch.n-4))
    for i in range(0, count, 256):
        sl = slice(i, i+256)
        coeff[sl] = mode_normal(patch, xz[sl], normal[sl], axis, independent)
    pos = rfft(xz[:, axis]/H)/count
    spectral = rfft(coeff.T, axis=1)/count
    tail = within(np.r_[pos[rdeg+1:], spectral[:, degree+1:].ravel()], 1e-10, 'spectral support')
    return Spectrum(pos[:rdeg+1], spectral[:, :degree+1], degree, rdeg, tail)


def charges(patch, curve, spectrum, angles=ANGLES, phases=PHASES):
    """Enclose angle integration, phase assignment, nearest node and field errors."""
    coeff = spectrum.modes
    freq = np.arange(coeff.shape[1], dtype=float)
    amp = 2*abs(coeff)
    amp[:, 0] *= .5
    f, first, second = (amp @ (freq**k) for k in range(3))
    rms = np.sqrt(np.sum(amp*abs(coeff), axis=1))
    table = modes()[4:patch.n]
    a, b, c, jump = (np.array([row[key] for row in table])
                     for key in ('amplitude', 'slope', 'curvature', 'jump'))
    v, acc = curve.speed_bounds()
    p, q = v/H, acc/H
    # At most two contacts with each line in the coordinate projection.
    contacts = 2*(int(np.floor(2*curve.upper/H))+1)
    stable = TAU*(second*a+2*first*b*p+f*(c*p*p+b*q))
    breaks = contacts*f*jump*p
    derivative = TAU*(rms @ b)
    field = upper((9/4)*TAU*v*patch.remainder)
    trap = upper((TAU/angles)**2/8*sum(stable+breaks))
    assign = upper(TAU*(f @ c)/(8*phases**2))
    between = upper(derivative/(2*phases))
    return dict(contacts=contacts, smooth=sum(stable), jumps=sum(breaks), lipschitz=derivative,
                velocity=field, trapezoid=trap, assignment=assign, between=between,
                total=upper(field+trap+assign+between))


def periodic_samples(coefficients, count, shifted=False):
    require(count > 2*(coefficients.shape[-1]-1), 'undersampled spectrum')
    if shifted:
        k = np.arange(coefficients.shape[-1])
        coefficients = coefficients*np.exp((1j*np.pi/count)*k)
    return irfft(coefficients, n=count, axis=-1, norm='forward')


@lru_cache(3)
def phase_kernel(count):
    require(count >= 8, 'not enough phase samples')
    return rfft(mode_values(np.arange(count)/count, len(modes()))[:, 4:].T, axis=1).conj()


def assign(positions, f, count):
    """Split each angular mass between the two nearest periodic positions."""
    bins = np.mod(positions, 1.)*count
    low = np.floor(bins).astype(int)
    rem = bins-low
    left, right = low % count, (low+1) % count
    grid = np.empty((len(f), count))
    for i, row in enumerate(f):
        grid[i] = (np.bincount(left, row*(1-rem), minlength=count)
                   + np.bincount(right, row*rem, minlength=count))
    return grid


def response(spectrum, angles=ANGLES, phases=PHASES, shifted=False):
    """Sum f(θ) m({x(θ)/h−p}) at the shared phase knots by cyclic correlation."""
    pos = periodic_samples(spectrum.position, angles, shifted)
    f = periodic_samples(spectrum.modes, angles, shifted)
    assigned = assign(pos, f, phases)
    return (TAU/angles)*irfft(np.sum(rfft(assigned, axis=1)*phase_kernel(phases)[:len(f)], axis=0),
                              n=phases)


def exact_partition(curve, axis, phase):
    axes = [np.array([]), np.array([])]
    axes[axis] = coordinate_axis(curve.center[axis], phase)
    return partitions(curve.knots, curve.edges(axes))


def split(patch, curve, axis, phase, order, drift=None):
    """Independent quadrature using physical positions and the Newton interpolant."""
    theta, w = quadrature(exact_partition(curve, axis, phase), order)
    xz, normal = rim_data(curve, theta)
    index = xz[:, axis]/H-phase
    cell = np.floor(index)
    samples = np.repeat(xz[:, None, :], 4, axis=1)
    samples[:, :, axis] = H*(cell[:, None]+np.array(NODES)+phase)
    nodes = patch.evaluate(samples.reshape(-1, 2)).reshape(-1, 4, 2)
    ref = patch.evaluate(xz)
    if drift is not None:
        nodes += drift
        ref += drift
    interp = forward(nodes, (index-cell)[:, None])
    return w @ dot(interp-ref, normal)
