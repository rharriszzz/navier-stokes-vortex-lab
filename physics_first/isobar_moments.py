"""R323. Isolated first moments per unit depth at uniform velocity.

Cell centers (x,y) = (column,row)*h. Cut i of a cell lies on its positive
side. Subtract a translating exterior before taking any moments.
"""
from fractions import Fraction as F
from typing import NamedTuple

import numpy as np

from .disk_circulation import Edges
from .flux_work import face_means
from .isobar_pair import Translation
from .water_translation import Isobar, evaluate


class Moments(NamedTuple):
    excess_mass: F
    momentum: tuple[F, F]
    first_rate: tuple[F, F]
    error: tuple[F, F]
    cross: tuple[F, F]  # y momentum through x cuts, x momentum through y cuts
    torque: F
    pressure_peak: F


def centered(a: Isobar, speeds, pressure: F, h: F) -> Translation:
    """Expose the cuts of the R320 volume control in R322's layout."""
    result = evaluate(a, pressure, speeds, h)
    b = result.budget
    dual = tuple(Edges(*(face_means(m)[i] for m in b.mass)) for i in range(2))
    momentum = tuple(Edges(*(w*f for f in cuts)) for w, cuts in zip(speeds, dual))
    internal = Edges(*(w*g for w, g in zip(speeds, face_means(a.rho*a.s))))
    total = Edges(*(c+g+w*pressure for c, g, w in zip(b.kinetic_flux, internal, speeds)))
    return Translation(b.mass, b.mass, internal, dual, momentum, b.kinetic_flux, total,
                       b.density_rate, b.momentum_rate, b.kinetic, result.total.volume,
                       result.dp.volume)


def arrays(fields):
    """Iterate component arrays of the nested cut and rate records."""
    if isinstance(fields, np.ndarray):
        yield fields
    else:
        for item in fields:
            yield from arrays(item)


def margin(field, exterior):
    """Check both outer layers individually, even if opposing fluxes cancel."""
    if (field.ndim != 2 or min(field.shape) < 5 or
            any(np.any(side != exterior) for side in
                (field[:2], field[-2:], field[:, :2], field[:, -2:]))):
        raise ValueError('nonuniform exterior or insufficient margin')


def deposit(cuts, background, h):
    """Remove exterior flux and give each interior cut two opposite receipts."""
    result = np.full_like(cuts.x, F(0))
    for j, (flux, base) in enumerate(zip(cuts, background, strict=True)):
        margin(flux, base)
        # First index now runs in the direction of transfer. No wrap.
        change = (flux-base).swapaxes(0, 1-j)
        dst = result.swapaxes(0, 1-j)
        dst[:-1] -= change[:-1]
        dst[1:] += change[:-1]
    return result/h


def audit(a: Isobar, field: Translation, exterior, speeds, pressure, h, coupled: bool):
    """Check the local and global budgets using finite, background-free cuts."""
    r0, s0, *_ = exterior
    if h <= 0 or any(b.shape != a.rho.shape for b in arrays((a, field))):
        raise ValueError('spacing or field shape')
    for column, value in zip(a, exterior, strict=True):
        margin(column, value)
    for rate in arrays((field.dr, field.dm, field.dk, field.dh, field.dp)):
        margin(rate, F(0))

    def inventory(name, rate, cuts, base):
        if rate.sum() or np.any(rate != deposit(cuts, base, h)):
            raise ValueError(f'{name} rate or sum')

    mass0 = tuple(r0*w for w in speeds)
    ke0 = sum(w*w for w in speeds)/2
    inventory('mass', field.dr, field.mass, mass0)
    inventory('kinetic', field.dk, field.kinetic, [ke0*m for m in mass0])
    inventory('internal', field.dh-field.dk, field.internal, [s0*m for m in mass0])
    inventory('total', field.dh, field.total, [(s0+ke0)*m+pressure*w
                                             for m, w in zip(mass0, speeds)])

    def forward(x, i):
        # Extend by the unchanged exterior, never by the opposite edge.
        out = x.copy()
        line = out.swapaxes(0, 1-i)
        line[:-1] = line[1:].copy()
        return out

    def kinetic_flux(f):
        # Two equal splits, first to the dual cuts and then back to cells.
        energy = np.full_like(f, F(0))
        for i, speed in enumerate(speeds):
            line = f.swapaxes(0, 1-i)
            previous = line.copy()
            previous[1:] = line[:-1]
            energy += speed**2*(previous.swapaxes(0, 1-i)+2*f+forward(f, i))/8
        return energy

    rho, dr = a.rho, field.dr
    g = rho*a.s
    q = a.s-rho*a.pr/a.pe
    kinetic = np.full_like(rho, F(0))
    for i, w in enumerate(speeds):
        margin(field.stored[i], mass0[i])
        rface = (rho+forward(rho, i))/2
        dface = (dr+forward(dr, i))/2
        if np.any(field.stored[i] != w*rface) or np.any(field.dm[i] != w*dface):
            raise ValueError('stored momentum or acceleration')
        inventory('dual mass', dface, field.dual[i], mass0)
        inventory('momentum', field.dm[i], field.momentum[i], [w*m for m in mass0])
        for j, f in enumerate(field.mass):
            through = (f+forward(f, i))/2
            if np.any(field.dual[i][j] != through) or np.any(field.momentum[i][j] != w*through):
                raise ValueError('dual transfer')
        # Differentiate each face's P²/(2r) and give half to each neighbor.
        dk = w*field.dm[i]-w*w*dface/2
        kinetic += dk/2
        cells = kinetic.swapaxes(0, 1-i)
        cells[1:] += dk.swapaxes(0, 1-i)[:-1]/2
        f, jg = field.mass[i], field.internal[i]
        if np.any(field.kinetic[i] != kinetic_flux(f)):
            raise ValueError('shared kinetic flux')
        if np.any(field.total[i] != field.kinetic[i]+jg+w*pressure):
            raise ValueError('absolute pressure work')
        if coupled:
            for r, energy, slope in ((rho, g, q), (forward(rho, i), forward(g, i), forward(q, i))):
                if np.any(jg-w*energy != slope*(f-w*r)):
                    raise ValueError('face tangent')
        elif np.any(f != w*rface) or np.any(jg != w*(g+forward(g, i))/2):
            raise ValueError('centered control')
    residual = field.dh-kinetic-q*dr
    if np.any(kinetic != field.dk) or np.any(field.dp != a.pe*residual/rho):
        raise ValueError('kinetic storage or pressure differential')
    if coupled and np.any(residual):
        raise ValueError('isobar residual')


def measure(rho, field: Translation, r0: F, speeds, h: F, origin=(0, 0)) -> Moments:
    """After audit, compare direct rates, integrated fluxes and R294 storage."""
    u, v = speeds
    area = h*h
    y, x = np.indices(rho.shape, dtype=object)
    x, y = x*h-origin[0], y*h-origin[1]
    # The y face lies at (x,y+h/2) and the x face at (x+h/2,y).
    torque = ((x*field.dm.y).sum()-(y*field.dm.x).sum())*area
    first = tuple(area*(p*field.dr).sum() for p in (x, y))
    mass = area*(rho-r0).sum()

    def integral(cuts):
        return tuple(area*(f-w*r0).sum() for f, w in zip(cuts, speeds))

    momentum = integral(field.stored)
    if momentum != (mass*u, mass*v) or first != integral(field.mass):
        raise ValueError('mass moment or stored momentum sum')
    error = tuple(a-b for a, b in zip(first, momentum))
    cross = tuple(area*(f-r0*u*v).sum() for f in
                  (field.momentum[1].x, field.momentum[0].y))
    if (cross != (v*first[0], u*first[1]) or torque != cross[0]-cross[1]
            or torque != v*error[0]-u*error[1]):
        raise ValueError('torque or cross transfers')
    return Moments(mass, momentum, first, error, cross, torque, abs(field.dp).max())
