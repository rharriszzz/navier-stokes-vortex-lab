"""Scientific R300. Static shear and directional energy derivatives, no time steps."""
import argparse
import json
from pathlib import Path

import numpy as np

from . import disk_kinetic as grid
from .disk_circulation import Edges
from .disk_kinetic_check import controls
from .split_work import energy_density, force_potential, kinetic_energy
from .tilted_shear_check import profile, samples

MODE = (3, 4)
LEVELS = (64, 128, 256, 512)
AMPLITUDES = (1/64, 1/128, 1/256, 1/512)
TAUS = (1/64, 1/128, 1/256, 1/512)


def offset(e, w, step):
    return Edges(*(x + step*y for x, y in zip(e, w)))


def rms(e, h):
    return h*np.sqrt(e.dot(e))


def acceleration(e, k, h):
    return grid.inverse_mass(grid.rotational(e, h) + grid.gradient(-k, h))


def harmonics(field, phase, trig):
    """The quadratic outputs have harmonics 1 to 4 on the two-sine input."""
    return [2*np.mean(field*trig(j*phase)) for j in range(1, 5)]


def shear_level(n, amplitude, mode=MODE):
    """Compare the full staggered fields, including their signed harmonics."""
    h = 1/n
    phase, edge, e = samples(n, mode, amplitude)
    cell_phase = phase + np.pi*sum(mode)/n
    kf, ke = force_potential(e), energy_density(e)
    energy = .5*h*h*e.dot(grid.mass(e))
    g = grid.gradient(kf-ke, h)
    split = acceleration(e, kf, h)
    matched = acceleration(e, ke, h)
    old = acceleration(e, grid.kinetic(e), h)

    def metrics(a):
        c = grid.curl(a, h)
        return dict(rms=rms(a, h), curl_rms=np.sqrt(np.mean(c*c)),
                    x_sin=harmonics(a.x, edge.x, np.sin), y_sin=harmonics(a.y, edge.y, np.sin),
                    curl_cos=harmonics(c, cell_phase, np.cos))

    def summary(k):
        return dict(min=k.min(), max=k.max(), mean=k.mean(), cos=harmonics(k, phase, np.cos))

    # The analytic O(h²) gap is an independent directional check on both stencils.
    f, df, ddf = profile(phase, amplitude)
    z = 2*np.pi*np.hypot(*mode)*h
    s = (np.prod(mode)/np.dot(mode, mode))**2
    leading = -z*z*((1+2*s)*(df*df+f*ddf) + s*df*df)/12
    difference = offset(matched, split, -1)
    return dict(n=n, mass_energy=energy, K_F=summary(kf), K_E=summary(ke),
                energy_sum_error=abs(ke.mean()/energy-1),
                divergence_max=abs(grid.divergence(e, h)).max(),
                eta=rms(g, h), gap_residual_rms=np.sqrt(np.mean((kf-ke-leading)**2)),
                acceleration_identity_rms=rms(offset(difference, g, -1), h),
                curl_difference_max=abs(grid.curl(difference, h)).max(),
                R298=metrics(old), split=metrics(split), matched=metrics(matched))


def probe_direction(kf, ke, h):
    """Do not amplify an unresolved potential difference."""
    g = grid.gradient(kf-ke, h)
    eta = rms(g, h)
    noise = 64*np.finfo(float).eps*max(abs(kf).max(), abs(ke).max())/h
    if eta <= noise:
        return dict(eta=eta, noise=noise, sensitive=False), None
    w = Edges(-g.x/eta, -g.y/eta)
    return dict(eta=eta, noise=noise, sensitive=True, rms=rms(w, h),
                curl_max=abs(grid.curl(w, h)).max(),
                divergence_rms=np.sqrt(np.mean(grid.divergence(w, h)**2))), w


def differentiate(e, rho, h, dr, de):
    """Centered scalar T differences along fixed, independently solved tendencies."""
    if max(TAUS)*abs(dr).max() >= rho:
        raise ValueError('Density range includes zero')

    def energy(t):
        return kinetic_energy(rho+t*dr, offset(e, de, t), h)

    series = [(energy(t)-energy(-t))/(2*t) for t in TAUS]
    # T is cubic on this line, so two consecutive slopes remove the cubic exactly.
    return series, (4*series[-1]-series[-2])/3


def work_at(e, rho, h):
    """Compute both loads from scratch on the same perturbed velocity."""
    ke = energy_density(e)
    me = grid.mass(e)
    # Use the energy-derived flux rho M e, independently of the W formula.
    dr = -rho*grid.divergence(me, h)
    d = grid.divergence(e, h)
    density_power = h*h*np.sum(ke*dr)
    result = dict(density_power=density_power, continuity_max=abs(dr+rho*d).max(),
                  density_min=rho-max(TAUS)*abs(dr).max())
    for label, k in [('split', force_potential(e)), ('matched', ke)]:
        de = acceleration(e, k, h)
        force_power = rho*h*h*me.dot(de)
        measured = force_power + density_power
        predicted = rho*h*h*np.sum((k-ke)*d)
        series, extrapolated = differentiate(e, rho, h, dr, de)
        result[label] = dict(force_power=force_power, work=measured, formula=predicted,
                             centered_T=series, extrapolated_T=extrapolated)
    return result


def probe(n, direction, rho=1.):
    """Freeze w at e0 and reverse only the prescribed amplitude within each pair."""
    h = 1/n
    _, _, e = samples(n, MODE, 1/3)
    base = Edges(*(direction*x for x in e))
    kf, ke = force_potential(base), energy_density(base)
    stats, w = probe_direction(kf, ke, h)
    result = dict(n=n, direction=direction, rho=rho, probe=stats, pairs=[])
    if w is None:
        return result
    result['predicted_slope'] = expected = rho*stats['eta']
    result['base'] = work_at(base, rho, h)
    for epsilon in AMPLITUDES:
        plus = work_at(offset(base, w, epsilon), rho, h)
        minus = work_at(offset(base, w, -epsilon), rho, h)
        wp, wm = plus['split']['work'], minus['split']['work']
        slope = (wp-wm)/(2*epsilon)
        result['pairs'].append(dict(epsilon=epsilon, plus=plus, minus=minus,
                                    slope=slope, even=(wp+wm)/2,
                                    relative_error=abs(slope/expected-1)))
    return result


def run():
    result = controls(potential=force_potential, energy=energy_density, require_nonnegative=True)
    if not all(result['gates'].values()):
        result['stop'] = 'failed prerequisite'
        return result
    result.update(mode=MODE, taus=TAUS, shear_levels={}, probes=[])
    for name, amplitude in [('sine', 0.), ('mixture', 1/3)]:
        levels = result['shear_levels'][name] = []
        for n in LEVELS:
            row = shear_level(n, amplitude)
            levels.append(row)
            if not (row['K_E']['min'] >= 0 and row['energy_sum_error'] < 1e-13
                    and row['divergence_max'] < 64*n*np.finfo(float).eps):
                result['stop'] = 'failed shear prerequisite'
                return result
    for n in LEVELS:
        for direction in (1, -1):
            current = probe(n, direction)
            result['probes'].append(current)
            if not current['probe']['sensitive']:
                result['stop'] = 'insensitive probe'
                return result
            if any(pair['slope'] <= 0 for pair in current['pairs']):
                result['stop'] = 'unexpected work sign'
                return result
            states = [current['base']] + [p[key] for p in current['pairs']
                                          for key in ('plus', 'minus')]
            for state in states:
                for key in ('split', 'matched'):
                    measurement = state[key]
                    if (abs(measurement['work']-measurement['formula']) > 1e-13 or
                            abs(measurement['work']-measurement['extrapolated_T']) > 1e-12):
                        result['stop'] = 'work control failed'
                        return result
    result['stop'] = 'static comparison complete'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    report = run()
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    print(report['gates'], report['stop'])
    if report['stop'] != 'static comparison complete':
        raise SystemExit(1)
