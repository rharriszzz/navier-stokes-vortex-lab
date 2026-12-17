"""R300 force and kinetic energy on the R298 periodic staggered grid."""
import numpy as np

from . import disk_kinetic as grid
from .disk_circulation import Edges


def force_potential(e: Edges) -> np.ndarray:
    """Transverse triples plus the undivided mixed difference of cell U V."""
    u, v = grid.cell_velocity(e)
    product = u*v
    dx = product - np.roll(product, 1, axis=1)
    mixed = dx - np.roll(dx, 1, axis=0)
    # The four surrounding cells have signs NE +, NW -, SW +, SE -.
    return (grid._share(grid._shear_potential(e.x, 0), 1)
            + grid._share(grid._shear_potential(e.y, 1), 0) + mixed/6)


def energy_density(e: Edges) -> np.ndarray:
    """Specific kinetic energy K_E. Scatter squares before summing at vertices."""
    cell = grid.curl(e, 1)**2/24
    result = grid._share(grid._share(cell, 0), 1)
    for axis, (value, le) in enumerate(zip(e, grid._laplace_curl(e))):
        result += grid._share(value**2/2 + le**2/36, 1-axis)
    return result


def kinetic_energy(density: np.ndarray, e: Edges, h: float) -> float:
    """T(r,e) per unit depth. The independent variables are density and velocity."""
    return h*h*np.sum(density*energy_density(e))
