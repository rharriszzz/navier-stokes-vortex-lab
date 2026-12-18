"""R307 fixed-square integrals and the instantaneous material correction, in SI."""
from math import cos, radians, sin

import numpy as np

from . import elliptic_enstrophy as budget
from . import elliptic_torque as ellipse

ALPHA, BETA = ellipse.MAJOR**-2, ellipse.MINOR**-2
TRACE = ALPHA + BETA
CORE = .1 * ellipse.OMEGA
AREA_ORDER, EDGE_ORDER = 15, 16
QUADRATURE = 2e-11
LOOP_LIMIT, RATE_LIMIT = 1e-9, 1e-7
SIGN_LIMIT = 1e-6


def center_rate(nu: float) -> float:
    """Pointwise viscous rate per unit vorticity at the center, in 1/s."""
    return -14*nu*(TRACE**2 + 2*(ALPHA**2+BETA**2))/TRACE


def interior_squares(h: float, degrees: float) -> tuple[np.ndarray, np.ndarray]:
    """Indices j, i in the finite curl. Check all four vertices by convexity."""
    half = round(ellipse.HALF_SIDE/h)
    axis = np.arange(-half, half+1)*h
    x, y = axis[None, :], axis[:, None]
    c, s = cos(radians(degrees)), sin(radians(degrees))
    inside = ALPHA*(c*x+s*y)**2 + BETA*(c*y-s*x)**2 < 1
    return np.nonzero(inside[:-1, :-1] & inside[1:, :-1] & inside[:-1, 1:] & inside[1:, 1:])


def centers(j, i, h):
    half = round(ellipse.HALF_SIDE/h)
    return (i-half+.5)*h, (j-half+.5)*h


def area_integrals(x, y, h, degrees, nu):
    """Return Γ, fixed advective rate and viscous rate from interior polynomials."""
    t, w = np.polynomial.legendre.leggauss(AREA_ORDER)
    dx, dy = np.meshgrid(t*h/2, t*h/2)
    weights = np.outer(w, w).ravel()*(h*h/4)
    x = x[:, None] + dx.ravel()
    y = y[:, None] + dy.ravel()
    c, s = cos(radians(degrees)), sin(radians(degrees))
    X, Y = c*x+s*y, c*y-s*x
    a, b = ALPHA, BETA
    xx, yy = a*X**2, b*Y**2
    r = 1 - (xx+yy)
    B, G = a*xx+b*yy, a*a*xx+b*b*yy
    C = ellipse.C
    d1, d2, d3, d4 = 8*C*r**7, -56*C*r**6, 336*C*r**5, -1680*C*r**4
    omega = 2*TRACE*d1 + 4*B*d2
    adv = 16*a*b*(a-b)*X*Y*d1*d2
    lap = ((4*TRACE**2+8*(a*a+b*b))*d2 + (16*TRACE*B+32*G)*d3 + 16*B**2*d4)
    return np.array([omega @ weights, adv @ weights, nu*(lap @ weights)])


def edge_integrals(x, y, h, degrees, nu):
    """Return Γ, OUTWARD transport F and viscous rate by four edge integrals."""
    t, w = np.polynomial.legendre.leggauss(EDGE_ORDER)
    c, s = cos(radians(degrees)), sin(radians(degrees))
    M = np.array([[ALPHA*c*c+BETA*s*s, (ALPHA-BETA)*s*c],
                  [(ALPHA-BETA)*s*c, ALPHA*s*s+BETA*c*c]])
    result = np.zeros((3, len(x)))
    for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        px = x[:, None] + (nx-ny*t)*h/2
        py = y[:, None] + (ny+nx*t)*h/2
        mx, my = M[0, 0]*px+M[0, 1]*py, M[1, 0]*px+M[1, 1]*py
        r = 1 - (px*mx+py*my)
        dn_r = -2*(nx*mx+ny*my)
        dn_B = 2*(mx*(M[0, 0]*nx+M[0, 1]*ny) + my*(M[1, 0]*nx+M[1, 1]*ny))
        shape = TRACE*r - 14*(mx*mx+my*my)
        omega = 16*ellipse.C*r**6*shape
        dn_omega = 16*ellipse.C*r**5*(6*dn_r*shape + r*(TRACE*dn_r-14*dn_B))
        tangential = -8*ellipse.C*r**7*dn_r
        normal = 16*ellipse.C*r**7*(ny*mx-nx*my)
        result[0] += tangential @ w
        result[1] += (omega*normal) @ w
        result[2] += nu*(dn_omega @ w)
    return result*(h/2)


def reference(h: float, degrees: float, nu: float) -> tuple[dict, dict]:
    """Integrate all interior squares in bounded batches, then select the core."""
    j, i = interior_squares(h, degrees)
    x, y = centers(j, i, h)
    area, edge = np.empty((2, 3, len(i)))
    for start in range(0, len(i), 1024):
        batch = slice(start, start+1024)
        area[:, batch] = area_integrals(x[batch], y[batch], h, degrees, nu)
        edge[:, batch] = edge_integrals(x[batch], y[batch], h, degrees, nu)
    scale = h*h*ellipse.OMEGA
    errors = dict(loop=np.max(abs(area[0]-edge[0]))/scale,
                  transport=np.max(abs(area[1]+edge[1]))/(scale*ellipse.OMEGA),
                  stress=np.max(abs(area[2]-edge[2]))/(scale*nu*BETA))
    keep = area[0] >= h*h*CORE
    if not keep.any() or not np.array_equal(keep, edge[0] >= h*h*CORE):
        raise ValueError('inconsistent or empty core')
    if not all(v < QUADRATURE for v in errors.values()):
        raise ValueError(f'area and boundary disagree: {errors}')
    data = dict(j=j[keep], i=i[keep], gamma=area[0, keep], advection=area[1, keep],
                outward=edge[1, keep], diffusion=area[2, keep])
    return data, dict(interior=len(i), selected=len(data['i']), quadrature_errors=errors)


def extended_corners(h: float, degrees: float) -> np.ndarray:
    """Reevaluate the input at wider precision before repeating the stencil."""
    wide = np.longdouble
    if np.finfo(wide).eps >= np.finfo(float).eps:
        raise ValueError('extended precision unavailable')
    half = round(ellipse.HALF_SIDE/h)
    axis = (np.arange(-half, half+1, dtype=wide)+.5)*h
    x, y = axis[None, :], axis[:, None]
    theta = np.deg2rad(wide(degrees))
    c, s = np.cos(theta), np.sin(theta)
    q = ((c*x+s*y)/ellipse.MAJOR)**2 + ((c*y-s*x)/ellipse.MINOR)**2
    return -ellipse.C*np.maximum(1-q, 0)**8


def sample(psi, rho, nu, h, weight, data):
    """Take finite circulation and both fixed rates at the common core indices."""
    grid = budget.fields(psi, rho, nu, h, weight)
    indices = data['j'], data['i']
    return {key: (h*h)*field[indices] for key, field in
            [('loop', grid.omega), ('transport', grid.advection), ('stress', grid.viscous)]}


def residuals(data: dict, other: dict, gamma: np.ndarray, *, reflected=False) -> dict:
    """Compare signed integrals against the positive initial circulation."""
    errors = {}
    for key, value in data.items():
        if key in ('i', 'j'):
            continue
        odd = reflected and key in ('advection', 'outward', 'transport')
        errors[key] = float(np.max(abs(value - (-other[key] if odd else other[key]))/gamma))
    if not all(v < (LOOP_LIMIT if k in ('loop', 'gamma') else RATE_LIMIT)
               for k, v in errors.items()):
        raise ValueError(f'local comparison failed (reflection={reflected}): {errors}')
    return errors


def reflected_indices(data: dict, positive: dict, h: float) -> np.ndarray:
    """Match (x, y) at negative tilt to (x, −y) at positive tilt."""
    side = 2*round(ellipse.HALF_SIDE/h)
    ids = positive['j']*side + positive['i']
    target = (side-1-data['j'])*side + data['i']
    if not np.array_equal(np.sort(target), ids):
        raise ValueError('reflected core differs')
    return np.searchsorted(ids, target)


def rates(data: dict) -> dict:
    """Rates per true initial circulation, with initial sampling bias separate."""
    gamma = data['gamma']
    exact = data['diffusion']/gamma
    transport = (data['transport']+data['outward'])/gamma
    stress = data['stress']/gamma
    material = transport + stress
    return dict(bias=data['loop']/gamma-1, exact=exact, material=material,
                transport_error=transport, stress_error=stress-exact, error=material-exact)


def signs(exact, material):
    """Return disjoint false growth, false decay and unresolved masks."""
    unresolved = (abs(exact) <= SIGN_LIMIT) | (abs(material) <= SIGN_LIMIT)
    return ((exact < 0) & (material > 0) & ~unresolved,
            (exact > 0) & (material < 0) & ~unresolved, unresolved)
