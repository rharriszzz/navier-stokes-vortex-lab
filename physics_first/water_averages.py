"""R325. Exact translation of a plane wave through square cells at one instant.

All scalar arithmetic uses Decimal in a caller-supplied 56-digit context.
Arrays have one row per phase, with columns for density and internal energy
per volume. A step right advances one phase, a step up advances two.
"""
from decimal import Decimal as D
from typing import NamedTuple

import numpy as np

from .isobar_curvature import Interval, derivatives
from .liquid_helmholtz_check import root
from .smooth_isobar import curve, midpoint
from .water_isobar import AMBIENT, PRESSURE, liquid_point

PI = D('3.14159265358979323846264338327950288419716939937510582097494459')
LENGTH = D('.10')
SPEEDS = D('.0625'), D('.03125')
GRIDS = (64, 128, 256)


def cosine(turns):
    """Decimal cosine in turns, including exact zeros on the axes."""
    x = abs(turns % 1)
    if x > D('.5'):
        x = 1-x
    if x > D('.25'):
        return -cosine(D('.5')-x)
    if x == D('.25'):
        return D(0)
    factor = -(2*PI*x)**2
    term = total = D(1)
    for k in range(1, 50):
        term *= factor/((2*k-1)*(2*k))
        total += term
        if abs(term) < D('1e-60'):
            return total
    raise ArithmeticError('cosine series')


def sine(turns):
    return cosine(D('.25')-turns)


def box_factor(turns):
    """Product of the two 1D sinc factors for mode m at turns = m/n."""
    if not turns:
        return D(1)
    return sine(turns/2)*sine(turns)/(2*(PI*turns)**2)


class Square(NamedTuple):
    mean: np.ndarray
    right: np.ndarray
    top: np.ndarray

    def rates(self, speeds=SPEEDS):
        h = LENGTH/len(self.mean)
        return tuple(w*(np.roll(face, step, axis=0)-face)/h
                     for step, (w, face) in enumerate(zip(speeds, self[1:]), 1))


def integrate(n, state):
    """Project a square onto z = (dx+2dy)/h and integrate continuum traces.

    Bin k covers [k-1/2,k+1/2]. The projected square has a flat middle
    and linear outer weights. Only the first two bin moments are needed.
    The even profiles used here permit reflecting the quadrature samples.
    """
    if n < 4 or n % 2:
        raise ValueError('expected even phase count')
    nodes, weights = np.polynomial.legendre.leggauss(8)
    weights = [D.from_float(float(w)) for w in weights]
    rule = [(D.from_float(float(x))/2, w/sum(weights))
            for x, w in zip(nodes, weights)]
    bins = np.empty((n, 2), dtype=object)
    moment = np.empty_like(bins)
    for k in range(n//2+1):
        samples = []
        for q, w in rule:
            if k in (0, n//2) and q < 0:
                continue
            value = np.array(state(cosine((k+q)/n)), dtype=object)
            samples.append((q, w*value))
            if k in (0, n//2):
                samples.append((-q, w*value))
        bins[k] = sum(value for _, value in samples)
        moment[k] = sum(q*value for q, value in samples)
        if 0 < k < n//2:
            bins[-k], moment[-k] = bins[k], -moment[k]
    left = np.roll(bins/2+moment, 1, axis=0)
    right = np.roll(bins/2-moment, -1, axis=0)
    top = np.roll(bins, -1, axis=0)
    return Square((bins+left+right)/2, (bins+top)/2, top)


def spectrum(half):
    """Even discrete Fourier expansion including the Nyquist term once."""
    n = 2*(len(half)-1)
    trig = [cosine(D(k)/n) for k in range(n)]
    values = np.concatenate((half, half[-2:0:-1]))
    return np.array([sum(trig[k*m % n]*row for k, row in enumerate(values))
                     * (1 if m in (0, n//2) else 2)/n for m in range(n//2+1)])


def harmonic_means(modes, n):
    """Integrate each mode over the square and differentiate the phase."""
    c = [cosine(D(k)/n) for k in range(n)]
    s = [sine(D(k)/n) for k in range(n)]
    filtered = [box_factor(D(m)/n)*a for m, a in enumerate(modes)]
    means, slopes = [], []
    for k in range(n):
        means.append(sum(c[m*k % n]*a for m, a in enumerate(filtered)))
        slopes.append(sum(-m*s[m*k % n]*a for m, a in enumerate(filtered)))
    slopes = np.array(slopes)
    return np.array(means), tuple(-2*PI*w*step/LENGTH*slopes
                                  for step, w in enumerate(SPEEDS, 1))


def liquid(eos, temp, datum):
    r, e, residual = liquid_point(eos, temp)
    if not D('997.7') < r < D('998.7') or abs(residual) >= D('1e-20'):
        raise ValueError('isobar liquid solve')
    return r, r*(e-datum)


def invert(eos, mean, datum, guess):
    """Solve e(r,T) = e₀ + I/r on the liquid branch, no midpoint pressure."""
    r, energy = mean
    if not D('997.7') < r < D('998.7'):
        raise ValueError('mean density')
    target = datum+energy/r
    t = root(lambda x: eos.pressure_energy(r, x)[1]-target, guess, D('.0001'))
    p, e = eos.pressure_energy(r, t)
    if not D('291.14') < t < D('295.16') or abs(e-target) >= D('1e-18'):
        raise ValueError('liquid energy inversion')
    return p-PRESSURE, t, abs(e-target)


def jet(eos, r, t):
    """Pressure derivatives at fixed e and fixed density, respectively."""
    f = {k: midpoint(v) for k, v in derivatives(eos, Interval(r), Interval(t)).items()}
    cv = -t*f[0, 2]
    stiffness = 2*r*f[1, 0]+r*r*f[2, 0]
    if min(stiffness, cv, f[1, 1]) <= 0:
        raise ValueError('liquid derivatives')
    pe = r*r*f[1, 1]/cv
    pr = stiffness-pe*(f[1, 0]-t*f[1, 1])
    return pr, pe, f


def pressure_rate(mean, rates, pr, pe):
    r, energy = mean
    dr, power = rates
    return pr*dr+pe*(power-energy/r*dr)/r


def prediction(eos, turns, r):
    """Leading coefficients of (κh)² in pressure and rate at a point."""
    t = AMBIENT+2*cosine(turns)
    _, pe, f = jet(eos, r, t)
    a, b, g2, g3 = curve(r, t, f)
    # a and b are the first two derivatives of T with respect to r.
    dr = -2*sine(turns)/a
    ddr = (-2*cosine(turns)-b*dr**2)/a
    # B = r f_rT / (-T f_TT). Differentiate along the isobar.
    B = pe/r
    dB = B*(1/r+(f[2, 1]+a*f[1, 2])/f[1, 1]
            -a/t-(f[1, 2]+a*f[0, 3])/f[0, 2])
    omega = 2*PI*(SPEEDS[0]+2*SPEEDS[1])/LENGTH
    bias = 5*B*g2*dr**2/24
    rate = -5*omega*((dB*g2+B*g3)*dr**3+2*B*g2*dr*ddr)/24
    return bias, rate
