"""R307 compare both transport rules on the same material patches at one instant."""
import argparse
import json
from math import log2
from pathlib import Path

import numpy as np

from . import elliptic_circulation as local
from . import elliptic_enstrophy_check as previous
from . import elliptic_torque as ellipse
from .elliptic_torque_check import ANGLES, SPACINGS
from .isolated_torque_check import METHODS

COMPLETE = 'static comparison complete'


def summarize(data: dict, h: float, strong: float, coarse: dict | None) -> dict:
    """Sign counts, RMS errors and signed examples at the worst core locations."""
    rates = local.rates(data)
    exact, material = rates['exact'], rates['material']
    growth, decay, unresolved = local.signs(exact, material)
    wrong = growth | decay
    n = len(exact)

    def example(mask, key):
        if not np.any(mask):
            return None
        k = np.argmax(np.where(mask, abs(rates[key]), -1))
        x, y = local.centers(data['j'][k], data['i'][k], h)
        gamma = data['gamma'][k]
        return dict(i=int(data['i'][k]), j=int(data['j'][k]), x_mm=x*1000, y_mm=y*1000,
                    gamma=gamma, loop=data['loop'][k], fixed_exact=data['advection'][k]/gamma,
                    outward=data['outward'][k]/gamma, fixed_grid=data['transport'][k]/gamma,
                    stress=data['stress'][k]/gamma, **{k1: a[k] for k1, a in rates.items()})

    def subset(threshold):
        mask = abs(exact) >= threshold
        return dict(count=int(mask.sum()), false_growth=int((mask & growth).sum()),
                    false_decay=int((mask & decay).sum()), unresolved=int((mask & unresolved).sum()))

    counts = dict(total=n, physical_growth=int((exact > local.SIGN_LIMIT).sum()),
                  physical_decay=int((exact < -local.SIGN_LIMIT).sum()),
                  physical_unresolved=int((abs(exact) <= local.SIGN_LIMIT).sum()),
                  grid_unresolved=int((abs(material) <= local.SIGN_LIMIT).sum()),
                  unresolved=int(unresolved.sum()), false_growth=int(growth.sum()),
                  false_decay=int(decay.sum()), wrong=int(wrong.sum()))
    fractions = {key: counts[key]/n for key in ('false_growth', 'false_decay', 'wrong', 'unresolved')}
    norms = {}
    for key in ('bias', 'transport_error', 'stress_error', 'error'):
        a = rates[key]
        metrics = norms[key] = dict(rms=np.sqrt(np.mean(a*a)), max_abs=np.max(abs(a)),
                                    minimum=a.min(), maximum=a.max())
        if coarse:
            for norm in ('rms', 'max_abs'):
                before = coarse['norms'][key][norm]
                if before and metrics[norm]:
                    metrics[norm+'_order'] = log2(before/metrics[norm])
    return dict(counts=counts, fractions=fractions, strong=subset(strong),
                at_least_002=subset(.02), norms=norms,
                min_abs_exact=np.min(abs(exact)), min_abs_material=np.min(abs(material)),
                worst=example(np.ones(n, dtype=bool), 'error'),
                worst_growth=example(growth, 'error'), worst_decay=example(decay, 'error'),
                strongest_reversal=example(wrong, 'exact'))


def pooled(rows: list[dict], arrays: dict, strong: float) -> dict:
    """Pool squares across orientations at one spacing, retaining paired outcomes."""
    prefixes = list(dict.fromkeys(row['prefix'] for row in rows))
    keys = ('gamma', 'loop', 'outward', 'diffusion', 'stress', 'R301', 'R302')
    data = {k: np.concatenate([arrays[p+k] for p in prefixes]) for k in keys}
    summary = dict(h_m=rows[0]['h_m'], total=len(data['gamma']))
    wrong, resolved = {}, {}
    for method in ('R301', 'R302'):
        r = local.rates(data | dict(transport=data[method]))
        growth, decay, uncertain = local.signs(r['exact'], r['material'])
        wrong[method], resolved[method] = growth | decay, ~uncertain
        magnitude = abs(r['exact'])
        summary[method] = dict(
            false_growth=int(growth.sum()), false_decay=int(decay.sum()),
            unresolved=int(uncertain.sum()), fraction_wrong=np.mean(wrong[method]),
            strong=int((magnitude >= strong).sum()),
            strong_reversed=int((wrong[method] & (magnitude >= strong)).sum()),
            largest_reversed=float(np.max(magnitude[wrong[method]], initial=0)),
            rms={k: np.sqrt(np.mean(r[k]**2))
                 for k in ('bias', 'transport_error', 'stress_error', 'error')},
            max_abs_error=np.max(abs(r['error'])))
    both = resolved['R301'] & resolved['R302']
    summary.update(corrected=int((both & wrong['R301'] & ~wrong['R302']).sum()),
                   introduced=int((both & ~wrong['R301'] & wrong['R302']).sum()),
                   retained=int((wrong['R301'] & wrong['R302']).sum()))
    return summary


def compare(report: dict, arrays: dict) -> None:
    rho, nu = report['density_kg_m3'], report['nu_m2_s']
    coarser = {}
    for level, h in enumerate(SPACINGS):
        start = len(report['cases'])
        positive = {}
        for k, angle in enumerate(ANGLES):
            prefix = f'h{level}_a{k}_'
            core, checks = local.reference(h, angle, nu)
            psi = ellipse.corners(h, angle)
            wide = local.extended_corners(h, angle)
            saved = core.copy()
            for method, fraction in METHODS:
                weight = float(fraction)
                grid = local.sample(psi, rho, nu, h, weight, core)
                repeat = local.sample(wide, rho, nu, h, weight, core)
                data = core | grid
                row = dict(h_m=h, angle_deg=angle, method=method, weight=str(fraction),
                           prefix=prefix, **checks)
                row['precision_errors'] = local.residuals(grid, repeat, core['gamma'])
                if angle == 22.5:
                    positive[method] = data
                if angle == -22.5:
                    indices = local.reflected_indices(core, positive[method], h)
                    other = {key: a[indices] for key, a in positive[method].items()}
                    row['reflection_errors'] = local.residuals(
                        data, other, other['gamma'], reflected=True)
                for key in ('loop', 'stress'):
                    if key in saved and not np.array_equal(grid[key], saved[key]):
                        raise ValueError(f'rules disagree on shared {key}')
                    saved[key] = grid[key]
                saved[method] = grid['transport']
                row.update(summarize(data, h, report['strong_per_s'], coarser.get((method, angle))))
                report['cases'].append(row)
                coarser[method, angle] = row
            arrays.update({prefix+key: value for key, value in saved.items()})
        report['pooled'].append(pooled(report['cases'][start:], arrays, report['strong_per_s']))


def run() -> tuple[dict, dict]:
    prior = previous.run()
    report = dict(prerequisites=prior['prerequisites'], R304=prior['R304'], R305=prior['R305'],
                  R306=prior['stop'], cases=[], pooled=[])
    if prior['stop'] != COMPLETE:
        report['stop'] = 'R306 prerequisite failed'
        return report, {}
    nu = prior['nu_m2_s']
    report.update({k: prior[k] for k in ('density_kg_m3', 'nu_m2_s', 'pressure_Pa', 'temperature_K')})
    report.update(core_per_s=local.CORE, center_per_s=local.center_rate(nu),
                  strong_per_s=abs(local.center_rate(nu))/2, sign_limit_per_s=local.SIGN_LIMIT,
                  quadrature_limit=local.QUADRATURE, area_order=local.AREA_ORDER,
                  edge_order=local.EDGE_ORDER, loop_limit=local.LOOP_LIMIT,
                  rate_limit_per_s=local.RATE_LIMIT, wide_bits=np.finfo(np.longdouble).nmant+1)
    arrays = {}
    try:
        compare(report, arrays)
    except ValueError as error:
        report['stop'] = f'failed control after {len(report["cases"])} cases: {error}'
        return report, {}
    report['stop'] = COMPLETE
    return report, arrays


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    result, fields = run()
    (output/'controls.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(result['stop'])
    if result['stop'] != COMPLETE:
        raise SystemExit(1)
    np.savez_compressed(output/'core.npz', **fields)
