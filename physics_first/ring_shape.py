"""Uniform area moments on saved (r,z) sections. Geometry in m, results in mm and s."""
import numpy as np

from .axis_ring import RADIUS
from .ring_contour import periodic_derivative
from .ring_material import cross
from .ring_overlap import TURN, radial_curve
from .ring_radius import require, within
from .ring_snapshots import quadrature
from .ring_snapshots_check import passed
from .ring_spin import Reading
from .ring_width import monomials, principal, tensor

TERMS = ('area', 'cx', 'cy', 'cxx', 'cxy', 'cyy')
ORIGIN = np.array([RADIUS, 0.])
FLOOR = 1e-6


def green(rim):
    """Use the r primitive of each monomial, integrating against dz in label order."""
    center = rim.mean(axis=0)
    arm = 1000*(rim-center)
    modes = np.fft.rfft(arm, axis=0)
    tail = np.linalg.norm(modes[3*len(rim)//8:])/np.linalg.norm(modes)
    require(tail < 1e-5, 'unresolved rim')
    tangent = periodic_derivative(arm)*(TURN/len(rim))
    require(cross(arm, tangent).min() > 0, 'reversed or folded rim')
    x, y = arm.T
    weight = x*tangent[:, 1]
    area = weight.sum()
    require(area > 0, 'nonpositive area')
    cx = weight @ x/(2*area)
    cy = weight @ y/area
    centroid = 1000*(center-ORIGIN)+[cx, cy]
    return np.array([area, *centroid, weight @ (x*x)/(3*area)-cx*cx,
                     weight @ (x*y)/(2*area)-cx*cy, weight @ (y*y)/area-cy*cy])


def disk(center, radius, count=512, order=8):
    """Interior quadrature in geometric angle and radius, centered in two passes."""
    rays, nodes, weights = quadrature(order, count, .5)
    rho = 1000*radius(rays)
    require(np.isfinite(rho).all() and rho.min() > 0, 'invalid ray')
    pts = ((rays.T*rho[:, None])[:, None, :]*nodes[:, None]).reshape(-1, 2)
    mass = (TURN/count*rho[:, None]**2*weights).ravel()
    area = mass.sum()
    mean = mass @ pts/area
    cov = mass @ monomials(pts-mean)[:, 3:]/area
    return np.r_[area, mean+1000*(center-ORIGIN), cov]


def polar_check(rim, center, cut=None):
    if cut is None:
        radius = radial_curve(rim, center)

        def cut(rays):
            return radius(np.arctan2(rays[1], rays[0]))

    primary = disk(center, cut)
    errors = dict(independent=abs(primary-green(rim)),
                  angles=abs(primary-disk(center, cut, count=256)),
                  radial=abs(primary-disk(center, cut, order=4)))
    within(list(errors.values()), FLOOR, 'interior moments')
    return primary, errors


def marker_strip(rim, moments, distance):
    """Charge a boundary strip for uncertainty in A, centroid and centered moments."""
    delta = distance*1000
    length = 1000*TURN*np.mean(np.linalg.norm(periodic_derivative(rim), axis=1))
    strip = length*delta+np.pi*delta**2
    area = moments[0]
    require(0 <= strip < area and distance < .5e-6, 'marker distance or strip')
    radius = np.max(abs(1000*(rim-ORIGIN)-moments[1:3]), axis=0)+delta
    factor = strip/(area-strip)
    shift = radius*factor
    # First center at the unperturbed centroid. Re-centering subtracts the centroid shift outer product.
    products = np.outer(radius, radius)[np.triu_indices(2)]
    return np.r_[strip, shift, factor*(products+abs(moments[3:]))+factor**2*products]


def describe(values, errors):
    result = {k: Reading(x, e) for k, x, e in zip(TERMS, values, errors, strict=True)}
    cov, eps = tensor(result, 'c')
    axes = principal(cov, np.zeros((2, 2)), eps, 0.)
    require('angle' in axes, 'unresolved principal direction')
    for key in ('minor', 'major', 'gap', 'angle'):
        result[key] = axes[key]
    product = result['minor']*result['major']
    within(product.value-4*np.sqrt(np.linalg.det(cov)), 1e-10, 'width product')
    return dict(**result, product=product), eps


def turn(a, b):
    """Shortest signed change of an unoriented axis. Endpoints have independent errors."""
    difference = b-a
    angle = (difference.value+np.pi/2) % np.pi-np.pi/2
    require(abs(angle)+difference.error < np.pi/2, 'ambiguous axis step')
    return Reading(angle, difference.error)


def changes(history):
    start = history[0]
    rotation = 0.
    for j, row in enumerate(history):
        if j:
            rotation += turn(history[j-1]['angle'], row['angle']).value
        if j >= 2:
            direct = turn(history[j-2]['angle'], row['angle'])
            first = turn(history[j-2]['angle'], history[j-1]['angle'])
            second = turn(history[j-1]['angle'], row['angle'])
            within(first.value+second.value-direct.value, 1e-10, 'angle undersampling')
        out = {k: (row[k]/start[k]-Reading(1., 0.))*Reading(100., 0.)
               for k in ('minor', 'major', 'product', 'area')}
        out['excess'] = out['product']-out['area']
        out['turn_deg'] = Reading(np.degrees(rotation),
                                  np.degrees(row['angle'].error+start['angle'].error))
        yield out


def sign(value):
    return int(np.sign(value.value)) if passed(value.value, value.error) else 0


def decide(triple):
    require(len(triple) == 3, 'three outputs required')
    return {key: {3: 'positive', -3: 'negative'}.get(
        sum(sign(row[key]) for row in triple), 'unresolved') for key in triple[0]}


def flattening(history):
    """First qualifying window of three saved outputs, without interpolating onset."""
    for j in range(len(history)-2):
        result = decide(history[j:j+3])
        if result['minor'] == 'negative' and result['major'] == 'positive':
            return j
    return None


def forward(series, stride, dt):
    weights = np.array([-11., 18., -9., 2.])/(6*stride*dt)
    return sum((Reading(w, 0.)*series[j*stride] for j, w in enumerate(weights)),
               Reading(0., 0.))
