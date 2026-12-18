"""R311. Reconstruct circulation from independently integrated and grid faces (SI)."""
from math import factorial

import numpy as np

from . import disk_circulation as finite
from . import elliptic_circulation as local
from . import elliptic_face_rates as exact
from . import elliptic_torque as ellipse
from . import elliptic_translation as travel
from . import pressure_circulation as diagnostic
from .acoustic_initial_state import P0
from .disk_circulation import Edges

MARGIN = 5
AXES = ((1, 0), (-1, 0), (0, 1), (0, -1))


def margin(core, side):
    """No crossing the grid cut even at the furthest translated sample."""
    distance = min(int(min(a.min(), side-1-a.max())) for a in (core['i'], core['j']))
    if distance < MARGIN:
        raise ValueError('insufficient interior margin')
    return distance


def transverse_faces(core, h, degrees, nu, *, wide=False):
    """Integrate each needed face once. Leave unused entries NaN to expose holes."""
    dtype = np.longdouble if wide else np.float64
    half = round(ellipse.HALF_SIDE/h)
    side = 2*half
    margin(core, side)
    h, nu = dtype(h), dtype(nu)
    H = exact.hessian(degrees, dtype)
    nodes, weights = np.polynomial.legendre.leggauss(exact.WIDE_ORDER if wide else exact.ORDER)
    nodes, weights = nodes.astype(dtype), weights.astype(dtype)/2
    j, i = core['j'], core['i']
    means = {key: Edges(np.full((side+1, side), np.nan, dtype),
                        np.full((side, side+1), np.nan, dtype)) for key in exact.TERMS}
    maximum = 0.
    for component, (dx, dy) in enumerate(((0, 1), (1, 0))):
        used = np.zeros_like(means['loop'][component], dtype=bool)
        for a, b in ((0, 0), *AXES):
            used[j+b, i+a] = True
            used[j+b+dy, i+a+dx] = True
        row, col = np.nonzero(used)
        x = (col.astype(dtype)-half+dy/2)*h
        y = (row.astype(dtype)-half+dx/2)*h
        for sign in (-1, 1):
            X, Y = x+sign*dx*h/2, y+sign*dy*h/2
            q = (H[0]*X**2 + 2*H[1]*X*Y + H[2]*Y**2)/2
            if not np.all(q < 1):
                raise ValueError('additional transverse endpoint outside ellipse')
            maximum = max(maximum, float(q.max()))
        px = x[:, None]+nodes*dx*h/2
        py = y[:, None]+nodes*dy*h/2
        for key, vector in zip(exact.TERMS, exact.fields(px, py, H, nu), strict=True):
            means[key][component][used] = vector[component] @ weights
    return means, maximum


def measure(faces, core, h):
    """Return integrated C and B. For constant pressure the known force is zero."""
    sample = next(iter(faces.values())).x
    margin(core, sample.shape[1])
    p = np.full((sample.shape[0], sample.shape[1]+1), P0, sample.dtype)
    gradient = finite.gradient(p, h)
    if any(np.any(a) for a in gradient) or np.any(finite.curl(gradient, h)):
        raise ValueError('nonzero pressure contribution')
    # At uniform pressure the acceleration −grad(p)/ρ vanishes exactly.
    pressure = Edges(*(np.zeros_like(a) for a in gradient))
    j, i = core['j'], core['i']
    original, corrected = {}, {}
    for key, e in faces.items():
        original[key] = h*h*finite.curl(e, h)[j, i]
        if key in ('transport', 'advection'):
            field = diagnostic.separated(e, pressure, h)
        else:
            field = diagnostic.reconstructed(e, h)
        corrected[key] = h*h*field[j-1, i-1]
        if not np.isfinite(corrected[key]).all():
            raise ValueError('nonfinite or missing face')
    return original, corrected


def scalar_loops(values, x, y, h):
    """Apply Kᴮ to arbitrary stream samples using the expanded 13-point formula."""
    center = values(x, y)
    near = sum(values(x+a*h, y+b*h)-center for a, b in AXES)
    far = sum(values(x+2*a*h, y+2*b*h)-center for a, b in AXES)
    diagonal = sum(values(x+a*h, y+b*h)-center for a in (-1, 1) for b in (-1, 1))
    return near - (far-2*diagonal)/24


def stream_reference(core, h, degrees, nu):
    """Differentiate the reconstructed initial loop in the physical x direction."""
    theta = np.deg2rad(degrees)
    c, s = np.cos(theta), np.sin(theta)
    a, b = local.ALPHA, local.BETA

    def values(x, y):
        X, Y = c*x+s*y, c*y-s*x
        r = 1-a*X**2-b*Y**2
        psi = -ellipse.C*r**8
        psi_x = 16*ellipse.C*r**7*(a*c*X-b*s*Y)
        omega = 16*ellipse.C*r**6*((a+b)*r-14*(a*a*X**2+b*b*Y**2))
        return np.array([psi, -travel.SPEED*psi_x, nu*omega])

    x, y = local.centers(core['j'], core['i'], h)
    result = scalar_loops(values, x, y, h)
    return dict(zip(('loop', 'translation', 'diffusion'), result, strict=True))


def grid_increment(psi, core, h, weight):
    """Differentiate neighboring Kᴮ loops with the R308 discrete derivative."""
    margin(core, len(psi)-1)
    i, j = core['i'], core['j']

    def loop(offset):
        return scalar_loops(lambda x, y: psi[y, x], i+offset, j, 1)

    near = (loop(1)-loop(-1))/(2*h)
    far = (loop(2)-loop(-2))/(4*h)
    return -travel.SPEED*((1-2*weight)*near + 2*weight*far)


def derivatives(x, y, H):
    """Mixed derivatives from coefficients of −C [1−q(x+s,y+t)]⁸ to degree seven."""
    xx, xy, yy = H
    gx, gy = xx*x+xy*y, xy*x+yy*y
    factors = {(0, 0): 1-(x*gx+y*gy)/2, (1, 0): -gx, (0, 1): -gy,
               (2, 0): -xx/2, (1, 1): -xy, (0, 2): -yy/2}
    poly = {(0, 0): -ellipse.C}
    for _ in range(8):
        product = {}
        for (i, j), value in poly.items():
            for (a, b), factor in factors.items():
                if i+j+a+b <= 7:
                    k = i+a, j+b
                    product[k] = product.get(k, 0.) + value*factor
        poly = product
    return {(i, j): factorial(i)*factorial(j)*v for (i, j), v in poly.items()}


def leading(core, h, degrees):
    """Signed leading measurement and evolution errors for positive travel, per Γ."""
    x, y = local.centers(core['j'], core['i'], h)
    d = derivatives(x, y, exact.hessian(degrees))
    scale = travel.SPEED/core['gamma']
    return dict(measurement=3*scale*h**6*(d[7, 0]-d[5, 2]-d[3, 4]+d[1, 6])/640,
                R301=-scale*h**4*(d[5, 0]+d[3, 2])/6,
                R302=scale*h**6*(d[7, 0]+d[5, 2])/30)
