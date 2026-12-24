"""Signed two-coordinate interaction with a uniform bound for omitted mode pairs."""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from math import fsum

import numpy as np
from scipy.fft import fft, irfft2, rfft, rfft2

from .ring_grid import TAU, quadrature
from .ring_mean_bound import coefficients, geometry
from .ring_mixed import H, upper
from .ring_offsets import ANGLES, SPECTRAL, periodic_samples
from .ring_phase_chord import projection_guard
from .ring_radius import require, within
from .ring_width_bound import Moments, enclosure, terms
from .ring_width_modes import PAIRS, combine, direct, mode_data, values

KNOTS = 256
BLOCK = slice(4, 9)
WIDTH = BLOCK.stop-BLOCK.start


@dataclass(frozen=True)
class Joint:
    position: np.ndarray
    modes: np.ndarray
    moments: Moments
    discarded: float


def expansion(source, curve, independent=False):
    """Store the selected signed Fourier series. Sum squares for the entire complement."""
    count = SPECTRAL*(2 if independent else 1)
    degree = geometry(source, curve, count)
    n = source.coefficients.shape[1]
    require(n >= BLOCK.stop, 'short expansion')
    theta = (np.arange(count)+(.5 if independent else 0))*TAU/count
    pos = np.empty((count, 2))
    selected = np.empty((count, WIDTH, WIDTH))
    signed, square = np.zeros((2, n, n))
    for i in range(0, count, 256):
        s = slice(i, i+256)
        pos[s], c = coefficients(source, curve, theta[s], independent)
        signed += c.sum(axis=0)
        square += np.einsum('tij,tij->ij', c, c)
        selected[s] = c[:, BLOCK, BLOCK]
    rotate = np.exp((-1j*np.pi/count)*np.arange(count//2+1)) if independent else 1.
    position = rfft(pos.T/H, axis=-1)/count*rotate
    modes = rfft(selected.transpose(1, 2, 0), axis=-1)/count*rotate
    radial = len(curve.c)
    tail = within(np.r_[position[:, radial+1:].ravel(), modes[..., degree+1:].ravel()],
                  1e-10, 'joint support')
    m = Moments(signed/count, np.sqrt(square/count), degree)
    result = Joint(position[:, :radial+1], modes[..., :degree+1], m, tail)
    rms = np.sqrt(abs(result.modes[..., 0])**2+2*np.sum(abs(result.modes[..., 1:])**2, axis=-1))
    within(rms-m.rms[BLOCK, BLOCK], 1e-11, 'joint Parseval')
    return result


def complement(source, curve, data, ratio_squared=F(1)):
    """The complete analytic remainder includes the spatial allowance exactly once."""
    full = enclosure(source, curve, data.moments, ratio_squared)
    tensors = terms(data.moments, ratio_squared)['mixed']
    rows = []
    for q, matrix in enumerate(tensors):
        block = upper(fsum(matrix[BLOCK, BLOCK].ravel()))
        outside = matrix.copy()
        outside[BLOCK, BLOCK] = 0.
        tail = upper(fsum(outside.ravel()))
        spatial = full[q]['remainder']
        total = upper(tail+spatial)
        within((block+total)-full[q]['mixed'], 1e-12, 'RMS partition')
        rows.append(dict(index=q, block=block, outside=tail, spatial=spatial, tail=total,
                         full=full[q]['mixed']))
    return rows


def weights(position, count):
    """Four flattened indices and weights on a translated torus."""
    require(position.ndim == 2 and position.shape[0] == 2 and count >= 2, 'periodic coordinates')
    t = (position % 1.)*count
    lower = np.floor(t).astype(np.int64)
    w = t-lower
    return tuple((((lower[0]+i) % count)*count+(lower[1]+j) % count,
                  (w[0] if i else 1-w[0])*(w[1] if j else 1-w[1]))
                 for i in (0, 1) for j in (0, 1))


def assign(mass, bins, count):
    grid = sum(np.bincount(node, mass*weight, minlength=count**2) for node, weight in bins)
    return grid.reshape(count, count)


@lru_cache(6)
def kernels(count, ratio_squared=F(1)):
    require(count >= 8, 'insufficient joint phase knots')
    centers = mode_data(ratio_squared=ratio_squared)['center']
    cells = values(np.arange(count)/count, ratio_squared=ratio_squared)-centers[:, None, :]
    local = cells[:, :, BLOCK].transpose(0, 2, 1)
    x = fft(local, axis=-1).conj()
    z = rfft(local, axis=-1).conj()
    x.flags.writeable = z.flags.writeable = False
    return x, z


def grid(data, angles=ANGLES, phases=KNOTS, shifted=False, ratio_squared=F(1)):
    """Two periodic correlations. Reduce the four ordered pairs before inversion."""
    require(angles > 2*data.moments.degree and phases >= 8, 'insufficient joint quadrature')
    pos = periodic_samples(data.position, angles, shifted)
    bins = weights(pos, phases)
    x, z = kernels(phases, ratio_squared)
    acc = np.zeros((2, 2, phases, phases//2+1), dtype=complex)
    for k, row in enumerate(data.modes):
        f = periodic_samples(row, angles, shifted)
        for l, mass in enumerate(f):
            bins_fft = rfft2(assign(mass, bins, phases))
            acc += (x[:, k, :, None]*bins_fft)[:, None]*z[None, :, l, None, :]
    return (TAU/angles)*irfft2(combine(acc), s=(phases, phases))


def charges(curve, data, angles=ANGLES, phases=KNOTS, ratio_squared=F(1)):
    """Angular variation, assignment and chords for the selected product only."""
    require(angles > 2*data.moments.degree and phases >= 8, 'insufficient joint quadrature')
    m = mode_data(ratio_squared=ratio_squared)
    amp = 2*abs(data.modes)
    amp[..., 0] *= .5
    freq = np.arange(amp.shape[-1], dtype=float)
    size, first, second = (amp @ (freq**i) for i in range(3))
    speed, acceleration = (x/H for x in curve.speed_bounds())
    contacts = 2*(int(np.floor(2*curve.upper/H))+1)
    measure = projection_guard(curve, phases)['length']
    def bounds(i):
        return tuple(m[k][i, BLOCK] for k in ('radius', 'slope', 'curvature', 'jump'))
    def ordered(i, j):
        r, b, c, d = bounds(i)
        s, e, f, g = bounds(j)
        product = np.outer(r, s)
        slopes = np.outer(b, s)+np.outer(r, e)
        curves = np.outer(c, s)+np.outer(r, f)
        seams = np.outer(d, s)+np.outer(r, g)
        smooth = TAU*fsum((second*product+2*first*speed*slopes+size*(acceleration*slopes+
                           speed**2*(curves+2*np.outer(b, e)))).ravel())
        jumps = fsum((size*seams).ravel())
        jump_cost = contacts*speed*jumps
        trap = (smooth+jump_cost)*(TAU/angles)**2/8
        assign = TAU*fsum((size*curves).ravel())/(8*phases**2)
        seam = measure*jumps/(4*phases)
        return dict(smooth=smooth, jumps=jumps, jump_cost=jump_cost, trapezoid=trap,
                    assignment=assign, seam=seam)
    result = []
    for q, pairs in enumerate(PAIRS):
        ordered_rows = [ordered(i, j) for i, j in pairs]
        v = {k: upper(fsum(r[k] for r in ordered_rows)/len(pairs)) for k in ordered_rows[0]}
        knot = upper(v['trapezoid']+v['assignment'])
        chord = upper(v['assignment']+v['seam'])
        result.append(dict(index=q, speed=speed, acceleration=acceleration, contacts=contacts,
                           measure=measure, **v, knot=knot, chord=chord, total=upper(knot+chord)))
    return result


def interpolate(surface, phase):
    """Bilinear interpolation respecting the last-to-first cell on both axes."""
    n = surface.shape[-1]
    require(surface.shape[-2] == n and len(phase) == 2, 'surface shape')
    x, z = (np.asarray(phase) % 1.)*n
    a, b = int(x), int(z)
    u, v = x-a, z-b
    def col(i):
        return (1-v)*surface[..., i % n, b % n]+v*surface[..., i % n, (b+1) % n]
    return (1-u)*col(a)+u*col(a+1)


def split(source, curve, cuts, phase, order=12, independent=True, ratio_squared=F(1)):
    """Integrate the block and full interaction independently on grid-cut arcs."""
    theta, w = quadrature(cuts, order)
    n = source.coefficients.shape[1]
    d = mode_data(n, ratio_squared)['center']
    selected, total = np.zeros((2, 3))
    for i in range(0, len(theta), 256):
        s = slice(i, i+256)
        pos, c = coefficients(source, curve, theta[s], independent)
        func = direct if independent else values
        x, z = [func(t, n, ratio_squared)-d[:, None, :] for t in ((pos/H-phase) % 1.).T]
        def calc(k):
            pairs = np.einsum('itk,tkl,jtl,t->ij', x[..., k], c[:, k, k], z[..., k], w[s],
                              optimize=True)
            return combine(pairs)
        total += calc(slice(None))
        selected += calc(BLOCK)
    return np.stack([selected, total])
