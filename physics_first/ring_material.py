"""Material curves on an archived axisymmetric no-swirl flow. SI throughout."""
import numpy as np
from scipy.interpolate import CubicSpline, interp1d

from .axis_ring import GAMMA, NU
from .ring_contour import periodic_derivative
from .ring_radius import require, within
from .ring_snapshots import quadrature, spline


def cross(a, b):
    return a[..., 0]*b[..., 1] - a[..., 1]*b[..., 0]


def inside(points, r, z):
    require(np.isfinite(points).all() and
            np.all(points > [r[0], z[0]]) and np.all(points < [r[-1], z[-1]]),
            'point outside patch or nonfinite')


def polygon_radius(vertices, angles):
    """Intersection with an oriented edge, given a single positive winding."""
    theta = np.unwrap(np.arctan2(vertices[:, 1], vertices[:, 0]))
    j = np.searchsorted(theta, (angles-theta[0]) % (2*np.pi)+theta[0]) % len(theta)
    a, b = vertices[j-1], vertices[j]
    ray = np.stack((np.cos(angles), np.sin(angles)), axis=-1)
    return cross(a, b)/cross(ray, b-a)


def geometry(loops, center):
    """Certify a star fan about the carried marker and strictly nested polygons."""
    relative = loops-center
    following = np.roll(relative, -1, axis=1)
    increments = np.arctan2(cross(relative, following), (relative*following).sum(axis=-1))
    require(increments.min() > 0 and increments.max() < .2, 'angular resolution or orientation')
    within(increments.sum(axis=1)-2*np.pi, 1e-10, 'winding')
    chords = np.linalg.norm(following-relative, axis=-1)
    require(chords.max() < .00025, 'chord resolution')
    # Between consecutive vertex directions of either polygon, each cut
    # hits one straight edge. Two such edges can cross at most once.
    gap = np.inf
    for inner, outer in zip(relative[:-1], relative[1:], strict=True):
        both = np.concatenate((inner, outer))
        angles = np.arctan2(both[:, 1], both[:, 0])
        gap = min(gap, np.min(polygon_radius(outer, angles)-polygon_radius(inner, angles)))
    require(gap > 1e-10, 'material curves touch or cross')
    return dict(min_angle=increments.min(), max_angle=increments.max(),
                chord=chords.max(), gap=gap)


def track(r, z, velocities, initial, dt, *, degree=5, linear=False, stride=1,
          steps=4, validate=None):
    """RK4 at fixed label order. Interpolate sampled velocities, never evolve the flow."""
    t = np.arange(len(velocities), dtype=float)
    require(stride in (1, 2) and (len(t)-1) % stride == 0 and steps > 0, 'invalid sampling')
    samples = velocities[::stride].astype(float)
    interpolate = (interp1d(t[::stride], samples, axis=0, bounds_error=True) if linear else
                   CubicSpline(t[::stride], samples, axis=0, extrapolate=False))

    def velocity(time):
        fields = [spline(r, z, data, degree) for data in interpolate(time)]

        def evaluate(points):
            inside(points, r, z)
            return np.column_stack([field.ev(*points.T) for field in fields])
        return evaluate

    x = np.array(initial, float)
    inside(x, r, z)
    if validate:
        validate(x)
    yield x
    h = dt/steps
    start = velocity(0)
    for j in range(len(t)-1):
        for k in range(steps):
            middle = velocity(j+(k+.5)/steps)
            end = velocity(j+(k+1)/steps)
            a = start(x)
            b = middle(x+.5*h*a)
            c = middle(x+.5*h*b)
            d = end(x+h*c)
            x = x+h/6*(a+2*b+2*c+d)
            inside(x, r, z)
            if validate:
                validate(x)
            start = end
        yield x


def measure(rim, center, fields, radial=24):
    """Integrate on a fan and on its rim. Labels need not stay evenly spaced in angle."""
    ur, uz, w, stretch, q = fields
    r, z = rim.T
    displacement = rim-center
    modes = np.fft.rfft(displacement, axis=0)
    tail = np.linalg.norm(modes[3*len(rim)//8:])/np.linalg.norm(modes)
    require(tail < 1e-5, 'unresolved rim modes')
    tangent = periodic_derivative(rim)*(2*np.pi/len(rim))
    dr, dz = tangent.T
    jac = cross(displacement, tangent)
    require(jac.min() > 0, 'folded fan')
    _, nodes, weights = quadrature(radial, 1)
    points = center + displacement[:, None, :]*nodes[:, None]
    x, y = np.moveaxis(points, -1, 0)

    def integral(field):
        return jac @ (field.ev(x, y) @ weights)

    u, v = ur.ev(r, z), uz.ev(r, z)
    omega = w.ev(r, z)
    cylinder = NU*((omega/r) @ dz)
    gradient = NU*(w.ev(r, z, dx=1) @ dz - w.ev(r, z, dy=1) @ dr)
    return dict(area=.5*jac.sum(), volume=jac @ (x @ weights), circulation=integral(w),
                flow=u @ dz-v @ dr, viscous=gradient+cylinder,
                green_area=displacement[:, 0] @ dz,
                green_volume=.5*((r-center[0])*(r+center[0])) @ dz,
                loop=-(u @ dr+v @ dz), disk_flow=-integral(stretch), disk_viscous=integral(q),
                cylinder=cylinder, gradient=gradient, w_min=omega.min(), w_max=omega.max(),
                max_r=r.max(), max_stretch=abs(stretch.ev(r, z)).max(),
                max_q=abs(q.ev(r, z)).max(), perimeter=np.linalg.norm(tangent, axis=1).sum(),
                tail=tail, min_jacobian=jac.min())


def check_integrals(row, start):
    require(np.isfinite(list(row.values())).all() and row['area'] > 0 and
            row['volume'] > 0 and row['w_min'] > 0 and row['circulation'] > 0,
            'invalid material section')
    for name in ('area', 'volume'):
        within(row['green_'+name]/row[name]-1, 1e-8, 'Green '+name)
    within(row['volume']/start['volume']-1, 5e-5, 'volume drift')
    within((row['loop']-row['circulation'])/GAMMA, 5e-5, 'velocity circulation')
    within(row['flow']-row['disk_flow'], 1e-8, 'flow rate')
    within(row['viscous']-row['disk_viscous'], 1e-6, 'viscous rate')


def ratio(value, error, base, base_error):
    """Positive denominator. Return ratio and two-ended absolute uncertainty."""
    require(0 <= base_error < base and error >= 0, 'invalid ratio error')
    result = value/base
    return result, (error+abs(result)*base_error)/(base-base_error)
