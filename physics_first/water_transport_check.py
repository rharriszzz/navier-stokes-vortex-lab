"""R326. Measure the pressure rate added by centered volume transport."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path

import CoolProp.CoolProp as CP
import numpy as np

from . import water_averages as avg, water_averages_check as prior
from . import water_transport as op
from .water_averages_check import DIGITS, PRESSURE_FLOOR, RATE_FLOOR, ROOT, gap
from .water_isobar import AMBIENT, Helmholtz, liquid_point

INPUTS = {
    'r326/PLAN.md': '4f242ddd5c5079c623fd424ce32aed786d3ceaa7cfadfcb11774c520559ed8df',
    'r325/controls.json': '50dda9a05a95fb4b06d3c3da22fe15d44f808a97387e3a0afbe6bb544fea8ce7',
    'r325/phases.csv': 'f4280fa6cbc6846a1c82bfe2d8320994b20d039b63b1a716365eea2c5e75bc75',
    '../../physics_first/water_averages.py': '2811c1d43708329ac5bb4a22d6b24db31b2bbcdf2e36895d15b88896455d2a58',
    '../../physics_first/water_averages_check.py': '404528b3a97f56b7dc0b80df8ab11f496a52251100a1bdc5644cdd510290e577',
}
BALANCE = 1.e-18
SHIFT = 65536


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')


def read_reference(path):
    """Keep the full decimal inputs. The point-state rate never enters."""
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    keys = [(int(r['n']), int(r['phase'])) for r in rows]
    if keys != [(n, k) for n in avg.GRIDS for k in range(n)]:
        raise ValueError('R325 phase order')
    return {n: {name: np.array([D(r[name]) for r in rows if int(r['n']) == n])
                for name in ('rho', 'I', 'rho_rate', 'I_rate', 'T_recovered',
                             'bias', 'rate', 'leading_rate')} for n in avg.GRIDS}


def audit_faces(square):
    """Deposit both faces via R325 and independently difference neighbors."""
    checks = prior.audit(square)
    a = square.mean
    n = len(a)
    rates = np.array(square.rates())
    for m, (speed, rate) in enumerate(zip(avg.SPEEDS, rates), 1):
        direct = np.array([speed*(a[(k-m) % n]-a[(k+m) % n])*n/(2*avg.LENGTH)
                           for k in range(n)])
        checks[f'direct_{m}'] = gap(rate, direct, BALANCE)
    shifted = op.centered(op.shift_energy(a, SHIFT))
    checks['datum'] = gap(np.array(shifted.rates()), op.shift_energy(rates, SHIFT), BALANCE)
    return checks


def manufactured():
    """Analytic response of p = p₀ + J − (3R+5+cR²) to two harmonics."""
    n = 64
    one, two = (avg.box_factor(D(m)/n) for m in (1, 2))
    sin2 = np.array([avg.sine(D(2*k)/n) for k in range(n)])
    errors = {}
    for name, amplitude, c in (('uniform', 0, -2), ('affine', 1, 0), ('curved', 1, -2)):
        def state(x):
            r = 4+amplitude*x
            return r, 3*r+5+c*r*r
        a = avg.integrate(n, state)
        b = op.centered(a.mean)
        audit_faces(b)
        r, energy = a.mean.T
        # p_e = R, p_r|e = J/R − G'(R).
        p = op.budget(a.mean, np.array(a.rates()), np.array(b.rates()),
                      energy/r-3-2*c*r, r)
        for m, (suffix, speed) in enumerate(zip(('_x', '_y'), avg.SPEEDS), 1):
            scale = c*amplitude**2*speed*n/avg.LENGTH*sin2
            exact = scale*(two-one**2)*2*avg.PI*m/n
            numerical = scale*(two*avg.sine(D(2*m)/n)/2-one**2*avg.sine(D(m)/n))
            errors[name+suffix] = max(gap(p[key+suffix], field, 1.e-12) for key, field in
                [('reference', exact), ('centered', numerical), ('transport', numerical-exact)])
    return errors


def harmonic_checks(means, exact, modes):
    estimated, rates = avg.harmonic_means(modes, len(means))
    checks = {}
    for i, key in enumerate(('rho', 'I')):
        checks[key] = gap(means[:, i], estimated[:, i], (1.e-12, 1.e-6)[i])
        for name, a, b in (('x', exact[0], rates[0]), ('y', exact[1], rates[1]),
                           ('sum', sum(exact), sum(rates))):
            checks[f'{key}_{name}'] = gap(a[:, i], b[:, i], (1.e-11, 1.e-5)[i])
    return checks


def center_terms(eos, half, modes):
    """Cross-check the isobar chain rule against third Fourier derivatives."""
    with (ROOT/'r320/isobar.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    n = 2*(len(half)-1)
    trig = [avg.sine(D(k)/n) for k in range(n)]
    terms, spectral = [], []
    for k, (state, row) in enumerate(zip(half, rows, strict=True)):
        terms.append(op.third_pressure(eos, D(k)/n, state[0]))
        rates = sum(m**3*trig[m*k % n]*a for m, a in enumerate(modes))
        spectral.append(avg.pressure_rate(state, rates, D(row['pr']), D(row['pe'])))
    return np.array([terms, spectral])


def reflection(means, temperatures, biases, exact, numerical):
    """Compare opposite phases before folding even states for inversion."""
    n = len(means)
    mirror = (-np.arange(n)) % n
    checks = dict(symmetry=gap(means, means[mirror], BALANCE),
                  temperature_symmetry=gap(temperatures, temperatures[mirror], BALANCE),
                  bias_symmetry=gap(biases, biases[mirror], BALANCE))
    for key, rates in (('exact', exact), ('centered', numerical)):
        checks[key+'_reflection'] = gap(rates, -rates[:, mirror], BALANCE)
    return np.minimum(np.arange(n), mirror), checks


def derivatives(eos, flash, datum, means, temperatures, biases, exact, numerical):
    """Recheck each distinct mean, then perturb it in rate directions."""
    n = len(means)
    indices, checks = reflection(means, temperatures, biases, exact, numerical)
    jets, records = [], []
    step = D('1e-10')
    for k in range(n//2+1):
        mean, t = means[k], temperatures[k]
        bias, temp, residual = avg.invert(eos, mean, datum, t)
        pr, pe, _ = avg.jet(eos, mean[0], temp)
        jets.append((pr, pe))
        total = numerical[:, k].sum(axis=0)
        value = avg.pressure_rate(mean, total, pr, pe)
        audit = prior.check_flash(flash, mean, total, datum, bias, temp, pr, pe, value)
        audit.update(energy_residual=float(residual), temperature=gap(temp, t, 1.e-7),
                     bias=gap(bias, biases[k], PRESSURE_FLOOR))
        dx, dy = numerical[:, k]-exact[:, k]
        for name, rates in (('centered', total), ('transport_x', dx), ('transport_y', dy),
                            ('transport', dx+dy)):
            plus = avg.invert(eos, mean+step*rates, datum, t)[0]
            minus = avg.invert(eos, mean-step*rates, datum, t)[0]
            audit['secant_'+name] = gap(avg.pressure_rate(mean, rates, pr, pe),
                                        (plus-minus)/(2*step), RATE_FLOOR)
        records.append(audit)
    checks.update({key: max(row[key] for row in records) for key in records[0]})
    return np.array(jets)[indices].T, checks


def audit_budget(square, exact, jets, fields, saved_rate):
    """Test identities on signed fields before any binary64 reduction."""
    checks = dict(reference=gap(fields['reference'], saved_rate, RATE_FLOOR),
                  scalar_split=gap(fields['transport'], fields['density']+fields['energy'], BALANCE))
    for suffix in ('', '_x', '_y'):
        checks['closure'+suffix] = gap(fields['centered'+suffix],
            fields['reference'+suffix]+fields['transport'+suffix], BALANCE)
    moved = op.shift_energy(square.mean, SHIFT)
    shifted = op.budget(moved, op.shift_energy(exact, SHIFT),
                        np.array(op.centered(moved).rates()), *jets)
    reverse = square.rates(tuple(-w for w in avg.SPEEDS))
    back = op.budget(square.mean, -exact, np.array(reverse), *jets)
    for key in ('reference', 'centered', 'transport'):
        checks['directions_'+key] = gap(fields[key], fields[key+'_x']+fields[key+'_y'], BALANCE)
        for suffix in ('', '_x', '_y'):
            name = key+suffix
            checks['datum_'+name] = gap(fields[name], shifted[name], BALANCE)
            checks['reverse_'+name] = gap(fields[name], -back[name], BALANCE)
    return checks


def alignment(a, b):
    resolved = (abs(a) > RATE_FLOOR) & (abs(b) > RATE_FLOOR)
    return dict(same=int(sum(resolved & (a*b > 0))),
                opposite=np.flatnonzero(resolved & (a*b < 0)).tolist(),
                unresolved=np.flatnonzero(~resolved).tolist())


def describe(fields, previous):
    values = {key: row.astype(float) for key, row in fields.items()}
    if not all(np.isfinite(row).all() for row in values.values()):
        raise ValueError('nonfinite pressure rate')
    stats = {key: prior.summary(row, RATE_FLOOR, previous.get(key))
             for key, row in values.items()}
    ref, diff, total = (values[k] for k in ('reference', 'transport', 'centered'))
    cross = float(2*np.mean(ref*diff))
    mean_square = float(np.mean(total**2))
    gap(mean_square, float(np.mean(ref**2)+np.mean(diff**2)+cross), 1.e-12*mean_square)
    # Project the two contributions on the total. The shares add to one
    # even when the two fields are not proportional or reinforce unevenly.
    shares = {k: float(np.mean(values[k]*total)/mean_square) for k in ('reference', 'transport')}
    relative = {k: stats[k+'_gap']['rms']/stats[k]['rms']
                for k in ('reference', 'transport_x', 'transport_y', 'transport', 'centered')}
    signs = dict(reference_transport=alignment(ref, diff),
                 reference_centered=alignment(ref, total),
                 directions=alignment(values['transport_x'], values['transport_y']),
                 measured_leading=alignment(diff, values['leading_transport']))
    return dict(stats=stats, relative=relative, signs=signs, twice_mean_product=cross,
                centered_mean_square=mean_square, projected_shares=shares)


def measure(eos, flash, datum, ref, modes, terms, previous):
    means = np.column_stack((ref['rho'], ref['I']))
    n = len(means)
    # u = 2v. Both exact face differences in R325 give half the total.
    half_rate = np.column_stack((ref['rho_rate'], ref['I_rate']))/2
    exact = np.array([half_rate, half_rate])
    square = op.centered(means)
    numerical = np.array(square.rates())
    checks = dict(balances=audit_faces(square), harmonic=harmonic_checks(means, exact, modes))
    jets, checks['derivatives'] = derivatives(eos, flash, datum, means, ref['T_recovered'],
                                               ref['bias'], exact, numerical)
    fields = op.budget(means, exact, numerical, *jets)
    checks['pressure'] = audit_budget(square, exact, jets, fields, ref['rate'])

    k = np.arange(n)
    indices = np.minimum(k, n-k)*(256//n)
    signed = terms[:, indices]*np.where(k <= n//2, 1, -1)
    lead, spectral = (op.leading(row, ref['leading_rate']) for row in signed)
    checks['third_derivative'] = {key: gap(lead[key], spectral[key], RATE_FLOOR)
                                  for key in ('transport_x', 'transport_y', 'transport')}
    for key, value in lead.items():
        fields['leading_'+key] = value
        fields[key+'_gap'] = fields[key]-value
    analysis = describe(fields, previous)
    fields['p_R'], fields['p_J'] = op.sensitivities(means, *jets)
    for suffix, pair in zip(('_x', '_y'), numerical):
        fields['rho_rate'+suffix], fields['I_rate'+suffix] = pair.T
    rows = [dict(n=n, phase=i, **{key: row[i] for key, row in fields.items()}) for i in range(n)]
    return dict(n=n, checks=checks, **analysis), rows


def generate():
    inputs()
    with localcontext() as ctx:
        ctx.prec = DIGITS
        data = dict(digits=DIGITS, manufactured=manufactured(), grids=[])
        eos = Helmholtz()
        flash = CP.AbstractState('HEOS', 'Water')
        _, datum, _ = liquid_point(eos, AMBIENT)
        data['uniform'] = prior.uniform(eos, flash, datum)
        liquid = avg.liquid(eos, AMBIENT, datum)
        uniform = op.centered(np.array([liquid]*8))
        data['uniform']['centered'] = gap(np.array(uniform.rates()), 0, BALANCE)
        half = prior.saved_table()
        modes = avg.spectrum(half)
        terms = center_terms(eos, half, modes)
        phases, previous = [], {}
        for n, ref in read_reference(ROOT/'r325/phases.csv').items():
            grid, rows = measure(eos, flash, datum, ref, modes, terms, previous)
            previous = grid['stats']
            data['grids'].append(grid)
            phases.extend(rows)
            print(n, previous['transport'], previous['centered'], flush=True)
        data['close'] = all(data['grids'][-1]['relative'][key] < .01
                            for key in ('transport_x', 'transport_y', 'transport', 'centered'))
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
        writer = csv.DictWriter(stream, fieldnames=phases[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(phases)
    (path/'controls.json').write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
