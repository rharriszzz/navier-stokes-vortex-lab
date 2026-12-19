"""R330. Diagnose only the failed R329 pressure comparison at n = 128."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from . import water_midpoint as mid, water_midpoint_check as prior
from . import water_repacking as op
from .water_averages_check import DIGITS, ROOT, gap
from .water_transport_check import BALANCE, SHIFT

N = 128
LIMIT = 1.e-5
ARCHIVED = 1.2390082702040672e-05
INPUTS = {
    'r330/PLAN.md': '300c5b53d4c22b7c853eb59dd027b9a47e715b975dfdeb012771cc77bca15b52',
    'r329/REPLAY.md': '81ff78a50bb49340f4b013efd6f768607df01e34c2c9136f4e6cc7e76b46184e',
    'r329/preflight.txt': '5ba64127b931398bc58dabb6ed96819af6907b6b5544480801c9c9b21ece517d',
    'r329/failure.txt': '6c08b3a2dd861493a1d7601b2e97fe70ee84eec3810e4854fbf15526539ba022',
    'r329/resources.txt': '24f5475363b0faa1c06c26d8e92ba1807810d721ba2ee2eab50ccb9dcc04950a',
    '../../physics_first/water_midpoint.py': '3a15dc8e2dc688e41f5e3f6e6971f39ea065847078f08c1c1e76859ed1555c62',
    '../../physics_first/water_midpoint_check.py': 'fbecf9e1c9f6fe2c674e257ad8c80621a33b0e6da137eaddffc567ce6c34abbc',
    '../../tests/test_water_midpoint.py': 'ab34a8ddfb6c8cca0f4b95140cdc3c1c69d2d63c21714ba4773a7b630bdbe95a',
}


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')


def means():
    with (ROOT/'r325/phases.csv').open() as stream:
        rows = [r for r in csv.DictReader(stream) if int(r['n']) == N]
    if [int(r['phase']) for r in rows] != list(range(N)):
        raise ValueError('unexpected R325 phases')
    return {key: np.array([D(r[key]) for r in rows])
            for key in ('rho', 'I', 'T_recovered', 'bias')}


def routes(ref, r0, e0):
    rho, energy = ref['rho'], ref['I']
    dr, de = mid.increments(rho, energy, r0)
    checks = dict(kinetic=gap(de*rho, energy, BALANCE),
                  datum=gap(mid.increments(rho, energy, r0, SHIFT)[1], de, BALANCE),
                  reference=gap(r0+dr, rho, BALANCE))
    for name, values in ref.items():
        checks['mirror_'+name] = gap(values, values[(-np.arange(N)) % N], BALANCE)
    direct = dr.astype(float), de.astype(float)
    packed = rho.astype(float)-float(r0), (e0+de).astype(float)-float(e0)
    for name, pair, limits in [('direct', direct, (1.e-15, 1.e-11)),
                               ('packed', packed, (2.e-13, 2.e-11))]:
        for key, raw, binary, limit in zip(('dr', 'de'), (dr, de), pair, limits):
            checks[name+'_'+key] = gap(prior.decimal(binary), raw, limit)
            op.identical(binary, binary[(-np.arange(N)) % N])
    return (dr, de), direct, packed, checks


def failures(delta):
    errors = np.array([float(abs(v)) for v in delta])
    if len(errors) != N or not np.isfinite(errors).all() or max(errors) != ARCHIVED:
        raise ValueError('missing or changed R329 failure')
    return np.flatnonzero(errors >= LIMIT).tolist()


def accumulate(checks, **values):
    for key, value in values.items():
        checks[key] = max(checks.get(key, 0.), value)


def decimal_columns(args, x, checks, series, location=None):
    """Independently difference p and e, both at the tangent and at HEOS inputs."""
    eos, _, _, r0, _, ambient, fine = args

    def evaluate(reference, step):
        r, t = location if location is not None else mid.location(r0, reference, *x)
        return mid.Midpoint(r, t, mid.columns(eos, r, t, step))

    value = evaluate(ambient, prior.STEP)
    jac = value.jacobian
    p = value.pressure(*x)
    with localcontext() as ctx:
        ctx.prec = 72
        repeat = evaluate(fine, prior.FINE).pressure(*x)
    accumulate(checks, digits72=gap(repeat, p, 1.e-12),
               contraction=gap(jac.pr_e*x[0]+jac.pe*x[1], p, BALANCE))
    if series:
        accumulate(checks, series=prior.analytic(eos, value.rho, value.temp, jac))
    return jac


def reading(args, trace, bias, t, checks, series):
    _, water, state, *_ = args
    x = trace.x
    c = decimal_columns(args, x, checks, series)
    location = (D.from_float(trace.rho_mid), D.from_float(trace.temp_mid))
    g = decimal_columns(args, x, checks, series, location)
    p = D.from_float(trace.pressure)
    accumulate(checks, **prior.path_checks(state, water, *x, p, bias, t, c),
               located_pr_e=gap(D.from_float(trace.native_pr_e)/g.pr_e, 1, 1.e-8),
               located_pe=gap(D.from_float(trace.native_pe)/g.pe, 1, 1.e-8))
    return op.Reading(trace, c, g)


def inspect_phase(k, args, ref, raw, traces, affected, delta, checks):
    eos, _, _, _, e0, *_ = args
    bias, temp, residual = prior.avg.invert(
        eos, (ref['rho'][k], ref['I'][k]), e0, ref['T_recovered'][k])
    series = k in (0, N//8, N//4, N//2) or affected
    x = raw[0][k], raw[1][k]
    original = decimal_columns(args, x, checks, series).pressure(*x)
    a, b = traces
    d, p = (reading(args, tr, bias, temp, checks, series) for tr in traces)
    direct, packed = d.levels(), p.levels()
    parts = op.budget(d, p)
    columns = op.substitutions(a, b)
    native = D.from_float(b.native)-D.from_float(a.native)
    accumulate(checks, inversion=gap(bias, ref['bias'][k], 1.e-12),
               energy_residual=gap(residual, 0, BALANCE),
               converted=gap(direct['decimal'], original, 1.e-8),
               backend=gap(D.from_float(a.pressure), direct['decimal'], LIMIT),
               implementation=gap(D.from_float(a.pressure), original, LIMIT),
               native_change=gap(native, delta, 1.e-8),
               budget=gap(sum(parts.values()), delta, BALANCE),
               substitutions=gap(sum(columns.values()), delta, BALANCE))
    # The repacked reading against its own exact input is an additional observable.
    row = dict(unrounded=original, direct_decimal=direct['decimal'],
               packed_decimal=packed['decimal'], native_change=native,
               direct_error=D.from_float(a.pressure)-direct['decimal'],
               packed_error=D.from_float(b.pressure)-packed['decimal'],
               **parts, **{'swap_'+key: v for key, v in columns.items()})
    return {key: float(value) for key, value in row.items()}


def exchanges(a, b):
    """Change each input alone. The two routes to the same final pair must close."""
    only_r = op.trace(b.dr, a.de)
    only_e = op.trace(a.dr, b.de)
    for other in (only_r, only_e):
        gap(other.native, other.pressure, LIMIT)
    # Walk each side of the input rectangle with a fresh production state.
    for order in ((a, only_r, b, only_e), (a, only_e, b, only_r)):
        water = prior.Liquid()
        pressure, temp = water.thermo(np.array([tr.dr for tr in order]),
                                      np.array([tr.de for tr in order]))
        op.identical(pressure, [tr.pressure for tr in order])
        op.identical(temp, [tr.dtemp for tr in order])
    return dict(density_only=only_r._asdict(), energy_only=only_e._asdict())


def generate(path):
    inputs()
    args, ambient = prior.setup()
    _, water, _, r0, e0, *_ = args
    ref = means()
    raw, direct, packed, checks = routes(ref, r0, e0)
    first, second = op.batches(water, direct, packed)
    delta = prior.decimal(second[0])-prior.decimal(first[0])
    print('Max |packed - direct| (Pa)', float(max(abs(delta))), flush=True)
    bad = failures(delta)
    print('Violations', [(k, float(delta[k])) for k in bad], flush=True)
    control = dict(n=N, digits=DIGITS, ambient=ambient,
                   heos=dict(rho=water.rho, e=water.e, er=water.er, cv=water.cv),
                   limit_Pa=LIMIT, maximum_Pa=ARCHIVED, violations=bad, checks=checks,
                   exchanges={})
    half, rows = [], []
    for k in range(N):
        a, b = (op.trace(pair[0][k], pair[1][k]) for pair in (direct, packed))
        for tr, batch in zip((a, b), (first, second)):
            op.identical((tr.pressure, tr.dtemp), (batch[0][k], batch[1][k]))
        if k <= N//2:
            half.append(inspect_phase(k, args, ref, raw, (a, b), k in bad, delta[k], checks))
        else:
            op.identical(a+b, rows[N-k][0]+rows[N-k][1])
        if k in bad:
            control['exchanges'][k] = exchanges(a, b)
        rows.append((a, b))
    # Save every phase, reusing the decimal audit only after confirming reflection.
    path.mkdir()
    with (path/'phases.csv').open('x', newline='') as stream:
        for k, (a, b) in enumerate(rows):
            row = dict(phase=k, change=float(delta[k]), failed=int(k in bad))
            for name, tr in [('direct', a), ('packed', b)]:
                row.update({name+'_'+key: v for key, v in tr._asdict().items()})
            row.update(half[min(k, N-k)])
            if k == 0:
                writer = csv.DictWriter(stream, fieldnames=list(row), lineterminator='\n')
                writer.writeheader()
            writer.writerow(row)
    (path/'controls.json').write_text(json.dumps(control, indent=2, allow_nan=False)+'\n')
    print('Checked', len(half), 'distinct means and', len(rows), 'signed phases')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    target = parser.parse_args().output
    if target.exists():
        raise FileExistsError(target)
    with localcontext() as context:
        context.prec = DIGITS
        generate(target)
