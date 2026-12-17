"""Static R298 force and kinetic energy on a periodic Cartesian grid.

Each (j, i) indexes a vertex, its rightward and upward edges and the cell
above and to its right. Rows increase with y. The dimensionless mass omits
the common density times h². Velocities are transverse face means.
"""
import numpy as np

from .disk_circulation import Edges


def _forward(a, axis):
    return np.roll(a, -1, axis) - a


def gradient(p, h):
    return Edges(_forward(p, 1)/h, _forward(p, 0)/h)


def divergence(e, h):
    return (e.x - np.roll(e.x, 1, 1) + e.y - np.roll(e.y, 1, 0))/h


def curl(e, h):
    return (_forward(e.y, 1) - _forward(e.x, 0))/h


def _transpose(q):
    """Transpose of the undivided counterclockwise perimeter sum h C."""
    return Edges(q - np.roll(q, 1, 0), np.roll(q, 1, 1) - q)


def _laplace_curl(e):
    return _transpose(curl(e, 1))


def mass(e):
    """M = I + L/12 + L²/18, where L = (h C)ᵀ (h C)."""
    first = _laplace_curl(e)
    second = _laplace_curl(first)
    return Edges(*(v + a/12 + b/18 for v, a, b in zip(e, first, second)))


def inverse_mass(load):
    """Solve M a = load using one scalar periodic transform pair.

    Only h C load needs filtering. The denominator equals one at zero
    frequency, so the mean and all gradients pass through unchanged.
    """
    m, n = load.x.shape
    sy = np.sin(np.pi*np.fft.fftfreq(m))
    sx = np.sin(np.pi*np.fft.rfftfreq(n))
    lam = 4*(sy[:, None]**2 + sx**2)
    t = 1/12 + lam/18
    q = np.fft.rfft2(curl(load, 1))
    correction = _transpose(np.fft.irfft2(q*t/(1 + lam*t), s=(m, n), axes=(0, 1)))
    return Edges(load.x - correction.x, load.y - correction.y)


def _second(a, axis):
    return np.roll(a, -1, axis) - 2*a + np.roll(a, 1, axis)


def _share(a, axis):
    """Split a cell or edge equally onto the two lower-dimensional neighbors."""
    return (a + np.roll(a, 1, axis))/2


def original_kinetic(e):
    return (_share(e.x**2, 1) + _share(e.y**2, 0))/2


def _shear_potential(a, axis):
    left, right = np.roll(a, 1, axis), np.roll(a, -1, axis)
    return (left**2 + 106*a**2 + right**2 - 22*a*(left+right) + 8*left*right)/144


def kinetic(e):
    """Local specific force potential. Its sum is eᵀM e/2, its sign is free."""
    dy_u, dx_v = _forward(e.x, 0), _forward(e.y, 1)
    # Replace the two separate derivative squares by the squared circulation.
    cell = -2*dy_u*dx_v/24
    result = _share(_share(cell, 0), 1)
    for axis, (a, le) in enumerate(zip(e, _laplace_curl(e))):
        # Replace transverse second differences by the full L before sharing.
        edge = _shear_potential(a, axis) + (le**2 - _second(a, axis)**2)/36
        result += _share(edge, 1-axis)
    return result


def cell_velocity(e, *, filtered=True):
    """Opposing-face means B e at cell centers, shared by R298 and R300."""
    u, v = (a - _second(a, axis)/6 if filtered else a for axis, a in enumerate(e))
    return (u + np.roll(u, -1, 0))/2, (v + np.roll(v, -1, 1))/2


def rotational(e, h, *, filtered=True):
    """Bᵀ(q V, −q U). Disabling both filters recovers the R297 load."""
    def apply(a, axis, divisor):
        return a - _second(a, axis)/divisor if filtered else a

    q = curl(Edges(apply(e.x, 0, 12), apply(e.y, 1, 12)), h)
    U, V = cell_velocity(e, filtered=filtered)
    return Edges(apply(_share(q*V, 0), 0, 6), -apply(_share(q*U, 1), 1, 6))


def advection(e, h, *, potential=kinetic):
    """Candidate load before mass inversion. No pressure projection."""
    return rotational(e, h) + gradient(-potential(e), h)
