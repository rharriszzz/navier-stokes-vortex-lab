"""Fixed-circulation area balance in an axisymmetric (r,z) section, without swirl."""
from dataclasses import dataclass

import numpy as np
from scipy.special import i0e, i1e

from .axis_ring import GAMMA, NU, RADIUS, release
from .ring_contour import periodic_derivative
from .ring_radius import require, within
from .ring_snapshots import Rule, SampledSection, quadrature, spline

MM2 = 1e6  # m² to mm²
RATE_FLOOR = 1e-4  # mm²/s


def heat(r, z, square):
    """Analytic w and ∂t w in SI, with d(square)/dt = 4ν and r > 0."""
    w = r*release(r, z, np.sqrt(square))
    k = 2*r*RADIUS/square
    distance2 = (r-RADIUS)**2 + z*z
    # d log(exp(-k) I1(k))/dk = I0/I1 - 1/k - 1
    return w, w*(4*NU/square)*(distance2/square - .5 - k*(i0e(k)/i1e(k)-1))


def interior(section, level, stretch, viscous, rule=Rule()):
    """Integrate over the cut disk with measure dr dz. Rates in mm²/s."""
    rays, nodes, weights = quadrature(rule.radial, rule.angular)
    radius = section.cut(level, rays)
    points = section.center[:, None, None] + rays[:, :, None]*radius[:, None]*nodes

    def integral(field):
        return 2*np.pi*np.mean(radius**2 * (field(*points) @ weights))

    return dict(area_mm2=MM2*np.pi*np.mean(radius**2), flux=integral(section.value),
                flow=-MM2*integral(stretch), viscous=-MM2*integral(viscous)/level)


def outward(ur, uz, dr, dz):
    """Counterclockwise in the (r,z) plot. Outward normal times ds is (dz,−dr)."""
    return MM2*(ur @ dz - uz @ dr)


def boundary(section, level, velocity):
    """Independent velocity and vector diffusion fluxes on staggered angles."""
    rays, _, _ = quadrature(1, 256, .5)
    rim = (section.center[:, None] + rays*section.cut(level, rays)).T
    r, z = rim.T
    dr, dz = periodic_derivative(rim).T * (2*np.pi/len(rim))
    ur, uz = (field.ev(r, z) for field in velocity)
    flow = outward(ur, uz, dr, dz)
    drift = outward(ur+.25, uz-.125, dr, dz)-flow
    gradient = outward(section.value(r, z, dx=1), section.value(r, z, dy=1), dr, dz)
    cylindrical = -MM2*NU*((1/r) @ dz)  # w = level everywhere on the rim
    return dict(rim_flow=flow, drift=drift, cylindrical=cylindrical,
                rim_viscous=-NU*gradient/level+cylindrical)


def check_components(disk, rim):
    within(rim['drift'], 1e-8, 'rigid translation')
    for key in ('flow', 'viscous'):
        within(rim['rim_'+key]-disk[key], .01, key+' integral')


@dataclass
class Patch:
    section: SampledSection
    stretch: object
    viscous: object
    velocity: tuple

    @classmethod
    def sampled(cls, r, z, frame, center, degree=5, **kwargs):
        ur, uz, w, stretch, viscous = frame
        section = SampledSection(r, z, w, center, degree, **kwargs)
        fields = [spline(r, z, values, degree) for values in (stretch, viscous, ur, uz)]
        return cls(section, fields[0].ev, fields[1].ev, tuple(fields[2:]))

    def alternative(self, fraction, rule=Rule(), offset=0):
        section = self.section.displaced(offset)
        row = section.solve(fraction, rule)
        return interior(section, row['level_s'], self.stretch, self.viscous, rule)

    def reconstruct(self, fraction, level, area):
        section = self.section
        require(.16 < level/section.scale < .82, 'saved level outside certified band')
        disk = interior(section, level, self.stretch, self.viscous)
        within(disk['area_mm2']/area-1, 1e-9, 'saved area')
        within(disk['flux']/GAMMA-fraction, 1e-9, 'saved flux')
        checks = section.independent(dict(level_s=level, **disk), self.velocity, fraction)
        rim = boundary(section, level, self.velocity)
        check_components(disk, rim)
        return dict(level_s=level, **disk, **checks, **rim)


def weights(n, stride=1):
    """Composite Simpson weights for n uniform intervals, in units of one fine step."""
    require(n >= 0 and stride in (1, 2), 'invalid interval or stride')
    m, tail = divmod(n, stride)
    w = np.zeros(n+1)
    v = w[::stride]
    even = m if m % 2 == 0 else max(0, m-3)
    for j in range(0, even, 2):
        v[j:j+3] += (stride/3)*np.array([1., 4., 1.])
    if m == 1:
        v[:] = stride/2
    elif m % 2:
        v[-4:] += (3*stride/8)*np.array([1., 3., 3., 1.])
    if tail:
        w[-2:] += .5
    return w


def integral_budget(values, errors, dt):
    """Return signed area and separate absolute errors, all in mm²."""
    n = len(values)-1
    w = dt*weights(n)
    area = w @ values
    return dict(area=area, measurement=abs(w) @ errors,
                trapezoid=abs(np.trapezoid(values, dx=dt)-area),
                interval=abs(dt*(weights(n, 2) @ values)-area))


def derivative_weights(size, j, count=5, stride=1):
    """Shift an odd centered stencil at the ends without changing its spacing."""
    require(0 <= j < size and count in (3, 5) and stride in (1, 2), 'invalid stencil')
    require(size >= count*stride, 'insufficient samples')
    center = min(count//2, j//stride)
    center = max(center, count-1-(size-1-j)//stride)
    nodes = np.arange(count)-center
    w = np.zeros(size)
    w[j+stride*nodes] = np.linalg.solve(
        np.vander(nodes, increasing=True).T, np.eye(count)[1])/stride
    return w


def slope_budget(areas, errors, j, dt, relative_scale):
    """Independent derivative from observed areas, with absolute errors in mm²/s."""
    w = derivative_weights(len(areas), j)/dt
    slope = w @ (areas-areas[0])

    def variation(count, stride):
        alternate = derivative_weights(len(areas), j, count, stride)/dt
        return abs(alternate @ (areas-areas[0])-slope)

    return dict(slope=slope, measurement=abs(w) @ errors, scale=abs(slope)*relative_scale,
                order=variation(3, 1), interval=variation(5, 2), floor=RATE_FLOOR)
