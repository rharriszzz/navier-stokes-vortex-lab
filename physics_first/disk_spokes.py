"""R296 two-edge velocity constraint on the R295 disk, SI units."""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import LinearOperator, cg

from .disk_staggered import cross, scale_rows


def reconstruction(g):
    """Rows are R295 midpoints, columns are original edges in midpoint order."""
    edges = np.flatnonzero(~g.spoke)
    parent = np.searchsorted(edges, g.sides)
    adjacent = np.stack((parent, np.roll(parent, 1, axis=1)), axis=-1)
    rows = np.r_[edges, np.repeat(g.corner_spokes.ravel(), 2)]
    cols = np.r_[np.arange(len(edges)), adjacent.ravel()]
    weights = np.where(g.spoke[rows], .5, 1.)
    return sparse.csr_matrix((weights, (rows, cols)), shape=(len(g.W), len(edges)))


class Spokes:
    """Kinetic fit on independent edges, with optional stationary wall.

    T includes wall columns for affine tests and reaction forces. F contains
    only the unknowns. The diagonal scaling is a preconditioner, never a
    replacement for the induced mass.
    """

    def __init__(self, g, rho, *, fixed_wall=True):
        self.g = g
        self.edge = np.flatnonzero(~g.spoke)
        self.rho = np.broadcast_to(rho, g.W.shape)
        if not np.all(np.isfinite(self.rho) & (self.rho > 0)):
            raise ValueError('positive finite midpoint density required')
        self.T = reconstruction(g)
        self.free = g.free[self.edge] if fixed_wall else np.ones(len(self.edge), bool)
        self.F = self.T[:, self.free] if fixed_wall else self.T
        self.weight = self.rho*g.W
        self.mass = (self.F.T @ scale_rows(self.F, self.weight)).tocsr()
        self.scale = 1/np.sqrt(self.mass.diagonal())
        self.scaled = (scale_rows(self.mass, self.scale) @ sparse.diags(self.scale)).tocsr()

    def solve(self, load):
        """Solve the induced mass system separately for each Cartesian component."""
        out = np.empty_like(load, dtype=float)
        for i, rhs in enumerate(load.T):
            x, info = cg(self.scaled, self.scale*rhs, rtol=2.e-15, atol=0., maxiter=80)
            if info:
                raise ArithmeticError(f'mass solve failed ({info})')
            out[:, i] = self.scale*x
        return out

    def fit(self, field):
        """Weight by rho W, restrict by F transpose, solve, then reconstruct."""
        return self.F @ self.solve(self.F.T @ (self.weight[:, None]*field))

    def project(self, velocity):
        """Minimum kinetic change to make the reconstructed mass flux solenoidal.

        Input and result are edge velocities. This reference Schur solve is
        for small-grid checks. The static controls do not project their data.
        """
        if np.any(velocity[~self.free]):
            raise ValueError('stationary wall required')
        D = [(self.F.T @ scale_rows(b, self.rho)).tocsr() for b in self.g.B]

        def constraint(v):
            return sum(d.T @ a for d, a in zip(D, v.T))[1:]

        def correction(p):
            # The omitted first multiplier fixes the constant gauge.
            return self.solve(np.column_stack([d @ np.r_[0., p] for d in D]))

        rhs = constraint(velocity[self.free])
        op = LinearOperator((len(rhs), len(rhs)), lambda p: constraint(correction(p)), dtype=float)
        p, info = cg(op, rhs, rtol=2.e-13, atol=0.)
        if info:
            raise ArithmeticError(f'projection failed ({info})')
        result = velocity.copy()
        result[self.free] -= correction(p)
        return result

    def wall_balance(self, tensor):
        """Compare physical torque to the torque tested by the constraint.

        Constant density, fixed wall. The generalized reaction includes the
        part of each adjacent spoke supported by a wall edge.
        """
        g = self.g
        if np.any(self.free[np.searchsorted(self.edge, g.boundary)]):
            raise ValueError('wall test requires fixed boundary edges')
        raw = -g.tensor_div(tensor)
        rate = self.rho[:, None]*self.fit(raw/self.rho[:, None])
        residual = g.W[:, None]*(rate-raw)
        generalized = self.T.T @ residual
        reaction = generalized[np.searchsorted(self.edge, g.boundary)]
        traction, moment = g.wall_load(tensor, np.zeros_like(raw))
        force = (traction+reaction).sum(axis=0)
        torque = moment.sum()+cross(g.mid[g.boundary], reaction).sum()
        mapped = self.T @ g.mid[self.edge]
        physical = g.W @ cross(g.mid, rate)
        return dict(wall_force_N_m=force.tolist(), impulse_defect_N_m=(g.W@rate-force).tolist(),
                    torque_N=physical, wall_torque_N=torque, torque_defect_N=physical-torque,
                    offset_moment_N=cross(g.mid-mapped, residual).sum(),
                    max_free_load_N_m=np.max(abs(generalized[self.free])))
