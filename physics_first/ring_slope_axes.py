"""One-direction reference integrals for a true-width derivative and rigorous departures."""
from fractions import Fraction as F
from functools import lru_cache
from math import fsum

import numpy as np
from scipy.fft import irfft, rfft

from . import ring_true_width as true
from .ring_grid import TAU, quadrature
from .ring_mean_bound import coefficients, geometry
from .ring_mean_modes import DEGREE, envelope
from .ring_mixed import H, ORDER, upper
from .ring_offsets import ANGLES, PHASES, SPECTRAL, Spectrum, assign, periodic_samples
from .ring_phase_chord import projection_guard
from .ring_radius import require, within
from .ring_width_modes import PAIRS, combine


@lru_cache(1)
def differences():
    """Compute row differences BEFORE bounding variation over t, retaining center rounding."""
    value, rate, _, raw = true.catalogue()
    records = []
    data = {}
    for name, cells in [('value', value), ('rate', rate)]:
        shift, radius = np.zeros((2, *cells.centers.shape))
        for b in (0, 1):
            for k in range(ORDER):
                rows = [r for r in raw if r['endpoint'] == b and r['mode'] == k]
                require([r['true_index'] for r in rows] == list(range(DEGREE+1)), 'true rows')
                den = rows[0]['denominator']
                require(all(r['denominator'] == den for r in rows), 'common denominator')
                grid = [list(map(int, r['numerators'].split())) for r in rows]
                if name == 'rate':
                    grid = [[DEGREE*(y-x) for x, y in zip(a, c, strict=True)]
                            for a, c in zip(grid[:-1], grid[1:], strict=True)]
                for j, numbers in enumerate(grid):
                    delta = [u-v for u, v in zip(numbers, grid[0], strict=True)]
                    row = envelope(k, den, [delta])
                    s = F(cells.centers[b, j, k])-F(cells.centers[b, 0, k])
                    r = max(F(row['high'])-s, s-F(row['low']))
                    shift[b, j, k] = upper(abs(s))
                    radius[b, j, k] = upper(r)
                    records.append(dict(kind=name, endpoint=b, mode=k, true_index=j,
                        low=row['low'], high=row['high'], change=str(s), shift=upper(abs(s)),
                        radius=upper(r)))
        shift.flags.writeable = radius.flags.writeable = False
        data[name] = (shift, radius)
    return data, records


def remainder(data):
    """Reuse the R373 center and mixed term. Bound both linear differences."""
    n = len(data.rms)
    value, rate = true.catalogue()[:2]
    changes = differences()[0]
    sa, ra = [v[:, :, :n] for v in changes['value']]
    sd, rd = [v[:, :, :n] for v in changes['rate']]
    a, d = [abs(c.centers[:, :, :n]) for c in (value, rate)]
    r0, s0 = [np.broadcast_to(c.radii[:, :1, :n], c.centers[:, :, :n].shape)
              for c in (value, rate)]
    def contract(x, z):
        product = np.einsum('axk,kl,bzl->abxz', x, data.rms+data.rms.T, z, optimize=True)
        return TAU*np.einsum('qxz,ixz->iq', true.product_matrix()[0], combine(product))
    base = true.control_fields(data)
    terms = dict(rate_change=contract(rd, a), value_shift=contract(s0, sa),
                 value_change=contract(d, ra), rate_shift=contract(sd, r0), mixed=base['product'])
    radius = np.nextafter(sum(terms.values()), np.inf)
    center = base['center']
    return dict(center=center, previous=base['radius'], **terms, radius=radius,
                lower=np.nextafter(center-radius, -np.inf),
                upper=np.nextafter(center+radius, np.inf))


def reference(n):
    """Point-square row centers for the value, then the rate."""
    return np.stack([item.centers[:, 0, :n] for item in true.catalogue()[:2]])


def spectra(source, curve, independent=False):
    count = SPECTRAL*(2 if independent else 1)
    degree = geometry(source, curve, count)
    radial = len(curve.c)
    n = source.coefficients.shape[1]
    center = reference(n)
    theta = (np.arange(count)+(.5 if independent else 0.))*(TAU/count)
    pos = np.empty((count, 2))
    # [direction, angle, other axis endpoint, centered value or derivative mode].
    # Pair each reference value with the derivative on the other axis.
    func = np.empty((2, count, 2, 2, n-2))
    for i in range(0, count, 256):
        s = slice(i, i+256)
        pos[s], c = coefficients(source, curve, theta[s], independent)
        for j, b in enumerate(center[::-1]):
            func[0, s, :, j] = b @ c[:, 2:, :].transpose(0, 2, 1)
            func[1, s, :, j] = b @ c[:, :, 2:]
    rotate = np.exp((-1j*np.pi/count)*np.arange(count//2+1)) if independent else 1.
    positions = rfft(pos.T/H, axis=-1)/count*rotate
    result = []
    for coordinate, values in zip(positions, func, strict=True):
        flat = values.reshape(count, 2, -1).transpose(1, 2, 0)
        modes = rfft(flat, axis=-1)/count*rotate
        tail = within(np.r_[coordinate[radial+1:], modes[..., degree+1:].ravel()],
                      1e-10, 'reference support')
        result.append(Spectrum(coordinate[:radial+1], modes[..., :degree+1], degree, radial, tail))
    return result


@lru_cache(6)
def kernel(phases, n=ORDER):
    require(phases >= 8, 'short phase grid')
    raw = true.evaluate(np.arange(phases)/phases, 0., n)
    centered = (raw-reference(n)[:, :, None, :])[..., 2:]
    f = centered.transpose(1, 0, 3, 2).reshape(2, -1, phases)
    spectrum = rfft(f, axis=-1).conj()
    spectrum.flags.writeable = False
    return spectrum


def response(spectrum, angles=ANGLES, phases=PHASES, shifted=False):
    pos = periodic_samples(spectrum.position, angles, shifted)
    k = kernel(phases, spectrum.modes.shape[1]//2+2)
    coeff = np.empty((2, 2, phases//2+1), dtype=complex)
    for j, modes in enumerate(spectrum.modes):
        f = periodic_samples(modes, angles, shifted)
        mass = rfft(assign(pos, f, phases), axis=-1)
        coeff[:, j] = np.einsum('kp,ikp->ip', mass, k)
    return (TAU/angles)*irfft(combine(coeff), n=phases, axis=-1)


@lru_cache(5)
def constants(n):
    records = true.catalogue()[2]
    data = {}
    for k in ('radius', 'slope', 'curvature', 'jump'):
        data[k] = np.array([[r[k] for r in records if r['endpoint'] == b and
                             r['true_index'] == 0 and 2 <= r['mode'] < n] for b in (0, 1)])
        # Catalogue is interleaved by mode. Match the kernel's value-then-rate order.
        data[k] = data[k].reshape(2, n-2, 2).transpose(0, 2, 1).reshape(2, -1)
        data[k].flags.writeable = False
    return data


def charges(curve, spectrum, angles=ANGLES, phases=PHASES):
    require(angles > 2*spectrum.degree and phases >= 8, 'insufficient sampling')
    limits = constants(spectrum.modes.shape[1]//2+2)
    amp = 2*abs(spectrum.modes)
    amp[..., 0] *= .5
    freq = np.arange(amp.shape[-1], dtype=float)
    u, v, w = (amp @ (freq**i) for i in range(3))
    speed, acc = (x/H for x in curve.speed_bounds())
    contacts = 2*(int(np.floor(2*curve.upper/H))+1)
    length = projection_guard(curve, phases)['length']
    data = []
    for q, pairs in enumerate(PAIRS):
        ordered = []
        for i, j in pairs:
            r, b, c, d = (limits[k][i] for k in ('radius', 'slope', 'curvature', 'jump'))
            smooth = TAU*fsum(w[j]*r+2*v[j]*b*speed+u[j]*(c*speed**2+b*acc))
            jump = u[j] @ d
            trap = (smooth+jump*contacts*speed)*(TAU/angles)**2/8
            assign = TAU*(u[j] @ c)/(8*phases**2)
            seam = jump*length/(4*phases)
            ordered.append(dict(smooth=smooth, jump=jump, trapezoid=trap, assignment=assign, seam=seam))
        row = {k: upper(fsum(r[k] for r in ordered)/len(pairs)) for k in ordered[0]}
        between = upper(row['assignment']+row['seam'])
        total = upper(fsum((row['trapezoid'], row['assignment'], between)))
        data.append(dict(index=q, speed=speed, contacts=contacts, length=length, **row,
                         between=between, total=total))
    return data


def split(source, curve, cuts, phase, order=12, independent=True):
    """Independent direct integration of the reference one-direction terms at λ = 0."""
    theta, w = quadrature(cuts, order)
    n = source.coefficients.shape[1]
    a, d = reference(n)
    result = np.zeros((2, 3))
    func = true.direct if independent else true.evaluate
    for i in range(0, len(theta), 128):
        s = slice(i, i+128)
        xz, matrix = coefficients(source, curve, theta[s], independent)
        for j, t in enumerate(((xz/H-phase) % 1.).T):
            x, dx = func(t, 0., n)
            c = matrix if j == 0 else matrix.transpose(0, 2, 1)
            def pair(left, right):
                return combine(np.einsum('itk,tkl,jl,t->ij', left, c, right, w[s], optimize=True))
            result[j] += pair(x-a[:, None, :], d)+pair(dx-d[:, None, :], a)
    return result
