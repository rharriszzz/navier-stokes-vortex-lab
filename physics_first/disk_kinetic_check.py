"""R298 static controls and wave energy comparison. No projection or time advance."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.fft import dstn, idstn

from . import disk_circulation as original
from . import disk_kinetic as pair
from .disk_circulation import Edges
from .disk_circulation_check import H, Patch, prerequisites


def maximum(e):
    return max(abs(a).max() for a in e)


def shear_profiles():
    """Rational input rows shared by the axial controls."""
    w = np.array([Fraction(j*j) + Fraction(1, 12) for j in range(-6, 7)])
    profiles = dict(square=w, reversed=-w, offset=w+3,
                    periodic=np.array([Fraction(x, 7) for x in
                                       (3, 1, -7, 8, 5, 0, 6, -2, 3, -1, 2, 4, -5)]))
    profiles['reflected'] = profiles['periodic'][::-1]
    return profiles


def shear(potential=pair.kinetic):
    """Test exact identities on 13 distinct rows, then solve in float64."""
    reference_ok = True
    corrected_ok = True
    worst = 0.
    examples = {}
    rejected_max = {}
    for name, values in shear_profiles().items():
        u = np.tile(values[:, None], (1, 9))
        for axis, e in enumerate((Edges(u, 0*u), Edges(0*u.T, u.T))):
            old = pair.gradient(-pair.original_kinetic(e), 1)
            baseline = pair.rotational(e, 1, filtered=False) + old
            rejected = pair.rotational(e, 1) + old
            candidate = pair.advection(e, 1, potential=potential)
            reference_ok &= maximum(baseline) == 0
            corrected_ok &= maximum(candidate) == 0
            rejected_max.setdefault(name, []).append(str(maximum(rejected)))
            if name == 'square':
                idx = (6, 4) if axis == 0 else (4, 6)
                examples['xy'[axis]] = {key: [str(a[idx]) for a in force]
                                        for key, force in (('R297', baseline),
                                                           ('rejected', rejected),
                                                           ('candidate', candidate))}
                reference_ok &= (rejected[1-axis][idx] == Fraction(-1, 3)
                                 and rejected[axis][idx] == 0)
            ef = Edges(*(a.astype(float) for a in e))
            acc = pair.inverse_mass(pair.advection(ef, 1., potential=potential))
            worst = max(worst, maximum(acc)/max(1., maximum(ef)**2))
    return dict(exact_vectors=examples, rejected_max_by_direction=rejected_max,
                reference_ok=bool(reference_ok), corrected_zero=bool(corrected_ok),
                max_scaled_acceleration=worst)


def work(shape, potential=pair.kinetic, energy=pair.kinetic):
    """Check the mass energy sum and force power separately at fixed density."""
    random = np.random.default_rng(298)
    e = Edges(*(random.normal(size=shape) for _ in range(2)))
    p = random.normal(size=shape)
    rho = 998.
    k = potential(e)
    stored = k if energy is potential else energy(e)
    d = pair.divergence(e, H)
    r = pair.rotational(e, H)
    g = pair.gradient(-p/rho, H)
    adv = r + pair.gradient(-k, H)
    load = adv + g
    acc = pair.inverse_mass(load)
    me = pair.mass(e)

    def scale(a):
        return sum(np.sum(abs(u*v)) for u, v in zip(e, a))

    power = H**2*np.sum((p + rho*k)*d)
    pressure_acc = pair.inverse_mass(g)
    defects = dict(kinetic=abs(2*stored.sum()/e.dot(me)-1),
                   rotation=abs(e.dot(r))/scale(r),
                   rotation_after_solve=abs(me.dot(pair.inverse_mass(r)))/scale(r),
                   pressure_acceleration=max(abs(a-b).max() for a, b in zip(pressure_acc, g))/maximum(g),
                   pressure=abs(e.dot(g)-np.sum(p*d)/rho)/scale(g),
                   advection=abs(e.dot(adv)-np.sum(k*d))/scale(adv),
                   full_power=abs(rho*H**2*me.dot(acc)-power)/(rho*H**2*scale(load)),
                   solve=max(abs(a-b).max() for a, b in zip(pair.mass(acc), load))/maximum(load))
    return dict(relative_defects=defects, local_min=stored.min(), local_max=stored.max(),
                negative_vertices=int((stored < 0).sum()), vertices=stored.size)


def open_solve(load):
    """R297 finite edges. The cell matrix h² C Cᵀ has zero exterior values."""
    q = original.curl(load, 1)
    m, n = q.shape
    sy = np.sin(np.pi*np.arange(1, m+1)/(2*(m+1)))
    sx = np.sin(np.pi*np.arange(1, n+1)/(2*(n+1)))
    lam = 4*(sy[:, None]**2 + sx**2)
    t = 1/12 + lam/18
    z = idstn(dstn(q, type=1)*t/(1 + lam*t), type=1)
    return Edges(load.x - np.diff(np.pad(z, ((1, 1), (0, 0))), axis=0),
                 load.y + np.diff(np.pad(z, ((0, 0), (1, 1))), axis=1))


def interior(patch, force_potential=pair.kinetic):
    """Evaluate analytic affine data through a halo. Never wrap a rigid field."""
    i, j = patch.i, patch.j
    pattern = np.array([1., 0., -1., 0.])
    waves = dict(wave=(-1.)**i*pattern[j % 4], rotated=(-1.)**j*pattern[i % 4],
                 irregular=np.sin(np.arange(i.size).reshape(i.shape)*1.1))
    loops, pressure = {}, {}
    for key, potential in waves.items():
        g = original.gradient(-potential, H)
        a = open_solve(g)
        loops[key] = abs(original.curl(a, H)[patch.cells]*H**2).max()
        pressure[key] = maximum(Edges(a.x-g.x, a.y-g.y))/maximum(g)

    # Four extra samples exceed the reach of every local load stencil.
    halo = 4
    axis = np.arange(i.min()-halo, i.max()+halo+1)*H
    x, y = np.meshgrid(axis, axis)
    keep = slice(halo, -halo)
    edges = slice(halo, -halo-1)

    def crop(a):
        return Edges(a.x[keep, edges], a.y[edges, keep])

    e = Edges(2*(x+H/2)-3*y, 4*x+5*(y+H/2))
    g = crop(pair.gradient(2*x+3*y, H))
    me = crop(pair.mass(e))
    linear = dict(gradient=max(abs(g.x-2).max(), abs(g.y-3).max()),
                  divergence=abs(pair.divergence(e, H)[keep, keep]-7).max(),
                  curl=abs(pair.curl(e, H)[edges, edges]-7).max(),
                  mass=max(abs(a-b).max() for a, b in zip(me, crop(e))))
    rigid = {}
    for omega in (10., -10.):
        velocity = Edges(-omega*y, omega*x)
        p = .5*omega**2*(x*x+y*y)
        load = crop(pair.advection(velocity, H, potential=force_potential) + pair.gradient(-p, H))
        rigid[str(omega)] = dict(load=abs(patch.select(load)).max(),
                                 acceleration=abs(patch.select(open_solve(load))).max())
    return dict(core_cells=int(patch.cells.sum()), linear_errors=linear, loop_max=loops,
                pressure_relative_change=pressure, rigid_max_component_m_s2=rigid)


def controls(*, potential=pair.kinetic, energy=pair.kinetic, require_nonnegative=False):
    result = dict(shear=shear(potential), gates={})
    s, gates = result['shear'], result['gates']
    if not s['reference_ok']:
        raise RuntimeError('Invalid shear control. Expected R297 zero and filtered −1/3.')
    gates['shear'] = bool(s['corrected_zero'] and s['max_scaled_acceleration'] < 1e-13)
    if not gates['shear']:
        return result
    patch = Patch()
    result['R297'] = prerequisites(patch)
    gates['R297'] = all(result['R297']['gates'].values())
    if not gates['R297']:
        return result
    result['work'] = w = work(patch.i.shape, potential, energy)
    gates['work'] = bool(max(w['relative_defects'].values()) < 1e-13)
    if require_nonnegative:
        gates['nonnegative'] = bool(w['local_min'] >= 0)
    if not all(gates.values()):
        return result
    result['interior'] = a = interior(patch, potential)
    gates.update(linear=bool(max(a['linear_errors'].values()) < 1e-9),
                 pressure_loop=bool(max(a['loop_max'].values()) < 1e-9),
                 pressure_acceleration=bool(max(a['pressure_relative_change'].values()) < 1e-13),
                 rigid=bool(max(v['acceleration'] for v in a['rigid_max_component_m_s2'].values())
                            < 1e-10))
    return result


def reference_energy(kx, ky):
    """Integrate |v|²/2 directly on the unit square with composite Gauss quadrature."""
    t, w = np.polynomial.legendre.leggauss(8)
    x = ((np.arange(32)[:, None]+(t+1)/2)/32).ravel()
    weights = np.tile(w/64, 32)
    speed = np.sin(2*np.pi*(kx*x[None, :] + ky*x[:, None]))
    return .5*(weights @ (speed**2) @ weights)


def face_means(n, kx, ky):
    """Unit-amplitude parallel shear perpendicular to integer wavevector (kx,ky)."""
    j, i = np.indices((n, n))
    phase = (kx*i + ky*j) % n
    k = np.hypot(kx, ky)
    u = -ky/k*np.sinc(ky/n)*np.sin(2*np.pi*(phase+kx/2)/n)
    v = kx/k*np.sinc(kx/n)*np.sin(2*np.pi*(phase+ky/2)/n)
    return Edges(u, v)


def predicted_acceleration(n, kx, ky):
    """Leading staggered vector error for one sine. See DISK_KINETIC.md."""
    j, i = np.indices((n, n))
    k = 2*np.pi*np.hypot(kx, ky)
    a, b = 2*np.pi*kx/k, 2*np.pi*ky/k
    amplitude = .75*(a*b)**2*k*(k/n)**2
    phase = (2*np.pi/n)*(kx*i + ky*j)
    return Edges(*(amplitude*c*np.sin(2*phase + k*c/n) for c in (a, b)))


def wave(n, kx, ky, energy):
    """Each continuous shear has zero inviscid acceleration at constant pressure."""
    h = 1/n
    e = face_means(n, kx, ky)
    old = pair.gradient(-pair.original_kinetic(e), h)
    baseline = pair.rotational(e, h, filtered=False) + old
    rejected = pair.rotational(e, h) + old
    k = pair.kinetic(e)
    load = pair.advection(e, h)
    acceleration = pair.inverse_mass(load)

    def metrics(a):
        return dict(component_rms=[np.sqrt(np.mean(x*x)) for x in a],
                    vector_rms=np.sqrt(a.dot(a))*h,
                    curl_rms=np.sqrt(np.mean(pair.curl(a, h)**2)))

    predicted = predicted_acceleration(n, kx, ky)
    residual = Edges(*(a-b for a, b in zip(acceleration, predicted)))
    return dict(n=n, leading_rms=h*np.sqrt(predicted.dot(predicted)),
                residual_rms=h*np.sqrt(residual.dot(residual)),
                divergence_max=abs(pair.divergence(e, h)).max(),
                R297_energy_error=.5*h*h*e.dot(e)/energy-1,
                energy_error=h*h*k.sum()/energy-1,
                mass_energy_error=.5*h*h*e.dot(pair.mass(e))/energy-1,
                local_min=k.min(), local_max=k.max(), negative_vertices=int((k < 0).sum()),
                R297=metrics(baseline), rejected=metrics(rejected),
                candidate_load=metrics(load), candidate_acceleration=metrics(acceleration))


def waves():
    report = {}
    for label, (kx, ky) in [('axial', (0, 5)), ('oblique', (3, 4))]:
        energy = reference_energy(kx, ky)
        levels = [wave(n, kx, ky, energy) for n in (32, 64, 128, 256, 512)]
        for coarse, fine in zip(levels, levels[1:]):
            fine['energy_order'] = np.log2(abs(coarse['energy_error']/fine['energy_error']))
        report[label] = dict(mode=[kx, ky], quadrature=energy, levels=levels)
    return report


def timings():
    """Median elapsed time including multiplier construction, excluding input setup."""
    for n in (128, 256, 512):
        load = pair.advection(face_means(n, 3, 4), 1/n)
        pair.inverse_mass(load)
        elapsed = []
        for _ in range(11):
            start = perf_counter()
            pair.inverse_mass(load)
            elapsed.append(perf_counter()-start)
        print(f'{n} x {n} periodic inverse, median of 11 calls: {1e3*np.median(elapsed):.4f} ms')


def run():
    result = controls()
    result['controls_passed'] = all(result['gates'].values())
    if result['controls_passed']:
        result['waves'] = waves()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    path = parser.parse_args().output
    path.mkdir(parents=True, exist_ok=True)
    result = run()
    (path/'controls.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(result['gates'])
    if not result['controls_passed']:
        raise SystemExit(1)
    timings()


if __name__ == '__main__':
    main()
