"""R318. Check exact cell sources, R294 fluxes and a smooth refinement."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from math import log2, prod
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from . import cell_energy as op, gradient_momentum_check as witness
from . import isolated_torque, liquid_imex_2d as solver
from . import local_transfer_check as prior, transport_moments as waves
from .disk_circulation import Edges
from .isolated_torque_check import fraction_string
from .local_transfer_check import H, RHO, ROOT

INPUTS = {
    'r315/witness.json': '8277198745a6df0a5240a18932acfeed14ccdb4ba897f3dbb43ce17e705be3a3',
    'r317/controls.json': '13db7528edcd4e29ec288ff70801ca097163648d898ba6e100d4888c944cee6a',
    'r317/cuts.json': 'cce74d7e777a3b42cf282ac52b8b47b35292353a213a9a5fb7b8bb323e0d24c4',
    'r318/PLAN.md': '4f47bf2a92507c72622c7b5ba5cbf8677de458717e5fa6c977cfc47388ba0bc8',
    '../../physics_first/liquid_imex_2d.py': '7e2edca92490cb36682fac3c36de52ab3c644bb474fff4bca394ce2732222e9d',
}
RULES = ('R301', 'R301_plus_Q')
P0, PI, SHIFT = F(101325), F(7), F(5, 7)


def inputs():
    for path, digest in INPUTS.items():
        if sha256((ROOT/path).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed prerequisite {path}')
    return (witness.unpack(json.loads((ROOT/'r315/witness.json').read_text())),
            prior.unpack(json.loads((ROOT/'r317/cuts.json').read_text())),
            json.loads((ROOT/'r317/controls.json').read_text()))


def gap(a, b, limit=2.e-9, scale=1.):
    if not np.isfinite(scale):
        raise ValueError('nonfinite scale')
    error = float(np.max(np.abs(a-b)))/max(1., float(scale))
    if not np.isfinite(error) or error >= limit:
        raise ValueError(f'independent check {error} exceeds {limit}')
    return error


def production(field, rho, h, s, pi, original, dr, kinetic):
    """Exercise slow and fluxes on binary64 data without viscosity or conduction.

    Supply the uniform pressure increment directly and independently
    differentiate the face energy using the solver's momentum divergence.
    """
    expected = op.incoming(original, h)-kinetic
    rho, h, s, pi = map(float, (rho, h, s, pi))
    u, v = (a.astype(float) for a in field)
    k = rho*(u*u+np.roll(u, 1, 1)**2+v*v+np.roll(v, 1, 0)**2)/4
    state = np.stack([np.zeros_like(u), rho*u, rho*v, rho*s+k])
    water = SimpleNamespace(rho=rho, mu=0., k=0.,
                            thermo=lambda r, e: (np.full_like(r, pi), np.zeros_like(e)))
    slow = solver.slow(water, state, h, h)
    flux = solver.fluxes(slow, slow.pressure, state[1], state[2])
    mass, mx, my, total = -solver.divergence(*flux, h, h)
    scale = max(1., np.max(np.abs(flux)))
    work = op.power(Edges(u, v), (mx, my), mass)
    enthalpy = s+(float(P0)+pi)/rho
    checks = [gap(mass, dr.astype(float), 1.e-12, scale/h),
              gap(work, kinetic.astype(float), 1.e-12, scale/h)]
    for i, part in enumerate((slow.work_x, slow.work_y)):
        ref = original[i].astype(float)
        checks.append(gap(part, ref, 1.e-12, np.max(abs(ref))))
        checks.append(gap(flux[i][3], ref+enthalpy*state[i+1], 1.e-12, scale))
    # Remove the two uniform thermodynamic terms using the actual mass rate.
    measured = total-work-enthalpy*mass
    checks.append(gap(measured, expected.astype(float), 1.e-12, scale/h))
    return max(checks)


def linear_check(s, p):
    """Coefficients in Hdot - s*rhodot + p*theta for the enthalpy part."""
    for _, side in op.SIDES:
        mass = -side*RHO/H
        total = mass*(s+p/RHO)
        if total-s*mass+side*p/H:
            raise ValueError('enthalpy coefficient')


def closed_loop():
    """Unit circulation on four cuts of a 3 by 3 periodic mesh."""
    x, y = np.full((2, 3, 3), F(0))
    x[0, 0], y[0, 1], x[1, 0], y[0, 0] = F(1), F(1), F(-1), F(-1)
    if np.any(op.incoming((x, y), H)):
        raise ValueError('closed circulation')
    return int(np.count_nonzero([x, y]))


def region(field, periodic):
    y, x = np.indices(field.x.shape)
    if periodic:
        return (x == 0) | ((x == x.max()) & (y == 0))
    return ((x == 5) & (y == 5)) | ((x == 6) & ((y == 5) | (y == 6)))


def check_region(name, rule, local, saved):
    if name == 'constant':
        return

    def reference(key):
        return F(saved[key]['fields'][name]['region']['kinetic']['rate'])

    expected = reference('R301_plus_Q')
    if rule == 'R301':
        expected -= reference('Q')
    if expected != local:
        raise ValueError(f'R317 region {name}')


def exact_case(field, dr, kinetic, old, control, coefficients, mask):
    data = (field, H, RHO, SHIFT, P0+PI, dr, kinetic)
    raw = op.budget(*data, old)
    fixed = op.budget(*data, control)
    predicted = RHO*op.evaluate(field, coefficients)/H
    diff = Edges(*(a-b for a, b in zip(old, control)))
    if (np.any(fixed.residual) or np.any(raw.residual != predicted)
            or np.any(op.incoming(diff, H) != predicted)):
        raise ValueError('cell residual')
    if any(a.sum() for a in (*raw, *fixed)):
        raise ValueError('global power')
    # Sum the external sides directly, including the wrap on periodic cases.
    sides = prior.boundary(mask, diff, raw.residual)
    source = H**2*raw.residual
    summary = dict(cells=source.size, min=source.min(), max=source.max(),
                   positive=int(np.count_nonzero(source > 0)),
                   negative=int(np.count_nonzero(source < 0)), net=source.sum(),
                   matched_max=abs(fixed.residual).max(), boundary=sides,
                   region={k: H**2*a[mask].sum() for k, a in raw._asdict().items()})
    return summary, source


def exact_checks(terms, cuts, coefficients, saved):
    linear_check(SHIFT, P0+PI)
    constant = Edges(*(np.full((4, 5), F(u)) for u in (2, -3)))
    results, sources = {}, {}
    for name, field, periodic in [*prior.fields(), ('constant', constant, True)]:
        if not periodic:
            for a in field:
                isolated_torque.require_margin(a, 4)
        dr, base, corrected = op.powers(field, RHO, H, terms)
        old, primal, added = op.transports(field, RHO, cuts)
        if not periodic:
            for a in (dr, base, corrected, *old, *primal, *added):
                isolated_torque.require_margin(a, 1)
        divergence_free = name.startswith('stream') or name == 'constant'
        if bool(np.any(dr)) != (not divergence_free):
            raise ValueError('divergence control')
        if name == 'constant' and (np.any(base) or np.any(corrected) or np.any(added)
                                   or np.any(np.array(old) != np.array(primal))):
            raise ValueError('constant state')
        row = dict(production=production(field, RHO, H, SHIFT, PI, old, dr, base),
                   max_abs_density_rate=abs(dr).max())
        for rule, k, flux in zip(RULES, (base, corrected), (primal, primal+added)):
            summary, source = exact_case(field, dr, k, old, flux, coefficients[rule],
                                          region(field, periodic))
            check_region(name, rule, summary['region']['kinetic'], saved)
            if name.endswith('_reflected'):
                initial = sources[name.removesuffix('_reflected'), rule]
                if np.any(source != initial[:, ::-1]):
                    raise ValueError('reflected scalar')
            if name in ('stream', 'pair', 'periodic_3x2'):
                summary['map'] = isolated_torque.sparse(source)
            sources[name, rule] = source
            row[rule] = summary
        results[name] = row
    return results


def column_example(terms, cuts, coefficients):
    """Specialize the cubic rates to u=1 and v=1 in just the middle column.

    With rho = h = 1, each coefficient contributes if all its v samples
    are at column zero. Verify also by differentiating the face storage.
    """
    u = np.full((3, 9), F(1))
    v = np.full_like(u, F(0))
    v[:, 4] = F(1)
    field = Edges(u, v)
    dr, base, corrected = op.powers(field, F(1), F(1), terms)
    old, primal, added = op.transports(field, F(1), cuts)
    if np.any(dr):
        raise ValueError('column divergence')
    rows = {}
    for rule, k, control in zip(RULES, (base, corrected), (primal, primal+added)):
        source = op.incoming(old, F(1))-k
        expected = [sum((c for key, c in coefficients[rule].items()
                         if all(y % 2 == 0 or x//2 == -i for x, y in key)), F(0))
                    for i in range(-4, 5)]
        if (np.any(source != expected) or np.any(op.incoming(control, F(1)) != k)
                or sum(expected) or any(expected[:2]+expected[-2:])):
            raise ValueError('column example')
        rows[rule] = expected[2:-2]
    return rows


def corner_means(n):
    """Independent transverse integrals from endpoint stream values."""
    if np.finfo(np.longdouble).nmant < 63:
        raise ValueError('extended precision required')
    h = 2*np.arccos(np.longdouble(-1))/n
    line = (np.arange(n, dtype=np.longdouble)+.5)*h
    x, y = np.meshgrid(line, line)
    stream = sum(amp*np.cos(a*x+b*y+phase) for (a, b), amp, phase in waves.WAVES)
    return h, Edges((np.roll(stream, 1, 0)-stream)/h, (stream-np.roll(stream, 1, 1))/h)


def prediction(x, y, h, expansion):
    d = waves.wave_derivatives(x, y)
    sites = {p for row in expansion for p in row}
    derivatives = {(i, a, b): d(i, *([0]*a+[1]*b)) for i, a, b in sites}
    return h*h*sum(float(c)*prod(derivatives[p] for p in row) for row, c in expansion.items())


def norms(a, previous=None):
    if not np.isfinite(a).all():
        raise ValueError('nonfinite wave')
    result = dict(rms=float(np.sqrt(np.mean(a*a))), peak=float(np.max(abs(a))))
    if previous:
        for metric in ('rms', 'peak'):
            if result[metric] and previous[metric]:
                result[metric+'_order'] = log2(previous[metric]/result[metric])
    return result


def smooth_checks(terms, cuts, coefficients, moments):
    rows, previous, archive = [], {}, {}
    for n in waves.SIZES:
        h = 2*np.pi/n
        x, y = np.meshgrid(np.arange(n)*h, np.arange(n)*h)
        field = Edges(waves.wave_means(x+h/2, y, h, 0)[0], waves.wave_means(x, y+h/2, h, 1)[0])
        step, wide = corner_means(n)
        dr, base, corrected = op.powers(field, 1., h, terms)
        old, primal, added = op.transports(field, 1., cuts)
        row = dict(n=n, divergence=gap(dr, 0, 64*n*np.finfo(float).eps),
                   wide_divergence=gap(op.incoming(wide, step), 0, 64*n*np.finfo(float).eps),
                   means=max(gap(a, b, 1.e-12) for a, b in zip(field, wide)),
                   production=production(field, 1., h, 0., 0., old, dr, base))
        for rule, k, control in zip(RULES, (base, corrected), (primal, primal+added)):
            source = op.incoming(old, h)-k
            matched = op.incoming(control, h)-k
            reference = op.evaluate(wide, coefficients[rule])/step
            lead = prediction(x, y, h, moments[rule])
            scale = max(1., max(np.max(abs(float(P0)*u)) for u in field))/h
            combined = max(gap(op.budget(field, h, 1., 0., float(P0), dr, k, f).residual,
                               target, 1.e-12, scale)
                           for f, target in ((old, source), (control, matched)))
            summary = dict(min=float(source.min()), max=float(source.max()),
                           mean=float(source.mean()), reference_gap=gap(source, reference),
                           matched_max=gap(matched, 0), full_flux_gap=combined,
                           source=norms(source, previous.get((rule, 'source'))),
                           leading=norms(lead),
                           remainder=norms(source-lead, previous.get((rule, 'remainder'))))
            for key in ('source', 'remainder'):
                previous[rule, key] = summary[key]
            for a in (source, matched, reference):
                gap(a.mean(), 0, 1.e-12)
            row[rule] = summary
            archive[f'{rule}_{n}'] = source
            archive[f'{rule}_{n}_leading'] = lead
        rows.append(row)
    return rows, archive


def run():
    terms, cuts, saved = inputs()
    coefficients, moments = {}, {}
    report = dict(rho=RHO, h=H, shifted_specific=SHIFT, ambient=P0, increment=PI,
                  closed_loop_cuts=closed_loop(), coefficients={})
    for rule, q, flux in zip(RULES, ({}, terms), ({}, cuts)):
        coefficients[rule], counts = op.residuals(q, flux)
        moments[rule] = op.leading(coefficients[rule])
        counts['right_face_cube'] = coefficients[rule].get(((1, 0),)*3, 0)
        counts['leading'] = [[*key, c] for key, c in sorted(moments[rule].items())]
        report['coefficients'][rule] = counts
    report['exact'] = exact_checks(terms, cuts, coefficients, saved)
    report['column'] = column_example(terms, cuts, coefficients)
    report['waves'], archive = smooth_checks(terms, cuts, coefficients, moments)
    return report, archive


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    path = parser.parse_args().output
    path.mkdir()
    report, archive = run()
    with (path/'controls.json').open('x') as output:
        json.dump(report, output, indent=2, default=fraction_string, allow_nan=False)
        output.write('\n')
    np.savez_compressed(path/'sources.npz', **archive)
