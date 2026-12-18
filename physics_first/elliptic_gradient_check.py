"""R316. Check translation and the signed force prediction before comparing water."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from . import elliptic_circulation as local
from . import elliptic_face_rates as exact
from . import elliptic_gradient as op
from . import elliptic_reconstruction as loops
from . import elliptic_torque as ellipse
from . import elliptic_translation as travel
from . import elliptic_transport as transport
from . import elliptic_transport_check as prior
from . import flux_work, gradient_momentum_check as witness, transport_moments as waves
from .disk_circulation import Edges
from .elliptic_enstrophy import interior
from .elliptic_face_rates_check import norms
from .elliptic_reconstruction_check import (
    ANGLES, COMPLETE, FRAMES, METHODS, SPACINGS, changes, check_signs, pool, subset, wrong,
)
from .isolated_torque import require_margin, stream

INPUTS = {
    **prior.INPUTS,
    'r308/translation.npz': 'f2a8bbf51f67f1175150f3e7fdede3a1e34b8112d98c63e3947c2a17157ea17a',
    'r309/faces.npz': '8dd9f67d177f226b30667d846c515f6bc2b7166aaceaff8cd1e09b9ffeca8cf3',
    'r315/witness.json': '8277198745a6df0a5240a18932acfeed14ccdb4ba897f3dbb43ce17e705be3a3',
    'r315/controls.json': '96fe6388f306aea19a329d4309ece89a80fc64e1307239f617e9b1cdcb74dfd4',
    'r316/PLAN.md': '4beea507d3d3b7240b51fc32e36f38989c6dea1c92857c72812c3f8daf367430',
}
LOOPS = ('original', 'reconstructed')
RULES = ('R301', 'R302', 'corrected')


def prerequisites(root):
    for name, digest in INPUTS.items():
        if sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed prerequisite {name}')
    base = prior.prerequisites(root)
    data = json.loads((root/'r315/witness.json').read_text())
    return base, witness.unpack(data)


def wave_reference(x, y, i, h):
    """Differentiate the two-mode determinant and the exact transverse means."""
    (k, A, alpha), (l, B, beta) = waves.WAVES
    a, b = k[0]*x+k[1]*y+alpha, l[0]*x+l[1]*y+beta
    scale = -A*B*(k[0]*l[1]-k[1]*l[0])**2*h*h/6
    prediction = scale*(k[i]*np.sin(a)*np.cos(b)+l[i]*np.sin(b)*np.cos(a))
    derivative = sum(amp*(p[1], -p[0])[i]*p[0]*np.cos(p[0]*x+p[1]*y+phase)
                     * np.sinc(p[1-i]*h/(2*np.pi)) for p, amp, phase in waves.WAVES)
    check = op.gap(prediction, h*h/6*op.determinant_derivative(waves.wave_derivatives(x, y), i),
                   1.e-12)
    return prediction, derivative, check


def smooth_checks(terms):
    pairs = op.paired_terms(terms)
    rows, previous = [], {}
    for n in waves.SIZES:
        h = 2*np.pi/n
        x, y = np.meshgrid(np.arange(n)*h, np.arange(n)*h)
        points = ((x+h/2, y), (x, y+h/2))
        field, truth = (Edges(*v) for v in zip(*(waves.wave_means(a, b, h, i)
                                               for i, (a, b) in enumerate(points))))
        refs = [wave_reference(a, b, i, h) for i, (a, b) in enumerate(points)]
        for frame, sign in FRAMES:
            speed = sign*travel.SPEED
            moving = Edges(field.x+speed, field.y)
            state = flux_work.rates(moving, 1., h)
            q = op.correction(moving, pairs)
            direct = witness.correction(moving, terms)
            divergence = op.gap(state.density, 0, 64*n*np.finfo(float).eps)
            acc = state.acceleration+Edges(q.x/h, q.y/h)
            if not sign:
                rest, initial = acc, q
            for i, (lead, derivative, check) in enumerate(refs):
                dq, change = op.increment(field[i], speed, h)
                error = acc[i]-(truth[i]-speed*derivative)
                key = frame, i
                residual = norms(error-lead, previous.get(key))
                previous[key] = residual
                row = dict(n=n, speed=speed, axis=i, divergence=divergence, determinant=check,
                           increment=op.gap(acc[i]-rest[i], change, 2.e-9),
                           Q_increment=op.gap((q[i]-initial[i])/h, dq, 2.e-9),
                           original=op.gap(q[i]/h, direct[i]/h, 2.e-9),
                           prediction=norms(lead), residual=residual)
                for metric in ('rms', 'max_abs'):
                    if n != waves.SIZES[0] and not residual[metric+'_order'] > waves.ORDER_MIN:
                        raise ValueError(f'wave residual order {row}')
                    if (n == waves.SIZES[-1] and
                            not residual[metric] < waves.RELATIVE_MAX*row['prediction'][metric]):
                        raise ValueError(f'wave residual magnitude {row}')
                rows.append(row)
    return rows


def uniform_check(pairs, base):
    h = SPACINGS[-1]
    for _, sign in FRAMES:
        speed = sign*travel.SPEED
        psi = np.zeros((15, 15))
        faces, _ = travel.face_fields(psi, base['density_kg_m3'], base['nu_m2_s'], h, 0., speed)
        q = op.correction(Edges(psi+speed, psi), pairs)
        if any(np.any(a) for a in (*q, *faces['transport'], *faces['stress'])):
            raise ValueError('nonzero acceleration on uniform background')
    return len(FRAMES)


def compare_integrals(data, saved, gamma, checks, label):
    errors = local.residuals(data, saved, gamma)
    checks[label] = max(checks.get(label, 0.), max(errors.values()))


def face_data(sites, sampled, grid, sign, angle):
    """Save acceleration errors on the two staggered sublattices, in m/s²."""
    rows = []
    for i, (indices, x, y, lead, _) in enumerate(sites):
        def take(a):
            return a[i][indices]
        true = take(sampled['advection'])+sign*take(sampled['translation'])
        visc = take(sampled['diffusion'])
        stress = take(grid['R301']['stress'])
        row = dict(x_mm=x*1000, y_mm=y*1000, axis=np.full_like(x, i),
                   angle_deg=np.full_like(x, angle), prediction=lead, exact=true,
                   diffusion=visc, stress=stress-visc)
        for method in RULES:
            if not np.array_equal(take(grid[method]['stress']), stress):
                raise ValueError('different stress input')
            row[method] = take(grid[method]['transport'])-true
            row[method+'_full'] = (take(grid[method]['transport'])+stress)-(true+visc)
            op.gap(row[method+'_full'], row[method]+row['stress'])
        row['residual'] = row['corrected']-lead
        rows.append(row)
    return pool(rows)


def baseline(psi, core, archived, sampled, base, h, frame, sign, checks):
    """Recover both R311 rules with unchanged mass and stress before adding Q."""
    tag = frame+'_' if sign else ''
    grid, rates = {}, {}
    for method, weight in METHODS:
        grid[method], _ = travel.face_fields(psi, base['density_kg_m3'], base['nu_m2_s'],
                                             h, float(weight), sign*travel.SPEED)
        for name, row in zip(LOOPS, loops.measure(grid[method], core, h), strict=True):
            old = archived[name]
            saved = dict(loop=sampled[name]['loop'], transport=old[tag+method],
                         stress=old[tag+'stress'])
            compare_integrals(row, saved, core['gamma'], checks, 'baseline')
            rates[name, method] = row
    return grid, rates


def numerical_case(core, moving, archived, base, h, angle, pairs, checks, *, wide):
    rho, nu = base['density_kg_m3'], base['nu_m2_s']
    psi = local.extended_corners(h, angle) if wide else ellipse.corners(h, angle)
    velocity = stream(psi, h)
    for a in velocity:
        require_margin(a, 4)
    sites = list(op.face_sites(core, h, angle, psi.dtype.type))
    checks['gradient'] = max(checks.get('gradient', 0.), *(s[-1] for s in sites))
    truth, max_q = loops.transverse_faces(core, h, angle, nu, wide=wide)
    checks['endpoint_q'] = max(checks.get('endpoint_q', 0.), max_q)
    sampled = dict(zip(LOOPS, loops.measure(truth, core, h), strict=True))
    for name in LOOPS:
        compare_integrals(sampled[name], subset(archived[name], 'sampled_'),
                          core['gamma'], checks, 'exact_archive')
    rates, acc, evidence = {}, {}, {}
    for frame, sign in FRAMES:
        speed = sign*travel.SPEED
        grid, measured = baseline(psi, core, archived, sampled, base, h, frame, sign, checks)
        field = Edges(velocity.x+speed, velocity.y)
        q = op.correction(field, pairs)
        for a in q:
            require_margin(a, 1)
        if not sign:
            q0 = q
            balance = op.stationary(field, q, grid['R301']['stress'], rho, nu, h)
            if not wide:
                checks['balance'] = balance
        delta = Edges(*(a/h for a in interior(q)))
        updated = grid['R301']['transport'] + delta
        grid['corrected'] = grid['R301'] | dict(transport=updated)
        if not sign:
            initial = updated
        for i in (0, 1):
            dq, da = op.increment(velocity[i], speed, h)
            checks['Q_increment'] = max(checks.get('Q_increment', 0.), op.gap((q[i]-q0[i])/h, dq))
            crop = da[:, :-1] if i == 0 else da[:-1, :]
            checks['increment'] = max(checks.get('increment', 0.),
                                      op.gap(updated[i]-initial[i], crop))
        acc[frame] = face_data(sites, truth, grid, sign, angle)
        corrected = loops.measure(grid['corrected'], core, h)
        for name, row in zip(LOOPS, corrected, strict=True):
            measured[name, 'corrected'] = row
            evidence[name+'_'+frame] = row['transport']
            for method in RULES:
                a = measured[name, method]
                tag = frame+'_' if sign else ''
                values = {tag+'transport': a['transport'], tag+'stress': a['stress']}
                data = exact.attribution(core | values, moving | values, sampled[name],
                                         'transport', frame, sign)
                key = name, frame, method
                rates[key] = data
                errors = exact.closure(data)
                if sign:
                    rest = rates[name, 'zero', method]
                    change = {k: v-rest[k] for k, v in data.items()}
                    errors.update({'change_'+k: v for k, v in exact.closure(change).items()})
                    if method == 'corrected':
                        weight = float(flux_work.TWO_INTERVAL)
                        pred = (travel.predict(psi, core, h, weight, speed) if name == 'original'
                                else sign*loops.grid_increment(psi, core, h, weight))
                        compare_integrals(dict(transport=row['transport']-evidence[name+'_zero']),
                                          dict(transport=pred), core['gamma'], checks, 'loop_increment')
                        op.gap(change['stress_error'], 0., local.RATE_LIMIT)
                checks['closure'] = max(checks.get('closure', 0.), max(errors.values()))
    return rates, acc, evidence


def symmetry(core, rates, acc, h, positive=None):
    """Map both speeds, both vector components and each loop to its partner."""
    mirror = positive is not None
    other, target, faces = positive if mirror else (core, rates, acc)
    idx = local.reflected_indices(core, other, h) if mirror else slice(None, None, -1)
    rate_gap = face_gap = 0.
    for frame, opposite in [('zero', 'zero'), ('plus', 'minus'), ('minus', 'plus')]:
        for name in LOOPS:
            for method in RULES:
                a, b = rates[name, frame, method], target[name, opposite, method]
                for k in ('transport_evolution', 'transport_measurement', 'stress_error', 'exact'):
                    parity = -1 if mirror and k.startswith('transport') else 1
                    rate_gap = max(rate_gap, op.gap(a[k], parity*b[k][idx], local.RATE_LIMIT))
        a, b = acc[frame], faces[opposite]
        xsign = 1 if mirror else -1
        order = np.lexsort((xsign*a['x_mm'], -a['y_mm'], a['axis']))
        for key, factor in [('axis', 1), ('x_mm', xsign), ('y_mm', -1)]:
            if not np.array_equal(a[key][order]*factor, b[key]):
                raise ValueError('mismatched face locations')
        parity = np.where(b['axis'] == 0, xsign, -1)
        for k in ('exact', 'prediction', 'residual', *RULES, 'stress', 'diffusion'):
            multiplier = -1 if mirror and k in ('stress', 'diffusion') else 1
            face_gap = max(face_gap, op.gap(a[k][order], parity*multiplier*b[k]))
    return dict(face=face_gap, rate=rate_gap)


def force_signs(row):
    """Supplementary component check. Keep near-zero values separate."""
    true = row['exact']+row['diffusion']
    def classify(a):
        return np.where(abs(a) <= op.FACE_LIMIT, 0, np.sign(a))
    return dict(true=classify(true), **{k: classify(true+row[k+'_full']) for k in RULES})


def check_case(core, moving, archived, base, h, angle, pairs, positive):
    checks = transport.support(core, h, angle)
    args = core, moving, archived, base, h, angle, pairs, checks
    rates, acc, evidence = numerical_case(*args, wide=False)
    repeat, wider, _ = numerical_case(*args, wide=True)
    checks['face_precision'] = max(op.gap(a, wider[frame][k])
                                   for frame, row in acc.items() for k, a in row.items()
                                   if k not in ('x_mm', 'y_mm', 'axis', 'angle_deg'))
    for frame, row in acc.items():
        high = force_signs(wider[frame])
        for k, value in force_signs(row).items():
            if not np.array_equal(high[k], value):
                raise ValueError('precision changes component sign')
    for key, data in rates.items():
        check_signs(data, repeat[key])
        compare_integrals(data, repeat[key], 1., checks, 'rate_precision')
    checks['rotation'] = symmetry(core, rates, acc, h)
    if angle == -22.5:
        checks['reflection'] = symmetry(core, rates, acc, h, positive)
    evidence['prediction'] = acc['zero']['prediction']
    for frame, row in acc.items():
        for k in ('corrected', 'stress', 'R301', 'R302'):
            evidence[frame+'_'+k] = row[k]
    return checks, rates, acc, evidence


def example(data, order_by, mask=None):
    if mask is not None and not mask.any():
        return None
    k = np.argmax(abs(order_by) if mask is None else np.where(mask, abs(order_by), -1.))
    return {key: float(a[k]) for key, a in data.items()}


def summarize_faces(row, zero, previous):
    result = dict(count=len(row['axis']))
    metrics = {k: row[k] for k in ('prediction', 'residual', 'stress', *RULES)}
    for method in RULES:
        key = method+'_full'
        metrics[key] = row[key]
        metrics[method+'_travel'] = row[method]-zero[method]
    result['norms'] = {k: norms(a, previous.get('norms', {}).get(k)) for k, a in metrics.items()}
    result['largest_transport'] = example(row, row['corrected'])
    result['largest_total'] = example(row, row['corrected_full'])
    signs = force_signs(row)
    result['component_signs'] = {}
    for method in RULES:
        product = signs['true']*signs[method]
        result['component_signs'][method] = dict(
            wrong=int((product < 0).sum()), unresolved=int((product == 0).sum()),
            strongest=example(row, row['exact']+row['diffusion'], product < 0))
    return result


def summarize_rates(position, rates, frame, name, strong, previous):
    """Retain the exact-face measurement and the two original rules as controls."""
    row = rates[name, frame, 'corrected']
    truth = row['exact']
    stats = {}
    old = previous.get('norms', {})
    for method in RULES:
        data = rates[name, frame, method]
        zero = rates[name, 'zero', method]
        for label, key in [('transport', 'transport_evolution'), ('material', 'total_error')]:
            tag = method+'_'+label
            stats[tag] = norms(data[key], old.get(tag))
            stats[tag+'_travel'] = norms(data[key]-zero[key], old.get(tag+'_travel'))
    for key in ('stress_evolution', 'stress_measurement', 'total_measurement',
                'transport_measurement', 'stress_error', 'transport_error'):
        stats[key] = norms(row[key], old.get(key))
    diagnoses = {method: rates[name, frame, method]['grid'] for method in RULES}
    diagnoses.update(exact_faces=row['sampled'], with_stress=row['sampled']+row['stress_evolution'],
                     with_transport=row['sampled']+row['transport_evolution'])
    counts = {key: changes(truth, data, row['grid'], strong) for key, data in diagnoses.items()}
    baseline = {key: changes(truth, truth, data, strong) for key, data in diagnoses.items()}
    if name == 'reconstructed':
        counts['original'] = changes(truth, rates['original', frame, 'corrected']['grid'],
                                     row['grid'], strong)
    counts['from_rest'] = changes(truth, rates[name, 'zero', 'corrected']['grid'], row['grid'], strong)
    flips = {}
    for method in RULES:
        flips[method] = changes(truth, rates[name, 'minus', method]['grid'],
                                rates[name, 'plus', method]['grid'], strong)
    bad, uncertain = wrong(truth, row['grid'])
    examples = position | row | diagnoses
    return dict(norms=stats, signs=baseline, replacement=counts, opposite_speeds=flips,
                strongest=example(examples, truth, bad), unresolved=example(examples, truth, uncertain))


def compare(report, base, pairs, files, evidence):
    before = {}
    for level, h in enumerate(SPACINGS):
        positions, samples, faces = [], [], []
        positive = None
        for k, angle in enumerate(ANGLES):
            prefix = f'h{level}_a{k}_'
            core, moving, exact_faces, reconstructed = (subset(f, prefix) for f in files)
            archived = dict(original=core | moving | exact_faces, reconstructed=reconstructed)
            checks, rates, acc, fields = check_case(core, moving, archived, base, h, angle,
                                                    pairs, positive)
            if angle == 22.5:
                positive = core, rates, acc
            x, y = local.centers(core['j'], core['i'], h)
            positions.append(dict(x_mm=1000*x, y_mm=1000*y, angle_deg=np.full_like(x, angle)))
            samples.append(rates)
            faces.append(acc)
            evidence.update({prefix+key: value for key, value in fields.items()})
            report['cases'].append(dict(prefix=prefix, h_m=h, angle_deg=angle, checks=checks))
        position = pool(positions)
        rates = {key: pool([s[key] for s in samples]) for key in samples[0]}
        acc = {key: pool([s[key] for s in faces]) for key in faces[0]}
        for frame, sign in FRAMES:
            row = dict(h_m=h, speed=sign*travel.SPEED, frame=frame)
            old = before.get(frame, {})
            row['faces'] = summarize_faces(acc[frame], acc['zero'], old.get('faces', {}))
            for name in LOOPS:
                row[name] = summarize_rates(position, rates, frame, name, base['strong_per_s'],
                                             old.get(name, {}))
            report['pooled'].append(row)
            before[frame] = row


def run(root=prior.ROOT):
    report = dict(inputs=INPUTS, cases=[], pooled=[])
    evidence = {}
    try:
        base, terms = prerequisites(root)
        pairs = op.paired_terms(terms)
        report.update({k: base[k] for k in ('strong_per_s', 'sign_limit_per_s', 'rate_limit_per_s',
                                            'loop_limit', 'density_kg_m3', 'nu_m2_s', 'wide_bits')})
        report.update(face_limit=op.FACE_LIMIT, stream_coefficients=op.translation_identity(terms),
                      uniform=uniform_check(pairs, base), waves=smooth_checks(terms))
        with (np.load(root/'r307/core.npz') as core, np.load(root/'r308/translation.npz') as moving,
              np.load(root/'r309/faces.npz') as faces, np.load(root/'r311/loops.npz') as archive):
            compare(report, base, pairs, (core, moving, faces, archive), evidence)
    except (OSError, ValueError) as error:
        report['stop'] = f'failed control after {len(report["cases"])} cases: {error}'
        return report, {}
    report['stop'] = COMPLETE
    return report, evidence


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
    np.savez_compressed(output/'errors.npz', **fields)
