"""Release and circulation diagnostics on the R292 junction-relocated water disk."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np

from .cylinder_spreading import INITIAL, INNER, WALL, initial_swirl
from .disk_mass_balance import rms
from .disk_staggered import Grid, State, cross, momentum, primitive, slow, transport
from .disk_step_evidence import conservative
from .liquid_imex import Liquid
from .rotating_disk import dual_geometry, mesh
from .su2_acoustic import read_restart
from .vortex_equilibrium import EVIDENCE

POWER = .0001670970848767434


def original(xy):
    with ZipFile(EVIDENCE/'r292/fields.zip') as z, TemporaryDirectory() as d:
        path = Path(d)/'state.dat'
        path.write_bytes(z.read('release/state_00000.dat'))
        data = read_restart(path)
        np.testing.assert_allclose(np.column_stack((data['x'], data['y'])), xy, rtol=0, atol=1e-16)
        return conservative(data)


def speed(x):
    return np.linalg.norm(x, axis=1)


class Screens:
    def __init__(self, g):
        r = speed(g.xy)
        self.core = (r>0) & (r<=INNER+1e-15)
        self.ring = abs(r-INNER)<1e-15
        self.origin = r.argmin()
        self.radial = g.xy/np.where(r>0, r, 1)[:, None]
        radius = speed(g.mid)
        self.face_core = (radius>0) & (radius<=INNER+1e-15)
        self.face_radial = g.mid[self.face_core]/speed(g.mid[self.face_core])[:, None]
        center = g.xy[g.quads].mean(axis=1)
        self.rc = speed(center)
        w2 = INITIAL.gaussian_width_m**2
        self.omega = INITIAL.circulation_m2_s/(np.pi*w2)*np.exp(-self.rc**2/w2)
        self.strong = self.omega>.25*self.omega.max()
        self.squares = [np.max(abs(center), axis=1)<w for w in (.005, .010, .020, .030)]
        self.edge = np.roll(g.xy[g.quads], -1, axis=1)-g.xy[g.quads]
        self.sides = g.sides

    def circulation(self, u):
        return np.sum(u[self.sides]*self.edge, axis=(1, 2))

    def loops(self, gamma):
        return np.array([gamma[s].sum() for s in self.squares])

    def acceleration(self, g, a):
        nodal = (g.average(a)*self.radial).sum(axis=1)
        at_faces = (a[self.face_core]*self.face_radial).sum(axis=1)
        return dict(radial_rms_m_s2=rms(nodal[self.core], g.V[self.core]),
                    midpoint_radial_rms_m_s2=rms(at_faces, g.W[self.face_core]))

    def rise(self, p):
        return p[self.ring].mean()-p[self.origin]


def geometry(g, s):
    rwall = g.xy[g.wall]
    theta = np.arctan2(cross(rwall, np.roll(rwall, -1, axis=0)),
                       np.sum(rwall*np.roll(rwall, -1, axis=0), axis=1))
    area = .5*cross(rwall, np.roll(rwall, -1, axis=0)).sum()
    grad_error = max(abs(g.grad(g.xy[:, i])-np.eye(2)[i]).max() for i in range(2))
    # On boundary segments integrate the affine trace against each linear hat.
    f = g.mid * [2., 3.]
    a = rwall * [2., 3.]
    b = np.roll(a, -1, axis=0)
    load = np.sum(g.normal*(2*a+b), axis=1)/6
    load += np.roll(np.sum(g.normal*(a+2*b), axis=1), 1)/6
    div = g.div(f)
    div[g.wall] += load/g.V[g.wall]
    test = np.sin(np.arange(len(g.V))*1.1)
    pressure = g.grad(test)
    closure = s.circulation(pressure)
    out = dict(nodes=len(g.V), midpoints=len(g.W), quads=len(g.quads),
               area_m2=area, wall_arc_m=WALL*theta.sum(), area_shortfall_m2=np.pi*WALL**2-area,
               min_area_m2=min(g.W.min(), g.V.min()), closed_normal_m=np.linalg.norm(g.normal.sum(axis=0)),
               linear_grad_max=grad_error, linear_div_max=max(abs(div-5)),
               gradient_loop_max=max(abs(closure)),
               volume_error_m2=max(abs(g.V.sum()-area), abs(g.W.sum()-area)))
    ok = (out['min_area_m2']>0 and out['closed_normal_m']<1e-13 and
          max(out['linear_grad_max'], out['linear_div_max'], out['gradient_loop_max'])<1e-9
          and out['volume_error_m2']<1e-14)
    return out, bool(ok)


def rigid_rotation(g, s, omega):
    """Manufactured solid rotation, sampled only in the Cartesian interior.

    On a square of side h, linear interpolation of x² uses a constant slope
    2*x_center. On a spoke this misses 2*x_mid by ±h/2. The xy gradients
    average exactly across that spoke. Hence the unbalanced acceleration
    is omega² times the offset from the square center, zero on old edges.
    """
    x, y = g.xy.T
    p = .5*omega**2*(x*x+y*y)
    adv = omega**2*np.column_stack((y*y, -x*y, x*x))
    a = -g.grad(p)-g.tensor_div(adv)
    h = np.linalg.norm(s.edge[0, 0])
    ids = s.face_core & g.spoke
    pos = g.mid[ids]
    predicted = omega**2*(pos-(np.floor(pos/h)+.5)*h)
    return dict(omega_s=omega, spacing_m=h, predicted_spoke_norm_m_s2=omega**2*h/np.sqrt(8),
                max_spoke_vector_error_m_s2=max(speed(a[ids]-predicted)),
                max_edge_norm_m_s2=max(speed(a[s.face_core & ~g.spoke])),
                **s.acceleration(g, a))


def balance(g, s, water, u, acc, flux, face_rho, dr, gamma, output):
    """Resolve the existing release by point type and signed force. No time step."""
    tau, _ = g.stress(u, water.mu)
    pressure = -g.grad(flux.pressure)/face_rho[:, None]
    adv = -g.tensor_div(flux.tensor+tau)/face_rho[:, None]
    viscous = g.tensor_div(tau)/face_rho[:, None]
    compression = -u*(g.J@dr)[:, None]/face_rho[:, None]
    mask = s.face_core
    parts = dict(pressure=pressure, advection=adv, stress=viscous, compression=compression,
                 total=acc)
    radial = {k:np.sum(v[mask]*s.face_radial, axis=1) for k, v in parts.items()}
    radial['inviscid'] = radial['pressure']+radial['advection']
    # Isolate gradient error from deviations in the archived thermodynamic
    # state and remap. Fresh, constant-density continuum data enter only
    # these diagnostic stencils, never the actual release.
    r = speed(g.xy)
    f = initial_swirl(r)/np.where(r>0, r, 1)
    x, y = g.xy.T
    ideal = (f*f)[:, None]*np.column_stack((y*y, -x*y, x*x))
    p = np.zeros_like(r)
    # Integrate dp/rho = v_theta² dr/r, from the center out.
    nodes, weights = np.polynomial.legendre.leggauss(32)
    inner = r<.035
    for t, weight in zip((nodes+1)/2, weights/2):
        p[inner] += weight*initial_swirl(t*r[inner])**2/t
    centripetal = initial_swirl(speed(g.mid[mask]))**2/speed(g.mid[mask])
    radial['pressure_error'] = radial['pressure'] + centripetal
    radial['advection_error'] = radial['advection'] - centripetal
    control = -g.grad(p)[mask]-g.tensor_div(ideal)[mask]
    radial['smooth_control'] = np.sum(control*s.face_radial, axis=1)
    radial['total_minus_control'] = radial['total']-radial['smooth_control']
    ids = np.flatnonzero(mask)
    peak = ids[abs(radial['total']).argmax()]
    summary = {}
    for name, subset in [('all', mask), ('edges', mask & ~g.spoke), ('spokes', mask & g.spoke)]:
        w = g.W[subset]
        values = {k:rms(v[subset[mask]], w) for k, v in radial.items()}
        summary[name] = dict(count=int(subset.sum()), area_m2=w.sum(), radial_rms_m_s2=values,
                             squared_error_fraction=(w @ radial['total'][subset[mask]]**2) /
                                                    (g.W[mask] @ radial['total']**2))
    # Original quad circulation samples the perimeter only.
    strong = s.strong
    rates = {k:s.circulation(v)[strong]/gamma[strong] for k, v in parts.items()}
    w2 = INITIAL.gaussian_width_m**2
    analytic = 4*(water.mu/water.rho)/w2*(s.rc[strong]**2/w2-1)
    np.savez_compressed(output/'core.npz', point_id=ids, xy_m=g.mid[mask], spoke=g.spoke[mask],
                        area_m2=g.W[mask], acceleration_m_s2=acc[mask],
                        **{'radial_'+k:radial[k] for k in
                           ('pressure', 'advection', 'stress', 'compression', 'smooth_control')},
                        cell_id=np.flatnonzero(strong), reference_s=analytic,
                        **{'rate_'+k:v for k, v in rates.items()})
    return dict(regions=summary, peak_xy_m=g.mid[peak].tolist(),
                radial_peak_m_s2=max(abs(radial['total'])),
                max_vector_closure_m_s2=max(speed((acc-pressure-adv-viscous-compression)[mask])),
                strong_cells=int(strong.sum()),
                strong_fractional_rate_max_abs_s={k:max(abs(v)) for k, v in rates.items()},
                max_strong_reference_difference_s=max(abs(rates['total']-analytic)),
                rigid_control=rigid_rotation(g, s, 10.))


def release(g, s, water, archive, output):
    old_vol, _ = dual_geometry(g.xy, g.quads, g.wall)
    rho = archive[:, 0]
    uv = archive[:, 1:3]/rho[:, None]
    de = archive[:, 3]/rho-.5*np.sum(uv**2, axis=1)-water.e
    raw = np.column_stack((rho-water.rho, archive[:, 1:3], rho*de))
    mapped = g.remap(raw)
    r, internal = mapped[:, 0], mapped[:, 3]
    face_rho = water.rho + g.J @ r
    m0 = g.J @ mapped[:, 1:3]
    m0[~g.free] = 0.
    m = g.project(m0, face_rho)
    v0, u = m0/face_rho[:, None], m/face_rho[:, None]
    ke = g.average(.5*np.sum(u*m, axis=1))
    q = State(r, m, internal + ke)
    flux = slow(g, water, q)
    dm, force, torque = momentum(g, flux, flux.pressure)
    dr, dH = transport(g, flux, m)
    dr0 = -g.div(m0)
    dface = g.J @ dr
    acc = (dm-u*dface[:, None])/face_rho[:, None]
    rate = g.W @ (np.sum(u*dm, axis=1)-.5*np.sum(u*u, axis=1)*dface)
    _, _, _, p, t = primitive(g, water, q)
    old_p, _ = water.thermo(raw[:, 0], de)
    change = speed(u-v0)
    gamma = s.circulation(u)
    nodal_loop = np.sum(.5*(uv[g.quads]+np.roll(uv[g.quads], -1, axis=1))*s.edge, axis=(1, 2))
    loops = s.loops(gamma)/s.loops(nodal_loop)-1
    before = rms(dr0[s.core], g.V[s.core])
    after = rms(dr[s.core], g.V[s.core])
    angular = g.W @ cross(g.mid, m)
    old_angular = old_vol @ cross(g.xy, archive[:, 1:3])
    old_ke = .5 * (old_vol @ (rho*np.sum(uv**2, axis=1)))
    dk = g.W @ np.sum(.5*(m-m0)*(u+v0), axis=1)
    out = dict(remap_defect_per_m=(g.V@mapped-old_vol@raw).tolist(),
               boundary_momentum_removed_per_m=(g.W@m0-g.V@mapped[:, 1:3]).tolist(),
               core_mass_rms_kg_m3_s=[before, after], disk_mass_rms_kg_m3_s=[rms(a, g.V) for a in (dr0, dr)],
               max_projection_m_s=change.max(), max_nodal_change_m_s=speed(g.average(u)-uv).max(),
               angular_momentum_relative_change=angular/old_angular-1,
               kinetic_J_m=[old_ke, g.V@ke], projection_kinetic_change_J_m=dk,
               projected_net_momentum_change_kg_s=(g.W@(m-m0)).tolist(),
               max_density_change_kg_m3=max(abs(r-raw[:, 0])),
               loop_relative_changes=loops.tolist(),
               loop_m2_s=s.loops(gamma).tolist(), pressure_change_Pa=max(abs(p-old_p)),
               pressure_rise_Pa=s.rise(p), max_temperature_offset_K=max(abs(t)),
               wall_speed_m_s=speed(u[~g.free]).max(), stress_power_W_m=flux.power,
               kinetic_loss_W_m=-rate, torque_N=g.W@cross(g.mid, dm),
               wall_torque_N=torque.sum(),
               torque_defect_N=g.W@cross(g.mid, dm)-torque.sum(),
               wall_force_N_m=force.sum(axis=0).tolist(),
               impulse_defect_N_m=(g.W@dm-force.sum(axis=0)).tolist(),
               mass_rate_kg_m_s=g.V@dr, energy_rate_W_m=g.V@dH,
               **s.acceleration(g, acc))
    gates = dict(velocity=max(change.max(), out['max_nodal_change_m_s'])<.001,
                 circulation=max(abs(loops))<.001, mass_reduction=after<.1*before,
                 wall=out['wall_speed_m_s']==0., pressure=out['pressure_change_Pa']<.05
                 and abs(s.rise(p)-15.90531581)<.05, temperature=max(abs(t))<1e-8,
                 midpoint_radial=out['midpoint_radial_rms_m_s2']<.001,
                 radial=out['radial_rms_m_s2']<.001, viscous_power=abs(flux.power/POWER-1)<.05,
                 kinetic_rate=abs(-rate/POWER-1)<.05)
    out['gates'] = {k:bool(v) for k, v in gates.items()}
    out['balance'] = balance(g, s, water, u, acc, flux, face_rho, dr, gamma, output)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    g = Grid(*mesh(32, True))
    s = Screens(g)
    geo, ok = geometry(g, s)
    if not ok:
        raise ValueError('geometry failure')
    water = Liquid()
    data = release(g, s, water, original(g.xy), args.output)
    report = dict(geometry=geo, release=data, passed=all(data['gates'].values()))
    text = json.dumps(report, indent=2, allow_nan=False)+'\n'
    (args.output/'release.json').write_text(text)
    print(text, flush=True)
    if not report['passed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
