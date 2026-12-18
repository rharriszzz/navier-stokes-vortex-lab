"""R309 instantaneous circulation from exact Eulerian rates, in SI units."""
import numpy as np

from . import elliptic_circulation as local
from . import elliptic_torque as ellipse
from .elliptic_translation import SPEED

ORDER, WIDE_ORDER = 16, 20
TERMS = ('loop', 'advection', 'translation', 'diffusion')


def hessian(degrees, dtype=float):
    """Entries xx, xy, yy of the constant Hessian of q in grid coordinates."""
    angle = np.deg2rad(dtype(degrees))
    c, s = np.cos(angle), np.sin(angle)
    a, b = dtype(ellipse.MAJOR)**-2, dtype(ellipse.MINOR)**-2
    return 2*(a*c*c+b*s*s), 2*(a-b)*s*c, 2*(a*s*s+b*c*c)


def check_interior(x, y, h, H):
    """Actual corners and endpoints of transverse faces must all be in support."""
    xx, xy, yy = H
    maximum = 0.
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                   (.5, .5), (.5, -.5), (-.5, .5), (-.5, -.5)):
        X, Y = x+dx*h, y+dy*h
        q = (xx*X**2 + 2*xy*X*Y + yy*Y**2)/2
        if not np.all(q < 1):
            raise ValueError('loop or transverse face outside ellipse')
        maximum = max(maximum, np.max(q))
    return maximum


def fields(x, y, H, nu):
    """Vector velocity, base advection, +U increment and stress inside q < 1."""
    xx, xy, yy = H
    gx, gy = xx*x+xy*y, xy*x+yy*y
    r = 1-(x*gx+y*gy)/2
    d1, d2, d3 = 8*ellipse.C*r**7, -56*ellipse.C*r**6, 336*ellipse.C*r**5
    factor = d1**2*(xx*yy-xy**2)
    velocity = -d1*gy, d1*gx
    advection = factor*x, factor*y
    translation = SPEED*(d2*gx*gy+d1*xy), -SPEED*(d2*gx**2+d1*xx)
    common = d3*(gx**2+gy**2) + d2*(xx+yy)
    omega_x = common*gx + 2*d2*(xx*gx+xy*gy)
    omega_y = common*gy + 2*d2*(xy*gx+yy*gy)
    return velocity, advection, translation, (-nu*omega_y, nu*omega_x)


def integrate(x, y, h, H, nu, order, *, transverse):
    """Sum h times each oriented mean, choosing the averaging direction explicitly."""
    t, weights = np.polynomial.legendre.leggauss(order)
    t, weights = t.astype(x.dtype), weights.astype(x.dtype)
    result = np.zeros((len(TERMS), len(x)), dtype=x.dtype)
    for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        tx, ty = -ny, nx
        dx, dy = (nx, ny) if transverse else (tx, ty)
        px = x[:, None] + (nx+t*dx)*h/2
        py = y[:, None] + (ny+t*dy)*h/2
        for total, (ax, ay) in zip(result, fields(px, py, H, nu), strict=True):
            total += (tx*ax + ty*ay) @ weights
    return dict(zip(TERMS, result*(h/2), strict=True))


def stream_checks(x, y, h, degrees, nu):
    """Differentiate the five stream samples analytically in principal axes."""
    c, s = np.cos(np.deg2rad(degrees)), np.sin(np.deg2rad(degrees))
    a, b = local.ALPHA, local.BETA

    def scalars(px, py):
        X, Y = c*px+s*py, c*py-s*px
        r = 1-a*X**2-b*Y**2
        psi = -ellipse.C*r**8
        psi_x = 16*ellipse.C*r**7*(a*c*X-b*s*Y)
        omega = 16*ellipse.C*r**6*((a+b)*r - 14*(a*a*X**2+b*b*Y**2))
        return np.array([psi, -SPEED*psi_x, nu*omega])

    center = scalars(x, y)
    difference = sum(scalars(x+dx, y+dy)-center for dx, dy in ((h, 0), (-h, 0), (0, h), (0, -h)))
    return dict(zip(('loop', 'translation', 'diffusion'), difference, strict=True))


def reference(core, moving, h, degrees, nu):
    """Cross-check true edge rates, transverse means and symmetry on the R307 mask."""
    x, y = local.centers(core['j'], core['i'], h)
    gamma = core['gamma']
    if not (np.array_equal(x, -x[::-1]) and np.array_equal(y, -y[::-1])):
        raise ValueError('half-turn changes selected squares')
    H = hessian(degrees)
    checks = dict(max_q=check_interior(x, y, h, H))
    true = integrate(x, y, h, H, nu, ORDER, transverse=False)
    area = dict(loop=gamma, advection=core['advection'], translation=moving['area'],
                diffusion=core['diffusion'])
    scale = h*h*ellipse.OMEGA
    scales = dict(loop=scale, advection=scale*ellipse.OMEGA, translation=scale*ellipse.OMEGA,
                  diffusion=scale*nu*local.BETA)
    errors = {k: np.max(abs(true[k]-area[k]))/scales[k] for k in TERMS}
    if not all(v < local.QUADRATURE for v in errors.values()):
        raise ValueError(f'tangential acceleration and area disagree: {errors}')
    checks['area'] = errors
    sampled = integrate(x, y, h, H, nu, ORDER, transverse=True)
    checks['stream'] = local.residuals(stream_checks(x, y, h, degrees, nu), sampled, gamma)
    checks['initial'] = local.residuals(dict(loop=sampled['loop']), core, gamma)
    wide = np.longdouble
    for name, values in (('true', true), ('sampled', sampled)):
        repeat = integrate(x.astype(wide), y.astype(wide), wide(h), hessian(degrees, wide),
                           wide(nu), WIDE_ORDER, transverse=name == 'sampled')
        checks[name+'_precision'] = local.residuals(values, repeat, gamma)
        rotated = {k: (-a if k == 'translation' else a)[::-1] for k, a in values.items()}
        checks[name+'_rotation'] = local.residuals(values, rotated, gamma)
    return true, sampled, checks


def attribution(core, moving, sampled, method, name, sign):
    """Per-Γ errors at one speed. Use independently integrated F for both diagnoses."""
    gamma = core['gamma']
    grid_a = moving[name+'_'+method] if sign else core[method]
    grid_d = moving[name+'_stress'] if sign else core['stress']
    face_a = sampled['advection']+sign*sampled['translation']
    face_d = sampled['diffusion']
    area_a = core['advection']+sign*moving['area']
    area_d = core['diffusion']
    flux = core['outward']+sign*moving['edge']
    data = dict(exact=area_d/gamma, sampled=(face_a+flux+face_d)/gamma,
                grid=(grid_a+flux+grid_d)/gamma)
    for term, grid, face, area in (('transport', grid_a, face_a, area_a),
                                   ('stress', grid_d, face_d, area_d),
                                   ('total', grid_a+grid_d, face_a+face_d, area_a+area_d)):
        data[term+'_evolution'] = (grid-face)/gamma
        data[term+'_measurement'] = (face-area)/gamma
    data['transport_error'] = (grid_a+flux)/gamma
    data['stress_error'] = grid_d/gamma-data['exact']
    data['total_error'] = data['grid']-data['exact']
    return data


def closure(data):
    """For absolute rates or changes, check each split and both full diagnoses."""
    lhs, rhs = {}, {}
    for term in ('transport', 'stress', 'total'):
        lhs[term] = data[term+'_evolution']+data[term+'_measurement']
        rhs[term] = data[term+'_error']
    for source in ('evolution', 'measurement'):
        lhs[source] = data['total_'+source]
        rhs[source] = data['transport_'+source]+data['stress_'+source]
    lhs.update(sampled=data['sampled']-data['exact'], grid=data['grid']-data['sampled'])
    rhs.update(sampled=data['total_measurement'], grid=data['total_evolution'])
    return local.residuals(lhs, rhs, 1.)
