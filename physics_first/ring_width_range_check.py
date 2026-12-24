"""Combine signed phase ranges and their interaction at every assumed width."""
import argparse
from dataclasses import dataclass, replace
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import fsum
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_width_bound_check as joint
from . import ring_width_sites as decisions
from .ring_assumed_width import evaluate
from .ring_average import SquareSource, release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import SHIFT, TAU, TrigRim, quadrature
from .ring_map_check import SETTINGS, saved_interval
from .ring_mean_bound_check import probes
from .ring_mean_modes import REACH
from .ring_mean_range_check import BINS, PROBES
from .ring_mixed import FLOOR, H, ORDER, rim_data, upper
from .ring_mixed_check import cuts
from .ring_offsets import ANGLES, DIRECTIONS, PHASES, exact_partition
from .ring_offsets_check import MID, add, fixed, maximum
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_radius_check import read, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import outlines
from .ring_transfer_check import agreement
from .ring_width_bound import split
from .ring_width_modes import catalogue, mode_data
from .ring_width_range import CHARGES, charges, interpolation_limit, responses, spectra

LABEL = joint.LABEL
POINTS = tuple((x, z) for x, z, _ in PROBES)


def inputs():
    study.verify_manifest('r370', 126)
    refs, integrals, compared = joint.inputs()
    for name, records in zip(('modes', 'coefficients'), catalogue()[:2], strict=True):
        for a, b in zip(records, read('r369/'+name+'.csv'), strict=True):
            require({k: str(v) for k, v in a.items()} == b, 'R369 '+name)
    controls = read('r369/comparison.csv')
    require([int(r['index']) for r in controls] == [0, 1, 2], 'interaction controls')
    for r in controls:
        for k in ('factor', 'effect'):
            require(saved_interval(r, k) == saved_interval(refs.exact[LABEL], k), 'R369 reference')
    sites = {(r['site'], r['side'], int(r['index'])): r for r in read('r369/observations.csv')}
    require(len(sites) == 18 and all(saved_interval(sites[k], 'direct') == v
                                     for k, v in integrals.items()), 'R369 direct controls')
    old, = [r for r in read('r364/widths.csv') if r['release'] == LABEL and r['width_index'] == '16']
    matched, = [r for r in read('r364/comparison.csv') if r['release'] == LABEL]
    require(matched['decision'] == 'sufficient' and all(saved_interval(old, k) ==
            saved_interval(matched, k) for k in ('lower', 'upper')), 'matched reference')
    return refs, controls, sites, compared, old


def manufactured():
    center = np.array([.061, -.017])
    p = SquareSource.sample(center, 10, lambda xz: xz**4)
    q = SquareSource.sample(center, 10, lambda xz: xz**3+xz[:, ::-1]+SHIFT)
    records = []
    for sign in (1, -1):
        curve = TrigRim(center, sign, np.full(64, 1.1))
        low, high = spectra(q, curve), spectra(p, curve)
        for d in (0, 1):
            zero = within(responses(low[d], angles=8192, phases=1024), 1e-11, 'cubic variation')
            data = responses(high[d])
            limits = charges(curve, high[d])
            maximum_error = np.zeros(3)
            for phase in POINTS:
                t0 = phase[d]
                theta, w = quadrature(exact_partition(curve, d, t0), 12)
                xz, normal = rim_data(curve, theta)
                t = (xz[:, d]/H-t0) % 1.
                # All x-dependent changes of degree < 4 are phase independent.
                # Recover just the centered fourth-mode coefficient of x^4.
                r = float(REACH)
                target = []
                for b in (0, 1):
                    m4 = 8*joint.quartic(t, b)/r**4-8*(1-b)/(12*r**2)
                    centered = (m4-mode_data()['center'][b, 4])*(H*r)**4/8
                    target.append(w @ (normal[:, d]*centered))
                expected = [target[0], sum(target)/2, target[1]]
                for j in range(3):
                    delta = data[j, round(t0*PHASES) % PHASES]-expected[j]
                    error = within(delta, interpolation_limit(limits[j], t0), 'quartic integral')
                    maximum_error[j] = max(maximum_error[j], error)
            require(np.ptp(data) > .0001, 'trivial control')
            for j, allowance in enumerate(limits):
                records.append(dict(normal_y=sign, axis=DIRECTIONS[d], cubic=zero,
                                    discrepancy=maximum_error[j], **allowance))
    return records


def check_phases(source, curve, fine, limits, meta, tables):
    change = source.coefficients.copy()
    change[:, 0, 0] += SHIFT
    moved = replace(source, coefficients=change)
    cache = AxisCuts()
    worst = np.zeros((2, 3, 3))
    for phase in POINTS:
        knots = cuts(curve, phase, cache)
        def integral(patch, location, n):
            return split(patch, curve, knots, location, n, True)[:, 1:3].T
        signed = integral(source, phase, 12)
        last = abs(signed-integral(source, phase, 8))
        drift = abs(signed-integral(moved, np.array(phase)+[3., -2.], 12))
        within(drift, 1e-8, 'period and drift')
        for d, t in enumerate(phase):
            node = round(t*PHASES) % PHASES
            for q in range(3):
                estimate = fine[d][q, node]
                diff = abs(signed[d, q]-estimate)
                limit = interpolation_limit(limits[d][q], t)
                within(diff, limit, 'analytic probe allowance')
                within([diff, last[d, q]], FLOOR, 'split integration')
                worst[d, q] = np.maximum(worst[d, q], [diff, last[d, q], drift[d, q]])
                tables['probes'].append(dict(**meta, axis=DIRECTIONS[d], index=q, phase_x=phase[0],
                    phase_z=phase[1], phase=t, node=node, direct=signed[d, q], estimate=estimate,
                    difference=diff, limit=limit, gauss=last[d, q], drift=drift[d, q]))
    return worst


@dataclass(frozen=True)
class Response:
    values: np.ndarray
    limits: list
    error: list

    def at(self, phase, q):
        require((phase*PHASES).is_integer(), 'phase off knot')
        node = round(phase*PHASES) % PHASES
        return Interval.around(self.values[q, node],
                               upper(self.error[q]+interpolation_limit(self.limits[q], phase)))


def two_axes(o, sources, tables):
    series, limits, parts = {}, {}, {}
    source = sources[FINE.source, ORDER]
    for origin in ORIGINS:
        curve = o.curves[origin, 'fine']
        meta = dict(**o.meta(), origin=origin)
        primary = spectra(source, curve)
        fine = series[origin] = [responses(v) for v in primary]
        allowance = limits[origin] = [charges(curve, v) for v in primary]
        checks = check_phases(source, curve, fine, allowance, meta, tables)
        changes = {}

        def setting(name, group, angles=ANGLES, phases=PHASES, alternate=False):
            delta = changes[name] = np.zeros((2, 3))
            for d, spectrum in enumerate(group):
                data = fine[d] if name == 'fine' else responses(spectrum, angles, phases, alternate)
                step = PHASES//phases
                diff = abs(fine[d][:, ::step]-data)
                delta[d] = diff.max(axis=1)
                for q, row in enumerate(data):
                    tables['budgets'].append(dict(**meta, axis=DIRECTIONS[d], index=q, setting=name,
                        angles=angles, phases=phases, degree=spectrum.degree, discarded=spectrum.discarded,
                        minimum=row.min(), maximum=row.max(), change=delta[d, q],
                        digest=sha256(row.astype('<f8').tobytes()).hexdigest()))

        setting('fine', primary)
        for name, orders in SETTINGS.items():
            if name != 'fine':
                setting(name, spectra(sources[orders.source, ORDER], o.curves[origin, name]))
        for n in (24, 28):
            setting(f'order_{n}', spectra(sources[FINE.source, n], curve))
        for n in (ANGLES//4, ANGLES//2):
            setting(f'angles_{n}', primary, angles=n)
        for n in (PHASES//4, PHASES//2):
            setting(f'phases_{n}', primary, phases=n)
        setting('independent', spectra(source, curve, True), alternate=True)
        for d, q in product(range(2), range(3)):
            tables['charges'].append(dict(**meta, axis=DIRECTIONS[d], **allowance[d][q]))
            alt = within(changes['independent'][d, q], FLOOR, 'independent series')
            last = {k: within(changes[f'{k}_{mid}'][d, q], FLOOR, k) for k, mid in MID.items()}
            probe = dict(zip(('split', 'gauss', 'drift'), checks[d, q], strict=True))
            items = dict(floor=FLOOR, independent=alt, **probe, **last)
            parts[origin, d, q] = dict(**meta, axis=DIRECTIONS[d], index=q, **items,
                                       subtotal=upper(fsum(items.values())))
    result = []
    for d in (0, 1):
        errors = []
        for q in range(3):
            shift = within(series['peak'][d][q]-series['line'][d][q], FLOOR, 'origin')
            summaries = [parts[k, d, q] for k in ORIGINS]
            error = upper(max(v['subtotal'] for v in summaries)+shift)
            errors.append(error)
            tables['uncertainty'].extend(dict(**v, shift=shift, total=error) for v in summaries)
        result.append(Response(series['peak'][d], limits['peak'][d], errors))
    return result


def contrast(label, d, pair, scale, tables):
    require(scale.sign == 'negative', 'percentage scale')
    a, b = [pair[side][d] for side in SIDES]
    result = []
    for q, values in enumerate(a.values-b.values):
        meta = dict(release=label, axis=DIRECTIONS[d], index=q)
        error = upper(a.error[q]+b.error[q])
        charge = upper(a.limits[q]['total']+b.limits[q]['total'])
        details = {k: upper(a.limits[q][k]+b.limits[q][k]) for k in CHARGES}
        extra = abs(scale)*fixed(charge)
        for i, group in enumerate(np.split(values, BINS)):
            start = i*len(group)
            tables['sectors'].append(dict(**meta, start=start/PHASES, count=len(group),
                first=group[0], minimum=group.min(), maximum=group.max(),
                argmin=int(start+group.argmin()), argmax=int(start+group.argmax())))
        low = Interval.around(values.min(), error)
        high = Interval.around(values.max(), error)
        left, right = scale*high, scale*low
        tables['ranges'].append(dict(**meta, uncertainty=error, **details, charge=charge,
            **study.columns(minimum=low, maximum=high, low_pct=left, high_pct=right, allowance=extra)))
        result.append((left, right, extra))
    return result


def enclose(label, ideal, interaction, contributions, tables):
    base = saved_interval(ideal, 'pct')
    controls = []
    for q, (x, z) in enumerate(zip(*contributions, strict=True)):
        c, mixed = (saved_interval(interaction[q], k) for k in ('constant', 'mixed'))
        left, right = [add(base, c, x[k], z[k]) for k in (0, 1)]
        extra = add(x[2], z[2], mixed)
        lo, hi = left-extra, add(right, extra)
        worst = maximum(abs(lo), abs(hi))
        m = study.ONE-worst
        controls.append((lo, hi, m))
        tables['bounds'].append(dict(release=label, index=q, **study.columns(
            base=base, constant=c, low_knots=left, high_knots=right, horizontal=x[2],
            vertical=z[2], mixed=mixed, allowance=extra, lower=lo, upper=hi, worst=worst, margin=m)))
    require(len(controls) == 3, 'joint controls')
    return tuple(zip(*controls))


def decisions_for(controls, tables):
    """Test the represented *bound*. Failure of this sufficient test cannot prove a miss."""
    lower, higher, margins = controls
    for lo, hi, m in zip(lower, higher, margins, strict=True):
        require(lo.sign == 'positive' and (hi-lo).sign == 'positive' and m == study.ONE-hi,
                'upper endpoint dominance')
    tests = {name: [] for name in ('central', 'pass_low', 'pass_high')}
    for m in margins:
        center, low, high = map(F, (m.value, m.low, m.high))
        tests['central'].append(center)
        tests['pass_low'].append(center-4*(center-low))
        tests['pass_high'].append(center-4*(high-center))
    rows = [decisions.crossing(k, x) for k, x in tests.items()]
    if all(r['status'] != 'negative' for r in rows[1:]):
        roots = [r for r in rows[1:] if r['lower_mm'] is not None]
        if roots:
            last = max(roots, key=lambda r: r['lower_mm'])
            require(all(r is last or r['upper_mm'] < last['lower_mm'] for r in roots),
                    'order of sufficient boundaries')
            last['boundary'] = 'sufficient'
    tables['crossings'].extend(rows)
    known = {(r['site'], F(r['assumed_mm'])): r['decision'] for r in read('r368/decisions.csv')}
    for j in range(501):
        a = F(j, 1000)
        lo, hi, m = [evaluate(col, a) for col in controls]
        slacks = [decisions.exact_value(tests[k], 4*a*a) for k in ('pass_low', 'pass_high')]
        sufficient = min(slacks) > 0
        require(sufficient == (m.sign == 'positive'), 'decimal margin resolution')
        sites = [known[site, a] for site in joint.SITES]
        if sufficient:
            require(all(x == 'pass' for x in sites), 'contradiction at known placement')
        status = 'sufficient' if sufficient else 'inconclusive'
        tables['decisions'].append(dict(assumed_mm=float(a), decision=status,
            minimum_slack=float(min(slacks)), known_pass=sites.count('pass'),
            known_fail=sites.count('fail'), known_undecided=sites.count('unresolved'),
            **study.columns(lower=lo, upper=hi, margin=m)))


def verify_sites(refs, sites, compared, axes, controls, tables):
    factor = refs.factor
    effect = saved_interval(refs.exact[LABEL], 'effect')
    for (name, q), estimate in compared.items():
        phase = tuple(i/PHASES for i in joint.SITES[name])
        nets = []
        for side in SIDES:
            r = sites[name, side, q]
            signed = []
            meta = dict(site=name, side=side, index=q)
            for d, axis in enumerate(DIRECTIONS):
                value = axes[side][d].at(phase[d], q)
                old = saved_interval(r, axis)
                delta = agreement(value, old, FLOOR, axis+' check')
                signed.append(value)
                tables['axis_checks'].append(dict(**meta, axis=axis, phase=phase[d],
                    **study.columns(estimate=value, direct=old, discrepancy=delta)))
            net = add(saved_interval(r, 'base'), saved_interval(r, 'constant'),
                      *signed, saved_interval(r, 'mixed'))
            direct = saved_interval(r, 'direct')
            diff = agreement(net, direct, 6*FLOOR, 'rebuild rim')
            tables['rims'].append(dict(**meta, **study.columns(
                rebuilt=net, direct=direct, discrepancy=diff)))
            nets.append(net)
        rebuilt = factor*(nets[0]-nets[1])
        gap = agreement(rebuilt, estimate, 12*FLOOR*factor.high, 'estimate reconstruction')
        pct = study.PERCENT*(estimate-effect)/effect
        lo, hi = [col[q] for col in controls[:2]]
        require(lo.low <= pct.low <= pct.high <= hi.high, 'control outside envelope')
        tables['checks'].append(dict(site=name, index=q, **study.columns(
            rebuilt=rebuilt, direct=estimate, discrepancy=gap, measured=pct, lower=lo, upper=hi)))


def verify_endpoints(controls, old, tables):
    for folder, q, count in [('r361', 0, 4), ('r362', 2, 4), ('r365', 2, 2)]:
        group = [r for r in read(folder+'/comparison.csv') if r['release'] == LABEL and
                 float(r['width_mm']) == H and float(r['h_mm']) == H]
        require(len(group) == count, 'endpoint inventory')
        for r in group:
            lo, hi = [col[q] for col in controls[:2]]
            measured = saved_interval(r, 'pct')
            require(lo.low <= measured.low <= measured.high <= hi.high, 'outside width bound')
            if q == 2:
                require(float(old['low_lower']) <= measured.low and
                        measured.high <= float(old['high_upper']), 'outside matched bound')
            tables['endpoints'].append(dict(study=folder, index=q, phase_x=r['phase_x'],
                phase_z=r['phase_z'], decision=r['decision'],
                **study.columns(measured=measured, lower=lo, upper=hi)))
    lo, hi = [col[2] for col in controls[:2]]
    old_lo, old_hi = (saved_interval(old, k) for k in ('lower', 'upper'))
    require(lo.low <= old_hi.high and old_lo.low <= hi.high, 'matched envelopes disjoint')
    tables['matched'].append(study.columns(old_lower=old_lo, old_upper=old_hi,
        lower=lo, upper=hi, lower_change=lo-old_lo, upper_change=hi-old_hi))


def run(folder: Path):
    refs, interaction, sites, compared, old = inputs()
    folder.mkdir()
    tables = {k: [] for k in ('budgets', 'charges', 'probes', 'uncertainty', 'sectors', 'ranges',
        'bounds', 'crossings', 'decisions', 'axis_checks', 'rims', 'checks', 'endpoints', 'matched')}
    checks = dict(disk=manufactured(), geometry=[], direct=[], patches=[])
    axes = {}
    for o in outlines(refs, LABEL, checks):
        sources = release_patches(o, FINE.source)
        checks['patches'].append(probes(o, sources))
        save_json(folder/'controls.json', checks)
        axes[o.side] = two_axes(o, sources, tables)
        print(o.side, 'verified', flush=True)
    base = refs.exact[LABEL]
    scale = study.PERCENT*refs.factor/saved_interval(base, 'effect')
    contributions = [contrast(LABEL, d, axes, scale, tables) for d in (0, 1)]
    controls = enclose(LABEL, base, interaction, contributions, tables)
    print('Control limits', controls[:2], flush=True)
    verify_sites(refs, sites, compared, axes, controls, tables)
    verify_endpoints(controls, old, tables)
    decisions_for(controls, tables)
    require(tuple(map(len, tables.values())) ==
            (384, 24, 192, 24, 384, 6, 3, 3, 501, 36, 18, 9, 10, 1), 'range inventory')
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)
    for r in tables['crossings']:
        print(r['test'], r['lower_mm'], r['upper_mm'], r['boundary'])
    for i in (0, 380, 382, 400, 425, 450, 475, 500):
        r = tables['decisions'][i]
        print(i, r['decision'], r['high_upper'], r['minimum_slack'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
