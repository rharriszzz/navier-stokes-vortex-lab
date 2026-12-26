"""Independent laboratory-frame and analytic checks, with no new flow samples."""
from itertools import product

import numpy as np

from . import ring_strain
from .ring_direction_forward import NORMAL
from .ring_flight import CIRCULATION, RADIUS, SPEED
from .ring_radius import require, within
from .ring_radius_check import read
from .ring_sections import frame
from .ring_sides import SIDES, release


def check_geometry():
    experiment = release(.009)
    require((experiment.gap, experiment.core, experiment.gamma, experiment.tilt) ==
            (.009, .002, .0036, np.pi/6), 'changed release')
    require(ring_strain.RADIUS*1000 == RADIUS and
            experiment.gamma*1e6/2 == CIRCULATION, 'changed units')
    saved = read('r386/reference.csv')
    require(len(saved) == 8, 'reference count')
    for row in saved:
        require(int(row['target_clockwise']) == CIRCULATION*NORMAL[row['side']], 'signed target')
        within([float(row[k])-float(CIRCULATION) for k in ('flux', 'loop')], 1e-8, 'enclosed')
    for side, arc in zip(SIDES, (0, 180), strict=True):
        _, tangent, basis = frame(arc, experiment.gap, experiment.tilt)
        # frame() uses the second axis tangent × radial, the negative flight axis.
        radial = basis[0]
        flight = np.cross(radial, tangent)
        s = NORMAL[side]
        within(tangent-[0., s, 0.], 1e-14, 'tangent')
        within(radial-s*np.array([np.sqrt(3)/2, 0., -.5]), 1e-14, 'radial')
        within(flight-[.5, 0., np.sqrt(3)/2], 1e-14, 'flight')
        require(abs(radial @ flight) < 1e-14, 'basis')
        yield dict(side=side, tangent_y=tangent[1], radial_x=radial[0], radial_z=radial[2],
                   flight_x=flight[0], flight_z=flight[2], radius_mm=float(RADIUS),
                   enclosed_mm2_s=float(CIRCULATION), speed_mm_s=float(SPEED))


def integrate(angle, sign, circulation, radius, core, translation, order):
    """Use the full boundary velocity and normals in the laboratory plane."""
    require(sign in (-1, 1) and 0 < core < radius and order >= 4, 'manufactured geometry')
    theta = (np.arange(order)+.217)*2*np.pi/order
    normal = np.column_stack((np.cos(theta), np.sin(theta)))
    radial = sign*np.array([np.cos(angle), -np.sin(angle)])
    flight = np.array([np.sin(angle), np.cos(angle)])
    # Clockwise around the facing disk, counterclockwise around the far one.
    swirl = sign*circulation/(2*np.pi*core)
    velocity = swirl*normal[:, ::-1]*[1., -1.]+translation*flight
    divergence = -(velocity @ radial)/radius
    derivative = (divergence @ normal)*(2*np.pi*core/order)
    return derivative, radial, flight


def controls():
    for degrees, sign, c, core, extra, order in product(
            (0, 30, 90, -30), (1, -1), (1800., -1800., 0.), (.75, 2.), (0., 25.), (16, 64)):
        angle = np.deg2rad(degrees)
        d, radial, flight = integrate(angle, sign, c, 15., core, extra, order)
        error = within(d+c/30*flight, 1e-10, 'circular flight integral')
        within([radial @ d, flight @ d+c/30], 1e-10, 'axial and radial derivative')
        yield dict(degrees=degrees, sign=sign, circulation=c, core_mm=core,
                   translation=extra, order=order, x=d[0], z=d[1], radial=radial @ d,
                   axial=flight @ d, error=error)
