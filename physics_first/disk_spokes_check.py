"""Static R296 prerequisite controls. No archived-state or time advance."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import erf

from .cylinder_spreading import INITIAL, INNER, WALL, initial_swirl
from .disk_mass_balance import rms
from .disk_spokes import Spokes
from .disk_staggered import Grid
from .disk_staggered_check import POWER, Screens, geometry, speed
from .liquid_imex import Liquid
from .rotating_disk import mesh


def radial_rms(g, s, acceleration):
    a = np.sum(acceleration[s.face_core]*s.face_radial, axis=1)
    spoke = g.spoke[s.face_core]
    w = g.W[s.face_core]
    return dict(edges=rms(a[~spoke], w[~spoke]), spokes=rms(a[spoke], w[spoke]),
                all=rms(a, w), nodes=s.acceleration(g, acceleration)['radial_rms_m_s2'])


def affine(g, s, c):
    """Unpinned manufactured trace, including the R295 boundary integral."""
    pos = c.T @ g.mid[c.edge]
    offset = speed(pos-g.mid)
    f = pos*[2., 3.]
    a = g.xy[g.wall]*[2., 3.]
    b = np.roll(a, -1, axis=0)
    load = np.sum(g.normal*(2*a+b), axis=1)/6
    load += np.roll(np.sum(g.normal*(a+2*b), axis=1), 1)/6
    div = g.div(f)
    div[g.wall] += load/g.V[g.wall]
    grad = c.fit(g.grad(g.xy@[2., 3.]))
    # Distance to the line through the two adjacent samples. Even an
    # unequal pair of weights cannot recover every affine field off it.
    sides = g.mid[g.sides]
    delta = np.roll(sides, 1, axis=1)-sides
    miss = g.mid[g.corner_spokes]-sides
    distance = abs(delta[..., 0]*miss[..., 1]-delta[..., 1]*miss[..., 0])
    distance /= np.linalg.norm(delta, axis=2)
    return dict(independent_edges=len(c.edge), spokes=int(g.spoke.sum()),
                max_offset_m=offset.max(), core_max_offset_m=offset[s.face_core].max(),
                displaced_spokes_over_1pm=int((offset>1e-12).sum()),
                max_distance_to_parent_line_m=distance.max(),
                linear_grad_max=np.max(abs(grad-[2., 3.])),
                linear_div_max=np.max(abs(div-5)), worst_node_xy_m=g.xy[abs(div-5).argmax()].tolist())


def pressure_loops(g, s, c):
    """Test the natural pressure gradient without a wall reaction."""
    core = s.rc <= INNER
    test = np.sin(np.arange(len(g.V))*1.1)
    loops = s.circulation(c.fit(g.grad(test)))
    # Exact square-lattice counterexample. The signature does not depend on
    # global point numbering or on how the mesh continues outside the core.
    h = np.linalg.norm(s.edge[0, 0])
    i, j = np.rint(g.xy/h).astype(int).T
    wave = (-1.)**i * np.array([1., 0., -1., 0.])[j % 4]
    wave[np.max(abs(g.xy), axis=1)>.035+1e-15] = 0.
    raw = g.grad(wave)
    fitted = c.fit(raw)
    p0, p1, p2, p3 = wave[g.quads[core]].T
    predicted = -.25*(p2-p1-p3+p0)
    measured = s.circulation(fitted)[core]
    example = np.flatnonzero(core)[0]
    integrals = np.sum(fitted[g.sides[example]]*s.edge[example], axis=1)
    residual = c.F.T @ (c.weight[:, None]*(fitted-raw))
    return dict(wave_core_cells=int(core.sum()), example_cell=int(example),
                example_nodal_wave=wave[g.quads[example]].tolist(),
                example_edge_integrals=integrals.tolist(),
                gradient_loop_max=np.max(abs(loops)), core_gradient_loop_max=np.max(abs(loops[core])),
                wave_raw_loop_max=np.max(abs(s.circulation(raw)[core])),
                wave_loop_max=np.max(abs(measured)), wave_loop_min_abs=np.min(abs(measured)),
                wave_prediction_error_max=np.max(abs(measured-predicted)),
                wave_relative_mass_residual=np.linalg.norm(residual) /
                    np.linalg.norm(c.F.T @ (c.weight[:, None]*raw)))


def rotation(g, s, c, omega):
    x, y = g.xy.T
    p = .5*omega**2*(x*x+y*y)
    adv = omega**2*np.column_stack((y*y, -x*y, x*x))
    raw = -g.grad(p)-g.tensor_div(adv)
    fit = c.fit(raw)
    return dict(omega_s=omega, raw_radial_rms_m_s2=radial_rms(g, s, raw),
                radial_rms_m_s2=radial_rms(g, s, fit),
                max_vector_m_s2=speed(fit[s.face_core]).max())


def swirl(xy):
    r = speed(xy)
    f = initial_swirl(r)/np.where(r>0, r, 1.)
    return f[:, None]*np.column_stack((-xy[:, 1], xy[:, 0]))


def pressure_potential(radius):
    """Integral of swirl^2/r, split at the two taper radii, zero at the axis."""
    nodes, weights = np.polynomial.legendre.leggauss(32)
    p = np.zeros_like(radius)
    for lo, hi in ((0., .060), (.060, .080)):
        ids = radius > lo
        width = np.minimum(radius[ids], hi)-lo
        panel = np.zeros_like(width)
        for t, w in zip((nodes+1)/2, weights/2):
            r = lo+t*width
            panel += w*initial_swirl(r)**2/r
        p[ids] += width*panel
    return p


def cell_reference(corners, viscosity):
    """Fractional diffusion rate integrated over each Cartesian core cell.

    For each axis use the jump in the Gaussian derivative divided by
    the integral of that same Gaussian. The transverse factors cancel.
    """
    lo, hi = corners.min(axis=1), corners.max(axis=1)
    if not np.all((corners == lo[:, None]) | (corners == hi[:, None])):
        raise ValueError('expected axis-aligned rectangles in the strong mask')
    a = INITIAL.gaussian_width_m
    integral = a*np.sqrt(np.pi)/2*(erf(hi/a)-erf(lo/a))

    def derivative(x):
        return -2*x*np.exp(-(x/a)**2)/a**2

    return viscosity*np.sum((derivative(hi)-derivative(lo))/integral, axis=1)


def smooth(g, s, c, water, output):
    """Use the R295 smooth tensor and a second evaluation with transferred velocity.

    Frozen density, exact nodal pressure potential, no projection. Stress
    samples the actual constrained velocity. Rates are signed perimeter
    integrals per unit initial circulation, before any time discretization.
    """
    u = c.T @ swirl(g.mid[c.edge])
    gamma = s.circulation(u)[s.strong]
    pressure_potential_at_nodes = pressure_potential(speed(g.xy))
    pressure = -g.grad(pressure_potential_at_nodes)
    tau, power = g.stress(u, water.mu)
    stress = c.fit(g.tensor_div(tau)/water.rho)
    grad = c.fit(pressure)
    mask = s.face_core
    fields = dict(point_id=np.flatnonzero(mask), spoke=g.spoke[mask], area_m2=g.W[mask],
                  xy_m=g.mid[mask], cell_id=np.flatnonzero(s.strong),
                  center_m=g.xy[g.quads[s.strong]].mean(axis=1), circulation_m2_s=gamma)
    width2 = INITIAL.gaussian_width_m**2
    reference = 4*(water.mu/water.rho)/width2*(s.rc[s.strong]**2/width2-1)
    fields['reference_s'] = reference
    cell = cell_reference(g.xy[g.quads[s.strong]], water.mu/water.rho)
    fields['cell_reference_s'] = cell

    def rate(a):
        return s.circulation(a)[s.strong]/gamma

    fields['rate_pressure'] = rate(grad)
    fields['rate_stress'] = rate(stress)
    fields['radial_stress_m_s2'] = np.sum(stress[mask]*s.face_radial, axis=1)
    result = dict(strong_cells=int(s.strong.sum()),
                  pressure_rise_Pa=water.rho*s.rise(pressure_potential_at_nodes),
                  wall_speed_m_s=speed(u[g.boundary]).max(),
                  max_center_cell_difference_s=np.max(abs(cell-reference)),
                  max_viscous_cell_error_s=np.max(abs(fields['rate_stress']-cell)),
                  stress_power_W_m=power,
                  viscous_kinetic_loss_W_m=-c.weight @ np.sum(u*stress, axis=1),
                  max_pressure_rate_s=np.max(abs(fields['rate_pressure'])),
                  max_viscous_error_s=np.max(abs(fields['rate_stress']-reference)))
    for name, velocity in [('sampled', swirl(g.xy)), ('transferred', g.average(u))]:
        x, y = velocity.T
        tensor = np.column_stack((x*x, x*y, y*y))
        tensor[g.wall] = 0.
        raw = -g.tensor_div(tensor)
        adv = c.fit(raw)
        inviscid = grad+adv
        total = inviscid+stress
        fields[name+'_radial_m_s2'] = np.sum(inviscid[mask]*s.face_radial, axis=1)
        fields[name+'_rate_advection'] = rate(adv)
        measured = rate(total)
        fields[name+'_rate_total'] = measured
        worst = np.argmax(abs(measured-cell))
        result[name] = dict(raw_inviscid_rms_m_s2=radial_rms(g, s, pressure+raw),
                            inviscid_rms_m_s2=radial_rms(g, s, inviscid),
                            total_rms_m_s2=radial_rms(g, s, total),
                            frozen_density_kinetic_loss_W_m=-c.weight @ np.sum(u*total, axis=1),
                            max_advection_error_s=np.max(abs(fields[name+'_rate_advection'])),
                            max_total_error_s=np.max(abs(measured-reference)),
                            max_total_cell_error_s=np.max(abs(measured-cell)),
                            opposite_sign_cells=int((measured*cell < 0).sum()),
                            false_growth_cells=int(((measured>0) & (cell<0)).sum()),
                            false_decay_cells=int(((measured<0) & (cell>0)).sum()),
                            worst_cell_id=int(fields['cell_id'][worst]))
    np.savez_compressed(output/'core.npz', **fields)
    return result


def controls(g, water, output):
    s = Screens(g)
    baseline, ok = geometry(g, s)
    natural = Spokes(g, water.rho, fixed_wall=False)
    linear = affine(g, s, natural)
    pressure = pressure_loops(g, s, natural)
    rigid = rotation(g, s, natural, 10.)
    del natural
    fixed = Spokes(g, water.rho)
    x, y = g.xy.T/WALL
    zero = np.zeros_like(x)
    wall = fixed.wall_balance(np.column_stack((zero, x*x-y*y, zero)))
    flow = smooth(g, s, fixed, water, output)
    gates = dict(original_geometry=ok, linear_grad=linear['linear_grad_max']<1e-9,
                 linear_div=linear['linear_div_max']<1e-9,
                 pressure_circulation=pressure['gradient_loop_max']<1e-9,
                 rigid_radial=max(rigid['radial_rms_m_s2'].values())<.001,
                 smooth_pressure=abs(flow['pressure_rise_Pa']-15.90531581)<.05,
                 wall_speed=flow['wall_speed_m_s']==0.,
                 viscous_power=abs(flow['stress_power_W_m']/POWER-1)<.05)
    for key in ('sampled', 'transferred'):
        run = flow[key]
        gates[key+'_radial'] = max(run['total_rms_m_s2'].values())<.001
        gates[key+'_kinetic'] = abs(run['frozen_density_kinetic_loss_W_m']/POWER-1)<.05
    return dict(original=baseline, affine=linear, pressure=pressure, rotation=rigid,
                wall=wall, smooth=flow, density_kg_m3=water.rho, viscosity_Pa_s=water.mu,
                gates={k:bool(v) for k, v in gates.items()}, controls_passed=all(gates.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    path = parser.parse_args().output
    path.mkdir(exist_ok=True, parents=True)
    report = controls(Grid(*mesh(32, True)), Liquid(), path)
    text = json.dumps(report, indent=2, allow_nan=False)+'\n'
    (path/'controls.json').write_text(text)
    print(text, end='')
    if not report['controls_passed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
