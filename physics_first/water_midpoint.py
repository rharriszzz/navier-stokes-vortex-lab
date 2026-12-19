"""R329. Pressure recovery on identical water means, without evolving the state.

All decimal arithmetic uses the caller's context. Density is in kg/m³,
temperature in K, specific internal energy in J/kg and pressure in Pa.
"""
from decimal import Decimal as D
from typing import NamedTuple

import numpy as np

from . import water_force
from .water_averages import PI, SPEEDS
from .water_isobar import AMBIENT


class Columns(NamedTuple):
    """Jacobian of (pressure, specific energy) with respect to (rho, T)."""
    pr_t: D
    pt: D
    er_t: D
    cv: D

    @property
    def pe(self):
        return self.pt/self.cv

    @property
    def pr_e(self):
        return self.pr_t-self.pe*self.er_t

    def temperature(self, dr, de):
        return (de-self.er_t*dr)/self.cv

    def pressure(self, dr, de):
        return self.pr_t*dr+self.pt*self.temperature(dr, de)


def columns(eos, r, t, step):
    """Differentiate the decimal Helmholtz readings in the two SI coordinates."""
    if min(r, t, step) <= 0:
        raise ValueError('positive state and derivative step required')

    def difference(a, b):
        right = eos.pressure_energy(r+a, t+b)
        left = eos.pressure_energy(r-a, t-b)
        return [(u-v)/(2*step) for u, v in zip(right, left)]

    pr, er = difference(step, D(0))
    pt, cv = difference(D(0), step)
    if min(pr, pt, cv) <= 0:
        raise ValueError('expected positive liquid derivatives')
    return Columns(pr, pt, er, cv)


class Midpoint(NamedTuple):
    rho: D
    temp: D
    jacobian: Columns

    def pressure(self, dr, de):
        return self.jacobian.pressure(dr, de)


def location(rho0, ambient, dr, de):
    """R293 evaluates at the tangent estimate for T, not the flashed midpoint."""
    return rho0+dr/2, AMBIENT+ambient.temperature(dr, de)/2


def evaluate(eos, rho0, ambient, dr, de, step):
    r, t = location(rho0, ambient, dr, de)
    return Midpoint(r, t, columns(eos, r, t, step))


def increments(rho, energy, rho0, shift=0):
    """Subtract the physical mean kinetic energy and compensate a datum shift.

    energy is J in J/m³, before changing the datum by shift J/kg.
    """
    if rho.shape != energy.shape or rho.ndim != 1 or min(rho) <= 0:
        raise ValueError('paired positive densities and energy profile required')
    kinetic = rho*sum(w*w for w in SPEEDS)/2
    total = energy+rho*shift+kinetic
    return rho-rho0, (total-kinetic)/rho-shift


def leading(modes, n):
    """Limit from point states alone. Remove R328's t² bias scaling."""
    samples = water_force.phase_derivatives(modes, n)
    fields = water_force.leading(samples)
    return {key: value/(2*PI/n)**2 for key, value in fields.items()}


def comparison(a, b, floor):
    """Compare signed samples, requiring both to be resolved."""
    if a.shape != b.shape:
        raise ValueError('matching phases required')
    resolved = (abs(a) > floor) & (abs(b) > floor)
    return dict(same=int(sum(resolved & (a*b > 0))),
                opposite=int(sum(resolved & (a*b < 0))),
                unresolved=int(sum(~resolved)))


def budget(full, added, midpoint, floor):
    """Local sign comparison and mean square cross term on one lattice."""
    cross = 2*sum(full*added)/len(full)
    residual = sum(midpoint**2-full**2-added**2)/len(full)-cross
    return dict(full_vs_added=comparison(full, added, floor),
                full_vs_midpoint=comparison(full, midpoint, floor),
                cross=float(cross), square_residual=float(abs(residual)))
