"""Check Cartesian circulation identities before comparing the smooth R296 cells."""
import argparse
import json
from pathlib import Path

import numpy as np

from .cylinder_spreading import INITIAL, INNER
from .disk_circulation import (Edges, curl, divergence, forces, gradient, kinetic,
                               rotational, stress, transverse)
from .disk_spokes_check import cell_reference, pressure_potential, swirl
from .liquid_imex import Liquid
from .vortex_equilibrium import EVIDENCE

H = INITIAL.peak_radius_m/32


class Patch:
    """Same Cartesian node and cell numbering as rotating_disk.mesh(32, True)."""
    def __init__(self):
        axis = np.arange(-112, 113)
        self.i, self.j = np.meshgrid(axis, axis)
        self.xy = np.stack((self.i, self.j), axis=-1)*H
        xy = self.xy
        self.edges = Edges((xy[:, :-1]+xy[:, 1:])/2, (xy[:-1]+xy[1:])/2)
        self.corners = np.stack((xy[:-1, :-1], xy[:-1, 1:], xy[1:, 1:], xy[1:, :-1]), axis=2)
        self.center = self.corners.mean(axis=2)
        r = np.linalg.norm(self.center, axis=2)
        self.cells = r <= INNER
        w = np.exp(-(r/INITIAL.gaussian_width_m)**2)
        self.strong = w > w.max()/4
        # On this centered lattice no edge midpoint lies at the origin.
        self.masks = Edges(*(np.linalg.norm(a, axis=2) <= INNER+1e-15 for a in self.edges))

    def select(self, e):
        return np.concatenate([a[m] for a, m in zip(e, self.masks)])


def work_checks(shape):
    """Test identities on the entire algebraic graph without discarding boundary terms."""
    random = np.random.default_rng(297)
    m, n = shape
    e = Edges(random.normal(size=(m, n-1)), random.normal(size=(m-1, n)))
    p = random.normal(size=shape)
    q, d, k = curl(e, H), divergence(e, H), kinetic(e)
    g, r, visc = gradient(p, H), rotational(e, q), stress(e, H, 1.)
    adv = gradient(-k, H) + r
    power = np.sum((p+k)*d) - 4/3*np.sum(d*d) - np.sum(q*q)

    def scale(a):
        return sum(np.sum(abs(u*v)) for u, v in zip(e, a))

    return dict(kinetic=abs(2*k.sum()/e.dot(e)-1),
                adjoint=abs(e.dot(g)+np.sum(p*d))/scale(g),
                rotation=abs(e.dot(r))/scale(r),
                advection=abs(e.dot(adv)-np.sum(k*d))/scale(adv),
                full_power=abs(e.dot(gradient(-p, H)+adv+visc)-power) /
                           (scale(g)+scale(adv)+scale(visc)))


def prerequisites(patch):
    i, j = patch.i, patch.j
    x, y = patch.xy.transpose(2, 0, 1)
    (xu, yu), (xv, yv) = (a.transpose(2, 0, 1) for a in patch.edges)
    e = Edges(2*xu-3*yu, 4*xv+5*yv)
    g = gradient(2*x+3*y, H)
    linear = dict(gradient=max(abs(g.x-2).max(), abs(g.y-3).max()),
                  divergence=abs(divergence(e, H)[1:-1, 1:-1]-7).max(),
                  curl=abs(curl(e, H)-7).max())
    pattern = np.array([1., 0., -1., 0.])
    waves = dict(wave=(-1.)**i*pattern[j % 4], rotated=(-1.)**j*pattern[i % 4],
                 irregular=np.sin(np.arange(x.size).reshape(x.shape)*1.1))
    loops = {key: abs(curl(gradient(p, H), H)[patch.cells]*H**2).max()
             for key, p in waves.items()}
    rigid = {}
    for omega in (10., -10.):
        velocity = Edges(-omega*yu, omega*xv)
        p = .5*omega**2*(x*x+y*y)
        pressure, adv, visc = forces(velocity, p, H, 1.e-6)
        rigid[str(omega)] = abs(patch.select(pressure+adv+visc)).max()
    work = work_checks(x.shape)
    gates = dict(linear=max(linear.values()) < 1e-9, pressure_loop=max(loops.values()) < 1e-9,
                 work=max(work.values()) < 1e-13, rigid=max(rigid.values()) < 1e-10)
    return dict(core_cells=int(patch.cells.sum()), linear_errors=linear, loop_max=loops,
                relative_work_defects=work, rigid_max_component_m_s2=rigid,
                gates={k: bool(v) for k, v in gates.items()})


def leading_advection(center, h):
    """Leading O(h²) fractional circulation error, derived in DISK_CIRCULATION.md."""
    x, y = center.T
    a2 = INITIAL.gaussian_width_m**2
    F = INITIAL.circulation_m2_s/(2*np.pi*a2)
    z = (x*x+y*y)/a2
    t, w = np.polynomial.legendre.leggauss(16)
    t = (t+1)/2
    integrand = np.exp(-z[:, None]*t)*w/2
    f, d1, d2, d3 = (np.sum(integrand*(-t)**n, axis=1) for n in range(4))
    shape = (2*np.exp(z)*f+1)*d3/3 - 3*d2 + 4*d1 - 4*f/3
    return F*h**2*x*y*(x*x-y*y)*shape/a2**3


def radial(patch, fields, inviscid, total):
    """Measure at the original edges. Keep the native components as a separate check."""
    xy = patch.select(patch.edges)
    axis = np.repeat([0, 1], [mask.sum() for mask in patch.masks])
    unit = xy/np.linalg.norm(xy, axis=1)[:, None]
    idx = np.arange(len(axis))
    fields.update(xy_m=xy, edge_axis=axis)

    def rms(a):
        return np.sqrt(np.mean(a*a))

    result = dict(edges=len(xy))
    for name, acc in [('inviscid', inviscid), ('total', total)]:
        native = patch.select(acc)
        other = patch.select(transverse(acc))
        a = native*unit[idx, axis] + other*unit[idx, 1-axis]
        fields[name+'_native_m_s2'] = native
        fields[name+'_radial_m_s2'] = a
        result[name] = dict(radial_rms_m_s2=rms(a), max_radial_m_s2=abs(a).max(),
                            above_0001_m_s2=int((abs(a) > .001).sum()),
                            native_component_rms_m_s2=rms(native),
                            max_native_component_m_s2=abs(native).max())
    return result


def rate_summary(total, reference):
    error = abs(total-reference)
    return dict(max_error_s=error.max(), rms_error_s=np.sqrt(np.mean(error**2)),
                above_002_s=int((error > .02).sum()),
                opposite_sign=int((total*reference < 0).sum()),
                false_growth=int(((total > 0) & (reference < 0)).sum()),
                false_decay=int(((total < 0) & (reference > 0)).sum()),
                zero_rate=int((total == 0).sum()))


def smooth(patch, water, output):
    """Compare one spatial operator with the integrated Gaussian and archived R296 rates."""
    nu = water.mu/water.rho
    u = Edges(*(swirl(xy.reshape(-1, 2))[:, k].reshape(xy.shape[:2])
                for k, xy in enumerate(patch.edges)))
    potential = pressure_potential(np.linalg.norm(patch.xy, axis=2))
    pressure, adv, visc = forces(u, potential, H, nu)
    total = pressure+adv+visc
    mask = patch.strong

    def circulation(e):
        return H**2*curl(e, H)[mask]

    gamma = circulation(u)
    center = patch.center[mask]
    ref = cell_reference(patch.corners[mask], nu)
    fields = dict(cell_id=np.flatnonzero(mask), center_m=center, circulation_m2_s=gamma,
                  cell_reference_s=ref, leading_advection_s=leading_advection(center, H))
    acc = radial(patch, fields, pressure+adv, total)
    with np.load(EVIDENCE/'r296/core.npz') as old:
        for key in ('cell_id', 'center_m', 'cell_reference_s'):
            np.testing.assert_array_equal(fields[key], old[key])
        np.testing.assert_allclose(gamma, old['circulation_m2_s'], atol=0., rtol=1e-12)
        # Check the original edge set without depending on its storage order.
        def sorted_rows(xy):
            return xy[np.lexsort(xy.T)]
        np.testing.assert_array_equal(sorted_rows(fields['xy_m']),
                                      sorted_rows(old['xy_m'][~old['spoke']]))
        previous = old['sampled_rate_total']
    rates = dict(pressure=pressure, advection=adv, stress=visc, total=total,
                 kinetic=gradient(-kinetic(u), H), rotation=rotational(u, curl(u, H)))
    for key, force in rates.items():
        fields['rate_'+key] = circulation(force)/gamma
    predicted, measured = fields['leading_advection_s'], fields['rate_advection']
    error = measured-predicted
    now = fields['rate_total']
    worst = np.argmax(abs(now-ref))
    old_worst = np.argmax(abs(previous-ref))

    def example(index):
        return dict(cell_id=int(fields['cell_id'][index]), xy_mm=(center[index]*1000).tolist(),
                    reference_s=ref[index], previous_s=previous[index],
                    **{key+'_s': fields['rate_'+key][index] for key in rates})

    wrong = now*ref < 0
    radii = np.linalg.norm(center[wrong], axis=1)
    report = dict(strong_cells=len(ref), radial=acc, previous=rate_summary(previous, ref),
                  current=rate_summary(now, ref), worst=example(worst),
                  previous_worst=example(old_worst),
                  max_abs_rate_s={k: abs(fields['rate_'+k]).max() for k in rates},
                  max_stress_error_s=abs(fields['rate_stress']-ref).max(),
                  leading_max_error_s=abs(error).max(),
                  leading_relative_l2=np.linalg.norm(error)/np.linalg.norm(measured),
                  leading_sign_mismatches=int((np.sign(ref+predicted) != np.sign(now)).sum()),
                  stress_sign_errors=int((fields['rate_stress']*ref < 0).sum()),
                  wrong_radius_range_m=[radii.min(), radii.max()] if len(radii) else [],
                  corrected_signs=int(((previous*ref < 0) & (now*ref > 0)).sum()),
                  new_sign_errors=int(((previous*ref > 0) & (now*ref < 0)).sum()))
    np.savez_compressed(output/'core.npz', **fields)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    path = parser.parse_args().output
    path.mkdir(parents=True, exist_ok=True)
    patch = Patch()
    report = prerequisites(patch)
    gates = report['gates']
    if all(gates.values()):
        water = Liquid()
        flow = smooth(patch, water, path)
        report.update(spacing_m=H, density_kg_m3=water.rho, viscosity_Pa_s=water.mu, smooth=flow)
        gates['radial'] = bool(flow['radial']['total']['radial_rms_m_s2'] < .001)
    report['controls_passed'] = all(gates.values())
    text = json.dumps(report, indent=2, allow_nan=False)+'\n'
    (path/'controls.json').write_text(text)
    print(text, end='')
    if not report['controls_passed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
