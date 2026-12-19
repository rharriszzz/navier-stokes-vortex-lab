"""R328. Check initial force and circulation from R325 pressure on R294 faces."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from math import log2, hypot
from pathlib import Path

import numpy as np

from . import liquid_imex_2d as staggered
from . import water_averages as avg, water_averages_check as reference
from . import water_energy_check as prior, water_force as op
from .water_averages_check import DIGITS, RATE_FLOOR, ROOT, gap
from .water_isobar import AMBIENT, PRESSURE, Helmholtz, liquid_point
from .water_transport_check import BALANCE, SHIFT, read_reference

INPUTS = {
    'r328/PLAN.md': 'dd288a010d116ffddc3fef65afc6dd62b01604d7cef7a8064a91754d1cc47023',
    'r327/phases.csv': '42c6a14faf4af335151dff1a253418fdc31f32cd36659c871d7a5fc558d350e7',
    'r327/controls.json': 'e40aa5948bb7d803d54d7921962c09cd93a8bc00af5f5527fb6a4b9c893555b5',
    '../../physics_first/water_energy.py': '6ae0aedc12926c98770b1ead9d51377a9d1e104bb743625fc1f70e7e2341d5a3',
    '../../physics_first/water_energy_check.py': '44eb9788862ee7729b6d1a7780c958f0b4575059a78a9e80d236a61ee56790f8',
    '../../physics_first/liquid_imex_2d.py': '7e2edca92490cb36682fac3c36de52ab3c644bb474fff4bca394ce2732222e9d',
}
FLOORS = dict(force_x=1.e-8, force_y=1.e-8, accel_x=1.e-11, accel_y=1.e-11,
              circulation=1.e-18, curl=1.e-11)


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')


def wide(values):
    """Convert Decimal through text to avoid rounding first to binary64."""
    return np.array([str(value) for value in values], dtype=np.longdouble)


def square(rho, bias, h, fields):
    """Apply the actual R294 operators to both axes of the full periodic grid."""
    if np.finfo(np.longdouble).nmant <= 52:
        raise ValueError('extended precision required')
    n = len(rho)
    j, i = np.indices((n, n))
    k = (i+2*j) % n
    r, p, dx = wide(rho)[k], wide(bias)[k], np.longdouble(str(h))
    arrays = {}
    for axis, label in ((-1, 'x'), (-2, 'y')):
        force = -staggered.gradient(p, axis, dx)
        density = staggered.forward_mean(r, axis)
        arrays['force_'+label] = force
        arrays['accel_'+label] = force/density
    x, y = arrays['accel_x'], arrays['accel_y']
    arrays['curl'] = staggered.gradient(y, -1, dx)-staggered.gradient(x, -2, dx)
    arrays['circulation'] = dx**2*arrays['curl']
    return {name: gap(array, wide(fields[name])[k], FLOORS[name])
            for name, array in arrays.items()}


def recentered_loop(rho, pressure):
    """Sum the four pressure jumps after subtracting one common reciprocal density.

    This independent edge sum uses the exact cancellation of the gradient.
    Writing each reciprocal difference as one fraction avoids cancellation.
    """
    n = len(rho)
    result = []
    for k in range(n):
        path = [k, (k+1) % n, (k+3) % n, (k+2) % n, k]
        value = D(0)
        for i, j in zip(path, path[1:]):
            total = rho[i]+rho[j]
            weight = (2*rho[k]-total)/(rho[k]*total)
            value += (pressure[i]-pressure[j])*weight
        result.append(value)
    return np.array(result)


def balances(rho, bias, fields):
    n = len(rho)
    h = avg.LENGTH/n
    checks = dict(force_loop=gap(fields['force_loop'], 0, BALANCE),
                  recentered=gap(recentered_loop(rho, bias), fields['circulation'], BALANCE),
                  periodic_loop=gap(sum(fields['circulation'])*n, 0, BALANCE))
    # There are n copies of every phase. Area times force density gives
    # force per depth. Contract with uniform initial velocity for work.
    power = np.full(n, D(0))
    for m, (axis, speed) in enumerate(zip(('x', 'y'), avg.SPEEDS), 1):
        force, accel = fields['force_'+axis], fields['accel_'+axis]
        checks['net_'+axis] = gap(n*h**2*sum(force), 0, BALANCE)
        power += speed*fields['rho_'+axis]*accel
        mirror = (-np.arange(n)-m) % n
        checks['reflection_'+axis] = gap(accel, -accel[mirror], BALANCE)
    checks['net_work'] = gap(n*h**2*sum(power), 0, BALANCE)
    # The two face work contributions for one cell use half of each
    # bounding force. With constant w this equals minus div(w mean(P)).
    shares = sum(w*(fields['force_'+a]+np.roll(fields['force_'+a], m))/2
                 for m, (a, w) in enumerate(zip(('x', 'y'), avg.SPEEDS), 1))
    flux = sum(w*(np.roll(bias, m)-np.roll(bias, -m))/(2*h)
               for m, w in enumerate(avg.SPEEDS, 1))
    checks['work_split'] = gap(shares, flux, BALANCE)
    checks['reflection_loop'] = gap(fields['circulation'],
                                    fields['circulation'][(-np.arange(n)-3) % n], BALANCE)
    shifted = op.measure(rho, PRESSURE+bias, h)
    with localcontext() as ctx:
        ctx.prec = 72
        repeat = op.measure(rho, bias, h)
        checks['digits72'] = max(gap(v, repeat[key], BALANCE) for key, v in fields.items())
    checks['offset'] = max(gap(v, shifted[key], BALANCE) for key, v in fields.items())
    return checks


def manufactured():
    """Analytic cases on positive faces and a loop of known orientation."""
    h = D('.125')
    r = np.array(list(map(D, (1, 2, 3, 4))))
    p = np.array(list(map(D, (0, 3, 0, 0))))
    checks = {}
    for label, rho, pressure in (('isobar', r, 0*p+PRESSURE), ('constant_density', 2+0*r, p),
                                 ('potential', r, r**2), ('signed', r, p)):
        fields = op.measure(rho, pressure, h)
        checks[label] = gap(fields['force_loop'], 0, BALANCE)
        checks[label+'_recentered'] = gap(fields['circulation'],
                                           recentered_loop(rho, pressure), BALANCE)
        if label != 'signed':
            checks[label+'_loop'] = gap(fields['circulation'], 0, BALANCE)
        else:
            # k=0 clockwise. The lower and right edges contribute -2 and +1.
            checks['clockwise'] = gap(fields['circulation'][0], -1, BALANCE)
            checks['area'] = gap(fields['curl'][0], -64, BALANCE)
        for m, axis in enumerate(('x', 'y'), 1):
            if label == 'potential':
                checks['potential_'+axis] = gap(fields['accel_'+axis],
                                                 2*(r-np.roll(r, -m))/h, BALANCE)
            if label == 'isobar':
                checks['isobar_'+axis] = gap(fields['accel_'+axis], 0, BALANCE)

    # r = 2 + cos(theta), b = cos(theta) gives (d/dtheta)(r'/r)^3.
    n = 64
    t = 2*avg.PI/n
    modes = np.array([[D(2), D(0)], [D(1), D(1)]])
    predicted = op.leading(op.phase_derivatives(modes, n))
    for m, axis in enumerate(('x', 'y'), 1):
        angles = [(D(k)+D(m)/2)/n for k in range(n)]
        expected = np.array([t**2*m*2*avg.PI/avg.LENGTH*avg.sine(z)/(2+avg.cosine(z))
                             for z in angles])
        checks['wave_'+axis] = gap(predicted['accel_'+axis], expected, 1.e-12)
    loops = []
    for k in range(n):
        z = (D(k)+D('1.5'))/n
        c, s = avg.cosine(z), avg.sine(z)
        loops.append(-3*t**6*s*s*(1+2*c)/(2*(2+c)**4))
    checks['wave_loop'] = gap(predicted['circulation'], np.array(loops), 1.e-12)
    return checks


def reinvert(eos, datum, ref, modes, fields):
    """Recover independent means by Fourier integrals and change energy datum."""
    n = len(ref['rho'])
    means, _ = avg.harmonic_means(modes, n)
    r, energy = means.T
    kinetic = r*sum(w*w for w in avg.SPEEDS)/2
    total = energy+kinetic+SHIFT*r
    internal = total-kinetic
    checks = dict(rho=gap(r, ref['rho'], 1.e-12), energy=gap(energy, ref['I'], 1.e-6),
                  kinetic=gap(internal-SHIFT*r, energy, BALANCE))
    states = [avg.invert(eos, (r[k], internal[k]), datum-SHIFT, ref['T_recovered'][k])
              for k in range(n//2+1)]
    half = np.array([row[0] for row in states])
    bias = np.concatenate((half, half[-2:0:-1]))
    checks['energy_residual'] = gap(max(row[2] for row in states), 0, BALANCE)
    checks['pressure'] = gap(bias, ref['bias'], 1.e-12)
    other = op.measure(r, bias, avg.LENGTH/n)
    for key, floor in FLOORS.items():
        checks[key] = gap(other[key], fields[key], floor)
    return checks


def coefficients(half):
    """Use the saved R325 leading bias, independently of recovered pressures."""
    with (ROOT/'r325/phases.csv').open() as stream:
        rows = [D(row['leading_bias']) for row in csv.DictReader(stream)
                if int(row['n']) == 256 and int(row['phase']) <= 128]
    b = np.array(rows)/(2*avg.PI/256)**2
    return avg.spectrum(np.column_stack((half[:, 0], b)))


def describe(fields, leading, previous):
    stats, relative, signs = {}, {}, {}
    for key, prediction in leading.items():
        floor = FLOORS[key]
        fields['leading_'+key] = prediction
        fields[key+'_gap'] = fields[key]-prediction
        for name in (key, 'leading_'+key, key+'_gap'):
            values = fields[name].astype(float)
            if not np.isfinite(values).all():
                raise ValueError(f'nonfinite {name}')
            stats[name] = reference.summary(values, floor, previous.get(name))
        rms = stats[key]['rms']
        relative[key] = stats[key+'_gap']['rms']/rms if rms > floor else None
        measured = fields[key]
        resolved = (abs(measured) > floor) & (abs(prediction) > floor)
        signs[key] = dict(same=int(sum(resolved & (measured*prediction > 0))),
                          opposite=int(sum(resolved & (measured*prediction < 0))),
                          unresolved=int(sum(~resolved)))
    for suffix in ('', '_gap'):
        key = 'accel'+suffix
        rms = hypot(stats['accel_x'+suffix]['rms'], stats['accel_y'+suffix]['rms'])
        old = previous.get(key, {}).get('rms', 0)
        order = log2(old/rms) if min(rms, old) > FLOORS['accel_x'] else None
        stats[key] = dict(rms=rms, order=order)
    return dict(stats=stats, relative=relative, measured_vs_leading=signs)


def measure(eos, datum, ref, modes, coeff, previous):
    rho, bias = ref['rho'], ref['bias']
    n = len(rho)
    h = avg.LENGTH/n
    fields = op.measure(rho, bias, h)
    checks = dict(balance=balances(rho, bias, fields), square=square(rho, bias, h, fields),
                  fourier=reinvert(eos, datum, ref, modes, fields))
    samples = op.phase_derivatives(coeff, n)
    omega = 2*avg.PI*(avg.SPEEDS[0]+2*avg.SPEEDS[1])/avg.LENGTH
    checks['center_derivative'] = gap(-omega*(2*avg.PI/n)**2*samples[::2, 1, 1],
                                      ref['leading_rate'], RATE_FLOOR)
    analysis = describe(fields, op.leading(samples), previous)
    rows = [dict(n=n, phase=k, **{key: v[k] for key, v in fields.items()}) for k in range(n)]
    return dict(n=n, checks=checks, **analysis), rows


def generate():
    inputs()
    with localcontext() as ctx:
        ctx.prec = DIGITS
        data = dict(digits=DIGITS, floors=FLOORS, manufactured=manufactured(), grids=[])
        eos = Helmholtz()
        r, datum, _ = liquid_point(eos, AMBIENT)
        bias = avg.invert(eos, (r, D(0)), datum, AMBIENT)[0]
        uniform = op.measure(np.full(8, r), np.full(8, bias), avg.LENGTH/8)
        data['uniform'] = max(gap(uniform[k], 0, BALANCE) for k in FLOORS)
        half = reference.saved_table()
        modes, coeff = avg.spectrum(half), coefficients(half)
        phases, previous = [], {}
        for n, ref in read_reference(ROOT/'r325/phases.csv').items():
            grid, rows = measure(eos, datum, ref, modes, coeff, previous)
            previous = grid['stats']
            data['grids'].append(grid)
            phases.extend(rows)
            print(n, previous['accel'], previous['curl'], grid['relative'], flush=True)
        data['close'] = {key: value is not None and value < .01
                         for key, value in data['grids'][-1]['relative'].items()}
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
