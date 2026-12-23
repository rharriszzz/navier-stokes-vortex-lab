"""Area and signed circulation on each side of the material-rate zero at release.

Coordinates X, Y measure outward radial and forward distance in units of a.
The physical normal is +y. The ordered plotting axes have the opposite normal.
Kernels use SI. Integrated quantities use millimetres and seconds.
"""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from numpy.polynomial import chebyshev as cheb
from scipy.fft import dctn
from scipy.optimize import root

from .ring_contour import edge_differences
from .ring_radius import A, DRIFT, NU, require, within

L = 1.25
SCALE = (1000*A)**2
W_ERR, T_ERR = 1e-6, .002
FLOORS = dict(area=1e-6, flux=.0005, tendency=.01, area_rate=.0001, weight=.01,
              diffusion=.01, gain_area=1e-6, gain_flux=.0005, gain=.01,
              loss_area=1e-6, loss_flux=.0005, loss=.01)
SIDE = ('area', 'flux', 'tendency')
TOTAL = SIDE + ('area_rate', 'weight', 'diffusion')


def physical(section, x, y):
    return section.origin + A*np.column_stack((x, -y)) @ section.basis


def local(section, points, divisor=None):
    """Return w, T and (for the source derivative) d, wd and νΔw."""
    if divisor is not None:
        rows = []
        for start in range(0, len(points), 96):
            p = points[start:start+96]
            w, _, _, t = edge_differences(section, p, np.zeros_like(p), divisor)
            rows.append(np.stack((w[:, 1], t)))
        return np.hstack(rows), 0.
    u, jac, omega, lap, grad = section.state(points)
    within(u[:, 1], 1e-12, 'normal velocity')
    within(omega[:, [0, 2]], 1e-10, 'tangent vorticity')
    within(np.trace(jac, axis1=1, axis2=2), 1e-10, 'divergence')
    div = jac[:, 0, 0] + jac[:, 2, 2]
    w, viscous = omega[:, 1], NU*lap[:, 1]
    t = w*jac[:, 1, 1] + viscous
    # Differentiate the same moving parcel after a uniform change of frame.
    euler = t - np.sum(u*grad, axis=1)
    shifted = euler - grad @ DRIFT + np.sum((u+DRIFT)*grad, axis=1)
    drift = within(shifted-t, 1e-7, 'rigid drift')
    return np.stack((w, t, div, w*div, viscous)), drift


def coefficients(samples):
    """Tensor Chebyshev coefficients from extrema, ordered from +L to -L."""
    n = samples.shape[-1]-1
    c = dctn(samples, type=1, axes=(-2, -1))/n**2
    c[..., [0, -1], :] *= .5
    c[..., :, [0, -1]] *= .5
    return c


def difference(a, b):
    """Uniform bound for the difference of two polynomials on the square."""
    delta = a.copy()
    delta[:, :b.shape[1], :b.shape[2]] -= b
    return np.abs(delta).sum(axis=(1, 2))


def interpolate(section, degree, divisor=None):
    axis = L*np.cos(np.arange(degree+1)*np.pi/degree)
    x, y = np.meshgrid(axis, axis, indexing='ij')
    data, drift = local(section, physical(section, x.ravel(), y.ravel()), divisor)
    return coefficients(data.reshape(-1, *x.shape)), drift


def derivative(c, axis, order=1):
    return cheb.chebder(c, m=order, scl=1/L, axis=axis)


def evaluate(c, x, y):
    require(np.maximum(abs(x), abs(y)).max() <= L, 'extrapolation')
    vx = cheb.chebvander(x/L, c.shape[-2]-1)
    vy = cheb.chebvander(y/L, c.shape[-1]-1)
    return np.einsum('kij,ij->ki', vx @ c, vy)


def cell_range(c, grid):
    """Enclose each cell by bilinear interpolation plus two pure curvature errors."""
    vx = cheb.chebvander(grid/L, c.shape[0]-1)
    vy = cheb.chebvander(grid/L, c.shape[1]-1)
    f = vx @ c @ vy.T
    h = np.diff(grid).max()
    err = h*h/8*sum(abs(derivative(c, i, 2)).sum() for i in (0, 1)) + 1e-9
    corners = [f[i:i+len(grid)-1, j:j+len(grid)-1] for i in (0, 1) for j in (0, 1)]
    return np.minimum.reduce(corners)-err, np.maximum.reduce(corners)+err


def certify(c, low, high, band, w_error, count=300):
    """Check the entire polynomial square, including cells touching a rim contact."""
    require(0 < low < high and 0 < band and 0 < w_error, 'invalid bands')
    grid = np.linspace(-L, L, count+1)
    w, t = c[:2]
    wl, wh = cell_range(w, grid)
    tl, th = cell_range(t, grid)
    outer = np.r_[wh[0], wh[-1], wh[:, 0], wh[:, -1]]
    require(outer.max() < low-w_error, 'rim reaches edge')
    # Along every vertical line the possible zero strip lies between ±0.25.
    # More distant cells can be skipped only if below every selected level.
    left = np.searchsorted(grid, -.25, side='right')-1
    right = np.searchsorted(grid, .25)
    require(np.all(th[:, left] < -band) and np.all(tl[:, right] > band),
            'missing graph bracket')
    possible = wh >= low-w_error
    require(np.all(th[:, :left][possible[:, :left]] < -band)
            and np.all(tl[:, right:][possible[:, right:]] > band), 'outer sign')
    mask = (tl <= band) & (th >= -band)
    mask[:, :left] = mask[:, right+1:] = False
    ty, _ = cell_range(derivative(t, 1), grid)
    slope = ty[mask].min()
    require(slope > 0, 'unresolved zero or extra branch')
    central = (grid[:-1] < .35) & (grid[1:] > -.35)
    require(wl[mask & central[:, None]].min() > high+w_error, 'central contact')
    # Along T=0, dw/dX = w_X - w_Y T_X/T_Y. Use an interval lower
    # bound on outward decay wherever a selected level could cross.
    contact = mask & (wh >= low-w_error) & (wl <= high+w_error)
    wx0, wx1 = cell_range(derivative(w, 0), grid)
    wy = np.max(np.abs(cell_range(derivative(w, 1), grid)), axis=0)
    tx = np.max(np.abs(cell_range(derivative(t, 0), grid)), axis=0)
    decay = np.where(grid[:-1, None] < 0, wx0, -wx1)
    transverse = (decay[contact] - wy[contact]*tx[contact]/ty[contact]).min()
    require(transverse > 0, 'unresolved rim tangency')
    return dict(grid=count, slope=slope, transverse=transverse, max_w=wh.max(),
                max_t=max(abs(tl).max(), abs(th).max()), cells=int(mask.sum()),
                possible_contact_cells=int(contact.sum()))


@lru_cache(maxsize=None)
def gauss(n, panels=1):
    require(n % panels == 0, 'uneven panels')
    q, weight = np.polynomial.legendre.leggauss(n//panels)
    return (((q+1)/2 + np.arange(panels)[:, None]).ravel()/panels,
            np.tile(weight/(2*panels), panels))


@dataclass
class Edge:
    x: np.ndarray
    y: np.ndarray
    dx: np.ndarray
    dy: np.ndarray


class Partition:
    """One signed level cut by a transverse zero graph. Distances are in core radii."""
    def __init__(self, c, center, level, scale):
        self.c = c
        self.center = np.asarray(center)
        self.level = level
        self.scale = scale
        require(np.linalg.norm(center) <= .04 and .21 < level/scale < .81,
                'invalid origin or level')
        self.radius = np.sqrt(np.log(scale/level))
        self.dx = derivative(c[:2], 1)
        self.dy = derivative(c[:2], 2)
        self.contacts = np.array([self.contact(sign) for sign in (-1, 1)])
        delta = self.contacts - self.center
        right, left = np.arctan2(delta[::-1, 1], delta[::-1, 0])
        self.angles = right, right + (left-right) % (2*np.pi)

    def contact(self, sign):
        def residual(point):
            return evaluate(self.c[:2], *point[:, None])[:, 0] - [self.level, 0.]
        answer = root(residual, [sign*self.radius, 0.], tol=1e-11)
        within(answer.fun, 1e-8, 'rim contact')
        require(sign*answer.x[0] > .35 and abs(answer.x[1]) < .25, 'contact branch')
        return answer.x

    def rim(self, theta):
        u, v = np.cos(theta), np.sin(theta)
        r = np.full_like(u, self.radius)
        for _ in range(6):
            x, y = self.center[0]+r*u, self.center[1]+r*v
            residual = evaluate(self.c[:1], x, y)[0] - self.level
            wx, wy = (evaluate(a[:1], x, y)[0] for a in (self.dx, self.dy))
            slope = wx*u + wy*v
            require(slope.max() < -.02*self.scale, 'lost contour')
            if abs(residual).max() < 1e-10:
                break
            r -= residual/slope
        within(residual/self.scale, 1e-10, 'level residual')
        require(r.min() > .30 and r.max() < 1.40, 'rim bracket')
        dr = r*(wx*v-wy*u)/slope
        return Edge(x, y, dr*u-r*v, dr*v+r*u)

    def graph(self, x):
        y = np.zeros_like(x)
        for _ in range(9):
            residual = evaluate(self.c[1:2], x, y)[0]
            slope = evaluate(self.dy[1:2], x, y)[0]
            require(slope.min() > 0, 'graph slope')
            if abs(residual).max() < 1e-10:
                break
            y -= residual/slope
        within(residual, 1e-8, 'zero residual')
        require(abs(y).max() < .25, 'graph bracket')
        return Edge(x, y, np.ones_like(x), -evaluate(self.dx[1:2], x, y)[0]/slope)

    def integrate(self, angular, radial, green=False):
        """Signed fans from the chosen origin, or vertical primitives with Green's theorem."""
        coeff = np.concatenate((np.zeros_like(self.c[:1]), self.c))
        coeff[0, 0, 0] = 1
        if green:
            primitive = cheb.chebint(coeff, axis=2, scl=L)

        def integral(edge, weights):
            if green:
                return -SCALE*evaluate(primitive, edge.x, edge.y) @ (weights*edge.dx)
            q, w = gauss(radial)
            x, y = edge.x-self.center[0], edge.y-self.center[1]
            jac = x*edge.dy-y*edge.dx
            values = evaluate(coeff, self.center[0]+np.outer(q, x).ravel(),
                              self.center[1]+np.outer(q, y).ravel())
            return SCALE*values @ np.outer(q*w, weights*jac).ravel()

        def arc(start, end):
            q, weights = gauss(angular, 4)
            return integral(self.rim(start+(end-start)*q), (end-start)*weights)

        right, left = self.angles
        top, bottom = arc(right, left), arc(left, right+2*np.pi)
        a, b = self.contacts[:, 0]
        q, weights = gauss(angular//2, 2)
        split = integral(self.graph(a+(b-a)*q), (b-a)*weights)
        gain, loss = top + split, bottom - split
        require(gain[0] > 0 and loss[0] > 0 and gain[2] > 0 > loss[2], 'wrong sides')
        row = dict(zip(TOTAL, top+bottom))
        for label, values in [('gain', gain), ('loss', loss)]:
            row.update({label+'_area': values[0], label+'_flux': values[1], label: values[2]})
        for k, suffix in zip(SIDE, ('_area', '_flux', '')):
            within(row[k]-row['gain'+suffix]-row['loss'+suffix], 1e-9, 'closure '+k)
        return row
