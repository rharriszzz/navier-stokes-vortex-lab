"""R327. Compare specific and volume energy transport with R325 boundary rates."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path

import CoolProp.CoolProp as CP
import numpy as np

from . import water_averages as avg, water_averages_check as reference
from . import water_energy as op
from . import water_transport as volume, water_transport_check as baseline
from .water_averages_check import DIGITS, RATE_FLOOR, ROOT, gap
from .water_isobar import AMBIENT, Helmholtz, liquid_point
from .water_transport_check import BALANCE, SHIFT

INPUTS = {
    'r327/PLAN.md': '15ad82433d2522aac2aea838d32fd69a797d6d80b63f70c2a4893f84c81cb5bd',
    'r326/phases.csv': '5fa8e166c69b97ced486681fcd8f34393283dae57582d729c65c39099678bc2b',
    'r326/controls.json': 'fa3055b29fd1ddafb66a06014378c9268158b4f907a583c44d330e971d140b50',
    '../../physics_first/water_transport.py': 'c8245b086c64c4360b410b6e71b58e46b5f6df6b636247e8a5d4b22077a56406',
    '../../physics_first/water_transport_check.py': '6efa81a2471c079ceaec7f79fecc560626a128e756148a6b1583e8f04740b98c',
}
FLOORS = dict(power=1.e-5, pressure=RATE_FLOOR, per_kg=1.e-8)
AXES = ('_x', '_y', '')


def inputs():
    baseline.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')


def read_baseline(path):
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    if [(int(r['n']), int(r['phase'])) for r in rows] != [
            (n, k) for n in avg.GRIDS for k in range(n)]:
        raise ValueError('R326 phase order')
    return {n: {name: np.array([D(r[name]) for r in rows if int(r['n']) == n])
                for name in rows[0] if name not in ('n', 'phase')} for n in avg.GRIDS}


def audit_faces(plain, carried):
    """Check the signed flux and both receipts without using face means."""
    checks = reference.audit(carried)
    r, energy = plain.mean.T
    s = energy/r
    n = len(r)
    h = avg.LENGTH/n
    for m, w in enumerate(avg.SPEEDS, 1):
        # Positive flux leaves k, enters k+m, including both vertical wraps.
        flux = np.array([-w*(r[(k+m) % n]-r[k])*(s[(k+m) % n]-s[k])/4
                         for k in range(n)])
        power = np.array([(flux[k-m]-flux[k])/h for k in range(n)])
        checks[f'mass_{m}'] = gap(plain[m][:, 0], carried[m][:, 0], BALANCE)
        checks[f'jump_{m}'] = gap(w*(carried[m][:, 1]-plain[m][:, 1]), flux, BALANCE)
        actual = (carried.rates()[m-1]-plain.rates()[m-1])[:, 1]
        checks[f'power_{m}'] = gap(actual, power, BALANCE)
    return checks


def audit_errors(square, exact, a, b, fields, build):
    """Change datum and reverse travel before assembling each budget."""
    checks = {}
    moved = build(volume.shift_energy(square.mean, SHIFT))
    rates = np.array(square.rates())
    shifted = np.array(moved.rates())
    checks['shift'] = gap(shifted, volume.shift_energy(rates, SHIFT), BALANCE)
    after = op.errors(moved.mean, volume.shift_energy(exact, SHIFT), shifted, a-SHIFT*b, b)
    for key in ('pressure', 'per_kg'):
        checks['shift_'+key] = gap(after[key], fields[key], BALANCE)
    checks['power'] = gap(after['power'], fields['power']+SHIFT*fields['mass'], BALANCE)
    back = square.rates(tuple(-w for w in avg.SPEEDS))
    reverse = op.errors(square.mean, -exact, np.array(back), a, b)
    checks['reversal'] = max(gap(reverse[k], -v, BALANCE) for k, v in fields.items())
    with localcontext() as ctx:
        ctx.prec = 72
        other = build(square.mean)
        checks['faces_72'] = gap(np.array(square[1:]), np.array(other[1:]), BALANCE)
        rates72 = np.array(other.rates())
        checks['rates_72'] = gap(rates, rates72, BALANCE)
        fields72 = op.errors(square.mean, exact, rates72, a, b)
        checks['fields_72'] = max(gap(fields72[k], v, BALANCE) for k, v in fields.items())
    return checks


def manufactured():
    """Closed form averages of r = 4 + d cos θ and I = 3r + b + c r²."""
    n = 64
    one, two = (avg.box_factor(D(m)/n) for m in (1, 2))
    cos1, cos2 = (np.array([avg.cosine(D(m*k)/n) for k in range(n)]) for m in (1, 2))
    results = {}
    for name, d, offset, c in (('uniform', 0, 5, -2), ('proportional', 1, 0, 0),
                               ('affine', 1, 5, 0), ('quadratic', 1, 5, -2)):
        def state(x):
            r = 4+d*x
            return r, 3*r+offset+c*r*r

        truth = avg.integrate(n, state)
        plain, carried = volume.centered(truth.mean), op.specific(truth.mean)
        audit_faces(plain, carried)
        r = 4+d*one*cos1
        var = d*d*((1+two*cos2)/2-(one*cos1)**2)
        # For p = p0 + J - G(R) the specific energy is
        # 3 + cR + (offset + c Var(r))/R. Difference it analytically.
        tail = (offset+c*var)/r
        exact = np.array(truth.rates())
        a = -3-2*c*r
        pv, ps = (op.errors(truth.mean, exact, np.array(z.rates()), a, D(1))['pressure']
                  for z in (plain, carried))
        for m, w in enumerate(avg.SPEEDS, 1):
            dr = np.roll(r, -m)-r
            jump = -w*dr*(c*dr+np.roll(tail, -m)-tail)/4
            expected = (np.roll(jump, m)-jump)*n/avg.LENGTH
            results[name+str(m)] = gap(ps[m-1]-pv[m-1], expected, 1.e-12)
        if name in ('uniform', 'proportional'):
            gap(ps, 0, 1.e-12)
        elif name == 'affine':
            gap(pv, 0, 1.e-12)
            if max(abs(ps.sum(axis=0))) <= D('1e-5'):
                raise ValueError('lost affine intercept signal')
    return results


def point_derivatives(half):
    """Use separate Fourier series for r, I and s at the R320 centers."""
    with (ROOT/'r320/isobar.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    n = 2*(len(half)-1)
    samples = np.column_stack((half, [D(row['s']) for row in rows]))
    modes = avg.spectrum(samples)
    sine = [avg.sine(D(k)/n) for k in range(n)]
    cosine = [avg.cosine(D(k)/n) for k in range(n)]
    values = []
    for k, ((r, _, s), row) in enumerate(zip(samples, rows, strict=True)):
        dr, di, ds = sum(-j*sine[j*k % n]*v for j, v in enumerate(modes))
        ddr, ddi, dds = sum(-j*j*cosine[j*k % n]*v for j, v in enumerate(modes))
        third = sum(j**3*sine[j*k % n]*v for j, v in enumerate(modes))
        # Independent quotient derivatives use only the r and I series.
        first = (di-s*dr)/r
        second = (ddi-s*ddr-2*dr*first)/r
        b = D(row['pe'])/r
        a = D(row['pr'])-s*b
        values.append((third[0], third[1], ddr*ds+dr*dds, ddr*first+dr*second, a, b))
    return np.array(values), modes[:, :2]


def predict(n, terms, saved):
    k = np.arange(n)
    rows = terms[np.minimum(k, n-k)*(256//n)]
    sign = np.where(k <= n//2, 1, -1)
    third = rows[:, :2]*sign[:, None]
    slope, other, a, b = rows[:, 2:].T
    lead = op.leading(n, third, slope*sign, a, b)
    control = op.leading(n, third, other*sign, a, b)
    checks = {}
    for key in ('change_power', 'change_pressure'):
        checks[key] = gap(lead[key], control[key], 1.e-5)
    for i, axis in enumerate(AXES[:2]):
        checks['volume'+axis] = gap(lead['volume_pressure'][i],
                                     saved['leading_transport'+axis], RATE_FLOOR)
    return lead, checks


def check_thermodynamics(eos, flash, datum, means, ref, saved, numerical, changes):
    """HEOS at each distinct state and a pure energy directional probe.

    At fixed R the change of rule alters only J dot. Probe this small
    difference directly to avoid subtracting two large projected rates.
    """
    a, b = saved['p_R'], saved['p_J']
    n = len(means)
    mirror = -np.arange(n) % n
    checks = dict(even=gap(means, means[mirror], BALANCE),
                  partials=gap(np.array([a, b]), np.array([a[mirror], b[mirror]]), BALANCE),
                  odd=gap(numerical, -numerical[:, mirror], BALANCE))
    records = []
    step = D('1e-10')
    for k in range(n//2+1):
        mean = means[k]
        r, energy = mean
        temp = ref['T_recovered'][k]
        rates = numerical[:, k].sum(axis=0)
        pr, pe = a[k]+b[k]*energy/r, b[k]*r
        projected = a[k]*rates[0]+b[k]*rates[1]
        audit = reference.check_flash(flash, mean, rates, datum, ref['bias'][k],
                                      temp, pr, pe, projected)
        offset = np.array([D(0), step*changes[k]])
        high = avg.invert(eos, mean+offset, datum, temp)[0]
        low = avg.invert(eos, mean-offset, datum, temp)[0]
        audit['secant'] = gap((high-low)/(2*step), b[k]*changes[k], RATE_FLOOR)
        records.append(audit)
    checks.update({key: max(row[key] for row in records) for key in records[0]})
    return checks


def directions(field):
    return field[0], field[1], field.sum(axis=0)


def check_baseline(saved, exact, numerical, v, s):
    """Validate both directions and close the budget against the saved rows."""
    a, b = saved['p_R'], saved['p_J']
    checks = {}
    for i, axis in enumerate(AXES[:2]):
        checks['mass'+axis] = gap(numerical[i, :, 0], saved['rho_rate'+axis], BALANCE)
        checks['power'+axis] = gap(numerical[i, :, 1], saved['I_rate'+axis], BALANCE)
    for axis, truth, actual, error in zip(AXES, directions(exact), directions(numerical),
                                          directions(v['pressure'])):
        checks['exact'+axis] = gap(a*truth[:, 0]+b*truth[:, 1], saved['reference'+axis], BALANCE)
        checks['volume'+axis] = gap(a*actual[:, 0]+b*actual[:, 1], saved['centered'+axis], BALANCE)
        checks['added'+axis] = gap(error, saved['transport'+axis], BALANCE)
    for key in ('density', 'energy'):
        checks[key] = gap(v[key+'_term'].sum(axis=0), saved[key], BALANCE)
    checks['mass_error'] = gap(v['mass'], s['mass'], BALANCE)
    checks['rule_change'] = gap(s['pressure']-v['pressure'], b*(s['power']-v['power']), BALANCE)
    return checks


def comparison(left, right, floor):
    """Compare signed samples, counting ties and unresolvable signs separately."""
    delta = abs(right)-abs(left)
    both = (abs(left) > floor) & (abs(right) > floor)
    return dict(smaller=int(sum(delta < -floor)), larger=int(sum(delta > floor)),
                tied=int(sum(abs(delta) <= floor)), same=int(sum(both & (left*right > 0))),
                opposite=int(sum(both & (left*right < 0))), unresolved=int(sum(~both)))


def describe(fields, previous):
    stats, relative, signs = {}, {}, {}
    for name, field in fields.items():
        values = field.astype(float)
        if not np.isfinite(values).all():
            raise ValueError(f'nonfinite {name}')
        floor = FLOORS['per_kg'] if 'per_kg' in name else RATE_FLOOR
        stats[name] = reference.summary(values, floor, previous.get(name))
    for name in fields:
        if name.startswith('leading_'):
            key = name.removeprefix('leading_')
            relative[key] = stats[key+'_gap']['rms']/stats[key]['rms']
            signs[key] = comparison(fields[key], fields[name], RATE_FLOOR)
    comparisons = {}
    for key, floor in FLOORS.items():
        v, s = 'volume_'+key, 'specific_'+key
        comparisons[key] = comparison(fields[v], fields[s], floor)
        comparisons[key]['fractional_change'] = stats[s]['rms']/stats[v]['rms']-1
        comparisons[key]['change_vs_volume'] = comparison(fields[v], fields['change_'+key], floor)
    better = {key: abs(fields['volume_'+key])-abs(fields['specific_'+key])
              for key in FLOORS}
    for key in ('power', 'per_kg'):
        # A pressure improvement at the expense of local transport accuracy.
        trade = (better['pressure'] > RATE_FLOOR) & (better[key] < -FLOORS[key])
        comparisons[key]['worse_with_better_pressure'] = np.flatnonzero(trade).tolist()
    return dict(stats=stats, relative=relative, measured_vs_leading=signs, comparisons=comparisons)


def measure(eos, flash, datum, ref, saved, terms, modes, previous):
    means = np.column_stack((ref['rho'], ref['I']))
    n = len(means)
    half = np.column_stack((ref['rho_rate'], ref['I_rate']))/2
    exact = np.array([half, half])
    a, b = saved['p_R'], saved['p_J']
    plain, carried = volume.centered(means), op.specific(means)
    checks = dict(volume_faces=baseline.audit_faces(plain), specific_faces=audit_faces(plain, carried),
                  harmonic=baseline.harmonic_checks(means, exact, modes))
    vr, sr = np.array(plain.rates()), np.array(carried.rates())
    v, s = (op.errors(means, exact, rates, a, b) for rates in (vr, sr))
    checks['volume'] = audit_errors(plain, exact, a, b, v, volume.centered)
    checks['specific'] = audit_errors(carried, exact, a, b, s, op.specific)
    checks['baseline'] = check_baseline(saved, exact, vr, v, s)
    checks['derivatives'] = check_thermodynamics(eos, flash, datum, means, ref, saved, sr,
                                                (sr-vr)[:, :, 1].sum(axis=0))
    lead, checks['predictions'] = predict(n, terms, saved)

    fields = {}
    for key in FLOORS:
        for rule, rates in (('volume', v[key]), ('specific', s[key]), ('change', s[key]-v[key])):
            name = rule+'_'+key
            for axis, field in zip(AXES, directions(rates)):
                fields[name+axis] = field
            if name in lead:
                for axis, prediction in zip(AXES, directions(lead[name])):
                    fields['leading_'+name+axis] = prediction
                    fields[name+axis+'_gap'] = fields[name+axis]-prediction
    for key, values in (('density_term', v['density_term']), ('volume_energy_term', v['energy_term']),
                        ('specific_energy_term', s['energy_term'])):
        fields[key] = values.sum(axis=0)
    effects = op.cancellation(fields['density_term'], fields['volume_energy_term'],
                              fields['specific_energy_term'])
    checks['mean_square'] = gap(effects['energy']+effects['cross'], effects['total'], BALANCE)
    analysis = describe(fields, previous)
    for m, w in enumerate(avg.SPEEDS, 1):
        axis = AXES[m-1]
        fields['flux_change'+axis] = w*(carried[m][:, 1]-plain[m][:, 1])
        fields['mass_error'+axis] = v['mass'][m-1]
        fields['specific_rate'+axis] = sr[m-1, :, 1]
    rows = [dict(n=n, phase=i, **{key: row[i] for key, row in fields.items()}) for i in range(n)]
    return dict(n=n, checks=checks, pressure_ms={k: float(x) for k, x in effects.items()},
                **analysis), rows


def generate():
    inputs()
    with localcontext() as ctx:
        ctx.prec = DIGITS
        data = dict(digits=DIGITS, floors=FLOORS, manufactured=manufactured(), grids=[])
        eos = Helmholtz()
        flash = CP.AbstractState('HEOS', 'Water')
        _, datum, _ = liquid_point(eos, AMBIENT)
        uniform = np.array([avg.liquid(eos, AMBIENT, datum)]*8)
        data['uniform'] = gap(np.array(op.specific(uniform).rates()), 0, BALANCE)
        terms, modes = point_derivatives(reference.saved_table())
        saved = read_baseline(ROOT/'r326/phases.csv')
        phases, previous = [], {}
        for n, ref in baseline.read_reference(ROOT/'r325/phases.csv').items():
            grid, rows = measure(eos, flash, datum, ref, saved[n], terms, modes, previous)
            previous = grid['stats']
            data['grids'].append(grid)
            phases.extend(rows)
            print(n, grid['comparisons'], grid['pressure_ms'], flush=True)
        data['close'] = max(data['grids'][-1]['relative'].values()) < .01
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
