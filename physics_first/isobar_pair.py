"""R322. Instantaneous translation of point states on a single isobar.

Use exact rational arithmetic. Cell index order is (y, x), face normals
point right and up. This diagnostic makes no change to the water stepper.
"""
from fractions import Fraction as F
from typing import NamedTuple

import numpy as np

from .cell_energy import incoming, power, share
from .disk_circulation import Edges
from .flux_work import crossing, face_means
from .water_translation import Isobar


class Point(NamedTuple):
    rho: F
    energy: F    # G = rho * shifted specific energy, J/m³
    slope: F     # dG/d(rho) on the isobar, J/kg

    def shifted(self, delta: F):
        return Point(self.rho, self.energy+delta*self.rho, self.slope+delta)


class Pair(NamedTuple):
    mass: F      # per unit normal speed, kg/m³
    energy: F    # internal only, per unit normal speed, J/m³


def transfer(a: Point, b: Point) -> Pair:
    """Intersect tangents. Choose the midpoint only for coincident lines."""
    if not all(isinstance(x, F) for x in (*a, *b)):
        raise TypeError('use exact rational points')
    if min(a.rho, b.rho) <= 0 or (a.rho == b.rho and a != b):
        raise ValueError('expected positive densities on one differentiable graph')
    dr = b.rho-a.rho
    dq = b.slope-a.slope
    mean_q = (a.slope+b.slope)/2
    defect = mean_q*dr-(b.energy-a.energy)
    if not dq and defect:
        raise ValueError('distinct parallel tangents')
    shift = defect/dq if dq else F(0)
    return Pair((a.rho+b.rho)/2+shift, (a.energy+b.energy)/2+mean_q*shift-dq*dr/4)


class Translation(NamedTuple):
    stored: Edges
    mass: Edges
    internal: Edges
    dual: tuple[Edges, Edges]
    momentum: tuple[Edges, Edges]
    kinetic: Edges
    total: Edges
    dr: np.ndarray
    dm: Edges
    dk: np.ndarray
    dh: np.ndarray
    dp: np.ndarray


def assemble(a: Isobar, speeds: tuple[F, F], pressure: F, h: F) -> Translation:
    """Transport mass through primal and dual cuts, keeping R294 storage."""
    if (a.rho.ndim != 2 or min(a.rho.shape) < 3 or len(speeds) != 2
            or any(x.shape != a.rho.shape for x in a)
            or h <= 0 or pressure <= 0 or np.any(a.pe <= 0)):
        raise ValueError('invalid grid, spacing or isobar')
    if (any(not isinstance(x, F) for field in a for x in field.flat)
            or not all(isinstance(x, (int, F)) for x in (*speeds, pressure, h))):
        raise TypeError('use exact rational states')
    velocity = Edges(*(np.full_like(a.rho, F(w)) for w in speeds))
    stored = Edges(*(r*w for r, w in zip(face_means(a.rho), velocity)))
    slope = a.s-a.rho*a.pr/a.pe
    points = np.empty_like(a.rho)
    for i in np.ndindex(points.shape):
        points[i] = Point(a.rho[i], a.rho[i]*a.s[i], slope[i])
    mass, internal = (Edges(*(np.empty_like(a.rho) for _ in speeds)) for _ in range(2))
    for j, w in enumerate(speeds):
        neighbor = np.roll(points, -1, axis=1-j)
        for i in np.ndindex(points.shape):
            pair = transfer(points[i], neighbor[i])
            mass[j][i], internal[j][i] = w*pair.mass, w*pair.energy

    dr = incoming(mass, h)
    cuts = [[crossing(face_means(m)[i], u, 1-j) for j, m in enumerate(mass)]
            for i, u in enumerate(velocity)]
    dual = tuple(Edges(*(cut.mass for cut in row)) for row in cuts)
    momentum = tuple(Edges(*(cut.momentum for cut in row)) for row in cuts)
    dm = Edges(*(incoming(flux, h) for flux in momentum))
    dk = power(velocity, dm, dr)
    kinetic = Edges(*(share([row[j].kinetic for row in cuts]) for j in range(2)))
    total = kinetic+internal+Edges(*(w*pressure for w in velocity))
    dh = incoming(total, h)
    dp = a.pr*dr+a.pe*(dh-dk-a.s*dr)/a.rho
    return Translation(stored, mass, internal, dual, momentum, kinetic, total, dr, dm, dk, dh, dp)
