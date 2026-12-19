"""R329. Separate midpoint pressure error from averaging and numerical precision."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from math import hypot, log2
from pathlib import Path

import CoolProp.CoolProp as CP
import numpy as np

from . import water_averages as avg, water_force as force, water_force_check as prior
from . import water_midpoint as op
from .liquid_imex import Liquid, P0, T0
from .water_averages_check import DIGITS, PRESSURE_FLOOR, ROOT, gap, summary
from .water_isobar import AMBIENT, PRESSURE, Helmholtz, liquid_point
from .water_transport_check import BALANCE, SHIFT

INPUTS = {
    'r329/PLAN.md': '9deade398cc3c1f3862e4a547c4235adaeea362f64088959f54dbcc4eaba745e',
    'r328/phases.csv': '076286cd32a7963c55f9c63030d58f1b44fe2e76abf58b001788c68ab3bef338',
    'r328/controls.json': '59b1e652fbdb02011d2bc575e7048b5c755a7e167c1ade17ae72792cfd2ed83b',
    '../../physics_first/water_force.py': '2f915bfff19dc0b883e4ed9179797c8dadbe987bbf92e19e65c6a5f71a8a8bc4',
    '../../physics_first/water_force_check.py': 'abc1c1da6a25034fdf52180448e22ceb19f25e08b1c3b9142c56e2e6be75481a',
    '../../physics_first/liquid_imex.py': '8cbaf9b54d5f84da17d5f6b97c16dd8ab838e695ebf26b040178eaf6be3142e8',
    '../../physics_first/liquid_helmholtz_check.py': 'baf10a8fe52fd15ef2918e96e8bfce2191707abbd5512ba0b6fb95e4670797cd',
}
FLOORS = dict(pressure=PRESSURE_FLOOR, **prior.FLOORS)
STEP, FINE = D('1e-10'), D('1e-12')
RULE = np.polynomial.legendre.leggauss(8)


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')


def read_fields(path, names):
    """Read only instantaneous columns. Verify the join key before reflection."""
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    if [(int(r['n']), int(r['phase'])) for r in rows] != [
            (n, k) for n in avg.GRIDS for k in range(n)]:
        raise ValueError(f'unexpected phases in {path}')
    return {n: {key: np.array([D(r[key]) for r in rows if int(r['n']) == n])
                for key in names} for n in avg.GRIDS}


def decimal(values):
    """Represent the binary64 numbers themselves, without a text round-trip."""
    return np.array([D.from_float(float(v)) for v in values])


def liquid_derivatives(state, pair, r, value):
    state.update(pair, r, value)
    if (state.phase() != CP.iphase_liquid or not state.cvmass() > 0
            or not state.isothermal_compressibility() > 0):
        raise ValueError('invalid liquid branch')
    return (state.first_partial_deriv(CP.iP, CP.iDmass, CP.iUmass),
            state.first_partial_deriv(CP.iP, CP.iUmass, CP.iDmass))


def path_checks(state, water, dr, de, pressure, bias, temp, jac):
    """HEOS native (rho,e) differential on the R293 midpoint and the actual path."""
    a, b = float(dr), float(de)
    r = water.rho+a/2
    t = T0+(b-water.er*a)/(2*water.cv)
    pr, pe = liquid_derivatives(state, CP.DmassT_INPUTS, r, t)
    checks = dict(pr_e=gap(pr/float(jac.pr_e), 1, 1.e-8),
                  pe=gap(pe/float(jac.pe), 1, 1.e-8),
                  native_midpoint=gap(pr*a+pe*b, float(pressure), 1.e-5))
    # Each interior sample is a density-energy flash. Its temperature is free.
    integral = 0.
    for x, weight in zip(*RULE):
        z = (1+x)/2
        pr, pe = liquid_derivatives(state, CP.DmassUmass_INPUTS, water.rho+z*a, water.e+z*b)
        integral += weight*(pr*a+pe*b)/2
    liquid_derivatives(state, CP.DmassUmass_INPUTS, water.rho+a, water.e+b)
    checks.update(path=gap(integral, float(bias), .003),
                  endpoint=gap(state.p()-P0, float(bias), .003),
                  temperature=gap(state.T(), float(temp), 1.e-7))
    return checks


def analytic(eos, rho, temp, jac):
    """Compare the symmetric differences to independent Helmholtz series."""
    pr, pe, f = avg.jet(eos, rho, temp)
    expected = (pr, pe, f[1, 0]-temp*f[1, 1], -temp*f[0, 2])
    return max(gap(a/b, 1, 1.e-12)
               for a, b in zip((jac.pr_e, jac.pe, jac.er_t, jac.cv), expected))


def manufactured():
    """A linear energy makes the tangent midpoint temperature exact."""
    r0 = D(4)
    checks = {}
    ambient = op.Columns(D(7), D(11), D(2), D(4))
    for power in (2, 3):
        for dr, de in ((D(1), D(6)), (D(-1), D(-6)), (D('.5'), D(0))):
            dt = (de-2*dr)/4
            r, t = op.location(r0, ambient, dr, de)
            # The quadratic can have negative p_T. Use its exact Jacobian,
            # keeping the positive liquid derivative checks on water.
            slope = power*(r-r0+3*(t-AMBIENT))**(power-1)
            jac = op.Columns(7+slope, 11+3*slope, D(2), D(4))
            exact = 7*dr+11*dt+(dr+3*dt)**power
            error = -(dr+3*dt)**3/4 if power == 3 else D(0)
            checks[f'power{power}_{dr}'] = gap(jac.pressure(dr, de)-exact, error, BALANCE)
    return checks


def point_control(eos, water, r0, ambient):
    """Check R320 separately and construct the limiting pressure and density modes."""
    with (ROOT/'r320/isobar.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if [int(row['phase']) for row in rows] != list(range(129)):
        raise ValueError('R320 phase order')
    r, de, saved = np.array([[D(row[k]) for k in ('rho', 's', 'midpoint_Pa')]
                              for row in rows]).T
    dr = r-r0
    actual, _ = water.thermo(dr.astype(float), de.astype(float))
    point = np.array([op.evaluate(eos, r0, ambient, a, b, STEP).pressure(a, b)
                      for a, b in zip(dr, de)])
    if (D(rows[0]['T']), D(rows[-1]['T'])) != (AMBIENT+2, AMBIENT-2):
        raise ValueError('R320 endpoint temperatures')
    # Over a wavelength the pressure travels from hot to cold and back.
    span = abs(point[0]-point[-1])
    bound = 2*D(5).sqrt()*span/(D('998.7')*avg.LENGTH)
    results = dict(endpoint_span=float(span), limiting_accel_lower_bound=float(bound),
                   saved_gap=gap(decimal(actual), saved, 1.e-5),
                   decimal_gap=gap(point, saved, 1.e-5),
                   minimum=float(min(point)), maximum=float(max(point)))
    return avg.spectrum(np.column_stack((r, point))), results


def recover(eos, water, state, r0, e0, ambient, fine_ambient, ref):
    """Measure each distinct state once, including both temperature extrema."""
    rho, energy = ref['rho'], ref['I']
    n = len(rho)
    dr, de = op.increments(rho, energy, r0)
    checks = dict(kinetic=gap(de*rho, energy, BALANCE),
                  datum=gap(op.increments(rho, energy, r0, SHIFT)[1], de, BALANCE),
                  reference=gap(r0+dr, rho, BALANCE))
    for key, values in ref.items():
        checks['mirror_'+key] = gap(values, values[(-np.arange(n)) % n], BALANCE)

    a, b = dr.astype(float), de.astype(float)
    rounded_r, rounded_e = decimal(a), decimal(b)
    checks.update(dr=gap(rounded_r, dr, 1.e-15), de=gap(rounded_e, de, 1.e-11))
    actual = decimal(water.thermo(a, b)[0])
    # Round both absolute states and the same decimal reference, then subtract.
    ra = rho.astype(float)-float(r0)
    ea = (e0+de).astype(float)-float(e0)
    packed = decimal(water.thermo(ra, ea)[0])
    checks.update(packed_dr=gap(decimal(ra), dr, 2.e-13),
                  packed_de=gap(decimal(ea), de, 2.e-11))

    half = []
    for k in range(n//2+1):
        mid = op.evaluate(eos, r0, ambient, dr[k], de[k], STEP)
        estimate = mid.pressure(dr[k], de[k])
        ar, br = rounded_r[k], rounded_e[k]
        rounded = op.evaluate(eos, r0, ambient, ar, br, STEP).pressure(ar, br)
        with localcontext() as ctx:
            ctx.prec = 72
            fine = op.evaluate(eos, r0, fine_ambient, dr[k], de[k], FINE)
            repeat = fine.pressure(dr[k], de[k])

        bias, t, residual = avg.invert(eos, (rho[k], energy[k]), e0, ref['T_recovered'][k])
        audit = path_checks(state, water, dr[k], de[k], actual[k], bias, t, mid.jacobian)
        audit.update(inversion=gap(bias, ref['bias'][k], 1.e-12),
                     energy_residual=gap(residual, 0, BALANCE),
                     digits72=gap(repeat, estimate, 1.e-12),
                     contraction=gap(mid.jacobian.pr_e*dr[k]+mid.jacobian.pe*de[k],
                                     estimate, BALANCE))
        if k in (0, n//8, n//4, n//2):
            audit['series'] = analytic(eos, mid.rho, mid.temp, mid.jacobian)
        for key, value in audit.items():
            checks[key] = max(value, checks.get(key, 0.))
        half.append((estimate, rounded, repeat))

    midpoint, rounded, repeat = np.array(half+half[-2:0:-1]).T
    checks['converted'] = gap(rounded, midpoint, 1.e-8)
    checks['backend'] = gap(actual, rounded, 1.e-5)
    checks['implementation'] = gap(actual, midpoint, 1.e-5)
    checks['repacking'] = gap(packed, actual, 1.e-5)
    extra = dict(dr=dr, de=de, production=actual, conversion=rounded-midpoint,
                 backend=actual-rounded, repacking=packed-actual)
    return midpoint, repeat, extra, checks


def describe(fields, previous):
    stats = {}
    for key, values in fields.items():
        if key not in FLOORS:
            continue
        array = values.astype(float)
        if not np.isfinite(array).all():
            raise ValueError(f'nonfinite field {key}')
        stats[key] = summary(array, FLOORS[key], previous.get(key))
    for name in ('force', 'accel'):
        rms = hypot(stats[name+'_x']['rms'], stats[name+'_y']['rms'])
        old = previous.get(name, {}).get('rms', 0)
        order = log2(old/rms) if min(old, rms) > FLOORS[name+'_x'] else None
        stats[name] = dict(rms=rms, order=order)
    return stats


def mechanics(rho, full, midpoint, saved):
    """Apply exactly the same linear operator to each signed pressure field."""
    h = avg.LENGTH/len(rho)
    fields, checks, budget = {}, {}, {}
    for name, p in [('full', full), ('added', midpoint-full), ('midpoint', midpoint)]:
        values = force.measure(rho, p, h)
        checks[name] = dict(balance=prior.balances(rho, p, values),
                            square=prior.square(rho, p, h, values))
        if name == 'full':
            checks['r328'] = {k: gap(v, saved[k], BALANCE) for k, v in values.items()}
        fields[name] = {'pressure': p, **values}
    for key, floor in FLOORS.items():
        a, b, c = (fields[name][key] for name in ('full', 'added', 'midpoint'))
        result = op.budget(a, b, c, floor)
        result['addition'] = gap(a+b, c, BALANCE)
        gap(result['square_residual'], 0., BALANCE)
        budget[key] = result
    return fields, checks, budget


def sensitivity(rho, fields, repeat, extra):
    """Propagate each pressure difference at fixed face density."""
    h = avg.LENGTH/len(rho)
    estimate = fields['midpoint']
    checks = {}
    for name, delta in [('digits72', repeat-estimate['pressure']),
                        ('conversion', extra['conversion']), ('backend', extra['backend']),
                        ('implementation', extra['production']-estimate['pressure']),
                        ('repacking', extra['repacking'])]:
        change = force.measure(rho, delta, h)
        if name == 'digits72':
            checks[name] = {k: gap(change[k], 0, limit) for k, limit in prior.FLOORS.items()}
        else:
            checks[name] = {k: float(max(abs(change[k]))) for k in prior.FLOORS}
    for name in ('midpoint', 'added'):
        p = extra['production']
        if name == 'added':
            p = p-fields['full']['pressure']
        binary = dict(pressure=p, **force.measure(rho, p, h))
        checks[name+'_signs'] = {k: op.comparison(fields[name][k], binary[k], floor)
                                 for k, floor in FLOORS.items()}
        checks[name+'_rms'] = {k: v['rms'] for k, v in describe(binary, {}).items()}
    return checks


def analyze(ref, saved, midpoint, repeat, extra, modes, previous):
    rho = ref['rho']
    n = len(rho)
    fields, checks, budget = mechanics(rho, ref['bias'], midpoint, saved)
    checks['precision'] = sensitivity(rho, fields, repeat, extra)
    fields['limit'] = op.leading(modes, n)
    for name in ('added', 'midpoint'):
        fields[name+'_gap'] = {k: fields[name][k]-v for k, v in fields['limit'].items()}
    stats = {key: describe(f, previous.get(key, {})) for key, f in fields.items()}
    relative = {name: {k: v['rms']/stats[name][k]['rms']
                       for k, v in stats[name+'_gap'].items()}
                for name in ('added', 'midpoint')}

    columns = dict(extra)
    for name, group in fields.items():
        for key, v in group.items():
            if key in FLOORS or key == 'force_loop':
                columns[name+'_'+key] = v
    rows = [dict(n=n, phase=k, **{key: v[k] for key, v in columns.items()}) for k in range(n)]
    return dict(n=n, stats=stats, checks=checks, budget=budget, relative=relative), rows


def setup():
    if (P0, T0) != (float(PRESSURE), float(AMBIENT)):
        raise ValueError('unexpected reference')
    eos, water = Helmholtz(), Liquid()
    state = CP.AbstractState('HEOS', 'Water')
    r0, e0, residual = liquid_point(eos, AMBIENT)
    ambient = op.columns(eos, r0, AMBIENT, STEP)
    with localcontext() as ctx:
        ctx.prec = 72
        fine = op.columns(eos, r0, AMBIENT, FINE)
    control = dict(rho0=str(r0), e0=str(e0), pressure=gap(residual, 0, BALANCE),
                   rho_gap=gap(float(r0), water.rho, 1.e-8),
                   e_gap=gap(float(e0), water.e, 1.e-6),
                   series=analytic(eos, r0, AMBIENT, ambient),
                   pr_e=float(ambient.pr_e), pe=float(ambient.pe))
    return (eos, water, state, r0, e0, ambient, fine), control


def uniform(args):
    r = np.full(4, args[3])
    ref = dict(rho=r, I=0*r, T_recovered=np.full(4, AMBIENT), bias=0*r)
    mid, _, extra, checks = recover(*args, ref)
    checks['decimal'] = gap(mid, 0, BALANCE)
    checks['production'] = gap(extra['production'], 0, BALANCE)
    fields = force.measure(r, mid, avg.LENGTH/len(r))
    checks['mechanics'] = max(gap(fields[k], 0, BALANCE) for k in prior.FLOORS)
    return checks


def generate():
    inputs()
    with localcontext() as ctx:
        ctx.prec = DIGITS
        args, ambient = setup()
        data = dict(digits=DIGITS, floors=FLOORS, ambient=ambient, manufactured=manufactured(),
                    uniform=uniform(args), grids=[])
        modes, data['point'] = point_control(args[0], args[1], args[3], args[5])
        means = read_fields(ROOT/'r325/phases.csv', ('rho', 'I', 'T_recovered', 'bias'))
        saved = read_fields(ROOT/'r328/phases.csv', (*prior.FLOORS, 'rho_x', 'rho_y', 'force_loop'))
        phases, previous = [], {}
        for n, ref in means.items():
            mid, repeat, extra, checks = recover(*args, ref)
            grid, rows = analyze(ref, saved[n], mid, repeat, extra, modes, previous)
            grid['checks']['pressure'] = checks
            previous = grid['stats']
            data['grids'].append(grid)
            phases.extend(rows)
            print(n, {k: previous[k]['accel']['rms'] for k in previous}, flush=True)
        data['close'] = {key: data['grids'][-1]['relative']['added'][key] < .01
                         for key in ('accel', 'curl')}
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
