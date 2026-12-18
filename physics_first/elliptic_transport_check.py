"""R312. Explain the leading transport error on the unchanged stationary R311 core."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from . import elliptic_circulation as local
from . import elliptic_reconstruction as loops
from . import elliptic_torque as ellipse
from . import elliptic_transport as op
from . import elliptic_translation as travel
from . import transport_moments as controls
from .elliptic_face_rates_check import norms
from .elliptic_reconstruction_check import (
    ANGLES, COMPLETE, METHODS, SPACINGS, changes, pool, subset, wrong,
)

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'
INPUTS = {
    'r307/core.npz': '884b36e7b53caa707eee953822d53f898d6d6cb755c8589c0dee69507139a887',
    'r311/controls.json': 'b7b5073dc0ffe237787be7a57edd35de5a27f1140e07e34d4958b4c75983f4b1',
    'r311/loops.npz': '9c0cc6d8363b9ccf43a9c650e67503625ce2ea65bea6261ac2ef26096ab78715',
}
DIAGNOSES = ('measured', 'grid', 'forecast', 'leading_only', 'with_transport',
             'with_stress', 'without_measurement')


def prerequisites(root):
    for name, expected in INPUTS.items():
        if sha256((root/name).read_bytes()).hexdigest() != expected:
            raise ValueError(f'changed prerequisite {name}')
    base = json.loads((root/'r311/controls.json').read_text())
    if (base['stop'] != COMPLETE or base['sign_limit_per_s'] != local.SIGN_LIMIT
            or base['strong_per_s'] != abs(local.center_rate(base['nu_m2_s']))/2
            or base['rate_limit_per_s'] != local.RATE_LIMIT or base['loop_limit'] != local.LOOP_LIMIT
            or np.finfo(np.longdouble).nmant+1 < base['wide_bits']):
        raise ValueError('R311 controls or precision changed')
    return base


def verify_prediction(core, h, angle, checks, positive):
    terms = op.prediction(core, h, angle)
    repeat = op.prediction(core, h, angle, np.longdouble)
    checks['precision'] = local.residuals(terms, repeat, 1.)
    checks['rotation'] = local.residuals(terms, {k: a[::-1] for k, a in terms.items()}, 1.)
    checks['reduction'] = local.residuals(
        dict(split=terms['curvature']+terms['covariance'], stream=terms['reduced']),
        dict(split=terms['R302'], stream=terms['R302']), 1.)
    if angle == -22.5:
        other, values = positive
        idx = local.reflected_indices(core, other, h)
        checks['reflection'] = local.residuals(terms, {k: -a[idx] for k, a in values.items()}, 1.)
    return terms, repeat


def check_budget(data, wide):
    precision = local.residuals(data, wide, 1.)

    def classify(a):
        return np.where(abs(a) <= local.SIGN_LIMIT, 0, np.sign(a))

    for key in ('truth', 'transport', 'prediction', *DIAGNOSES, 'curvature',
                'covariance', 'curvature_only', 'covariance_only'):
        if key not in data:
            continue
        if not np.array_equal(classify(data[key]), classify(wide[key])):
            raise ValueError(f'precision changed sign in {key}')
    closure = local.residuals(dict(grid=data['grid']),
                              dict(grid=data['forecast']+data['remainder']), 1.)
    return dict(max_precision=max(precision.values()), closure=closure['grid'])


def compare_case(core, old, base, h, angle, positive):
    """Repeat the stationary subset in both precisions before forming sign budgets."""
    checks = op.support(core, h, angle)
    terms, high = verify_prediction(core, h, angle, checks, positive)
    gamma = core['gamma']
    rho, nu = base['density_kg_m3'], base['nu_m2_s']
    faces, _ = loops.transverse_faces(core, h, angle, nu)
    repeat, _ = loops.transverse_faces(core, h, angle, nu, wide=True)
    _, sampled = loops.measure(faces, core, h)
    _, wider = loops.measure(repeat, core, h)
    checks['exact_archive'] = local.residuals(sampled, subset(old, 'sampled_'), gamma)
    checks['exact_precision'] = local.residuals(sampled, wider, gamma)
    psi = ellipse.corners(h, angle)
    expanded = local.extended_corners(h, angle)
    data, accelerations = {}, {}
    for method, weight in METHODS:
        grid_faces, _ = travel.face_fields(psi, rho, nu, h, float(weight), 0.)
        other, _ = travel.face_fields(expanded, rho, nu, h, float(weight), 0.)
        _, grid = loops.measure(grid_faces, core, h)
        _, wide = loops.measure(other, core, h)
        saved = dict(loop=old['sampled_loop'], transport=old[method], stress=old['stress'])
        checks[method+'_archive'] = local.residuals(grid, saved, gamma)
        checks[method+'_precision'] = local.residuals(grid, wide, gamma)
        data[method] = op.budget(core, sampled, grid, terms[method])
        high_data = op.budget(core, wider, wide, high[method])
        if method == 'R302':
            for budget, errors in ((data[method], terms), (high_data, high)):
                for key in ('curvature', 'covariance'):
                    budget[key] = errors[key]
                    budget[key+'_only'] = budget['with_stress']+errors[key]
        checks[method+'_budget'] = check_budget(data[method], high_data)
        accelerations[method] = op.face_errors(core, h, angle, faces['advection'],
                                                grid_faces['transport'], method)
    return checks, terms, data, accelerations


def transport_signs(data):
    """Wrong direction of transport error need not imply wrong material sign."""
    t = data['transport']
    mismatch, uncertain = wrong(t, data['prediction'])
    grid, _ = wrong(data['truth'], data['grid'])
    return dict(opposite=int(mismatch.sum()), unresolved=int(uncertain.sum()),
                opposite_at_reversal=int((mismatch & grid).sum()),
                squared_error_fraction=np.sum(t[mismatch]**2)/np.sum(t*t))


def curvature_budget(data):
    """Compare the two surviving terms before and after cancellation."""
    a, b = data['curvature'], data['covariance']
    grid, _ = wrong(data['truth'], data['grid'])
    opposed, ambiguous = wrong(a, b)
    result = dict(opposed=int(opposed.sum()), unresolved=int(ambiguous.sum()),
                  opposed_at_reversal=int((opposed & grid).sum()),
                  larger_curvature_at_reversal=int(((abs(a) > abs(b)) & grid).sum()))
    for key in ('curvature', 'covariance'):
        alone, uncertain = wrong(data['truth'], data[key+'_only'])
        result[key] = dict(alone=int(alone.sum()), captured=int((alone & grid).sum()),
                           unresolved=int(uncertain.sum()))
    return result


def summarize(data, faces, terms, strong, previous, method):
    d = data['truth']
    fields = {k: data[k] for k in ('measurement', 'stress', 'transport', 'prediction', 'remainder')}
    fields.update({k: terms[k] for k in ('averaging', 'interpolation', 'short')})
    if method == 'R302':
        fields.update({k: terms[k] for k in ('long', 'curvature', 'covariance')})
    row = dict(squares=len(d), distinct_faces=len(faces['actual']))
    for key, values in (('per_s', fields), ('face_m_s2', faces)):
        before = previous.get(key, {})
        row[key] = {k: norms(v, before.get(k)) for k, v in values.items()}
    row['signs'] = {key: changes(d, data['grid'], data[key], strong) for key in DIAGNOSES}
    row['transport_signs'] = transport_signs(data)
    if method == 'R302':
        row['terms'] = curvature_budget(data)
    return row


def examples(position, data, terms):
    d = data['truth']
    observed, uncertain = wrong(d, data['grid'])
    forecast, unresolved = wrong(d, data['forecast'])
    masks = dict(strongest=observed, missed=observed & ~forecast & ~unresolved,
                 extra=forecast & ~observed & ~uncertain, unresolved=unresolved)
    return {name: {k: float(v[np.argmax(np.where(mask, abs(d), -1.))])
                   for k, v in (position | data | terms).items()}
            for name, mask in masks.items() if mask.any()}


def compare(report, base, cores, archive, results):
    strong = base['strong_per_s']
    previous = {}
    for level, h in enumerate(SPACINGS):
        positive = None
        positions, predictions = [], []
        rates = {k: [] for k, _ in METHODS}
        faces = {k: [] for k, _ in METHODS}
        for index, angle in enumerate(ANGLES):
            prefix = f'h{level}_a{index}_'
            core, old = subset(cores, prefix), subset(archive, prefix)
            checks, terms, data, acc = compare_case(core, old, base, h, angle, positive)
            if angle == 22.5:
                positive = core, terms
            x, y = local.centers(core['j'], core['i'], h)
            positions.append(dict(x_mm=1000*x, y_mm=1000*y, angle_deg=np.full_like(x, angle)))
            predictions.append(terms)
            results.update({prefix+k: v for k, v in terms.items() if k != 'reduced'})
            case = dict(prefix=prefix, h_m=h, angle_deg=angle, checks=checks)
            for method, _ in METHODS:
                rates[method].append(data[method])
                faces[method].append(acc[method])
                key = angle, method
                case[method] = previous[key] = summarize(data[method], acc[method], terms, strong,
                                                         previous.get(key, {}), method)
            report['cases'].append(case)
        terms, position = pool(predictions), pool(positions)
        for method, _ in METHODS:
            data = pool(rates[method])
            row = summarize(data, pool(faces[method]), terms, strong, previous.get(method, {}), method)
            row.update(h_m=h, method=method, examples=examples(position, data, terms))
            previous[method] = row
            report['pooled'].append(row)


def run(root=ROOT):
    report = dict(inputs=INPUTS, cases=[], pooled=[])
    fields = {}
    try:
        base = prerequisites(root)
        report.update({k: base[k] for k in ('strong_per_s', 'sign_limit_per_s', 'rate_limit_per_s',
                                             'loop_limit', 'density_kg_m3', 'nu_m2_s', 'wide_bits')})
        report['polynomials'] = controls.polynomial_checks()
        report['waves'] = controls.wave_checks()
        with np.load(root/'r307/core.npz') as cores, np.load(root/'r311/loops.npz') as archive:
            compare(report, base, cores, archive, fields)
    except (OSError, ValueError) as error:
        report['stop'] = f'failed control after {len(report["cases"])} cases: {error}'
        return report, {}
    report['stop'] = COMPLETE
    return report, fields


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True)
    result, fields = run()
    (output/'controls.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(result['stop'])
    if result['stop'] != COMPLETE:
        raise SystemExit(1)
    np.savez_compressed(output/'terms.npz', **fields)
