"""R308 compare moving and stationary diagnoses on the same R307 squares."""
import argparse
import json
from math import log2
from pathlib import Path

import numpy as np

from . import elliptic_circulation as local
from . import elliptic_circulation_check as previous
from . import elliptic_torque as ellipse
from . import elliptic_translation as op
from .elliptic_circulation_check import ANGLES, COMPLETE, METHODS, SPACINGS

DIRECTIONS = (('plus', 1), ('minus', -1))


def changes(exact, baseline, moving, strong):
    """Restrict paired changes to squares with both diagnoses resolved."""
    g0, d0, u0 = local.signs(exact, baseline)
    g, d, u = local.signs(exact, moving)
    wrong, old = g | d, g0 | d0
    paired = ~(u | u0)
    new = paired & wrong & ~old
    fixed = paired & ~wrong & old
    masks = dict(false_growth=g, false_decay=d, wrong=wrong, unresolved=u,
                 introduced=new, corrected=fixed, retained=old & wrong, unpaired=~paired)
    counts = {key: int(a.sum()) for key, a in masks.items()}
    keep = abs(exact) >= strong
    counts['strong'] = {key: int((a & keep).sum()) for key, a in masks.items()}
    counts['strong']['total'] = int(keep.sum())
    counts.update(total=len(exact), fraction_wrong=np.mean(wrong),
                  largest_reversed=np.max(abs(exact[wrong]), initial=0.))
    return counts


def summarize(data, strong, coarse=None):
    """Equal weight per square. All rates and errors use the true initial Γ."""
    exact, baseline, moving = (data[k] for k in ('exact', 'baseline', 'moving'))
    delta = moving-baseline
    counts = changes(exact, baseline, moving, strong)
    norms = {}
    for name, values in [('baseline', baseline-exact), ('change', delta),
                         ('total', moving-exact), ('remainder', delta-data['leading'])]:
        metrics = norms[name] = dict(rms=np.sqrt(np.mean(values**2)), max_abs=np.max(abs(values)))
        if coarse:
            for key in ('rms', 'max_abs'):
                before = coarse['norms'][name][key]
                if before and metrics[key]:
                    metrics[key+'_order'] = log2(before/metrics[key])

    def example(mask):
        if not mask.any():
            return None
        k = np.argmax(np.where(mask, abs(delta), -1))
        return dict(change=delta[k], **{key: float(a[k]) for key, a in data.items()})

    growth, decay, uncertain = local.signs(exact, moving)
    g0, d0, u0 = local.signs(exact, baseline)
    new = (growth | decay) & ~(g0 | d0 | u0)
    return dict(counts=counts, norms=norms, min_abs_moving=np.min(abs(moving)),
                worst=example(np.ones_like(uncertain)), worst_new=example(new))


def compare_pair(core, ref, lead, psi, wide, rho, nu, h, angle, method, weight, saved):
    """Run both signs through the momentum operator before comparing their parity."""
    gamma = core['gamma']
    base = core | dict(transport=core[method])
    initial = local.rates(base)
    pred = op.predict(psi, core, h, weight, op.SPEED)
    x, y = local.centers(core['j'], core['i'], h)
    if not (np.array_equal(x, -x[::-1]) and np.array_equal(y, -y[::-1])):
        raise ValueError('half-turn changes selected squares')
    pairs, checks = {}, {}
    for name, sign in DIRECTIONS:
        speed = sign*op.SPEED
        grid, scaled = op.sample(psi, rho, nu, h, weight, speed, core)
        repeat, scaled_wide = op.sample(wide, rho, nu, h, weight, speed, core)
        predicted = dict(loop=core['loop'], stress=core['stress'],
                         transport=core[method]+sign*pred)
        checks[name] = dict(scaled=scaled, scaled_wide=scaled_wide,
                            precision=local.residuals(grid, repeat, gamma),
                            prediction=local.residuals(grid, predicted, gamma))
        outward = core['outward']+sign*ref['edge']
        moving = local.rates(core | grid | dict(outward=outward))['material']
        pairs[name] = dict(x_mm=x*1000, y_mm=y*1000, angle_deg=np.full_like(x, angle),
                           exact=initial['exact'], baseline=initial['material'], moving=moving,
                           delta_fixed=(grid['transport']-core[method])/gamma,
                           delta_outward=sign*ref['edge']/gamma, stress=grid['stress']/gamma,
                           leading=sign*(lead['sampling']+(1/6+weight)*lead['derivative']))
        saved[name+'_'+method] = grid['transport']
        key = name+'_stress'
        if key in saved and not np.array_equal(grid['stress'], saved[key]):
            raise ValueError('inconsistent stress between rules')
        saved[key] = grid['stress']

    p, m = pairs['plus'], pairs['minus']
    checks['parity'] = local.residuals(
        dict(fixed=p['delta_fixed'], material=p['moving']-p['baseline'], rotated=p['moving']),
        dict(fixed=-m['delta_fixed'], material=m['baseline']-m['moving'], rotated=m['moving'][::-1]),
        1.)
    return pairs, checks


def compare(report: dict, zero: dict, archive: dict) -> None:
    rho, nu, strong = (report[k] for k in ('density_kg_m3', 'nu_m2_s', 'strong_per_s'))
    coarser = {}
    for level, h in enumerate(SPACINGS):
        pooled = {method: [] for method, _ in METHODS}
        for method, fraction in METHODS:
            for _, sign in DIRECTIONS:
                op.fields(np.zeros_like(ellipse.corners(h, 0)), rho, nu, h,
                          float(fraction), sign*op.SPEED)
        for k, angle in enumerate(ANGLES):
            prefix = f'h{level}_a{k}_'
            core = {key[len(prefix):]: value for key, value in zero.items() if key.startswith(prefix)}
            ref, quadrature = op.reference(core, h, angle)
            lead = op.leading(core, h, angle, op.SPEED)
            psi, wide = ellipse.corners(h, angle), local.extended_corners(h, angle)
            saved = ref | lead
            for method, fraction in METHODS:
                pair, checks = compare_pair(core, ref, lead, psi, wide, rho, nu, h, angle,
                                            method, float(fraction), saved)
                pooled[method].append(pair)
                row = dict(prefix=prefix, h_m=h, angle_deg=angle, method=method,
                           weight=str(fraction), quadrature=quadrature, checks=checks)
                for name, _ in DIRECTIONS:
                    row[name] = summarize(pair[name], strong)
                report['cases'].append(row)
            archive.update({prefix+key: a for key, a in saved.items()})
        for method, pieces in pooled.items():
            row = dict(h_m=h, method=method)
            combined = {}
            for name, _ in DIRECTIONS:
                values = {key: np.concatenate([piece[name][key] for piece in pieces])
                          for key in pieces[0][name]}
                row[name] = summarize(values, strong, coarser.get((method, name)))
                coarser[method, name] = row[name]
                combined[name] = values['moving']
            growth, decay, _ = local.signs(combined['plus'], combined['minus'])
            row['opposite_speed_signs'] = int((growth | decay).sum())
            report['pooled'].append(row)


def run() -> tuple[dict, dict]:
    return run_from_baseline(*previous.run())


def run_from_baseline(prior: dict, zero: dict) -> tuple[dict, dict]:
    """Let a later comparison retain the identical R307 squares and rates."""
    report = dict(R307=prior['stop'], cases=[], pooled=[])
    if prior['stop'] != COMPLETE:
        report['stop'] = 'R307 prerequisite failed'
        return report, {}
    report.update({k: prior[k] for k in ('prerequisites', 'R304', 'R305', 'R306', 'density_kg_m3',
                  'nu_m2_s', 'temperature_K', 'pressure_Pa', 'core_per_s', 'strong_per_s',
                  'sign_limit_per_s', 'quadrature_limit', 'area_order', 'edge_order',
                  'loop_limit', 'rate_limit_per_s', 'wide_bits')})
    report.update(speed_m_s=op.SPEED, scaled_limit=op.ROUNDOFF, baseline=prior['pooled'])
    archive = {}
    try:
        compare(report, zero, archive)
    except ValueError as error:
        report['stop'] = f'failed control after {len(report["cases"])} pairs: {error}'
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
    np.savez_compressed(output/'translation.npz', **fields)
