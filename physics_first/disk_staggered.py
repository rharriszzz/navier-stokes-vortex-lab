"""Staggered operators on the archived quadrilateral water disk (SI).

Split each quad into four triangles at its vertex mean. A scalar has one
unknown per original node. Each triangle sees a linear interpolant with
the mean value at the added center. Both momentum components live on the
shared edge midpoints, including the new spokes. Integrate with the
three-midpoint triangle rule. The stationary boundary fixes both velocities.
"""
from dataclasses import dataclass

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve

from .liquid_imex import P0


def rotate(a):
    """Right normal, including edge length."""
    return np.column_stack((a[:, 1], -a[:, 0]))


def scale_rows(A, scale):
    return sparse.diags(scale) @ A


class Grid:
    def __init__(self, xy, quads, wall):
        self.xy, self.quads, self.wall = xy, quads, wall
        n, count = len(xy), len(quads)
        points = np.vstack((xy, xy[quads].mean(axis=1)))
        i, j = quads.ravel(), np.roll(quads, -1, axis=1).ravel()
        k = n + np.repeat(np.arange(count), 4)
        tri = np.column_stack((i, j, k))
        # One shared momentum per edge, independent of orientation.
        lo = np.minimum(tri, np.roll(tri, -1, axis=1))
        hi = np.maximum(tri, np.roll(tri, -1, axis=1))
        key, inverse, multiplicity = np.unique(lo*len(points)+hi, return_inverse=True,
                                               return_counts=True)
        a, b = divmod(key, len(points))
        self.mid = (points[a] + points[b])/2
        self.spoke = b >= n
        self.free = multiplicity == 2
        self.boundary = inverse.reshape(-1, 3)[:, 0].reshape(-1, 4)[-len(wall):, 1]
        if (not np.array_equal(np.sort(self.boundary), np.flatnonzero(~self.free))
                or not np.array_equal(quads[-len(wall):, 1], wall)
                or not np.array_equal(quads[-len(wall):, 2], np.roll(wall, -1))):
            raise ValueError('expected a single ordered outer wall')
        self.normal = rotate(xy[np.roll(wall, -1)] - xy[wall])
        self.sides = inverse.reshape(-1, 3)[:, 0].reshape(-1, 4)
        # Side i starts at corner i. Triangle edge 2 returns there from the center.
        self.corner_spokes = inverse.reshape(-1, 3)[:, 2].reshape(-1, 4)
        # Integrated triangle gradients of barycentric coordinates.
        g0 = rotate(points[k]-points[j]) * -.5
        g1 = rotate(points[i]-points[k]) * -.5
        area = np.sum((points[j]-points[i])*g1, axis=1)
        if np.min(area) <= 0:
            raise ValueError('nonpositive triangle')
        self.area = area.reshape(-1, 4)
        # C extends the nodal field to centers. J samples it at midpoints.
        C = sparse.vstack((sparse.eye(n), sparse.csr_matrix(
            (np.full(i.size, .25), (k-n, i)), shape=(count, n))), format='csr')
        self.J = (C[a]+C[b])*.5
        row = np.repeat(np.arange(len(tri)), 3)
        share = sparse.csr_matrix((np.full(len(row), 1/3), (inverse.ravel(), row)),
                                  shape=(len(key), len(tri)))
        self.W = share @ area
        self.V = self.J.T @ self.W
        # One third of each triangle's integrated gradient goes to each edge.
        self.B = []
        for x, y in zip(g0.T, g1.T):
            values = np.column_stack((x, y, -x-y))
            grad = sparse.csr_matrix((values.ravel(), (row, tri.ravel())),
                                     shape=(len(tri), len(points)))
            self.B.append((share @ (grad @ C)).tocsr())

    def remap(self, values):
        """Conservative median-dual to linear-basis lumping, quad by quad.

        A corner retains two thirds of its contribution. The remainder
        is shared through the center. Only transfer *net* excess area to
        avoid smoothing the uniform Cartesian core.
        """
        old = .5*(self.area + np.roll(self.area, 1, axis=1))
        excess = (old-old.mean(axis=1, keepdims=True))/3
        donors = np.maximum(excess, 0.)
        amount = donors.sum(axis=1)
        # Use local differences so constant states survive exactly.
        local = values[self.quads]
        updates = np.zeros_like(values)
        for s in range(4):
            diff = local-local[:, s:s+1]
            mean = (donors[..., None]*diff).sum(axis=1)/np.where(amount>0, amount, 1)[:, None]
            np.add.at(updates, self.quads[:, s], np.maximum(-excess[:, s:s+1], 0)*mean)
        return values + updates/self.V[:, None]

    def average(self, u):
        """Transfer from midpoints, adjoint of J under area weighting."""
        if u.ndim == 1:
            return (self.J.T @ (self.W*u))/self.V
        return (self.J.T @ (self.W[:, None]*u))/self.V[:, None]

    def grad(self, p):
        return np.column_stack([b @ p for b in self.B])/self.W[:, None]

    def div(self, flux):
        """Volume divergence for zero normal boundary flux."""
        return -sum(b.T @ f for b, f in zip(self.B, flux.T))/self.V

    def pressure_matrix(self, mobility):
        """Integrated negative div(mobility grad), zero wall correction."""
        return sum(b.T @ scale_rows(b, mobility*self.free/self.W) for b in self.B).tocsr()

    def project(self, m, rho):
        """Minimum kinetic-norm mass correction. Fix the scalar gauge at node 0."""
        L = self.pressure_matrix(rho)
        rhs = sum(b.T @ f for b, f in zip(self.B, m.T))
        x = np.zeros(len(rhs))
        x[1:] = spsolve(L[1:, 1:], rhs[1:], permc_spec='MMD_AT_PLUS_A')
        return m - (rho*self.free)[:, None]*self.grad(x)

    def stress(self, u, mu):
        ux, vx = (-(self.B[0].T @ u)/self.V[:, None]).T
        uy, vy = (-(self.B[1].T @ u)/self.V[:, None]).T
        third = (ux+vy)/3
        xx, yy, xy = 2*mu*(ux-third), 2*mu*(vy-third), mu*(uy+vx)
        return np.column_stack((xx, xy, yy)), self.V @ (xx*ux+yy*vy+xy*(uy+vx))

    def tensor_div(self, tensor):
        """Divergence of a symmetric nodal tensor at the momentum points."""
        xx, xy, yy = tensor.T
        x, y = self.B
        return np.column_stack((x@xx+y@xy, x@xy+y@yy))/self.W[:, None]

    def wall_load(self, tensor, rate):
        """Integrate traction and its moment, including the pinned-edge reaction."""
        nx, ny = self.normal.T
        xx, xy, yy = tensor[self.wall].T
        left = -np.column_stack((xx*nx+xy*ny, xy*nx+yy*ny))
        xx, xy, yy = np.roll(tensor[self.wall], -1, axis=0).T
        right = -np.column_stack((xx*nx+xy*ny, xy*nx+yy*ny))
        ids = self.boundary
        force = .5*(left+right) - self.W[ids, None]*rate[ids]
        # Integral of two linear traces = product at midpoint plus
        # (right-left) product / 12. The constraint acts at the midpoint.
        delta = np.roll(self.xy[self.wall], -1, axis=0)-self.xy[self.wall]
        torque = cross(self.mid[ids], force) + cross(delta, right-left)/12
        return force, torque


def cross(a, b):
    return a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]


@dataclass
class State:
    r: np.ndarray  # density increment
    m: np.ndarray  # Cartesian momentum density
    H: np.ndarray  # shifted total energy density


def primitive(grid, water, q):
    rho = water.rho + q.r
    u = q.m/(water.rho + grid.J @ q.r)[:, None]
    ke = grid.average(.5*np.sum(q.m*u, axis=1))
    de = (q.H-ke)/rho
    p, t = water.thermo(q.r, de)
    return u, ke, de, p, t


@dataclass
class Flux:
    pressure: np.ndarray
    tensor: np.ndarray
    work: np.ndarray
    enthalpy: np.ndarray
    power: float


def slow(grid, water, q):
    u, ke, de, p, t = primitive(grid, water, q)
    rho = water.rho + q.r
    tau, power = grid.stress(u, water.mu)
    x, y = grid.average(u).T
    tensor = rho[:, None]*np.column_stack((x*x, x*y, y*y))-tau
    # Stationary wall, zero normal heat flux. The wall tensor contains
    # pressure and stress only, even when adjacent fluid is moving.
    tensor[grid.wall] = -tau[grid.wall]
    xx, xy, yy = (grid.J @ tau).T
    vx, vy = u.T
    traction_work = np.column_stack((xx*vx+xy*vy, xy*vx+yy*vy))
    work = (grid.J @ (ke/rho))[:, None]*q.m - traction_work - water.k*grid.grad(t)
    work[~grid.free] = 0
    return Flux(p, tensor, work, grid.J @ (de+(P0+p)/rho), power)


def momentum(grid, flux, p):
    tensor = flux.tensor.copy()
    tensor[:, 0] += p
    tensor[:, 2] += p
    rate = -grid.tensor_div(tensor)
    force, torque = grid.wall_load(tensor, rate)
    rate[~grid.free] = 0
    return rate, force, torque


def transport(grid, flux, mass):
    return -grid.div(mass), -grid.div(flux.work+flux.enthalpy[:, None]*mass)
