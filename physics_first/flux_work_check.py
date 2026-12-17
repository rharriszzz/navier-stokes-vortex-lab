"""R301 and R302 static checks of staggered transport against R297 and R300 on identical data."""
import argparse
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from . import disk_kinetic as grid
from . import liquid_imex_2d as water
from . import split_work_check as prior
from .disk_circulation import Edges
from .disk_circulation_check import H, Patch, prerequisites
from .disk_kinetic_check import maximum, shear_profiles
from .flux_work import TWO_INTERVAL, crossing, fluxes, leading_error, power, rates
from .liquid_imex import Liquid
from .split_work import energy_density, force_potential
from .tilted_shear_check import samples

TAUS = tuple(2.**(-p) for p in range(7, 13))
ARCHIVE = Path(__file__).resolve().parents[1]/'docs/physics-first/r300/controls.json'


def original(e, h):
    """R297 on the same periodic face arrays, without the R298 mass or filters."""
    return grid.rotational(e, h, filtered=False) + grid.gradient(-grid.original_kinetic(e), h)


def reference(e, h, weight):
    """Subtract the divergence of the simplified flux change from R297."""
    base = original(e, h)
    if not weight:
        return base
    corrected = []
    for i, (u, a) in enumerate(zip(e, base)):
        delta = []
        for axis, v in zip((1, 0), e):
            # Divide out the uniform density. Index arrays from the cut after k.
            f = (v + np.roll(v, -1, 1-i))/2
            forward = (f + np.roll(f, -1, axis))*(np.roll(u, -2, axis) - np.roll(u, -1, axis))
            backward = (f + np.roll(f, 1, axis))*(u - np.roll(u, 1, axis))
            delta.append(float(weight)*(forward-backward)/4)
        corrected.append(a - grid.divergence(Edges(*delta), h))
    return Edges(*corrected)


def agreement(e, h, acceleration, weight):
    error = maximum(prior.offset(acceleration, reference(e, h, weight), -1))
    key = 'corrected' if weight else 'R297'
    return {key+'_max': error, key+'_scaled': error/max(1., maximum(e)**2/h)}


def axial(weight=0):
    exact, scaled = {}, 0.
    for name, values in shear_profiles().items():
        u = np.tile(values[:, None], (1, 9))
        for axis, e in enumerate((Edges(u, 0*u), Edges(0*u.T, u.T))):
            acc = rates(e, 1, 1, weight=weight).acceleration
            exact[name+'_'+'xy'[axis]] = bool(maximum(acc) == 0)
            v = Edges(*(x.astype(float) for x in e))
            acc = rates(v, 1., 1., weight=weight).acceleration
            scaled = max(scaled, maximum(acc)/max(1., maximum(v)**2))
    return dict(exact=exact, scaled=scaled)


def compare_water():
    """Use the original R294 slow and fluxes with viscosity and conduction disabled."""
    w = Liquid()
    w.mu = w.k = 0.
    rng = np.random.default_rng(301)
    mx, my = rng.normal(size=(2, 5, 7))
    state = np.array([np.zeros_like(mx), mx, my, np.zeros_like(mx)])
    u, v, kinetic = water.kinetic(w, state)
    state[3] = kinetic
    slow = water.slow(w, state, .13, .13)
    fx, fy = water.fluxes(slow, slow.pressure, mx, my)
    mass, dual = fluxes(Edges(u, v), w.rho)
    fields = (mass.x, mass.y, *dual[0][1], *dual[1][1])
    reference = (fx[0], fy[0], fx[1], fy[1], fx[2], fy[2])
    errors = [abs(x-y).max()/max(1., abs(y).max()) for x, y in zip(fields, reference)]
    return dict(pressure_max=abs(slow.pressure).max(), flux_errors=errors)


def periodic(shape, weight=0):
    """Check local dual power, shared mass, global inventories and pressure work."""
    rng = np.random.default_rng(298)
    e = Edges(*(rng.normal(size=shape) for _ in range(2)))
    p = rng.normal(size=shape)
    rho = 998.
    mass, dual = fluxes(e, rho, weight=weight)
    state = rates(e, rho, H, weight=weight)
    full = rates(e, rho, H, p, weight=weight)
    balance = power(e, state, H)
    p_work = H**2*np.sum(p*grid.divergence(e, H))
    p_rate = grid.gradient(-p/rho, H)
    pressure_error = prior.offset(prior.offset(full.acceleration, state.acceleration, -1), p_rate, -1)
    # Isolate pressure on a rest field as in R298, avoiding subtraction of large loads.
    rest = Edges(0*e.x, 0*e.y)
    pressure = rates(rest, rho, H, p, weight=weight).acceleration

    def drift(rate):
        return abs(rate.sum())/max(1., abs(rate).sum())

    error = maximum(prior.offset(state.acceleration, reference(e, H, weight), -1))
    errors = dict(mass=drift(state.density))
    errors['corrected' if weight else 'R297'] = error/max(1., maximum(state.acceleration))
    errors['pressure'] = maximum(prior.offset(pressure, p_rate, -1))/max(1., maximum(p_rate))
    errors['combined'] = maximum(pressure_error)/max(1., maximum(full.acceleration))
    scale = 0.
    for i, (u, dr, dm, (transport, _)) in enumerate(zip(e, state.face_density, state.momentum, dual)):
        errors[f'momentum_{i}'] = drift(dm)
        mismatch = dr + water.divergence(*transport, H, H)
        errors[f'dual_{i}'] = abs(mismatch).max()/max(1., maximum(mass)/H)
        expected = Edges(*(water.forward_mean(m, 1-i) for m in mass))
        if weight:
            cut_error = maximum(prior.offset(transport, expected, -1))
            errors[f'cut_mass_{i}'] = cut_error/max(1., maximum(expected))
        kinetic_flux = Edges(*(crossing(f, u, axis, weight).kinetic
                               for f, axis in zip(expected, (1, 0))))
        local = u*dm - u*u*dr/2
        defect = local + water.divergence(*kinetic_flux, H, H)
        errors[f'local_power_{i}'] = abs(defect).max()/max(1., maximum(kinetic_flux)/H)
        scale += H**2*np.sum(abs(u*dm)+abs(u*u*dr)/2)
    errors['power'] = abs(balance['net'])/max(1., scale)
    measured = power(e, full, H)['net']
    errors['full_power'] = abs(measured-p_work)/max(1., scale)
    return dict(relative=errors, advective=balance, pressure_prediction=p_work,
                full_measured=measured, power_scale=scale)


def interior(patch, weight=0):
    """Use the 30 mm interior of the original 225² grid, far from periodic copies."""
    x, y = patch.xy.transpose(2, 0, 1)
    i, j = patch.i, patch.j
    # The R297 edge masks omit the final column or row of the periodic arrays.
    def core(v):
        return patch.select(Edges(v.x[:, :-1], v.y[:-1]))

    def affine(x, y):
        return 2*x-3*y, 4*x+5*y

    ux, vx = affine(x+H/2, y)
    uy, vy = affine(x, y+H/2)
    e = Edges(ux, vy)
    state = rates(e, 1., H, weight=weight)
    expected = Edges(-2*ux+3*vx, -4*uy-5*vy)
    linear = dict(acceleration=abs(core(prior.offset(state.acceleration, expected, -1))).max(),
                  density=abs(state.density[1:-1, 1:-1]+7).max(),
                  face_density=abs(core(state.face_density)+7).max())
    rigid = {}
    for omega in (10., -10.):
        v = Edges(-omega*y, omega*x)
        p = omega**2*(x*x+y*y)/2
        adv = rates(v, 1., H, weight=weight).acceleration
        radial = Edges(omega**2*(x+H/2), omega**2*(y+H/2))
        full = rates(v, 1., H, p, weight=weight).acceleration
        rigid[str(omega)] = dict(outward_error=abs(core(prior.offset(adv, radial, -1))).max(),
                                 balanced=abs(core(full)).max())
    pattern = np.array([1., 0., -1., 0.])
    waves = dict(wave=(-1.)**i*pattern[j % 4], rotated=(-1.)**j*pattern[i % 4],
                 irregular=np.sin(np.arange(i.size).reshape(i.shape)*1.1))
    loops, pressure = {}, {}
    for name, p in waves.items():
        response = rates(Edges(0*x, 0*y), 1., H, p, weight=weight).acceleration
        loops[name] = abs(grid.curl(response, H)[:-1, :-1][patch.cells]*H**2).max()
        pressure[name] = abs(core(response+grid.gradient(p, H))).max()/maximum(response)
    return dict(linear=linear, rigid=rigid, loops=loops, pressure=pressure)


def controls(weight=0):
    patch = Patch()
    result = dict(R297=prerequisites(patch))
    gates = result['gates'] = dict(R297=all(result['R297']['gates'].values()))
    if not gates['R297']:
        return result
    result['axial'] = a = axial(weight)
    gates['axial'] = bool(all(a['exact'].values()) and a['scaled'] < 1e-13)
    if not gates['axial']:
        return result
    result['reference'] = ref = compare_water()
    gates['R294'] = bool(ref['pressure_max'] == 0 and max(ref['flux_errors']) < 1e-13)
    if not gates['R294']:
        return result
    result['periodic'] = test = periodic(patch.i.shape, weight)
    gates['periodic'] = bool(max(test['relative'].values()) < 1e-13)
    if not gates['periodic']:
        return result
    result['interior'] = r = interior(patch, weight)
    gates.update(linear=bool(max(r['linear'].values()) < 1e-9),
                 pressure=bool(max(r['pressure'].values()) < 1e-13 and max(r['loops'].values()) < 1e-9),
                 rigid=bool(max(max(v.values()) for v in r['rigid'].values()) < 1e-10))
    return result


def shear_level(n, amplitude, mode=prior.MODE, *, weight=0):
    h = 1/n
    phase, edge, e = samples(n, mode, amplitude)
    state = rates(e, 1., h, weight=weight)
    acc = state.acceleration
    curl = grid.curl(acc, h)
    corner = phase + np.pi*sum(mode)/n
    row = dict(n=n, divergence_max=abs(state.density).max(), energy=h*h*e.dot(e)/2,
               net_power=power(e, state, h)['net'], **agreement(e, h, acc, weight),
               rms=prior.rms(acc, h), curl_rms=np.sqrt(np.mean(curl**2)),
               x_sin=prior.harmonics(acc.x, edge.x, np.sin),
               y_sin=prior.harmonics(acc.y, edge.y, np.sin),
               curl_cos=prior.harmonics(curl, corner, np.cos))
    if not weight:
        predicted, predicted_curl = leading_error(n, mode, amplitude)
        row.update(vector_residual=prior.rms(prior.offset(acc, predicted, -1), h),
                   curl_residual=np.sqrt(np.mean((curl-predicted_curl)**2)))
    return row


def differentiate(e, state, h):
    """Difference the R294 scalar energy along a fixed line in (rho, mx, my)."""
    lower = 1-max(TAUS)*abs(state.density).max()
    if lower <= 0:
        raise ValueError('Density range includes zero')
    reference = SimpleNamespace(rho=1.)

    def energy(t):
        dr = np.longdouble(t)*state.density
        m = prior.offset(e, state.momentum, np.longdouble(t))
        _, _, density = water.kinetic(reference, (dr, *m, None))
        return h*h*np.sum(density)

    centered = [(energy(t)-energy(-t))/(2*t) for t in TAUS]
    # Eliminate the tau² and tau⁴ terms of the rational energy difference.
    coarse, mid, fine = centered[-3:]
    extrapolated = (64*fine-20*mid+coarse)/45
    return dict(positive_bound=lower, centered=list(map(float, centered)),
                extrapolated=float(extrapolated))


def work_at(e, h, weight=0):
    state = rates(e, 1., h, weight=weight)
    budget = power(e, state, h)
    scalar = differentiate(e, state, h)
    return dict(**budget, **scalar, derivative_error=abs(scalar['extrapolated']-budget['net']),
                **agreement(e, h, state.acceleration, weight))


def probe(archived, weight=0):
    """Reconstruct the R300 probe without choosing a new disturbance direction."""
    n, sign = archived['n'], archived['direction']
    h = 1/n
    _, _, e = samples(n, prior.MODE, 1/3)
    base = Edges(*(sign*x for x in e))
    stats, w = prior.probe_direction(force_potential(base), energy_density(base), h)
    if w is None or not np.isclose(stats['eta'], archived['probe']['eta'], rtol=1e-13, atol=0):
        raise ValueError('Could not reproduce the R300 probe')
    result = dict(n=n, direction=sign, eta=stats['eta'], base=work_at(base, h, weight), pairs=[])
    for amp, old in zip(prior.AMPLITUDES, archived['pairs'], strict=True):
        if amp != old['epsilon']:
            raise ValueError('R300 perturbation amplitude changed')
        plus = work_at(prior.offset(base, w, amp), h, weight)
        minus = work_at(prior.offset(base, w, -amp), h, weight)
        result['pairs'].append(dict(epsilon=amp, plus=plus, minus=minus,
                                    slope=(plus['net']-minus['net'])/(2*amp),
                                    R300_slope=old['slope']))
    return result


def run(weight=0):
    result = controls(weight)
    if weight:
        result['weight'] = str(weight)
    comparison = 'corrected_scaled' if weight else 'R297_scaled'
    if not all(result['gates'].values()):
        result['stop'] = 'failed prerequisite'
        return result
    archive = json.loads(ARCHIVE.read_text())
    if (tuple(archive['mode']) != prior.MODE or archive['stop'] != 'static comparison complete'
            or [(p['n'], p['direction'], p['rho']) for p in archive['probes']]
            != [(n, d, 1.) for n in prior.LEVELS for d in (1, -1)]):
        raise ValueError('R300 reference inputs changed')
    result.update(mode=prior.MODE, taus=TAUS, shear_levels={}, probes=[])
    for name, amplitude in [('sine', 0.), ('mixture', 1/3)]:
        rows = result['shear_levels'][name] = []
        for n, old in zip(prior.LEVELS, archive['shear_levels'][name], strict=True):
            if n != old['n']:
                raise ValueError('R300 grid changed')
            row = shear_level(n, amplitude, weight=weight)
            row['R300'] = {k: old[k] for k in ('split', 'matched')}
            rows.append(row)
            if not (row['divergence_max'] < 64*n*np.finfo(float).eps
                    and row[comparison] < 1e-13 and abs(row['net_power']) < 1e-13):
                result['stop'] = 'failed shear control'
                return result
    for archived in archive['probes']:
        current = probe(archived, weight)
        result['probes'].append(current)
        states = [current['base']]+[p[k] for p in current['pairs'] for k in ('plus', 'minus')]
        if not all(abs(s['net']) < 1e-13 and s['derivative_error'] < 1e-12
                   and s[comparison] < 1e-13 for s in states):
            result['stop'] = 'failed work or acceleration control'
            return result
    result['stop'] = 'static comparison complete'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--two-interval', action='store_true', help='use the R302 weight of -1/6')
    args = parser.parse_args()
    report = run(TWO_INTERVAL if args.two_interval else 0)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    print(report['gates'], report['stop'])
    if report['stop'] != 'static comparison complete':
        raise SystemExit(1)
