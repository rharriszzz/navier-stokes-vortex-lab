"""R337. Fourth-order translation at constant velocity, one instant only.

The scalar transfers work on Fraction or Decimal arrays. A square uses
(y,x) indices. A wave uses rows in phase order and columns R,J in SI.
"""
from decimal import Decimal as D

import numpy as np

from . import water_averages as avg


def face(values: np.ndarray, axis: int, step: int = 1) -> np.ndarray:
    """Effective average on the positive cut. Multiply by speed for flux."""
    if step < 1 or values.shape[axis] < 5*step:
        raise ValueError('at least five distinct locations required')
    before = np.roll(values, step, axis)
    after = np.roll(values, -step, axis)
    far = np.roll(values, -2*step, axis)
    return (7*(values+after)-before-far)/12


def direct(values: np.ndarray, speed, h, axis: int) -> np.ndarray:
    """Signed rate from the four offsets, without using the cuts."""
    if h <= 0 or values.shape[axis] < 5:
        raise ValueError('positive spacing and at least five locations required')
    near = np.roll(values, 1, axis)-np.roll(values, -1, axis)
    far = np.roll(values, 2, axis)-np.roll(values, -2, axis)
    return speed*(8*near-far)/(12*h)


def wave(means: np.ndarray) -> avg.Square:
    """A right step spans one phase and an upward step spans two."""
    if means.ndim != 2 or means.shape[1] != 2:
        raise ValueError('two means per phase required')
    return avg.Square(means, face(means, 0), face(means, 0, 2))


def derivative(modes: np.ndarray, order: int) -> np.ndarray:
    """Differentiate a cosine series in phase angle on its entire point grid."""
    if order < 1:
        raise ValueError('positive derivative order required')
    n = 2*(len(modes)-1)
    trig = avg.sine if order % 2 else avg.cosine
    samples = [trig(D(k)/n) for k in range(n)]
    sign = (1, -1, -1, 1)[order % 4]
    factors = np.array([sign*m**order*row for m, row in enumerate(modes)])
    return np.array([sum(samples[m*k % n]*row for m, row in enumerate(factors))
                     for k in range(n)])


def harmonic_rates(modes: np.ndarray, n: int) -> np.ndarray:
    """Finite-spacing Fourier response including the exact square filter."""
    s = [avg.sine(D(k)/n) for k in range(n)]
    filtered = [avg.box_factor(D(m)/n)*row for m, row in enumerate(modes)]
    rates = []
    for step, speed in enumerate(avg.SPEEDS, 1):
        amplitudes = [speed*n*(8*s[m*step % n]-s[2*m*step % n])*row/(6*avg.LENGTH)
                      for m, row in enumerate(filtered)]
        rates.append([sum(s[m*k % n]*row for m, row in enumerate(amplitudes))
                      for k in range(n)])
    return np.array(rates)


def point_expansion(half: np.ndarray, slopes: np.ndarray, matrices) -> tuple:
    """Predict fourth-order coefficients using point data only.

    half and slopes run from phase 0 through pi, including both endpoints.
    Return the full grid of fifth derivatives and the phase derivative of
    the fourth-order pressure coefficient, plus the H q' = c' residuals.
    """
    modes = avg.spectrum(np.column_stack((half, slopes)))
    first, second, third, fourth, fifth = (derivative(modes, m) for m in range(1, 6))
    a, b = D(5)/24, D(91)/5760
    coefficients, residuals = [], []
    for k, (c, h) in enumerate(zip(slopes, matrices, strict=True)):
        r, j = first[k, :2]
        residuals.append((h.rr*r+h.rj*j-first[k, 2], h.rj*r+h.jj*j-first[k, 3]))
        q2 = second[k, :2]
        coefficients.append(b*sum(c*fourth[k, :2])+D(31)/96*sum(first[k, 2:]*third[k, :2])
                            +a*a*(sum(second[k, 2:]*q2)-sum(h.terms(*q2))/2))
    change = derivative(avg.spectrum(np.array(coefficients)), 1)
    return fifth[:, :2], change, np.array(residuals)


def predictions(n: int, slopes: np.ndarray, fifth: np.ndarray, change: np.ndarray):
    """Leading scalar and pressure rate errors on a coarser grid."""
    if len(fifth) != len(change) or len(change) % n:
        raise ValueError('phase grids must nest')
    h, kappa = avg.LENGTH/n, 2*avg.PI/avg.LENGTH
    omega = kappa*(avg.SPEEDS[0]+2*avg.SPEEDS[1])
    keep = np.arange(n)*(len(change)//n)
    point = slopes[np.minimum(keep, len(change)-keep)]
    scalar = np.array([w*h**4*(m*kappa)**5*fifth[keep]/30
                       for m, w in enumerate(avg.SPEEDS, 1)])
    pressure = (scalar*point).sum(axis=2)
    exact = -omega*(kappa*h)**4*change[keep]
    return scalar, pressure, exact
