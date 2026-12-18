"""R308 changes in instantaneous circulation for a uniform x velocity, in SI."""
from math import cos, radians, sin

import numpy as np

from . import disk_circulation as finite
from . import elliptic_circulation as local
from . import elliptic_torque as ellipse
from . import flux_work
from .acoustic_initial_state import P0
from .disk_circulation import Edges
from .elliptic_enstrophy import interior
from .elliptic_torque_check import ROUNDOFF
from .isolated_torque import require_margin, stream

SPEED = .08


def increments(x, y, h, degrees, speed):
    """Independent integrals of −U ωₓ over the square and U ω nₓ on its rim."""
    c, s = cos(radians(degrees)), sin(radians(degrees))
    a, b = local.ALPHA, local.BETA
    t, w = np.polynomial.legendre.leggauss(local.AREA_ORDER)
    dx, dy = np.meshgrid(t*h/2, t*h/2)
    px, py = x[:, None]+dx.ravel(), y[:, None]+dy.ravel()
    X, Y = c*px+s*py, c*py-s*px
    r = 1 - (a*X**2 + b*Y**2)
    B = a*a*X**2 + b*b*Y**2
    qx, bx = 2*(a*c*X-b*s*Y), 2*(a*a*c*X-b*b*s*Y)
    d2, d3 = -56*ellipse.C*r**6, 336*ellipse.C*r**5
    wx = (2*local.TRACE*d2 + 4*B*d3)*qx + 4*d2*bx
    area = -speed*(h*h/4)*(wx @ np.outer(w, w).ravel())

    t, w = np.polynomial.legendre.leggauss(local.EDGE_ORDER)
    mxx, mxy, myy = a*c*c+b*s*s, (a-b)*s*c, a*s*s+b*c*c
    edge = np.zeros_like(area)
    for side in (-1, 1):
        px, py = x[:, None]+side*h/2, y[:, None]+t*h/2
        mx, my = mxx*px+mxy*py, mxy*px+myy*py
        r = 1 - (px*mx+py*my)
        omega = 16*ellipse.C*r**6*(local.TRACE*r-14*(mx*mx+my*my))
        edge += side*speed*(h/2)*(omega @ w)
    return area, edge


def reference(core: dict, h: float, degrees: float) -> tuple[dict, dict]:
    """Positive speed increments. The exact integrals are linear in speed."""
    x, y = local.centers(core['j'], core['i'], h)
    area, edge = np.empty((2, len(x)))
    for start in range(0, len(x), 1024):
        k = slice(start, start+1024)
        area[k], edge[k] = increments(x[k], y[k], h, degrees, SPEED)
    scale = (h*ellipse.OMEGA)**2
    errors = dict(increment=np.max(abs(area+edge))/scale)
    for name, sign in [('plus', 1), ('minus', -1)]:
        total = (core['advection']+sign*area) + (core['outward']+sign*edge)
        errors[name] = np.max(abs(total))/scale
    if not all(v < local.QUADRATURE for v in errors.values()):
        raise ValueError(f'translated area and boundary disagree: {errors}')
    return dict(area=area, edge=edge), errors


def leading(core: dict, h: float, degrees: float, speed: float) -> dict:
    """Separate the h² contributions from differencing and initial loop bias."""
    x, y = local.centers(core['j'], core['i'], h)
    c, s = cos(radians(degrees)), sin(radians(degrees))
    X, Y = c*x+s*y, c*y-s*x
    a, b = local.ALPHA, local.BETA
    r = 1 - (a*X**2+b*Y**2)
    d3, d4, d5 = 336*ellipse.C*r**5, -1680*ellipse.C*r**4, 6720*ellipse.C*r**3

    def fifth(k):
        # Fifth derivative in the direction (1, k). q is quadratic.
        dx, dy = c+k*s, k*c-s
        p = 2*(a*X*dx+b*Y*dy)
        t = 2*(a*dx*dx+b*dy*dy)
        return d5*p**5 + 10*d4*p**3*t + 15*d3*p*t*t

    # Even part in k is ψ_xxxxx + 10 k² ψ_xxxyy + 5 k⁴ ψ_xyyyy.
    x5 = fifth(0)
    e1 = (fifth(1)+fifth(-1))/2 - x5
    e2 = (fifth(2)+fifth(-2))/2 - x5
    xy4 = (e2-4*e1)/60
    x3y2 = (e1-5*xy4)/10
    scale = -speed*h**4/core['gamma']
    return dict(derivative=scale*(x5+x3y2), sampling=scale*(x5-2*x3y2+xy4)/24)


def difference(field, j, i, h, weight):
    """Apply Lλ to finite samples with no periodic wrap."""
    near = (field[j, i+1]-field[j, i-1])/(2*h)
    far = (field[j, i+2]-field[j, i-2])/(4*h)
    return (1-2*weight)*near + 2*weight*far


def predict(psi, core, h, weight, speed):
    """Predict ΔAₕ directly from the five-point stream function Laplacian."""
    j, i = core['j'], core['i']
    side = len(psi)-1
    if any(k.min() < 4 or k.max() >= side-4 for k in (i, j)):
        raise ValueError('sample too close to exterior')
    loop = np.zeros_like(psi)
    loop[1:-1, 1:-1] = (np.diff(psi[:, 1:-1], n=2, axis=0)
                         + np.diff(psi[1:-1, :], n=2, axis=1))
    return -speed*difference(loop, j, i, h, weight)


def face_fields(psi, rho, nu, h, weight, speed):
    """Keep the background at the periodic cut and outside the finite stress grid."""
    perturbation = stream(psi, h)
    for field in perturbation:
        require_margin(field, 4)
    faces = Edges(perturbation.x+speed, perturbation.y)
    state = flux_work.rates(faces, rho, h, pressure=np.full_like(psi, P0), weight=weight)
    for field in (state.density, *state.face_density, *state.momentum, *state.acceleration):
        require_margin(field, 1)
    dr = max(np.max(abs(a)) for a in (state.density, *state.face_density))
    scaled = float(dr*h/(rho*(ellipse.PEAK+abs(speed))))
    if not scaled < ROUNDOFF:
        raise ValueError(f'density rate failed: {scaled}')

    # Crop only the duplicate positive faces. Give stress a complete exterior
    # layer so its finite divergence never sees a jump from U to zero.
    e = Edges(faces.x[:, :-1], faces.y[:-1, :])
    padded = Edges(np.pad(e.x, 1, constant_values=speed), np.pad(e.y, 1))
    stress = Edges(*(a[1:-1, 1:-1] for a in finite.stress(padded, h, nu)))
    original = finite.stress(interior(perturbation), h, nu)
    change = max(np.max(abs(a-b)) for a, b in zip(stress, original))
    scaled_stress = float(change*h*h/(nu*(ellipse.PEAK+abs(speed))))
    if not scaled_stress < ROUNDOFF:
        raise ValueError(f'stress acceleration changed: {scaled_stress}')
    adv = interior(state.acceleration)
    for field in stress:
        require_margin(field, 1)
    if not np.any(psi) and any(np.any(a) for a in (
            state.density, *state.face_density, *state.momentum, *adv, *stress)):
        raise ValueError('uniform flow has nonzero rate or circulation')
    return dict(loop=e, transport=adv, stress=stress), dict(density=scaled, stress=scaled_stress)


def fields(psi, rho, nu, h, weight, speed):
    """Check the original finite loops, retaining access to faces for R311."""
    faces, errors = face_fields(psi, rho, nu, h, weight, speed)
    curls = {key: finite.curl(value, h) for key, value in faces.items()}
    for field in curls.values():
        require_margin(field, 1)
    if not np.any(psi) and any(np.any(a) for a in curls.values()):
        raise ValueError('uniform flow has nonzero circulation')
    return curls, errors


def sample(psi, rho, nu, h, weight, speed, core):
    curls, errors = fields(psi, rho, nu, h, weight, speed)
    idx = core['j'], core['i']
    return {key: (h*h)*a[idx] for key, a in curls.items()}, errors
