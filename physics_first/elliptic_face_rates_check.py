"""R309 separate errors in evolving face means and measuring circulation."""
import argparse
import json
from math import log2
from pathlib import Path

import numpy as np

from . import elliptic_circulation as local
from . import elliptic_circulation_check as baseline
from . import elliptic_face_rates as op
from . import elliptic_translation_check as previous
from .elliptic_circulation_check import ANGLES, COMPLETE, METHODS, SPACINGS

FRAMES = (('zero', 0), *previous.DIRECTIONS)


def norms(values, coarse=None):
    metrics = dict(rms=np.sqrt(np.mean(values**2)), max_abs=np.max(abs(values)))
    if coarse:
        for key in ('rms', 'max_abs'):
            if min(coarse[key], metrics[key]) > local.RATE_LIMIT:
                metrics[key+'_order'] = log2(coarse[key]/metrics[key])
    return metrics


def cancellation(values, position):
    """Find the greatest offset between opposite signed contributions."""
    a, b = values['total_measurement'], values['total_evolution']
    amount = np.where(a*b < 0, np.minimum(abs(a), abs(b)), 0.)
    hidden = abs(values['total_error']) < amount
    k = np.argmax(amount)
    example = None
    if amount[k]:
        example = {key: float(v[k]) for key, v in (position | values).items()}
    return dict(opposed=int((amount > 0).sum()), smaller_than_both=int(hidden.sum()),
                max_offset=amount[k], example=example)


def summarize(data, zero, position, strong, coarse):
    """Pool like spacings, preserving pairs with the same physical rate."""
    d = data['exact']
    counts = dict(sampled=previous.changes(d, zero['sampled'], data['sampled'], strong),
                  grid=previous.changes(d, data['sampled'], data['grid'], strong))

    def wrong(rate):
        growth, decay, unresolved = local.signs(d, rate)
        return growth | decay, unresolved

    sampled, _ = wrong(data['sampled'])
    grid, uncertain = wrong(data['grid'])
    examples = {}
    for label, mask in (('retained', sampled & grid), ('corrected', sampled & ~grid & ~uncertain)):
        if mask.any():
            k = np.argmax(np.where(mask, abs(d), -1.))
            examples[label] = {key: a[k] for key, a in (position | data).items()}
    result = dict(counts=counts, strongest=examples)
    for key in ('absolute', 'change'):
        values = data if key == 'absolute' else {k: v-zero[k] for k, v in data.items()}
        before = coarse[key]['norms'] if coarse else {}
        errors = {k: norms(v, before.get(k)) for k, v in values.items()
                  if k.startswith(('transport_', 'stress_', 'total_'))}
        result[key] = dict(norms=errors, cancellation=cancellation(values, position))
    return result


def validate_pair(core, true, sampled, positive, h):
    """Opposite tilts reflect y. At fixed U only the base advection flips."""
    other_core, other_true, other_sampled = positive
    idx = local.reflected_indices(core, other_core, h)
    checks = {}
    for name, fields, other in (('true', true, other_true), ('sampled', sampled, other_sampled)):
        reflected = {k: a[idx] for k, a in other.items()}
        checks[name] = local.residuals(fields, reflected, other_core['gamma'][idx], reflected=True)
    return checks


def compare(report, zero, moving, archive):
    nu = report['nu_m2_s']
    strong = report['strong_per_s']
    coarser = {}
    for level, h in enumerate(SPACINGS):
        positions = []
        pieces = {(m, frame): [] for m, _ in METHODS for frame, _ in FRAMES}
        for k, degrees in enumerate(ANGLES):
            prefix = f'h{level}_a{k}_'
            core, translated = ({key[len(prefix):]: a for key, a in arrays.items()
                                 if key.startswith(prefix)} for arrays in (zero, moving))
            x, y = local.centers(core['j'], core['i'], h)
            positions.append(dict(x_mm=x*1000, y_mm=y*1000, angle_deg=np.full_like(x, degrees)))
            true, sampled, checks = op.reference(core, translated, h, degrees, nu)
            if degrees == 22.5:
                positive = core, true, sampled
            if degrees == -22.5:
                checks['reflection'] = validate_pair(core, true, sampled, positive, h)
            for label, fields in (('true', true), ('sampled', sampled)):
                archive.update({prefix+label+'_'+key: a for key, a in fields.items()})
            for method, _ in METHODS:
                for name, sign in FRAMES:
                    data = op.attribution(core, translated, sampled, method, name, sign)
                    checks[method+'_'+name] = op.closure(data)
                    if sign:
                        base = pieces[method, 'zero'][-1]
                        delta = {key: a-base[key] for key, a in data.items()}
                        checks[method+'_'+name+'_change'] = op.closure(delta)
                    pieces[method, name].append(data)
            report['cases'].append(dict(h_m=h, angle_deg=degrees, prefix=prefix, checks=checks))

        def pool(rows):
            return {key: np.concatenate([row[key] for row in rows]) for key in rows[0]}

        position = pool(positions)
        for method, _ in METHODS:
            frames = {name: pool(pieces[method, name]) for name, _ in FRAMES}
            flips = {}
            for key in ('grid', 'sampled'):
                growth, decay, _ = local.signs(frames['plus'][key], frames['minus'][key])
                flips[key] = growth | decay
            flips['both'] = flips['grid'] & flips['sampled']
            row = dict(h_m=h, method=method,
                       opposite_speed_signs={k: int(mask.sum()) for k, mask in flips.items()})
            for name, data in frames.items():
                row[name] = summarize(data, frames['zero'], position, strong,
                                      coarser.get((method, name)))
                coarser[method, name] = row[name]
            if h == SPACINGS[1] and method == 'R302':
                report['marked'] = marked(position, frames, report['R308_example'])
            report['pooled'].append(row)


def marked(position, frames, example):
    """Recover the R308 square by location and verify its original diagnoses."""
    match = np.logical_and.reduce([a == example[k] for k, a in position.items()])
    if match.sum() != 1:
        raise ValueError('missing or duplicate R308 patch')
    i = np.flatnonzero(match)[0]
    rates = {name: {k: a[i] for k, a in fields.items()} for name, fields in frames.items()}
    for name, key in (('zero', 'baseline'), ('plus', 'moving')):
        if not abs(rates[name]['grid']-example[key]) < local.RATE_LIMIT:
            raise ValueError('R308 example differs')
    return rates


def run() -> tuple[dict, dict]:
    initial, zero = baseline.run()
    prior, moving = previous.run_from_baseline(initial, zero)
    return run_from_translation(prior, zero, moving)


def run_from_translation(prior, zero, moving) -> tuple[dict, dict]:
    """Share the checked R307 and R308 fields with later diagnostics."""
    report = dict(R308=prior['stop'], cases=[], pooled=[])
    if prior['stop'] != COMPLETE:
        report['stop'] = 'R308 prerequisite failed'
        return report, {}
    report.update({k: v for k, v in prior.items() if k not in ('cases', 'pooled', 'baseline', 'stop')})
    report.update(segment_order=op.ORDER, repeat_order=op.WIDE_ORDER)
    report['R308_example'] = next(row['plus']['worst_new'] for row in prior['pooled']
                                  if row['method'] == 'R302' and row['h_m'] == SPACINGS[1])
    archive = {}
    try:
        compare(report, zero, moving, archive)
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
    np.savez_compressed(output/'faces.npz', **fields)
