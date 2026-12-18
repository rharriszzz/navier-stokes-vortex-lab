"""R311. Compare original and reconstructed loops on the same R309 patches."""
import argparse
import json
from pathlib import Path

import numpy as np

from . import elliptic_circulation as local
from . import elliptic_face_rates as exact
from . import elliptic_face_rates_check as prior
from . import elliptic_reconstruction as op
from . import elliptic_torque as ellipse
from . import elliptic_translation as travel
from . import pressure_circulation_check as pressure
from .elliptic_face_rates_check import ANGLES, COMPLETE, FRAMES, METHODS, SPACINGS
from .elliptic_translation_check import changes


def integrate(core, sampled, nu, h, angle, checks):
    gamma = core['gamma']
    edges, maximum = op.transverse_faces(core, h, angle, nu)
    original, result = op.measure(edges, core, h)
    checks['original'] = local.residuals(original, sampled, gamma)
    wider, repeat_max = op.transverse_faces(core, h, angle, nu, wide=True)
    _, repeat = op.measure(wider, core, h)
    checks['max_q'] = max(maximum, repeat_max)
    checks['stream'] = local.residuals(op.stream_reference(core, h, angle, nu), result, gamma)
    checks['precision'] = local.residuals(result, repeat, gamma)
    rotated = {k: (-a if k == 'translation' else a)[::-1] for k, a in result.items()}
    checks['rotation'] = local.residuals(result, rotated, gamma)
    return result, repeat


def numerical(core, moving, reconstructed, h, angle, rho, nu, checks):
    psi, wide = ellipse.corners(h, angle), local.extended_corners(h, angle)
    gamma = core['gamma']
    checks['margin'] = op.margin(core, len(psi)-1)
    result, repeat = {}, {}
    for method, fraction in METHODS:
        weight = float(fraction)
        increment = op.grid_increment(psi, core, h, weight)
        for frame, sign in FRAMES:
            label = method+'_'+frame
            speed = sign*travel.SPEED
            edges, _ = travel.face_fields(psi, rho, nu, h, weight, speed)
            original, grid = op.measure(edges, core, h)
            tag = frame+'_' if sign else ''
            source = moving if sign else core
            old = dict(loop=core['loop'], transport=source[tag+method], stress=source[tag+'stress'])
            checks[label+'_original'] = local.residuals(original, old, gamma)
            wider, _ = travel.face_fields(wide, rho, nu, h, weight, speed)
            _, other = op.measure(wider, core, h)
            checks[label+'_precision'] = local.residuals(grid, other, gamma)
            for archive, values in ((result, grid), (repeat, other)):
                if tag+'stress' in archive and not np.array_equal(
                        archive[tag+'stress'], values['stress']):
                    raise ValueError('different stresses between rules')
                archive[tag+method] = values['transport']
                archive[tag+'stress'] = values['stress']
            prediction = dict(loop=reconstructed['loop'], stress=result['stress'],
                              transport=result[method]+sign*increment)
            checks[label+'_prediction'] = local.residuals(grid, prediction, gamma)
        checks[method+'_rotation'] = local.residuals(
            dict(transport=result[method], plus=result['plus_'+method], stress=result['stress'],
                 moving_stress=result['plus_stress']),
            dict(transport=result[method][::-1], plus=result['minus_'+method][::-1],
                 stress=result['stress'][::-1], moving_stress=result['minus_stress'][::-1]), gamma)
    return result, repeat


def reflection(core, sampled, grid, positive, h):
    """Reflect y and reverse the base flow. Transport changes sign at opposite U."""
    other, faces, rates = positive
    idx = local.reflected_indices(core, other, h)
    mirror = {k: v[idx] for k, v in faces.items()}
    checks = local.residuals(sampled, mirror, core['gamma'], reflected=True)
    expected = {}
    for frame, opposite in (('', ''), ('plus_', 'minus_'), ('minus_', 'plus_')):
        for method, _ in METHODS:
            expected[frame+method] = -rates[opposite+method][idx]
        expected[frame+'stress'] = rates[opposite+'stress'][idx]
    return checks | local.residuals(grid, expected, core['gamma'])


def diagnose(core, moving, sampled, grid, method, frame, sign):
    return exact.attribution(core | grid, moving | grid, sampled, method, frame, sign)


def check_signs(a, b):
    def classify(values):
        return np.where(abs(values) <= local.SIGN_LIMIT, 0, np.sign(values))
    for key in ('sampled', 'grid'):
        if not np.array_equal(classify(a[key]), classify(b[key])):
            raise ValueError(f'precision changes {key} sign')


def pool(rows):
    return {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}


def wrong(d, estimate):
    growth, decay, uncertain = local.signs(d, estimate)
    return growth | decay, uncertain


def paired(position, old, data, strong):
    """Count paired changes when replacing C by B at identical face rates."""
    d = data['exact']
    stats = {}
    for key in ('sampled', 'grid'):
        counts = changes(d, old[key], data[key], strong)
        was, uncertain = wrong(d, old[key])
        now, _ = wrong(d, data[key])
        examples = {}
        for label, mask in (('introduced', now & ~was & ~uncertain), ('remaining', now & was)):
            if mask.any():
                k = np.argmax(np.where(mask, abs(d), -1.))
                examples[label] = {name: v[k] for name, v in (position | data).items()}
                examples[label].update(original_grid=old['grid'][k], original_sampled=old['sampled'][k])
        stats[key] = dict(counts=counts, strongest=examples)
    return stats


def travel_errors(data, base, lead, method, sign, coarse):
    """Subtract the signed asymptotic predictions only after forming paired changes."""
    measurement, evolution = sign*lead['measurement'], sign*lead[method]
    result = {}
    for key, term in (('measurement', measurement), ('evolution', evolution),
                      ('error', measurement+evolution)):
        change = data['total_'+key]-base['total_'+key]
        result[key] = prior.norms(change-term, coarse.get(key))
    return result


def speed_flips(frames):
    flips = {}
    for key in ('sampled', 'grid'):
        flips[key], _ = wrong(frames['plus'][key], frames['minus'][key])
    flips['both'] = flips['grid'] & flips['sampled']
    return flips


def summarize(position, frames, old, lead, method, h, strong, coarser):
    row = dict(method=method, h_m=h)
    flips, previous = speed_flips(frames), speed_flips(old)
    row['opposite_speed_signs'] = {k: int(a.sum()) for k, a in flips.items()}
    row['original_opposite_speed_signs'] = {k: int(a.sum()) for k, a in previous.items()}
    for frame, sign in FRAMES:
        data = frames[frame]
        coarse = coarser.get((method, frame))
        stats = prior.summarize(data, frames['zero'], position, strong, coarse)
        stats['replacement'] = paired(position, old[frame], data, strong)
        if sign:
            stats['from_rest'] = changes(data['exact'], frames['zero']['grid'], data['grid'], strong)
            before = coarse['remainder'] if coarse else {}
            stats['remainder'] = travel_errors(data, frames['zero'], lead, method, sign, before)
        row[frame] = coarser[method, frame] = stats
    return row


def marked(position, old, frames, example):
    match = np.logical_and.reduce([v == example[key] for key, v in position.items()])
    if match.sum() != 1:
        raise ValueError('missing or duplicate R309 example')
    k = np.flatnonzero(match)[0]
    if abs(old['plus']['grid'][k]-example['grid']) >= local.RATE_LIMIT:
        raise ValueError('R309 example differs')
    result = {key: a[k] for key, a in position.items()}
    for name, group in (('original', old), ('reconstructed', frames)):
        result[name] = {frame: {key: a[k] for key, a in data.items()} for frame, data in group.items()}
    return result


def subset(arrays, prefix):
    return {key[len(prefix):]: value for key, value in arrays.items() if key.startswith(prefix)}


def compare(report, zero, moving, faces, markers, archive):
    rho, nu = report['density_kg_m3'], report['nu_m2_s']
    coarser = {}
    for level, h in enumerate(SPACINGS):
        positions, predictions = [], []
        pieces = {(method, frame): [] for method, _ in METHODS for frame, _ in FRAMES}
        original = {key: [] for key in pieces}
        for index, angle in enumerate(ANGLES):
            prefix = f'h{level}_a{index}_'
            core, translated = subset(zero, prefix), subset(moving, prefix)
            sampled = subset(faces, prefix+'sampled_')
            x, y = local.centers(core['j'], core['i'], h)
            positions.append(dict(x_mm=x*1000, y_mm=y*1000, angle_deg=np.full_like(x, angle)))
            lead = op.leading(core, h, angle)
            predictions.append(lead)
            checks = {}
            measured, repeat = integrate(core, sampled, nu, h, angle, checks)
            grid, wider = numerical(core, translated, measured, h, angle, rho, nu, checks)
            if angle == 22.5:
                positive = core, measured, grid
            if angle == -22.5:
                checks['reflection'] = reflection(core, measured, grid, positive, h)
            for method, _ in METHODS:
                for frame, sign in FRAMES:
                    args = method, frame, sign
                    old = exact.attribution(core, translated, sampled, *args)
                    data = diagnose(core, translated, measured, grid, *args)
                    high = diagnose(core, translated, repeat, wider, *args)
                    check_signs(data, high)
                    label = method+'_'+frame
                    checks[label+'_closure'] = exact.closure(data)
                    if sign:
                        base = pieces[method, 'zero'][-1]
                        delta = {key: a-base[key] for key, a in data.items()}
                        checks[label+'_change'] = exact.closure(delta)
                    pieces[method, frame].append(data)
                    original[method, frame].append(old)
            for tag, group in (('sampled_', measured), ('', grid), ('leading_', lead)):
                archive.update({prefix+tag+key: a for key, a in group.items()})
            report['cases'].append(dict(prefix=prefix, h_m=h, angle_deg=angle, checks=checks))
        position, lead = pool(positions), pool(predictions)
        for method, _ in METHODS:
            old = {frame: pool(original[method, frame]) for frame, _ in FRAMES}
            frames = {frame: pool(pieces[method, frame]) for frame, _ in FRAMES}
            report['pooled'].append(summarize(position, frames, old, lead, method, h,
                                              report['strong_per_s'], coarser))
            if h == SPACINGS[1] and method == 'R302':
                report['marked'] = {k: marked(position, old, frames, v) for k, v in markers.items()}


def run():
    initial, zero = prior.baseline.run()
    translated, moving = prior.previous.run_from_baseline(initial, zero)
    base, faces = prior.run_from_translation(translated, zero, moving)
    report = dict(R309=base['stop'], cases=[], pooled=[])
    if base['stop'] != COMPLETE:
        report['stop'] = 'R309 prerequisite failed'
        return report, {}
    report.update({k: v for k, v in base.items() if k not in
                   ('cases', 'pooled', 'stop', 'marked', 'R308_example')})
    row = next(r for r in base['pooled'] if r['method'] == 'R302' and r['h_m'] == SPACINGS[1])
    markers = dict(A=base['R308_example'] | base['marked']['plus'],
                   B=row['plus']['strongest']['retained'])
    archive = {}
    try:
        pressure.compatibility()
        mixtures, _ = pressure.mixtures()
        report.update(R310=mixtures['stop'], required_margin=op.MARGIN)
        if report['R310'] != COMPLETE:
            raise ValueError('R310 prerequisite failed')
        compare(report, zero, moving, faces, markers, archive)
    except ValueError as error:
        report['stop'] = f'failed control after {len(report["cases"])} cases: {error}'
        return report, {}
    report['stop'] = COMPLETE
    return report, archive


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
    np.savez_compressed(output/'loops.npz', **fields)
