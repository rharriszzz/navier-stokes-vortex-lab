"""R331. Test derivative arithmetic on the R330 128² pressure traces only."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
import json
from math import ulp
from pathlib import Path

from . import water_derivatives as op, water_midpoint as mid, water_midpoint_check as prior
from . import water_repacking_check as replay
from .water_averages_check import DIGITS, ROOT, gap
from .water_repacking import Trace, identical, trace
from .water_transport_check import BALANCE

ROUTES = ('direct', 'packed')
LIMIT = D('1e-5')
INPUTS = {
    'r331/PLAN.md': 'c1aec2dde4a8221544663197fdd7fdcd8f24aeff47ddf01f8bbb0a5e60bb2048',
    'r330/REPLAY.md': '1b9c4f22ffabc4565e9c5a76ec92f2d678a169959d92381cbc541b5fea013631',
    'r330/resources.txt': 'b0225ea38d1a903d1e0be136832b128169013485bdd86c3943db1664eb38a2cd',
    'r330/preflight.txt': '9153068a1569e455a6c12c41255fe7661aba07193a09620f77840770578622f4',
    'r330/phases.csv': 'e36b08c6cd428f43589963386f4fc2a7b1001554402e0e26d070162ef2b6a3ac',
    'r330/controls.json': '205106c8ba9dedacd15d0361c6fbf42700ab8ecbad0bbae49f2d084ac656ca23',
    'r330/pressure.png': '2e92503d200836d5b56348bfcc52f3c7151d899db81f54cfd1f3d5fb72567df6',
    '../../tests/test_water_repacking_archive.py': '7d49a0f120bb171d139de50d0637471a46e5525f664edd5d4711952713e4128d',
    '../../physics_first/isobar_curvature.py': '49f724c30c8b9a692929f9ee26999dbe84bcbf6578203f359b0afea0a2115a69',
}


def inputs():
    replay.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')
    for line in (ROOT/'r330/resources.txt').read_text().splitlines():
        digest, sep, name = line.partition('  ')
        if sep and len(digest) == 64 and sha256((ROOT.parents[1]/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed R330 binding {name}')


def check_tie(a, b, heos):
    lo = b.rho_mid
    identical((a.rho_mid-lo, a.temp_mid), (ulp(lo), b.temp_mid))
    for tr, share in ((a, Fraction(2193, 4096)), (b, Fraction(1, 2))):
        exact = Fraction(heos['rho'])+Fraction(tr.dr)/2
        if (exact-Fraction(lo))/Fraction(ulp(lo)) != share or float(exact) != tr.rho_mid:
            raise ValueError('changed midpoint tie')


def originals(heos, routes):
    """Recover every old reading first, including the two crossed inputs."""
    control = json.loads((ROOT/'r330/controls.json').read_text())
    if heos != control['heos'] or control['violations'] != [62, 66]:
        raise ValueError('changed R330 reference or violations')
    with (ROOT/'r330/phases.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if [int(row['phase']) for row in rows] != list(range(replay.N)):
        raise ValueError('unexpected R330 phase order')
    pairs, crosses, changes = [], {}, []
    for k, row in enumerate(rows):
        a, b = (Trace(*(float(row[name+'_'+key]) for key in Trace._fields)) for name in ROUTES)
        for tr, (dr, de) in zip((a, b), routes, strict=True):
            identical((tr.dr, tr.de), (dr[k], de[k]))
            op.verify_original(tr, heos)
        delta = b.pressure-a.pressure
        identical(delta, float(row['change']))
        changes.append(delta)
        if k in control['violations']:
            identical(delta, -replay.ARCHIVED)
            check_tie(a, b, heos)
            cases = control['exchanges'][str(k)]
            crosses[k] = {name: Trace(**data) for name, data in cases.items()}
            r, e = crosses[k]['density_only'], crosses[k]['energy_only']
            identical((r.dr, r.de, e.dr, e.de), (b.dr, a.de, a.dr, b.de))
            for tr in (r, e):
                op.verify_original(tr, heos)
        pairs.append((a, b))
    if replay.failures(changes) != [62, 66]:
        raise ValueError('changed failed phases')
    for k, (a, b) in enumerate(pairs):
        identical(a+b, pairs[-k][0]+pairs[-k][1])
    return rows, pairs, crosses


def relative_columns(series, reference):
    """Check four coefficients in (rho,T) and both transformed slopes in (rho,e)."""
    values = {}
    for name in (*mid.Columns._fields, 'pr_e', 'pe'):
        values[name] = gap(getattr(series, name)/getattr(reference, name), 1, 1.e-12)
    return values


def evaluator(eos, checks):
    with localcontext() as ctx:
        ctx.prec = 72
        fine_eos = prior.Helmholtz()

    @lru_cache(maxsize=None)
    def evaluate(r, t):
        # The cache key is the exact Decimal pair, never a phase or folded index.
        c, binary = op.analytic(eos, r, t)
        centered = mid.columns(eos, r, t, prior.STEP)
        with localcontext() as ctx:
            ctx.prec = 72
            fine, again = op.analytic(fine_eos, r, t)
            smaller = mid.columns(fine_eos, r, t, prior.FINE)
        identical(binary, again)
        for a, b in ((c, centered), (fine, smaller), (c, fine)):
            replay.accumulate(checks, **{'relative_'+name: v for name, v in
                                        relative_columns(a, b).items()})
        return c, binary, centered, fine, smaller
    return evaluate


def alternate(tr, args, evaluate, checks):
    r, t = map(D.from_float, (tr.rho_mid, tr.temp_mid))
    series, binary, centered, fine, smaller = evaluate(r, t)
    x = tr.x
    tangent = replay.decimal_columns(args, x, checks, False)
    p = series.pressure(*x)
    with localcontext() as ctx:
        ctx.prec = 72
        p72 = fine.pressure(*x)
        centered72 = smaller.pressure(*x)
    replay.accumulate(checks, analytic72=gap(p72, p, 1.e-12),
                      centered72=gap(centered72, centered.pressure(*x), 1.e-12),
                      analytic_centered=gap(p, centered.pressure(*x), 1.e-12),
                      transformed=gap(series.pr_e*x[0]+series.pe*x[1], p, BALANCE),
                      native_pr_e=gap(D.from_float(tr.native_pr_e)/series.pr_e, 1, 1.e-8),
                      native_pe=gap(D.from_float(tr.native_pe)/series.pe, 1, 1.e-8))
    out = op.reading(tr, tangent, centered, series, binary)
    out['native_error'] = tr.native-out['pressure']
    replay.accumulate(checks, native_contraction=gap(tr.native, out['pressure'], 1.e-5))
    return out, series


def peak(rows, key):
    maximum = max(abs(r[key]) for r in rows)
    phases = [r['phase'] for r in rows if abs(r[key]) == maximum]
    return dict(phases=phases, signed=[rows[k][key] for k in phases])


def decision(rows):
    keys = ['change', *(name+'_'+suffix for name in ROUTES for suffix in ('error', 'raw_error'))]
    failures = {key: [r['phase'] for r in rows if not abs(D.from_float(r[key])) < LIMIT]
                for key in keys}
    return dict(passed=not any(failures.values()), failures=failures,
                worst_Pa={key: peak(rows, key) for key in keys})


def exchanges(a, b, cases, args, evaluate, checks):
    p, q = (D.from_float(v['pressure']) for v in (a, b))
    result = {}
    for name, tr in cases.items():
        out, _ = alternate(tr, args, evaluate, checks)
        between = D.from_float(out['pressure'])
        left, right = between-p, q-between
        replay.accumulate(checks, rectangle=gap(left+right, q-p, BALANCE))
        result[name] = dict(reading=out, first_Pa=float(left), second_Pa=float(right))
    return result


def reflection(rows, ideals):
    """Compare like with like, including each error against the same reference.

    R325 decimal cell means are symmetric to the balance tolerance. They
    need not be identical in the last decimal place. Both binary readings
    must be identical, as must their errors against either common reference.
    """
    maximum = 0.
    differences = {name: [] for name in ROUTES}
    for k, row in enumerate(rows):
        other = rows[-k]
        maximum = max(maximum, gap(ideals[k], ideals[-k], BALANCE))
        for key in row.keys()-{'phase', 'direct_raw_error', 'packed_raw_error'}:
            identical(row[key], other[key])
        for name in ROUTES:
            key = name+'_raw_error'
            expected = D.from_float(other[name+'_pressure'])-ideals[k]
            identical(row[key], float(expected))
            if row[key] != other[key]:
                differences[name].append(k)
    return dict(decimal_gap_Pa=maximum, different_raw_errors=differences)


def generate(path):
    inputs()
    args, ambient = prior.setup()
    eos, water, state, r0, e0, *_ = args
    ref = replay.means()
    raw, direct, packed, checks = replay.routes(ref, r0, e0)
    heos = dict(rho=water.rho, e=water.e, er=water.er, cv=water.cv)
    saved, pairs, crossed = originals(heos, (direct, packed))
    print('Original pressures and temperatures verified, including 62 and 66', flush=True)
    evaluate = evaluator(eos, checks)
    evaluate(r0, prior.AMBIENT)
    uniform, _ = alternate(trace(0., 0.), args, evaluate, checks)
    identical((uniform['pressure'], uniform['dtemp']), (0., 0.))
    controls = dict(n=replay.N, limit_Pa=float(LIMIT), digits=[DIGITS, 72],
                    ambient=ambient, uniform=uniform, manufactured=prior.manufactured(),
                    original_violations=[62, 66], checks=checks, exchanges={})
    rows, ideals = [], []
    for k, pair in enumerate(pairs):
        rho, energy = ref['rho'][k], ref['I'][k]
        bias, temp, residual = prior.avg.invert(eos, (rho, energy), e0, ref['T_recovered'][k])
        replay.accumulate(checks, inversion=gap(bias, ref['bias'][k], 1.e-12),
                          energy_residual=gap(residual, 0, BALANCE))
        x = raw[0][k], raw[1][k]
        ideal = replay.decimal_columns(args, x, checks, False).pressure(*x)
        ideals.append(ideal)
        identical(float(ideal), float(saved[k]['unrounded']))
        row = dict(phase=k, original_change=float(saved[k]['change']), unrounded=float(ideal))
        results = []
        for name, tr in zip(ROUTES, pair):
            out, jac = alternate(tr, args, evaluate, checks)
            identical(out['decimal'], float(saved[k][name+'_decimal']))
            if name == 'direct':
                tangent = mid.evaluate(eos, r0, args[5], *tr.x, prior.STEP)
                replay.accumulate(checks, conversion=gap(tangent.pressure(*tr.x), ideal, 1.e-8))
            out['raw_error'] = float(D.from_float(out['pressure'])-ideal)
            audit = prior.path_checks(state, water, *tr.x, out['pressure'], bias, temp, jac)
            replay.accumulate(checks, **audit)
            row.update({name+'_'+key: value for key, value in out.items()})
            results.append(out)
        a, b = results
        row['change'] = float(D.from_float(b['pressure'])-D.from_float(a['pressure']))
        if k in crossed:
            controls['exchanges'][k] = exchanges(a, b, crossed[k], args, evaluate, checks)
        rows.append(row)
    controls['reflection'] = reflection(rows, ideals)
    controls.update(decision(rows), locations_including_ambient=evaluate.cache_info().currsize)
    controls['derivative_peaks'] = {
        key: peak(rows, key) for key in rows[0]
        if any(key.endswith('_'+col+suffix) for col in mid.Columns._fields
               for suffix in ('_error', '_original_error'))}
    path.mkdir()
    with (path/'phases.csv').open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    (path/'controls.json').write_text(json.dumps(controls, indent=2, allow_nan=False)+'\n')
    print('Signed maxima (Pa)', controls['worst_Pa'], flush=True)
    if not controls['passed']:
        raise ValueError(f"pressure test failed {controls['failures']}")
    print('All 128 phases passed the offline pressure checks. Production still fails.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    target = parser.parse_args().output
    if target.exists():
        raise FileExistsError(target)
    with localcontext() as context:
        context.prec = DIGITS
        generate(target)
