"""R303. Sample and predict the static circular vortex in the untapered core."""
import numpy as np
from scipy.special import erf, exp1

from .cylinder_spreading import INITIAL
from .disk_circulation import Edges, curl
from .disk_spokes_check import swirl
from .flux_work import rates

A = INITIAL.gaussian_width_m
F = INITIAL.circulation_m2_s/(2*np.pi*A**2)


def samples(edges, h, *, average=None):
    """Point samples, transverse normal means ('face') or tangential means ('line')."""
    if average not in (None, 'face', 'line'):
        raise ValueError(average)
    nodes, weights = np.polynomial.legendre.leggauss(6)

    def component(xy, i):
        def value(p):
            return swirl(p.reshape(-1, 2))[:, i].reshape(p.shape[:-1])
        if average is None:
            return value(xy)
        step = np.eye(2)[i if average == 'line' else 1-i]*h/2
        return sum(w*value(xy+t*step) for t, w in zip(nodes, weights))/2

    return Edges(*(component(xy, i) for i, xy in enumerate(edges)))


def stream_means(edges, h):
    """Independent normal flux by endpoint differences of the stream function."""
    def psi(xy):
        z = np.sum(xy**2, axis=-1)/A**2
        # On the centered vertex lattice both endpoint coordinates are half odd.
        if np.any(z == 0) or np.max(z)*A**2 >= .060**2:
            raise ValueError('expected dual corners inside the untapered core, off axis')
        return F*A**2/2*(np.log(z)+exp1(z))

    dx, dy = np.eye(2)*h/2
    u, v = edges
    return Edges((psi(u-dy)-psi(u+dy))/h, (psi(v+dx)-psi(v-dx))/h)


def area_circulation(corners):
    """Integral of 2 F exp(−r²/a²) over each axis-aligned square."""
    lo, hi = corners.min(axis=1), corners.max(axis=1)
    return 2*F*np.prod(A*np.sqrt(np.pi)/2*(erf(hi/A)-erf(lo/A)), axis=1)


def prediction(center, h, mean, weight):
    """Leading fractional advection rate and fractional loop bias, CIRCULAR_TRANSFER.md."""
    x, y = center.T/A
    z = x*x+y*y
    t, w = np.polynomial.legendre.leggauss(16)
    t = (t+1)/2
    kernel = np.exp(-z[:, None]*t)*w/2
    f, d, dd, d3, d4 = (np.sum(kernel*(-t)**i, axis=1) for i in range(5))
    g = 2*np.exp(-z)
    # Dimensionless s derivatives. g' = -g for the Gaussian.
    base = 4*f*d3/3 - g*(d3-dd) + 4*g*(d3-3*dd+3*d-f)/3
    face = 4*f*d3/3 - g*(d3-dd)/3
    change = 16*z*f*d4 + 48*z*d*d3 + 32*z*dd**2 + 76*f*d3 + 172*d*dd
    rate = F*(h/A)**2*x*y*(x*x-y*y)*(base+mean*face+float(weight)*change)/g
    loop = d/2 + z*dd + (x**4+y**4)*d3/3
    bias = (h/A)**2*((1+mean)*loop/g - (z-1)/6)
    return rate, bias


def transport(e, rho, h, weight):
    """Reuse R302 on a square, with NaNs in place of wraparound edges."""
    def extend(a, axis):
        return np.pad(a, ((0, axis), (0, 1-axis)), constant_values=np.nan)

    def trim(a):
        return Edges(a.x[:, :-1], a.y[:-1])

    state = rates(Edges(extend(e.x, 0), extend(e.y, 1)), rho, h, weight=weight)
    return trim(state.acceleration), trim(state.face_density)


def circulation(e, h, selection):
    """Unfiltered counterclockwise loop. Reject any use of the outer seam."""
    result = h*h*curl(e, h)[selection]
    if not np.isfinite(result).all():
        raise ValueError('nonfinite circulation or boundary stencil')
    return result
