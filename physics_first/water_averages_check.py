"""R325. Check pressure from averaged water states against independent controls."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from math import log2
from pathlib import Path

import CoolProp.CoolProp as CP
import numpy as np

from . import smooth_isobar as prior
from .cell_energy_check import gap as array_gap
from .pressure_work_check import ROOT
from .water_averages import (GRIDS, LENGTH, PI, SPEEDS, box_factor, cosine,
                             harmonic_means, integrate, invert, jet, liquid,
                             prediction, pressure_rate, sine, spectrum)
from .water_isobar import AMBIENT, PRESSURE, Helmholtz, liquid_point

INPUTS = {
    'r325/PLAN.md': '820d65c107b1c082036d98741d712d4bfd3a4f23ae74798a99c99b4cc2f2f762',
    'r324/controls.json': '498331ed4fe880434831ddc2f16c8452538c4164f303df00fdf0c311a4563afb',
    'r324/reference.json.gz': '00c3de3c77cf3f4fc82223ead102f39f876c0335e855cd867d0702894b9fdd63',
    '../../physics_first/smooth_isobar.py': '95ea109828d205b772b1730997913fd147ade832eed09ebca3a26efb02aa7d8f',
}
PRESSURE_FLOOR, RATE_FLOOR, SAVED_FLOOR = 1.e-7, 1.e-5, 1.e-6
DIGITS = 56
COLUMNS = ('n', 'phase', 'rho', 'I', 'rho_rate', 'I_rate', 'T_recovered',
           'bias', 'rate', 'leading_bias', 'leading_rate', 'R320_volume')


def gap(a, b, limit):
    """Subtract Decimal scalars before conversion. Decimal.max is not a reduction."""
    if isinstance(a, D):
        return array_gap(float(a-b), 0., limit)
    return array_gap(a, b, limit)


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')


def audit(a):
    """Check both seams, opposing receipts, reversal and actual mean kinetic energy."""
    n = len(a.mean)
    h = LENGTH/n
    dx, dy = a.rates()
    back = a.rates(tuple(-w for w in SPEEDS))
    errors = dict(reversal=gap(np.array([dx, dy]), -np.array(back), 1.e-18))
    speed2 = sum(w*w for w in SPEEDS)
    for axis, (face, rate, w) in enumerate(zip(a[1:], (dx, dy), SPEEDS), 1):
        received = np.full_like(rate, D(0))
        # Deposit shared transfers into the two adjoining cells, including wrap.
        for k, pair in enumerate(face):
            flux = w*pair/h
            received[k] -= flux
            received[(k+axis) % n] += flux
        errors[f'receipts_{axis}'] = gap(rate, received, 1.e-18)
        dr, dI = rate.T
        dK = dr*speed2/2
        energy_flux = w*(face[:, 1]+speed2*face[:, 0]/2+PRESSURE)
        total = (np.roll(energy_flux, axis)-energy_flux)/h
        errors[f'kinetic_{axis}'] = gap(total-dK, dI, 1.e-18)
        errors[f'inventory_{axis}'] = gap(np.array([sum(col) for col in
            (dr, dr*SPEEDS[0], dr*SPEEDS[1], dK, dI, total)]), 0, 1.e-18)
    return errors


def manufactured():
    """Pressure law p = p₀ + I − G(r) with G = 3r + 5 + cr²."""
    n = 64
    omega = 2*PI*(SPEEDS[0]+2*SPEEDS[1])/LENGTH
    one, two = (box_factor(D(m)/n) for m in (1, 2))
    checks = {}
    for name, amplitude, c in (('uniform', 0, -2), ('affine', 1, 0), ('curved', 1, -2)):
        def state(x):
            r = 4+amplitude*x
            return r, 3*r+5+c*r*r
        a = integrate(n, state)
        audit(a)
        r, energy = a.mean.T
        dr, power = sum(a.rates()).T
        bias = energy-(3*r+5+c*r*r)
        rate = power-(3+2*c*r)*dr
        expected = []
        for k in range(n):
            z = D(k)/n
            variance = (1+two*cosine(2*z))/2-(one*cosine(z))**2
            derivative = omega*(two-one**2)*sine(2*z)
            expected.append([4+amplitude*one*cosine(z), amplitude*omega*one*sine(z),
                             c*amplitude**2*variance, c*amplitude**2*derivative])
        if name == 'curved' and (max(bias) >= 0 or max(rate) <= 0):
            raise ValueError('missing quadratic signal')
        checks[name] = gap(np.array([r, dr, bias, rate]).T, np.array(expected), 1.e-12)
    return checks


def saved_table():
    with (ROOT/'r320/isobar.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if [int(row['phase']) for row in rows] != list(range(129)):
        raise ValueError('R320 phase order')
    return np.array([(D(x['rho']), D(x['rho'])*D(x['s'])) for x in rows])


def saved_rate(archive, n):
    volume = archive[f'volume_{n}']
    j, i = np.indices((n, n))
    if volume.shape != (n, n) or not np.array_equal(volume, volume[0, (i+2*j) % n]):
        raise ValueError('R320 phase mapping')
    return volume[0]


def check_flash(state, mean, rates, datum, bias, temp, pr, pe, rate):
    r, energy = mean
    state.update(CP.DmassUmass_INPUTS, float(r), float(datum+energy/r))
    if (state.phase() != CP.iphase_liquid or not state.cvmass() > 0
            or not state.isothermal_compressibility() > 0):
        raise ValueError('density-energy flash left liquid branch')
    a = state.first_partial_deriv(CP.iP, CP.iDmass, CP.iUmass)
    b = state.first_partial_deriv(CP.iP, CP.iUmass, CP.iDmass)
    other = pressure_rate(mean.astype(float), rates.astype(float), a, b)
    return dict(HEOS_temperature=gap(state.T(), float(temp), 1.e-7),
                HEOS_pressure=gap(state.p(), float(PRESSURE+bias), .003),
                HEOS_pr=gap(a/float(pr), 1, 1.e-8), HEOS_pe=gap(b/float(pe), 1, 1.e-8),
                HEOS_rate=gap(other, float(rate), .2))


def recover(eos, flash, datum, guess, mean, rates, fourier, derivative):
    """Use independent harmonic means and their tangent for a secant audit."""
    bias, temp, residual = invert(eos, mean, datum, guess)
    pr, pe, _ = jet(eos, mean[0], temp)
    rate = pressure_rate(mean, rates, pr, pe)
    checks = check_flash(flash, mean, rates, datum, bias, temp, pr, pe, rate)

    def pressure(pair, ref=datum):
        return invert(eos, pair, ref, temp)[0]

    step = D('1e-10')
    secant = (pressure(fourier+step*derivative)-pressure(fourier-step*derivative))/(2*step)
    shift = 65536
    moved = mean[0], mean[1]+shift*mean[0]
    change = rates[0], rates[1]+shift*rates[0]
    checks.update(energy_residual=float(residual),
                  quadrature_pressure=gap(bias, pressure(fourier), PRESSURE_FLOOR),
                  directional=gap(rate, secant, RATE_FLOOR),
                  datum_pressure=gap(bias, pressure(moved, datum-shift), PRESSURE_FLOOR),
                  datum_rate=gap(rate, pressure_rate(moved, change, pr, pe), RATE_FLOOR),
                  reversal_rate=gap(rate, -pressure_rate(mean, -rates, pr, pe), RATE_FLOOR))
    return (temp, bias, rate), checks


def uniform(eos, flash, datum):
    mean = np.array(liquid(eos, AMBIENT, datum))
    zero = np.array([D(0), D(0)])
    (_, bias, rate), checks = recover(eos, flash, datum, AMBIENT, mean, zero, mean, zero)
    checks.update(bias=gap(bias, 0, PRESSURE_FLOOR), rate=gap(rate, 0, RATE_FLOOR))
    return checks


def center_checks(eos, datum, half):
    terms, residuals = [], []
    for k, state in enumerate(half):
        turns = D(k)/256
        temp = AMBIENT+2*cosine(turns)
        p, _, _ = invert(eos, state, datum, temp)
        residuals.append(gap(p, 0, PRESSURE_FLOOR))
        terms.append(prediction(eos, turns, state[0]))
    return np.array(terms), max(residuals)


def quadrature(a, modes):
    n = len(a.mean)
    estimates, slopes = harmonic_means(modes, n)
    checks = {}
    for i, name in enumerate(('density', 'energy')):
        checks[name] = gap(a.mean[:, i], estimates[:, i], (1.e-12, 1.e-6)[i])
        for j, (rate, slope) in enumerate(zip(a.rates(), slopes)):
            checks[f'{name}_rate_{j}'] = gap(rate[:, i], slope[:, i], (1.e-11, 1.e-5)[i])
        checks[name+'_total_rate'] = gap(sum(a.rates())[:, i], sum(slopes)[:, i],
                                         (1.e-11, 1.e-5)[i])
    return estimates, sum(slopes), checks


def fields(n, eos, flash, datum, modes, terms, volume):
    a = integrate(n, lambda c: liquid(eos, AMBIENT+2*c, datum))
    checks = dict(balances=audit(a))
    estimated, derivative, checks['quadrature'] = quadrature(a, modes)
    rates = sum(a.rates())
    measured, errors = [], []
    for k in range(n//2+1):
        value, error = recover(eos, flash, datum, AMBIENT+2*cosine(D(k)/n),
                               a.mean[k], rates[k], estimated[k], derivative[k])
        measured.append(value)
        errors.append(error)
    checks['recovery'] = {name: max(row[name] for row in errors) for name in errors[0]}
    rows = []
    for k in range(n):
        index = min(k, n-k)
        sign = 1 if k <= n//2 else -1
        t, bias, rate = measured[index]
        lead, change = terms[index*(256//n)]*(2*PI/n)**2
        gap(a.mean[k], a.mean[index], 1.e-18)
        gap(rates[k], sign*rates[index], 1.e-18)
        rows.append((n, k, *a.mean[k], *rates[k], t, bias, sign*rate,
                     lead, sign*change, volume[k]))
    return rows, checks


def summary(values, floor, previous=None):
    rms = float(np.sqrt(np.mean(values**2)))
    order = None
    if previous and min(previous['rms'], rms) > floor:
        order = log2(previous['rms']/rms)
    return dict(rms=rms, order=order, minimum=float(min(values)), maximum=float(max(values)),
                mean=float(np.mean(values)), argmin=int(np.argmin(values)),
                argmax=int(np.argmax(values)), positive=int(sum(values > floor)),
                negative=int(sum(values < -floor)), unresolved=int(sum(abs(values) <= floor)))


def describe(rows, previous):
    values = np.asarray(rows, dtype=float)
    if not np.isfinite(values).all():
        raise ValueError('nonfinite fields')
    bias, rate, leading, change, volume = values.T[7:]
    result = {}
    for key, field, floor in (('bias', bias, PRESSURE_FLOOR), ('rate', rate, RATE_FLOOR),
                              ('leading_bias', leading, PRESSURE_FLOOR),
                              ('leading_rate', change, RATE_FLOOR),
                              ('bias_gap', bias-leading, PRESSURE_FLOOR),
                              ('rate_gap', rate-change, RATE_FLOOR),
                              ('R320_volume', volume, SAVED_FLOOR)):
        result[key] = summary(field, floor, previous.get(key))
    for name in ('bias', 'rate'):
        result[name+'_relative'] = result[name+'_gap']['rms']/result[name]['rms']
    resolved = (abs(rate) > RATE_FLOOR) & (abs(volume) > SAVED_FLOOR)
    result['phase_comparison'] = dict(
        same=int(sum(resolved & (rate*volume > 0))),
        opposite=np.flatnonzero(resolved & (rate*volume < 0)).tolist(),
        unresolved=np.flatnonzero(~resolved).tolist(),
        rms_ratio=result['rate']['rms']/result['R320_volume']['rms'])
    return result


def generate():
    inputs()
    with localcontext() as ctx, np.load(ROOT/'r320/rates.npz') as archive:
        ctx.prec = DIGITS
        data = dict(digits=DIGITS, manufactured=manufactured())
        eos = Helmholtz()
        flash = CP.AbstractState('HEOS', 'Water')
        _, datum, _ = liquid_point(eos, AMBIENT)
        data['uniform'] = uniform(eos, flash, datum)
        half = saved_table()
        modes = spectrum(half)
        terms, data['center_pressure'] = center_checks(eos, datum, half)
        data['grids'] = []
        phases, previous = [], {}
        for n in GRIDS:
            rows, checks = fields(n, eos, flash, datum, modes, terms, saved_rate(archive, n))
            previous = describe(rows, previous)
            data['grids'].append(dict(n=n, checks=checks, **previous))
            phases.extend(rows)
            print(n, previous['bias'], previous['rate'], flush=True)
        data['close'] = max(previous['bias_relative'], previous['rate_relative']) < .01
        return data, phases


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    path = parser.parse_args().output
    if path.exists():
        raise FileExistsError(path)
    data, phases = generate()
    path.mkdir()
    with (path/'phases.csv').open('x', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(COLUMNS)
        writer.writerows(phases)
    (path/'controls.json').write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
